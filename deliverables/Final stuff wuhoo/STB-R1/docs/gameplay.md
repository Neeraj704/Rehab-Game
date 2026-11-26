# Gameplay, feedback, and session behavior

**Confirmed:** squeeze magnitude controls upward movement; an in-range squeeze passes, both weaker and stronger input miss; retries are offered; physical lights and digital feedback explain performance. **Proposed:** the exact event detector, squeeze statistic, timing, physics, and scoring below.

## Why the game uses a gap

The audio requires a precise interval of acceptable squeeze force. A low ground obstacle cannot explain why jumping much higher should fail. The revised design uses an opening bounded above and below, such as paired pipes, a ring, or a wall window.

| Evaluated squeeze | Character result | Patient feedback |
| --- | --- | --- |
| Below the target band | Hits or remains below the lower boundary | “A little more squeeze” |
| Within the target band | Passes through the gap | Success feedback and advance |
| Above the target band | Hits the upper boundary | “A little gentler” |

Those phrases are examples, not finalized copy. The correction names Flappy Bird as a visual analogy. It does not prescribe constant forward motion, repeated emergency squeezes, unlimited tapping, or the original game's difficulty.

A useful initial therapy-oriented proposal is **one deliberate squeeze per gap**, with a full release and an explicit ready state between attempts. This gives the patient time to interpret the goal and makes exercise repetitions easy to distinguish. Continuous squeeze-controlled flight remains a separate option requiring different timing and exercise design.

## Proposed first loop

```mermaid
stateDiagram-v2
    [*] --> Setup
    Setup --> Ready: Device and configuration ready
    Ready --> Squeezing: Meaningful squeeze onset
    Squeezing --> Evaluate: Defined squeeze evaluation completes
    Evaluate --> Success: Input inside target window
    Evaluate --> Retry: Input outside target window
    Success --> Release: Show pass and record attempt
    Retry --> Release: Show directional miss and record attempt
    Release --> Ready: Relaxed input and recovery interval complete
    Ready --> Summary: Session ends
    Summary --> [*]
```

Pause, stop, and device-fault handling can interrupt the loop. They should not produce fabricated failures or let a stuck signal complete new repetitions.

Typical patient sequence:

1. Start/connect and see that the ball is ready.
2. See the next target gap and a simple instruction.
3. Squeeze; observe live effort and light feedback.
4. Receive a single attempt result based on the defined squeeze statistic.
5. Release completely and rest as configured.
6. On success, face the next gap; on a miss, retry the current one.
7. End the session and see a report.

The original “game over” wording is reconciled with the later retry instruction by treating failure as the end of an attempt. Whether a session has lives, a retry cap, a repetition count, or a time limit is still undecided.

## Decide what counts as the squeeze

The input signal varies over time. It normally rises through low values before reaching its intended level; a strong squeeze passes briefly through every weaker target band. Passing the instant a reading enters the band would therefore reward over-squeezing as well.

| Evaluation option | Advantage | Behavior requiring care |
| --- | --- | --- |
| Filtered peak of a completed squeeze | One graded squeeze maps to one jump | A late overshoot must affect the result; peak noise must be controlled |
| Stable force over a defined hold | Directly rewards controlled maintenance | Hold duration and release are additional exercise requirements |
| Input at a fixed decision instant | Simple animation timing | May reward timing rather than the intended squeeze amplitude |
| Continuous input controlling flight | Live connection between squeeze and height | Can encourage prolonged holds or rapid repeated squeezing |

For a one-squeeze prototype, a **filtered peak over a completed squeeze** is a reasonable provisional default. A complete event can be evaluated after release, with live visual feedback during the squeeze and the final jump/result afterward. A bounded earlier decision window is an alternative, but must define how subsequent overshoot is handled. Do not silently mix these approaches.

The final choice depends on what exercise the physiotherapist intends. No hold duration or sampling window has been prescribed in the supplied material.

## Target bands and LED meaning

Let the accepted interval be `[L, U]` in the selected internal input unit, and a separately configured near-miss margin be `M`:

```text
green:  L <= evaluated input <= U
yellow: L - M <= input < L, or U < input <= U + M
red:    farther outside the accepted/near bands
```

These are mathematical definitions, not chosen numerical thresholds. Force, pressure, and relative-input modes must not share values without conversion.

Green/yellow/red should have matching digital indicators, directional cues, and optional sound. A red light alone cannot tell the patient whether to squeeze harder or more gently. Digital audio should be brief and controllable; the ball has no physical sound requirement.

Distinguish **live guidance** from **the final outcome**. A squeeze may turn green while rising, then overshoot. The final evaluation may correctly be a miss even though the patient briefly saw green. Avoid announcing a pass before the event has actually qualified. Use filtering or display hysteresis to reduce flickering without secretly widening the success band.

Idle, relaxed, disconnected, and invalid measurements need explicit states. A resting ball should not continually appear to fail because its current signal is below a target intended for an active squeeze.

## Keep physics and force classification consistent

There are two useful implementation options:

- **Target-mapped animation:** map the evaluated input monotonically to a crossing height and animate a matching trajectory. This makes the gap and target correspondence explicit.
- **Ballistic jump:** map input to launch velocity, then simulate motion. The crossing height depends on launch velocity, gravity, and time to the obstacle, not only on jump apex.

For a simplified ballistic model:

```text
apex height above launch = launch_velocity² / (2 × gravity)
height at obstacle = launch_height + launch_velocity × t - 0.5 × gravity × t²
```

If horizontal speed, starting distance, or timing varies, the same squeeze can cross at different heights. Freeze or control those quantities for a force-control task. The sprite must fit entirely in the gap, including any collision margin; its center alone is insufficient.

The game must not award success from one rule while showing a contradictory collision from another. Prefer a single mapping that generates both the permitted force interval and the traversable geometry. If collision and target checks are both used, verify that they agree at the limits and with the full character shape.

## Difficulty and progression

Adaptation is confirmed, but it must operate within **configured physiotherapist-approved limits**. Potential parameters include target center, target width, spacing, number of repetitions, visual guidance, and game timing. These have different effects on exercise intensity and skill.

Possible future rules should:

- React to a series of valid attempts rather than a single noise spike.
- Keep exercise targets inside the approved envelope.
- Treat repeated overshoot differently from repeated under-squeeze.
- Avoid inferring that a struggling user simply needs harder squeezes.
- Log every target/rule change so later reports can explain it.
- Avoid assuming that a lower force band is always clinically appropriate; minimums and permitted bands may also be part of the configuration.

Visual variety can progress without increasing exercise intensity. Narrowing a gap trains precision; moving a gap higher changes requested squeeze magnitude. These should not be combined automatically or described as the same kind of improvement.

## Score and progress

Points can motivate play, but an easier target, more attempts, or a new scoring formula can raise score without increasing hand strength. Candidate rewards include successful controlled attempts, completing the planned session, and matching a target accurately. Avoid rewards that encourage the largest possible squeeze, ignoring rest, or rapid uncontrolled retries.

The summary can show completed squeezes, successful attempts, near misses, over/under misses, precision, and comparable history. The exact score formula, session length, and progress language are open.

## UI scope and prototyping

A future design can include start/connect, setup/readiness, tutorial, gameplay, pause/rest, session summary, and history. Those are suggested screens, not created assets.

Figma can help explore layouts and simulated flows. Native live sensor input and game computation are not an assumed Figma capability; any sound/hardware plugin or integration must be evaluated for the actual tool setup. A browser game can implement real-time input and digital sound with web APIs [S5–S7]. No stack has been chosen.

## Meaningful checks for later implementation

Verify under-squeeze, in-range, overshoot, and exact boundary cases; a rising over-squeeze must not pass early. Verify that one long hold yields one attempt, release is needed before another, retries do not advance, the character shape fits the accepted gap, light and game feedback agree, and disconnected/stale input cannot win. Test adaptation limits and record changes in session history.

These are future verification targets. No gameplay tests or implementation have run in this preparation task.
