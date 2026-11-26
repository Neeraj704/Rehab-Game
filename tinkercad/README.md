# STB-R1 Tinkercad & Physical Breadboard Package

This folder gives you **everything needed** for both:
1. **A 100% native Tinkercad Circuits simulation** you can build, run, and demo live in the browser (`01-tinkercad-simulatable-arduino-breadboard`), AND
2. **The exact physical breadboard + pneumatic ball build** for the hardware you ordered (`02-physical-esp32-breadboard-layout` & `03-portable-power-and-pneumatic-hookup`), incorporating your exact lab adjustments:
   - **`R2 = 10 kΩ`** instead of `100 kΩ`
   - **Reserved physical space for `C2` (`1000 µF 10 V` electrolytic capacitor)** arriving by the **30th**

> **Honest technical note on Tinkercad:** Autodesk Tinkercad Circuits does **not** include the `ESP32-DevKitC V4`, `Adafruit MPRLS pressure sensor`, `SN74AHCT125N`, or `PowerBoost 1000C` in its built-in simulator parts library. That is why Diagram 01 uses Tinkercad's native **Arduino Uno R3 + Force Sensor + 10 kΩ + 330 Ω + NeoPixel Jewel** to simulate the exact squeeze-window firmware and LED logic live, while Diagrams 02 & 03 give you the matching Tinkercad-style breadboard layout for the real ESP32 hardware.

---

## Files in This Folder

| File | Purpose |
| --- | --- |
| [index.html](index.html) | Visual gallery of all 3 Tinkercad/breadboard diagrams |
| [tinkercad-diagrams.pdf](tinkercad-diagrams.pdf) | Printable 3-page PDF of all 3 circuit & assembly sheets |
| [01-tinkercad-simulatable-arduino-breadboard.png](diagrams/previews/01-tinkercad-simulatable-arduino-breadboard.png) | Live Tinkercad simulator circuit (native parts) |
| [02-physical-esp32-breadboard-layout.png](diagrams/previews/02-physical-esp32-breadboard-layout.png) | Hole-by-hole physical breadboard layout for ESP32 + MPRLS + AHCT125 + Jewel |
| [03-portable-power-and-pneumatic-hookup.png](diagrams/previews/03-portable-power-and-pneumatic-hookup.png) | Portable battery/PowerBoost wiring + physical ball & pneumatic assembly |
| [tinkercad_simulation.ino](code/tinkercad_simulation.ino) | Copy-paste directly into Tinkercad's **Code → Text** editor |
| [stb_r1_esp32_firmware.ino](code/stb_r1_esp32_firmware/stb_r1_esp32_firmware.ino) | Real physical ESP32-DevKitC V4 + MPRLS + Jewel firmware |
| [KHAN_SIR_VIVA_AND_PRESENTATION_GUIDE.md](KHAN_SIR_VIVA_AND_PRESENTATION_GUIDE.md) | Friday assignment checklist + line-by-line code & component viva Q&A |

---

## Part 1: How to Build & Simulate in Tinkercad (Step-by-Step)

1. Go to **tinkercad.com → Circuits → Create new Circuit**.
2. Search and drag these exact native Tinkercad parts onto the canvas:
   - `Arduino Uno R3`
   - `Breadboard` (Small or Full)
   - `Force Sensor`
   - `NeoPixel Jewel` (7 RGB LEDs)
   - `Pushbutton` × 2 (`SW1`, `SW2`)
   - `Resistor` × 2 (set one to **`330 Ω`**, one to **`10 kΩ`**)
   - `Capacitor` (Ceramic, set to **`100 nF`** = `0.1 µF`)
   - `Polarized Capacitor` (set to **`1000 µF`** — optional in sim; leave its 2 holes reserved physically!)
3. Wire according to [Diagram 01](diagrams/previews/01-tinkercad-simulatable-arduino-breadboard.png):
   - **Power Rails:** Uno `5V` → Breadboard `+` rail (Red); Uno `GND` → Breadboard `-` rail (Black).
   - **Force Sensor (Squeeze Proxy):** Pin 1 → `+5V` rail; Pin 2 → Uno **`A0`** **AND** `10 kΩ` resistor → `GND` rail.
   - **NeoPixel Jewel:** `PWR` → `+5V` rail; `GND` → `GND` rail; `IN` ← `330 Ω` resistor ← Uno **`D6`**; leave `OUT` unconnected.
   - **Capacitors:** `100 nF` across `+5V` and `GND`; `1000 µF` (`+` to `+5V`, `-` to `GND`) right beside Jewel power.
   - **Buttons:** `SW1` (Zero): top-left leg → **`D2`**, bottom-left leg → `GND`. `SW2` (Mode/Pause): top-left leg → **`D3`**, bottom-left leg → `GND`.
4. Click **Code** → switch **Blocks** dropdown to **Text** → paste [tinkercad_simulation.ino](code/tinkercad_simulation.ino).
5. Click **Start Simulation** and open **Serial Monitor** (at bottom of code pane):
   - Click the **Force Sensor** and drag its squeeze slider gently vs firmly, then release back to zero!
   - Watch the Jewel glow **Red / Yellow / Green** while squeezing and report **PASS** or **MISS (Too Low / Overshoot)** after release.

---

## Part 2: Sister's Lab Modifications (`10 kΩ` R2 & Reserved `1000 µF` C2 Space)

### 1. Why replacing `100 kΩ` with `10 kΩ` for `R2` works cleanly
- `R2` sits between `U3` (`SN74AHCT125N` pin 2, `1A`) and `GND` so the LED data line does not float randomly while the ESP32 boots or resets.
- When `ESP32 GPIO18` drives `3.3 V` HIGH, current through `10 kΩ` is only `I = 3.3 V / 10,000 Ω = 0.33 mA` (tiny compared to ESP32's 12–40 mA pin limit).
- It pulls `1A` low even more reliably against breadboard/wire noise than `100 kΩ`.

### 2. Leaving space for `C2` (`1000 µF 10 V`) arriving on the 30th
- **Where to reserve space:** Across `5V_SYS` (`+`) and `GND` (`-`) right beside the `J1` 3-pin LED header (or inside the 32–38 mm light cap once soldered). Reserve two adjacent `0.1"` holes (or ~3.5–5 mm lead spacing for the `8 × 12 mm` JWCO radial cap).
- **Safe testing BEFORE the 30th (without `C2`):**
  1. Keep `MAX_LED_BRIGHTNESS` capped at **`25` (out of `255`)** in [stb_r1_esp32_firmware.ino](code/stb_r1_esp32_firmware/stb_r1_esp32_firmware.ino) — this limits 7 LEDs to ~70 mA total instead of ~420 mA, avoiding 5 V rail brownout/resets.
  2. Never plug or unplug `J1` (the LED Jewel) while USB or battery power is connected.
  3. Once `C2` arrives on the 30th, insert the **long lead (`+`)** into `5V_SYS` and the **short lead with the white `-` stripe** into `GND`.

---

## Part 3: Physical Build Guide ("Mereko physical banana hai toh voh kaise hoga")

Follow [Diagram 02](diagrams/previews/02-physical-esp32-breadboard-layout.png) and [Diagram 03](diagrams/previews/03-portable-power-and-pneumatic-hookup.png) in this exact order:

1. **Breadboard Check First (USB Mode Only):**
   - Because the 38-pin `ESP32-DevKitC V4` is `25.4 mm` (`1.0"`) wide, mount it **straddling two half-breadboards side-by-side** (or use female-to-male DuPont jumpers) so every `J2` and `J3` pin has free tie-points.
   - Wire `U2 (MPRLS)` to **`3V3`** (`J2.1`), `GND`, `GPIO21 (SDA)`, `GPIO22 (SCL)`.
   - Wire `U3 (SN74AHCT125N)` across the center trough, with **`10 kΩ R2`** from Pin 2 (`1A`) to `GND`, **`100 nF C1`** across Pin 14 (`VCC`) and Pin 7 (`GND`), unused `/OE` (`4, 10, 13`) to `5V_SYS`, unused `A` (`5, 9, 12`) to `GND`, and Pin 3 (`1Y`) → **`330 Ω R1`** → Jewel `DIN`.
   - Plug ESP32 into laptop via micro-USB **data cable (`W1`)**, install `Adafruit MPRLS` and `Adafruit NeoPixel` libraries in Arduino IDE, upload [stb_r1_esp32_firmware.ino](code/stb_r1_esp32_firmware/stb_r1_esp32_firmware.ino), and verify readings at `115200` baud.
2. **Build the Airtight Pneumatic Ball (`M1–M5`):**
   - Take your elastic sealed bladder (`M2`, e.g., mini size-1 ball bladder / sealed TPU bladder) and clamp its neck tightly onto a barbed adaptor (`M5`) using a zip-tie or O-ring collar.
   - Connect `15–25 cm` of `3/32"` silicone tubing (`M3`) to the **Equal `3/32"` Barbed Tee (`M4`)**.
   - Tee Branch 2 → `MPRLS` stainless `2.5 mm` metal port (`U2`).
   - Tee Branch 3 → `3–4 cm` silicone stub sealed with a **barbed plug or stopcock** *(do NOT use the one-way check valves from the old PDF links—air must be able to go in AND out during setup adjustment, then stay sealed during play!)*.
   - Wrap the bladder inside the soft outer silicone grip sleeve (`M1`).
3. **Mount the Neck Light Cap (`M6`) & Pod (`M7`):**
   - Place the 7-LED Jewel + `330 Ω R1` (+ `1000 µF C2` once it arrives) inside a small translucent cap at the ball neck **outside** the finger squeeze zone, wired back via a 3-wire harness (`J1`).
   - Place ESP32, `U3`, `U2 (MPRLS)`, `SW1/SW2`, and (for wireless mode) `PowerBoost 1000C + 2500 mAh LiPo` inside the rigid electronics pod (`M7`) with tube strain relief.
   - **Critical safety rule:** Check LiPo JST polarity with a multimeter before plugging into PowerBoost, and **always unplug `J_PWR`** before connecting USB to the ESP32!
