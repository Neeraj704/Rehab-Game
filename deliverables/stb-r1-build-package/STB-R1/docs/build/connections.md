# Pin-by-pin connections

Reference board: **ESP32-DevKitC V4 with ESP32-WROOM-32E**. GPIO numbers and header positions below come from Espressif's guide. A 30-pin ESP32 clone or another module may have different physical locations; follow its own pinout rather than this drawing's placement.

The selected pressure **breakout** is Adafruit PID 3965. The selected level-shifter is **SN74AHCT125N PDIP-14**, top view. The light is **RGB Jewel PID 2226**. [Full wiring SVG](../../diagrams/svg/01-system-wiring.svg) and [design nets](../../design/reference-hardware.json) complement this table.

## Sensor interface

| From | To | Wire / purpose |
| --- | --- | --- |
| U1 **3V3**, J2 pin 1 | U2 **VIN** | Orange; power breakout at controller logic level |
| U1 **GND**, J2 pin 14 or J3 pin 1/7 | U2 **GND** | Dark slate; common reference |
| U1 **GPIO21**, J3 pin 6 | U2 **SDA** | Teal; I²C data |
| U1 **GPIO22**, J3 pin 3 | U2 **SCL** | Blue; I²C clock |

Use the breakout's **VIN**, not its **3Vo output**. RST is already pulled up on the breakout; leave it unconnected for the initial software-polled configuration. EOC may also remain unconnected when firmware checks readiness over I²C. Do not connect either to 5 V as an improvised enable.

The breakout includes level shifting; powering its VIN from 3.3 V keeps the controller side at the appropriate level. Do not add 5 V I²C pull-ups. Check the actual breakout schematic/pull-ups before adding extra resistors; they are not additional items in this reference build.

I²C address: **0x18**. The proposed starting bus setting is 100 kHz with short wires. Conversion timing and actual valid sample rate are measured during bring-up; polling is not itself a measurement.

## Light and level-shifter

| Connection | Purpose |
| --- | --- |
| U1 GPIO18 (J3.9) → U3 **pin 2, 1A** | 3.3 V data enters TTL-compatible buffer |
| U3 **pin 3, 1Y** → J1 cavity 3 → R1 **330 Ω** → Jewel **IN/DIN** | Buffered data; R1 placed at LED end of harness |
| 5V_SYS → U3 **pin 14, VCC** | Power buffer at 5 V nominal / 5.2 V boosted |
| GND → U3 **pin 7, GND** | Common ground |
| U3 **pin 1, /1OE** → GND | Active-low enable for channel 1 |
| R2 **100 kΩ** between U3 pin 2 and GND | Hold input low while ESP32 is resetting |
| C1 **100 nF** between U3 pins 14 and 7 | Local supply bypass; short leads |
| 5V_SYS → J1 cavity 1 → Jewel **PWR/5V** | Light power |
| GND → J1 cavity 2 → Jewel **GND** | Light ground |
| C2 **1000 µF / 10 V**, + to PWR and − to GND | Bulk capacitor at light supply connection |

Leave Jewel **OUT/DOUT** unconnected; there is no second light board. The smart pixels already contain LED drivers; do not add three color-channel resistors as though they were bare RGB LEDs.

Unused buffer gates: tie **/2OE pin 4**, **/3OE pin 10**, and **/4OE pin 13** to VCC to disable them. Tie unused inputs **2A pin 5**, **3A pin 9**, **4A pin 12** to GND. Leave outputs **2Y pin 6**, **3Y pin 8**, **4Y pin 11** unconnected. C1 is between the actual supply pins, not between enable and data.

The TI part's specified supply is 4.5–5.5 V and input-high threshold is 2 V. A **74HC125 powered at 5 V** or a generic slow bidirectional I²C shifter is not the same selection. Use the specified AHCT part or independently verify a replacement's timing and logic compatibility.

## Buttons

SW1 normally-open contact: GPIO26 (J2.10) ↔ GND. SW2 normally-open contact: GPIO27 (J2.11) ↔ GND. Firmware enables internal pull-ups and debounce; pressed = LOW. For a four-legged tactile switch, confirm which legs are already paired with a continuity meter.

Zero is accepted only when the ball is genuinely relaxed. Pause/stop halts the exercise state machine and host session. These buttons do not remove all electrical power.

## Power mode A — wired bench

1. Disconnect the PowerBoost output wiring from the controller/system rail.
2. Connect laptop USB → ESP32 micro-USB with a **data-capable** cable.
3. Route the ESP32's USB-derived **5 V header, J2.19**, to 5V_SYS for U3 and the Jewel.
4. Route the ESP32's **3V3 header, J2.1**, to sensor VIN.
5. Common all grounds. Keep pixel brightness low and measure aggregate current against the actual USB port/cable capability.

This uses one controller power input. ESP32 3V3 is not used to power the 5 V light or buffer. Avoid full-white LED test patterns during first USB bring-up.

## Power mode B — portable / BLE

| From | To |
| --- | --- |
| B1 polarity-compatible JST-PH | P1 battery JST socket |
| P1 **5V boosted output** | J_PWR cavity 1 → U1 **5V J2.19** and 5V_SYS |
| P1 **GND** | J_PWR cavity 2 → U1 GND and GND rail |
| P1 **EN** | SW3 first contact |
| SW3 second contact | P1 GND |
| 5 V / 2 A USB adapter | P1 **micro-USB charge input** |

SW3 closed grounds EN and turns the boost output **OFF**; SW3 open allows the onboard pull-up and turns it **ON**. It is not in series with the battery's high-current lead. Label its physical ON/OFF direction accordingly.

The PowerBoost pad labeled **USB** is the charge-input voltage, and **BAT** is the battery voltage; neither is the boosted rail. Use its **5V** pad for the system. The **VS** load-sharing intermediate rail is also not this system's regulated light supply. EN and LBO can rise toward battery/intermediate voltage; this reference does not connect them directly to ESP32 GPIO.

Keep a compatible B1 attached during PowerBoost use, as its manufacturer requires. B1 is protected, but the board/pack still need a mechanically protected enclosure and correct connector polarity.

In this mode the **ESP32 micro-USB port remains unplugged**. Game data travels over BLE. For programming, turn off and physically disconnect the PowerBoost output from U1 before connecting U1 USB. No simultaneous USB/external controller supply is specified.

J_PWR is a keyed removable 2-way pair, defined as 1=boosted 5V and 2=GND. Choose the actual connector family/contact rating for measured current with margin and record cavity orientation/polarity. Unplug this pair to isolate P1's output from the controller/system rail. Turning EN off alone is not the specified source-isolation procedure.

## Harness and physical routing

J1 cavity order is a **design definition**, not a universal JST order: 1=5 V, 2=GND, 3=5 V buffered DATA. Photograph/label the purchased connector's actual cavity orientation and verify continuity before mating. A mirrored mating view can reverse a drawing's left/right positions.

Run the light harness beside the short pressure tube, with separate strain relief at ball and pod. Keep the neck adapter sealed. Neither the wire nor an exposed PCB should penetrate the bladder wall. Avoid carrying a long I²C bus out to the ball: U2 stays in the nearby pod, connected pneumatically through the tube.

Wire crossings without a junction dot are not connections. A filled dot identifies a shared electrical net. Purple dashed paths in the sheets are pneumatic/mechanical or control annotations, not electrical jumpers unless explicitly labeled as such.
