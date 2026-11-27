/*
 * ============================================================================
 * Smart Therapy Ball (STB-R1) — VERSION 1: MINIMAL USB DEMO (NO JEWEL / NO BATTERY)
 * ============================================================================
 * Use this version when:
 *   - You are using the HX710B (0-40 kPa) air-pressure sensor module
 *   - You are powering everything from your Laptop via Micro-USB
 *   - You do NOT have the 7-LED NeoPixel Jewel in hand yet!
 *
 * Feedback during play:
 *   - Primary: Laptop 3D WebGL Game (game/index.html via Web Serial at 115200 baud)
 *     shows the live character height, gap obstacle, Green/Yellow/Red feedback & sound.
 *   - Onboard Indicator (GPIO2 blue LED): solid dim/slow pulse = Ready,
 *     rapid blink = Active squeeze / Near band, double flash = Passed target!
 *   - Optional 3 discrete 5mm LEDs: Set USE_DISCRETE_RYG_LEDS to 1 if you wire
 *     Red (GPIO25), Yellow (GPIO23), and Green (GPIO19) LEDs with 220-330 Ohm resistors.
 *
 * Exact Wiring (ESP32-DevKitC V4 38-pin <-> HX710B):
 *   HX710B VCC  -> ESP32 3V3    (J2.01)   [Keeps OUT/SCK safely at 3.3V logic!]
 *   HX710B GND  -> ESP32 GND    (J2.14)
 *   HX710B OUT  -> ESP32 GPIO32 (J2.07)
 *   HX710B SCK  -> ESP32 GPIO33 (J2.08)
 *   SW1 (Zero)  -> ESP32 GPIO26 (J2.10) & GND  [Momentary button, internal pull-up]
 *   SW2 (Pause) -> ESP32 GPIO27 (J2.11) & GND  [Short press: Pause, Hold 1s: Cycle Target]
 *
 * External Libraries Needed: NONE! (Uses direct 27-clock HX710B bit-bang at 40 SPS)
 * Board: "ESP32 Dev Module" | Upload/Monitor Baud: 115200
 * ============================================================================
 */

#include <Arduino.h>

#if !defined(ESP32)
#error "Wrong Board selected in Arduino IDE! Go to Tools -> Board -> ESP32 Dev Module. (If you are physically using an Arduino Uno with HX710B, open V1b_uno_hx710b_usb.ino instead!)"
#endif

// Set to 1 ONLY if you wired discrete 5mm Red/Yellow/Green LEDs (with 220-330 Ohm each)
#define USE_DISCRETE_RYG_LEDS 0

// -------------------- Pin Map (STB-R1 / HX710B) --------------------
constexpr int PIN_HX_OUT    = 32; // J2.07 (Input from HX710B DOUT)
constexpr int PIN_HX_SCK    = 33; // J2.08 (Clock output to HX710B PD_SCK)
constexpr int PIN_BTN_ZERO  = 26; // J2.10 (SW1 Zero / Tare while relaxed)
constexpr int PIN_BTN_PAUSE = 27; // J2.11 (SW2 Pause/Resume; hold >800ms cycles target)
constexpr int PIN_ONBOARD_LED = 2; // Built-in ESP32 blue LED

// Optional discrete 5mm LED pins (safe GPIOs, no boot strapping conflict)
constexpr int PIN_LED_RED    = 25;
constexpr int PIN_LED_YELLOW = 23;
constexpr int PIN_LED_GREEN  = 19;

// -------------------- Calibration Constants --------------------
// HX710B reads gauge pressure (relaxed ~ 0 kPa + small bridge offset).
// Adjust FULL_SCALE_DELTA_COUNTS if your specific bladder volume reaches 100% too early/late,
// OR press 'c' in Serial Monitor (or double-tap SW1) and perform 1 comfortable full squeeze!
constexpr float   FULL_SCALE_KPA          = 12.0f;      // Maps 0..12 kPa delta -> 0..100% effort
constexpr int32_t DEFAULT_SPAN_COUNTS     = 2200000L;   // Starting ~full squeeze ADC count span
constexpr float   EMA_ALPHA               = 0.35f;      // 35% new + 65% prior (smooth tremor)
constexpr unsigned long SAMPLE_PERIOD_MS  = 25;         // 40 Hz polling matches 27-clk HX710B
constexpr unsigned long HX_TIMEOUT_MS     = 180;        // Detect disconnected sensor safely

// Hysteresis thresholds on 0..100% effort scale
constexpr float ONSET_EFFORT_PCT   = 7.0f;
constexpr float RELEASE_EFFORT_PCT = 3.5f;
constexpr unsigned long RESULT_HOLD_MS = 1000;
constexpr unsigned long DEBOUNCE_MS    = 180;

// -------------------- Target Band Definitions --------------------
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
int targetIdx = 1; // Start at Medium Gap

// -------------------- Runtime State --------------------
enum SessionState {
  STATE_FAULT,
  STATE_READY,
  STATE_SQUEEZING,
  STATE_RECOVERY,
  STATE_PAUSED
};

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

// -------------------- HX710B 24-Bit Driver (27 Pulses = 40 Hz) --------------------
// Timing note: HX710B pulls DOUT LOW when a fresh 24-bit conversion is ready.
// Sending 24 clocks reads data (MSB first). Sending 3 more pulses (total 27)
// selects Differential Input @ 40 Hz for the next conversion (datasheet Table 2).
bool readHX710BRaw(int32_t& outCounts) {
  unsigned long waitStart = millis();
  while (digitalRead(PIN_HX_OUT) == HIGH) {
    if (millis() - waitStart > HX_TIMEOUT_MS) {
      return false; // Sensor unplugged or wiring loose
    }
    yield();
  }

  uint32_t raw = 0;
  // Disable interrupts briefly during microsecond clock toggling for clean timing
  noInterrupts();
  for (int i = 0; i < 24; i++) {
    digitalWrite(PIN_HX_SCK, HIGH);
    delayMicroseconds(2);
    raw = (raw << 1) | (digitalRead(PIN_HX_OUT) ? 1UL : 0UL);
    digitalWrite(PIN_HX_SCK, LOW);
    delayMicroseconds(2);
  }
  // Pulses 25, 26, 27 -> Set next conversion to Differential Pressure @ 40 SPS
  for (int p = 0; p < 3; p++) {
    digitalWrite(PIN_HX_SCK, HIGH);
    delayMicroseconds(2);
    digitalWrite(PIN_HX_SCK, LOW);
    delayMicroseconds(2);
  }
  interrupts();

  // Sign-extend 24-bit two's complement value into 32-bit signed int
  if (raw & 0x800000UL) {
    raw |= 0xFF000000UL;
  }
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

// -------------------- Feedback & Classification --------------------
int classifyEffort(float pct, const EffortTarget& t) {
  if (pct >= t.lowerPct && pct <= t.upperPct) return 0; // GREEN
  if (pct < t.lowerPct) {
    return (pct >= (t.lowerPct - t.nearMarginPct)) ? -1 : -2; // YELLOW LOW : RED LOW
  }
  return (pct <= (t.upperPct + t.nearMarginPct)) ? 1 : 2; // YELLOW HIGH : RED HIGH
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

void setIndicators(int cls, bool fault, bool paused, bool ready) {
  if (fault) {
    digitalWrite(PIN_ONBOARD_LED, (millis() / 120) % 2); // Rapid fault blink
  } else if (paused) {
    digitalWrite(PIN_ONBOARD_LED, LOW);
  } else if (ready) {
    digitalWrite(PIN_ONBOARD_LED, (millis() % 1800) < 120 ? HIGH : LOW); // Calm heartbeat
  } else {
    digitalWrite(PIN_ONBOARD_LED, (cls == 0) ? HIGH : ((millis() / 220) % 2));
  }

#if USE_DISCRETE_RYG_LEDS
  bool r = false, y = false, g = false;
  if (fault) {
    r = ((millis() / 150) % 2) == 0;
  } else if (!paused && !ready) {
    g = (cls == 0);
    y = (cls == -1 || cls == 1);
    r = (cls == -2 || cls == 2);
  }
  digitalWrite(PIN_LED_RED, r);
  digitalWrite(PIN_LED_YELLOW, y);
  digitalWrite(PIN_LED_GREEN, g);
#endif
}

void runInteractiveSpanCalibration() {
  Serial.println("{\"type\":\"status\",\"status\":\"calibrating\",\"msg\":\"Squeeze firmly once over 2.5 seconds...\"}");
  int32_t maxDelta = 0;
  unsigned long t0 = millis();
  while (millis() - t0 < 2500) {
    int32_t raw = 0;
    if (readHX710BRaw(raw)) {
      int32_t d = raw - baselineCounts;
      if (d > maxDelta) maxDelta = d;
    }
    digitalWrite(PIN_ONBOARD_LED, (millis() / 80) % 2);
    delay(25);
  }
  if (maxDelta > 150000L) {
    fullScaleCounts = maxDelta;
    Serial.print("{\"type\":\"status\",\"status\":\"calibrated\",\"full_scale_counts\":");
    Serial.print((long)fullScaleCounts);
    Serial.println("}");
  } else {
    Serial.println("{\"type\":\"status\",\"status\":\"calibration_ignored\",\"reason\":\"squeeze_too_small\"}");
  }
  digitalWrite(PIN_ONBOARD_LED, LOW);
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

// -------------------- Setup & Loop --------------------
void setup() {
  Serial.begin(115200);
  delay(200);

  pinMode(PIN_HX_OUT, INPUT);
  pinMode(PIN_HX_SCK, OUTPUT);
  digitalWrite(PIN_HX_SCK, LOW);

  pinMode(PIN_BTN_ZERO, INPUT_PULLUP);
  pinMode(PIN_BTN_PAUSE, INPUT_PULLUP);
  pinMode(PIN_ONBOARD_LED, OUTPUT);
  digitalWrite(PIN_ONBOARD_LED, LOW);

#if USE_DISCRETE_RYG_LEDS
  pinMode(PIN_LED_RED, OUTPUT);
  pinMode(PIN_LED_YELLOW, OUTPUT);
  pinMode(PIN_LED_GREEN, OUTPUT);
#endif

  if (!captureBaseline()) {
    sensorOk = false;
    state = STATE_FAULT;
    Serial.println("{\"type\":\"status\",\"status\":\"fault\",\"reason\":\"hx710b_timeout_check_wires\"}");
    return;
  }

  sensorOk = true;
  state = STATE_READY;
  Serial.print("{\"type\":\"hello\",\"version\":\"V1_MINIMAL_USB\",\"sensor\":\"HX710B_40HZ\",\"jewel\":false,\"baseline_counts\":");
  Serial.print((long)baselineCounts);
  Serial.print(",\"target_id\":");
  Serial.print((unsigned long)TARGETS[targetIdx].id);
  Serial.println("}");
}

void loop() {
  unsigned long now = millis();

  // Serial commands from Laptop / User ('z' = zero, 'c' = calibrate 100% span, 'n' = next target)
  if (Serial.available()) {
    char cmd = Serial.read();
    if (cmd == 'z' || cmd == 'Z') {
      if (sensorOk && (state == STATE_READY || state == STATE_PAUSED) && captureBaseline()) {
        printZeroAccepted((long)baselineCounts);
      }
    } else if (cmd == 'c' || cmd == 'C') {
      if (sensorOk && state == STATE_READY) runInteractiveSpanCalibration();
    } else if (cmd == 'n' || cmd == 'N') {
      targetIdx = (targetIdx + 1) % NUM_TARGETS;
      printTargetChanged((unsigned long)TARGETS[targetIdx].id);
    }
  }

  // SW1: Zero / Tare (only while relaxed)
  bool zeroNow = digitalRead(PIN_BTN_ZERO);
  if (lastZeroBtn == HIGH && zeroNow == LOW && (now - lastZeroBtnMs > DEBOUNCE_MS)) {
    lastZeroBtnMs = now;
    if (sensorOk && (state == STATE_READY || state == STATE_PAUSED)) {
      if (captureBaseline()) {
        printZeroAccepted((long)baselineCounts);
      }
    } else {
      Serial.println("{\"type\":\"control_event\",\"event\":\"zero_rejected\"}");
    }
  }
  lastZeroBtn = zeroNow;

  // SW2: Short press = Pause/Resume, Hold >800ms = Cycle Target Band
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
        Serial.println("{\"type\":\"control_event\",\"event\":\"resumed\"}");
      } else if (state == STATE_READY || state == STATE_SQUEEZING) {
        state = STATE_PAUSED;
        Serial.println("{\"type\":\"control_event\",\"event\":\"paused\"}");
      }
    }
  }
  lastPauseBtn = pauseNow;

  if (state == STATE_FAULT) {
    setIndicators(0, true, false, false);
    // Attempt automatic recovery every ~500ms if wire is plugged back in
    static unsigned long lastRetry = 0;
    if (now - lastRetry > 500) {
      lastRetry = now;
      int32_t probe = 0;
      if (readHX710BRaw(probe) && captureBaseline()) {
        sensorOk = true;
        state = STATE_READY;
        Serial.println("{\"type\":\"status\",\"status\":\"recovered\"}");
      }
    }
    return;
  }

  if (state == STATE_PAUSED) {
    setIndicators(0, false, true, false);
    delay(20);
    return;
  }

  if (now - lastSampleMs < SAMPLE_PERIOD_MS) {
    return;
  }
  lastSampleMs = now;

  int32_t rawCounts = 0;
  if (!readHX710BRaw(rawCounts)) {
    sensorOk = false;
    state = STATE_FAULT;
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
      setIndicators(0, false, false, true);
      if (smoothedEffort >= ONSET_EFFORT_PCT) {
        state = STATE_SQUEEZING;
        peakEffort = smoothedEffort;
        squeezeStartMs = now;
      }
      break;

    case STATE_SQUEEZING: {
      if (smoothedEffort > peakEffort) peakEffort = smoothedEffort;
      int liveCls = classifyEffort(smoothedEffort, activeTarget);
      setIndicators(liveCls, false, false, false);

      if (smoothedEffort <= RELEASE_EFFORT_PCT) {
        unsigned long durMs = now - squeezeStartMs;
        int finalCls = classifyEffort(peakEffort, activeTarget);
        attemptCount++;
        setIndicators(finalCls, false, false, false);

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
      }
      break;

    default:
      break;
  }
}
