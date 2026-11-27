/*
 * ============================================================================
 * Smart Therapy Ball (STB-R1) — VERSION 2: FULL WIRED USB (HX710B + JEWEL)
 * ============================================================================
 * Matches Didi's Updated Physical Shopping/Wiring Plan (Mode A - USB Powered):
 *   U1: ESP32-DevKitC V4 (38-pin) powered by Laptop USB cable
 *   U2: HX710B Air Pressure (0-40 kPa) Module [Gauge sensor, relaxed ~ 0 kPa]:
 *       - VCC -> 3V3    (J2.01)
 *       - GND -> GND    (J2.14)
 *       - OUT -> GPIO32 (J2.07)
 *       - SCK -> GPIO33 (J2.08)
 *   U3: TI SN74AHCT125N Quad 3.3V -> 5V Buffer (Channel 1 active, ch 2-4 tied off):
 *       - Pin 1 (/1OE) -> GND, Pin 2 (1A) <- GPIO18 (J3.09) + R2 10 kOhm to GND
 *       - Pin 3 (1Y)   -> R1 330 Ohm -> L1 NeoPixel Jewel DIN
 *   L1: 7-LED WS2812B / NeoPixel Jewel (powered from 5V rail)
 *       - Space reserved for C2 (1000 uF 10V arriving 30th) across 5V_SYS and GND!
 *   SW1: GPIO26 (J2.10) -> GND (Zero / Tare relaxed baseline)
 *   SW2: GPIO27 (J2.11) -> GND (Pause/Resume short press, Next Target long press)
 *
 * Q: "If I leave the Jewel unplugged at J1 today, will USB + game still run?"
 * A: YES! Because WS2812B is 1-wire output and R2 (10 kOhm) holds U3 input low,
 *    leaving J1 unplugged does NOT block HX710B or USB Serial gameplay at all!
 *
 * Library Required: Adafruit NeoPixel (HX710B uses direct 40Hz bit-bang, no lib needed)
 * Board: "ESP32 Dev Module" | Baud Rate: 115200
 * ============================================================================
 */

#include <Arduino.h>
#include <Adafruit_NeoPixel.h>

#if !defined(ESP32)
#error "Wrong Board selected in Arduino IDE! Go to Tools -> Board -> ESP32 Dev Module."
#endif

// -------------------- Hardware Pins --------------------
constexpr int PIN_HX_OUT    = 32; // J2.07
constexpr int PIN_HX_SCK    = 33; // J2.08
constexpr int PIN_LED_DATA  = 18; // J3.09 -> U3 Pin 2 (with 10 kOhm R2 pull-down)
constexpr int PIN_BTN_ZERO  = 26; // J2.10 (SW1)
constexpr int PIN_BTN_PAUSE = 27; // J2.11 (SW2)
constexpr int NUM_PIXELS    = 7;

// Keep brightness <= 25/255 BEFORE the 1000 uF C2 capacitor is installed (arriving 30th)
// Limits peak current to ~70 mA instead of ~420 mA so USB 5V rail never sags.
constexpr uint8_t MAX_LED_BRIGHTNESS = 25;

Adafruit_NeoPixel jewel(NUM_PIXELS, PIN_LED_DATA, NEO_GRB + NEO_KHZ800);

// -------------------- Calibration & Timing --------------------
constexpr float   FULL_SCALE_KPA         = 12.0f;
constexpr int32_t DEFAULT_SPAN_COUNTS    = 2200000L;
constexpr float   EMA_ALPHA              = 0.35f;
constexpr unsigned long SAMPLE_PERIOD_MS = 25;   // 40 Hz
constexpr unsigned long HX_TIMEOUT_MS    = 180;
constexpr unsigned long RESULT_HOLD_MS   = 1100;
constexpr unsigned long DEBOUNCE_MS      = 180;

constexpr float ONSET_EFFORT_PCT   = 7.0f;
constexpr float RELEASE_EFFORT_PCT = 3.5f;

struct EffortTarget {
  uint32_t id;
  const char* label;
  float lowerPct;
  float upperPct;
  float nearMarginPct;
};

EffortTarget TARGETS[] = {
  { 1, "Gentle Gap", 25.0f, 45.0f, 10.0f },
  { 2, "Medium Gap", 45.0f, 68.0f, 10.0f },
  { 3, "Firm Gap",   65.0f, 85.0f, 10.0f }
};
constexpr int NUM_TARGETS = sizeof(TARGETS) / sizeof(TARGETS[0]);
int targetIdx = 1;

enum SessionState { STATE_FAULT, STATE_READY, STATE_SQUEEZING, STATE_RECOVERY, STATE_PAUSED };
SessionState state = STATE_READY;

int32_t baselineCounts  = 0;
int32_t fullScaleCounts = DEFAULT_SPAN_COUNTS;
float   smoothedEffort  = 0.0f;
float   peakEffort      = 0.0f;

uint32_t sampleSeq     = 0;
uint32_t attemptCount  = 0;
unsigned long lastSampleMs   = 0;
unsigned long squeezeStartMs = 0;
unsigned long resultShownMs  = 0;
unsigned long lastZeroBtnMs  = 0;
unsigned long pausePressMs   = 0;
bool lastZeroBtn  = HIGH;
bool lastPauseBtn = HIGH;
bool sensorOk     = false;

// -------------------- NeoPixel Helpers --------------------
void setJewelRGB(uint8_t r, uint8_t g, uint8_t b) {
  for (int i = 0; i < NUM_PIXELS; i++) {
    jewel.setPixelColor(i, jewel.Color(r, g, b));
  }
  jewel.show();
}

void showReadyPattern()  { setJewelRGB(0, 28, 65); }   // Calm ready blue
void showFaultPattern()  { jewel.clear(); jewel.setPixelColor(0, jewel.Color(170, 0, 120)); jewel.show(); }
void showPausedPattern() { jewel.clear(); jewel.setPixelColor(0, jewel.Color(45, 45, 45));  jewel.show(); }

// Distinct LED patterns + colors (accessible even with color-vision deficiency):
//   Inside target [L, U]   -> Full ring Solid GREEN
//   Near miss (+ or -)     -> Alternating ring YELLOW
//   Far outside (Low/High) -> Solid RED (pulsed if High overshoot)
void showClassificationLED(int cls) {
  if (cls == 0) {
    setJewelRGB(0, 220, 40);
  } else if (cls == -1 || cls == 1) {
    for (int i = 0; i < NUM_PIXELS; i++) {
      jewel.setPixelColor(i, (i % 2 == 0 || i == 0) ? jewel.Color(235, 165, 0) : 0);
    }
    jewel.show();
  } else if (cls == -2) {
    // Low Red: lower half + center lit
    setJewelRGB(220, 20, 20);
  } else {
    // Overshoot Red: full ring bright Red
    setJewelRGB(255, 10, 10);
  }
}

// -------------------- HX710B 27-Clock Driver (40 Hz) --------------------
bool readHX710BRaw(int32_t& outCounts) {
  unsigned long waitStart = millis();
  while (digitalRead(PIN_HX_OUT) == HIGH) {
    if (millis() - waitStart > HX_TIMEOUT_MS) return false;
    yield();
  }
  uint32_t raw = 0;
  noInterrupts();
  for (int i = 0; i < 24; i++) {
    digitalWrite(PIN_HX_SCK, HIGH);
    delayMicroseconds(2);
    raw = (raw << 1) | (digitalRead(PIN_HX_OUT) ? 1UL : 0UL);
    digitalWrite(PIN_HX_SCK, LOW);
    delayMicroseconds(2);
  }
  for (int p = 0; p < 3; p++) { // 27 pulses total -> 40 Hz pressure channel
    digitalWrite(PIN_HX_SCK, HIGH);
    delayMicroseconds(2);
    digitalWrite(PIN_HX_SCK, LOW);
    delayMicroseconds(2);
  }
  interrupts();
  if (raw & 0x800000UL) raw |= 0xFF000000UL;
  outCounts = (int32_t)raw;
  return true;
}

bool captureBaseline() {
  int64_t sum = 0;
  int valid = 0;
  for (int i = 0; i < 16; i++) {
    int32_t val = 0;
    if (readHX710BRaw(val)) {
      sum += val;
      valid++;
    }
    delay(28);
  }
  if (valid < 8) return false;
  baselineCounts = (int32_t)(sum / valid);
  smoothedEffort = 0.0f;
  return true;
}

int classifyEffort(float pct, const EffortTarget& t) {
  if (pct >= t.lowerPct && pct <= t.upperPct) return 0;
  if (pct < t.lowerPct) return (pct >= (t.lowerPct - t.nearMarginPct)) ? -1 : -2;
  return (pct <= (t.upperPct + t.nearMarginPct)) ? 1 : 2;
}

const char* outcomeLabel(int cls) {
  switch (cls) {
    case  0: return "pass_inside";
    case -1: return "near_low";
    case -2: return "miss_low";
    case  1: return "near_high";
    default: return "overshoot_high";
  }
}

void runInteractiveSpanCalibration() {
  setJewelRGB(0, 140, 140);
  int32_t maxDelta = 0;
  unsigned long t0 = millis();
  while (millis() - t0 < 2500) {
    int32_t raw = 0;
    if (readHX710BRaw(raw)) {
      int32_t d = raw - baselineCounts;
      if (d > maxDelta) maxDelta = d;
    }
    delay(25);
  }
  if (maxDelta > 150000L) {
    fullScaleCounts = maxDelta;
    Serial.print("{\"type\":\"status\",\"status\":\"calibrated\",\"full_scale_counts\":");
    Serial.print((long)fullScaleCounts);
    Serial.println("}");
  }
  showReadyPattern();
}

void printZeroAccepted(long baseCnt) {
  Serial.print("{\"type\":\"control_event\",\"event\":\"zero_accepted\",\"baseline_counts\":");
  Serial.print(baseCnt);
  Serial.println("}");
}

void printTargetChanged(unsigned long tid) {
  Serial.print("{\"type\":\"control_event\",\"event\":\"target_changed\",\"target_id\":");
  Serial.print(tid);
  Serial.println("}");
}

void setup() {
  Serial.begin(115200);
  delay(200);

  pinMode(PIN_HX_OUT, INPUT);
  pinMode(PIN_HX_SCK, OUTPUT);
  digitalWrite(PIN_HX_SCK, LOW);
  pinMode(PIN_BTN_ZERO, INPUT_PULLUP);
  pinMode(PIN_BTN_PAUSE, INPUT_PULLUP);

  // Immediately clear latched NeoPixels on boot
  jewel.begin();
  jewel.setBrightness(MAX_LED_BRIGHTNESS);
  jewel.clear();
  jewel.show();

  if (!captureBaseline()) {
    sensorOk = false;
    state = STATE_FAULT;
    showFaultPattern();
    Serial.println("{\"type\":\"status\",\"status\":\"fault\",\"reason\":\"hx710b_timeout_check_wires\"}");
    return;
  }

  sensorOk = true;
  state = STATE_READY;
  showReadyPattern();
  Serial.print("{\"type\":\"hello\",\"version\":\"V2_USB_JEWEL\",\"sensor\":\"HX710B_40HZ\",\"jewel\":true,\"baseline_counts\":");
  Serial.print((long)baselineCounts);
  Serial.print(",\"target_id\":");
  Serial.print((unsigned long)TARGETS[targetIdx].id);
  Serial.println("}");
}

void loop() {
  unsigned long now = millis();

  if (Serial.available()) {
    char cmd = Serial.read();
    if (cmd == 'z' || cmd == 'Z') {
      if (sensorOk && (state == STATE_READY || state == STATE_PAUSED) && captureBaseline()) {
        setJewelRGB(0, 140, 140);
        delay(150);
        if (state == STATE_PAUSED) showPausedPattern(); else showReadyPattern();
        printZeroAccepted((long)baselineCounts);
      }
    } else if (cmd == 'c' || cmd == 'C') {
      if (sensorOk && state == STATE_READY) runInteractiveSpanCalibration();
    } else if (cmd == 'n' || cmd == 'N') {
      targetIdx = (targetIdx + 1) % NUM_TARGETS;
      printTargetChanged((unsigned long)TARGETS[targetIdx].id);
    }
  }

  // SW1: Zero / Tare
  bool zeroNow = digitalRead(PIN_BTN_ZERO);
  if (lastZeroBtn == HIGH && zeroNow == LOW && (now - lastZeroBtnMs > DEBOUNCE_MS)) {
    lastZeroBtnMs = now;
    if (sensorOk && (state == STATE_READY || state == STATE_PAUSED) && captureBaseline()) {
      setJewelRGB(0, 140, 140);
      delay(150);
      if (state == STATE_PAUSED) showPausedPattern(); else showReadyPattern();
      printZeroAccepted((long)baselineCounts);
    } else {
      Serial.println("{\"type\":\"control_event\",\"event\":\"zero_rejected\"}");
    }
  }
  lastZeroBtn = zeroNow;

  // SW2: Short = Pause/Resume, Hold >800ms = Next Target
  bool pauseNow = digitalRead(PIN_BTN_PAUSE);
  if (lastPauseBtn == HIGH && pauseNow == LOW) {
    pausePressMs = now;
  } else if (lastPauseBtn == LOW && pauseNow == HIGH) {
    unsigned long held = now - pausePressMs;
    if (held >= 800) {
      targetIdx = (targetIdx + 1) % NUM_TARGETS;
      printTargetChanged((unsigned long)TARGETS[targetIdx].id);
    } else if (held >= 35) {
      if (state == STATE_PAUSED) {
        state = sensorOk ? STATE_READY : STATE_FAULT;
        if (sensorOk) showReadyPattern(); else showFaultPattern();
        Serial.println("{\"type\":\"control_event\",\"event\":\"resumed\"}");
      } else if (state == STATE_READY || state == STATE_SQUEEZING) {
        state = STATE_PAUSED;
        showPausedPattern();
        Serial.println("{\"type\":\"control_event\",\"event\":\"paused\"}");
      }
    }
  }
  lastPauseBtn = pauseNow;

  if (state == STATE_FAULT) {
    static unsigned long lastRetry = 0;
    if (now - lastRetry > 500) {
      lastRetry = now;
      int32_t probe = 0;
      if (readHX710BRaw(probe) && captureBaseline()) {
        sensorOk = true;
        state = STATE_READY;
        showReadyPattern();
        Serial.println("{\"type\":\"status\",\"status\":\"recovered\"}");
      }
    }
    delay(20);
    return;
  }

  if (state == STATE_PAUSED) {
    delay(20);
    return;
  }

  if (now - lastSampleMs < SAMPLE_PERIOD_MS) return;
  lastSampleMs = now;

  int32_t rawCounts = 0;
  if (!readHX710BRaw(rawCounts)) {
    sensorOk = false;
    state = STATE_FAULT;
    showFaultPattern();
    Serial.println("{\"type\":\"status\",\"status\":\"fault\",\"reason\":\"hx710b_read_timeout\"}");
    return;
  }

  int32_t deltaCounts = rawCounts - baselineCounts;
  if (deltaCounts < 0) deltaCounts = 0;
  float rawPct = ((float)deltaCounts / (float)fullScaleCounts) * 100.0f;
  if (rawPct > 100.0f) rawPct = 100.0f;

  smoothedEffort = (EMA_ALPHA * rawPct) + ((1.0f - EMA_ALPHA) * smoothedEffort);
  float estDeltaKpa = (smoothedEffort / 100.0f) * FULL_SCALE_KPA;
  sampleSeq++;

  Serial.print("{\"type\":\"sample\",\"seq\":"); Serial.print((unsigned long)sampleSeq);
  Serial.print(",\"ms\":"); Serial.print(now);
  Serial.print(",\"sensor\":\"HX710B\",\"raw_counts\":"); Serial.print((long)rawCounts);
  Serial.print(",\"delta_counts\":"); Serial.print((long)deltaCounts);
  Serial.print(",\"delta_kpa\":"); Serial.print(estDeltaKpa, 2);
  Serial.print(",\"effort_pct\":"); Serial.print(smoothedEffort, 1);
  Serial.print(",\"target_id\":"); Serial.print((unsigned long)TARGETS[targetIdx].id);
  Serial.println(",\"force_n\":null}");

  const EffortTarget& activeTarget = TARGETS[targetIdx];
  switch (state) {
    case STATE_READY:
      if (smoothedEffort >= ONSET_EFFORT_PCT) {
        state = STATE_SQUEEZING;
        peakEffort = smoothedEffort;
        squeezeStartMs = now;
      }
      break;

    case STATE_SQUEEZING: {
      if (smoothedEffort > peakEffort) peakEffort = smoothedEffort;
      showClassificationLED(classifyEffort(smoothedEffort, activeTarget));
      if (smoothedEffort <= RELEASE_EFFORT_PCT) {
        unsigned long durMs = now - squeezeStartMs;
        int finalCls = classifyEffort(peakEffort, activeTarget);
        attemptCount++;
        showClassificationLED(finalCls);
        Serial.print("{\"type\":\"attempt\",\"attempt\":"); Serial.print((unsigned long)attemptCount);
        Serial.print(",\"target_id\":"); Serial.print((unsigned long)activeTarget.id);
        Serial.print(",\"peak_effort_pct\":"); Serial.print(peakEffort, 1);
        Serial.print(",\"duration_ms\":"); Serial.print(durMs);
        Serial.print(",\"outcome\":\""); Serial.print(outcomeLabel(finalCls));
        Serial.print("\",\"passed\":"); Serial.print((finalCls == 0) ? "true" : "false");
        Serial.println("}");
        resultShownMs = now;
        state = STATE_RECOVERY;
      }
      break;
    }

    case STATE_RECOVERY:
      if (now - resultShownMs >= RESULT_HOLD_MS) {
        state = STATE_READY;
        showReadyPattern();
      }
      break;

    default:
      break;
  }
}
