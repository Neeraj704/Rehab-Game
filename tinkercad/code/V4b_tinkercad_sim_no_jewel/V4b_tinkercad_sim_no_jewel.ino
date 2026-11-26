/*
 * ============================================================================
 * Smart Therapy Ball (STB-R1) — VERSION 4b: TINKERCAD SIMULATION (NO JEWEL / 3 LEDs)
 * ============================================================================
 * Built for Tinkercad & emergency bench demos when NO NeoPixel Jewel is available!
 * Uses 3 ordinary discrete 5mm LEDs (Red, Yellow, Green) with 220 Ohm resistors:
 *   - D9  -> 220 Ohm -> Red LED    (Miss / Overshoot)
 *   - D10 -> 220 Ohm -> Yellow LED (Near Miss)
 *   - D11 -> 220 Ohm -> Green LED  (Pass inside gap!)
 *   - A0  <- Force Sensor + 10 kOhm pull-down (HX710B squeeze proxy)
 *   - D2  <- SW1 (Zero / Tare), D3 <- SW2 (Cycle Target Band)
 *
 * Zero external libraries required! Compiles everywhere out of the box!
 * ============================================================================
 */

const int PIN_SENSOR     = A0;
const int PIN_BTN_ZERO   = 2;
const int PIN_BTN_MODE   = 3;
const int PIN_LED_RED    = 9;
const int PIN_LED_YELLOW = 10;
const int PIN_LED_GREEN  = 11;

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

void setRYG(bool r, bool y, bool g) {
  digitalWrite(PIN_LED_RED,    r ? HIGH : LOW);
  digitalWrite(PIN_LED_YELLOW, y ? HIGH : LOW);
  digitalWrite(PIN_LED_GREEN,  g ? HIGH : LOW);
}

int classifyEffort(float effort, const TargetBand& t) {
  if (effort >= t.lower && effort <= t.upper) return 0;
  if (effort < t.lower) return (effort >= (t.lower - t.nearMargin)) ? -1 : -2;
  return (effort <= (t.upper + t.nearMargin)) ? 1 : 2;
}

void showClassificationRYG(int cls) {
  if (cls == 0)                 setRYG(false, false, true);  // GREEN
  else if (cls == -1 || cls == 1) setRYG(false, true,  false); // YELLOW
  else                          setRYG(true,  false, false); // RED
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
  Serial.print("[ZERO] Baseline calibrated (ADC=");
  Serial.print((int)baselineRaw);
  Serial.println(")");
}

void setup() {
  Serial.begin(115200);
  pinMode(PIN_BTN_ZERO, INPUT_PULLUP);
  pinMode(PIN_BTN_MODE, INPUT_PULLUP);
  pinMode(PIN_LED_RED, OUTPUT);
  pinMode(PIN_LED_YELLOW, OUTPUT);
  pinMode(PIN_LED_GREEN, OUTPUT);

  calibrateBaseline();
  setRYG(false, false, false);

  Serial.println("=== STB-R1 Tinkercad Simulation (NO Jewel / 3-LED Version) Ready ===");
  Serial.print("Target: "); Serial.println(TARGETS[currentTargetIdx].label);
}

void loop() {
  unsigned long now = millis();

  bool z = digitalRead(PIN_BTN_ZERO);
  if (lastZeroBtn == HIGH && z == LOW && (now - lastZeroPressMs > DEBOUNCE_MS)) {
    lastZeroPressMs = now;
    if (state == STATE_READY) {
      calibrateBaseline();
      setRYG(true, true, true); delay(150); setRYG(false, false, false);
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
      showClassificationRYG(classifyEffort(effort, active));

      Serial.print("Live Effort: "); Serial.print((int)effort);
      Serial.print("% | Peak so far: "); Serial.print((int)peakEffort);
      Serial.println("%");

      if (effort <= RELEASE_THRESHOLD) {
        unsigned long dur = now - squeezeStartMs;
        int cls = classifyEffort(peakEffort, active);
        totalReps++;
        showClassificationRYG(cls);

        Serial.println("--------------------------------------------------");
        Serial.print("ATTEMPT #"); Serial.print(totalReps);
        Serial.print(" | Peak: "); Serial.print((int)peakEffort);
        Serial.print("% | Duration: "); Serial.print(dur); Serial.println(" ms");

        if (cls == 0) {
          successfulReps++;
          Serial.println("RESULT: GREEN -> PASS! Gap cleared.");
          currentTargetIdx = (currentTargetIdx + 1) % NUM_TARGETS;
        } else if (cls == -1 || cls == 1) {
          Serial.println(cls < 0 ? "RESULT: YELLOW -> NEAR MISS (Too Low)." : "RESULT: YELLOW -> NEAR MISS (Too High).");
        } else {
          Serial.println(cls < 0 ? "RESULT: RED -> MISS (Too Low)." : "RESULT: RED -> OVERSHOOT MISS (Too High).");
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
        setRYG(false, false, false);
      }
      break;
  }
  delay(20);
}
