# Research findings and source register

Sources inspected on **12 November 2026**. Research supports engineering reasoning; it does not validate an assembled ball, clinical effectiveness, or an unbuilt game. The original project material is indexed in [the source inventory](../sources/source-inventory.md).

## Findings that affect the design

1. **Pneumatic sensing is a useful placement direction, not a force-calibration shortcut.** Enclosed fluid pressure changes are transmitted through the fluid [S1]. In a small connected air bladder, this helps a port sense squeezes from varied locations. Shape, shell elasticity, grip contact, and compression dynamics still determine pressure response to force.
2. **BME280 needs a pressure-range check before selection.** It is an absolute barometric sensor with a stated 300–1100 hPa full-accuracy operating range [S2]. Baseline atmospheric pressure and inflation consume much of that range. The table separately includes 1100–1250 hPa accuracy at 25–40 °C. Do not equate an absolute-maximum pressure rating, fine resolution, or extended condition with validated squeeze measurement.
3. **A single embedded FSR has a load-path problem.** The manufacturer explicitly states that measurement depends on actuation mechanics and electronics [S3]. More sensing zones can help coverage, but total force still needs a defined mechanical model and calibration.
4. **Exact electronics matter.** The original ESP32 series supports Wi-Fi and Bluetooth [S4]. This is evidence for those listed parts, not every ESP32 family board, every Arduino, or any promised USB/BLE implementation.
5. **A browser game can provide input and audio, with host-specific integration work.** Web Serial, Web Bluetooth, and Web Audio provide relevant capabilities [S5–S7]. Serial/Bluetooth browser support is limited; BLE and Bluetooth Classic are distinct. The actual laptop/browser/board combination must be tested.
6. **Pressure-controlled rehabilitation games already exist.** PLAYWORK's official PLAYBALL page describes pressure/motion sensing, personalized games, and progress tracking, including a press/release spaceship game [S8]. The project's specific value should focus on its own hand-focused form, graded target gaps, feedback, accessibility, and documented performance rather than unsupported first-of-its-kind claims.

## Inspected references

| ID | Source | What was verified | What it does not establish |
| --- | --- | --- | --- |
| S1 | [OpenStax — University Physics, 14.3, Pascal's Principle and Hydraulics](https://openstax.org/books/university-physics-volume-1/pages/14-3-pascals-principle-and-hydraulics) | Pressure-change transmission in an enclosed fluid; force/area relationship in controlled piston examples | A force model or precision claim for a compressible-air elastic therapy ball |
| S2 | [Bosch Sensortec — BME280 datasheet](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bme280-ds002.pdf) | Retrieved PDF; revision 1.23, January 2022; package, voltage/interface specs, pressure range and accuracy table | Assembled-ball pressure range, fit, Newton accuracy, or clinical suitability |
| S3 | [Interlink Electronics — FSR 400 series](https://www.interlinkelectronics.com/fsr-400-series) | Manufacturer page advertises force sensing from 0.2–20 N and describes mechanics-dependent measurement | Every FSR's range, universal Newton conversion, or project sensor performance |
| S4 | [Espressif — ESP32 series datasheet](https://www.espressif.com/sites/default/files/documentation/esp32_datasheet_en.pdf) | Retrieved PDF version 5.3; listed original ESP32 variants and radio/peripheral capabilities | Capabilities of unspecified ESP32-S/C/H variants or a selected project board |
| S5 | [MDN — Web Serial API](https://developer.mozilla.org/en-US/docs/Web/API/Web_Serial_API) | Websites can access supported serial devices; limited browser availability and secure-context/permission requirements | Browser support on the user's exact laptop or a tested device link |
| S6 | [MDN — Web Bluetooth API](https://developer.mozilla.org/en-US/docs/Web/API/Web_Bluetooth_API) | BLE peripheral access; limited availability; secure context, permissions, and activation considerations | Generic Bluetooth Classic access or working BLE on every host/browser |
| S7 | [MDN — Web Audio API](https://developer.mozilla.org/en-US/docs/Web/API/Web_Audio_API) | Web audio processing/playback and connection to host speakers | A Figma audio feature, completed game audio, or tested autoplay behavior |
| S8 | [PLAYWORK — PLAYBALL](https://www.playwork.me/playball) | Manufacturer describes force/pressure and movement sensing, game control, personalization, and tracking | Independent clinical-effectiveness evidence, exact sensing construction, or a benchmark for this prototype |

PLAYWORK's promotional uniqueness, treatment, and certification language was not independently validated and is not adopted as evidence for this project. Component/vendor statements are not a substitute for testing the proposed assembly.

## Specific verified details to retain

From BME280 **section 1.3, Table 3**:

- Full-accuracy operating pressure: **300–1100 hPa**.
- Listed absolute accuracy: **±1.0 hPa at 300–1100 hPa, 0–65 °C**.
- Separately listed accuracy: **±1.5 hPa at 1100–1250 hPa, 25–40 °C**.
- Pressure output resolution at highest oversampling: **0.18 Pa**. This is resolution, not absolute accuracy or assembled-system precision.
- The cover's **1-second response time** is under humidity parameters, not pressure parameters.

The BME280 cover gives a **2.5 × 2.5 × 0.93 mm** bare package, **I²C/SPI**, **1.71–3.6 V VDD**, and **1.2–3.6 V VDDIO**. The actual breakout, wiring, and sealed chamber are larger and must be designed separately.

From Interlink's page:

> “Measurement is dependent on actuation interface, mechanics, and measurement electronics.”

Its stated part-to-part force repeatability of **±6% within a single batch** is not a universal absolute-accuracy guarantee. It must not be relabeled as the accuracy of this ball.

## Unverified and deferred references

- **MPS20N0040D:** named by the user. No authoritative manufacturer datasheet for the exact part/module was verified. Range, output, excitation, conditioning, accuracy, and supplier remain open.
- **Honeywell ABP/ABP2:** a possible ported pressure-sensor family. Datasheet attempts returned unavailable responses; the product page did not yield usable specification text. No exact-part specs are asserted here.
- **NXP MPX-family:** a possible alternative; attempted MPX5010 document/product URLs returned 404. No family/part specifications are asserted here.
- **Sphero Mini:** described in PDF pages 8–10. The product route returned HTTP 429, and an attempted support route yielded a generic support page rather than exact specifications. Its details here are attributed to the supplied presentation rather than independent current verification.
- **Figma sound/live hardware:** no authoritative current Figma documentation or installed plugin was inspected. Treat it as a design/simulation tool until the actual capability is established.
- **Clinical effectiveness and prescriptions:** no clinical trial, clinician-approved force bands, or validation protocol for this specific prototype was supplied or established. The notes preserve the existing requirement for physiotherapist-approved exercise limits.

Research URLs can change. Exact component procurement and clinical measurement claims need fresh, part-specific evidence when those tasks begin. The practical next hardware investigation is measuring an initial bladder's pressure envelope and grip dependence, not choosing a part solely from advertised bit depth.
