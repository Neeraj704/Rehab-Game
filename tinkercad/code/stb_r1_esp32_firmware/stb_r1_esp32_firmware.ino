/*
 * ============================================================================
 * Smart Therapy Ball (STB-R1) — Physical Prototype ESP32 Firmware
 * ============================================================================
 * Hardware Configuration (STB-R1 Modified per Lab Inventory):
 *   U1: ESP32-DevKitC V4 (ESP32-WROOM-32E, 38-pin)
 *   U2: Adafruit MPRLS Ported Pressure Breakout (0-25 psi absolute, I2C 0x18)
 *       - VIN -> 3V3 (J2.1), GND -> GND, SDA -> GPIO21 (J3.6), SCL -> GPIO22 (J3.3)
 *   U3: TI SN74AHCT125N Quad Buffer (5V level shifter for LED data)
 *       - 1A (Pin 2) <- GPIO18 (J3.9) with R2 = 10 kOhm pull-down to GND
 *       - 1Y (Pin 3) -> R1 = 330 Ohm -> L1 DIN
 *   L1: 7-LED WS2812B / NeoPixel Jewel (5V powered)
 *       - C2 (1000 uF 10V) space reserved at LED power header (arriving 30th)
 *   SW1: GPIO26 (J2.10) -> GND (Zero / Tare relaxed baseline)
 *   SW2: GPIO27 (J2.11) -> GND (Pause / Resume session)
 *
 * Libraries Required (Arduino IDE Library Manager):
 *   1. Adafruit MPRLS (by Adafruit)
 *   2. Adafruit NeoPixel (by Adafruit)
 *
 * Board Selection: "ESP32 Dev Module" | Baud Rate: 115200
 * ============================================================================
 */

#include <Wire.h>
#include <Adafruit_MPRLS.h>
#include <Adafruit_NeoPixel.h>

// -------------------- Hardware Pins (STB-R1) --------------------
constexpr int PIN_I2C_SDA    = 21; // J3.6
constexpr int PIN_I2C_SCL    = 22; // J3.3
constexpr int PIN_LED_DATA   = 18; // J3.9 -> U3 pin 2 (1A) with 10 kOhm R2 pull-down
constexpr int PIN_BTN_ZERO   = 26; // J2.10 (SW1)
constexpr int PIN_BTN_PAUSE  = 27; // J2.11 (SW2)

constexpr int NUM_PIXELS     = 7;

// IMPORTANT BEFORE 30th (while C2 1000 uF cap is not yet installed):
// Keep brightness capped at 25/255 (~70 mA max) to prevent 5V_SYS droop/reset.
// Once C2 (1000 uF 10V) is installed, you may raise up to 48/255 if USB/PowerBoost allows.
constexpr uint8_t MAX_LED_BRIGHTNESS = 25;

// MPRLS object: reset pin = -1, EOC pin = -1 (software I2C polling mode)
Adafruit_MPRLS mprls(-1, -1);
Adafruit_NeoPixel jewel(NUM_PIXELS, PIN_LED_DATA, NEO_GRB + NEO_KHZ800);

// -------------------- Pressure & Target Configuration --------------------
// Note: MPRLS measures absolute pressure in hPa (1 kPa = 10 hPa).
// We evaluate delta_kPa = current_kPa - relaxed_baseline_kPa.
// Do NOT label delta_kPa as Newtons without assembled-ball force calibration!
struct PressureTarget {
  uint32_t targetId;
  float lowerKpa;
  float upperKpa;
  float nearMarginKpa;
};

// Starting bench-demo pressure bands (adjust to measured bladder envelope!)
PressureTarget activeTarget = { 1, 3.0f, 6.0f, 1.2f };

// -------------------- Event State Machine --------------------
enum SessionState {
  STATE_FAULT,      // Sensor disconnected or invalid reading
  STATE_READY,      // Relaxed, waiting for squeeze onset
  STATE_SQUEEZING,  // Active squeeze, tracking filtered peak
  STATE_RECOVERY,   // Brief display of final attempt result before next ready
  STATE_PAUSED      // User paused via SW2
};

SessionState state = STATE_READY;

constexpr float ONSET_DELTA_KPA   = 0.8f;  // Meaningful squeeze start
constexpr float RELEASE_DELTA_KPA = 0.4f;  // Complete release threshold
constexpr unsigned long SAMPLE_INTERVAL_MS = 25;   // ~40 samples/s
constexpr unsigned long RESULT_HOLD_MS     = 1000; // 1s result LED hold
constexpr unsigned long DEBOUNCE_MS        = 200;

float baselineKpa     = 101.3f;
float filteredDelta   = 0.0f;
float peakDeltaKpa    = 0.0f;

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

// -------------------- LED Helpers --------------------
void setAllPixels(uint8_t r, uint8_t g, uint8_t b) {
  for (int i = 0; i < NUM_PIXELS; i++) {
    jewel.setPixelColor(i, jewel.Color(r, g, b));
  }
  jewel.show();
}

void showReadyPattern() {
  setAllPixels(0, 25, 60); // Calm ready blue
}

void showPausedPattern() {
  jewel.clear();
  jewel.setPixelColor(0, jewel.Color(40, 40, 40)); // Center dim white only
  jewel.show();
}

void showFaultPattern() {
  jewel.clear();
  jewel.setPixelColor(0, jewel.Color(150, 0, 120)); // Magenta fault indicator (never green!)
  jewel.show();
}

// Returns: -2 (Red Low), -1 (Yellow Low), 0 (Green In-Band), +1 (Yellow High), +2 (Red High)
int classifyDelta(float deltaKpa, const PressureTarget& t) {
  if (deltaKpa >= t.lowerKpa && deltaKpa <= t.upperKpa) {
    return 0;
  }
  if (deltaKpa < t.lowerKpa) {
    return (deltaKpa >= (t.lowerKpa - t.nearMarginKpa)) ? -1 : -2;
  }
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
  if (cls == 0) {
    setAllPixels(0, 220, 40);    // GREEN
  } else if (cls == -1 || cls == 1) {
    setAllPixels(230, 160, 0);   // YELLOW
  } else {
    setAllPixels(230, 20, 20);   // RED
  }
}

// -------------------- Sensor & Baseline Helpers --------------------
bool readPressureKpa(float& outKpa) {
  float hPa = mprls.readPressure();
  if (isnan(hPa) || hPa <= 0.0f || hPa > 2000.0f) {
    return false; // Reject invalid / fault conversions; never treat faults as 0
  }
  outKpa = hPa / 10.0f; // 1 kPa = 10 hPa
  return true;
}

bool captureRelaxedBaseline() {
  float sum = 0.0f;
  int valid = 0;
  for (int i = 0; i < 12; i++) {
    float kpa = 0.0f;
    if (readPressureKpa(kpa)) {
      sum += kpa;
      valid++;
    }
    delay(15);
  }
  if (valid < 6) {
    return false;
  }
  baselineKpa = sum / valid;
  filteredDelta = 0.0f;
  return true;
}

// -------------------- Setup --------------------
void setup() {
  Serial.begin(115200);
  delay(200);

  pinMode(PIN_BTN_ZERO, INPUT_PULLUP);
  pinMode(PIN_BTN_PAUSE, INPUT_PULLUP);

  // Immediately clear any latched pixel color on boot
  jewel.begin();
  jewel.setBrightness(MAX_LED_BRIGHTNESS);
  jewel.clear();
  jewel.show();

  // Initialize I2C explicitly on STB-R1 pins at 100 kHz
  Wire.begin(PIN_I2C_SDA, PIN_I2C_SCL);
  Wire.setClock(100000);

  if (!mprls.begin()) {
    sensorOk = false;
    state = STATE_FAULT;
    showFaultPattern();
    Serial.println("{\"type\":\"status\",\"status\":\"fault\",\"reason\":\"mprls_not_found_0x18\"}");
    return;
  }

  sensorOk = true;
  if (!captureRelaxedBaseline()) {
    state = STATE_FAULT;
    showFaultPattern();
    Serial.println("{\"type\":\"status\",\"status\":\"fault\",\"reason\":\"baseline_read_failed\"}");
    return;
  }

  state = STATE_READY;
  showReadyPattern();
  Serial.printf(
    "{\"type\":\"hello\",\"design\":\"STB-R1\",\"sensor\":\"MPRLS_0x18\",\"baseline_kpa\":%.2f,\"target_id\":%lu}\n",
    baselineKpa, (unsigned long)activeTarget.targetId
  );
}

// -------------------- Main Loop --------------------
void loop() {
  unsigned long now = millis();

  // 1. Check SW1 (Zero baseline request — accepted only while relaxed/ready)
  bool zeroNow = digitalRead(PIN_BTN_ZERO);
  if (lastZeroBtnState == HIGH && zeroNow == LOW && (now - lastZeroBtnMs > DEBOUNCE_MS)) {
    lastZeroBtnMs = now;
    if (sensorOk && (state == STATE_READY || state == STATE_PAUSED)) {
      if (captureRelaxedBaseline()) {
        Serial.printf("{\"type\":\"control_event\",\"event\":\"zero_accepted\",\"baseline_kpa\":%.2f}\n", baselineKpa);
        setAllPixels(0, 120, 120);
        delay(150);
        if (state == STATE_PAUSED) showPausedPattern(); else showReadyPattern();
      }
    } else {
      Serial.println("{\"type\":\"control_event\",\"event\":\"zero_rejected\"}");
    }
  }
  lastZeroBtnState = zeroNow;

  // 2. Check SW2 (Pause / Resume request)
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

  // 3. Handle fault recovery / paused states
  if (state == STATE_PAUSED || state == STATE_FAULT) {
    delay(20);
    return;
  }

  // 4. Fixed-interval sampling (~40 Hz)
  if (now - lastSampleMs < SAMPLE_INTERVAL_MS) {
    return;
  }
  lastSampleMs = now;

  float pressureKpa = 0.0f;
  if (!readPressureKpa(pressureKpa)) {
    state = STATE_FAULT;
    showFaultPattern();
    Serial.println("{\"type\":\"status\",\"status\":\"fault\",\"reason\":\"invalid_pressure_sample\"}");
    return;
  }

  float rawDelta = pressureKpa - baselineKpa;
  // Low-pass EMA filter to smooth hand tremor without hiding peaks
  filteredDelta = (0.35f * rawDelta) + (0.65f * filteredDelta);
  sampleSeq++;

  // Emit telemetry frame (newline-delimited JSON for Laptop Game / Web Serial)
  Serial.printf(
    "{\"type\":\"sample\",\"seq\":%lu,\"ms\":%lu,\"abs_kpa\":%.2f,\"base_kpa\":%.2f,\"delta_kpa\":%.2f,\"target_id\":%lu,\"force_n\":null}\n",
    (unsigned long)sampleSeq, now, pressureKpa, baselineKpa, filteredDelta, (unsigned long)activeTarget.targetId
  );

  // 5. Event state machine: evaluate completed filtered peak after release
  switch (state) {
    case STATE_READY:
      if (filteredDelta >= ONSET_DELTA_KPA) {
        state = STATE_SQUEEZING;
        peakDeltaKpa = filteredDelta;
        squeezeStartMs = now;
      }
      break;

    case STATE_SQUEEZING:
      if (filteredDelta > peakDeltaKpa) {
        peakDeltaKpa = filteredDelta;
      }
      // Live LED guidance (does NOT award success early)
      showFeedbackColor(classifyDelta(filteredDelta, activeTarget));

      if (filteredDelta <= RELEASE_DELTA_KPA) {
        unsigned long durationMs = now - squeezeStartMs;
        int finalCls = classifyDelta(peakDeltaKpa, activeTarget);
        attemptCount++;
        showFeedbackColor(finalCls);

        Serial.printf(
          "{\"type\":\"attempt\",\"attempt_id\":%lu,\"target_id\":%lu,\"peak_delta_kpa\":%.2f,\"duration_ms\":%lu,\"outcome\":\"%s\"}\n",
          (unsigned long)attemptCount,
          (unsigned long)activeTarget.targetId,
          peakDeltaKpa,
          durationMs,
          classificationName(finalCls)
        );

        resultShownMs = now;
        state = STATE_RECOVERY;
      }
      break;

    case STATE_RECOVERY:
      if (now - resultShownMs >= RESULT_HOLD_MS) {
        showReadyPattern();
        state = STATE_READY;
      }
      break;

    default:
      break;
  }
}
