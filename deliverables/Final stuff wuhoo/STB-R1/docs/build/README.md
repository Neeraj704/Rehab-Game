# Physical build and connection package — STB-R1

This package turns the concept into a **specific recommended prototype design**. It documents how to make the pneumatic ball, connect real components, and route information to the game. It has been checked against the referenced component documents and rendered diagrams; hardware has not been assembled, purchased, or tested.

The supplied [Dropped Image.png](../../Dropped%20Image.png) is the visual reference for photographed components and routed wires. Its robot parts are not components of this project.

## Open the diagrams

- [Master SVG](../../diagrams/svg/00-master.svg): combines all 13 detailed sheets into a zoomable poster.
- [Diagram gallery](../../diagrams/index.html): local visual index; click a preview to open its SVG.
- [SVG catalog](../../diagrams/README.md): sheet descriptions and editing/export notes.
- [Vector PDF](../../diagrams/build-atlas.pdf): 13 separate detail pages for printing or sharing.

Every SVG embeds the component photographs as image data. Wires, labels, symbols, cross-sections, and dimensions are editable vector elements. The originals and provenance remain in [assets/components](../../assets/components/README.md). Generic mechanical parts and passives are drawn as vector illustrations because no exact purchasable part has been selected for those items.

## Read the build documents

| Document | Contents |
| --- | --- |
| [Bill of materials](bill-of-materials.md) | Every required, optional, mechanical, power, and assembly item |
| [Connections](connections.md) | Electrical pin table, logic levels, unconnected pins, connectors, and power alternatives |
| [Ball and pod fabrication](fabrication.md) | Sleeve/bladder construction, sealed pressure network, lighting, enclosure, and assembly sequence |
| [Bring-up and calibration](bring-up.md) | Assembly checks, initial sensing/light tests, power measurements, calibration, and fault diagnosis |
| [Integration and operating behavior](integration.md) | Firmware/host responsibilities, feedback path, sessions, retries, and progress |
| [Sources and design decisions](sources-and-decisions.md) | Component evidence, photo attribution, selection rationale, and unresolved details |

## The selected reference configuration

**Core:** Espressif ESP32-DevKitC V4 with ESP32-WROOM-32E → Adafruit MPRLS breakout (PID 3965, I²C, 0–25 psi absolute) → TI SN74AHCT125N data buffer → Adafruit NeoPixel Jewel RGB (PID 2226, seven pixels).

**Physical input:** sealed elastic air bladder inside a soft sleeve → neck adaptor → short tube → low-volume tee → pressure sensor port. The tee's service valve stays closed during sensing. A translucent light cap sits at the ball neck; rigid boards and battery sit in a protected external pod.

**Wired mode:** a data-capable USB cable powers/connects the ESP32 to the laptop; the battery boost output is physically disconnected. The ESP32's USB-derived 5 V rail powers the buffer and light; its regulated 3.3 V rail powers the pressure breakout.

**Portable mode:** protected Adafruit 3.7 V / 2500 mAh LiPo (PID 328) → PowerBoost 1000C (PID 2465) → approximately 5.2 V system rail → ESP32 5 V header, LED, and buffer. The ESP32 USB port is disconnected; BLE supplies the game connection. Charging is through the PowerBoost micro-USB, with the compatible battery attached.

The microcontroller's USB power and external power inputs are **mutually exclusive** in Espressif's documented design. These sheets do not specify a dual-source automatic switch or a data-only programming cable. Disconnect the boost output before plugging USB into the ESP32.

The prototype pod avoids putting full-size boards or a LiPo in the ball's squeeze zone. A fully integrated final ball needs a smaller PCB, a mechanically isolated compartment, and re-evaluation of grip comfort and sensing. The diagrams show a practical prototype, not a miniature product already proven to fit.

## What remains to measure

Actual bladder pressure range, sealed construction reliability, squeeze resistance, user fit, power/current, latency, sensor orientation effects, force-estimation accuracy, and clinical target bands. Proposed dimensions and sampling/brightness settings are engineering starting points. Pressure is directly measured; Newton estimates require assembled-ball calibration. Patients continue to see target/effort feedback rather than engineering thresholds.
