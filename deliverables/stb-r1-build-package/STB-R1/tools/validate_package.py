#!/usr/bin/env python3
"""Check reference-design artifacts; this does not simulate or certify hardware."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import base64
import hashlib
import io
import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SVG = '{http://www.w3.org/2000/svg}'
ERRORS = []
COUNTS = {}


def check(condition, message):
    if not condition:
        ERRORS.append(message)


def local_target(source, value):
    parsed = urlsplit(value.strip('<>'))
    if parsed.scheme or parsed.netloc or not parsed.path:
        return
    target = (source.parent / unquote(parsed.path)).resolve()
    check(target.exists(), f'Broken local link: {source.relative_to(ROOT)} → {value}')
    COUNTS['local_links'] = COUNTS.get('local_links', 0) + 1


class Links(HTMLParser):
    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key in ('href', 'src') and value:
                local_target(ROOT / 'diagrams/index.html', value)


def main():
    design_path = ROOT / 'design/reference-hardware.json'
    design = json.loads(design_path.read_text())
    design_hash = hashlib.sha256(design_path.read_bytes()).hexdigest()
    components = {c['id'] for c in design['components']}
    check(len(components) == len(design['components']), 'Duplicate component IDs')
    bom = (ROOT / 'docs/build/bill-of-materials.md').read_text()
    for component in components:
        check(re.search(r'\b' + re.escape(component) + r'\b', bom) is not None,
              f'BOM omits {component}')
    COUNTS['components'] = len(components)
    pins, net_names = {}, set()
    for net in design['nets']:
        check(net['name'] not in net_names, f'Duplicate net name: {net["name"]}')
        net_names.add(net['name'])
        for pin in net['pins']:
            check(pin not in pins, f'Pin assigned to multiple core nets: {pin}')
            pins[pin] = net['name']
            check(pin.split('.')[0] in components, f'Unknown component endpoint: {pin}')
    for pin in design['not_connected']:
        check(pin not in pins, f'NC pin is wired: {pin}')
    # Electrical invariants derived from the exact primary-source part pinouts.
    expected = {'U2.VIN': '3V3', 'U2.GND': 'GND', 'U2.SDA': 'SDA', 'U2.SCL': 'SCL',
                'U3.1': 'GND', 'U3.2': 'DATA_3V3', 'U3.3': 'DATA_5V',
                'U3.4': '5V_SYS', 'U3.5': 'GND', 'U3.7': 'GND', 'U3.9': 'GND',
                'U3.10': '5V_SYS', 'U3.12': 'GND', 'U3.13': '5V_SYS', 'U3.14': '5V_SYS',
                'R1.1': 'DATA_5V', 'R1.2': 'DATA_DIN', 'L1.DIN': 'DATA_DIN',
                'C2.+': '5V_SYS', 'C2.-': 'GND', 'J1.1': '5V_SYS', 'J1.2': 'GND', 'J1.3': 'DATA_5V'}
    for pin, name in expected.items():
        check(pins.get(pin) == name, f'Pinout invariant failed: {pin} must be on {name}')
    check(not any(pin.startswith('U1.GPIO') for pin in next(n for n in design['nets'] if n['name'] == '5V_SYS')['pins']), '5 V connected to controller GPIO')
    check({'U3.6', 'U3.8', 'U3.11'} <= set(design['not_connected']), 'Unused buffer outputs must remain NC')
    for net in design['portable_nets']:
        for pin in net['pins']:
            check(pin in {'5V_SYS', 'GND'} or pin.split('.')[0] in components,
                  f'Unknown portable endpoint: {pin}')
    check('U2 metal pressure port' == design['pneumatic_path'][-1], 'Pressure network must terminate at sensor port')
    check('closed' in design['pneumatic_branch'], 'Service branch must remain closed')
    COUNTS['core_nets'] = len(net_names)

    inventory = (ROOT / 'sources/source-inventory.md').read_text()
    for label, path in [('PDF', ROOT / 'Smart Hand Rehabilitation Game.pdf'), ('Text', ROOT / 'sources/presentation.txt')]:
        recorded = re.search(label + r':\s+([a-f0-9]{64})', inventory).group(1)
        check(hashlib.sha256(path.read_bytes()).hexdigest() == recorded, f'Historical source changed: {path.name}')
    COUNTS['preserved_historical_hashes'] = 2

    provenance = json.loads((ROOT / 'assets/components/provenance.json').read_text())
    for item in provenance:
        path = ROOT / 'assets/components' / item['file']
        check(path.is_file(), f'Missing source image: {path.name}')
        check(hashlib.sha256(path.read_bytes()).hexdigest() == item['sha256'], f'Image provenance hash mismatch: {path.name}')
        with Image.open(path) as image:
            image.verify()
    COUNTS['source_images'] = len(provenance)

    catalog = json.loads((ROOT / 'diagrams/catalog.json').read_text())
    check(catalog[0]['file'] == '00-master.svg', 'Master missing from catalog')
    check(len(catalog) >= 10, 'Multiple detail sheets plus master are required')
    all_svg = {p.name for p in (ROOT / 'diagrams/svg').glob('*.svg')}
    check(all_svg == {c['file'] for c in catalog}, 'SVG catalog disagrees with files')
    embedded_images, seen_nets = 0, set()
    for sheet in catalog:
        path = ROOT / 'diagrams/svg' / sheet['file']
        root = ET.parse(path).getroot()
        check(root.tag == SVG + 'svg', f'Invalid SVG root: {path.name}')
        check(root.find(SVG + 'title') is not None and root.find(SVG + 'desc') is not None, f'Missing accessible title/description: {path.name}')
        check(list(map(float, root.get('viewBox').split())) == [0, 0, sheet['width'], sheet['height']], f'Incorrect viewBox: {path.name}')
        ids = set()
        for element in root.iter():
            if element.get('id'):
                check(element.get('id') not in ids, f'Duplicate SVG ID: {path.name}/{element.get("id")}')
                ids.add(element.get('id'))
            if element.tag in (SVG + 'script', SVG + 'foreignObject'):
                ERRORS.append(f'Nonportable SVG content: {path.name}')
            if element.get('data-net'):
                name = element.get('data-net')
                check(name in net_names, f'Unknown drawn net: {path.name}/{name}')
                seen_nets.add(name)
                expected_color = next(n['color'] for n in design['nets'] if n['name'] == name)
                check(element.get('stroke') == expected_color, f'Net color differs from design: {path.name}/{name}')
            if element.get('data-pin'):
                check(element.get('data-pin') in pins, f'Unknown drawn pin: {path.name}/{element.get("data-pin")}')
            if element.get('data-design-id'):
                check(element.get('data-source-sha256') == design_hash, f'Stale design snapshot: {path.name}')
                check(json.loads(element.text) == design, f'SVG design snapshot differs: {path.name}')
            if element.tag == SVG + 'image':
                href = element.get('href', '')
                check(href.startswith('data:image/') and ';base64,' in href, f'External/unembedded image: {path.name}')
                payload = base64.b64decode(href.split(',', 1)[1], validate=True)
                source = ROOT / 'assets/components' / element.get('data-source-asset', '')
                check(source.is_file() and payload == source.read_bytes(), f'Embedded image differs from original: {path.name}')
                with Image.open(io.BytesIO(payload)) as image:
                    image.verify()
                embedded_images += 1
        for element in root.iter():
            for attr in ('marker-start', 'marker-end'):
                ref = element.get(attr)
                if ref:
                    check(ref.startswith('url(#') and ref[5:-1] in ids, f'Unresolved marker: {path.name}/{ref}')
            for ref in element.get('aria-labelledby', '').split():
                check(ref in ids, f'Unresolved accessible label: {path.name}/{ref}')
        preview = ROOT / 'diagrams/previews' / f'{path.stem}.png'
        check(preview.is_file(), f'Missing preview: {path.name}')
        with Image.open(preview) as image:
            check(image.width > 500 and image.height > 500, f'Undersized preview: {path.name}')
            check(preview.stat().st_mtime_ns >= path.stat().st_mtime_ns, f'Stale preview: {path.name}')
        if path.name == '00-master.svg':
            nested = root.findall(SVG + 'svg')
            check(len(nested) == len(catalog)-1, 'Master omits detail sheets')
            for panel, child in zip(nested, catalog[1:]):
                check(panel.find(SVG+'title').text == child['title'], 'Master panel/catalog mismatch')
                check(float(panel.get('x')) + float(panel.get('width')) <= sheet['width'], 'Master panel clips horizontally')
                check(float(panel.get('y')) + float(panel.get('height')) <= sheet['height'], 'Master panel clips vertically')
    check({'3V3', 'GND', 'SDA', 'SCL', 'DATA_3V3', 'DATA_5V', 'DATA_DIN', '5V_SYS'} <= seen_nets, 'Drawings omit a core signal/supply net')
    COUNTS.update(svg_files=len(catalog), detail_sheets=len(catalog)-1, embedded_image_instances=embedded_images)

    bounds = json.loads((ROOT / 'diagrams/text-bounds.json').read_text())
    for text in bounds:
        check(0 <= text['left'] <= text['right'] <= text['width'] and 0 <= text['top'] and text['bottom'] <= text['height'], f'Text outside canvas: {text["sheet"]}/{text["text"]}')
    check(not json.loads((ROOT / 'diagrams/layout-errors.json').read_text()), 'Text exceeds a note panel')
    COUNTS['checked_text_labels'] = len(bounds)

    for source in [ROOT / 'README.md', *ROOT.glob('docs/**/*.md'), *ROOT.glob('design/*.md'), *ROOT.glob('assets/**/*.md'), ROOT / 'diagrams/README.md']:
        text = source.read_text()
        for value in re.findall(r'!?\[[^\]]*\]\(([^)]+)\)', text):
            local_target(source, value)
    Links().feed((ROOT / 'diagrams/index.html').read_text())
    required_docs = ['README.md', 'bill-of-materials.md', 'connections.md', 'fabrication.md', 'bring-up.md', 'integration.md', 'sources-and-decisions.md']
    for name in required_docs:
        check((ROOT / 'docs/build' / name).is_file(), f'Missing build document: {name}')
    COUNTS['build_documents'] = len(required_docs)
    pdf = ROOT / 'diagrams/build-atlas.pdf'
    check(pdf.is_file() and pdf.read_bytes().startswith(b'%PDF'), 'Missing/invalid vector PDF')
    info = subprocess.run(['pdfinfo', str(pdf)], capture_output=True, text=True, check=True).stdout
    pages = int(re.search(r'Pages:\s+(\d+)', info).group(1))
    check(pages == len(catalog)-1, 'PDF page count differs from detail sheets')
    COUNTS['pdf_pages'] = pages
    check(pdf.stat().st_mtime_ns >= max((ROOT / 'diagrams/svg' / s['file']).stat().st_mtime_ns for s in catalog), 'PDF predates SVGs')
    check((ROOT / 'diagrams/previews/contact-sheet.png').is_file(), 'Missing visual contact sheet')
    COUNTS['failure_count'] = len(ERRORS)
    print(json.dumps(COUNTS, indent=2))
    if ERRORS:
        for error in ERRORS:
            print('ERROR:', error)
        print('VERDICT: FAIL -- artifact validation failed')
        return 1
    print('VERDICT: PASS')
    return 0


if __name__ == '__main__':
    sys.exit(main())
