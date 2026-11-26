# Smart Therapy Ball SVG atlas

Open [index.html](index.html) for an offline gallery, [00-master.svg](svg/00-master.svg) to zoom through all **13** detail sheets, or [build-atlas.pdf](build-atlas.pdf) for a 13-page vector export. The [build guide](../docs/build/README.md) supplies the complete BOM, pin connections, fabrication, bring-up, calibration, game integration and primary-source evidence.

| SVG | Purpose |
| --- | --- |
| [00-master.svg](svg/00-master.svg) | All sheets together in a 5660 × 7940 vector poster |
| [01-system-wiring.svg](svg/01-system-wiring.svg) | Complete core electronics with component photographs and routed wires |
| [02-ball-cross-section.svg](svg/02-ball-cross-section.svg) | Sleeve, airtight bladder, air volume, neck light and protected electronics placement |
| [03-pneumatic-network.svg](svg/03-pneumatic-network.svg) | Bladder → sealed adaptor → tube/tee → sensor; closed service valve |
| [04-sensor-interface.svg](svg/04-sensor-interface.svg) | Four sensor wires, supply/logic choices and unused pads |
| [05-light-buffer-circuit.svg](svg/05-light-buffer-circuit.svg) | Every AHCT125 pin, resistor, capacitor and Jewel connection |
| [06-power-modes.svg](svg/06-power-modes.svg) | USB bench supply, portable charge/boost/battery, and programming disconnection |
| [07-pod-and-assembly.svg](svg/07-pod-and-assembly.svg) | Board/pack isolation, strain relief, pod layout and later miniaturization |
| [08-sensing-game-feedback.svg](svg/08-sensing-game-feedback.svg) | Complete sensing/game/light/audio/report flow and low/high misses |
| [09-component-atlas.svg](svg/09-component-atlas.svg) | Photographed exact modules and generic mechanical/passive item groups |
| [10-connectors-and-buttons.svg](svg/10-connectors-and-buttons.svg) | J1 cavity nets and normally-open zero/pause button wiring |
| [11-ball-fabrication-details.svg](svg/11-ball-fabrication-details.svg) | Exploded cover/bladder, light-cap stack and retained sealed neck |
| [12-pressure-and-calibration-bench.svg](svg/12-pressure-and-calibration-bench.svg) | Pressure reference connection and optional controlled force-load fixture |
| [13-controller-header-map.svg](svg/13-controller-header-map.svg) | Exact 38-pin ESP32-DevKitC V4 headers and selected GPIO uses |

## Editing and reuse

The SVGs contain embedded original/derived manufacturer photographs and editable vector text, wires, symbols and mechanics. Download or copy a single SVG to view it offline. Photos remain raster pixels inside the vector document; enlarging them indefinitely does not add detail. Fonts use Noto Sans with DejaVu/system fallback; another editor may substitute a font, so recheck layout after editing. Source attribution is in [component provenance](../assets/components/provenance.json).

Open SVGs in a browser, Inkscape, Illustrator or another SVG editor. Zoom the master; open a detail sheet for pin-level work. The master is a combined atlas, while sheet 01 provides the single-system core wiring view. Perspective photos use adjacent logical pin references. Undotted crossings are not electrical junctions; filled dots connect a net. Purple identifies air/control annotations according to the sheet label.

Drawings are reference prototype assembly concepts, not production PCB/CAD, tested hardware or validated clinical prescriptions. Nominal ball/pod dimensions require a physical fit mock-up. Use [connections](../docs/build/connections.md) and [bring-up](../docs/build/bring-up.md) while building.

## Regeneration and validation

```bash
python3 tools/generate_diagrams.py
python3 tools/render_diagrams.py
python3 tools/validate_package.py
```

Run commands from the project root. Generation needs Python and Pillow plus a TrueType sans-serif font/fontconfig. Rendering uses system PyGObject, librsvg, Cairo and Pillow; no network access is needed. The validator checks SVG/XML, embedded image identity, IDs/net metadata, item coverage, document links, preview/PDF presence and generated text/panel bounds. Physical tests follow the separate bring-up guide.

Generated artifacts: `catalog.json` lists every sheet; `text-bounds.json` and `layout-errors.json` support layout checks; `previews/` contains PNGs and a visual contact sheet. Edit the generator/design/docs and regenerate rather than silently changing only a generated SVG.
