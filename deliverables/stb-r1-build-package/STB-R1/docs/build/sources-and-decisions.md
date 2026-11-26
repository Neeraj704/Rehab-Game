# Sources, selection rationale, and unresolved decisions

STB-R1 is a **specific recommended documentation configuration**, chosen to make the requested wiring/assembly diagrams concrete. It is not a list of owned components or proof of physical manufacturing. The user's supplied sources remain unchanged. Their pneumatic core, graded squeeze window, lights, digital sound, hidden engineering thresholds and approved adaptation constraints take precedence.

## Primary evidence for the selected electrical parts

References were retrieved in this workspace on 12 November 2026. Saved files below permit offline inspection. Component pinouts and product revisions must still be matched to the actual purchased modules.

| ID | Primary reference / local copy | Supported design facts |
| --- | --- | --- |
| H1 | [Espressif ESP32-DevKitC V4 guide](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-devkitc/user_guide.html), [local text](../../assets/reference-docs/devkit-guide-extracted.txt), [schematic PDF](../../assets/reference-docs/esp32-devkitc-v4-schematic.pdf), [dimensions PDF](../../assets/reference-docs/esp32-devkitc-v4-dimensions.pdf) | J2/J3 pin tables, USB-to-UART, 3.3 V/5 V pins, mutually exclusive power inputs; guide includes WROOM-32E variants |
| H2 | [Adafruit MPRLS overview](https://learn.adafruit.com/adafruit-mprls-ported-pressure-sensor-breakout/overview), [pinouts](https://learn.adafruit.com/adafruit-mprls-ported-pressure-sensor-breakout/pinouts), [guide PDF](../../assets/reference-docs/mprls-guide.pdf), [pinout text](../../assets/reference-docs/mprls-pinouts-extracted.txt), [product 3965](https://www.adafruit.com/product/3965) | 0–25 psi absolute pressure, 2.5 mm × 3.7 mm port, suggested 3/32 inch ID tubing, VIN/GND/SDA/SCL, regulation/level shifting, optional RST/EOC |
| H3 | [TI SN74AHCT125 datasheet](https://www.ti.com/lit/ds/symlink/sn74ahct125.pdf), [local PDF](../../assets/reference-docs/sn74ahct125.pdf) | Four buffers, active-low enables, specified 4.5–5.5 V operation, 2 V input-high threshold, exact PDIP pins |
| H4 | [Adafruit RGB Jewel product 2226](https://www.adafruit.com/product/2226), [local product text](../../assets/reference-docs/jewel-product-extracted.txt), [NeoPixel best practices](https://learn.adafruit.com/adafruit-neopixel-uberguide/best-practices), [local guide text](../../assets/reference-docs/neopixel-guide-extracted.txt) | Seven RGB smart pixels, 23 mm PCB, PWR/GND/IN/OUT, common ground, suitable level shifting, 300–500 Ω series data resistor and 500–1000 µF supply capacitor guidance |
| H5 | [PowerBoost 1000C product 2465](https://www.adafruit.com/product/2465), [pinouts](https://learn.adafruit.com/adafruit-powerboost-1000c-load-share-usb-charge-boost/pinouts), [guide PDF](../../assets/reference-docs/powerboost-1000c-guide.pdf), [pinout text](../../assets/reference-docs/powerboost-pinouts-extracted.txt), [product text](../../assets/reference-docs/powerboost-product-extracted.txt) | Approximately 5.2 V boost, 1 A charge rate, load sharing, battery required, 2 A-quality charging supply, EN grounded=OFF, USB/BAT/VS distinguished from 5V, GPIO-incompatible EN/LBO levels |
| H6 | [Protected LiPo product 328](https://www.adafruit.com/product/328), [product text](../../assets/reference-docs/battery2500-extracted.txt), [linked cell PDF](../../assets/reference-docs/lipo-2500mah-datasheet.pdf) | 3.7 V/2500 mAh pack, protection/JST-PH, product recommended charge ≤1200 mA, linked cell maximum constant charge/discharge 1500 mA; verify actual supplied cell/revision |

The primary sources establish individual component facts. They do not validate the assembled ball's force accuracy, sample rate, comfort, longevity, thermal behavior or clinical benefit. The electrical diagram is a source-backed reference design rather than a measured circuit-performance report.

## Selection decisions

| Choice | Reason and consequence |
| --- | --- |
| ESP32-DevKitC V4/WROOM-32E | Exact documented headers, wired serial and BLE option on one development board. Clone/variant substitutions require their own physical map. |
| Ported MPRLS breakout | Convenient sealed tube connection and digital measurement; avoids fabricating a chamber around a barometer or selecting an undocumented bridge module. Absolute span still must fit measured ball pressures. |
| Breakout VIN from 3V3 | Controller-facing I²C stays at 3.3 V. The breakout's 3Vo is an output, not the chosen supply input. |
| NeoPixel Jewel RGB | Compact seven-pixel light under a protected neck diffuser; avoids stretching a rigid PCB around the squeeze surface. It provides the requested colors without three separate analog LED drive circuits. |
| AHCT125 at 5V_SYS | TTL-compatible input accepts ESP32 3.3 V high and supplies a fast 5 V data signal. HC125/slow I²C shifters are not interchangeable assumptions. |
| External pod | Protects full-size boards/pack and makes the pneumatic core measurable before miniaturization. Portable mode remains a ball-to-pod tethered prototype. |
| USB first, separate portable mode | Simplifies bring-up and respects Espressif's one-power-input requirement. A removable boost output connection prevents mistaken dual supply. |
| PowerBoost 1000C + PID 328 | Concrete load-sharing charge/boost and a pack whose documented charge limits support 1 A. Discharge/current/heat margins still require measured verification. |
| Closed service branch | Permits controlled setup/reference-pressure connection without permanently venting the air signal. |
| Host-authoritative completed-squeeze result | Preserves low/high misses and avoids granting success while an oversqueeze briefly passes through green. |

## Mechanical procurement and manufacture remain explicit

No exact durable 62 mm bladder, matching neck adaptor, soft-cover compound, tee/valve family, keyed harness family or enclosure print has been claimed as purchased/found. Their dimensions in this package are starting envelopes and procurement requirements. Generic illustrations show the connection/assembly intent, not a product photograph for an unavailable exact mechanical item.

The fabrication route is a separately sealed elastic bladder, removable ergonomic cover and mechanically retained sealed neck/tube interface. Finalize actual materials and supplier joining processes before producing manufacturing dimensions/tolerances. Factory-sealed bladders are preferred for the first build; a balloon is only a short bench demonstrator, and a drilled solid foam ball does not supply an airtight core.

## Photo and document provenance

[Component provenance JSON](../../assets/components/provenance.json) records official download URLs, creator, derivation and SHA-256 hashes. Photographs are embedded inside SVGs; vectors carry the wiring, passives, generic mechanics and annotations. The ESP32 crop is derived from Espressif's functional-overview image. Manufacturer copyright remains with the source; this package does not assert a new reuse license.

The robot wiring [reference image](../../Dropped%20Image.png) guided the photographed-component/wire style. Robot motors, servo, sonar and battery-holder components have no role in this ball's BOM.

## Decisions still needed before actual product claims

| Open decision | How to resolve |
| --- | --- |
| Owned/locally available exact parts and revisions | Read labels/product sheets and record substitutions in the BOM/design nets before assembly |
| Airtight bladder supplier, neck/seal and cover material | Acquire samples; test repeat compression, sealing, fit and resistance |
| Usable pressure span/inflation | Measure assembled relaxed/squeeze pressures, temperature drift and headroom |
| J1 and portable output connector family/cavity orientation | Purchase a suitable keyed pair, record actual cavity marks/photos and verify continuity/polarity |
| Pod/light-cap dimensions | Mock up actual boards, pack, capacitor, cable and tube bends before CAD/printing |
| Sampling/filter, serial/BLE runtime and latency | Implement and measure valid conversions and end-to-end age/response on actual host |
| Exercise limits/timing, near margin and scoring | Obtain intended approved configuration and implement traceable bounds |
| Newton/clinical strength claim | Complete appropriate reference-load calibration and comparable measurement validation |
| Fully integrated final ball | Design smaller electronics/power compartment and re-evaluate squeeze mechanics, comfort, sealing and temperature |

These unresolved decisions do not prevent completing the requested documentation. They delimit what the reference design can currently support.
