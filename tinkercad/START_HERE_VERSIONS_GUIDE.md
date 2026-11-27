# STB-R1 — Which Version Should I Open? (Quick Guide for Didi & Neeraj)

Because hardware parts arrived at different times (HX710B replacing MPRLS, RGB Jewel missing before Friday, 1000 µF C2 arriving on the 30th, laptop USB now vs AA/9V battery later), this package includes **all 5 complete, self-contained versions** with dedicated diagrams and matching Arduino sketches.

---

## Pick Your Exact Version in 10 Seconds

| Version | Use This When... | Diagram to Wire | Arduino Sketch to Flash / Paste |
| --- | --- | --- | --- |
| **V1 — Minimal USB (RECOMMENDED FOR TOMORROW)** | You have **ESP32 + HX710B**, **NO RGB Jewel**, and you are running on **Laptop USB** | [01-V1-minimal-usb-hx710b-no-jewel.png](diagrams/previews/01-V1-minimal-usb-hx710b-no-jewel.png) | [`V1_esp32_hx710b_usb_minimal.ino`](code/V1_esp32_hx710b_usb_minimal/V1_esp32_hx710b_usb_minimal.ino) |
| **V1b — Arduino Uno Physical USB (Optional)** | You are physically using an **Arduino Uno** instead of ESP32 with **HX710B** (`OUT→D4, SCK→D5`) | *(Wire Uno `5V/GND/D4/D5`)* | [`V1b_uno_hx710b_usb.ino`](code/V1b_uno_hx710b_usb/V1b_uno_hx710b_usb.ino) |
| **V2 — Full Wired USB (With Jewel)** | You wire the **ESP32 + HX710B + SN74AHCT125N + 10kΩ R2 + 7-LED Jewel** over **Laptop USB** *(also safe if Jewel is left unplugged at J1 until it arrives!)* | [02-V2-full-usb-hx710b-with-jewel.png](diagrams/previews/02-V2-full-usb-hx710b-with-jewel.png) | [`V2_esp32_hx710b_usb_jewel.ino`](code/V2_esp32_hx710b_usb_jewel/V2_esp32_hx710b_usb_jewel.ino) |
| **V3 — Battery Portable + BLE** | You want **Battery Power** (using the **4×AA holder + 1N4007 diode** — much better than Hi-Watt 9V!) with BLE wireless or standalone mode | [03-V3-battery-hx710b-4xAA-vs-9V.png](diagrams/previews/03-V3-battery-hx710b-4xAA-vs-9V.png) | [`V3_esp32_hx710b_battery_ble.ino`](code/V3_esp32_hx710b_battery_ble/V3_esp32_hx710b_battery_ble.ino) |
| **V4a — Tinkercad Sim (With Jewel)** | Showing **live online simulation in tinkercad.com** with Force Sensor + NeoPixel Jewel | [04-V4a-tinkercad-sim-with-jewel.png](diagrams/previews/04-V4a-tinkercad-sim-with-jewel.png) | [`V4a_tinkercad_sim_jewel.ino`](code/V4a_tinkercad_sim_jewel/V4a_tinkercad_sim_jewel.ino) |
| **V4b — Tinkercad Sim (No Jewel / 3 LEDs)** | Showing **Tinkercad simulation WITHOUT Jewel** using 3 ordinary Red/Yellow/Green 5mm LEDs | [05-V4b-tinkercad-sim-no-jewel-3leds.png](diagrams/previews/05-V4b-tinkercad-sim-no-jewel-3leds.png) | [`V4b_tinkercad_sim_no_jewel.ino`](code/V4b_tinkercad_sim_no_jewel/V4b_tinkercad_sim_no_jewel.ino) |
| **V5 — Future Upgrade (MPRLS + PowerBoost)** | Later upgrade to **Adafruit MPRLS (I²C 0x18)** + **PowerBoost 1000C + LiPo**, plus **pneumatic ball assembly** | [06-V5-future-mprls-powerboost-and-pneumatics.png](diagrams/previews/06-V5-future-mprls-powerboost-and-pneumatics.png) | [`V5_esp32_mprls_future.ino`](code/V5_esp32_mprls_future/V5_esp32_mprls_future.ino) |

---

## Direct Answers to Every Question from Your Chat

1. **"Force sensor yeh nhi hai, HX710B (0–40 kPa) se replace krdia"**
   - Fixed across **V1, V2, and V3**!
   - **4 wires only:** `VCC → 3V3 (J2.01)`, `GND → GND`, `OUT → GPIO32 (J2.07)`, `SCK → GPIO33 (J2.08)`.
   - Uses our direct **27-clock HX710B driver** (`40 Hz` sample rate) — **no external HX710B/HX711 library needed**!
   - No calibration headroom confusion: HX710B reads **gauge pressure** (~0 when relaxed), unlike MPRLS absolute pressure.

2. **"Dono battery mein se jonsa better hai voh use krlo" (4×AA vs Hi-Watt 9V)**
   - **Use the `4×AA` Battery Holder + one `1N4007` diode (`~6.0V → ~5.3V`) into ESP32 `5V` pin!**
   - *(Or 4×AA NiMH rechargeables = 4.8V directly, no diode needed.)*
   - **Avoid the Hi-Watt 9V carbon-zinc battery unless you put an LM7805 / 5V Buck regulator in front of it!** Connecting 9V directly into `5V` or a NeoPixel Jewel **burns them**, and 9V zinc-carbon drops flat in ~15–25 mins under ESP32 peak current.
   - **Golden Rule:** NEVER plug Battery `J_PWR` and Laptop USB at the same time! Unplug `J_PWR` before plugging USB.

3. **"Remove RGB Jewel abhi ke liye nhi hai" / "If I keep circuit wired and don't connect Jewel, will it run?"**
   - **If you want the cleanest build for tomorrow:** Use **Version 1 (`V1`)** — zero Jewel, zero AHCT125N, just 4 wires from HX710B to ESP32 + Laptop USB + `game/index.html`!
   - **If you already wired Version 2 (`V2`) with U3/J1:** Yes, leaving `J1` (Jewel) unplugged still lets HX710B + ESP32 + Laptop Game run 100% cleanly! Just make sure `R2 = 10 kΩ` is in place on `U3 Pin 2` and unused AHCT125N `/OE` pins are tied to `5V_SYS`.

4. **"Sir ko working kal dikhana hai + code samajhna hai"**
   - Open [`KHAN_SIR_VIVA_AND_PRESENTATION_GUIDE.md`](KHAN_SIR_VIVA_AND_PRESENTATION_GUIDE.md) — it explains **every single component** and **every key block of code** in plain viva-ready answers!
   - Open [`../game/index.html`](../game/index.html) in **Google Chrome / Edge**, click **Sensor → Connect via USB Web Serial (`115200`)** (for V1/V2) or **Connect Wirelessly via BLE** (for V3 Battery Mode), and squeeze your pneumatic ball live!
