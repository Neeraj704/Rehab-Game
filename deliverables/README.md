# Complete build-document package

Run `python3 tools/package_docs.py` from the repository root to generate `deliverables/stb-r1-build-package.zip` (excluded from Git to avoid storing large redundant binary archives alongside the tracked source files).

The generated bundle contains the root project documentation, seven physical-build guides, all 14 SVGs, PNG previews/gallery, 13-page vector PDF, manufacturer component pictures/provenance, offline reference documents, machine-readable design and regeneration/validation scripts. Original project sources are included unchanged for context.

Extract it and open `STB-R1/README.md` or `STB-R1/diagrams/index.html`. Each SVG can also be copied/viewed alone because its component images are embedded. The bundle contains a per-file SHA-256 manifest.

The package documents a recommended prototype. Actual fabrication, electrical/pressure testing, firmware/game implementation and approved clinical configuration remain future work.
