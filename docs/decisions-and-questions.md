# Decisions and deferred questions

This list preserves readiness for later tasks. **No immediate response is needed.** Confirmed intent comes from the user; proposals below can change when the user chooses the next work.

## STB-R1 documentation decision — 12 November 2026

The user's later task requested complete item/build/connection documentation and photographed SVG diagrams with a combined master. [STB-R1](build/README.md) now provides that package: ESP32-DevKitC V4/WROOM-32E, Adafruit MPRLS 3965, SN74AHCT125N, RGB Jewel 2226, external pod and an optional PowerBoost 1000C/2500 mAh pack. Exact electrical pins and primary references are recorded in [connections](build/connections.md) and [sources/decisions](build/sources-and-decisions.md).

These are selected **reference documentation choices**, not purchased parts or physically validated product behavior. Ball/bladder manufacture, fitting supplier, actual pressure envelope, power/heat and latency testing, app implementation and approved exercise configuration remain open. Earlier candidate discussions below remain background options; the requested documentation deliverable is now defined and produced.

## Confirmed direction

| Decision | Basis | Consequence |
| --- | --- | --- |
| Physical ball plus digital game | Audio 1, brief, PDF | Plan an integrated sensing-to-game workflow |
| Pneumatic core as the revised sensing direction | User's air-pressure correction | Study sealed-air mechanics and choose a sensor from measured range |
| Graded force target with both low and high misses | Audio 1/2 | Passing through a target band briefly is insufficient if final input overshoots |
| Visible gaps/upper-lower boundaries | User's Flappy Bird correction | Character physics and target classification must agree |
| Physical green/yellow/red light | Audio 3 | Device must know the current target or receive current feedback |
| Digital sound | Audio 4 | Host audio; no ball speaker required |
| Hide Newton thresholds from patients | Audio 4 | Simple patient UI; technical values in engineering views |
| Progress/repetitions/duration | Audio 4, brief, PDF | Define events and record settings as well as results |
| Adaptive targets within physiotherapist-approved limits | Brief/PDF | Enforce configured permitted bands and record changes |
| Produce complete physical documentation and SVGs | User's later documentation request | STB-R1 fixes recommended reference connections; physical/product validation remains future work |

## Provisional recommendations

- Start by validating pneumatic measurements with external electronics if that simplifies the physical proof of concept.
- Consider one deliberate squeeze per gap with complete release rather than assuming continuous Flappy Bird flight.
- For that loop, explore a filtered completed-squeeze peak; choose a hold-based metric only if it matches the intended exercise.
- Consider USB serial for initial laptop integration, then evaluate wireless requirements.
- Keep game/report logic on the host initially and keep firmware focused on measurement and physical feedback.
- Use explicitly labeled pressure/relative input until the assembled-ball force calibration supports Newton estimates.
- Separate patient summaries from developer measurement views.

These are not selected components, a finalized design, or a clinical exercise prescription.

## Questions to resolve when relevant

| Area | Decision needed | Why it matters / what can resolve it |
| --- | --- | --- |
| First deliverable | Detailed physical docs and SVG atlas | Covered by STB-R1; actual hardware and app implementation are subsequent deliverables |
| Intended demonstration | Academic proof of concept, supervised user pilot, or another setting? | Determines evidence and integration depth |
| Available hardware | Existing ball/bladder, sensors, boards, and tools? | Avoids assuming purchases or unavailable interfaces |
| Measurement claim | Pressure control, relative effort, or validated Newton estimate? | Changes sensor selection and calibration needs |
| Force/pressure envelope | Actual relaxed and squeezed pressures under intended grips? | Determines range and overload headroom |
| Ergonomics | Ball size, material, resistance, hand size, and accessible release? | Changes comfort and pressure response; requires physical/user evaluation |
| Sensor | Exact model/module, port arrangement, analog/digital interface, local supplier? | Needs authoritative part specs after pressure tests |
| Power and placement | Tethered prototype versus enclosed portable electronics? | Changes enclosure, power, comfort, and durability |
| Host and connection | Actual laptop/tablet OS, browser, wired/wireless preference? | Determines tested runtime/device integration |
| Exercise rules | Permitted target bands, holds, repetitions, rest, adaptation? | Must come from the intended clinician-approved configuration |
| Squeeze statistic | Peak, stable hold, decision window, or continuous control? | Determines event timing, input evaluation, and animation |
| Near-miss definition | Yellow tolerance and directional feedback? | Needed for matching digital and physical feedback |
| Session rules | Retries, time/repetition limit, pause/stop, incomplete events? | Needed for patient flow and denominator definitions |
| Progress | Which comparable metrics and baseline protocol? | Prevents score/pressure changes being mislabeled as strength recovery |
| Storage | Local history/export, identifiers, optional clinician access? | Determines data fields and persistence scope |
| Visual identity | Use the PDF's palette or a new game style? | Existing presentation styling is a reference, not a locked UI |
| Evaluation resources | Reference force instrument, fixture, therapist input, user testing? | Needed for defensible sensing and rehabilitation claims |

## Updating context in future tasks

When a choice is made, record the decision, source/reason, and evidence in the relevant document and update this list. Preserve original notes and the PDF. Numeric examples, simulated sessions, and prototype measurements must carry their true status so they do not become accidental requirements or patient records.
