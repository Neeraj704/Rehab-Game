#!/usr/bin/env python3
"""Regenerate the self-contained STB-R1 SVG sheets, master, and local gallery."""
from pathlib import Path
from html import escape
from PIL import ImageFont
from functools import lru_cache
import base64
import copy
import json
import hashlib
import mimetypes
import subprocess
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'diagrams/svg'
DESIGN = json.loads((ROOT / 'design/reference-hardware.json').read_text())
INK = '#19354c'
MUTED = '#5d7180'
TEAL = next(net['color'] for net in DESIGN['nets'] if net['name'] == 'SDA')
CREAM = '#f7f4ec'
LINE = '#d8e0e3'
RED = '#d75a60'
GROUND = '#344459'
ORANGE = '#db8b18'
BLUE = '#3e76d1'
GREEN = '#38a367'
PURPLE = '#987ab3'
FONT_FAMILY = 'Noto Sans, DejaVu Sans, sans-serif'


def find_font(bold=False):
    suffix = 'Bold' if bold else 'Regular'
    candidates = [f'/usr/share/fonts/noto/NotoSans-{suffix}.ttf',
                  f'/usr/share/fonts/truetype/dejavu/DejaVuSans{"-Bold" if bold else ""}.ttf',
                  f'/usr/share/fonts/TTF/DejaVuSans{"-Bold" if bold else ""}.ttf']
    for candidate in candidates:
        if Path(candidate).is_file():
            return candidate
    match = subprocess.run(['fc-match', '-f', '%{file}',
                            'sans-serif:style=Bold' if bold else 'sans-serif'],
                           check=True, capture_output=True, text=True).stdout
    if not Path(match).is_file():
        raise RuntimeError('Install a TrueType sans-serif font before generating diagrams.')
    return match


FONT, BOLD_FONT = find_font(), find_font(True)
SHEETS = []
TEXT_BOUNDS = []
LAYOUT_ERRORS = []


@lru_cache(maxsize=128)
def font(size, weight='400'):
    return ImageFont.truetype(BOLD_FONT if weight == '700' else FONT, int(size))


def measure(text, size, weight='400'):
    return font(size, weight).getlength(text)


class Canvas:
    def __init__(self, slug, title, subtitle, height=1200):
        self.slug, self.w, self.h = slug, 1800, height
        self.parts = []
        self.add(f'<svg xmlns="http://www.w3.org/2000/svg" width="1800" height="{height}" viewBox="0 0 1800 {height}" role="img" aria-labelledby="title desc">')
        self.add(f'<title id="title">{escape(title)}</title><desc id="desc">{escape(subtitle)}. STB-R1 documented reference design, not physically validated.</desc>')
        design_hash = hashlib.sha256((ROOT / 'design/reference-hardware.json').read_bytes()).hexdigest()
        self.add(f'<metadata id="{slug}-design-record" data-design-id="{DESIGN["design_id"]}" data-source-sha256="{design_hash}">{escape(json.dumps(DESIGN, sort_keys=True))}</metadata>')
        self.add(f'<defs><marker id="{slug}-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerUnits="userSpaceOnUse" markerWidth="24" markerHeight="24" orient="auto-start-reverse"><path d="M0 0L10 5L0 10Z" fill="context-stroke"/></marker></defs>')
        self.rect(0, 0, 1800, height, CREAM, radius=0, stroke='none')
        self.rect(0, 0, 1800, 130, INK, radius=0, stroke='none')
        self.text(54, 61, title, 34, 'white', weight='700')
        self.text(54, 102, subtitle, 19, '#c8ddd9')
        self.text(1735, 58, 'STB-R1', 20, '#a8d5c9', anchor='end')

    def add(self, value):
        self.parts.append(value)

    def rect(self, x, y, w, h, fill='white', radius=18, stroke=LINE, sw=2, **attrs):
        extra = ' '.join(f'{k.replace("_", "-")}="{escape(str(v))}"' for k, v in attrs.items())
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>')

    def text(self, x, y, value, size=21, color=INK, weight='400', anchor='start'):
        value = str(value)
        self.add(f'<text x="{x}" y="{y}" font-family="{FONT_FAMILY}" font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}">{escape(value)}</text>')
        width = measure(value, size, weight)
        left = x - width if anchor == 'end' else x - width / 2 if anchor == 'middle' else x
        TEXT_BOUNDS.append({'sheet': self.slug, 'text': value, 'left': round(left, 2), 'right': round(left + width, 2), 'top': y - size, 'bottom': y + size * .25, 'width': self.w, 'height': self.h})

    def para(self, x, y, value, width, size=21, color=MUTED, leading=1.42, weight='400'):
        lines, line = [], ''
        for word in value.split():
            trial = f'{line} {word}'.strip()
            if measure(trial, size, weight) > width and line:
                lines.append(line)
                line = word
            else:
                line = trial
        if line:
            lines.append(line)
        for line in lines:
            self.text(x, y, line, size, color, weight)
            y += size * leading
        return y

    def line(self, points, color=TEAL, sw=5, arrow=False, dashed=False, net=None):
        if net:
            known = {n['name']: n['color'] for n in DESIGN['nets']}
            if net not in known or color != known[net]:
                raise ValueError(f'Unknown net or color mismatch: {net} / {color}')
        path = 'M' + ' L'.join(f'{x},{y}' for x, y in points)
        extra = f' marker-end="url(#{self.slug}-arrow)"' if arrow else ''
        extra += ' stroke-dasharray="12 9"' if dashed else ''
        extra += f' data-net="{escape(net)}"' if net else ''
        self.add(f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"{extra}/>')

    def circle(self, x, y, r, fill, stroke='none', sw=2):
        self.add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

    def port(self, x, y, label, color=INK, side='left', pin=None):
        self.circle(x, y, 7, 'white', color, 3)
        self.text(x + 18 if side == 'left' else x - 18, y + 6, label, 18, color, anchor='start' if side == 'left' else 'end')
        if pin:
            self.add(f'<metadata data-pin="{escape(pin)}"/>')

    def photo(self, x, y, w, h, name):
        path = ROOT / 'assets/components' / name
        data = base64.b64encode(path.read_bytes()).decode()
        mime = mimetypes.guess_type(path.name)[0]
        self.add(f'<image x="{x}" y="{y}" width="{w}" height="{h}" href="data:{mime};base64,{data}" preserveAspectRatio="xMidYMid meet" data-source-asset="{name}"/>')

    def note(self, x, y, w, title, body, fill='#edf4f0', height=130):
        self.rect(x, y, w, height, fill, 15, 'none')
        self.text(x + 22, y + 34, title, 21, INK, '700')
        end = self.para(x + 22, y + 67, body, w - 44, 18)
        if end - 18 * 1.42 + 5 > y + height - 10:
            LAYOUT_ERRORS.append({'sheet': self.slug, 'note': title, 'issue': 'body exceeds note panel'})
        if measure(title, 21, '700') > w - 44:
            LAYOUT_ERRORS.append({'sheet': self.slug, 'note': title, 'issue': 'title exceeds note width'})

    def legend(self, y=163):
        items = [(RED, '5 V system'), (ORANGE, '3.3 V'), (GROUND, 'GND'), (TEAL, 'SDA'), (BLUE, 'SCL'), (GREEN, 'LED data'), (PURPLE, 'Air / control')]
        for i, (color, label) in enumerate(items):
            x = 60 + i * 246
            self.line([(x, y), (x + 30, y)], color, 5)
            self.text(x + 42, y + 6, label, 17)

    def footer(self, text='Manufacturer photos: Adafruit / Espressif. Vector assembly concept; dimensions are starting proposals.'):
        self.line([(54, self.h - 63), (1746, self.h - 63)], LINE, 2)
        self.text(54, self.h - 31, text, 17, MUTED)

    def save(self):
        self.footer()
        self.add('</svg>')
        path = OUT / f'{self.slug}.svg'
        path.write_text('\n'.join(self.parts) + '\n')
        SHEETS.append({'file': path.name, 'title': ET.fromstring(path.read_text()).find('{http://www.w3.org/2000/svg}title').text, 'width': self.w, 'height': self.h})
        return path


def ball(c, cx, cy, r, labels=True, tube=True):
    c.circle(cx, cy, r, '#d5e8df', TEAL, 4)
    c.circle(cx, cy, r - 24, '#e9f4ef', '#81bbae', 3)
    c.circle(cx, cy, r - 44, '#c9e8e3', TEAL, 3)
    if labels:
        c.text(cx, cy - 12, 'SEALED AIR', 25, INK, '700', 'middle')
        c.text(cx, cy + 22, 'pressure changes on squeeze', 17, MUTED, anchor='middle')
    c.rect(cx + r - 36, cy - 24, 86, 48, '#97c5b5', 10, TEAL, 3)
    if tube:
        c.line([(cx + r + 50, cy), (cx + r + 135, cy)], PURPLE, 12)


def resistor(c, x, y, horizontal=True, label='330 Ω'):
    if horizontal:
        c.rect(x - 36, y - 13, 72, 26, '#f5ddb0', 4, INK)
        for dx, color in [(-20, ORANGE), (-5, ORANGE), (10, '#a1623b')]:
            c.rect(x + dx, y - 13, 5, 26, color, 0, 'none')
        c.text(x, y - 25, label, 17, INK, anchor='middle')
    else:
        c.rect(x - 14, y - 40, 28, 80, '#f5ddb0', 4, INK)
        c.text(x - 24, y, label, 17, INK, anchor='end')


def capacitor(c, x, y, label, electrolytic=False):
    c.line([(x, y - 45), (x, y - 8)], RED, 4)
    c.line([(x - 23, y - 8), (x + 23, y - 8)], INK, 4)
    c.line([(x - 23, y + 8), (x + 23, y + 8)], INK, 4)
    c.line([(x, y + 8), (x, y + 45)], GROUND, 4)
    c.text(x + 32, y - 15, label, 16)
    if electrolytic:
        c.text(x - 40, y - 15, '+', 23, RED, '700')


def make_wiring():
    c = Canvas('01-system-wiring', '01 / Complete prototype wiring', 'Logical pin connections beside component photos • core electronics + pneumatic ball + laptop', 1300)
    c.legend()
    ball(c, 220, 310, 90, False)
    c.text(92, 209, 'M1 + M2 · soft pneumatic ball', 20, INK, '700')
    c.line([(445, 310), (490, 310), (490, 370), (300, 370), (300, 400)], PURPLE, 9, arrow=True)
    c.rect(80, 400, 400, 355)
    c.text(103, 434, 'U2 · MPRLS breakout / 0x18', 22, INK, '700')
    c.photo(100, 466, 210, 215, 'mprls-3965.jpg')
    c.text(105, 724, '3Vo, RST, EOC: unconnected', 17, MUTED)
    c.rect(660, 320, 410, 485)
    c.text(684, 358, 'U1 · ESP32-DevKitC V4', 23, INK, '700')
    c.photo(775, 390, 180, 325, 'esp32-devkitc-v4-crop.png')
    c.text(687, 767, 'USB serial / BLE + target logic', 18, MUTED)
    c.rect(1180, 430, 255, 250)
    c.text(1200, 465, 'U3 · AHCT125N', 21, INK, '700')
    c.rect(1235, 545, 150, 80, '#283943', 8, 'none')
    c.text(1310, 575, '3.3 → 5 V', 17, 'white', anchor='middle')
    c.text(1310, 604, 'pin 1 → GND', 16, '#c7dad9', anchor='middle')
    c.rect(1535, 405, 215, 345)
    c.text(1555, 441, 'L1 · RGB light', 20, INK, '700')
    c.photo(1550, 457, 185, 155, 'neopixel-jewel-2226.jpg')
    c.text(1555, 700, '7 pixels / PID 2226', 15, MUTED)
    for y, lab, col in [(510, 'VIN', ORANGE), (560, 'GND', GROUND), (610, 'SCL', BLUE), (660, 'SDA', TEAL)]:
        c.port(480, y, lab, col, 'right', 'U2.' + lab)
    labs = [(510, '3V3 · J2.1', ORANGE), (560, 'GND', GROUND), (610, '22 · J3.3', BLUE), (660, '21 · J3.6', TEAL)]
    for y, lab, col in labs:
        c.port(660, y, lab, col)
    for y, col, net in [(510, ORANGE, '3V3'), (560, GROUND, 'GND'), (610, BLUE, 'SCL'), (660, TEAL, 'SDA')]:
        c.line([(480, y), (660, y)], col, 5, net=net)
    c.port(1070, 510, '18 · J3.9', GREEN, 'right', 'U1.GPIO18')
    c.port(1180, 510, '2 / 1A', GREEN)
    c.line([(1070, 510), (1180, 510)], GREEN, 5, net='DATA_3V3')
    c.port(1435, 645, '3 / 1Y', GREEN, 'right', 'U3.3')
    c.port(1535, 645, 'IN', GREEN, 'left', 'L1.DIN')
    c.line([(1435, 645), (1454, 645)], GREEN, 5, net='DATA_5V')
    c.line([(1526, 645), (1535, 645)], GREEN, 5, net='DATA_DIN')
    resistor(c, 1490, 645, label='R1')
    c.text(1440, 742, '330 Ω at light end', 16, MUTED)
    c.port(1070, 420, '5V · J2.19', RED, 'right', 'U1.5V')
    c.line([(1070, 420), (1120, 420), (1120, 310), (1720, 310)], RED, 5, net='5V_SYS')
    c.text(1160, 292, '5V_SYS · USB-derived in this wired view', 18, RED, '700')
    c.line([(1290, 310), (1290, 430)], RED, 5, net='5V_SYS')
    c.text(1309, 403, '14 / VCC', 16, RED)
    c.line([(1635, 310), (1635, 405)], RED, 5, net='5V_SYS')
    c.text(1650, 367, 'PWR', 17, RED)
    c.line([(620, 910), (1730, 910)], GROUND, 5, net='GND')
    c.line([(620, 560), (620, 910)], GROUND, 5, net='GND')
    c.line([(1290, 680), (1290, 910)], GROUND, 5, net='GND')
    c.text(1308, 819, '7 / GND', 17, GROUND)
    c.line([(1635, 750), (1635, 910)], GROUND, 5, net='GND')
    c.text(1650, 820, 'GND', 17, GROUND)
    for x, y, col in [(1290, 310, RED), (1635, 310, RED), (620, 560, GROUND), (620, 910, GROUND), (1290, 910, GROUND), (1635, 910, GROUND)]:
        c.circle(x, y, 6, col)
    c.rect(715, 202, 310, 63, '#e4ecef', 11, 'none')
    c.text(870, 242, 'Laptop USB · data + power', 19, INK, '700', 'middle')
    c.line([(870, 265), (870, 320)], BLUE, 7, arrow=True)
    c.note(70, 975, 525, 'Light-circuit detail is on sheet 05', 'Includes R2 pull-down, C1 bypass, C2 bulk capacitor and all unused buffer pins.', height=170)
    c.note(635, 975, 525, 'One controller power source', 'Battery/boost output is disconnected here. Portable mode uses BLE and is on sheet 06.', height=170)
    c.note(1200, 975, 525, 'Pin rails are logical references', 'Match silkscreen and header table. Dots join nets; undotted crossings do not connect.', height=170)
    c.save()


def make_ball():
    c = Canvas('02-ball-cross-section', '02 / Ball layers and sensing placement', 'The airtight bladder senses deformation; the electronics stay outside the active grip region', 1200)
    ball(c, 470, 580, 260)
    c.line([(92, 575), (187, 575)], RED, 10, arrow=True)
    c.line([(840, 660), (744, 660)], RED, 10, arrow=True)
    c.text(93, 535, 'SQUEEZE', 21, RED, '700')
    c.rect(744, 494, 86, 60, '#eadcc3', 16, TEAL)
    for x, col in [(763, GREEN), (785, '#e4b442'), (807, RED)]:
        c.circle(x, 515, 8, col)
    c.text(470, 233, 'M6 · light + diffuser on the same neck collar', 20, INK, '700', 'middle')
    c.line([(783, 554), (783, 580)], PURPLE, 5, dashed=True)
    for x, y, n in [(290, 395, '1'), (321, 456, '2'), (471, 689, '3'), (730, 580, '4'), (784, 522, '5')]:
        c.circle(x, y, 20, INK)
        c.text(x, y + 7, n, 20, 'white', '700', 'middle')
    c.line([(210, 943), (730, 943)], MUTED, 2)
    c.line([(210, 928), (210, 958)], MUTED, 2)
    c.line([(730, 928), (730, 958)], MUTED, 2)
    c.text(470, 983, '68 mm OD · initial ergonomic concept', 19, MUTED, anchor='middle')
    descriptions = [
        ('1 · Soft outer sleeve M1', 'Approximately 3 mm silicone wall; close contact with bladder; comfortable seams and texture.'),
        ('2 · Sealed elastic bladder M2', 'Approximately 62 mm inflated OD. A separate sealed bladder carries the air seal.'),
        ('3 · Connected air volume', 'Pressure changes reach the tube after equilibration. Uniform pressure is not universal Newton accuracy.'),
        ('4 · Neck adaptor + tube M5/M3', 'Retained airtight interface; strain relief takes tugs, not the sensor port.'),
        ('5 · Light outside squeeze zone', 'Jewel, series resistor and capacitor under a diffuser; no exposed solder or hard grip edges.'),
        ('6 · Protected external pod', 'Pressure sensor, ESP32, buffer and optional battery. Smaller integrated PCB is a later iteration.')]
    y = 215
    for title, body in descriptions:
        c.note(960, y, 770, title, body, height=132)
        y += 144
    c.text(91, 1090, 'Concept cross-section only. Actual bladder neck, wall thickness and hand fit require physical evaluation.', 19, MUTED)
    c.save()


def make_pneumatic():
    c = Canvas('03-pneumatic-network', '03 / Airtight pneumatic connections', 'Purple lines are air tubing, not electrical wires • the service branch stays sealed while playing', 1150)
    ball(c, 185, 560, 108, False)
    c.text(185, 742, 'M2 · sealed bladder', 19, INK, '700', 'middle')
    c.rect(426, 510, 175, 100, '#e4eeeb', 13, TEAL)
    c.text(513, 548, 'M5', 24, INK, '700', 'middle')
    c.text(513, 581, 'neck adaptor', 17, INK, anchor='middle')
    c.line([(428, 560), (601, 560), (840, 560), (1100, 560)], PURPLE, 12, arrow=True)
    c.rect(1120, 398, 565, 350)
    c.text(1145, 437, 'U2 · Adafruit MPRLS pressure port', 23, INK, '700')
    c.photo(1150, 460, 250, 250, 'mprls-3965.jpg')
    c.para(1430, 510, '2.5 mm diameter stainless port; 3.7 mm long. Tube enters this port, not an electrical pin.', 230, 20)
    c.line([(1100, 560), (1220, 560), (1220, 548), (1276, 548)], PURPLE, 6, arrow=True)
    c.circle(840, 560, 13, PURPLE)
    c.line([(840, 560), (840, 340)], PURPLE, 10)
    c.rect(769, 260, 142, 80, '#eadfcf', 10, PURPLE)
    c.text(840, 294, 'VALVE', 20, INK, '700', 'middle')
    c.text(840, 322, 'closed + capped', 15, INK, anchor='middle')
    c.line([(840, 260), (840, 221)], PURPLE, 10)
    c.rect(809, 188, 62, 32, INK, 7, 'none')
    c.text(951, 280, 'M4 · fill / reference branch', 20, INK, '700')
    c.para(950, 320, 'Open only during setup. Use a compatible hand syringe or reference-pressure instrument; reseal before sensing.', 690, 20)
    c.text(648, 622, 'M3 · short soft tube', 21, INK, '700')
    c.text(648, 656, 'Start near 3/32 in ID; verify fit.', 18, MUTED)
    c.note(65, 840, 525, 'Seal', 'Actual neck and barb fit govern leakage. The cosmetic sleeve seam is not the pressure seal.', height=173)
    c.note(635, 840, 525, 'Volume + response', 'Short tubing, a low-volume tee and no kinks. Changing tubing changes the response and calibration.', height=173)
    c.note(1205, 840, 525, 'Measure pressure', '0–25 psi is absolute pressure. Use relaxed-ball delta; calibrate separately for Newton estimates.', height=173)
    c.save()


def make_sensor():
    c = Canvas('04-sensor-interface', '04 / Pressure sensor electrical interface', 'Four connections • breakout VIN at 3.3 V • I²C address 0x18 • exact reference modules', 1150)
    c.rect(90, 255, 480, 595)
    c.text(113, 294, 'U1 · ESP32-DevKitC V4', 24, INK, '700')
    c.photo(217, 325, 235, 255, 'esp32-devkitc-v4-crop.png')
    c.rect(1130, 255, 560, 595)
    c.text(1154, 294, 'U2 · Adafruit MPRLS / PID 3965', 24, INK, '700')
    c.photo(1290, 326, 285, 248, 'mprls-3965.jpg')
    pins = [(615, '3V3 · J2.1', 'VIN', ORANGE, '3V3'), (672, 'GND', 'GND', GROUND, 'GND'), (729, 'GPIO22 · J3.3', 'SCL', BLUE, 'SCL'), (786, 'GPIO21 · J3.6', 'SDA', TEAL, 'SDA')]
    for y, a, b, color, net in pins:
        c.port(570, y, a, color, 'right')
        c.port(1130, y, b, color)
        c.line([(570, y), (1130, y)], color, 6, net=net)
        c.text(850, y - 17, net, 20, color, '700', 'middle')
    c.note(85, 900, 510, 'Leave these pads unconnected', '3Vo = regulator output. RST has an onboard pull-up. EOC is optional with readiness polling.', height=143)
    c.note(645, 900, 510, 'Logic-level compatibility', 'The breakout has regulation/shifting. No added 5 V I²C pull-ups. Start with short wires at 100 kHz.', height=143)
    c.note(1205, 900, 510, 'Pressure range', '0–25 psi absolute ≈ 0–172.4 kPa. Atmospheric baseline consumes part of this range.', height=143)
    c.save()


def make_led():
    c = Canvas('05-light-buffer-circuit', '05 / Light circuit and 14-pin buffer', 'SN74AHCT125N top view • use AHCT logic • data resistor and bulk capacitor near the Jewel', 1420)
    c.line([(100, 226), (1740, 226)], RED, 5, net='5V_SYS')
    c.text(103, 201, '5V_SYS · 5 V wired / approximately 5.2 V portable', 21, RED, '700')
    c.line([(100, 975), (1740, 975)], GROUND, 5, net='GND')
    c.text(103, 1010, 'GND · shared power and logic reference', 19, GROUND)
    c.rect(80, 332, 365, 180)
    c.text(104, 368, 'ESP32 · GPIO18', 24, INK, '700')
    c.text(104, 408, 'J3 pin 9 / 3.3 V data', 20, MUTED)
    c.rect(726, 296, 335, 520, '#293c47', 12, 'none')
    c.add('<path d="M864 296 Q893 348 922 296" fill="#f7f4ec"/>')
    c.text(893, 537, 'U3', 30, 'white', '700', 'middle')
    c.text(893, 578, 'AHCT125N', 22, '#b5d1cf', anchor='middle')
    left = [('1 · /1OE', GROUND), ('2 · 1A', GREEN), ('3 · 1Y', GREEN), ('4 · /2OE', RED), ('5 · 2A', GROUND), ('6 · 2Y · NC', MUTED), ('7 · GND', GROUND)]
    right = [('14 · VCC', RED), ('13 · /4OE', RED), ('12 · 4A', GROUND), ('11 · 4Y · NC', MUTED), ('10 · /3OE', RED), ('9 · 3A', GROUND), ('8 · 3Y · NC', MUTED)]
    for i, ((lab, col), (lab2, col2)) in enumerate(zip(left, right)):
        y = 363 + i * 62
        c.line([(680, y), (726, y)], col, 5)
        c.text(736, y + 6, lab, 16, 'white')
        c.line([(1061, y), (1107, y)], col2, 5)
        c.text(1050, y + 6, lab2, 16, 'white', anchor='end')
        if i in [3, 4]:
            c.text(657, y + 5, '5V' if i == 3 else 'GND', 17, col, anchor='end')
        if i in [1, 2, 4, 5]:
            c.text(1120, y + 5, '5V' if i in [1, 4] else 'GND', 17, col2)
    c.line([(445, 425), (680, 425)], GREEN, 5, net='DATA_3V3')
    c.line([(520, 425), (520, 640)], GREEN, 4, net='DATA_3V3')
    c.line([(520, 720), (520, 975)], GROUND, 4, net='GND')
    resistor(c, 520, 680, False, 'R2 · 100 kΩ')
    c.circle(520, 425, 6, GREEN)
    c.line([(680, 363), (619, 363), (619, 975)], GROUND, 4, net='GND')
    c.line([(680, 735), (660, 735), (660, 975)], GROUND, 4, net='GND')
    c.line([(1107, 363), (1225, 363), (1225, 226)], RED, 4, net='5V_SYS')
    c.line([(680, 487), (598, 487), (598, 890), (1405, 890), (1405, 624), (1424, 624)], GREEN, 5, net='DATA_5V')
    c.line([(1496, 624), (1510, 624)], GREEN, 5, net='DATA_DIN')
    resistor(c, 1460, 624, label='R1 · 330 Ω')
    c.rect(1510, 327, 236, 430)
    c.text(1533, 363, 'L1 · RGB Jewel', 20, INK, '700')
    c.photo(1524, 390, 210, 187, 'neopixel-jewel-2226.jpg')
    c.port(1510, 624, 'IN / DIN', GREEN)
    c.port(1620, 327, 'PWR', RED, 'right')
    c.line([(1620, 226), (1620, 327)], RED, 5, net='5V_SYS')
    c.line([(1620, 757), (1620, 975)], GROUND, 5, net='GND')
    c.text(1640, 820, 'GND', 17, GROUND)
    c.text(1530, 716, 'OUT: unconnected', 16, MUTED)
    c.line([(1330, 226), (1330, 346)], RED, 4, net='5V_SYS')
    capacitor(c, 1330, 391, 'C1 · 100 nF')
    c.line([(1330, 436), (1330, 975)], GROUND, 4, net='GND')
    c.line([(1730, 226), (1730, 790)], RED, 4, net='5V_SYS')
    capacitor(c, 1730, 835, '', True)
    c.line([(1730, 880), (1730, 975)], GROUND, 4, net='GND')
    c.text(1670, 910, 'C2', 18, INK)
    for x, y, col in [(1225, 226, RED), (1620, 226, RED), (1330, 226, RED), (1730, 226, RED), (520, 975, GROUND), (619, 975, GROUND), (660, 975, GROUND), (1330, 975, GROUND), (1620, 975, GROUND), (1730, 975, GROUND)]:
        c.circle(x, y, 6, col)
    c.note(75, 1088, 525, 'Unused channel net flags', '/2OE=4, /3OE=10, /4OE=13 → VCC. Inputs 5, 9, 12 → GND. Outputs 6, 8, 11 remain NC.', height=183)
    c.note(638, 1088, 525, 'Local passives', 'C1 beside buffer supply. R1 beside DIN. C2 = 1000 µF / 10 V at light supply; + to PWR, − to GND.', height=183)
    c.note(1201, 1088, 525, 'Data path + harness', 'GPIO18 → pin 2 → pin 3 → J1.3 → R1 → IN. J1.1 = PWR; J1.2 = GND. Limit brightness and measure current.', height=183)
    c.save()


def make_power():
    c = Canvas('06-power-modes', '06 / USB and battery power modes', 'Select one controller power input • disconnect boost output before ESP32 USB programming', 1360)
    c.rect(60, 207, 800, 1000)
    c.rect(900, 207, 840, 1000)
    c.text(86, 255, 'A · WIRED / USB SERIAL', 26, INK, '700')
    c.text(925, 255, 'B · PORTABLE / BLE', 26, INK, '700')
    c.rect(120, 315, 285, 145, '#e6edf0', 12, INK)
    c.text(262, 372, 'LAPTOP', 26, INK, '700', 'middle')
    c.text(262, 408, 'USB data + power', 18, MUTED, anchor='middle')
    c.photo(555, 297, 195, 325, 'esp32-devkitc-v4-crop.png')
    c.line([(405, 388), (535, 388)], BLUE, 8, arrow=True)
    c.text(467, 355, 'W1', 20, BLUE, '700', 'middle')
    c.text(530, 655, 'U1 · micro-USB input', 21, INK, '700')
    c.line([(642, 674), (642, 759), (172, 759)], RED, 5, arrow=True, net='5V_SYS')
    c.text(117, 804, 'J2.19 5 V → buffer + light', 22, RED, '700')
    c.text(117, 849, 'J2.1 3.3 V → pressure breakout VIN', 20, ORANGE, '700')
    c.note(95, 924, 722, 'Battery output unplugged in mode A', 'Use low brightness and check the real USB current budget. A charge-only cable cannot transmit readings.', height=177)
    c.photo(927, 312, 290, 208, 'lipo-2500mah-328.jpg')
    c.photo(1373, 312, 290, 208, 'powerboost-1000c-2465.jpg')
    c.text(931, 555, 'B1 · protected 3.7 V / 2500 mAh', 19, INK, '700')
    c.text(1350, 555, 'P1 · PowerBoost 1000C', 19, INK, '700')
    c.line([(1217, 417), (1373, 417)], ORANGE, 7, arrow=True)
    c.text(1280, 381, 'JST battery', 16, INK, anchor='middle')
    c.line([(1513, 575), (1513, 662), (1040, 662)], RED, 6, arrow=True, net='5V_SYS')
    c.text(1025, 705, 'P1 5V → J_PWR.1 → U1 J2.19 / 5V_SYS', 18, RED, '700')
    c.text(1025, 746, 'P1 GND → J_PWR.2 → GND; U1 USB unplugged', 18, GROUND)
    c.rect(947, 797, 300, 130, '#e4ecef', 10, 'none')
    c.text(969, 833, 'Charge input W2', 20, INK, '700')
    c.text(969, 868, '5 V / 2 A → P1 micro-USB', 17, MUTED)
    c.line([(947, 860), (918, 860), (918, 285), (1430, 285), (1430, 312)], BLUE, 5, arrow=True)
    c.rect(1383, 795, 300, 133, '#e6efea', 10, 'none')
    c.text(1405, 834, 'SW3: EN ↔ GND', 20, INK, '700')
    c.text(1405, 870, 'Closed = OFF; open = ON', 17, MUTED)
    c.note(929, 965, 779, 'Charging and programming are different', 'B1 stays attached. P1 USB/BAT/VS pads are not its 5V output. Use P1 for charging; disconnect P1 output before U1 USB.', height=174)
    c.text(65, 1270, 'PowerBoost charge rate: 1 A. Reference 2500 mAh cell supports it. Verify substitute battery ratings and polarity.', 19, MUTED)
    c.save()


def make_pod():
    c = Canvas('07-pod-and-assembly', '07 / Protected pod and ball connection', 'Development boards and battery are outside the ball • starting enclosure envelope, not production CAD', 1350)
    ball(c, 193, 430, 110, False)
    c.text(80, 271, 'Soft handheld ball', 24, INK, '700')
    c.line([(438, 430), (504, 430), (504, 545), (860, 545)], PURPLE, 10, arrow=True)
    c.text(76, 651, 'Tube + 3-wire light harness', 20, MUTED)
    c.rect(542, 220, 1140, 780, '#e5ebe8', 27, TEAL, 4)
    c.text(574, 266, 'M7 · EXTERNAL ELECTRONICS POD', 26, INK, '700')
    c.rect(574, 295, 1076, 340, 'white', 17, LINE)
    c.photo(594, 314, 184, 302, 'esp32-devkitc-v4-crop.png')
    c.photo(849, 334, 250, 211, 'mprls-3965.jpg')
    c.photo(1199, 334, 257, 211, 'powerboost-1000c-2465.jpg')
    c.rect(1480, 375, 139, 106, '#283943', 10, 'none')
    c.text(1549, 416, 'U3', 21, 'white', '700', 'middle')
    c.text(1549, 451, 'AHCT125N', 15, '#c7dad9', anchor='middle')
    c.line([(542, 545), (565, 545), (565, 637), (800, 637), (800, 420), (974, 420)], PURPLE, 6, arrow=True)
    c.text(806, 603, 'U1 / U2 / U3: insulated protoboard', 18, INK, '700')
    c.text(1208, 586, 'P1 near charge access', 17, MUTED)
    c.line([(574, 663), (1650, 663)], MUTED, 2, dashed=True)
    c.photo(830, 688, 345, 253, 'lipo-2500mah-328.jpg')
    c.text(602, 740, 'Separate battery', 21, INK, '700')
    c.text(602, 770, 'pocket', 21, INK, '700')
    c.para(602, 815, 'No screws, solder points or squeeze loads against the pack. Retain it without compression.', 210, 19)
    c.text(1224, 725, 'Route and service', 21, INK, '700')
    c.para(1224, 770, 'USB connector access; tube strain relief; antenna clearance; keyed light connector; EN switch.', 383, 20)
    c.note(65, 790, 422, 'Light at the ball neck', 'Protect Jewel + R1 + C2 under a diffuser. Tube and wire have separate retention.', height=191)
    c.note(66, 1035, 782, 'Initial pod size: 130 × 95 × 35 mm', 'Measure actual parts, wiring bends and standoff clearances before fabrication. Tabletop mounting is a practical first option.', height=175)
    c.note(889, 1035, 782, 'Later integrated product', 'Miniaturize PCB/power and isolate rigid parts outside squeeze loads. Re-test grip, sealing, heat and force calibration.', height=175)
    c.save()


def make_integration():
    c = Canvas('08-sensing-game-feedback', '08 / Sensing, gameplay and feedback', 'Collect → Compute → Communicate • one squeeze event • force window expressed as a visible gap', 1200)
    for x, title, body in [(64, 'COLLECT', 'Ball → pressure sensor → valid timestamped samples'), (646, 'COMPUTE', 'ESP32 + host → event detection and target comparison'), (1228, 'COMMUNICATE', 'Game + light + host sound + session history')]:
        c.note(x, 180, 515, title, body, height=143)
    c.rect(65, 402, 470, 310)
    c.text(91, 444, '1 · Squeeze + pressure', 25, INK, '700')
    ball(c, 210, 580, 78, False, tube=False)
    c.para(355, 502, 'Air pressure, not direct Newton force. Save relaxed baseline and sample quality.', 155, 20)
    c.rect(652, 402, 470, 310)
    c.text(678, 444, '2 · Evaluate one event', 25, INK, '700')
    c.para(679, 498, 'Filter → squeeze/release → completed peak or approved hold statistic → target ID / below / inside / above.', 408, 23)
    c.text(680, 680, 'Do not pass on a brief green crossing.', 18, RED, '700')
    c.rect(1240, 402, 490, 310)
    c.text(1266, 444, '3 · Pass through the gap', 24, INK, '700')
    c.rect(1500, 466, 83, 75, '#75bca9', 7, TEAL)
    c.rect(1500, 608, 83, 65, '#75bca9', 7, TEAL)
    c.circle(1400, 576, 27, '#eac166', INK, 2)
    c.circle(1410, 570, 4, INK)
    c.line([(1432, 576), (1595, 576)], GREEN, 5, arrow=True)
    c.text(1265, 688, 'Too high → top; too low → bottom.', 18, MUTED)
    c.line([(535, 550), (650, 550)], TEAL, 6, arrow=True)
    c.line([(1122, 550), (1238, 550)], TEAL, 6, arrow=True)
    c.line([(1480, 722), (1480, 800), (318, 800), (318, 725)], PURPLE, 6, arrow=True)
    c.text(790, 783, 'Target/feedback returns to ESP32 → physical light', 20, PURPLE, '700', 'middle')
    c.note(66, 864, 515, 'Light = live guidance + final result', 'Green in band; yellow near; red further away. Idle/device faults have their own states.', height=196)
    c.note(646, 864, 515, 'Sound is digital', 'Laptop/app plays controllable success/miss feedback. No physical ball speaker is required.', height=196)
    c.note(1226, 864, 515, 'Report understandable performance', 'Repetitions, accuracy, score and comparable history. Hide Newton thresholds; score is not clinical recovery.', height=196)
    c.save()


def make_atlas():
    c = Canvas('09-component-atlas', '09 / Component atlas and item groups', 'Photos identify the selected modules • generic mechanical parts and passives are vector concepts', 1620)
    cards = [
        ('U1 · Controller', 'ESP32-DevKitC V4 / WROOM-32E', 'esp32-devkitc-v4-crop.png'),
        ('U2 · Pressure', 'Adafruit MPRLS / PID 3965 / 0x18', 'mprls-3965.jpg'),
        ('L1 · Physical feedback', 'RGB NeoPixel Jewel / PID 2226 / 7 pixels', 'neopixel-jewel-2226.jpg'),
        ('P1 · Portable power', 'PowerBoost 1000C / PID 2465', 'powerboost-1000c-2465.jpg'),
        ('B1 · Compatible battery', 'Protected 3.7 V 2500 mAh / PID 328', 'lipo-2500mah-328.jpg'),
        ('U3 · Logic buffer', 'SN74AHCT125N / PDIP-14', None),
        ('R1 / R2 / C1 / C2', '330 Ω; 100 kΩ; 100 nF; 1000 µF / 10 V', None),
        ('M1 / M2 · Soft ball', 'Outer sleeve + separately sealed air bladder', None),
        ('M3 / M4 / M5 · Air path', 'Tube + sealed tee/valve + neck adaptor', None),
        ('M6 · Light neck cap', 'Translucent diffuser; protected soldering', None),
        ('M7 / M8 · Pod + mounting', 'Rigid enclosure, retention and strain relief', None),
        ('Harness / USB / switches', 'W1/W2/W3; J1/J_PWR; SW1/SW2/SW3', None)]
    for i, (title, body, photo) in enumerate(cards):
        x, y = 55 + (i % 3) * 580, 183 + (i // 3) * 338
        c.rect(x, y, 552, 313)
        c.text(x + 21, y + 36, title, 22, INK, '700')
        if photo:
            c.photo(x + 85, y + 54, 380, 191, photo)
        elif i == 5:
            c.rect(x + 155, y + 91, 230, 109, '#293c47', 10, 'none')
            c.text(x + 270, y + 151, 'AHCT125N', 22, 'white', '700', 'middle')
            for j in range(7):
                for px in [x + 138, x + 387]:
                    c.rect(px, y + 92 + j * 15, 17, 8, '#9cafb4', 0, 'none')
        elif i == 6:
            resistor(c, x + 150, y + 137, label='R1 / R2')
            capacitor(c, x + 365, y + 134, 'C1 / C2', True)
        elif i == 7:
            ball(c, x + 270, y + 141, 80, False)
        elif i == 8:
            c.line([(x + 85, y + 158), (x + 445, y + 158)], PURPLE, 12)
            c.line([(x + 275, y + 158), (x + 275, y + 82)], PURPLE, 10)
            c.rect(x + 246, y + 65, 58, 30, INK, 4, 'none')
        elif i == 9:
            c.rect(x + 170, y + 85, 195, 132, '#d6e9dd', 45, TEAL)
            for j, col in enumerate([GREEN, '#e0b347', RED]):
                c.circle(x + 220 + j * 45, y + 146, 14, col)
        elif i == 10:
            c.rect(x + 125, y + 86, 300, 130, '#d9e5e1', 20, TEAL)
            c.text(x + 275, y + 155, 'PROTECTED POD', 20, INK, '700', 'middle')
        else:
            for j, col in enumerate([RED, GROUND, GREEN]):
                c.line([(x + 110, y + 112 + j * 30), (x + 400, y + 112 + j * 30)], col, 7)
            c.rect(x + 360, y + 90, 56, 112, '#c5d2cf', 7, INK)
        c.para(x + 21, y + 270, body, 510, 18, color=MUTED)
    c.save()


def make_harness():
    c = Canvas('10-connectors-and-buttons', '10 / Light harness and control buttons', 'Defined connector cavity numbers • verify the purchased connector with a continuity meter', 1380)
    c.rect(70, 208, 1655, 540)
    c.text(95, 250, 'J1 · electrical net diagram, not a universal connector mating-face view', 26, INK, '700')
    c.rect(590, 319, 180, 330, '#dde9e3', 16, TEAL)
    c.rect(920, 319, 180, 330, '#dde9e3', 16, TEAL)
    c.text(680, 298, 'POD SIDE', 20, INK, '700', 'middle')
    c.text(1010, 298, 'BALL SIDE', 20, INK, '700', 'middle')
    rows = [(377, '1', RED, '5V_SYS', 'L1 PWR + C2 positive'),
            (484, '2', GROUND, 'GND', 'L1 GND + C2 negative'),
            (591, '3', GREEN, 'U3 pin 3 / 1Y', 'R1 330 Ω → L1 DIN')]
    for y, number, color, source, dest in rows:
        c.text(98, y + 6, source, 23, color, '700')
        c.line([(400, y), (590, y)], color, 6)
        c.line([(770, y), (920, y)], color, 6)
        c.line([(1100, y), (1240, y)], color, 6)
        for x in [680, 1010]:
            c.circle(x, y, 26, color)
            c.text(x, y + 8, number, 23, 'white', '700', 'middle')
        c.text(1254, y + 6, dest, 22, color)
    c.text(94, 703, 'Use cavity marks and a recorded photograph. Mirrored connector faces can reverse left/right order.', 21, MUTED)
    for x, title, gpio, header in [(70, 'SW1 · relaxed zero request', 'GPIO26', 'J2.10'),
                                 (935, 'SW2 · pause / stop request', 'GPIO27', 'J2.11')]:
        c.rect(x, 788, 790, 344)
        c.text(x + 24, 835, title, 25, INK, '700')
        c.text(x + 26, 897, f'{gpio} / {header}', 22, PURPLE, '700')
        c.line([(x + 269, 891), (x + 371, 891)], PURPLE, 5)
        c.circle(x + 371, 891, 8, 'white', INK, 3)
        c.circle(x + 465, 891, 8, 'white', INK, 3)
        c.line([(x + 371, 891), (x + 452, 865)], INK, 5)
        c.line([(x + 465, 891), (x + 675, 891)], GROUND, 5)
        c.text(x + 682, 897, 'GND', 22, GROUND)
        c.para(x + 24, 960, 'Normally open. Firmware internal pull-up: released HIGH, pressed LOW. Debounce in firmware. Check paired legs on four-leg tactile switches.', 736, 21)
    c.note(72, 1170, 788, 'Route light wiring with the pressure tube', 'Separate strain relief; no wires pierce the bladder. Disconnect power before unplugging/replugging light.', height=118)
    c.note(934, 1170, 790, 'These buttons are software requests', 'Zero only while relaxed. Pause halts exercise; SW3 is the separate portable boost ON/OFF switch.', height=118)
    c.save()


def make_exploded():
    c = Canvas('11-ball-fabrication-details', '11 / Ball assembly and neck detail', 'Exploded conceptual layers • manufacture the pressure seal separately from the removable soft cover', 1470)
    c.text(65, 198, 'A · sleeve and bladder assembly', 27, INK, '700')
    c.circle(230, 440, 148, '#d5e8df', TEAL, 4)
    c.circle(230, 440, 114, CREAM, TEAL, 3)
    c.rect(341, 419, 58, 42, CREAM, 2, 'none')
    c.text(230, 650, 'M1 · soft cover', 22, INK, '700', 'middle')
    c.para(75, 697, 'Approx. 68 mm OD / 3 mm wall. Removable opening or cover halves; cosmetic seam kept away from grip.', 350, 21)
    c.circle(770, 440, 134, '#c9e8e3', TEAL, 4)
    c.rect(870, 419, 100, 42, '#97c5b5', 8, TEAL, 3)
    c.text(770, 432, 'SEALED', 27, INK, '700', 'middle')
    c.text(770, 470, 'AIR', 27, INK, '700', 'middle')
    c.text(770, 650, 'M2 · factory-sealed bladder', 22, INK, '700', 'middle')
    c.para(588, 697, 'Approx. 62 mm inflated OD. Joined seam and neck are the airtight enclosure; test before inserting.', 370, 21)
    c.line([(439, 440), (585, 440)], TEAL, 6, arrow=True)
    c.text(510, 396, 'fit inside', 21, TEAL, '700', 'middle')
    c.rect(1120, 267, 613, 512)
    c.text(1143, 311, 'M6 · serviceable light cap', 25, INK, '700')
    c.rect(1244, 372, 312, 83, '#d9eade', 30, TEAL, 3)
    c.text(1400, 423, 'Translucent diffuser', 20, INK, anchor='middle')
    c.line([(1400, 475), (1400, 520)], MUTED, 3, arrow=True, dashed=True)
    c.rect(1244, 540, 312, 62, '#283943', 8, 'none')
    c.text(1400, 580, 'L1 Jewel + R1 + C2', 20, 'white', anchor='middle')
    c.line([(1400, 620), (1400, 652)], MUTED, 3, arrow=True, dashed=True)
    c.rect(1244, 670, 312, 57, '#dde9e3', 12, TEAL)
    c.text(1400, 706, 'Insulated retained collar', 19, INK, anchor='middle')
    c.text(65, 858, 'B · sealed neck connection + independently retained light wiring', 27, INK, '700')
    c.rect(80, 940, 300, 155, '#c9e8e3', 25, TEAL, 3)
    c.text(230, 1000, 'M2 soft neck', 24, INK, '700', 'middle')
    c.text(230, 1045, 'Actual purchased geometry', 18, MUTED, anchor='middle')
    c.rect(437, 956, 321, 122, '#dce4df', 12, TEAL, 3)
    c.text(598, 1004, 'M5 matching adaptor', 23, INK, '700', 'middle')
    c.text(598, 1044, 'Barb / flange + seal + collar', 18, MUTED, anchor='middle')
    c.line([(380, 1018), (437, 1018)], PURPLE, 14)
    c.line([(758, 1018), (1310, 1018)], PURPLE, 14, arrow=True)
    c.text(1010, 1073, 'M3 tube → M4 tee → U2 port', 24, PURPLE, '700', 'middle')
    c.rect(1345, 937, 374, 163, '#edf4f0', 14, TEAL)
    c.para(1371, 984, 'Strain relief holds the tube jacket. The sensor port does not carry tug loads.', 320, 22)
    c.line([(460, 906), (1200, 906)], GREEN, 6)
    c.text(839, 886, 'Light harness outside air seal → pod J1', 21, GREEN, '700', 'middle')
    c.note(73, 1190, 793, 'Do not choose adhesive by appearance', 'Use material-compatible joining and supplier process. Test seam/neck fatigue and sealing; a solid foam ball is not an air bladder.', height=171)
    c.note(930, 1190, 794, 'Fit mock-up before mold or enclosure', 'Validate sleeve resistance, cap clearance and tube exit. These drawings give assembly intent, not manufacturing tolerances.', height=171)
    c.save()


def make_calibration():
    c = Canvas('12-pressure-and-calibration-bench', '12 / Measurement and calibration bench', 'First characterize pressure and leakage • Newton estimates need an assembled-ball reference-load fixture', 1340)
    c.rect(66, 210, 1668, 401)
    c.text(92, 258, 'A · compare a pressure reference through the service branch', 27, INK, '700')
    ball(c, 210, 423, 84, False)
    c.line([(429, 423), (744, 423), (1033, 423)], PURPLE, 10, arrow=True)
    c.circle(744, 423, 11, PURPLE)
    c.line([(744, 423), (744, 348), (920, 348)], PURPLE, 8)
    c.rect(920, 290, 356, 99, '#e8eee9', 14, TEAL)
    c.text(1098, 329, 'Pressure reference', 24, INK, '700', 'middle')
    c.text(1098, 361, 'Use consistent reference units', 17, MUTED, anchor='middle')
    c.rect(1040, 432, 259, 112, '#e8eee9', 14, TEAL)
    c.text(1170, 479, 'U2 MPRLS', 23, INK, '700', 'middle')
    c.text(1170, 517, 'absolute pressure', 19, MUTED, anchor='middle')
    c.line([(1033, 423), (1170, 423), (1170, 432)], PURPLE, 8)
    c.text(91, 565, 'Record ambient, relaxed baseline, range, return, drift, response and leak-test conditions.', 22, MUTED)
    c.rect(68, 650, 1665, 451)
    c.text(93, 698, 'B · optional force-reference fixture (defined contact geometry)', 27, INK, '700')
    c.rect(134, 992, 470, 34, INK, 3, 'none')
    ball(c, 369, 890, 86, False)
    c.rect(262, 777, 214, 22, INK, 3, 'none')
    c.line([(369, 732), (369, 772)], RED, 9, arrow=True)
    c.text(549, 776, 'Known force gauge / load cell', 24, INK, '700')
    c.text(551, 816, 'Controlled loading platen', 22, MUTED)
    c.text(630, 1012, 'Fixed support + recorded orientation', 22, MUTED)
    c.para(1080, 777, 'Collect loading/unloading pairs at varied orientations, grip-like contacts and speeds. Fit a model, then evaluate held-out observations.', 597, 24)
    c.para(1080, 966, 'Fixture force is not automatically whole-hand grip force. Store model identity and error envelope.', 597, 22, RED)
    c.note(68, 1136, 789, 'Pressure headroom depends on baseline', 'Sensor range: 0–172.4 kPa absolute. Subtract actual relaxed pressure to find available squeeze headroom; retain margin.', height=121)
    c.note(927, 1136, 805, 'Separate zero and calibration', 'Relaxed zero removes the current baseline. It does not validate Newton estimates, orientation response or clinical strength.', height=121)
    c.save()


def make_pinout():
    c = Canvas('13-controller-header-map', '13 / Exact controller header map', 'ESP32-DevKitC V4 / WROOM-32E • top view, antenna at top and micro-USB at bottom', 1540)
    left = ['3V3', 'EN', 'VP', 'VN', 'IO34', 'IO35', 'IO32', 'IO33', 'IO25', 'IO26', 'IO27', 'IO14', 'IO12', 'GND', 'IO13', 'D2', 'D3', 'CMD', '5V']
    right = ['GND', 'IO23', 'IO22', 'TX', 'RX', 'IO21', 'GND', 'IO19', 'IO18', 'IO5', 'IO17', 'IO16', 'IO4', 'IO0', 'IO2', 'IO15', 'D1', 'D0', 'CLK']
    purposes = {'3V3': ('U2 VIN', ORANGE), '5V': ('5V_SYS', RED), 'GND': ('Common GND', GROUND),
                'IO26': ('SW1 zero', PURPLE), 'IO27': ('SW2 pause', PURPLE),
                'IO22': ('U2 SCL', BLUE), 'IO21': ('U2 SDA', TEAL), 'IO18': ('U3 pin 2', GREEN)}
    c.rect(670, 234, 460, 1025, '#263e48', 17, 'none')
    c.rect(743, 253, 314, 82, '#b2c5bf', 7, 'none')
    c.text(900, 305, 'ANTENNA / KEEP CLEAR', 18, INK, '700', 'middle')
    c.photo(758, 461, 284, 482, 'esp32-devkitc-v4-crop.png')
    c.rect(842, 1192, 116, 67, '#b2c5bf', 9, 'none')
    c.text(900, 1310, 'MICRO-USB', 22, INK, '700', 'middle')
    c.text(561, 203, 'J2', 26, INK, '700', 'middle')
    c.text(1239, 203, 'J3', 26, INK, '700', 'middle')
    for i, (a, b) in enumerate(zip(left, right), 1):
        y = 366 + (i - 1) * 44
        for x, label, side in [(670, a, 'right'), (1130, b, 'left')]:
            purpose, color = purposes.get(label, ('Unused in STB-R1', MUTED))
            c.port(x, y, f'{i:02} · {label}', color, side)
            if side == 'right':
                c.text(100, y + 6, purpose, 20, color, '700' if label in purposes else '400')
                c.line([(370, y), (482, y)], color, 3)
            else:
                c.text(1410, y + 6, purpose, 20, color, '700' if label in purposes else '400')
                c.line([(1310, y), (1387, y)], color, 3)
    c.note(70, 1345, 790, 'Use header numbers and board silkscreen', 'A 30-pin clone has different positions. GPIO numbers are not header cavity numbers. Reserve D0–D3 / CMD / CLK for flash.', height=115)
    c.note(935, 1345, 790, 'Single controller power source', 'USB powers wired mode; external 5V header powers portable mode. Disconnect boost output before plugging controller USB.', height=115)
    c.save()


def make_master():
    ns = 'http://www.w3.org/2000/svg'
    ET.register_namespace('', ns)
    height = 440 + ((len(SHEETS) + 2) // 3) * 1500
    master = ET.Element(f'{{{ns}}}svg', {'width': '5660', 'height': str(height), 'viewBox': f'0 0 5660 {height}', 'role': 'img'})
    ET.SubElement(master, f'{{{ns}}}title').text = 'Smart Therapy Ball STB-R1 — complete physical connection and assembly atlas'
    ET.SubElement(master, f'{{{ns}}}desc').text = f'{len(SHEETS)} self-contained SVG detail sheets combined. Reference design only; hardware is not assembled or physically validated.'
    ET.SubElement(master, f'{{{ns}}}rect', {'width': '5660', 'height': str(height), 'fill': CREAM})
    ET.SubElement(master, f'{{{ns}}}rect', {'width': '5660', 'height': '245', 'fill': INK})
    for y, message, size, color in [(97, 'SMART THERAPY BALL / PHYSICAL BUILD ATLAS', 66, 'white'), (173, 'STB-R1 · pneumatic input · pin-by-pin electronics · USB or battery power · assembly · game feedback', 34, '#b6d8cf')]:
        ET.SubElement(master, f'{{{ns}}}text', {'x': '75', 'y': str(y), 'font-family': FONT_FAMILY, 'font-size': str(size), 'fill': color}).text = message
    for i, sheet in enumerate(SHEETS):
        nested = copy.deepcopy(ET.parse(OUT / sheet['file']).getroot())
        nested.set('x', str(60 + (i % 3) * 1860))
        nested.set('y', str(300 + (i // 3) * 1500))
        nested.set('width', '1800')
        nested.set('height', '1450')
        nested.set('preserveAspectRatio', 'xMidYMid meet')
        # Unique accessible IDs avoid collisions between nested sheets.
        for element in nested.iter():
            if element.get('id') in ['title', 'desc']:
                element.set('id', sheet['file'][:-4] + '-' + element.get('id'))
        nested.set('aria-labelledby', sheet['file'][:-4] + '-title ' + sheet['file'][:-4] + '-desc')
        master.append(nested)
    ET.SubElement(master, f'{{{ns}}}text', {'x': '75', 'y': str(height - 52), 'font-family': FONT_FAMILY, 'font-size': '29', 'fill': MUTED}).text = 'See docs/build for the complete bill of materials, connection table, construction steps, source evidence, and physical validation plan.'
    ET.ElementTree(master).write(OUT / '00-master.svg', encoding='utf-8', xml_declaration=True)


def make_gallery():
    all_sheets = [{'file': '00-master.svg', 'title': f'Master atlas — all {len(SHEETS)} sheets', 'width': 5660, 'height': 440 + ((len(SHEETS) + 2) // 3) * 1500}] + SHEETS
    cards = '\n'.join(f'<a class="card" href="svg/{s["file"]}"><img loading="lazy" src="previews/{s["file"][:-4]}.png" alt="{escape(s["title"])}"><div><strong>{escape(s["title"])}</strong><span>Open self-contained SVG · {s["width"]} × {s["height"]}</span></div></a>' for s in all_sheets)
    page = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Smart Therapy Ball — physical build atlas</title><style>
*{{box-sizing:border-box}}body{{margin:0;background:{CREAM};color:{INK};font:16px/1.6 system-ui,sans-serif}}header{{background:{INK};color:white;padding:40px max(5vw,24px)}}main{{max-width:1400px;margin:auto;padding:30px 24px}}h1{{font-size:clamp(28px,4vw,48px);line-height:1.2;margin:0 0 15px}}p{{max-width:1000px}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:24px}}.card{{background:white;border:1px solid #d8e0e3;border-radius:15px;overflow:hidden;color:inherit;text-decoration:none}}.card img{{display:block;width:100%;height:280px;object-fit:contain;background:#edf2ef}}.card div{{padding:18px}}.card span{{display:block;color:{MUTED};font-size:14px}}a{{color:#187f78}}footer{{margin-top:32px;color:{MUTED}}}@media(max-width:400px){{.grid{{grid-template-columns:1fr}}}}
</style></head><body><header><h1>Smart Therapy Ball / Physical build atlas</h1><p>STB-R1 reference design. Detailed component connections, pneumatic ball construction, power alternatives, and complete feedback path.</p></header><main><p>Each drawing is an editable, self-contained SVG with embedded manufacturer photos. Click a preview to inspect it at full resolution. Read the <a href="../docs/build/README.md">build guide</a> for all parts, exact wiring, construction steps, and source evidence. This package documents a proposed prototype; hardware has not been assembled or physically tested.</p><div class="grid">{cards}</div><footer>Component photography: Adafruit and Espressif; attribution is in assets/components/provenance.json. Generic mechanics and wiring are vector illustrations. Newton estimates require assembled-ball calibration.</footer></main></body></html>'''
    (ROOT / 'diagrams/index.html').write_text(page)
    (ROOT / 'diagrams/catalog.json').write_text(json.dumps(all_sheets, indent=2) + '\n')
    (ROOT / 'diagrams/text-bounds.json').write_text(json.dumps(TEXT_BOUNDS, indent=2) + '\n')
    (ROOT / 'diagrams/layout-errors.json').write_text(json.dumps(LAYOUT_ERRORS, indent=2) + '\n')


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for make in [make_wiring, make_ball, make_pneumatic, make_sensor, make_led, make_power, make_pod, make_integration, make_atlas, make_harness, make_exploded, make_calibration, make_pinout]:
        make()
    make_master()
    make_gallery()
    print(f'Generated {len(SHEETS)} detail SVGs, the combined master, and an offline gallery.')


if __name__ == '__main__':
    main()
