# Software, signal flow, and progress data

**Status:** proposed architecture to support the captured requirements. There is no app, firmware, backend, protocol, or real session dataset in this workspace.

## Responsibilities

| Component | Intended responsibility | Still to decide |
| --- | --- | --- |
| Sensor and analog front end, if needed | Acquire pressure/force-related signal | Exact sensor, output, range, conditioning |
| Microcontroller firmware | Read samples, timestamp, condition input, expose device status, drive LEDs | Which calculations run on the device versus host |
| Device transport | Carry readings to the host and target/feedback information back | USB serial, BLE, local network, or another supported transport |
| Signal/game service | Validate input, detect squeezes, evaluate targets, record attempts | Event detector, force-estimation ownership, mapping rules |
| Game renderer | Show the target, character motion, results, and digital sound | Framework, visuals, audio assets, collision model |
| Session/report service | Save records and derive metrics/history | Local persistence, export, optional later backend |

A small first prototype can run most game and report logic on the laptop. The microcontroller still acquires sensor data and controls physical feedback. Separate measurement logic from rendering so changing art or frame rate does not change exercise outcomes.

The “IoT” label does not by itself require cloud storage. A locally connected device and game can demonstrate the supplied concept. Internet accounts, remote therapist portals, and cloud synchronization have not been requested.

## Connectivity options

| Option | Reason to consider it | Practical limits |
| --- | --- | --- |
| USB serial to laptop | Straightforward bench integration, can also power a prototype | Cable ergonomics; browser/device permissions; selected board needs a serial connection |
| BLE | Wireless handheld experience | Actual board support, BLE service design, browser/OS support, reconnect behavior, battery |
| Local Wi-Fi connection | Can use ordinary app networking on a local network | Setup, device discovery, network loss, and power use |
| Native host bridge | Can expose serial/BLE input to a browser or desktop app | Installation and another process to manage |

MDN identifies Web Serial and Web Bluetooth as having **limited browser availability**. Both have secure-context and permission considerations; Web Bluetooth handles **BLE**, not arbitrary Bluetooth Classic devices [S5/S6]. Validate the actual laptop/browser/OS combination before promising browser support. A secure localhost development setup can be viable, but hosting and browser behavior must be checked in implementation.

Web Audio can generate/play digital feedback [S7]. Start audio from an appropriate user interaction and check the chosen browser's autoplay behavior when building the app. No sound files exist here yet.

## Proposed processing pipeline

```text
Sensor sample
 → sequence/timestamp/quality checks
 → sensor-specific pressure conversion
 → relaxed-baseline handling
 → filter suitable for squeeze timing
 → calibrated force estimate or explicit relative/pressure input
 → squeeze/release event detection
 → target evaluation for one attempt
 → consistent game/LED result
 → attempt and session records
```

Noise filtering improves usability but adds delay and can change measured peaks. Keep raw or minimally processed evidence where needed for validation, and record the relevant filter/calibration version.

Update a relaxed baseline only when the ball is genuinely released. Automatically zeroing a sustained squeeze would erase the user's input and corrupt holds and repetitions. Pressure baseline, sensor calibration, and exercise target setting are separate operations.

Use separate onset and release thresholds with appropriate debounce/hysteresis. A sample is not a repetition; packet rate and render rate must not determine repetition count. The event detector must define incomplete squeezes, holds, release duration, and retries.

Sequence numbers and monotonic device timestamps help identify gaps and timing. Host receipt timestamps alone include transport delay. Reconnects, device resets, and background browser tabs must not cause fabricated hold durations or many queued jumps.

## Shared target and feedback state

Physical green/yellow/red depends on the current game target. A robust integration needs a single authoritative configuration and a way for device and host to agree on it.

Proposed fields include a protocol version, target ID/version, evaluation unit, accepted interval, near-miss tolerance, and measurement/calibration mode. The device can receive these to classify locally, or the host can send feedback classifications. The latter is simpler for some prototypes but relies on fresh round-trip communication. Define disconnected behavior either way.

Attempt outcomes should refer to the target active **when the attempt began**. A new obstacle or adaptive update must not reinterpret an in-progress squeeze using different limits.

## Suggested data records

These are conceptual fields, not an implemented JSON schema or protocol.

| Record | Suggested fields |
| --- | --- |
| Device configuration | Device/ball ID, sensor/board identity, firmware version, measurement mode, calibration ID, valid pressure/force envelope |
| Sample | Sequence number, device time, raw reading, pressure value and unit, filtered value, force estimate or null, validity/status flags |
| Exercise configuration | Approved target bands/limits, timing/rest rules, hand, reference input, game/evaluation/scoring versions |
| Attempt | Attempt ID, target ID, start/release times, evaluation statistic, accepted bounds, measurement unit, under/in/over classification, near-miss flag, valid/invalid result |
| Session | Session ID, date/time, device and configuration IDs, hand, planned/completed repetitions, attempts, score, target changes, interruptions, summary |
| Calibration | Method, fixture, reference instrument, conditions, coefficients, valid range, uncertainty/error results, date/version |

An estimated Newton field must be nullable when calibration is unavailable. Simulated data must carry an explicit simulation marker and never enter real-device progress as if measured.

## Definitions for honest progress

| Metric | Useful definition | Interpretation limit |
| --- | --- | --- |
| Completed repetitions | Defined squeeze/release events completed during the session | Does not mean every squeeze passed a game target |
| Valid attempts | Events evaluated using usable sensor data and a known target | Excludes faults; differs from all started events |
| Successful attempts | Valid attempts whose evaluated input was in range | Clinical exercise quality may need additional assessment |
| Success rate | Successes divided by valid attempts | Changes with target width, timing, and difficulty |
| Under/over rate | Below/above-band attempts divided by valid attempts | Helps distinguish weak input from overshoot |
| Time in target | Time inside the active band divided by the defined active squeeze/hold time | Depends on the exercise and excludes inter-attempt rest |
| Precision | Defined deviation from a target, using consistent units/statistic | Not equivalent to maximum grip strength |
| Squeeze duration | Time between a defined onset and release | Sensor drift or missing packets can bias duration |
| Force-related performance | Calibrated estimate, or explicitly relative/pressure-based statistic | Does not by itself establish clinical strength recovery |
| Game score | Points according to a recorded scoring version | Depends on gameplay, attempts, and adaptation |

Precision may be based on distance from a band or target center. These are different measures: an accepted edge-of-band squeeze is successful but may be farther from center. Choose and document the formula rather than labeling an arbitrary number “precision.”

Report percentage changes only when the baseline is nonzero and the conditions support comparison. If the previous value is zero or sessions differ materially, show absolute values or describe the difference without a false percentage claim.

## Patient report versus technical view

The patient can see completed squeezes, targets matched, under/over guidance, points, session completion, and a history of comparable exercise performance. Raw Newton ranges should remain hidden, as Audio 4 specifies.

A developer view can show pressure, raw counts, estimated Newton values, thresholds, timing, calibration status, and signal quality for debugging and assessment. A clinician-facing configuration/measurement view is an optional future scope decision; it is not currently a specified portal.

The audio's desired “strength increased” report requires a defined comparable measurement protocol. A report can confidently show measured exercise performance before claiming clinical strength improvement. Separate learning the game, target accuracy, increased pressure/force, and clinical recovery.

## Storage and quality considerations

Local storage is a candidate for a prototype, not a finalized persistence decision. If real rehabilitation records are later collected, decide which identifiers are needed, where records persist, how to export/delete them, and who can view them. No patient-identifying data has been supplied or created.

Preserve enough configuration to explain each session. Store invalid/incomplete sessions explicitly rather than turning them into zero performance. Sensor saturation and disconnection are quality events, not ordinary under-squeeze results. A comparison should account for calibration changes, different hands/balls, target adjustments, and scoring changes.

## Later verification scope

Meaningful integration checks include one physical squeeze producing one correctly classified attempt; matching light/game target versions; no success from stale, corrupt, disconnected, or saturated readings; correct peak/hold evaluation; target-bound enforcement; persistence of attempt/session settings; and summaries calculated from those records.

Hardware delay and pressure-to-force accuracy need actual device evidence. Browser compatibility and audio behavior need runtime checks on the chosen host. These cannot be verified from context documents alone.
