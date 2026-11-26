# Device, game, feedback, and session integration

This is a detailed **proposed interface and operating design**, not implemented firmware or an app. Physical wiring is STB-R1; app framework, deployment, clinical exercise configuration and actual host compatibility remain to be selected. See [system feedback SVG](../../diagrams/svg/08-sensing-game-feedback.svg) and [original software context](../software-and-data.md).

## Responsibility boundary

| Owner | Proposed responsibility |
| --- | --- |
| U2 MPRLS | Convert port pressure into digital absolute-pressure readings |
| U1 firmware | Valid conversions, sequence/timestamp/status, baseline/filter, transport, local live light classification and watchdog |
| Host input service | Session state, event detector, authoritative evaluated statistic, final attempt result and target version |
| Host game | Show target gap and live guidance; animate result consistently; generate digital sound |
| Host records | Store attempts, repetitions, score, settings, interruptions and comparable history |
| Physiotherapist configuration | Define approved exercise limits, permitted targets/timing, rest and allowed adaptation |

The host sends the active target to firmware so live physical guidance uses the same units/bounds. The host owns the final event result and sends it back to the light. Firmware acknowledges target versions; the host does not start an attempt until the target is acknowledged. Avoid two independently adapting target algorithms.

## Physical and communication paths

```text
Hand → M1 sleeve → M2 sealed bladder → M5/M3/M4 air network → U2 pressure port
U2 → I²C SDA/SCL → U1 → USB serial OR BLE → host input service → game/report
Host target + final result → same transport → U1 → U3 AHCT buffer → J1/R1 → L1 light
Host result → digital audio through laptop/tablet speakers/headphones
```

There is no cloud requirement, ball speaker, extra storage chip or motor in this reference prototype. The USB-to-UART bridge already on U1 handles wired serial. Charging input on P1 is unrelated to the game-data route.

## Wired reference transport

Proposal: USB serial with newline-delimited UTF-8 JSON at **115200 baud**. This is an engineering protocol setting, not an exercise prescription. Each message contains `protocol_version`, `type`, and relevant device/session/target identity. Set a bounded message size and reject malformed/unknown-version data. Keep debug logs distinct from machine-readable sample frames; serialize writes rather than interleaving JSON and status prints.

U1's native execution/sampling timing must not depend on how fast the browser renders. Monotonic device time and a reset/boot identity distinguish delayed packets from fresh data. At the proposed sample rate, check serialized frame length against actual serial throughput and backlog. Repeated delayed packets must not replay old gameplay actions.

Web Serial is a possible host integration, but actual browser/OS/permissions must be tested. A native serial bridge is another option. Opening the generated diagram gallery is not a live device integration.

## Portable transport

Use BLE on the specified original ESP32/WROOM-32E. Proposal: one documented custom GATT service with measurement/status notifications, target/control writes, and acknowledgement notifications. Allocate stable service/characteristic UUIDs during implementation and save them with protocol version.

Serial JSON lines are not automatically one BLE packet. A default ATT MTU permits only **20 bytes** of characteristic payload for a common notification/write. Either define a compact versioned binary sample format or explicitly fragment/reassemble framed messages with sequence, length and timeout; negotiate/verify MTU before relying on larger packets. Keep target acknowledgement and reconnection behavior independent of sample arrival.

Validate laptop/tablet BLE support and browser/native runtime. Web Bluetooth availability varies and covers BLE; pairing a generic Bluetooth device does not establish application protocol compatibility. Wireless removes the laptop data cable, while the ball-to-pod pneumatic/light tether remains.

## Proposed message contract

All technical quantities below stay in the engineering transport/data layer. They do not imply patient-visible numeric thresholds.

| Message | Direction | Minimum fields and meaning |
| --- | --- | --- |
| `hello` / `device_info` | Both / device→host | Protocol, device/ball IDs, boot ID, firmware, sensor/board identity, capabilities, measurement/calibration mode |
| `sample` | Device→host | Sequence, monotonic device time, absolute pressure in kPa, baseline in kPa, filtered delta in kPa, quality/status, target version; nullable estimated force + calibration ID |
| `set_target` | Host→device | Session/target/version, input unit, accepted lower/upper bounds, near margin, display mode, watchdog configuration |
| `ack_target` | Device→host | Exact accepted version or rejection reason; validate units/range and ordering |
| `result` | Host→device | Attempt/target/version, final below/inside/above or invalid, near-miss flag; bounded display duration |
| `control` | Host→device | Start/pause/resume/stop/zero request with command identity |
| `control_event` | Device→host | SW1/SW2 event, command acknowledgement, accepted zero baseline or rejection/status |
| `heartbeat` / `status` | Both | Link liveness, paused/ready/fault, conversion validity; no fabricated measurement on an error |

Timestamp units, counter rollover, float encoding, field lengths and BLE UUIDs are implementation decisions that must be frozen in a protocol specification before building either side. Preserve finite-value checks; represent unavailable force as null/explicit invalid rather than zero Newtons.

Baseline changes must be explicitly coordinated while relaxed and invalidate/reconfigure dependent relative targets as appropriate. A calibration ID mismatch, mixed pressure/force units or an out-of-range target rejects readiness. Freeze the target active at attempt onset; do not reinterpret an in-progress squeeze after adaptation.

## Session and exercise state machine

```mermaid
stateDiagram-v2
    [*] --> Disconnected
    Disconnected --> Setup: link and device identity valid
    Setup --> Ready: relaxed baseline + approved config + target acknowledged
    Ready --> Squeezing: defined onset detected
    Squeezing --> Evaluate: complete release confirms event
    Evaluate --> Result: classify completed filtered peak
    Result --> Recovery: show matching game/light result
    Recovery --> Ready: configured release/rest satisfied and next target acknowledged
    Ready --> Summary: session complete or stop
    Squeezing --> Paused: pause / stale data / invalid sensor
    Ready --> Paused: pause / device fault
    Paused --> Setup: resume and re-establish readiness
    Summary --> [*]
```

Provisional first interaction: **one deliberate squeeze per gap**, evaluated by the filtered peak of the **completed** squeeze. Use distinct onset/release thresholds and debounce confirmed by signal characterization; exercise timing/rest come from the configured approved program. An approved hold-based exercise is a separate evaluation mode with an explicit statistic and completion condition, not an automatic change to this loop.

During squeezing, show live pressure-relative guidance without claiming final success. An oversqueeze first crosses every lower band, so momentary green cannot count as a pass. Evaluate once, after a complete event; a long hold remains one event. Record an interrupted/unreleased event as incomplete/invalid rather than many repetitions. A retry is a new completed squeeze at the same gap, not a free success or next challenge.

## One classification shared by visible gap and final light

Let the internal accepted range be `[L, U]` and near margin `M ≥ 0`. For the completed statistic `s`:

```text
inside: L ≤ s ≤ U
below: s < L; near when s ≥ L − M
above: s > U; near when s ≤ U + M
yellow: near outside; red: farther outside; green: inside
```

Yellow remains a miss. Patient cues distinguish “a little more squeeze” from “a little gentler.” Idle, paused and fault signals are separate from active squeeze classification; a relaxed ball should not show repeated failure.

Map evaluated input monotonically to upward **character-center height**. Build the accepted gap from `L/U` under that same mapping, with the sprite's radius/height and collision margin included. At both inclusive boundaries the entire sprite must fit. If using screen coordinates where y increases downward, invert the height mapping explicitly. Do not calculate a separate ballistic trajectory/collision rule that contradicts the target classification. Very low and very high input must visibly hit the respective lower and upper limits.

Success advances after release/recovery. Below/above miss retains the current target for retry. Result sounds come from the host, have mute/volume controls and are triggered once per final result. Color also has shape/text/direction cues; patients see the gap and understandable guidance, not Newton values or internal thresholds.

## Configuration and adaptation

Require a documented approved exercise configuration before actual therapy activity. It includes hand, device/ball, measurement mode and valid envelope, permitted target bands/widths, onset/release logic, event mode, planned repetitions/session conditions, rest and allowed adaptation. No numerical clinical targets are selected by these documents.

Constrain all target changes to the configured approved limits; evaluate adaptation between completed attempts and record the old/new targets plus reason. Repeated misses must not automatically increase requested squeeze. Visual progression can change without increasing intensity. Sensor saturation, missing data or stale configuration are invalidity/fault conditions, not normal low/high misses used to drive adaptation.

## Watchdog and fault behavior

Configure and test maximum sample age, heartbeat interval and acknowledgement timeout against observed transport delay; these values remain engineering configuration. On timeout or invalid sensor status, stop evaluating input, clear success-colored feedback and pause/invalid the active event. Keep a local firmware watchdog so loss of host communication cannot leave an authoritative green result indefinitely.

On boot clear the pixel state; on reconnect discard stale messages and unfinished events, exchange current IDs/configuration and re-establish relaxed readiness. Device reset and timestamp rollover must not become huge squeeze durations. A paused/backgrounded app cannot silently consume buffered readings as new attempts.

SW1 is a zero **request**, accepted only while genuinely relaxed and acknowledged by the host/device. SW2 requests pause/stop and records interruption; it is not a hard electrical cutoff. SW3 separately controls P1 boost enable in portable mode. The power-mode constraints in [connections](connections.md) still apply regardless of the transport software.

## Storage, score, and progress

Record device/ball/tube/inflation identity, firmware/protocol/filter/calibration, hand, approved configuration, target history, event start/release times, evaluated statistic with unit, quality, final classification and session interruptions. Mark simulated inputs distinctly; there are no real patient sessions in this workspace.

| Measure | Definition / interpretation |
| --- | --- |
| Completed repetitions | Completed configured squeeze/release events; can include game misses |
| Valid attempts | Events evaluated with usable measurements and known target |
| Successes / near / low / high | Final event classifications; near is an outside-band miss |
| Game score | Recorded scoring rule/version; not a measured physiological quantity |
| Precision | Explicit deviation metric under comparable units, statistic and targets |
| Clinical strength change | Requires an appropriate validated comparable clinical measurement protocol; cannot be inferred from score |

Do not infer maximum strength from training peaks at arbitrary targets. Compare history with context for hand, ball, calibration, target difficulty, timing and scoring. When the previous value is zero or conditions differ materially, avoid a misleading percentage claim. Patient summaries use understandable repetitions, matched targets and progress; technical views retain pressures/calibration-qualified estimates.

## Product implementation still required

This package completes the physical reference design and interface documentation. Firmware, host app, BLE services, actual browser compatibility, sound assets, persistence, physical characterization, and approved clinical exercise values remain future implementation/testing work. The reference design can support those steps; it does not claim they already run.
