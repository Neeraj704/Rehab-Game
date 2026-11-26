/*
 * ============================================================================
 * Smart Therapy Ball (STB-R1) — VERSION 3: BATTERY PORTABLE + BLE WIRELESS (HX710B)
 * ============================================================================
 * Designed specifically for Didi's two battery options shown in photo:
 *   1. RECOMMENDED: 4xAA Battery Holder (6.0V Alkaline or 4.8V NiMH) + 1N4007 Diode
 *      -> ~5.3V into ESP32 5V/VIN pin & 5V_SYS rail (safe & high-current!)
 *   2. ALTERNATIVE: Hi-Watt 9V (6F22) -> MUST pass through LM7805 / 5V Buck Regulator!
 *      [NEVER connect 9V directly to ESP32 5V pin or Jewel — instant damage!]
 *
 * Dual Operating Modes in One Sketch:
 *   - Standalone Therapy Mode: Works on battery WITH ZERO LAPTOP!
 *     Flip HAS_NEOPIXEL_JEWEL to 1 (if wired) or 0 (uses onboard LED / optional 3 LEDs).
 *   - Wireless BLE + USB Serial Mode: Streams live HX710B JSON frames wirelessly
 *     over Bluetooth Low Energy (Nordic UART Service) to Chrome/Edge Laptop Game!
 *
 * CRITICAL SAFETY RULE:
 *   ALWAYS UNPLUG J_PWR (Battery Jumper) and switch SW3 OFF BEFORE plugging
 *   Micro-USB into your laptop! Never power ESP32 from Battery AND USB together!
 *
 * Libraries Needed:
 *   - Built-in ESP32 BLE stack (BLEDevice.h)
 *   - Adafruit NeoPixel (only used when HAS_NEOPIXEL_JEWEL == 1)
 * Board: "ESP32 Dev Module" | Partition Scheme: "Default" or "Minimal SPIFFS"
 * ============================================================================
 */

#include <Arduino.h>
#include <BLEDevice.h>
#include <BLEServer.h>
#include <BLEUtils.h>
#include <BLE2902.h>

// Set to 1 if Jewel is attached, 0 if testing battery portable mode WITHOUT Jewel!
#define HAS_NEOPIXEL_JEWEL 1

#if HAS_NEOPIXEL_JEWEL
#include <Adafruit_NeoPixel.h>
#endif

// -------------------- Hardware Pins --------------------
constexpr int PIN_HX_OUT      = 32; // J2.07
constexpr int PIN_HX_SCK      = 33; // J2.08
constexpr int PIN_LED_DATA    = 18; // J3.09 -> U3 -> 330 Ohm -> Jewel DIN
constexpr int PIN_BTN_ZERO    = 26; // J2.10 (SW1)
constexpr int PIN_BTN_PAUSE   = 27; // J2.11 (SW2)
constexpr int PIN_ONBOARD_LED = 2;
constexpr int NUM_PIXELS      = 7;

// Keep low brightness on battery / before C2 1000 uF capacitor arrives
constexpr uint8_t MAX_LED_BRIGHTNESS = 25;

#if HAS_NEOPIXEL_JEWEL
Adafruit_NeoPixel jewel(NUM_PIXELS, PIN_LED_DATA, NEO_GRB + NEO_KHZ800);
#endif

// -------------------- Nordic UART BLE Service UUIDs --------------------
#define NUS_SERVICE_UUID "6e400001-b5a3-f393-e0a9-e50e24dcca9e"
#define NUS_RX_CHAR_UUID "6e400002-b5a3-f393-e0a9-e50e24dcca9e"
#define NUS_TX_CHAR_UUID "6e400003-b5a3-f393-e0a9-e50e24dcca9e"

BLECharacteristic* pTxChar = nullptr;
bool bleClientConnected = false;

// -------------------- Calibration & Gameplay --------------------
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

void emitLine(const char* line) {
  Serial.println(line);
  if (bleClientConnected && pTxChar != nullptr) {
    // BLE packets are best kept compact and newline-terminated
    String msg = String(line) + "\n";
    pTxChar->setValue((uint8_t*)msg.c_str(), msg.length());
    pTxChar->notify();
  }
}

// Forward declarations for BLE RX callbacks
bool captureBaseline();

class ServerCallbacks : public BLEServerCallbacks {
  void onConnect(BLEServer*) override    { bleClientConnected = true; }
  void onDisconnect(BLEServer* s) override { bleClientConnected = false; s->getAdvertising()->start(); }
};

class RxCallbacks : public BLECharacteristicCallbacks {
  void onWrite(BLECharacteristic* c) override {
    String val = c->getValue();
    if (val.length() > 0 && (val[0] == 'z' || val[0] == 'Z')) {
      if (sensorOk && (state == STATE_READY || state == STATE_PAUSED)) captureBaseline();
    } else if (val.length() > 0 && (val[0] == 'n' || val[0] == 'N')) {
      targetIdx = (targetIdx + 1) % NUM_TARGETS;
    }
  }
};

// -------------------- Visual Indicators --------------------
void setVisualStatus(int cls, bool fault, bool paused, bool ready) {
  if (fault)       digitalWrite(PIN_ONBOARD_LED, (millis() / 120) % 2);
  else if (paused) digitalWrite(PIN_ONBOARD_LED, LOW);
  else if (ready)  digitalWrite(PIN_ONBOARD_LED, (millis() % 1800) < 120 ? HIGH : LOW);
  else             digitalWrite(PIN_ONBOARD_LED, (cls == 0) ? HIGH : ((millis() / 200) % 2));

#if HAS_NEOPIXEL_JEWEL
  if (fault) {
    jewel.clear(); jewel.setPixelColor(0, jewel.Color(170, 0, 120)); jewel.show();
  } else if (paused) {
    jewel.clear(); jewel.setPixelColor(0, jewel.Color(45, 45, 45)); jewel.show();
  } else if (ready) {
    for (int i = 0; i < NUM_PIXELS; i++) jewel.setPixelColor(i, jewel.Color(0, 28, 65));
    jewel.show();
  } else if (cls == 0) {
    for (int i = 0; i < NUM_PIXELS; i++) jewel.setPixelColor(i, jewel.Color(0, 220, 40));
    jewel.show();
  } else if (cls == -1 || cls == 1) {
    for (int i = 0; i < NUM_PIXELS; i++) jewel.setPixelColor(i, (i % 2 == 0) ? jewel.Color(235, 165, 0) : 0);
    jewel.show();
  } else {
    for (int i = 0; i < NUM_PIXELS; i++) jewel.setPixelColor(i, jewel.Color(235, 20, 20));
    jewel.show();
  }
#endif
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
  for (int p = 0; p < 3; p++) {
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
    if (readHX710BRaw(val)) { sum += val; valid++; }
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

void setup() {
  Serial.begin(115200);
  delay(200);

  pinMode(PIN_HX_OUT, INPUT);
  pinMode(PIN_HX_SCK, OUTPUT);
  digitalWrite(PIN_HX_SCK, LOW);
  pinMode(PIN_BTN_ZERO, INPUT_PULLUP);
  pinMode(PIN_BTN_PAUSE, INPUT_PULLUP);
  pinMode(PIN_ONBOARD_LED, OUTPUT);

#if HAS_NEOPIXEL_JEWEL
  jewel.begin();
  jewel.setBrightness(MAX_LED_BRIGHTNESS);
  jewel.clear();
  jewel.show();
#endif

  // Start BLE UART advertising ("STB-R1 TherapyBall")
  BLEDevice::init("STB-R1 TherapyBall");
  BLEServer* pServer = BLEDevice::createServer();
  pServer->setCallbacks(new ServerCallbacks());
  BLEService* pService = pServer->createService(NUS_SERVICE_UUID);
  pTxChar = pService->createCharacteristic(NUS_TX_CHAR_UUID, BLECharacteristic::PROPERTY_NOTIFY);
  pTxChar->addDescriptor(new BLE2902());
  BLECharacteristic* pRxChar = pService->createCharacteristic(NUS_RX_CHAR_UUID, BLECharacteristic::PROPERTY_WRITE);
  pRxChar->setCallbacks(new RxCallbacks());
  pService->start();
  BLEAdvertising* pAdv = BLEDevice::getAdvertising();
  pAdv->addServiceUUID(NUS_SERVICE_UUID);
  pAdv->setScanResponse(true);
  pAdv->start();

  if (!captureBaseline()) {
    sensorOk = false;
    state = STATE_FAULT;
    setVisualStatus(0, true, false, false);
    emitLine("{\"type\":\"status\",\"status\":\"fault\",\"reason\":\"hx710b_timeout\"}");
    return;
  }

  sensorOk = true;
  state = STATE_READY;
  setVisualStatus(0, false, false, true);
  char buf[180];
  snprintf(buf, sizeof(buf),
    "{\"type\":\"hello\",\"version\":\"V3_BATTERY_BLE\",\"sensor\":\"HX710B_40HZ\",\"jewel\":%s,\"target_id\":%lu}",
    HAS_NEOPIXEL_JEWEL ? "true" : "false", (unsigned long)TARGETS[targetIdx].id);
  emitLine(buf);
}

void loop() {
  unsigned long now = millis();

  bool zeroNow = digitalRead(PIN_BTN_ZERO);
  if (lastZeroBtn == HIGH && zeroNow == LOW && (now - lastZeroBtnMs > DEBOUNCE_MS)) {
    lastZeroBtnMs = now;
    if (sensorOk && (state == STATE_READY || state == STATE_PAUSED) && captureBaseline()) {
      emitLine("{\"type\":\"control_event\",\"event\":\"zero_accepted\"}");
    } else {
      emitLine("{\"type\":\"control_event\",\"event\":\"zero_rejected\"}");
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
      char buf[96];
      snprintf(buf, sizeof(buf), "{\"type\":\"control_event\",\"event\":\"target_changed\",\"target_id\":%lu}", (unsigned long)TARGETS[targetIdx].id);
      emitLine(buf);
    } else if (held >= 35) {
      if (state == STATE_PAUSED) {
        state = sensorOk ? STATE_READY : STATE_FAULT;
        emitLine("{\"type\":\"control_event\",\"event\":\"resumed\"}");
      } else if (state == STATE_READY || state == STATE_SQUEEZING) {
        state = STATE_PAUSED;
        setVisualStatus(0, false, true, false);
        emitLine("{\"type\":\"control_event\",\"event\":\"paused\"}");
      }
    }
  }
  lastPauseBtn = pauseNow;

  if (state == STATE_FAULT) {
    setVisualStatus(0, true, false, false);
    delay(40);
    return;
  }
  if (state == STATE_PAUSED) {
    delay(30);
    return;
  }
  if (now - lastSampleMs < SAMPLE_PERIOD_MS) return;
  lastSampleMs = now;

  int32_t rawCounts = 0;
  if (!readHX710BRaw(rawCounts)) {
    sensorOk = false;
    state = STATE_FAULT;
    emitLine("{\"type\":\"status\",\"status\":\"fault\",\"reason\":\"hx710b_read_timeout\"}");
    return;
  }

  int32_t deltaCounts = rawCounts - baselineCounts;
  if (deltaCounts < 0) deltaCounts = 0;
  float rawPct = ((float)deltaCounts / (float)fullScaleCounts) * 100.0f;
  if (rawPct > 100.0f) rawPct = 100.0f;

  smoothedEffort = (EMA_ALPHA * rawPct) + ((1.0f - EMA_ALPHA) * smoothedEffort);
  float estDeltaKpa = (smoothedEffort / 100.0f) * FULL_SCALE_KPA;
  sampleSeq++;

  char frame[190];
  snprintf(frame, sizeof(frame),
    "{\"type\":\"sample\",\"seq\":%lu,\"ms\":%lu,\"sensor\":\"HX710B\",\"delta_kpa\":%.2f,\"effort_pct\":%.1f,\"target_id\":%lu,\"force_n\":null}",
    (unsigned long)sampleSeq, now, estDeltaKpa, smoothedEffort, (unsigned long)TARGETS[targetIdx].id);
  emitLine(frame);

  const EffortTarget& activeTarget = TARGETS[targetIdx];
  switch (state) {
    case STATE_READY:
      setVisualStatus(0, false, false, true);
      if (smoothedEffort >= ONSET_EFFORT_PCT) {
        state = STATE_SQUEEZING;
        peakEffort = smoothedEffort;
        squeezeStartMs = now;
      }
      break;

    case STATE_SQUEEZING: {
      if (smoothedEffort > peakEffort) peakEffort = smoothedEffort;
      int liveCls = classifyEffort(smoothedEffort, activeTarget);
      setVisualStatus(liveCls, false, false, false);
      if (smoothedEffort <= RELEASE_EFFORT_PCT) {
        unsigned long durMs = now - squeezeStartMs;
        int finalCls = classifyEffort(peakEffort, activeTarget);
        attemptCount++;
        setVisualStatus(finalCls, false, false, false);
        snprintf(frame, sizeof(frame),
          "{\"type\":\"attempt\",\"attempt\":%lu,\"target_id\":%lu,\"peak_effort_pct\":%.1f,\"duration_ms\":%lu,\"outcome\":\"%s\"}",
          (unsigned long)attemptCount, (unsigned long)activeTarget.id, peakEffort, durMs, outcomeLabel(finalCls));
        emitLine(frame);
        resultShownMs = now;
        state = STATE_RECOVERY;
      }
      break;
    }

    case STATE_RECOVERY:
      if (now - resultShownMs >= RESULT_HOLD_MS) {
        state = STATE_READY;
        setVisualStatus(0, false, false, true);
      }
      break;

    default:
      break;
  }
}
