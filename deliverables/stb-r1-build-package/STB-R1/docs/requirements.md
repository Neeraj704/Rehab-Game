# Requirements and traceability

All rows record intended behavior or design needs. **Captured** means documented, not implemented, clinically validated, or hardware-tested. This preparation task does not claim product acceptance.

Source shorthand: **A1–A4** = supplied audio transcripts; **B** = written brief; **P#** = presentation page; **C1** = pneumatic sensing correction; **C2** = gap gameplay correction. See the [source inventory](../sources/source-inventory.md).

## Confirmed requirements

| ID | Requirement | Source | Evidence to seek when implementing |
| --- | --- | --- | --- |
| R01 | Pair a physical squeeze ball with an interactive digital game | A1, B, P15/P20 | Real squeeze produces a game action through the integrated system |
| R02 | Support hand/wrist exercise for advised rehabilitation users | B, P11/P12 | Intended-use statement and clinician-informed user scenarios |
| R03 | Use a soft, compact, ergonomic, durable, lightweight ball with protected electronics | B, P15/P20 | Physical prototype and evaluation of grip, release, fit, and repeated compression |
| R04 | Investigate sensing position, size, directional response, and measurement quality | A3, C1 | Assembled-ball placement rationale and measured calibration/orientation results |
| R05 | Use a pneumatic core as the revised primary concept; retain FSR alternatives for comparison | Latest user correction C1 | Documented prototype results before final part selection |
| R06 | Read squeeze input through a microcontroller and transmit it to the game | A4, B, P17 | Device readings with timestamps and observed end-to-end response |
| R07 | Greater evaluated squeeze input causes greater upward character movement | A1/A2, B | Monotonic mapping across the usable input range |
| R08 | Both below-target and above-target squeezes fail; a squeeze inside the target window advances | A1/A2 | Boundary cases for low, in-range, and high input |
| R09 | Show a visible gap or equivalent upper/lower boundaries so excessive height also fails | C2 | Upper and lower misses agree with target classification |
| R10 | Let an unsuccessful attempt retry and advance to a new challenge after success | A2 | No progress on a miss; explicit retry and next-challenge behavior |
| R11 | Ball lights show green for correct, yellow for near-correct, red for farther outside the range | A3 | Physical LEDs agree with the active target and sample quality |
| R12 | Put sound in the digital experience | A4, B | Host audio feedback with a working mute control |
| R13 | Track squeeze duration and repetitions as well as measured input | B, P16 | One squeeze/release produces one repetition; duration comes from defined events |
| R14 | Provide a session report with points, precision/performance, repetitions, and history | A4, B, P19/P20 | Completed session produces a meaningful report from recorded attempts |
| R15 | Keep Newton thresholds out of the patient interface | A4 | Patient instructions, gameplay, and summaries use understandable feedback rather than engineering units |
| R16 | Support adjustable targets and adaptive game difficulty within physiotherapist-approved limits | B, P11/P14/P18 | Configuration constraints are enforced and target changes are logged |
| R17 | Describe the workflow as Collect, Compute, Communicate | A4, B, P16 | Architecture and presentation map the components to those stages |
| R18 | Aim for a working integrated prototype, physical design, game, and progress interface | P20 | Demonstrable hardware-to-game feedback and stored session results |

The PDF allows a laptop or tablet (P15). A laptop is the primary device in the audio. Exact operating systems and tablet support are unresolved.

## Clarifications necessary to preserve intent

| Older ambiguity | Current interpretation | Basis |
| --- | --- | --- |
| A low obstacle would usually also be cleared by a high jump | Use a gap; higher-than-target movement hits an upper boundary | C2 resolves A1/A2 against B/P18 |
| A1 mentions the game ending immediately; A2 says retry | End the unsuccessful attempt and offer retry; session-ending rules are still open | A2 is the later detailed scenario |
| The brief says dashboard force readings; A4 hides Newton values | Patient view uses understandable effort/accuracy summaries; technical views retain measurements | Both can be satisfied without exposing raw thresholds to patients |
| C1 calls air sensing precise in every direction | Directional sensitivity may improve, but pressure-to-force accuracy requires calibration | Physics distinction documented in [hardware](hardware.md) and [research](research.md) |
| Arduino and named pressure sensors appear in notes | Component examples, not a final bill of materials | No exact board/interface/range has been selected |

## Proposed engineering provisions

These support the requirements but were not all explicitly specified by the user. Decide their details when the relevant task starts.

- Use a defined squeeze/release event detector so a hold is not counted as many repetitions.
- Distinguish a near miss from a successful target match; yellow is not an automatic pass.
- Make light feedback and game logic use the same target version and classification.
- Pause or invalidate input on a disconnect, stale samples, calibration failure, or sensor saturation.
- Supplement colors with directional cues and offer digital sound controls.
- Keep sensor pressure, relative effort, and estimated force in separate fields with explicit units and calibration status.
- Separate retry attempts, completed exercise repetitions, successes, and score.
- Record enough session settings to avoid misleading comparisons after difficulty or calibration changes.
- Separate developer simulation data from actual device sessions.

## Values deliberately undecided

No force window, maximum force, near-miss tolerance, ball diameter, sample rate, hold duration, release threshold, rest interval, scoring formula, progression speed, battery runtime, sensor accuracy target, or adaptation algorithm is clinically prescribed by these notes.

The PDF's example of a target of “10 units” and repeated readings of “6–7” is illustrative. It is not a prescription or a calibrated Newton specification.
