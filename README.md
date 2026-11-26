# Smart Therapy Ball — project workspace

A soft, handheld therapy ball turns prescribed grip exercises into a game. The patient squeezes to guide a character through a visible gap; the squeeze must stay within the intended target range. The system provides immediate feedback and records exercise performance across sessions.

**Current stage: concept documentation plus a detailed reference prototype design.** This folder contains the original presentation, source notes, research context, a complete physical build guide and 14 SVGs. STB-R1 specifies recommended parts and connections for a pneumatic ball with an external electronics pod. Hardware, firmware, the game and a patient dataset have not been built here; final mechanical fit, app stack and clinical exercise values remain open.

## Physical build package

Open the [master SVG](diagrams/svg/00-master.svg), [visual gallery](diagrams/index.html), or [13-page diagram PDF](diagrams/build-atlas.pdf). The [complete build guide](docs/build/README.md) covers all items, exact pin wiring, ball/bladder construction, lights, USB/battery power, assembly, bring-up, calibration and game integration. Component pictures are saved locally and embedded inside the SVGs for offline viewing. The [diagram catalog](diagrams/README.md) lists every sheet and regeneration commands.

For lab assembly, Tinkercad simulations, all 5 hardware/software build versions (`V1`–`V5` covering HX710B, No-Jewel USB, `4×AA` vs `9V` battery, and viva prep), open the [Versions Quick-Start Guide](tinkercad/START_HERE_VERSIONS_GUIDE.md), [Tinkercad & breadboard package](tinkercad/README.md), [visual gallery](tinkercad/index.html), or play the interactive rehabilitation game at [`game/rehab_game_neeraj.html`](game/rehab_game_neeraj.html). Procurement verification files live in `procurement/`.

## Start here

| File | Purpose |
| --- | --- |
| [Project context](docs/project-context.md) | Full concept, users, goals, source precedence, and intended scope |
| [Requirements](docs/requirements.md) | Traceable requirements from the audio transcripts, brief, PDF, and corrections |
| [Hardware and sensing](docs/hardware.md) | Pneumatic ball, placement physics, sensor selection, calibration, electronics, and physical design |
| [Gameplay and feedback](docs/gameplay.md) | Gap mechanic, squeeze/release loop, LED/audio feedback, retries, and adaptive difficulty |
| [Software and progress data](docs/software-and-data.md) | System responsibilities, connectivity, signal handling, session records, and honest progress metrics |
| [Research and sources](docs/research.md) | Inspected references, supported findings, and research limits |
| [Decisions and open questions](docs/decisions-and-questions.md) | What is settled, what is proposed, and what later tasks must resolve |
| [Physical build and connections](docs/build/README.md) | Detailed STB-R1 reference design, BOM, SVG atlas, fabrication and verification procedures |

## Original material

- [Smart Hand Rehabilitation Game.pdf](Smart%20Hand%20Rehabilitation%20Game.pdf): original 21-slide presentation, moved from Downloads without editing.
- [Extracted presentation text](sources/presentation.txt): searchable text retaining PDF page boundaries.
- [User-provided notes](sources/user-notes.md): four supplied audio transcripts, full written brief, and the two corrections. Actual audio recordings were not supplied.
- [Source inventory and slide map](sources/source-inventory.md): presentation metadata, page-by-page reference, and provenance.

## Decisions that must carry into future work

1. **Pneumatic sensing is the revised direction:** an airtight bladder distributes pressure changes and can reduce directional sensitivity. The final sensor and assembled-ball accuracy still need evaluation.
2. **Pressure and force are different:** a pressure sensor reports pressure; Newton values require a validated calibration of the assembled ball. Until then, use explicit pressure or relative-input labels internally.
3. **Both too little and too much squeeze must miss:** use gaps, rings, or upper/lower boundaries so that the visual result agrees with the force target. Flappy Bird provides a visual reference; continuous rapid tapping is not a confirmed interaction requirement.
4. **Patients do not see Newton thresholds:** they see the target, accessible feedback, points, and understandable progress. Engineering measurements remain in technical views.
5. **Adaptation stays within physiotherapist-approved limits.** Game scores and stronger squeezes alone do not establish clinical recovery.

Original sources remain historical evidence. For current intent, the user's explicit corrections take precedence over the older obstacle example. Proposed engineering choices are labeled in the documents and remain open to later instructions.
