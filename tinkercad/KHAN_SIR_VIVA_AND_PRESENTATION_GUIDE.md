# Friday Viva & Assignment Defense Guide (Khan Sir Marking Prep)

Tailored directly to the 5 marking criteria in your class notice:
1. **Hi-fidelity prototype** (`ESP32 + HX710B + Sealed Pneumatic Ball + Laptop Rehab Game`)
2. **Workflow & circuit** (`Collect → Compute → Communicate`, Diagrams `01–06`)
3. **Design sketches** (Original PDF + pneumatic bladder & Flappy-Bird-style gap evolution)
4. **Line-by-line code understanding** *(be ready to explain any block so Khan Sir sees genuine engineering)*
5. **Component justification** *(WHAT each component is, WHY you chose it, and HOW you handled missing parts)*

---

## 1. Quick Friday Checklist

- [ ] **Physical Demo (Version 1 or 2):** ESP32-DevKitC V4 wired to `HX710B (VCC→3V3, GND→GND, OUT→IO32, SCK→IO33)`, connected over Laptop Micro-USB to `game/rehab_game_neeraj.html` running live at `115200` baud!
- [ ] **Pneumatic Ball Connected:** Airtight bladder → `3/32"` silicone tube → Equal Tee → `HX710B 2.5 mm port` (+ sealed plug on branch 3).
- [ ] **Tinkercad Browser Tab (Version 4a or 4b):** Native Arduino Uno simulation open (`tinkercad.com`) to prove the graded-force & R/Y/G state-machine logic if tested in simulator.
- [ ] **All Diagrams + Code Open:** [`tinkercad-diagrams.pdf`](tinkercad-diagrams.pdf) / [`index.html`](index.html) + [`Smart Hand Rehabilitation Game.pdf`](../Smart%20Hand%20Rehabilitation%20Game.pdf).

---

## 2. "What Is Each Component & WHY Did You Choose It?" (Rapid Viva Answers)

| Component | WHAT it is | WHY we chose it (and why NOT the alternatives) |
| --- | --- | --- |
| **HX710B (0–40 kPa Air Pressure Module, ~₹150)** *(Current Lab Choice)* | Wheatstone-bridge piezoresistive air sensor + 24-bit ADC with a `2.5 mm` tube nozzle and 2-wire `OUT/SCK` interface | **(1) Omni-directional grip:** Unlike a flat FSR (where side squeezes give false low numbers), squeezing a sealed air bladder raises air pressure equally from every angle. **(2) Smart Engineering Value (~₹4,500 saved):** Costs ₹100–170 vs ₹1,600–2,500+ for an imported Adafruit MPRLS + shipping. **Gauge sensor (~0 kPa relaxed)** with `0–40 kPa` range covers therapy squeeze pressures comfortably; fits the exact same `3/32"` tubing if upgraded to MPRLS (`I²C 0x18`) later! |
| **ESP32-DevKitC V4 (38-pin)** | Dual-core `3.3 V` MCU with Wi-Fi, BLE & USB-UART | Supports **wired USB Serial** for laptop demos AND **Bluetooth Low Energy (`BLE`)** for wireless battery therapy (V3). We specifically verified the **38-pin** pinout so `IO32/IO33` (`J2.07/J2.08`), `GPIO18`, `IO26`, and `IO27` align cleanly. |
| **Laptop USB vs `4×AA` Battery Holder + `1N4007` vs `Hi-Watt 9V`** | Power architectures for wired vs portable builds | **For tomorrow's demo, Laptop USB (`Mode A`) is cleanest** because we already need the laptop to display the game screen. **Between the two batteries in hand (`4×AA` vs `Hi-Watt 9V`):** `4×AA` wins decisively — AA Alkaline holds `~2000+ mAh` with low internal resistance to handle ESP32 ~150 mA BLE spikes, and a single `1N4007` silicon diode drops `6.0V → ~5.3V` safely for the `5V` rail. `Hi-Watt 9V` is high-resistance carbon-zinc (dies in ~20 min) and exceeds `5.5V` so it **requires** an `LM7805` regulator to avoid burning the board. |
| **On-Screen Game + GPIO2 LED *(V1 No-Jewel)* vs 7-LED Jewel + `SN74AHCT125N` *(V2)*** | Visual patient feedback channels | Because the physical 7-LED Jewel was unavailable before Friday, **Version 1** keeps the hardware ultra-clean (zero floating driver wires) and renders unmistakable **Green/Yellow/Red target barriers + Web Audio cues** in `game/rehab_game_neeraj.html` plus onboard `GPIO2` status. When the 5V NeoPixel Jewel arrives (V2), **`SN74AHCT125N`** boosts ESP32's `3.3V` signal cleanly to `5V` at 800 kHz. |
| **`R2 = 10 kΩ` Pull-down & `R1 = 330 Ω`** *(in V2 Jewel circuit)* | Passive protection & logic stability resistors | **`R2 = 10 kΩ`** (updated from `100 kΩ`) pulls `U3 Pin 2` firmly LOW during ESP32 boot/reset so LEDs don't glitch, drawing only `0.33 mA` (`3.3V / 10kΩ`). **`R1 = 330 Ω`** dampens high-speed reflections at the Jewel `DIN` pin. |
| **Reserved `C2 = 1000 µF 10V` Slot** | Bulk electrolytic capacitor across `5V_SYS` & `GND` (arriving 30th) | Prevents 5V droop when 7 LEDs switch simultaneously. Until it arrives, V2/V3 firmware caps brightness at `25/255` (`<70 mA`) and warns never to hot-plug the Jewel. |
| **Equal `3/32"` Barbed Tee + Plugged Stub** | 3-way air splitter with removable plug (NO 1-way check valve!) | Lets us **both add and bleed air** to match neutral resting inflation before sealing shut — unlike a one-way check valve which locks air inside. |

---

## 3. Line-by-Line Code Defense ("Explain This Code!")

If Khan Sir points at any part of `V1` / `V2` / `V3` / `V4` code, here is the exact engineering explanation:

### Q1: How does `readHX710BRaw()` talk to HX710B WITHOUT any external library?
> *"Sir, HX710B doesn't use standard SPI or I²C — it uses a simple 2-wire synchronous protocol. When its internal 24-bit ADC finishes measuring air pressure, it pulls `OUT (GPIO32)` LOW. Our code toggles `SCK (GPIO33)` **24 times** to read each bit from MSB to LSB, and then sends **3 extra clock pulses (`27` clocks total)**. According to the HX710B datasheet, **25 clocks = 10 Hz**, while **27 clocks switches the chip to 40 samples/sec** differential pressure! Then we sign-extend bit 23 into a 32-bit signed integer and add a `180 ms` timeout so an unplugged wire enters `STATE_FAULT` instead of freezing."*

### Q2: Why do you subtract `baselineCounts` and use `ONSET_EFFORT_PCT` / `RELEASE_EFFORT_PCT`?
> *"Because HX710B is a **gauge Wheatstone bridge** whose resting zero shifts slightly with air trapped in the ball and temperature. `captureBaseline()` averages 16 relaxed readings on startup (or whenever `SW1` Zero is pressed), so `0%` always means relaxed hand. And having start at `7%` and release at `3.5%` gives **hysteresis** — so tiny finger tremor near the threshold never double-counts 1 squeeze as 5 repetitions!"*

### Q3: Why evaluate pass/miss AFTER release (`peakEffort`) instead of immediately when crossing Green?
> *"That's the core clinical rule of our project! If the patient's gap is `45–68%` (Medium Force) and they crush the ball at `95%`, the pressure passes through `50%` on the way up to `95%`! If we graded on entry, over-squeezing would always cheat the game. By tracking **`peakEffort`** during `STATE_SQUEEZING` and finalizing only after release back below `3.5%`, **both under-squeezing AND over-squeezing miss the barrier**."*

### Q4: Why EMA filter (`0.35 * raw + 0.65 * smoothed`)?
> *"Hand muscle tremor and air ripples create jitter. A 35% Exponential Moving Average smooths high-frequency spikes without slowing down our 40 Hz responsiveness or freezing `loop()` with `delay()`."*

### Q5: Why are there no Newton (`N`) numbers shown on the patient screen?
> *"Because pressure (`kPa`) equals `Force / Contact Area`, and a hand's contact area changes as the soft ball deforms. Reporting uncalibrated Newtons to a patient would be scientifically invalid. So patients see **0–100% effort**, **Green/Yellow/Red bands**, and clear movement guidance while clinical/developer `delta_kpa` and `raw_counts` live inside the hidden Engineering Telemetry view (`force_n: null`)."*

### Q6: If Tinkercad doesn't have HX710B or ESP32, what did you simulate in `V4a`/`V4b`?
> *"Autodesk Tinkercad doesn't have ESP32 or HX710B in its simulator parts library. So in Diagrams `04` and `05` (`V4a` With Jewel / `V4b` With 3 Plain LEDs), we used Tinkercad's native Arduino Uno + Force Sensor (`A0`) as an analog gauge proxy running the **exact same state machine, hysteresis, EMA smoothing, and post-release peak classifier** live in the browser — alongside our physical ESP32 + HX710B schematics in Diagrams `01–03`."*
