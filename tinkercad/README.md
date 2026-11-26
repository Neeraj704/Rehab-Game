# STB-R1 Tinkercad, HX710B & Physical Build Package (All Versions)

Start with [`START_HERE_VERSIONS_GUIDE.md`](START_HERE_VERSIONS_GUIDE.md) to pick your exact hardware setup, or browse the visual gallery in [`index.html`](index.html) and printable 6-page PDF [`tinkercad-diagrams.pdf`](tinkercad-diagrams.pdf).

---

## Included Files & Versions

| File | Description |
| --- | --- |
| [`START_HERE_VERSIONS_GUIDE.md`](START_HERE_VERSIONS_GUIDE.md) | 10-second selector + direct answers on HX710B, No-Jewel, 4×AA vs 9V |
| [`index.html`](index.html) | Browser gallery of all 6 circuit & assembly diagrams |
| [`tinkercad-diagrams.pdf`](tinkercad-diagrams.pdf) | Printable 6-page vector PDF of all diagrams |
| [`KHAN_SIR_VIVA_AND_PRESENTATION_GUIDE.md`](KHAN_SIR_VIVA_AND_PRESENTATION_GUIDE.md) | Viva Q&A covering HX710B, batteries, code defense & 5 assignment rubric points |
| [`01-V1-minimal-usb-hx710b-no-jewel.png`](diagrams/previews/01-V1-minimal-usb-hx710b-no-jewel.png) | **V1:** Minimal USB (ESP32 + HX710B + SW1/2 + Laptop Game, NO Jewel) |
| [`02-V2-full-usb-hx710b-with-jewel.png`](diagrams/previews/02-V2-full-usb-hx710b-with-jewel.png) | **V2:** Full USB (HX710B + AHCT125N + 10kΩ R2 + Jewel, Reserved C2) |
| [`03-V3-battery-hx710b-4xAA-vs-9V.png`](diagrams/previews/03-V3-battery-hx710b-4xAA-vs-9V.png) | **V3:** Battery Builds (4×AA + 1N4007 vs Hi-Watt 9V + 7805, + BLE Wireless) |
| [`04-V4a-tinkercad-sim-with-jewel.png`](diagrams/previews/04-V4a-tinkercad-sim-with-jewel.png) | **V4a:** 100% Native Tinkercad Circuits Sim (Arduino Uno + Jewel) |
| [`05-V4b-tinkercad-sim-no-jewel-3leds.png`](diagrams/previews/05-V4b-tinkercad-sim-no-jewel-3leds.png) | **V4b:** 100% Native Tinkercad Circuits Sim (No Jewel — 3 discrete LEDs) |
| [`06-V5-future-mprls-powerboost-and-pneumatics.png`](diagrams/previews/06-V5-future-mprls-powerboost-and-pneumatics.png) | **V5 / Pneumatics:** Sealed ball/tee/plug assembly + Future MPRLS/PowerBoost |
| [`code/V1_esp32_hx710b_usb_minimal/`](code/V1_esp32_hx710b_usb_minimal/V1_esp32_hx710b_usb_minimal.ino) | Sketch for V1 (direct 40 Hz 27-clock HX710B driver + Web Serial JSON) |
| [`code/V2_esp32_hx710b_usb_jewel/`](code/V2_esp32_hx710b_usb_jewel/V2_esp32_hx710b_usb_jewel.ino) | Sketch for V2 (HX710B + 7-LED Jewel capped at brightness 25 + Web Serial JSON) |
| [`code/V3_esp32_hx710b_battery_ble/`](code/V3_esp32_hx710b_battery_ble/V3_esp32_hx710b_battery_ble.ino) | Sketch for V3 (Battery portable + Nordic UART BLE wireless + standalone LED) |
| [`code/V4a_tinkercad_sim_jewel/`](code/V4a_tinkercad_sim_jewel/V4a_tinkercad_sim_jewel.ino) | Tinkercad `Code → Text` sketch (With NeoPixel Jewel) |
| [`code/V4b_tinkercad_sim_no_jewel/`](code/V4b_tinkercad_sim_no_jewel/V4b_tinkercad_sim_no_jewel.ino) | Tinkercad `Code → Text` sketch (No Jewel / 3 Discrete LEDs) |
| [`code/V5_esp32_mprls_future/`](code/V5_esp32_mprls_future/V5_esp32_mprls_future.ino) | Reference MPRLS I²C (`0x18`) firmware for future upgrade |

---

## Playing the Enhanced Rehabilitation Game (`game/rehab_game_neeraj.html`)

1. Open **`game/rehab_game_neeraj.html`** in **Google Chrome** or **Microsoft Edge**.
2. Register or select a patient profile.
3. Click **`🔌 Sensor`** at top right:
   - Choose **Connect via USB Web Serial (`115200 baud`)** when running **V1**, **V2**, **V4a**, **V4b**, or **V5**.
   - Choose **Connect Wirelessly via BLE** when running **V3 Battery Mode (`STB-R1 TherapyBall`)**.
4. Press **`SW1`** on your breadboard while relaxed to zero the gauge pressure, or send `c` over Serial Monitor to run quick 2.5-second 100% span auto-calibration to your bladder!
