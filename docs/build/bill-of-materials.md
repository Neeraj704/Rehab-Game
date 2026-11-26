# Bill of materials — STB-R1

This is a **reference shopping/build list**, not a list of items already owned. Quantity is for one prototype. PID means Adafruit product ID. Follow the exact module variant: a bare pressure transducer, another ESP32 board, RGBW Jewel, or bidirectional MOSFET level-shifter is not automatically interchangeable.

## Core electronics

| ID | Item / quantity | Purpose and selection detail |
| --- | --- | --- |
| U1 | ESP32-DevKitC V4, ESP32-WROOM-32E / 1 | 38-pin development board; 3.3 V logic, USB-to-UART, BLE. Pin positions in this package are for this board. |
| U2 | Adafruit MPRLS ported pressure breakout, [PID 3965](https://www.adafruit.com/product/3965) / 1 | I²C address 0x18; absolute 0–25 psi; onboard regulation/logic shifting; stainless pressure port. Use breakout VIN at 3.3 V. |
| U3 | TI SN74AHCT125N, PDIP-14 / 1 | 5 V-powered buffer with TTL-compatible input; accepts ESP32's 3.3 V high and outputs appropriate LED logic. PDIP socket optional. |
| L1 | Adafruit NeoPixel Jewel **RGB**, [PID 2226](https://www.adafruit.com/product/2226) / 1 | Seven integrated smart RGB pixels, 23 mm PCB diameter; produces green/yellow/red beneath a diffuser. Fits a neck cap better than a long rigid strip. |
| R1 | 330 Ω, ¼ W resistor / 1 | Series resistor immediately before LED IN/DIN, inside the light cap. |
| R2 | 100 kΩ, ¼ W resistor / 1 | Pull the buffer's data input low during ESP32 reset/startup. |
| C1 | 100 nF ceramic / 1 | U3 VCC-to-GND decoupling; short leads close to chip. |
| C2 | 1000 µF electrolytic, **10 V rating** / 1 | LED power buffering close to light PWR/GND; polarity matters. Physical size must fit the cap. |

The small Jewel implements the required visible light feedback without wrapping a rigid PCB around the deforming ball. If a flexible strip is later preferred, choose a compatible RGB NeoPixel segment, re-check pixel count/current, and keep solder joints outside high-strain regions.

## Portable-only power items

| ID | Item / quantity | Selection detail |
| --- | --- | --- |
| P1 | Adafruit PowerBoost **1000C**, [PID 2465](https://www.adafruit.com/product/2465) / 1 | Load-sharing LiPo charger and approximately 5.2 V boost output. Do not substitute 1000 Basic without adding a charger. |
| B1 | Protected 3.7 V / 2500 mAh LiPo, [PID 328](https://www.adafruit.com/product/328) / 1 | Adafruit polarity-compatible JST-PH. Product recommends ≤1200 mA charge; linked cell sheet specifies 1500 mA maximum charge/discharge. The 1000C's 1000 mA charge rate fits this reference cell. Verify any replacement battery's actual ratings. |
| SW3 | SPST slide switch / 1 | Connects PowerBoost EN to GND when OFF. It switches an enable signal, not the full load current. |
| J_PWR | Keyed 2-way removable connector pair / 1 pair | Boost output connection: cavity 1=5V, 2=GND. Select contacts/housing rated for the measured system current with margin; unplug before U1 USB. Actual family/orientation must be recorded. |
| W2 | Regulated USB **5 V / 2 A** adapter and micro-B cable / 1 each | Charges the PowerBoost with battery attached. Use this charging jack, not the ESP32 USB jack, in portable mode. |

Do not pair the unmodified 1 A charger with an arbitrary small ball-sized cell. The previously inspected 1200 mAh battery's recommended charge current was lower; the reference design specifically selects the 2500 mAh pack. Pack size is one reason to use the external pod.

## Mechanical and pneumatic items

| ID | Item / quantity | Initial specification / fabrication status |
| --- | --- | --- |
| M1 | Soft outer sleeve / 1 | Starting concept: approximately 68 mm outside diameter and 3 mm wall. Material hardness/resistance must be evaluated; these are not clinical dimensions. |
| M2 | Factory-sealed elastic bladder with neck / 1 | TPU or suitable silicone construction; approximately 62 mm relaxed inflated diameter to closely contact sleeve. Exact commercial bladder or fabrication supplier is unresolved. |
| M3 | Soft pressure tubing / approximately 150–300 mm initially | Start with approximately 3/32 inch ID (2.38 mm) and verify snug fit on U2's 2.5 mm port. Avoid thin wall that collapses. |
| M4 | Low-volume matching tee, closable service valve and sealed cap / 1 set | Same tubing fit; adjustment/testing branch. The valve/cap remain closed during use. |
| M5 | Bladder-neck adaptor, collar and mechanical retention / 1 set | Must match the actual bladder neck. This is a sealed mechanical joint, not simply a loose tube pushed through a hole. |
| M6 | Translucent diffuser/light cap / 1 | Jewel mounting plus room for R1 and C2; keep outside the squeeze zone. Starting light-cap envelope approximately 32–38 mm diameter, subject to measured capacitor and mounting clearances. |
| M7 | Electronics pod with cable/tube strain relief / 1 | Starting outer envelope 130 × 95 × 35 mm. Verify packing with actual boards, pack, standoffs, heat, and clearances before printing. |
| M8 | Standoffs, screws, insulation, battery retention and optional strap / as needed | Protect wiring and pack; keep a clear antenna area and avoid compressing battery. |

The outer sleeve is not the airtight container. The separately sealed bladder provides the pneumatic seal. A seam in the cosmetic sleeve therefore does not need to be the pressure seal.

## Wiring, controls, host, and tools

| Item | Quantity / role |
| --- | --- |
| J1 keyed 3-way connector pair | 1 pair; specified harness order 1=5 V, 2=GND, 3=buffered DATA. Identify cavity numbers on the chosen connector; do not assume vendor color order. |
| W1 data-capable micro-USB cable | 1; laptop ↔ ESP32 in wired/programming mode. A charge-only cable cannot carry readings. |
| W3 wire, headers, protoboard/terminal distribution | 22–24 AWG power and 26–28 AWG signal as a starting choice; short secured connections. Breadboard for bench checks, soldered protoboard for pod. |
| SW1 zero-request button | Optional, normally open; GPIO26 to GND with firmware pull-up and debounce. |
| SW2 pause/stop-request button | Optional, normally open; GPIO27 to GND with firmware pull-up and debounce. This is a software control, not a certified emergency stop. |
| Laptop/browser or desktop host | Existing host; USB serial first, BLE later if supported. Host generates sound and reports. |
| Assembly tools | Soldering iron, solder, wire cutter/stripper, multimeter, heat-shrink, appropriate assembly fixture, and enclosure fabrication access. |
| Pneumatic setup tools | Suitable hand syringe/pump and matching temporary fittings for the closed service branch; controlled reference pressure setup. These are setup tools, not attached open vents during gameplay. |
| Custom-cover fabrication supplies | If casting: selected silicone with its mix/cure instructions, matched mold/former, release agent where specified, mixing/degassing equipment and removable seam/neck fixture. Acquire after choosing actual bladder/material dimensions. |
| Calibration tools | Suitable pressure reference/manometer; force gauge/load cell and controlled contact fixture if Newton estimates are required. |

Prices and local suppliers are not quoted because availability varies and has not been confirmed. The [machine-readable design](../../design/reference-hardware.json) preserves IDs for replacement decisions and diagram cross-reference.
