/*
 * ============================================================================
 * Smart Therapy Ball (STB-R1) — VERSION 4a: TINKERCAD SIMULATION (WITH JEWEL)
 * ============================================================================
 * 100% Native Autodesk Tinkercad Circuits Parts:
 *   - Arduino Uno R3
 *   - Force Sensor on A0 + 10 kOhm divider to GND (Simulates HX710B 0-40 kPa squeeze!)
 *   - NeoPixel Jewel (7 LEDs) on Pin D6 via 330 Ohm resistor
 *   - Pushbuttons SW1 (D2 -> GND = Zero) & SW2 (D3 -> GND = Change Target)
 *   - Capacitors: 100 nF (C1) + 1000 uF (C2 reserved slot) across 5V & GND
 *
 * Paste directly into Tinkercad -> Code -> Text -> Click "Start Simulation"!
 * Also compatible with game/rehab_game_neeraj.html ("Live Effort: XX%" serial format).
 * ============================================================================
 */

#include <Adafruit_NeoPixel.h>

const int PIN_SENSOR   = A0; // Analog squeeze proxy (models HX710B pressure rise)
const int PIN_NEOPIXEL = 6;  // D6 -> 330 Ohm -> NeoPixel Jewel IN
const int PIN_BTN_ZERO = 2;  // SW1: Tare relaxed baseline
const int PIN_BTN_MODE = 3;  // SW2: Cycle target band / resume
const int NUM_PIXELS   = 7;

const uint8_t LED_BRIGHTNESS = 40; // Capped safe level before C2 arrives physically
Adafruit_NeoPixel jewel(NUM_PIXELS, PIN_NEOPIXEL, NEO_GRB + NEO_KHZ800);

struct TargetBand {
  const char* label;
  float lower;
  float upper;
  float nearMargin;
};

const TargetBand TARGETS[] = {
  { "Gentle Gap (25-45%)", 25.0f, 45.0f, 10.0f },
  { "Medium Gap (45-68%)", 45.0f, 68.0f, 10.0f },
  { "Firm Gap (65-85%)",   65.0f, 85.0f, 10.0f }
};
const int NUM_TARGETS = sizeof(TARGETS) / sizeof(TARGETS[0]);
int currentTargetIdx = 1;

enum SqueezeState { STATE_READY, STATE_SQUEEZING, STATE_RESULT };
SqueezeState state = STATE_READY;

const float ONSET_THRESHOLD   = 8.0f;
const float RELEASE_THRESHOLD = 4.0f;
const unsigned long RESULT_HOLD_MS = 1200;
const unsigned long DEBOUNCE_MS    = 200;

float baselineRaw  = 0.0f;
float smoothedRaw  = 0.0f;
float peakEffort   = 0.0f;
unsigned long squeezeStartMs  = 0;
unsigned long resultShownMs   = 0;
unsigned long lastZeroPressMs = 0;
unsigned long lastModePressMs = 0;
bool lastZeroBtn = HIGH;
bool lastModeBtn = HIGH;

int totalReps      = 0;
int successfulReps = 0;

void setJewelColor(uint8_t r, uint8_t g, uint8_t b) {
  for (int i = 0; i < NUM_PIXELS; i++) jewel.setPixelColor(i, jewel.Color(r, g, b));
  jewel.show();
}

int classifyEffort(float effort, const TargetBand& t) {
  if (effort >= t.lower && effort <= t.upper) return 0;
  if (effort < t.lower) return (effort >= (t.lower - t.nearMargin)) ? -1 : -2;
  return (effort <= (t.upper + t.nearMargin)) ? 1 : 2;
}

void showClassificationLED(int cls) {
  if (cls == 0)                 setJewelColor(0, 220, 40);   // GREEN: Inside target gap
  else if (cls == -1 || cls == 1) setJewelColor(235, 165, 0); // YELLOW: Near miss
  else                          setJewelColor(235, 20, 20);  // RED: Far miss / Overshoot
}

float readEffortPercent() {
  long sum = 0;
  for (int i = 0; i < 4; i++) { sum += analogRead(PIN_SENSOR); delay(2); }
  float raw = sum / 4.0f;
  smoothedRaw = (0.35f * raw) + (0.65f * smoothedRaw);
  float delta = smoothedRaw - baselineRaw;
  if (delta < 0.0f) delta = 0.0f;
  float span = 850.0f - baselineRaw;
  if (span < 100.0f) span = 100.0f;
  float pct = (delta / span) * 100.0f;
  return (pct > 100.0f) ? 100.0f : pct;
}

void calibrateBaseline() {
  long sum = 0;
  for (int i = 0; i < 16; i++) { sum += analogRead(PIN_SENSOR); delay(4); }
  baselineRaw = sum / 16.0f;
  smoothedRaw = baselineRaw;
  Serial.print("[ZERO] Relaxed baseline calibrated (ADC=");
  Serial.print((int)baselineRaw);
  Serial.println(")");
}

void setup() {
  Serial.begin(115200);
  pinMode(PIN_BTN_ZERO, INPUT_PULLUP);
  pinMode(PIN_BTN_MODE, INPUT_PULLUP);

  jewel.begin();
  jewel.setBrightness(LED_BRIGHTNESS);
  jewel.clear();
  jewel.show();

  calibrateBaseline();
  setJewelColor(0, 30, 60);

  Serial.println("=== STB-R1 Tinkercad Simulation (With Jewel) Ready ===");
  Serial.print("Target: "); Serial.println(TARGETS[currentTargetIdx].label);
}

void loop() {
  unsigned long now = millis();

  bool z = digitalRead(PIN_BTN_ZERO);
  if (lastZeroBtn == HIGH && z == LOW && (now - lastZeroPressMs > DEBOUNCE_MS)) {
    lastZeroPressMs = now;
    if (state == STATE_READY) {
      calibrateBaseline();
      setJewelColor(0, 120, 120); delay(180);
      setJewelColor(0, 30, 60);
    } else {
      Serial.println("[ZERO IGNORED] Release squeeze before zeroing.");
    }
  }
  lastZeroBtn = z;

  bool m = digitalRead(PIN_BTN_MODE);
  if (lastModeBtn == HIGH && m == LOW && (now - lastModePressMs > DEBOUNCE_MS)) {
    lastModePressMs = now;
    if (state == STATE_READY) {
      currentTargetIdx = (currentTargetIdx + 1) % NUM_TARGETS;
      Serial.print("[TARGET] "); Serial.println(TARGETS[currentTargetIdx].label);
    }
  }
  lastModeBtn = m;

  float effort = readEffortPercent();
  const TargetBand& active = TARGETS[currentTargetIdx];

  switch (state) {
    case STATE_READY:
      if (effort >= ONSET_THRESHOLD) {
        state = STATE_SQUEEZING;
        peakEffort = effort;
        squeezeStartMs = now;
        Serial.println("[SQUEEZE START]");
      }
      break;

    case STATE_SQUEEZING:
      if (effort > peakEffort) peakEffort = effort;
      showClassificationLED(classifyEffort(effort, active));

      Serial.print("Live Effort: "); Serial.print((int)effort);
      Serial.print("% | Peak so far: "); Serial.print((int)peakEffort);
      Serial.println("%");

      if (effort <= RELEASE_THRESHOLD) {
        unsigned long dur = now - squeezeStartMs;
        int cls = classifyEffort(peakEffort, active);
        totalReps++;
        showClassificationLED(cls);

        Serial.println("--------------------------------------------------");
        Serial.print("ATTEMPT #"); Serial.print(totalReps);
        Serial.print(" | Peak: "); Serial.print((int)peakEffort);
        Serial.print("% | Duration: "); Serial.print(dur); Serial.println(" ms");

        if (cls == 0) {
          successfulReps++;
          Serial.println("RESULT: GREEN -> PASS! Cleared gap cleanly.");
          currentTargetIdx = (currentTargetIdx + 1) % NUM_TARGETS;
        } else if (cls == -1) {
          Serial.println("RESULT: YELLOW (Too Low) -> NEAR MISS! Squeeze a bit more.");
        } else if (cls == -2) {
          Serial.println("RESULT: RED (Too Low) -> MISS! Squeeze firmer.");
        } else if (cls == 1) {
          Serial.println("RESULT: YELLOW (Too High) -> NEAR MISS! Slightly gentler.");
        } else {
          Serial.println("RESULT: RED (Too High) -> OVERSHOOT MISS! Hit upper bar.");
        }
        Serial.print("Score: "); Serial.print(successfulReps); Serial.print("/"); Serial.println(totalReps);
        Serial.println("--------------------------------------------------");

        resultShownMs = now;
        state = STATE_RESULT;
      }
      break;

    case STATE_RESULT:
      if (now - resultShownMs >= RESULT_HOLD_MS) {
        state = STATE_READY;
        setJewelColor(0, 30, 60);
      }
      break;
  }
  delay(20);
}
