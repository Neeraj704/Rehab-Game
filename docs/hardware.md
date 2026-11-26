# Hardware, sensing, and calibration

**Status:** research and design preparation. The pneumatic core is the revised concept. Parts, dimensions, accuracy, and assembly are not finalized. Source IDs refer to [research](research.md).

**Current detailed reference:** [STB-R1 build guide](build/README.md) and [SVG atlas](../diagrams/README.md) now specify a recommended ported MPRLS/ESP32/light circuit, ball construction and external-pod assembly. The candidates discussed here preserve earlier context. STB-R1's mechanical dimensions and measurement behavior require physical validation.

## Answering the professor's placement question

The original question is whether a sensor senses at the outer body or only at the middle, how large it is, and how precisely it measures a squeeze.

A flat FSR senses load that reaches its **active face through the surrounding mechanics**. It does not directly sense every part of the ball. Placing it at the center does not make its response omnidirectional. Side loading, a missed active area, uneven foam compression, and shell deformation can change the reading for the same applied load. The user's 20 N versus 5 N example illustrates this concern; it is not a measured project result.

In the revised pneumatic design, the outer body compresses a connected air volume. A protected pressure sensor reads the pressure through a sealed port/tube. It can sit beside the bladder or in a protected internal compartment; it does not need its sensing face under the fingers. The important placement is the **continuous pressure connection**, not the geometric center of the ball.

This answers coverage but not guaranteed force precision. The air communicates pressure changes; the complete shell, bladder, connection, and calibration determine how well the measurement represents a squeeze. The final report should state measured error, repeatability, orientation dependence, and operating range rather than “perfect 360-degree precision.”

## Pressure is not grip force

For a simplified piston of known area:

```text
pressure = force / area
incremental force = pressure rise × effective area
1 Pa = 1 N/m²
1 kPa = 1,000 Pa
1 hPa = 100 Pa
```

The appropriate squeeze signal is generally a pressure **change**, not atmospheric absolute pressure. A simplified estimate is `F = ΔP × A_effective`, but a deforming ball has no fixed, known piston area. The hand contacts a changing surface, the shell supports some load, and membrane tension contributes to the response. Multiplying by the ball's total surface area or an assumed finger contact area is not a valid universal grip-force conversion.

A pneumatic ball may have approximately uniform internal air pressure after equilibration while producing different pressure increases for equal loads applied in different ways. The user's improvement is mechanically plausible, but uniform pressure does not establish orientation-independent Newton accuracy. Pascal's principle supports pressure transmission, not a calibration of this ball [S1].

For an airtight gas volume, the ideal-gas relationship is approximately `P_absolute × V = n × R × T`. Compression changes volume; hand warming and compression speed also affect temperature. The bladder's material response, tubing, and sensor filtering affect the observed time response. Slow squeeze tests alone do not validate fast game input.

Keep these quantities separate:

| Quantity | Meaning | Unit/status |
| --- | --- | --- |
| Raw reading | ADC count or sensor digital output | Device-specific |
| Absolute pressure | Pressure relative to vacuum | Pa or kPa |
| Gauge pressure | Pressure relative to ambient | Pa or kPa |
| Squeeze pressure change | Pressure relative to the ball's relaxed baseline | Pa or kPa |
| Relative effort | A declared mapping over a reference input range | Dimensionless; not automatically a physiological percentage |
| Estimated force | Calibration-derived estimate for defined conditions | N, with calibration identity and uncertainty |

The intended code can ultimately evaluate Newton windows. Before validating force calibration, development must retain an explicit pressure/relative-input mode rather than rename pressure as Newtons.

## Proposed pneumatic assembly

```text
Soft outer grip surface
    ↓ transfers deformation
Airtight elastic bladder
    ↓ sealed pressure connection
Protected pressure sensor
    ↓ digital bus OR conditioned analog measurement
Microcontroller
    ↔ laptop game connection
    → light driver / visible LEDs
```

Potential layers and design responsibilities:

- **Outer surface:** comfortable grip, appropriate friction, compressibility, durability, and return to shape. Material hardness and wall thickness change both exercise resistance and calibration.
- **Bladder:** airtight, repeatably elastic, securely connected, and able to recover after compression. Initial inflation is part of the device configuration.
- **Pressure path:** sealed fittings, minimal avoidable volume, no collapsed tube during squeezing, and an unobstructed sensing path. A tube adds volume and may affect response time.
- **Electronics protection:** isolate the board and power source from squeeze loads and hard contact points. Do not leave a rigid core directly in the active grip region without evaluating comfort and sensing effects.
- **Visible light:** a translucent protected ring/window or suitably integrated strip. An exposed strip that bridges large deformation could affect comfort and durability; exact construction is unresolved.

An external electronics enclosure connected by a tube may be a practical first proof of concept. It separates pressure validation from miniaturization. It is a **proposed staging option**; the intended final ball still needs ergonomic integration.

## Comparing sensing approaches

| Approach | Potential advantage | Main limitations to measure |
| --- | --- | --- |
| Single flat FSR in foam | Simple inexpensive demonstration of input | Active-area dependence, loading direction, nonlinearity, hysteresis, shell load path |
| Three/four-zone FSR array around a core | Wider coverage and some location information | Zones may share/miss load; summing outputs is not automatically total force; extra wiring/calibration |
| Mechanical concentrator onto FSR or load cell | More controlled sensing load path | Rigid parts alter grip, can create hard spots, and need overload protection |
| Airtight bladder with ported pressure sensor | Pressure changes reach one connected sensing path from varied squeeze locations | Force conversion, leaks, inflation, shell behavior, thermal effects, loading speed, and range selection |

Interlink explicitly says FSR measurement depends on the actuation interface, mechanics, and measurement electronics [S3]. Sensor resolution and advertised component specs are not the accuracy of a sensor embedded in this ball.

## Pressure sensor candidates

### BME280: verified specifications, limited fit

Bosch's BME280 is an absolute barometric pressure, humidity, and temperature sensor with I²C/SPI interfaces. The inspected datasheet specifies a **300–1100 hPa full-accuracy operating pressure range**, a bare package of **2.5 × 2.5 × 0.93 mm**, main supply **1.71–3.6 V**, and interface supply **1.2–3.6 V** [S2]. A breakout board is larger than the bare package.

For illustration, at a relaxed **1013 hPa absolute** baseline, reaching 1100 hPa permits about **87 hPa = 8.7 kPa** increase within that stated full-accuracy range. Pre-inflation raises the baseline and reduces this headroom. The datasheet also lists an accuracy condition at **1100–1250 hPa and 25–40 °C**; the sensor should not be described as necessarily clipping at 1100 hPa. This extended condition still does not make it a general-purpose wide-range squeeze sensor.

Its pressure resolution is not Newton accuracy. Its **1-second response-time headline concerns humidity**, not a guaranteed pressure-response delay. Actual pressure acquisition and filtering settings must be chosen from the pressure measurement timings.

It also lacks the convenient hose ports of a dedicated pneumatic transducer: its sensing opening needs exposure to the sealed air volume through a protected chamber. A good low-pressure demonstration is possible if measured ball pressures fit its conditions, but it is not yet the selected sensor.

### MPS20N0040D: user-named candidate, specification unresolved

The user named this as an alternative. An authoritative manufacturer datasheet for the exact purchasable part was **not verified in this research session**. Do not lock its range, accuracy, wiring, excitation voltage, or output format from a marketplace title.

If the actual device is a small bridge-output transducer, it needs appropriate excitation and analog conditioning/ADC; it is not interchangeable with a digital I²C barometer. Confirm whether the supplied module includes that circuitry and whether its port arrangement measures gauge, differential, or absolute pressure.

### Other ported transducers

A documented gauge/differential pressure sensor may be a better fit than a weather barometer because of its pressure range and tube connection. Honeywell ABP/ABP2 and NXP MPX-family devices are **candidates for later comparison only**. Attempts here did not retrieve authoritative exact-part documents; no specifications for these families are treated as verified project facts.

Select a part after measuring the bladder's pressure envelope. Consider operating range, overpressure rating, resolution, compensated accuracy, temperature behavior, sample timing, supply/interface compatibility, port geometry, local availability, price, and how it fits in the ball. Operating range and survivable overpressure are different specifications.

## Microcontroller, connection, light, and power

“Data chip” in Audio 4 maps mainly to the microcontroller: it runs firmware, reads the sensor, conditions data, and communicates with the game. Storing session history may belong on the host rather than requiring a separate storage chip inside the ball.

An Arduino-compatible board is an option, not a complete component specification. An ESP32-family board is another option. The inspected original ESP32 series document supports Wi-Fi/Bluetooth capabilities [S4], but **ESP32 family variants differ**; do not assume every variant provides every radio or native USB.

Digital sensors can use I²C/SPI when the exact board supports the required levels. Bridge/analog transducers may need an amplifier, ADC, and stable excitation. Use proper level compatibility; the existence of a USB/5 V board supply does not make a 3.3 V sensor or GPIO 5 V tolerant.

Lighting needs a compatible driver and a power budget. Current green/yellow/red feedback must be based on the active obstacle. This requires either sending the target window to the microcontroller or sending classification commands from the host. Define startup, disconnected, calibration, and idle light behavior so a stale green signal cannot imply a valid current squeeze.

For an initial bench prototype, wired power can simplify pressure/game validation. A portable ball needs a selected power source, protection, charging arrangement if rechargeable, strain relief, and mechanical isolation from squeeze loads. Battery chemistry, capacity, runtime, charging location, and enclosure are all open decisions.

## Proposed assembled-ball calibration

1. Define the measurable claim: squeeze-pressure control, a force estimate in a defined fixture, or clinically comparable grip measurement. These need different evidence.
2. Record ball ID, shell/bladder construction, inflation, sensor/board, calibration method, and environmental conditions.
3. Measure relaxed baseline and sensor noise. Check that a relaxed ball returns consistently after repeated squeezes.
4. Apply a range of reference loads using a known force instrument and defined contact geometry. Randomize or vary load order; test rising and falling loads to expose hysteresis.
5. Repeat with different orientations, contact positions, realistic grip shapes, loading speeds, and sustained holds.
6. Fit a pressure-to-force model only if the data support it; evaluate on held-out measurements and relevant orientations. Do not report training fit as validated accuracy.
7. Record bias, absolute error, repeatability, hysteresis, drift, delay, and saturation. Define the valid envelope and uncertainty before adopting narrow Newton windows.
8. Re-check after assembly changes, material aging, changes in inflation, or a changed sensor. A baseline zero check does not replace force calibration.

Reference masses can generate known force through `F = m × g` in a controlled fixture, but placing a weight on a ball is not by itself validation of human whole-hand grip force.

If users or grips produce materially different mappings, report pressure/relative performance rather than a universal force claim. A threshold window narrower than measurement uncertainty will not yield trustworthy precision scoring.

## Evidence needed before a final physical design claim

The [STB-R1 SVG atlas](../diagrams/README.md) now supplies cross-sections, sensing/pressure paths, conceptual mounting/isolation, header maps and connection/power diagrams. Proposed envelopes are documented; manufacturing dimensions and assembled-ball measurement results still require actual components and physical tests.
