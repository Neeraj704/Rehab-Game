# Project context

Prepared from the user's material and inspected sources on **12 November 2026**. This is the canonical concept reference; individual engineering proposals remain provisional.

The subsequent request for complete physical documentation is now covered by [the STB-R1 build package](build/README.md), [master SVG](../diagrams/svg/00-master.svg) and 13 detail sheets. It selects a recommended ESP32/MPRLS/Jewel reference circuit and external pod, with separate USB and portable power modes. This is documented design work; parts ownership, actual assembly, mechanical characterization, firmware/app implementation and clinical configuration are still unverified or pending.

## What the project is

The **Smart Therapy Ball — An IoT-Based Hand Rehabilitation Game** pairs a squeezable physical ball with a digital game on a laptop. The presentation also mentions a tablet as a possible host. People advised to perform hand exercises squeeze the ball to control an on-screen character. The device senses the squeeze, processes and transmits the input, provides light feedback, and lets the game record session performance.

The design opportunity is to make repeated hand exercises engaging, measurable, and understandable. Patients get an immediate, concrete goal for each squeeze and can see how their exercise performance changes over time. A doctor or physiotherapist may recommend and configure the intended exercises; the device is a proposed exercise-support system.

The project combines **two main components**: a physical ball and a digital experience. Its final deliverables, according to PDF page 20, encompass the physical product, interactive game, progress interface, and functioning integrated prototype. Those are intended deliverables, not things already present in this folder.

## Problem and target users

The audio describes people with injuries or reduced movement in their hands, muscles, or bones who receive prescribed exercises, therapy sessions, squeeze balls, or spring grip devices. The written brief focuses on hand/wrist rehabilitation and reduced grip strength.

The PDF identifies:

- People recovering from hand or wrist injuries, including children, adolescents, and adults who have been advised to do grip exercises.
- Older adults with reduced grip strength or hand function who have been advised to strengthen appropriately.
- Post-surgery patients, once the treating clinician permits squeezing exercises.
- People undergoing physiotherapy who need repetitions, feedback, and performance tracking.

These groups have different capacities and exercise needs. The ball should accommodate limited strength and mobility, comfortable release, different hand sizes, and repeated use. An intended audience is not evidence that one exercise or ball size is appropriate for every condition.

The problems described in the sources are monotony, limited immediate feedback, difficulty individualizing exercise intensity, difficulty visualizing progress, and lack of a motivating exercise goal. They are project premises; no user interviews or clinical study data were supplied.

## Three related outcomes

| Outcome | What the system can work toward | How it differs from the others |
| --- | --- | --- |
| Grip exercise | Repeated squeezes at configured intensities and durations | A larger sensor value alone is not proof of recovery |
| Force control | Applying a graded squeeze within a target window | Precision can improve without increasing maximum force |
| Engagement and tracking | Completing sessions, receiving feedback, and reviewing results | A better game score can reflect learning or easier targets |

The revised gap mechanic especially supports **force modulation**, not simply the hardest possible squeeze. Progress reporting should keep control, force-related performance, and session completion distinct.

## Current interaction concept

The patient sees a gap at a particular height, then squeezes the ball. A weaker squeeze produces a smaller upward movement; a stronger squeeze produces a larger one. The character passes only when the resulting movement fits the gap. Too low hits the lower boundary; too high hits the upper boundary. An unsuccessful attempt offers another try. A successful attempt advances to the next challenge.

This resolves the original contradiction: a conventional low ground obstacle can normally be cleared by jumping higher, whereas the audio requires excessive force to fail. The revised visual environment therefore contains a **window**, such as paired pipes or a ring. A Flappy Bird style visual does not settle whether input should be a single squeeze, a hold, or continuous flight; the proposed first implementation loop is documented separately.

Physical lights give immediate graded feedback:

- Green: within the intended target band.
- Yellow: near the band, but outside it.
- Red: farther outside the band.

The exact tolerance around the band is not specified. Color is accompanied by directional cues in the game, because the same red light can mean either too weak or too strong. Sound is generated digitally, through the laptop/tablet game, rather than through a speaker in the ball.

## Physical and electronic concept

The ball should be compact, soft, ergonomic, durable, lightweight, and able to return to its shape. It needs a sensor, microcontroller, connection to the host, power supply, protected electronics, and visible lighting.

The revised sensing direction is an **airtight pneumatic bladder**. Squeezing the outer body changes the pressure of the enclosed air; the pressure is sensed through a connection to the bladder. This can reduce the directional bias of a single flat FSR embedded in foam. The sensor should be mechanically protected while its pressure port remains properly connected to the air volume.

Pressure redistribution does not guarantee equal force measurements for all grips. Shell stiffness, contact area, hand position, deformation, temperature, inflation, leakage, and loading speed still matter. A pressure measurement can become a useful game input immediately, but meaningful Newton values need validation of an assembled-ball calibration. See [hardware](hardware.md) and [research](research.md).

The user mentions Arduino generically, and identifies MPS20N0040D and BME280 as sensor examples. No exact microcontroller, board, sensor, power arrangement, or wireless transport is committed. Multi-zone FSRs and a mechanical force concentrator are fallback alternatives supplied in the correction.

## Collect, Compute, Communicate

```mermaid
flowchart LR
    A[Patient squeezes ball] --> B[Pressure or force sensing]
    B --> C[Microcontroller reads and conditions data]
    C --> D[Connection to digital game]
    D --> E[Game evaluates target and moves character]
    E --> F[Feedback and session records]
    E --> G[Target feedback sent to ball lights]
    F --> H[Progress review]
```

The forward measurement path is in the source material. Sending the current target and/or feedback back to the ball is a necessary integration consideration if its lights reflect the current game obstacle; its exact protocol and allocation of computation are proposed, not supplied.

**Collect:** acquire squeeze force or relative pressure, squeeze duration, and repetitions. Samples and completed repetitions are different things.

**Compute:** condition measurements, identify meaningful squeezes, compare the evaluated squeeze with a configured window, map it to movement, calculate outcomes, and apply approved difficulty rules.

**Communicate:** transmit data to the game, show character movement, provide physical/digital feedback, and record exercise results.

## Progress experience

At the end of a session, the user expects a report with points, repetitions, precision, and changes compared with earlier performance. The dashboard should make those differences understandable.

The audio explicitly says Newton thresholds are for the engineering system, not the patient. The brief and PDF also mention a dashboard with force readings. The compatible interpretation is a simple patient view with relative effort/target feedback and meaningful summaries, plus technical measurements in a developer view. A clinician measurement view is a possible extension to discuss later.

Comparison needs context: which hand, which ball, calibration, target ranges, game rules, and exercise timing. Changes under materially different conditions must not be presented as a direct percentage increase in clinical strength. See [software and data](software-and-data.md) for metric definitions.

## Existing products and presentation context

The 21-slide presentation is by **Misthi Vishwakarma and Upasana Malik**, for **7th semester, Design of Intelligent Devices**. Upasana is also the PDF metadata author; the audio attributes the ball's strip-light idea to her. No professor name was supplied.

The presentation compares:

- **PLAYBALL by PLAYWORK:** reference for sensed physical exercises, game control, personalized settings, feedback, and tracking. Its official page also describes pressure-controlled games. The project's distinction should be argued through its specific compact hand-focused form and interaction, rather than claiming that pressure-controlled rehabilitation games are entirely new.
- **Sphero Mini:** reference for a compact, playful connected physical object with digital interactions and lights. The deck describes movement sensing, Bluetooth, and app games. It is not presented as a squeezable clinical force-measurement precedent.

The PDF's cream/navy/teal palette, checkerboard accents, hand illustrations, and outlined information panels are existing presentation styling. They have not been specified as mandatory game branding. The file shows conceptual reference imagery; it does not provide a build-ready ball cross-section, schematic, firmware, game implementation, test dataset, or validated sensor result.

## How to reconcile sources

1. Later explicit user instructions and corrections define current intent.
2. The four audio transcripts describe the detailed squeeze-window behavior, LED colors, digital sound, and hidden Newton values.
3. The written brief and PDF add target groups, ergonomics, adaptation within physiotherapist-approved limits, repetitions, duration, and final scope.
4. Research qualifies engineering claims; it does not silently replace the user's design goals.
5. Proposed choices in these documents are options for later tasks, not new confirmed requirements.

The supplied source wording stays in [user notes](../sources/user-notes.md) and the [PDF text](../sources/presentation.txt). Open choices are tracked in [decisions and questions](decisions-and-questions.md).
