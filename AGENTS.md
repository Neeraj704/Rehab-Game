# Working in this project

Read [README.md](README.md), [project context](docs/project-context.md), and [decisions and open questions](docs/decisions-and-questions.md) before project work. Then read the relevant requirements and hardware/gameplay/software documents for the task.

The original PDF and [user notes](sources/user-notes.md) preserve the supplied sources. Do not rewrite historical source material to match a later design; update the context and decisions instead. New user instructions take precedence over these reference documents.

Carry these requirements into implementation:

- The revised ball concept is an airtight pneumatic core. A pressure reading is not a direct Newton measurement; label any force estimate and retain calibration provenance.
- The game trains graded squeeze control. Both under-squeezing and over-squeezing miss a visible gap; greater force must not automatically win every obstacle.
- Newton values and engineering thresholds stay out of the patient interface.
- Physical feedback uses green/yellow/red lights; sound belongs in the digital game. Supplement color with clear visual cues.
- Exercise-target adaptation follows configured physiotherapist-approved limits.
- Repetitions, attempt outcomes, game score, and clinical strength change are distinct measures.

This workspace currently contains context documents, not an implemented product. Frameworks, components, target forces, connection methods, and exercise timing are undecided. Treat labeled proposals as options, not existing behavior or authorized clinical prescriptions. Future product work should follow the user's next task.
