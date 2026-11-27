/*
 * ============================================================================
 * Smart Therapy Ball (STB-R1) — V1b: ARDUINO UNO + HX710B PHYSICAL SKETCH
 * ============================================================================
 * Use this sketch ONLY if you are physically wiring an ARDUINO UNO (or Nano)
 * to the HX710B (0-40 kPa) pressure module!
 * (If using ESP32-DevKitC V4, use V1_esp32_hx710b_usb_minimal.ino and select
 *  Tools -> Board -> ESP32 Dev Module.)
 *
 * Exact Arduino Uno Wiring:
 *   HX710B VCC  -> Uno 5V
 *   HX710B GND  -> Uno GND
 *   HX710B OUT  -> Uno Pin D4
 *   HX710B SCK  -> Uno Pin D5
 *   SW1 (Zero)  -> Uno Pin D2 -> GND (optional pushbutton)
 *   SW2 (Pause) -> Uno Pin D3 -> GND (optional pushbutton)
 *
 * Streams identical JSON telemetry at 115200 baud for game/index.html!
 * ============================================================================
 */

#include <Arduino.h>

const int PIN_HX_OUT    = 4;   // HX710B DOUT
const int PIN_HX_SCK    = 5;   // HX710B PD_SCK
const int PIN_BTN_ZERO  = 2;   // SW1 Zero
const int PIN_BTN_PAUSE = 3;   // SW2 Pause / Target
const int PIN_STATUS_LED = 13; // Built-in Uno LED

const float FULL_SCALE_KPA          = 12.0f;
const long  DEFAULT_SPAN_COUNTS     = 2200000L;
const float EMA_ALPHA               = 0.35f;
const unsigned long SAMPLE_PERIOD_MS = 25;
const unsigned long HX_TIMEOUT_MS    = 180;
const unsigned long RESULT_HOLD_MS   = 1000;
const unsigned long DEBOUNCE_MS      = 180;

const float ONSET_EFFORT_PCT   = 7.0f;
const float RELEASE_EFFORT_PCT = 3.5f;

struct EffortTarget {
  unsigned long id;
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
const int NUM_TARGETS = sizeof(TARGETS) / sizeof(TARGETS[0]);
int targetIdx = 1;

enum SessionState { STATE_FAULT, STATE_READY, STATE_SQUEEZING, STATE_RECOVERY, STATE_PAUSED };
SessionState state = STATE_READY;

long  baselineCounts  = 0;
long  fullScaleCounts = DEFAULT_SPAN_COUNTS;
float smoothedEffort  = 0.0f;
float peakEffort      = 0.0f;

unsigned long sampleSeq     = 0;
unsigned long attemptCount  = 0;
unsigned long lastSampleMs   = 0;
unsigned long squeezeStartMs = 0;
unsigned long resultShownMs  = 0;
unsigned long lastZeroBtnMs  = 0;
unsigned long pausePressMs   = 0;
bool lastZeroBtn  = HIGH;
bool lastPauseBtn = HIGH;
bool sensorOk     = false;

bool readHX710BRaw(long& outCounts) {
  unsigned long waitStart = millis();
  while (digitalRead(PIN_HX_OUT) == HIGH) {
    if (millis() - waitStart > HX_TIMEOUT_MS) return false;
  }

  unsigned long raw = 0;
  noInterrupts();
  for (int i = 0; i < 24; i++) {
    digitalWrite(PIN_HX_SCK, HIGH);
    delayMicroseconds(2);
    raw = (raw << 1) | (digitalRead(PIN_HX_OUT) ? 1UL : 0UL);
    digitalWrite(PIN_HX_SCK, LOW);
    delayMicroseconds(2);
  }
  for (int p = 0; p < 3; p++) { // 27 pulses = 40 Hz differential pressure
    digitalWrite(PIN_HX_SCK, HIGH);
    delayMicroseconds(2);
    digitalWrite(PIN_HX_SCK, LOW);
    delayMicroseconds(2);
  }
  interrupts();

  if (raw & 0x800000UL) raw |= 0xFF000000UL;
  outCounts = (long)raw;
  return true;
}

bool captureBaseline() {
  double sum = 0.0;
  int valid = 0;
  for (int i = 0; i < 16; i++) {
    long val = 0;
    if (readHX710BRaw(val)) { sum += (double)val; valid++; }
    delay(28);
  }
  if (valid < 8) return false;
  baselineCounts = (long)(sum / valid);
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
  Serial.println("{\"type\":\"status\",\"status\":\"calibrating\",\"msg\":\"Squeeze firmly once over 2.5 seconds...\"}");
  long maxDelta = 0;
  unsigned long t0 = millis();
  while (millis() - t0 < 2500) {
    long raw = 0;
    if (readHX710BRaw(raw)) {
      long d = raw - baselineCounts;
      if (d > maxDelta) maxDelta = d;
    }
    digitalWrite(PIN_STATUS_LED, (millis() / 80) % 2);
    delay(25);
  }
  if (maxDelta > 150000L) {
    fullScaleCounts = maxDelta;
    Serial.print("{\"type\":\"status\",\"status\":\"calibrated\",\"full_scale_counts\":");
    Serial.print(fullScaleCounts);
    Serial.println("}");
  }
  digitalWrite(PIN_STATUS_LED, LOW);
}

void setup() {
  Serial.begin(115200);
  delay(200);

  pinMode(PIN_HX_OUT, INPUT);
  pinMode(PIN_HX_SCK, OUTPUT);
  digitalWrite(PIN_HX_SCK, LOW);
  pinMode(PIN_BTN_ZERO, INPUT_PULLUP);
  pinMode(PIN_BTN_PAUSE, INPUT_PULLUP);
  pinMode(PIN_STATUS_LED, OUTPUT);

  if (!captureBaseline()) {
    sensorOk = false;
    state = STATE_FAULT;
    Serial.println("{\"type\":\"status\",\"status\":\"fault\",\"reason\":\"hx710b_timeout_check_wires\"}");
    return;
  }

  sensorOk = true;
  state = STATE_READY;
  Serial.print("{\"type\":\"hello\",\"version\":\"V1B_UNO_USB\",\"sensor\":\"HX710B_40HZ\",\"baseline_counts\":");
  Serial.print(baselineCounts);
  Serial.print(",\"target_id\":");
  Serial.print(TARGETS[targetIdx].id);
  Serial.println("}");
}

void loop() {
  unsigned long now = millis();

  if (Serial.available()) {
    char cmd = Serial.read();
    if ((cmd == 'z' || cmd == 'Z') && sensorOk && (state == STATE_READY || state == STATE_PAUSED) && captureBaseline()) {
      Serial.print("{\"type\":\"control_event\",\"event\":\"zero_accepted\",\"baseline_counts\":");
      Serial.print(baselineCounts);
      Serial.println("}");
    } else if ((cmd == 'c' || cmd == 'C') && sensorOk && state == STATE_READY) {
      runInteractiveSpanCalibration();
    } else if (cmd == 'n' || cmd == 'N') {
      targetIdx = (targetIdx + 1) % NUM_TARGETS;
    }
  }

  bool zeroNow = digitalRead(PIN_BTN_ZERO);
  if (lastZeroBtn == HIGH && zeroNow == LOW && (now - lastZeroBtnMs > DEBOUNCE_MS)) {
    lastZeroBtnMs = now;
    if (sensorOk && (state == STATE_READY || state == STATE_PAUSED) && captureBaseline()) {
      Serial.print("{\"type\":\"control_event\",\"event\":\"zero_accepted\",\"baseline_counts\":");
      Serial.print(baselineCounts);
      Serial.println("}");
    }
  }
  lastZeroBtn = zeroNow;

  bool pauseNow = digitalRead(PIN_BTN_PAUSE);
  if (lastPauseBtn == HIGH && pauseNow == LOW) {
    pausePressMs = now;
  } else if (lastPauseBtn == LOW && pauseNow == HIGH) {
    unsigned long held = now - pausePressMs;
    if (held >= 800) {
      targetIdx = (targetIdx + 1) % NUM_TARGETS;
    } else if (held >= 35) {
      if (state == STATE_PAUSED) state = sensorOk ? STATE_READY : STATE_FAULT;
      else if (state == STATE_READY || state == STATE_SQUEEZING) state = STATE_PAUSED;
    }
  }
  lastPauseBtn = pauseNow;

  if (state == STATE_FAULT) {
    digitalWrite(PIN_STATUS_LED, (now / 120) % 2);
    static unsigned long lastRetry = 0;
    if (now - lastRetry > 500) {
      lastRetry = now;
      long probe = 0;
      if (readHX710BRaw(probe) && captureBaseline()) {
        sensorOk = true;
        state = STATE_READY;
      }
    }
    return;
  }

  if (state == STATE_PAUSED) {
    digitalWrite(PIN_STATUS_LED, LOW);
    delay(20);
    return;
  }

  if (now - lastSampleMs < SAMPLE_PERIOD_MS) return;
  lastSampleMs = now;

  long rawCounts = 0;
  if (!readHX710BRaw(rawCounts)) {
    sensorOk = false;
    state = STATE_FAULT;
    Serial.println("{\"type\":\"status\",\"status\":\"fault\",\"reason\":\"hx710b_read_timeout\"}");
    return;
  }

  long deltaCounts = rawCounts - baselineCounts;
  if (deltaCounts < 0) deltaCounts = 0;

  float rawPct = ((float)deltaCounts / (float)fullScaleCounts) * 100.0f;
  if (rawPct > 100.0f) rawPct = 100.0f;
  smoothedEffort = (EMA_ALPHA * rawPct) + ((1.0f - EMA_ALPHA) * smoothedEffort);
  float estDeltaKpa = (smoothedEffort / 100.0f) * FULL_SCALE_KPA;
  sampleSeq++;

  Serial.print("{\"type\":\"sample\",\"seq\":"); Serial.print(sampleSeq);
  Serial.print(",\"ms\":"); Serial.print(now);
  Serial.print(",\"sensor\":\"HX710B_UNO\",\"raw_counts\":"); Serial.print(rawCounts);
  Serial.print(",\"delta_counts\":"); Serial.print(deltaCounts);
  Serial.print(",\"delta_kpa\":"); Serial.print(estDeltaKpa, 2);
  Serial.print(",\"effort_pct\":"); Serial.print(smoothedEffort, 1);
  Serial.print(",\"target_id\":"); Serial.print(TARGETS[targetIdx].id);
  Serial.println(",\"force_n\":null}");

  const EffortTarget& activeTarget = TARGETS[targetIdx];
  switch (state) {
    case STATE_READY:
      digitalWrite(PIN_STATUS_LED, (now % 1800) < 120 ? HIGH : LOW);
      if (smoothedEffort >= ONSET_EFFORT_PCT) {
        state = STATE_SQUEEZING;
        peakEffort = smoothedEffort;
        squeezeStartMs = now;
      }
      break;

    case STATE_SQUEEZING: {
      if (smoothedEffort > peakEffort) peakEffort = smoothedEffort;
      int liveCls = classifyEffort(smoothedEffort, activeTarget);
      digitalWrite(PIN_STATUS_LED, (liveCls == 0) ? HIGH : ((now / 220) % 2));
      if (smoothedEffort <= RELEASE_EFFORT_PCT) {
        unsigned long durMs = now - squeezeStartMs;
        int finalCls = classifyEffort(peakEffort, activeTarget);
        attemptCount++;
        Serial.print("{\"type\":\"attempt\",\"attempt\":"); Serial.print(attemptCount);
        Serial.print(",\"target_id\":"); Serial.print(activeTarget.id);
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
      if (now - resultShownMs >= RESULT_HOLD_MS) state = STATE_READY;
      break;

    default:
      break;
  }
}
