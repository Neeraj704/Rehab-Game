# Friday Viva & Assignment Defense Guide (Khan Sir Marking Prep)

Tailored specifically to the 5 evaluation points in your class notice:
1. **Hi-fidelity prototype**
2. **Workflow & circuit**
3. **Design sketches**
4. **Line-by-line code understanding** *(so you can explain every line and prove it is your own engineering, not blind AI output)*
5. **Component justification** *(WHAT each component is and WHY you chose it)*

---

## 1. Quick Checklist — What to Carry on Friday

- [ ] **Tinkercad Circuit (Live Simulation on Laptop):** Built from [Diagram 01](diagrams/previews/01-tinkercad-simulatable-arduino-breadboard.png) with [tinkercad_simulation.ino](code/tinkercad_simulation.ino) running live in browser + Serial Monitor open.
- [ ] **Physical Breadboard Prototype (or Partial Bench Build):** Wired per [Diagram 02](diagrams/previews/02-physical-esp32-breadboard-layout.png) with `10 kΩ R2` installed and `C2` (`1000 µF`) slot clearly marked *"arriving 30th"*.
- [ ] **System Workflow & Architecture Diagrams:** Print or keep open [08-sensing-game-feedback.png](../diagrams/previews/08-sensing-game-feedback.png) (`Collect → Compute → Communicate`) and [02-ball-cross-section.png](../diagrams/previews/02-ball-cross-section.png).
- [ ] **Design Sketches & Presentation:** Original 21-slide PDF [Smart Hand Rehabilitation Game.pdf](../Smart%20Hand%20Rehabilitation%20Game.pdf) + pneumatic & gap-game design sketches (explain **why** you changed from flat FSR → pneumatic core, and ground jump → Flappy-Bird-style upper/lower gap!).

---

## 2. "What is this component & WHY did you use it?" (Rapid Viva Answers)

| Component | WHAT it is | WHY we used it (and NOT the cheaper/common alternative) |
| --- | --- | --- |
| **ESP32-DevKitC V4 (38-pin)** | Dual-core 3.3 V microcontroller with built-in Wi-Fi, BLE, and USB-UART bridge | Supports **both** wired USB Serial (`115200` baud) for bench testing and **wireless BLE** for portable hand therapy. We specifically chose the **38-pin DevKitC V4** instead of 30-pin clones so power/I²C/GPIO pins match our schematic. |
| **Adafruit MPRLS (0–25 PSI, I²C `0x18`)** | Ported digital air-pressure sensor with a `2.5 mm` stainless tube port and 24-bit ADC | **Two big reasons:** (1) A flat FSR suffers from directional error—if the patient squeezes from the side instead of the sensor face, 20 N can read as 5 N. An **airtight pneumatic bladder** connected to a ported pressure sensor transmits pressure from *any* grip direction. (2) A weather barometer like **BME280** clips/loses its full-accuracy spec above `~1100 hPa` (`~8.7 kPa` above room pressure), whereas MPRLS reads `0–25 PSI` (`~172 kPa`), giving `~71 kPa` of headroom! |
| **TI SN74AHCT125N (DIP-14)** | Quad bus buffer / unidirectional 3.3 V → 5 V logic level shifter | ESP32 outputs **3.3 V** logic on `GPIO18`, while WS2812B/NeoPixel LEDs run at **5 V** and reliably expect `> 3.5 V` (`0.7 × VCC`) for logic HIGH. `SN74AHCT125N` runs at `5 V` and accepts TTL `2.0 V` as HIGH (`VIH min = 2.0 V`), cleanly boosting `3.3 V → 5.0 V` at 800 kHz NeoPixel speed. *(Cheap I²C MOSFET shifters are too slow for 800 kHz NeoPixels!)* |
| **7-LED NeoPixel Jewel (WS2812B)** | 23 mm round PCB with 7 individually addressable RGB LEDs (`PWR`, `GND`, `IN`, `OUT`) | Gives immediate physical **Green (target), Yellow (near miss), Red (outside range)** feedback under a small neck diffuser without wrapping a rigid LED strip around the soft squeeze surface. Needs only **1 data pin** instead of 3 separate PWM pins + 3 resistors. |
| **`R1 = 330 Ω` Resistor** | Quarter-watt current-limiting / impedance-matching series resistor | Placed right at the Jewel `DIN` pad to dampen ringing/reflections on the 800 kHz data line and protect the first WS2812B LED chip from voltage spikes. |
| **`R2 = 10 kΩ` Resistor** *(updated from `100 kΩ`)* | Pull-down resistor between `U3 Pin 2 (1A)` and `GND` | When the ESP32 resets or boots, `GPIO18` briefly floats high-impedance (`tri-state`). Without `R2`, noise could cause the LEDs to flash randomly. `10 kΩ` holds `1A` firmly LOW (`0 V`), and draws only `0.33 mA` (`3.3 V / 10 kΩ`) when active. |
| **`C1 = 100 nF` Ceramic Cap** | High-frequency decoupling capacitor across `U3 VCC (pin 14)` and `GND (pin 7)` | Absorbs fast switching current spikes inside the `SN74AHCT125N` buffer chip so its 5 V logic output stays clean. |
| **`C2 = 1000 µF 10 V` Cap** *(space reserved until 30th)* | Bulk electrolytic reservoir capacitor across `5V_SYS (+)` and `GND (-)` at the LED power feed | All 7 LEDs switching together draw sudden current pulses. `C2` acts like a local mini-tank to prevent `5 V` voltage sag (which resets the ESP32) and protects LEDs from initial power-on inrush spikes. Until it arrives on the 30th, we cap LED brightness at `25/255` in code. |
| **SW1 & SW2 Tactile Switches** | Normally-open momentary pushbuttons (`GPIO26` & `GPIO27` to `GND`) | `SW1` zeroes/tares the relaxed baseline air pressure (only accepted while ball is relaxed!). `SW2` pauses/resumes the exercise session. Uses ESP32's internal `INPUT_PULLUP` so no external resistors are needed. |
| **Equal `3/32"` Barbed Tee + Plug** | 3-way equal pneumatic splitter + sealed service stub | Splits the air tube between **Bladder ↔ MPRLS Sensor ↔ Service Port**. We deliberately **avoided a one-way check valve** because we need to both add AND release air to set the relaxed baseline, then plug it shut during play. |
| **PowerBoost 1000C + 2500 mAh LiPo + `J_PWR`** | 3.7 V LiPo charger + 5.2 V boost converter + manual 2-pin disconnect jumper | Powers portable BLE mode safely with load sharing. **`J_PWR`** physically isolates PowerBoost 5 V from ESP32 `5V` before plugging USB into a laptop (ESP32 DevKitC V4 cannot safely take USB 5 V and header 5 V at the same time!). |

---

## 3. "Explain Your Code — What is this? Why did you write it?"

If Khan Sir points at any block of [tinkercad_simulation.ino](code/tinkercad_simulation.ino) or [stb_r1_esp32_firmware.ino](code/stb_r1_esp32_firmware/stb_r1_esp32_firmware.ino), here is the exact plain-English answer:

### Q1: Why do you have `baselineRaw` / `baselineKpa` (`calibrateBaseline()`)?
> *"Sir, an airtight ball always has atmospheric air pressure (~101.3 kPa) plus slight pre-inflation even when nobody is touching it, and room temperature changes that baseline slightly. So on startup—or when the patient presses the Zero button (`SW1`) while the ball is relaxed—we average 12–16 readings to record `baseline`, and calculate **`delta = current - baseline`**. That way, `0` always means 'relaxed hand'."*

### Q2: Why do you use an EMA low-pass filter (`0.35 * raw + 0.65 * smoothed`)?
> *"Sir, raw sensor readings have tiny electrical noise and hand tremor jitter. Instead of a simple `delay()` which freezes the microcontroller, an Exponential Moving Average keeps `35%` of the new reading and `65%` of the previous smoothed value. It smooths jitter while keeping response fast (~40 Hz)."*

### Q3: Why is there a `SqueezeState` machine (`READY → SQUEEZING → RESULT/RECOVERY`) instead of just `if (pressure > target) pass`?
> *"Sir, this is our most important clinical rule! Suppose the target gap is medium force (`45–65%`), and the patient smashes the ball at `95%`. As the pressure rises from `0%` up to `95%`, it briefly passes through `50%`! If we awarded a pass immediately when entering `45–65%`, over-squeezing would always cheat and pass! So in `STATE_SQUEEZING` we show **live color guidance**, track **`peakEffort`**, and ONLY judge pass/miss **after the patient releases back below `RELEASE_THRESHOLD`**. That way both under-squeezing AND over-squeezing miss the gap, and one long hold only counts as 1 repetition."*

### Q4: Why do you have BOTH `ONSET_THRESHOLD` (`8%`) and `RELEASE_THRESHOLD` (`4%`)?
> *"That's **hysteresis** (Schmitt-trigger style). If start and stop were the same number—say `6%`—and the user held near `6%`, tiny noise (`5.9 → 6.1 → 5.9`) would count 10 fake repetitions for one squeeze! Using `8%` to start and `4%` to finish guarantees clean, single-rep counting."*

### Q5: Why are there no Newton (`N`) numbers shown to the patient in Serial / LEDs?
> *"Sir, an air pressure sensor directly measures **pressure (`kPa` / `PSI`)**, not force (`Newtons`), because `Force = Pressure × Contact Area`, and a human hand's contact area changes as the ball squishes. Showing uncalibrated Newtons to a patient would be scientifically dishonest and confusing—so the patient only sees understandable **Green/Yellow/Red feedback and directional cues ('a little more' / 'a little gentler')**, while engineering `kPa` stays in the developer telemetry (`force_n: null` until fixture calibration is done)."*

### Q6: Why `MAX_LED_BRIGHTNESS = 25` and `jewel.clear(); jewel.show();` in `setup()`?
> *"Two safety reasons: (1) WS2812B LEDs latch their last color in memory across soft resets—clearing them in `setup()` guarantees a stale Green never stays lit on boot. (2) Our `1000 µF 10 V` bulk capacitor hasn't arrived until the 30th, and 7 NeoPixels at full white draw ~420 mA, which can drop the USB 5V rail. Capping brightness at `25/255` keeps current under ~70 mA safely."*

### Q7: Why did you use `115200` baud and JSON lines (`{"type":"sample",...}`) in the ESP32 code?
> *"So the laptop browser game (via Web Serial) or Python host can parse every reading cleanly with `sequence number`, `timestamp`, `pressure`, and `outcome`—without confusing debug text with sensor data."*

---

## 4. Tough Questions Khan Sir Might Ask (And How to Handle Them!)

1. **"If Tinkercad doesn't have ESP32 or MPRLS, why did you show Arduino Uno in Tinkercad?"**
   - *Answer:* *"Sir, Autodesk Tinkercad's simulator library doesn't include ESP32 or I²C pneumatic sensors. Rather than faking a disconnected picture, we built a **working functional Tinkercad simulation** using Arduino Uno + Force Sensor (as our squeeze-input proxy) + `10 kΩ` + `330 Ω` + NeoPixel Jewel so you can see the **exact graded-squeeze state machine and LED logic running live**—and alongside it, we prepared the **exact physical breadboard schematic** for our real ESP32-DevKitC V4 + MPRLS + SN74AHCT125N hardware."*
2. **"Why didn't you put the ESP32 and battery inside the ball?"**
   - *Answer:* *"In a soft `68 mm` squeeze ball, putting a rigid PCB and a `2500 mAh` LiPo battery inside the grip zone creates hard spots for injured hands and risks puncturing or shorting the LiPo under repeated squeezing. So for our high-fidelity prototype (`STB-R1`), only the airtight bladder and neck diffuser LED sit at the ball, connected by a short silicone tube and 3-wire harness to a protected external pod. A custom miniaturized rigid core is the next product iteration."*
3. **"Your PDF links had a 1-way check valve—why did you replace it with a plug?"**
   - *Answer:* *"Good catch—we audited all 48 procurement links and realized a one-way check valve only lets air in, not out, so we couldn't deflate to adjust the relaxed baseline, and its spring can flutter during fast squeezes. A sealed tubing stub with a removable plug or stopcock solves both."*
