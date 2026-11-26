/*
 * ============================================================================
 * Smart Therapy Ball (STB-R1) — Tinkercad Circuit Simulation Firmware
 * ============================================================================
 * Board:        Arduino Uno R3 (Tinkercad Native Simulator)
 * Sensor Proxy: Force Sensor (FSR) on A0 with 10 kOhm pull-down to GND
 *               (Simulates the pneumatic MPRLS pressure sensor in Tinkercad)
 * LED Output:   NeoPixel Jewel (7 RGB LEDs) on Pin D6 via 330 Ohm resistor
 *               (Space reserved on 5V/GND rail for 1000 uF 10V cap C2)
 * Buttons:      SW1 (Pin D2 -> GND) = Zero / Tare Relaxed Baseline
 *               SW2 (Pin D3 -> GND) = Pause / Resume or Cycle Target Level
 *
 * Key Clinical & Gameplay Rules Preserved:
 *   1. Graded squeeze control: BOTH under-squeezing and over-squeezing MISS.
 *   2. Filtered peak evaluation AFTER release: passing briefly through Green
 *      while over-squeezing does NOT falsely pass the obstacle.
 *   3. Patient sees understandable color/direction cues (Red/Yellow/Green),
 *      NOT raw ADC counts or engineering Newton thresholds.
 * ============================================================================
 */

#include <Adafruit_NeoPixel.h>

// -------------------- Pin Definitions --------------------
const int PIN_SENSOR   = A0;  // Analog squeeze input (FSR + 10k divider)
const int PIN_NEOPIXEL = 6;   // Data out -> 330 Ohm -> NeoPixel Jewel DIN
const int PIN_BTN_ZERO = 2;   // SW1: Tare relaxed baseline (INPUT_PULLUP)
const int PIN_BTN_MODE = 3;   // SW2: Cycle target height / Pause (INPUT_PULLUP)

const int NUM_PIXELS   = 7;   // 7-LED NeoPixel Jewel (1 center + 6 ring)

// Keep brightness safe for bench testing before 1000 uF C2 cap arrives
const uint8_t LED_BRIGHTNESS = 40; // Range 0..255

Adafruit_NeoPixel jewel(NUM_PIXELS, PIN_NEOPIXEL, NEO_GRB + NEO_KHZ800);

// -------------------- Exercise Target Configuration --------------------
// Internal relative effort scale: 0 (relaxed) to 100 (full squeeze)
struct TargetBand {
  const char* label;
  float lower;       // Accepted minimum (L)
  float upper;       // Accepted maximum (U)
  float nearMargin;  // Yellow near-miss margin (M) outside [L, U]
};

const TargetBand TARGETS[] = {
  { "Gentle Gap (Low)",   25.0f, 40.0f, 10.0f },
  { "Medium Gap (Mid)",   45.0f, 65.0f, 10.0f },
  { "Firm Gap (High)",    68.0f, 85.0f, 10.0f }
};
const int NUM_TARGETS = sizeof(TARGETS) / sizeof(TARGETS[0]);
int currentTargetIdx = 1; // Start at Medium Gap

// -------------------- Event State Machine --------------------
enum SqueezeState {
  STATE_READY,      // Ball relaxed, waiting for squeeze
  STATE_SQUEEZING,  // Active squeeze in progress, tracking peak
  STATE_RESULT,     // Completed squeeze evaluated, holding feedback briefly
  STATE_PAUSED      // Paused via SW2
};

SqueezeState state = STATE_READY;

// Thresholds with hysteresis so noise never triggers false repetitions
const float ONSET_THRESHOLD   = 8.0f;  // Effort >= 8 starts a squeeze
const float RELEASE_THRESHOLD = 4.0f;  // Effort <= 4 ends a squeeze

float baselineRaw     = 0.0f;
float smoothedRaw     = 0.0f;
float peakEffort      = 0.0f;
unsigned long squeezeStartMs  = 0;
unsigned long resultShownMs   = 0;
const unsigned long RESULT_HOLD_MS = 1200;

int totalReps      = 0;
int successfulReps = 0;

// Button debounce state
bool lastZeroBtn = HIGH;
bool lastModeBtn = HIGH;
unsigned long lastZeroPressMs = 0;
unsigned long lastModePressMs = 0;
const unsigned long DEBOUNCE_MS = 200;

// -------------------- Helper Functions --------------------
void setJewelColor(uint8_t r, uint8_t g, uint8_t b) {
  for (int i = 0; i < NUM_PIXELS; i++) {
    jewel.setPixelColor(i, jewel.Color(r, g, b));
  }
  jewel.show();
}

void showIdleBlue() {
  // Subtle dim blue/teal pulse to indicate "Ready, not squeezing"
  setJewelColor(0, 30, 60);
}

void showPausedAmber() {
  // Center LED dim white, ring off -> clearly distinct from active feedback
  jewel.clear();
  jewel.setPixelColor(0, jewel.Color(40, 40, 40));
  jewel.show();
}

// Classify an effort value against the active target [L, U] and margin M
// Returns: -2 (Red Low), -1 (Yellow Low), 0 (Green Match), +1 (Yellow High), +2 (Red High)
int classifyEffort(float effort, const TargetBand& t) {
  if (effort >= t.lower && effort <= t.upper) {
    return 0; // GREEN: Inside target gap
  }
  if (effort < t.lower) {
    return (effort >= (t.lower - t.nearMargin)) ? -1 : -2;
  }
  return (effort <= (t.upper + t.nearMargin)) ? 1 : 2;
}

void showClassificationLED(int cls) {
  if (cls == 0) {
    setJewelColor(0, 220, 40);      // GREEN: In target band
  } else if (cls == -1 || cls == 1) {
    setJewelColor(230, 160, 0);     // YELLOW: Near miss (close to band)
  } else {
    setJewelColor(230, 20, 20);     // RED: Farther outside band
  }
}

float readEffortPercent() {
  // Average 4 fast ADC reads to reduce jitter
  long sum = 0;
  for (int i = 0; i < 4; i++) {
    sum += analogRead(PIN_SENSOR);
    delay(2);
  }
  float raw = sum / 4.0f;

  // Exponential Moving Average (EMA) low-pass filter
  smoothedRaw = (0.35f * raw) + (0.65f * smoothedRaw);

  float delta = smoothedRaw - baselineRaw;
  if (delta < 0.0f) delta = 0.0f;

  // Map usable sensor delta (0..850 ADC counts) to 0..100 relative effort
  float span = 850.0f - baselineRaw;
  if (span < 100.0f) span = 100.0f;
  float effort = (delta / span) * 100.0f;
  if (effort > 100.0f) effort = 100.0f;
  return effort;
}

void calibrateBaseline() {
  long sum = 0;
  for (int i = 0; i < 16; i++) {
    sum += analogRead(PIN_SENSOR);
    delay(5);
  }
  baselineRaw = sum / 16.0f;
  smoothedRaw = baselineRaw;
  Serial.print("[ZERO] Relaxed baseline calibrated (ADC=");
  Serial.print((int)baselineRaw);
  Serial.println(")");
}

// -------------------- Setup --------------------
void setup() {
  Serial.begin(115200);

  pinMode(PIN_BTN_ZERO, INPUT_PULLUP);
  pinMode(PIN_BTN_MODE, INPUT_PULLUP);

  jewel.begin();
  jewel.setBrightness(LED_BRIGHTNESS);
  jewel.clear();
  jewel.show(); // Explicitly clear latched pixels on boot

  calibrateBaseline();
  showIdleBlue();

  Serial.println("=== Smart Therapy Ball (STB-R1) Tinkercad Simulation Ready ===");
  Serial.print("Active Target: ");
  Serial.println(TARGETS[currentTargetIdx].label);
  Serial.println("Squeeze and release the Force Sensor to attempt the gap.");
}

// -------------------- Main Loop --------------------
void loop() {
  unsigned long now = millis();

  // 1. Handle SW1 (Zero / Tare Baseline) — only allowed when relaxed
  bool zeroReading = digitalRead(PIN_BTN_ZERO);
  if (lastZeroBtn == HIGH && zeroReading == LOW && (now - lastZeroPressMs > DEBOUNCE_MS)) {
    lastZeroPressMs = now;
    if (state == STATE_READY || state == STATE_PAUSED) {
      calibrateBaseline();
      setJewelColor(0, 120, 120); // Brief cyan flash confirms zero
      delay(200);
      if (state == STATE_PAUSED) showPausedAmber(); else showIdleBlue();
    } else {
      Serial.println("[ZERO IGNORED] Release the ball completely before zeroing.");
    }
  }
  lastZeroBtn = zeroReading;

  // 2. Handle SW2 (Cycle Target Band / Pause)
  bool modeReading = digitalRead(PIN_BTN_MODE);
  if (lastModeBtn == HIGH && modeReading == LOW && (now - lastModePressMs > DEBOUNCE_MS)) {
    lastModePressMs = now;
    if (state == STATE_PAUSED) {
      state = STATE_READY;
      showIdleBlue();
      Serial.println("[RESUME] Session resumed.");
    } else if (state == STATE_READY) {
      currentTargetIdx = (currentTargetIdx + 1) % NUM_TARGETS;
      Serial.print("[TARGET CHANGED] ");
      Serial.println(TARGETS[currentTargetIdx].label);
      if (currentTargetIdx == 0) {
        // Long/cycle back optionally shows status
      }
    }
  }
  lastModeBtn = modeReading;

  if (state == STATE_PAUSED) {
    delay(30);
    return;
  }

  // 3. Read filtered squeeze effort
  float effort = readEffortPercent();
  const TargetBand& activeTarget = TARGETS[currentTargetIdx];

  // 4. State Machine: Collect -> Compute -> Communicate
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
      // Track maximum filtered effort during this single squeeze
      if (effort > peakEffort) {
        peakEffort = effort;
      }

      // Live guidance color while squeezing (NOT final pass yet!)
      showClassificationLED(classifyEffort(effort, activeTarget));

      // Print live effort bar to Serial Monitor
      Serial.print("Live Effort: ");
      Serial.print((int)effort);
      Serial.print("% | Peak so far: ");
      Serial.print((int)peakEffort);
      Serial.println("%");

      // Wait for complete release before finalizing outcome
      if (effort <= RELEASE_THRESHOLD) {
        unsigned long durationMs = now - squeezeStartMs;
        int finalCls = classifyEffort(peakEffort, activeTarget);
        totalReps++;

        showClassificationLED(finalCls);
        Serial.println("--------------------------------------------------");
        Serial.print("ATTEMPT #"); Serial.print(totalReps);
        Serial.print(" | Target: "); Serial.print(activeTarget.label);
        Serial.print(" | Peak Effort: "); Serial.print((int)peakEffort); Serial.print("%");
        Serial.print(" | Duration: "); Serial.print(durationMs); Serial.println(" ms");

        if (finalCls == 0) {
          successfulReps++;
          Serial.println("RESULT: GREEN -> PASS! Character clears the gap!");
          // Advance automatically to next target on success
          currentTargetIdx = (currentTargetIdx + 1) % NUM_TARGETS;
          Serial.print("Next Target: ");
          Serial.println(TARGETS[currentTargetIdx].label);
        } else if (finalCls == -1) {
          Serial.println("RESULT: YELLOW (Too Low) -> NEAR MISS! A little more squeeze. Retry same gap.");
        } else if (finalCls == -2) {
          Serial.println("RESULT: RED (Too Low) -> MISS! Squeeze firmer. Retry same gap.");
        } else if (finalCls == 1) {
          Serial.println("RESULT: YELLOW (Too High) -> NEAR MISS! A little gentler. Retry same gap.");
        } else {
          Serial.println("RESULT: RED (Too High) -> OVERSHOOT MISS! Hit upper barrier. Retry same gap.");
        }

        Serial.print("Session Score: ");
        Serial.print(successfulReps);
        Serial.print(" / ");
        Serial.println(totalReps);
        Serial.println("--------------------------------------------------");

        resultShownMs = now;
        state = STATE_RESULT;
      }
      break;

    case STATE_RESULT:
      if (now - resultShownMs >= RESULT_HOLD_MS) {
        showIdleBlue();
        state = STATE_READY;
      }
      break;
  }

  delay(25); // ~40 Hz sample loop
}
