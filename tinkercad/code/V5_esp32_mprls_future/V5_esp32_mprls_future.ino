/*
 * ============================================================================
 * Smart Therapy Ball (STB-R1) — VERSION 5: FUTURE UPGRADE (MPRLS I2C + JEWEL)
 * ============================================================================
 * Use this version ONLY if/when upgrading from HX710B (Rs 150) to Adafruit
 * MPRLS (0-25 PSI absolute I2C sensor) + PowerBoost 1000C + LiPo battery.
 *
 * Wiring:
 *   U1 ESP32-DevKitC V4:
 *     U2 MPRLS: VIN -> 3V3 (J2.01), GND -> GND, SDA -> GPIO21, SCL -> GPIO22
 *     U3 SN74AHCT125N: Pin 2 (1A) <- GPIO18 + R2 10 kOhm, Pin 3 (1Y) -> R1 330 Ohm -> Jewel
 *     SW1 -> GPIO26 (Zero), SW2 -> GPIO27 (Pause/Target)
 *
 * Libraries: Adafruit MPRLS, Adafruit NeoPixel
 * Board: "ESP32 Dev Module" | Baud Rate: 115200
 * ============================================================================
 */

#include <Wire.h>
#include <Adafruit_MPRLS.h>
#include <Adafruit_NeoPixel.h>

constexpr int PIN_I2C_SDA    = 21;
constexpr int PIN_I2C_SCL    = 22;
constexpr int PIN_LED_DATA   = 18;
constexpr int PIN_BTN_ZERO   = 26;
constexpr int PIN_BTN_PAUSE  = 27;
constexpr int NUM_PIXELS     = 7;

constexpr uint8_t MAX_LED_BRIGHTNESS = 25;
constexpr float   FULL_SCALE_KPA     = 10.0f;

Adafruit_MPRLS mprls(-1, -1);
Adafruit_NeoPixel jewel(NUM_PIXELS, PIN_LED_DATA, NEO_GRB + NEO_KHZ800);

struct PressureTarget {
  uint32_t targetId;
  float lowerKpa;
  float upperKpa;
  float nearMarginKpa;
};

PressureTarget activeTarget = { 1, 3.0f, 6.0f, 1.2f };

enum SessionState { STATE_FAULT, STATE_READY, STATE_SQUEEZING, STATE_RECOVERY, STATE_PAUSED };
SessionState state = STATE_READY;

constexpr float ONSET_DELTA_KPA   = 0.8f;
constexpr float RELEASE_DELTA_KPA = 0.4f;
constexpr unsigned long SAMPLE_INTERVAL_MS = 25;
constexpr unsigned long RESULT_HOLD_MS     = 1000;
constexpr unsigned long DEBOUNCE_MS        = 200;

float baselineKpa   = 101.3f;
float filteredDelta = 0.0f;
float peakDeltaKpa  = 0.0f;

uint32_t sampleSeq    = 0;
uint32_t attemptCount = 0;
unsigned long lastSampleMs   = 0;
unsigned long squeezeStartMs = 0;
unsigned long resultShownMs  = 0;
unsigned long lastZeroBtnMs  = 0;
unsigned long lastPauseBtnMs = 0;
bool lastZeroBtnState  = HIGH;
bool lastPauseBtnState = HIGH;
bool sensorOk          = false;

void setAllPixels(uint8_t r, uint8_t g, uint8_t b) {
  for (int i = 0; i < NUM_PIXELS; i++) jewel.setPixelColor(i, jewel.Color(r, g, b));
  jewel.show();
}

void showReadyPattern()  { setAllPixels(0, 25, 60); }
void showPausedPattern() { jewel.clear(); jewel.setPixelColor(0, jewel.Color(40, 40, 40)); jewel.show(); }
void showFaultPattern()  { jewel.clear(); jewel.setPixelColor(0, jewel.Color(150, 0, 120)); jewel.show(); }

int classifyDelta(float deltaKpa, const PressureTarget& t) {
  if (deltaKpa >= t.lowerKpa && deltaKpa <= t.upperKpa) return 0;
  if (deltaKpa < t.lowerKpa) return (deltaKpa >= (t.lowerKpa - t.nearMarginKpa)) ? -1 : -2;
  return (deltaKpa <= (t.upperKpa + t.nearMarginKpa)) ? 1 : 2;
}

const char* classificationName(int cls) {
  switch (cls) {
    case  0: return "inside";
    case -1: return "below_near";
    case -2: return "below_far";
    case  1: return "above_near";
    default: return "above_far";
  }
}

void showFeedbackColor(int cls) {
  if (cls == 0) setAllPixels(0, 220, 40);
  else if (cls == -1 || cls == 1) setAllPixels(230, 160, 0);
  else setAllPixels(230, 20, 20);
}

bool readPressureKpa(float& outKpa) {
  float hPa = mprls.readPressure();
  if (isnan(hPa) || hPa <= 0.0f || hPa > 2000.0f) return false;
  outKpa = hPa / 10.0f;
  return true;
}

bool captureRelaxedBaseline() {
  float sum = 0.0f;
  int valid = 0;
  for (int i = 0; i < 12; i++) {
    float kpa = 0.0f;
    if (readPressureKpa(kpa)) { sum += kpa; valid++; }
    delay(15);
  }
  if (valid < 6) return false;
  baselineKpa = sum / valid;
  filteredDelta = 0.0f;
  return true;
}

void setup() {
  Serial.begin(115200);
  delay(200);
  pinMode(PIN_BTN_ZERO, INPUT_PULLUP);
  pinMode(PIN_BTN_PAUSE, INPUT_PULLUP);

  jewel.begin();
  jewel.setBrightness(MAX_LED_BRIGHTNESS);
  jewel.clear();
  jewel.show();

  Wire.begin(PIN_I2C_SDA, PIN_I2C_SCL);
  Wire.setClock(100000);

  if (!mprls.begin()) {
    sensorOk = false; state = STATE_FAULT; showFaultPattern();
    Serial.println("{\"type\":\"status\",\"status\":\"fault\",\"reason\":\"mprls_not_found_0x18\"}");
    return;
  }

  sensorOk = true;
  if (!captureRelaxedBaseline()) {
    state = STATE_FAULT; showFaultPattern();
    Serial.println("{\"type\":\"status\",\"status\":\"fault\",\"reason\":\"baseline_read_failed\"}");
    return;
  }

  state = STATE_READY;
  showReadyPattern();
  Serial.print("{\"type\":\"hello\",\"version\":\"V5_FUTURE_MPRLS\",\"sensor\":\"MPRLS_0x18\",\"baseline_kpa\":");
  Serial.print(baselineKpa, 2);
  Serial.print(",\"target_id\":");
  Serial.print((unsigned long)activeTarget.targetId);
  Serial.println("}");
}

void loop() {
  unsigned long now = millis();

  bool zeroNow = digitalRead(PIN_BTN_ZERO);
  if (lastZeroBtnState == HIGH && zeroNow == LOW && (now - lastZeroBtnMs > DEBOUNCE_MS)) {
    lastZeroBtnMs = now;
    if (sensorOk && (state == STATE_READY || state == STATE_PAUSED) && captureRelaxedBaseline()) {
      Serial.print("{\"type\":\"control_event\",\"event\":\"zero_accepted\",\"baseline_kpa\":");
      Serial.print(baselineKpa, 2);
      Serial.println("}");
      setAllPixels(0, 120, 120); delay(150);
      if (state == STATE_PAUSED) showPausedPattern(); else showReadyPattern();
    } else {
      Serial.println("{\"type\":\"control_event\",\"event\":\"zero_rejected\"}");
    }
  }
  lastZeroBtnState = zeroNow;

  bool pauseNow = digitalRead(PIN_BTN_PAUSE);
  if (lastPauseBtnState == HIGH && pauseNow == LOW && (now - lastPauseBtnMs > DEBOUNCE_MS)) {
    lastPauseBtnMs = now;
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
  lastPauseBtnState = pauseNow;

  if (state == STATE_PAUSED || state == STATE_FAULT) { delay(20); return; }
  if (now - lastSampleMs < SAMPLE_INTERVAL_MS) return;
  lastSampleMs = now;

  float pressureKpa = 0.0f;
  if (!readPressureKpa(pressureKpa)) {
    state = STATE_FAULT; showFaultPattern();
    Serial.println("{\"type\":\"status\",\"status\":\"fault\",\"reason\":\"invalid_pressure_sample\"}");
    return;
  }

  float rawDelta = pressureKpa - baselineKpa;
  filteredDelta = (0.35f * rawDelta) + (0.65f * filteredDelta);
  float effortPct = (filteredDelta / FULL_SCALE_KPA) * 100.0f;
  if (effortPct < 0.0f) effortPct = 0.0f;
  if (effortPct > 100.0f) effortPct = 100.0f;
  sampleSeq++;

  Serial.print("{\"type\":\"sample\",\"seq\":"); Serial.print((unsigned long)sampleSeq);
  Serial.print(",\"ms\":"); Serial.print(now);
  Serial.print(",\"sensor\":\"MPRLS_0x18\",\"abs_kpa\":"); Serial.print(pressureKpa, 2);
  Serial.print(",\"base_kpa\":"); Serial.print(baselineKpa, 2);
  Serial.print(",\"delta_kpa\":"); Serial.print(filteredDelta, 2);
  Serial.print(",\"effort_pct\":"); Serial.print(effortPct, 1);
  Serial.print(",\"target_id\":"); Serial.print((unsigned long)activeTarget.targetId);
  Serial.println(",\"force_n\":null}");

  switch (state) {
    case STATE_READY:
      if (filteredDelta >= ONSET_DELTA_KPA) { state = STATE_SQUEEZING; peakDeltaKpa = filteredDelta; squeezeStartMs = now; }
      break;
    case STATE_SQUEEZING:
      if (filteredDelta > peakDeltaKpa) peakDeltaKpa = filteredDelta;
      showFeedbackColor(classifyDelta(filteredDelta, activeTarget));
      if (filteredDelta <= RELEASE_DELTA_KPA) {
        unsigned long durMs = now - squeezeStartMs;
        int cls = classifyDelta(peakDeltaKpa, activeTarget);
        attemptCount++;
        showFeedbackColor(cls);
        Serial.print("{\"type\":\"attempt\",\"attempt\":"); Serial.print((unsigned long)attemptCount);
        Serial.print(",\"target_id\":"); Serial.print((unsigned long)activeTarget.targetId);
        Serial.print(",\"peak_delta_kpa\":"); Serial.print(peakDeltaKpa, 2);
        Serial.print(",\"duration_ms\":"); Serial.print(durMs);
        Serial.print(",\"classification\":\""); Serial.print(classificationName(cls));
        Serial.println("\"}");
        resultShownMs = now;
        state = STATE_RECOVERY;
      }
      break;
    case STATE_RECOVERY:
      if (now - resultShownMs >= RESULT_HOLD_MS) { state = STATE_READY; showReadyPattern(); }
      break;
    default: break;
  }
}
