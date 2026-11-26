# Assembly bring-up, characterization, and calibration

This is the **test procedure to run on future hardware**, not a report of measurements already taken. Start with USB power and the external pod; add portable power after the core circuit works. Keep a build log with photographs, exact board/pack labels, component revisions, ball/tube identity, settings, and observed results. See [measurement bench SVG](../../diagrams/svg/12-pressure-and-calibration-bench.svg).

## 1. Inspect and wire without power

1. Confirm U1 is the 38-pin ESP32-DevKitC V4/WROOM-32E and U2 is the specified MPRLS breakout. Compare labels with the [controller header SVG](../../diagrams/svg/13-controller-header-map.svg). Connector pin numbering is distinct from GPIO numbering.
2. Locate U3's notch/dot. In top view the 14-pin DIP numbers run counterclockwise from pin 1; do not mirror the drawing when soldering from below.
3. Check the [connection table](connections.md), including unused buffer inputs/enables. Verify R1=330 Ω, R2=100 kΩ, C1=100 nF, C2=1000 µF/10 V. Electrolytic negative stripe goes to GND.
4. Use continuity to verify each intended net and check for unintended shorts between supply, ground, and data. Capacitors may produce a temporary continuity indication while charging from the meter; interpret that correctly rather than declaring a short from one beep.
5. Verify J1 cavities end-to-end on the disconnected harness: 1=5V_SYS, 2=GND, 3=buffered DATA. Record an actual mating-face photograph. Check the removable portable output connector similarly.
6. Check battery polarity independently before mating B1/P1. A physically fitting third-party JST does not establish correct polarity. Leave battery and PowerBoost output disconnected for the first bench run.

## 2. Bring up the controller and pressure sensor

Power only U1 from its data-capable USB cable. Use development firmware to initialize I²C explicitly on SDA=GPIO21, SCL=GPIO22 at a proposed starting 100 kHz. Check for address **0x18**; a scanner finding a device does not prove valid pressure conversions.

Use the manufacturer's MPRLS library or its documented transaction sequence. Record library and firmware versions. Check the returned pressure unit before converting: for a library returning hPa, `pressure_kPa = pressure_hPa / 10`. Reject conversion errors, busy/incomplete data, non-finite output, and sensor status faults. Do not turn failed reads into zero squeeze values.

With the port open to dry room air, compare absolute pressure with a suitable reference. Attach the sealed network and record relaxed pressure separately. Verify multiple squeezes cause pressure rise and full release returns toward the recorded baseline. Log device timestamps and valid conversions; printing the same cached sample repeatedly is not a higher sample rate.

Proposed acquisition starting point: **30–50 valid samples/s**, subject to measured sensor conversion timing. Start with simple filtering and inspect both unfiltered and filtered traces. Evaluate delay and peak attenuation using actual squeeze speeds before choosing filter settings.

## 3. Establish the assembled ball's usable pressure range

The MPRLS model measures **0–25 psi absolute**, approximately **0–172.4 kPa absolute**. At a hypothetical 101.3 kPa relaxed baseline, numerical headroom to the top of the sensor span is about **71.1 kPa**. Pre-inflation, actual ambient conditions, and temperature change this headroom. This example is a range calculation, not a permitted squeeze target.

Measure the actual relaxed and largest intended prototype pressures using a suitable reference instrument and controlled loading. Keep margin from sensor span limits; the operating span is not an overload-survival rating. If pressures approach the span limit, revise inflation/mechanics or select a documented higher-range sensor and update the wiring/build record. Do not assume a clipped reading means a repeatable maximum force.

Define `delta_pressure = current_absolute_pressure - relaxed_baseline`. This is relative to the relaxed **ball**, not necessarily atmospheric gauge pressure. Retain the original absolute reading and baseline with their units. Do not silently clamp negative deltas or automatically re-zero during an active squeeze; diagnose drift, cooling, or incomplete relaxation first.

## 4. Check the air seal and physical response

Test the bare bladder/neck first, then repeat after cover/light/harness assembly. Close and cap the service branch for ordinary measurements. A test connection through the tee must itself be sealed.

| Check | Procedure | Record |
| --- | --- | --- |
| Relaxed stability | Let the assembled ball equilibrate without touching; observe baseline over the intended session interval | Pressure change, ambient/temperature context, settling time |
| Leak test | Use a controlled deformation or pressure fixture and observe decay after thermal/mechanical settling | Initial/final pressure, duration, fixture position; separate leak from viscoelastic relaxation |
| Release recovery | Repeat equal controlled squeezes and fully release | Baseline return, residual deformation, cycle-to-cycle variation |
| Orientation | Repeat reference loading at several ball/contact orientations | Difference at comparable load; no claim of perfect directional invariance |
| Speed/hold | Compare slow, fast, and held deformation | Response delay, peak change, relaxation/hysteresis |
| Tube routing | Repeat with final length, tee, connector retention and normal bends | Kink sensitivity, dead-volume effects, tug-induced artifacts |
| Comfort/assembly | Inspect seam, cap edge, covered solder, neck position and tube exit | Hand fit and release; no hard part in the grip region |
| Fatigue | Repeat documented cycles appropriate to the intended prototype evaluation | Seam/neck changes, drift, soft-cover damage; acceptance count remains to be set |

Do not equate pressure decay entirely with leakage: gas cooling and elastic relaxation can also cause decay. Use controlled references and repeat conditions. Acceptance limits for leakage, noise, latency, fatigue and ergonomic fit are to be agreed before reporting a successful physical design.

## 5. Bring up the light

Connect the [buffer/light circuit](../../diagrams/svg/05-light-buffer-circuit.svg) with power removed. Measure 5V_SYS and 3V3 after power-up. Confirm the system rail supplies U3/L1 while U2 VIN receives 3V3.

Use seven RGB pixels and begin at a firmware brightness limit of **32/255** as an engineering setting. Test green, yellow, and red separately; check actual channel order. Avoid full-white startup patterns. R2 holds the buffer input low during reset but does not by itself clear a pixel's previously latched color; firmware must explicitly initialize/clear the pixels on boot.

Check physical feedback against below/inside/above target classifications using labeled simulated inputs before real sessions. A live green crossing while pressure rises must not finalize a success. Verify idle, paused, stale-link, invalid-sensor and reconnect states clear misleading exercise feedback. Include directional words/arrows in the host because red/yellow alone do not identify under-squeeze versus overshoot.

## 6. Measure the power budget before portability

For seven older-style RGB pixels, **60 mA/pixel at full white** is a conservative planning estimate, so seven could use approximately **420 mA** at full white. Actual pixel revisions, brightness, colors and driver behavior vary. A 32/255 limit suggests much lower LED demand but is not an electrical current limiter or a guarantee. Add controller, radio, sensor, buffer and regulator consumption, including startup/radio peaks.

Check aggregate current against the actual USB source, cable and U1 power path. The bench wiring sends LED current through U1's USB-derived 5 V header; a laptop USB rating is not proof that every cable/board connection supports that current. Measure voltage drop/reset behavior under the configured maximum LED and radio load.

For portable mode, estimate battery input separately:

```text
I_battery ≈ V_output × I_output / (V_battery × conversion_efficiency)
runtime ≈ usable_battery_energy × average_efficiency / average_system_power
```

Example only: 5.2 V × 0.6 A / (3.2 V × 0.85) ≈ **1.15 A battery current**. The linked reference-cell datasheet lists **1.5 A maximum constant discharge**. A boost board capable of about 1 A output does not make that output permissible for every battery across its discharge range. Keep current below the actual purchased pack's rating with suitable margin; verify peaks and heat. Revise the power configuration if it cannot meet the measured load.

The reference pack's nominal energy is 3.7 V × 2.5 Ah = **9.25 Wh**; usable energy depends on discharge, cutoff, aging and temperature. Do not advertise runtime from nominal capacity alone.

## 7. Add portable power

Disconnect U1 USB. Wire P1 boosted **5V** and GND through the removable output connector to U1's 5 V/GND system rail. Attach the polarity-checked compatible B1. Verify SW3 closed=OFF, open=ON. Its EN control does not disconnect the charging input or make every P1/B1 node unpowered.

Check startup, BLE operation, configured LED maximum, rail voltage, current and temperatures through a representative run. Charge through P1 micro-USB using the specified quality 5 V/2 A supply with B1 attached. Verify the actual pack permits the 1 A charging rate; the reference PID 328 does. Check charge/load temperatures before enclosing. For controller programming, disconnect P1 output physically before U1 USB is connected.

Low-battery indication is on P1; LBO is not directly GPIO-compatible in this reference. No MCU battery telemetry or automatic battery cutoff circuit is specified beyond the pack/board behavior. Add a validated divider/buffer/monitoring design if that feature is later required.

## 8. Calibrate a Newton estimate only if needed

Use a force gauge/load cell with documented calibration and a repeatable contact fixture. Record force/pressure pairs for loading and unloading, multiple orientations, contact arrangements, speeds and repeated trials. Compare realistic hand-like contact with the calibration fixture; a single platen result is not automatically a whole-hand grip measurement.

Fit an appropriate model only after the observations support one. Validate on held-out trials, report error and the conditions/range where it applies, and preserve coefficients, fixture geometry, reference instrument, ball/tube/inflation identity, date, firmware/filter versions and uncertainty. Save force as **estimated_force_N** with a calibration ID; leave it null when unavailable/outside the validated envelope. Re-check after replacing the sleeve/bladder/tube or changing inflation.

Zeroing removes the present baseline; it does not replace force calibration. Target windows narrower than measurement uncertainty cannot support reliable precision classification. Pressure-control performance remains useful without claiming calibrated clinical strength change.

## 9. Integrated acceptance scenarios and diagnosis

Verify one completed squeeze/release produces one repetition; a long hold does not create extra attempts; low and high inputs both miss; only success advances; a miss retries the same target; and faults invalidate events rather than score them as ordinary misses. Check target acknowledgements, stale input, pause, reset, reconnect, summary accounting and bounds on configured adaptation. See [integration](integration.md).

| Symptom | First checks |
| --- | --- |
| No sensor address/data | VIN/GND, GPIO21/22 assignment, SDA/SCL swap, exact breakout, readiness/error handling |
| Pressure barely changes | Closed/capped service valve, neck seal, sleeve contact, actual air bladder, tube fit/kink |
| Reading stays elevated after release | Complete mechanical release, warming, bladder creep, baseline policy, trapped compression |
| Light flickers or controller resets | Common GND, 5V_SYS droop, power budget, C1/C2, AHCT part, short data route, R1 at DIN |
| Wrong light colors | Actual pixel channel order, RGB versus RGBW substitution, firmware pixel count |
| Light stays green after fault | Explicit pixel clear, stale-target watchdog, host feedback freshness, boot reset behavior |
| Portable mode fails | B1 polarity, P1 5V rather than USB/BAT/VS, EN state, battery attachment, current/voltage/heat |
| Same load gives different result | Contact geometry/orientation, inflation, material hysteresis, timing/filter and changed tube |

Preserve measured evidence and failed checks in the build log. This documentation's SVG/XML checks establish artifact correctness; they do not stand in for these hardware tests.
