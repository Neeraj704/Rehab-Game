#!/usr/bin/env python3
"""Generate Tinkercad-style breadboard circuit diagrams (SVG, PNG, PDF, HTML gallery)
for Smart Therapy Ball (STB-R1), incorporating sister's lab modifications:
  - R2 = 10 kOhm (replacing 100 kOhm)
  - C2 (1000 uF 10V) space reserved on breadboard/cap (arriving by 30th)
"""
from pathlib import Path
from html import escape
import subprocess
import gi
import cairo
from PIL import ImageFont

gi.require_version('Rsvg', '2.0')
from gi.repository import Rsvg

HERE = Path(__file__).resolve().parent
OUT_SVG = HERE / 'diagrams' / 'svg'
OUT_PNG = HERE / 'diagrams' / 'previews'
OUT_SVG.mkdir(parents=True, exist_ok=True)
OUT_PNG.mkdir(parents=True, exist_ok=True)

INK = '#19354c'
MUTED = '#526575'
BG = '#f5f6f8'
LINE = '#cfd8df'
RED = '#d9383a'
DARK = '#263238'
ORANGE = '#e67e22'
BLUE = '#2979ff'
TEAL = '#009688'
GREEN = '#2e9e5b'
PURPLE = '#8e44ad'
AMBER = '#d97706'
FONT_FAMILY = 'Noto Sans, DejaVu Sans, sans-serif'


def find_font(bold=False):
    suffix = 'Bold' if bold else 'Regular'
    for candidate in [
        f'/usr/share/fonts/noto/NotoSans-{suffix}.ttf',
        f'/usr/share/fonts/truetype/dejavu/DejaVuSans{"-Bold" if bold else ""}.ttf',
        f'/usr/share/fonts/TTF/DejaVuSans{"-Bold" if bold else ""}.ttf',
    ]:
        if Path(candidate).is_file():
            return candidate
    return subprocess.run(
        ['fc-match', '-f', '%{file}', 'sans-serif:style=Bold' if bold else 'sans-serif'],
        check=True, capture_output=True, text=True
    ).stdout


FONT_PATH = find_font(False)
BOLD_PATH = find_font(True)


def measure(text, size, bold=False):
    f = ImageFont.truetype(BOLD_PATH if bold else FONT_PATH, int(size))
    return f.getlength(text)


class TinkercadCanvas:
    def __init__(self, slug, title, subtitle, width=2000, height=1420):
        self.slug = slug
        self.title = title
        self.subtitle = subtitle
        self.w = width
        self.h = height
        self.parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
            f'<title>{escape(title)}</title>',
            f'<desc>{escape(subtitle)}</desc>',
            f'<defs>'
            f'<marker id="{slug}-arr" viewBox="0 0 10 10" refX="8" refY="5" markerUnits="userSpaceOnUse" markerWidth="13" markerHeight="13" orient="auto-start-reverse">'
            f'<path d="M0 0L10 5L0 10Z" fill="context-stroke"/></marker>'
            f'</defs>',
        ]
        self.rect(0, 0, width, height, BG, r=0, stroke='none')
        self.rect(0, 0, width, 110, INK, r=0, stroke='none')
        self.text(44, 50, title, 30, '#ffffff', bold=True)
        self.text(44, 86, subtitle, 16.5, '#c7dce0')
        self.text(width - 44, 50, 'STB-R1 · Tinkercad & Lab Reference', 18, '#9fd6cb', bold=True, anchor='end')
        self.text(width - 44, 82, 'R2 = 10 kΩ | C2 (1000 µF 10V) Space Reserved', 15, '#ffd580', anchor='end')

    def add(self, s):
        self.parts.append(s)

    def rect(self, x, y, w, h, fill='#ffffff', r=12, stroke=LINE, sw=2, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ''
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def circle(self, cx, cy, r, fill, stroke='none', sw=1.5, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ''
        self.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def text(self, x, y, val, size=16, color=INK, bold=False, anchor='start'):
        w = '700' if bold else '400'
        self.add(f'<text x="{x}" y="{y}" font-family="{FONT_FAMILY}" font-size="{size}" font-weight="{w}" fill="{color}" text-anchor="{anchor}">{escape(str(val))}</text>')

    def pill(self, cx, cy, val, bg='#ffffff', fg=INK, border=LINE, size=12.5):
        tw = measure(val, size, True)
        pw = tw + 16
        ph = size + 10
        self.rect(cx - pw / 2, cy - ph / 2, pw, ph, bg, r=6, stroke=border, sw=1.5)
        self.text(cx, cy + size * 0.36, val, size, fg, bold=True, anchor='middle')

    def para(self, x, y, val, max_w, size=14.5, color=MUTED, leading=1.38, bold=False):
        words = str(val).split()
        line = ''
        lines = []
        for w in words:
            trial = f'{line} {w}'.strip()
            if measure(trial, size, bold) > max_w and line:
                lines.append(line)
                line = w
            else:
                line = trial
        if line:
            lines.append(line)
        for ln in lines:
            self.text(x, y, ln, size, color, bold=bold)
            y += size * leading
        return y

    def wire(self, pts, color, sw=4.2, dash=None, arrow=False):
        path = 'M ' + ' L '.join(f'{x},{y}' for x, y in pts)
        ex = f' stroke-dasharray="{dash}"' if dash else ''
        if arrow:
            ex += f' marker-end="url(#{self.slug}-arr)"'
        self.add(f'<path d="{path}" fill="none" stroke="#ffffff" stroke-width="{sw + 3}" stroke-linecap="round" stroke-linejoin="round" opacity="0.8"/>')
        self.add(f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"{ex}/>')

    def dot(self, x, y, color, r=5.5):
        self.circle(x, y, r, color, stroke='#ffffff', sw=1.5)

    def resistor(self, x1, y1, x2, y2, label, bands, label_dy=-18, label_dx=0):
        self.wire([(x1, y1), (x2, y2)], '#8c9ba5', sw=3)
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        if abs(x2 - x1) >= abs(y2 - y1):
            bw, bh = 44, 16
            self.rect(mx - bw / 2, my - bh / 2, bw, bh, '#e8d3b5', r=5, stroke='#9c7e54', sw=1.5)
            bx = mx - 14
            for col in bands:
                self.rect(bx, my - bh / 2 + 1, 5, bh - 2, col, r=0, stroke='none')
                bx += 8
        else:
            bw, bh = 16, 44
            self.rect(mx - bw / 2, my - bh / 2, bw, bh, '#e8d3b5', r=5, stroke='#9c7e54', sw=1.5)
            by = my - 14
            for col in bands:
                self.rect(mx - bw / 2 + 1, by, bw - 2, 5, col, r=0, stroke='none')
                by += 8
        if label:
            self.pill(mx + label_dx, my + label_dy, label, bg='#ffffff', fg=INK, border='#cbd5e1', size=12)

    def breadboard(self, x, y, cols=45, pitch=20, label='Breadboard'):
        w = (cols + 2) * pitch
        h = 330
        self.rect(x, y, w, h, '#fbfcfd', r=14, stroke='#b8c4ce', sw=2.5)
        if label:
            self.text(x + 14, y - 10, label, 14.5, MUTED, bold=True)

        top_plus_y = y + 26
        top_minus_y = y + 48
        bot_plus_y = y + h - 48
        bot_minus_y = y + h - 26

        self.add(f'<line x1="{x+24}" y1="{top_plus_y-9}" x2="{x+w-24}" y2="{top_plus_y-9}" stroke="{RED}" stroke-width="2.5"/>')
        self.add(f'<line x1="{x+24}" y1="{top_minus_y+9}" x2="{x+w-24}" y2="{top_minus_y+9}" stroke="{BLUE}" stroke-width="2.5"/>')
        self.add(f'<line x1="{x+24}" y1="{bot_plus_y-9}" x2="{x+w-24}" y2="{bot_plus_y-9}" stroke="{RED}" stroke-width="2.5"/>')
        self.add(f'<line x1="{x+24}" y1="{bot_minus_y+9}" x2="{x+w-24}" y2="{bot_minus_y+9}" stroke="{BLUE}" stroke-width="2.5"/>')

        self.text(x + 11, top_plus_y + 5, '+', 16, RED, bold=True)
        self.text(x + 12, top_minus_y + 5, '-', 18, BLUE, bold=True)
        self.text(x + 11, bot_plus_y + 5, '+', 16, RED, bold=True)
        self.text(x + 12, bot_minus_y + 5, '-', 18, BLUE, bold=True)

        trough_y = y + h / 2 - 10
        self.rect(x + 18, trough_y, w - 36, 20, '#e3e8ec', r=4, stroke='#cbd3da', sw=1)

        row_y = {
            'top+': top_plus_y, 'top-': top_minus_y,
            'a': y + 84, 'b': y + 102, 'c': y + 120, 'd': y + 138, 'e': y + 156,
            'f': y + 194, 'g': y + 212, 'h': y + 230, 'i': y + 248, 'j': y + 266,
            'bot+': bot_plus_y, 'bot-': bot_minus_y,
        }

        for rname in ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'j']:
            self.text(x + 11, row_y[rname] + 4, rname, 11, MUTED, bold=True)

        x0 = x + 32
        for c in range(1, cols + 1):
            cx = x0 + (c - 1) * pitch
            if c == 1 or c % 5 == 0:
                self.text(cx, y + 71, str(c), 10.5, MUTED, anchor='middle')
                self.text(cx, y + h - 62, str(c), 10.5, MUTED, anchor='middle')
            for rname, ry in row_y.items():
                if rname in ('top+', 'top-', 'bot+', 'bot-') and (c % 6 == 0):
                    continue
                self.rect(cx - 3.5, ry - 3.5, 7, 7, '#3b4854', r=1.5, stroke='none')

        def hole(row, col):
            return (x0 + (col - 1) * pitch, row_y[row])

        return hole

    def jewel_widget(self, cx, cy, title='L1 · 7-LED NeoPixel Jewel'):
        self.circle(cx, cy, 60, '#222831', stroke='#11161c', sw=3)
        self.circle(cx, cy, 54, '#222831', stroke='#4b5563', sw=1)
        pts = [(0, 0), (0, -33), (29, -16), (29, 16), (0, 33), (-29, 16), (-29, -16)]
        for dx, dy in pts:
            self.rect(cx + dx - 8.5, cy + dy - 8.5, 17, 17, '#f8fafc', r=3, stroke='#94a3b8', sw=1.5)
            self.circle(cx + dx, cy + dy, 4.5, '#fef08a', stroke='#cbd5e1', sw=1)
        self.text(cx, cy - 72, title, 14.5, INK, bold=True, anchor='middle')
        px = cx - 48
        py = cy + 78
        self.rect(px - 26, py - 16, 150, 34, '#1e293b', r=6, stroke='#475569', sw=1.5)
        pins = {}
        for i, pname in enumerate(['PWR', 'GND', 'IN', 'OUT']):
            hx = px + i * 32
            self.circle(hx, py, 5.5, '#fbbf24', stroke='#92400e', sw=1.5)
            self.text(hx, py - 19, pname, 10.5, INK, bold=True, anchor='middle')
            pins[pname] = (hx, py)
        return pins

    def save(self):
        self.add('</svg>')
        svg_path = OUT_SVG / f'{self.slug}.svg'
        svg_path.write_text('\n'.join(self.parts))
        handle = Rsvg.Handle.new_from_file(str(svg_path))
        png_w = 2000
        png_h = round(png_w * self.h / self.w)
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, png_w, png_h)
        ctx = cairo.Context(surf)
        vp = Rsvg.Rectangle()
        vp.x = vp.y = 0
        vp.width, vp.height = png_w, png_h
        if not handle.render_document(ctx, vp):
            raise RuntimeError(f'Failed to render {svg_path}')
        png_path = OUT_PNG / f'{self.slug}.png'
        surf.write_to_png(str(png_path))
        return svg_path, png_path


# ==============================================================================
# DIAGRAM 1: 100% NATIVE TINKERCAD SIMULATABLE CIRCUIT
# ==============================================================================
def build_sheet_1():
    c = TinkercadCanvas(
        '01-tinkercad-simulatable-arduino-breadboard',
        '01 / Tinkercad Simulatable Circuit (100% Native Tinkercad Parts)',
        'Build and click "Start Simulation" in Autodesk Tinkercad to demo live graded squeeze feedback & Serial telemetry',
        width=2000, height=1440
    )

    # Left: Arduino Uno R3
    ux, uy, uw, uh = 55, 230, 410, 560
    c.rect(ux, uy, uw, uh, '#008184', r=18, stroke='#005c5e', sw=3)
    c.rect(ux + 34, uy - 22, 95, 58, '#cbd5e1', r=4, stroke='#64748b', sw=2)
    c.text(ux + 82, uy + 12, 'USB', 13, DARK, bold=True, anchor='middle')
    c.rect(ux + uw - 105, uy - 16, 75, 48, '#1e293b', r=4, stroke='#0f172a', sw=2)
    c.text(ux + uw / 2, uy + 82, 'ARDUINO UNO R3', 22, '#ffffff', bold=True, anchor='middle')
    c.text(ux + uw / 2, uy + 106, 'Tinkercad Native Controller (5V Logic)', 13.5, '#d1fae5', anchor='middle')
    c.rect(ux + 120, uy + 230, 170, 90, '#1e293b', r=6, stroke='#475569', sw=2)
    c.text(ux + 205, uy + 280, 'ATmega328P', 15, '#e2e8f0', bold=True, anchor='middle')

    uno_bot_pins = [
        ('IOREF', False), ('RESET', False), ('3.3V', False), ('5V', True),
        ('GND', True), ('GND', False), ('VIN', False),
        ('A0', True), ('A1', False), ('A2', False), ('A3', False), ('A4', False), ('A5', False)
    ]
    uno_coords = {}
    px0 = ux + 32
    for i, (pname, used) in enumerate(uno_bot_pins):
        px = px0 + i * 28
        py = uy + uh - 26
        c.rect(px - 8, py - 8, 16, 16, '#111827', r=2, stroke='#94a3b8', sw=1)
        c.circle(px, py, 3.5, '#fbbf24' if used else '#64748b', stroke='none')
        c.text(px, py - 14, pname, 11, '#ffffff' if used else '#99d5d7', bold=used, anchor='middle')
        if pname not in uno_coords:
            uno_coords[pname] = (px, py)

    uno_top_pins = ['13', '12', '11', '10', '9', '8', '7', '6~', '5~', '4', '3~', '2', 'TX1', 'RX0']
    px0_top = ux + 50
    for i, pname in enumerate(uno_top_pins):
        px = px0_top + i * 24
        py = uy + 28
        used = pname in ('6~', '3~', '2')
        c.rect(px - 8, py - 8, 16, 16, '#111827', r=2, stroke='#94a3b8', sw=1)
        c.circle(px, py, 3.5, '#fbbf24' if used else '#64748b', stroke='none')
        c.text(px, py + 24, pname, 11, '#ffffff' if used else '#99d5d7', bold=used, anchor='middle')
        uno_coords[pname] = (px, py)

    # Center: Breadboard (cols 44, pitch 23)
    hole = c.breadboard(540, 325, cols=44, pitch=23, label='830-Point Breadboard (Tinkercad Wiring Grid)')

    # Power rails from Uno 5V & GND
    c.wire([uno_coords['5V'], (uno_coords['5V'][0], 815), (562, 815), hole('bot+', 1)], RED)
    c.wire([uno_coords['GND'], (uno_coords['GND'][0], 835), (585, 835), hole('bot-', 1)], DARK)
    c.wire([hole('bot+', 43), (1582, hole('bot+', 43)[1]), (1582, hole('top+', 43)[1]), hole('top+', 43)], RED, sw=3.5)
    c.wire([hole('bot-', 43), (1600, hole('bot-', 43)[1]), (1600, hole('top-', 43)[1]), hole('top-', 43)], DARK, sw=3.5)

    # Force Sensor placed cleanly at (665, 220), label well below header!
    fsr_x, fsr_y = 665, 228
    c.circle(fsr_x, fsr_y, 34, '#334155', stroke='#0f172a', sw=2.5)
    c.circle(fsr_x, fsr_y, 23, '#475569', stroke='#94a3b8', sw=1.5)
    c.text(fsr_x, fsr_y + 5, 'FSR', 14, '#ffffff', bold=True, anchor='middle')
    c.pill(fsr_x, fsr_y - 52, 'Force Sensor (Squeeze Proxy)', bg='#ffffff', fg=INK, border=LINE, size=13)
    # Leads into col 4 and col 6 row 'a'
    c.wire([(fsr_x - 10, fsr_y + 34), hole('a', 4)], '#64748b', sw=3.5)
    c.wire([(fsr_x + 10, fsr_y + 34), hole('a', 6)], '#64748b', sw=3.5)
    c.wire([hole('b', 4), hole('top+', 4)], RED)
    c.resistor(*hole('c', 6), *hole('c', 11), 'R2: 10 kΩ', ['#7c3f00', '#111827', '#ea580c', '#eab308'], label_dy=-20)
    c.wire([hole('e', 11), hole('bot-', 11)], DARK)
    c.wire([hole('e', 6), (hole('e', 6)[0], 860), (uno_coords['A0'][0], 860), uno_coords['A0']], TEAL)
    c.dot(*hole('c', 6), TEAL)

    # SW1 (Zero, D2) and SW2 (Mode/Pause, D3) — routed cleanly below FSR label at y=282, 266
    for idx, (col_l, col_r, dpin, label) in enumerate([
        (16, 18, '2', 'SW1: Zero (D2)'),
        (23, 25, '3~', 'SW2: Mode (D3)')
    ]):
        lx, ty = hole('e', col_l)
        rx, by = hole('f', col_r)
        c.rect(lx - 8, ty - 6, (rx - lx) + 16, (by - ty) + 12, '#334155', r=6, stroke='#0f172a', sw=2)
        c.circle((lx + rx) / 2, (ty + by) / 2, 13, '#1e293b', stroke='#94a3b8', sw=2)
        c.pill((lx + rx) / 2, ty - 22, label, bg='#f3e8ff', fg=PURPLE, border=PURPLE, size=12)
        y_bus = 285 - idx * 20
        c.wire([hole('a', col_l), (hole('a', col_l)[0], y_bus), (uno_coords[dpin][0], y_bus), uno_coords[dpin]], PURPLE)
        c.wire([hole('j', col_l), hole('bot-', col_l)], DARK)

    # D6 -> R1 (330 Ohm) routed ABOVE everything cleanly at y=145
    c.wire([uno_coords['6~'], (uno_coords['6~'][0], 145), (hole('b', 30)[0], 145), hole('b', 30)], GREEN)
    c.resistor(*hole('c', 30), *hole('c', 35), 'R1: 330 Ω', ['#ea580c', '#ea580c', '#7c3f00', '#eab308'], label_dy=-20)

    # C1 (100 nF ceramic) at col 37
    cx1, cy1 = hole('c', 37)
    c.wire([hole('top+', 37), hole('a', 37)], RED, sw=3)
    c.wire([hole('d', 37), hole('bot-', 37)], DARK, sw=3)
    c.rect(cx1 - 11, cy1 - 12, 22, 24, '#d97706', r=8, stroke='#92400e', sw=1.5)
    c.text(cx1, cy1 + 4, '104', 9.5, '#ffffff', bold=True, anchor='middle')
    c.pill(cx1, cy1 - 28, 'C1: 100nF', bg='#ffffff', fg=INK, border='#cbd5e1', size=11.5)

    # C2 (1000 uF 10V) RESERVED SPACE at cols 40..41
    c2_x = (hole('c', 40)[0] + hole('c', 41)[0]) / 2
    c2_y = hole('c', 40)[1]
    c.rect(c2_x - 38, c2_y - 34, 76, 68, '#fef3c7', r=10, stroke=AMBER, sw=2.5, dash='7 5')
    c.circle(c2_x - 13, c2_y, 6, '#ffffff', stroke=RED, sw=2.5)
    c.circle(c2_x + 13, c2_y, 6, '#ffffff', stroke=DARK, sw=2.5)
    c.text(c2_x - 13, c2_y + 18, '+', 13, RED, bold=True, anchor='middle')
    c.text(c2_x + 13, c2_y + 18, '-', 15, DARK, bold=True, anchor='middle')
    c.wire([(c2_x - 13, c2_y - 6), hole('top+', 40)], RED, sw=2.5, dash='4 3')
    c.wire([(c2_x + 13, c2_y - 6), hole('top-', 41)], DARK, sw=2.5, dash='4 3')
    c.pill(c2_x, hole('top+', 40)[1] - 46, 'C2: 1000 µF 10V (RESERVED)', bg='#fef3c7', fg='#92400e', border=AMBER, size=11.5)

    # NeoPixel Jewel at right (clean approach BELOW header!)
    jpins = c.jewel_widget(1815, 450, title='L1 · NeoPixel Jewel (7 LEDs)')
    c.wire([hole('top+', 43), (1675, hole('top+', 43)[1]), (1675, 595), (jpins['PWR'][0], 595), jpins['PWR']], RED)
    c.wire([hole('bot-', 43), (1655, hole('bot-', 43)[1]), (1655, 615), (jpins['GND'][0], 615), jpins['GND']], DARK)
    c.wire([hole('e', 35), (hole('e', 35)[0], 635), (jpins['IN'][0], 635), jpins['IN']], GREEN)

    # Bottom Panels (wider Panel 1 so table fits with generous padding!)
    py = 920
    c.rect(45, py, 740, 470, '#ffffff', r=14, stroke=LINE, sw=2)
    c.text(70, py + 38, 'Tinkercad Simulation → Real STB-R1 Hardware Mapping', 18.5, INK, bold=True)
    rows = [
        ('Tinkercad Native Part', 'Real Physical STB-R1 Part', 'Why Equivalent?'),
        ('Arduino Uno R3 (5V)', 'ESP32-DevKitC V4 (3.3V)', 'Runs identical state machine & peak logic'),
        ('Force Sensor + 10 kΩ', 'Adafruit MPRLS (I²C 0x18)', 'Both output rising squeeze magnitude'),
        ('Uno 5V D6 → 330 Ω', 'GPIO18 → AHCT125 → 330 Ω', 'Uno is 5V; ESP32 needs 3.3→5V buffer'),
        ('10 kΩ Divider Resistor', 'R2 = 10 kΩ Pull-down (Pin 2)', 'Uses your available 10 kΩ resistor!'),
        ('1000 µF Polarized Cap', 'C2 = 1000 µF 10V (30th)', 'Reserve space on rail until 30th'),
        ('NeoPixel Jewel (7 LEDs)', 'xcluma 7-LED WS2812B Jewel', 'Identical WS2812B 1-wire GRB timing'),
    ]
    ry = py + 76
    for idx, (col1, col2, col3) in enumerate(rows):
        bg_row = '#e6f2f1' if idx == 0 else ('#f8fafc' if idx % 2 else '#ffffff')
        c.rect(66, ry - 22, 698, 46, bg_row, r=5, stroke='#e2e8f0', sw=1)
        c.text(78, ry + 6, col1, 13, INK, bold=(idx == 0))
        c.text(262, ry + 6, col2, 13, INK, bold=(idx == 0))
        c.text(485, ry + 6, col3, 12.5, MUTED if idx else INK, bold=(idx == 0))
        ry += 50

    c.rect(810, py, 580, 470, '#ffffff', r=14, stroke=LINE, sw=2)
    c.text(834, py + 38, 'How to Demo in Tinkercad for Friday', 18.5, INK, bold=True)
    steps = [
        '1. Open tinkercad.com → Circuits → Create New Circuit.',
        '2. Add: Arduino Uno R3, Breadboard, Force Sensor, NeoPixel Jewel, 2 Pushbuttons, 330 Ω & 10 kΩ Resistors, 100 nF Cap.',
        '3. Optionally drop a 1000 µF Polarized Cap in the reserved amber slot for simulation (or keep empty physically until 30th).',
        '4. Open Code → switch "Blocks" to "Text" → paste tinkercad/code/tinkercad_simulation.ino.',
        '5. Click "Start Simulation", open Serial Monitor (115200), click Force Sensor and drag its squeeze slider:',
        '   • Gentle squeeze & release → RED/YELLOW (Too Low)',
        '   • Mid squeeze in gap & release → GREEN (PASS!)',
        '   • Hard oversqueeze & release → passes green briefly, ends RED (Overshoot Miss!)',
    ]
    sy = py + 76
    for st in steps:
        sy = c.para(834, sy, st, 532, size=13.5, color=INK if st[0].isdigit() else TEAL, leading=1.38, bold=st.startswith('   •')) + 7

    c.rect(1415, py, 540, 470, '#fffbeb', r=14, stroke=AMBER, sw=2.5)
    c.text(1440, py + 38, 'Lab Modifications Applied (From Chat)', 18.5, '#92400e', bold=True)
    notes = [
        '• 100 kΩ → 10 kΩ (R2): Safe and effective! On the physical ESP32 circuit, GPIO18 drives only 0.33 mA into 10 kΩ (3.3V / 10kΩ), while holding U3 pin 2 cleanly LOW during reset. In Tinkercad, 10 kΩ also serves as the Force Sensor divider.',
        '• 1000 µF 10V Capacitor (C2) Missing Until 30th: Two holes (+ and -) are explicitly reserved across 5V_SYS and GND right at the LED power feed.',
        '• Safe Bench Testing Before the 30th: Keep LED_BRIGHTNESS capped at 25–40/255 in firmware (~70 mA max) and never connect/disconnect the Jewel while powered.',
    ]
    ny = py + 76
    for nt in notes:
        ny = c.para(1440, ny, nt, 490, size=14, color='#78350f', leading=1.42) + 14

    return c.save()


# ==============================================================================
# DIAGRAM 2: EXACT PHYSICAL ESP32 BREADBOARD WIRING (STB-R1 MODIFIED)
# ==============================================================================
def build_sheet_2():
    c = TinkercadCanvas(
        '02-physical-esp32-breadboard-layout',
        '02 / Physical Breadboard Wiring — Real Hardware (ESP32 + MPRLS + AHCT125 + Jewel)',
        'Exact hole-by-hole physical build layout with R2 = 10 kΩ and C2 (1000 µF 10V) space reserved until the 30th',
        width=2000, height=1480
    )

    # Top Left: ESP32 Straddle Breadboard
    c.rect(45, 138, 930, 485, '#ffffff', r=14, stroke=LINE, sw=2)
    c.text(70, 170, 'U1 · ESP32-DevKitC V4 (38-Pin) Across Twin Breadboard Halves', 18, INK, bold=True)
    c.text(70, 194, 'Tip: DevKitC V4 is 25.4 mm (1.0") wide — straddle two breadboard halves (or use F-M jumpers) to keep tie holes free!', 13, MUTED)

    hole_top = c.breadboard(75, 255, cols=26, pitch=30, label='')

    ex1, ex2 = hole_top('c', 4)[0], hole_top('c', 22)[0]
    ey1, ey2 = hole_top('c', 4)[1], hole_top('h', 4)[1]
    c.rect(ex1 - 18, ey1 - 14, (ex2 - ex1) + 75, (ey2 - ey1) + 28, '#1e293b', r=10, stroke='#0f172a', sw=2.5)
    c.rect(ex1 - 12, ey1 - 8, 90, (ey2 - ey1) + 16, '#334155', r=6, stroke='#64748b', sw=1.5)
    c.text(ex1 + 33, (ey1 + ey2) / 2 + 5, 'ANTENNA', 13, '#cbd5e1', bold=True, anchor='middle')
    c.rect(ex1 + 92, ey1 + 10, 220, (ey2 - ey1) - 20, '#0f172a', r=6, stroke='#475569', sw=1.5)
    c.text(ex1 + 202, (ey1 + ey2) / 2 + 5, 'ESP32-WROOM-32E (38-Pin)', 14.5, '#ffffff', bold=True, anchor='middle')
    c.rect(ex2 + 24, (ey1 + ey2) / 2 - 18, 34, 36, '#cbd5e1', r=4, stroke='#64748b', sw=2)
    c.text(ex2 + 41, (ey1 + ey2) / 2 + 5, 'USB', 11, DARK, bold=True, anchor='middle')

    j2_labels = ['3V3', 'EN', 'VP', 'VN', '34', '35', '32', '33', '25', '26', '27', '14', '12', 'GND', '13', 'D2', 'D3', 'CMD', '5V']
    j3_labels = ['GND', '23', '22', 'TX', 'RX', '21', 'GND', '19', '18', '5', '17', '16', '4', '0', '2', '15', 'D1', 'D0', 'CLK']
    j2_used = {'3V3', '26', '27', 'GND', '5V'}
    j3_used = {'GND', '22', '21', '18'}

    esp_j2, esp_j3 = {}, {}
    for idx in range(19):
        col = 4 + idx
        lbl2, lbl3 = j2_labels[idx], j3_labels[idx]
        p2, p3 = hole_top('c', col), hole_top('h', col)
        c.circle(p2[0], p2[1], 4.5, '#fbbf24' if lbl2 in j2_used else '#64748b', stroke='#111827', sw=1)
        c.circle(p3[0], p3[1], 4.5, '#fbbf24' if lbl3 in j3_used else '#64748b', stroke='#111827', sw=1)
        if lbl2 in j2_used:
            c.text(p2[0], p2[1] - 11, lbl2, 10.5, '#fef08a', bold=True, anchor='middle')
        if lbl3 in j3_used:
            c.text(p3[0], p3[1] + 19, lbl3, 10.5, '#fef08a', bold=True, anchor='middle')
        if lbl2 not in esp_j2:
            esp_j2[lbl2] = col
        if lbl3 not in esp_j3:
            esp_j3[lbl3] = col

    # Top Right: MPRLS + Jewel
    c.rect(1005, 138, 950, 485, '#ffffff', r=14, stroke=LINE, sw=2)
    c.text(1030, 170, 'U2 · Adafruit MPRLS Pressure Sensor (I²C 0x18) + L1 · 7-LED Jewel', 18, INK, bold=True)
    c.text(1030, 194, 'Power U2 VIN from 3.3V ONLY (matches ESP32 I²C logic). L1 Jewel sits in ball neck cap via 3-pin J1 harness.', 13, MUTED)

    mx, my, mw, mh = 1065, 290, 280, 210
    c.rect(mx, my, mw, mh, '#0066cc', r=16, stroke='#004499', sw=3)
    c.text(mx + 140, my + 32, 'MPRLS 0-25 PSI', 15, '#ffffff', bold=True, anchor='middle')
    c.circle(mx + 140, my + 102, 34, '#cbd5e1', stroke='#64748b', sw=3)
    c.circle(mx + 140, my + 102, 16, '#475569', stroke='#1e293b', sw=2)
    # Pneumatic tube exiting to LEFT-UP around label!
    c.wire([(mx + 140, my + 102), (mx + 225, my + 102), (mx + 225, 232), (1450, 232)], PURPLE, sw=7, dash='10 6')
    c.pill(1450, 232, '3/32" Tube → Equal Tee → Ball Bladder', bg='#f3e8ff', fg=PURPLE, border=PURPLE, size=12)

    mprls_pins_order = ['VIN', '3Vo', 'GND', 'SCL', 'SDA', 'RST', 'EOC']
    mprls_used = {'VIN', 'GND', 'SCL', 'SDA'}
    mprls_coords = {}
    for i, pname in enumerate(mprls_pins_order):
        px = mx + 32 + i * 36
        py = my + mh - 24
        c.circle(px, py, 6, '#fbbf24' if pname in mprls_used else '#94a3b8', stroke='#1e293b', sw=1.5)
        c.text(px, py - 14, pname, 11.5, '#ffffff' if pname in mprls_used else '#bfdbfe', bold=(pname in mprls_used), anchor='middle')
        mprls_coords[pname] = (px, py)
    c.text(mx + 140, my + 245, '', 12, MUTED)
    c.pill(mx + 140, my - 24, 'Leave 3Vo, RST, EOC unconnected', bg='#f8fafc', fg=MUTED, border=LINE, size=11.5)

    jpins = c.jewel_widget(1760, 355, title='L1 · 7-LED WS2812B Jewel (Ball Neck)')
    c.pill(1760, 480, 'Leave OUT / DOUT unconnected', bg='#f8fafc', fg=MUTED, border=LINE, size=11.5)

    # Bottom Main Breadboard Card — title kept concise on left so wires at x=948..1600 never cross it!
    c.rect(45, 645, 1910, 515, '#ffffff', r=14, stroke=LINE, sw=2)
    c.text(70, 678, 'Main Pod Breadboard — U3 Buffer, R2 (10 kΩ), C1, Reserved C2, SW1/2 & J1', 18, INK, bold=True)
    c.text(70, 702, 'Top Rails: Red (+) = 5V_SYS, Blue (-) = GND  |  Bottom Rails: Orange (+) = 3V3, Blue (-) = GND', 13, MUTED)

    hole = c.breadboard(145, 755, cols=56, pitch=31, label='')

    # Rail badges cleanly to the LEFT of the breadboard (cols don't intersect!)
    c.rect(55, 768, 82, 46, '#fff1f2', r=6, stroke=RED, sw=1.5)
    c.text(96, 787, '5V_SYS', 11.5, RED, bold=True, anchor='middle')
    c.text(96, 806, 'GND', 11.5, DARK, bold=True, anchor='middle')

    c.rect(55, 1024, 82, 46, '#fff7ed', r=6, stroke=ORANGE, sw=1.5)
    c.text(96, 1043, '3V3', 11.5, ORANGE, bold=True, anchor='middle')
    c.text(96, 1062, 'GND', 11.5, DARK, bold=True, anchor='middle')

    # Bridge Top- and Bot- GND at col 1
    c.wire([hole('top-', 1), hole('bot-', 1)], DARK, sw=4)

    # Wire ESP32 -> Main Breadboard rails (routed cleanly around left edge x=30, 58, 74)
    c.wire([hole_top('a', esp_j2['3V3']), (hole_top('a', esp_j2['3V3'])[0], 228), (24, 228), (24, 1130), (hole('bot+', 3)[0], 1130), hole('bot+', 3)], ORANGE)
    c.wire([hole_top('a', esp_j2['5V']), (hole_top('a', esp_j2['5V'])[0], 630), (62, 630), (62, 734), (hole('top+', 3)[0], 734), hole('top+', 3)], RED)
    c.wire([hole_top('j', esp_j3['GND']), (hole_top('j', esp_j3['GND'])[0], 605), (90, 605), (90, 722), (hole('top-', 2)[0], 722), hole('top-', 2)], DARK)

    # Wire MPRLS -> 3V3, GND, SCL (IO22), SDA (IO21)
    c.wire([mprls_coords['VIN'], (mprls_coords['VIN'][0], 560), (1038, 560), (1038, 1138), (hole('bot+', 6)[0], 1138), hole('bot+', 6)], ORANGE)
    c.wire([mprls_coords['GND'], (mprls_coords['GND'][0], 576), (1018, 576), (1018, 1148), (hole('bot-', 6)[0], 1148), hole('bot-', 6)], DARK)
    c.wire([hole_top('j', esp_j3['22']), (hole_top('j', esp_j3['22'])[0], 575), (985, 575), (985, 520), (mprls_coords['SCL'][0], 520), mprls_coords['SCL']], BLUE)
    c.wire([hole_top('j', esp_j3['21']), (hole_top('j', esp_j3['21'])[0], 592), (998, 592), (998, 536), (mprls_coords['SDA'][0], 536), mprls_coords['SDA']], TEAL)

    # U3: SN74AHCT125N (DIP-14) at cols 16..22
    ic_x1, ic_y1 = hole('e', 16)
    ic_x2, ic_y2 = hole('f', 22)
    c.rect(ic_x1 - 12, ic_y1 - 8, (ic_x2 - ic_x1) + 24, (ic_y2 - ic_y1) + 16, '#1f2937', r=5, stroke='#0f172a', sw=2)
    c.circle(ic_x1 - 12, (ic_y1 + ic_y2) / 2, 7, BG, stroke='#0f172a', sw=1.5)
    c.text((ic_x1 + ic_x2) / 2, (ic_y1 + ic_y2) / 2 + 5, 'U3: SN74AHCT125N', 12.5, '#ffffff', bold=True, anchor='middle')

    top_pins = [(16, '14:VCC'), (17, '13:/4OE'), (18, '12:4A'), (19, '11:NC'), (20, '10:/3OE'), (21, '9:3A'), (22, '8:NC')]
    bot_pins = [(16, '1:/1OE'), (17, '2:1A'), (18, '3:1Y'), (19, '4:/2OE'), (20, '5:2A'), (21, '6:NC'), (22, '7:GND')]
    for idx, (col, lbl) in enumerate(top_pins):
        px, py = hole('e', col)
        c.circle(px, py, 4.5, '#cbd5e1', stroke='#111827', sw=1)
        c.text(px, py - (11 if idx % 2 == 0 else 23), lbl, 9.5, INK, bold=True, anchor='middle')
    for idx, (col, lbl) in enumerate(bot_pins):
        px, py = hole('f', col)
        c.circle(px, py, 4.5, '#cbd5e1', stroke='#111827', sw=1)
        c.text(px, py + (17 if idx % 2 == 0 else 29), lbl, 9.5, INK, bold=True, anchor='middle')

    # U3 Top pins (14..8)
    c.wire([hole('b', 16), hole('top+', 16)], RED, sw=3.5)   # 14 VCC
    c.wire([hole('b', 17), hole('top+', 17)], RED, sw=3.5)   # 13 /4OE
    c.wire([hole('c', 18), hole('top-', 18)], DARK, sw=3.5)  # 12 4A
    c.wire([hole('b', 20), hole('top+', 20)], RED, sw=3.5)   # 10 /3OE
    c.wire([hole('c', 21), hole('top-', 21)], DARK, sw=3.5)  # 9 3A

    # U3 Bottom pins (1..7)
    c.wire([hole('i', 16), hole('bot-', 16)], DARK, sw=3.5)  # 1 /1OE -> GND
    # Pin 2 (1A, col 17) <- ESP32 GPIO18 (routed through gap between breadboards at x=970 -> y=734 -> col 15 -> col 17)
    c.wire([hole_top('j', esp_j3['18']), (hole_top('j', esp_j3['18'])[0], 612), (972, 612), (972, 722), (hole('a', 14)[0], 722), hole('a', 14)], GREEN)
    c.wire([hole('b', 14), hole('b', 14)], GREEN)
    # Bridge col 14 ('d') under/around to pin 2 (col 17 'h')? Better: drop col 14 down to 'h' and R2 from col 10 to 14, then jumper 14->17!
    c.wire([hole('d', 14), (hole('d', 14)[0] - 12, hole('d', 14)[1]), (hole('d', 14)[0] - 12, hole('h', 14)[1]), hole('h', 14)], GREEN, sw=3.5)
    c.wire([hole('g', 14), hole('g', 17)], GREEN, sw=3.5)
    c.resistor(*hole('h', 10), *hole('h', 14), 'R2: 10 kΩ (Updated!)', ['#7c3f00', '#111827', '#ea580c', '#eab308'], label_dy=24)
    c.wire([hole('j', 10), hole('bot-', 10)], DARK, sw=3.5)
    c.dot(*hole('h', 14), GREEN)

    # Pin 3 (1Y, col 18) -> J1.3 (col 33)
    c.wire([hole('i', 18), (hole('i', 18)[0], 1030), (hole('i', 33)[0], 1030), hole('i', 33)], GREEN)
    # Pin 4 (/2OE, col 19) -> 5V via col 24
    c.wire([hole('j', 19), (hole('j', 19)[0], 1012), (hole('j', 24)[0], 1012), hole('a', 24), hole('top+', 24)], RED, sw=3)
    # Pin 5 (2A, col 20) -> GND
    c.wire([hole('i', 20), hole('bot-', 20)], DARK, sw=3.5)
    # Pin 7 (GND, col 22) -> GND
    c.wire([hole('i', 22), hole('bot-', 22)], DARK, sw=3.5)

    # C1 (100 nF ceramic) at col 15
    cx1, cy1 = hole('c', 15)
    c.wire([hole('top+', 15), hole('a', 15)], RED, sw=3)
    c.wire([hole('d', 15), hole('top-', 15)], DARK, sw=3)
    c.rect(cx1 - 10, cy1 - 12, 20, 22, '#d97706', r=7, stroke='#92400e', sw=1.5)
    c.text(cx1, cy1 + 4, '104', 9, '#ffffff', bold=True, anchor='middle')
    c.pill(cx1 - 38, cy1 - 34, 'C1: 100nF', bg='#ffffff', fg=INK, border='#cbd5e1', size=11)

    # C2 Reserved Space at cols 27..28
    c2_x = (hole('c', 27)[0] + hole('c', 28)[0]) / 2
    c2_y = hole('c', 27)[1]
    c.rect(c2_x - 36, c2_y - 34, 72, 68, '#fef3c7', r=10, stroke=AMBER, sw=2.5, dash='7 5')
    c.circle(c2_x - 13, c2_y, 6, '#ffffff', stroke=RED, sw=2.5)
    c.circle(c2_x + 13, c2_y, 6, '#ffffff', stroke=DARK, sw=2.5)
    c.text(c2_x - 13, c2_y + 18, '+', 13, RED, bold=True, anchor='middle')
    c.text(c2_x + 13, c2_y + 18, '-', 15, DARK, bold=True, anchor='middle')
    c.wire([(c2_x - 13, c2_y - 6), hole('top+', 27)], RED, sw=2.5, dash='4 3')
    c.wire([(c2_x + 13, c2_y - 6), hole('top-', 28)], DARK, sw=2.5, dash='4 3')
    c.pill(c2_x, hole('bot-', 27)[1] + 46, 'C2: 1000 µF 10V (RESERVED)', bg='#fef3c7', fg='#92400e', border=AMBER, size=11.5)

    # J1 3-pin Header at cols 31, 32, 33
    jx1, jy1 = hole('e', 31)
    c.rect(jx1 - 12, jy1 - 14, 86, 36, '#f8fafc', r=5, stroke='#475569', sw=2)
    c.pill(jx1 + 31, jy1 + 42, 'J1 (1:5V 2:GND 3:DATA)', bg='#f8fafc', fg=INK, border='#64748b', size=11)
    c.wire([hole('top+', 31), hole('d', 31)], RED, sw=3.5)
    c.wire([hole('top-', 32), hole('d', 32)], DARK, sw=3.5)

    # J1 -> Jewel L1 (approach cleanly from below Jewel header strip!)
    c.wire([hole('e', 31), (hole('e', 31)[0], 735), (1560, 735), (1560, 565), (jpins['PWR'][0], 565), jpins['PWR']], RED)
    c.wire([hole('e', 32), (hole('e', 32)[0], 722), (1576, 722), (1576, 580), (jpins['GND'][0], 580), jpins['GND']], DARK)
    r1_in_x, r1_in_y = jpins['IN'][0] - 85, 598
    c.wire([hole('e', 33), (hole('e', 33)[0], 709), (1592, 709), (1592, r1_in_y), (r1_in_x, r1_in_y)], GREEN)
    c.resistor(r1_in_x, r1_in_y, jpins['IN'][0], r1_in_y, 'R1: 330 Ω (At Jewel)', ['#ea580c', '#ea580c', '#7c3f00', '#eab308'], label_dy=24)
    c.wire([(jpins['IN'][0], r1_in_y), jpins['IN']], GREEN)

    # SW1 (Zero, GPIO26) & SW2 (Pause, GPIO27) on cols 41..43 and 48..50
    for idx, (col_l, col_r, gpio, label) in enumerate([
        (41, 43, '26', 'SW1: Zero (IO26)'),
        (48, 50, '27', 'SW2: Pause (IO27)')
    ]):
        lx, ty = hole('e', col_l)
        rx, by = hole('f', col_r)
        c.rect(lx - 10, ty - 8, (rx - lx) + 20, (by - ty) + 16, '#334155', r=6, stroke='#0f172a', sw=2)
        c.circle((lx + rx) / 2, (ty + by) / 2, 14, '#1e293b', stroke='#94a3b8', sw=2)
        c.pill((lx + rx) / 2, ty - 24, label, bg='#f3e8ff', fg=PURPLE, border=PURPLE, size=12)
        c.wire([hole('j', col_l), hole('bot-', col_l)], DARK, sw=3.5)
        c.wire([hole('a', col_l), (hole('a', col_l)[0], 736 - idx * 14), (948 + idx * 14, 736 - idx * 14), (948 + idx * 14, 214 + idx * 14), (hole_top('a', esp_j2[gpio])[0], 214 + idx * 14), hole_top('a', esp_j2[gpio])], PURPLE)

    # Bottom Summary Strip (3 cards)
    by = 1185
    c.rect(45, by, 615, 255, '#ffffff', r=14, stroke=LINE, sw=2)
    c.text(70, by + 36, 'SN74AHCT125N Unused Gates (Mandatory!)', 17, INK, bold=True)
    c.para(70, by + 68, 'Never leave CMOS/TTL inputs floating! Tie unused /OE pins (4, 10, 13) to +5V_SYS to disable channels 2–4, and tie unused A inputs (5, 9, 12) to GND. Leave outputs (6, 8, 11) unconnected.', 565, size=14, color=MUTED, leading=1.42)
    c.para(70, by + 168, 'Updated R2: 10 kΩ sits between U3 Pin 2 (1A) and GND so the Jewel does not glitch while ESP32 resets.', 565, size=14, color=TEAL, bold=True, leading=1.4)

    c.rect(688, by, 620, 255, '#fffbeb', r=14, stroke=AMBER, sw=2.5)
    c.text(712, by + 36, 'Testing Before the 30th (Without 1000 µF C2)', 17, '#92400e', bold=True)
    c.para(712, by + 68, '1. Leave the C2 space across 5V_SYS and GND open (keep 2 breadboard holes free at the LED header).', 572, size=14, color='#78350f', leading=1.4)
    c.para(712, by + 122, '2. Keep firmware MAX_LED_BRIGHTNESS = 25/255 (~70 mA max). Never plug/unplug J1 while powered.', 572, size=14, color='#78350f', leading=1.4)
    c.para(712, by + 176, '3. When C2 (1000 µF 10V) arrives on the 30th, insert its long (+) leg into 5V_SYS and white-striped (-) leg into GND.', 572, size=14, color='#92400e', bold=True, leading=1.4)

    c.rect(1336, by, 619, 255, '#fef2f2', r=14, stroke=RED, sw=2.5)
    c.text(1360, by + 36, 'Critical Power & Polarity Rules', 17, '#991b1b', bold=True)
    c.para(1360, by + 68, '• USB Bench Mode: Power ESP32 via micro-USB ONLY. Physically disconnect PowerBoost J_PWR before plugging USB into laptop!', 570, size=14, color='#7f1d1d', leading=1.4)
    c.para(1360, by + 132, '• 3.3V vs 5V Separation: MPRLS VIN goes to 3V3 ONLY. Never connect 5V_SYS to ESP32 GPIO or MPRLS.', 570, size=14, color='#7f1d1d', leading=1.4)
    c.para(1360, by + 190, '• Pin Check: Confirm 38-pin DevKitC V4 labels on your physical board before powering on.', 570, size=14, color='#7f1d1d', leading=1.4)

    return c.save()


# ==============================================================================
# DIAGRAM 3: PORTABLE POWER + PHYSICAL BALL & PNEUMATIC ASSEMBLY GUIDE
# ==============================================================================
def build_sheet_3():
    c = TinkercadCanvas(
        '03-portable-power-and-pneumatic-hookup',
        '03 / Physical Assembly Guide: Portable Power + Pneumatic Ball & Pod',
        'Answers "mereko physical banana hai toh voh kaise hoga": exact LiPo/PowerBoost wiring + airtight bladder-to-sensor build',
        width=2000, height=1380
    )

    # LEFT PANEL: Portable Power Wiring
    c.rect(45, 138, 925, 1185, '#ffffff', r=14, stroke=LINE, sw=2)
    c.text(74, 180, 'A. Portable Battery & Boost Wiring (Mode B — Wireless BLE)', 20, INK, bold=True)
    c.text(74, 206, 'Use this ONLY when ESP32 micro-USB is unplugged. Always verify LiPo JST polarity with a multimeter first!', 13.5, MUTED)

    bx, by, bw, bh = 85, 265, 260, 190
    c.rect(bx, by, bw, bh, '#cbd5e1', r=12, stroke='#475569', sw=2.5)
    c.text(bx + bw / 2, by + 68, 'B1 · 3.7V 2500mAh', 18, INK, bold=True, anchor='middle')
    c.text(bx + bw / 2, by + 95, 'Protected 1S LiPo Pack', 14, MUTED, anchor='middle')
    c.text(bx + bw / 2, by + 123, 'JST-PH 2.0mm Plug', 13.5, INK, bold=True, anchor='middle')
    c.rect(bx + 18, by + 140, bw - 36, 32, '#fef2f2', r=6, stroke=RED, sw=1.5)
    c.text(bx + bw / 2, by + 161, 'Check Red (+) / Black (-) w/ Meter!', 12, RED, bold=True, anchor='middle')

    px, py, pw, ph = 475, 255, 445, 235
    c.rect(px, py, pw, ph, '#0055aa', r=14, stroke='#003377', sw=3)
    c.rect(px + 22, py + 22, 54, 42, '#fef3c7', r=5, stroke='#92400e', sw=2)
    c.text(px + 49, py + 48, 'JST', 12, DARK, bold=True, anchor='middle')
    # Place title cleanly to the RIGHT of JST!
    c.text(px + 92, py + 44, 'P1 · Adafruit PowerBoost 1000C', 17.5, '#ffffff', bold=True)
    c.text(px + 92, py + 68, 'Load-Sharing 1A Charger + ~5.2V Boost', 12.5, '#bfdbfe')

    c.rect(px - 16, py + 115, 36, 56, '#cbd5e1', r=4, stroke='#475569', sw=2)
    c.text(px + 38, py + 149, 'CHG IN', 12, '#ffffff', bold=True)

    pb_pins = ['USB', 'Bat', 'Vs', 'EN', 'GND', 'LBO', 'G', '5V']
    pb_used = {'EN', 'GND', '5V'}
    pb_coords = {}
    for i, pname in enumerate(pb_pins):
        hx = px + 46 + i * 50
        hy = py + ph - 24
        c.circle(hx, hy, 6.5, '#fbbf24' if pname in pb_used else '#94a3b8', stroke='#1e293b', sw=1.5)
        c.text(hx, hy - 14, pname, 12, '#ffffff' if pname in pb_used else '#93c5fd', bold=(pname in pb_used), anchor='middle')
        pb_coords[pname] = (hx, hy)

    c.wire([(bx + bw, by + 40), (px + 22, by + 40)], RED, sw=5)
    c.wire([(bx + bw, by + 56), (px + 22, by + 56)], DARK, sw=5)
    c.text(410, by + 28, 'JST-PH', 12.5, INK, bold=True, anchor='middle')

    c.rect(85, 520, 260, 82, '#f1f5f9', r=10, stroke='#64748b', sw=2)
    c.text(215, 552, 'W2 · 5V / 2A USB Charger', 15, INK, bold=True, anchor='middle')
    c.text(215, 576, 'Charges B1 via P1 micro-USB', 12.5, MUTED, anchor='middle')
    c.wire([(345, 560), (415, 560), (415, py + 143), (px - 16, py + 143)], ORANGE, sw=4, arrow=True)

    # SW3 Slide Switch (label BELOW switch so EN/GND wires never cross text!)
    swx, swy = 540, 620
    c.rect(swx - 65, swy - 32, 130, 64, '#334155', r=8, stroke='#0f172a', sw=2)
    c.circle(swx - 30, swy, 6, '#fbbf24', stroke='#000', sw=1)
    c.circle(swx, swy, 6, '#fbbf24', stroke='#000', sw=1)
    c.circle(swx + 30, swy, 6, '#94a3b8', stroke='#000', sw=1)
    c.text(swx, swy + 52, 'SW3 · SPDT Slide Switch', 13.5, INK, bold=True, anchor='middle')
    c.text(swx, swy + 70, 'Closed = Boost OFF | Open = ON', 12, MUTED, anchor='middle')
    c.wire([pb_coords['EN'], (pb_coords['EN'][0], 545), (swx - 30, 545), (swx - 30, swy)], PURPLE)
    c.wire([pb_coords['GND'], (pb_coords['GND'][0], 562), (swx, 562), (swx, swy)], DARK)

    # J_PWR Jumper
    jpx, jpy = 800, 625
    c.rect(jpx - 82, jpy - 44, 164, 88, '#fef2f2', r=10, stroke=RED, sw=2.5)
    c.text(jpx, jpy - 18, 'J_PWR Jumper', 15, RED, bold=True, anchor='middle')
    c.text(jpx, jpy + 6, '1: +5.2V  |  2: GND', 13, INK, bold=True, anchor='middle')
    c.text(jpx, jpy + 28, '(Unplug for USB!)', 12.5, RED, bold=True, anchor='middle')
    c.wire([pb_coords['5V'], (pb_coords['5V'][0], 540), (jpx - 30, 540), (jpx - 30, jpy - 44)], RED, sw=5)
    c.wire([pb_coords['GND'], (pb_coords['GND'][0], 562), (jpx + 30, 562), (jpx + 30, jpy - 44)], DARK, sw=4)

    c.rect(565, 765, 360, 120, '#ecfdf5', r=12, stroke=GREEN, sw=2.5)
    c.text(745, 803, 'To Pod 5V_SYS & GND Rails', 16, INK, bold=True, anchor='middle')
    c.text(745, 831, '• Cavity 1 (+5.2V) → ESP32 5V (J2.19) + U3 + L1', 12.5, DARK, anchor='middle')
    c.text(745, 855, '• Cavity 2 (GND) → Common GND Rail', 12.5, DARK, anchor='middle')
    c.wire([(jpx - 30, jpy + 44), (jpx - 30, 765)], RED, sw=5, arrow=True)
    c.wire([(jpx + 30, jpy + 44), (jpx + 30, 765)], DARK, sw=4.5, arrow=True)

    c.rect(75, 925, 865, 365, '#fff7ed', r=12, stroke=ORANGE, sw=2)
    c.text(100, 963, 'Golden Rules for Safe Physical Operation', 18, '#9a3412', bold=True)
    rules = [
        '1. NEVER combine power inputs: Before plugging a micro-USB cable into ESP32 to upload code or run wired serial, physically UNPLUG J_PWR (do not rely on SW3 alone!).',
        '2. Use ONLY P1 5V pin (not USB, Bat, or Vs) to feed 5V_SYS. Do NOT connect PowerBoost LBO or EN directly to ESP32 GPIO pins (LBO/EN rise above 3.3V!).',
        '3. Keep LiPo battery B1 inside the rigid electronics pod (M7) away from hand squeeze pressure, sharp solder pins, or heat.',
        '4. For Friday Demo: You can run in Mode A (Laptop USB → ESP32) with J_PWR unplugged — simpler, safer, and powers everything cleanly!',
    ]
    ry = 1000
    for rl in rules:
        ry = c.para(100, ry, rl, 815, size=14, color='#7c2d12', leading=1.42) + 12

    # RIGHT PANEL: Physical Ball + Pneumatic Network + External Pod Build
    c.rect(1005, 138, 950, 1185, '#ffffff', r=14, stroke=LINE, sw=2)
    c.text(1034, 180, 'B. How to Build the Physical Ball, Pneumatics & Pod', 20, INK, bold=True)
    c.text(1034, 206, 'Keep rigid electronics OUTSIDE the squeeze zone — only the sealed air bladder + neck light sit at the ball', 13.5, MUTED)

    bcx, bcy = 1215, 450
    c.circle(bcx, bcy, 142, '#a7f3d0', stroke=TEAL, sw=4)
    c.circle(bcx, bcy, 112, '#e0f2fe', stroke=BLUE, sw=3.5)
    c.text(bcx, bcy - 10, 'SEALED AIR', 17, INK, bold=True, anchor='middle')
    c.text(bcx, bcy + 16, 'BLADDER (M2)', 15, BLUE, bold=True, anchor='middle')
    c.text(bcx, bcy + 44, '~62 mm inflated', 13, MUTED, anchor='middle')
    c.text(bcx, bcy - 156, 'M1 · Soft Outer Sleeve (~68 mm OD)', 14, TEAL, bold=True, anchor='middle')

    # Neck Collar + Translucent Light Cap (M6) sitting cleanly ABOVE neck tube (outside squeeze zone!)
    c.rect(bcx + 114, bcy - 92, 58, 72, '#fef08a', r=12, stroke=AMBER, sw=2.5)
    c.rect(bcx + 122, bcy - 78, 18, 44, '#1e293b', r=4, stroke='#0f172a', sw=1.5)
    c.text(bcx + 148, bcy - 52, 'L1', 12, INK, bold=True)
    c.text(bcx + 143, bcy - 104, 'M6 Neck Light Cap', 12.5, AMBER, bold=True, anchor='middle')

    # Pneumatic Tube M3 (purple) straight from bladder neck -> Tee -> MPRLS Port!
    tx, ty = 1580, bcy
    c.wire([(bcx + 112, bcy), (tx - 16, ty)], PURPLE, sw=8)
    c.text(1450, bcy - 16, 'M3 · 3/32" Tube', 13, PURPLE, bold=True, anchor='middle')

    # J1 3-wire LED harness running from L1 cap -> cleanly into M7 J1 LED Header!
    c.wire([(bcx + 143, bcy - 20), (bcx + 143, bcy + 36), (1635, bcy + 36), (1635, 578), (1704, 578)], GREEN, sw=4, arrow=True)
    c.text(1470, bcy + 56, 'J1 · 3-Wire LED Harness', 12.5, GREEN, bold=True, anchor='middle')

    # M4 Equal 3/32" Tee
    c.rect(tx - 16, ty - 16, 32, 32, '#f1f5f9', r=6, stroke=PURPLE, sw=3)
    c.text(tx, ty + 5, 'T', 16, PURPLE, bold=True, anchor='middle')
    c.text(tx, ty + 34, 'M4 Equal Tee', 12.5, PURPLE, bold=True, anchor='middle')

    # Service Branch UP -> Plugged Stub, label placed cleanly ABOVE PLUG so it never overlaps M6 or M7!
    c.wire([(tx, ty - 16), (tx, ty - 110)], PURPLE, sw=7)
    c.rect(tx - 24, ty - 142, 48, 32, '#fee2e2', r=6, stroke=RED, sw=2)
    c.text(tx, ty - 121, 'PLUG', 12, RED, bold=True, anchor='middle')
    c.text(tx, ty - 172, '3cm Stub + Barb Plug / Stopcock', 12.5, RED, bold=True, anchor='middle')
    c.text(tx, ty - 154, '(Closed during play! NO 1-way check valve)', 11.5, MUTED, anchor='middle')

    # Sensor Branch RIGHT -> Pod M7 MPRLS Port
    c.wire([(tx + 16, ty), (1704, ty)], PURPLE, sw=7, arrow=True)

    # Electronics Pod (M7) Box
    c.rect(1682, 315, 245, 365, '#f8fafc', r=14, stroke=INK, sw=2.5)
    c.text(1804, 348, 'M7 · Electronics Pod', 16, INK, bold=True, anchor='middle')
    c.text(1804, 370, '(~130 × 95 × 35 mm)', 12.5, MUTED, anchor='middle')
    c.rect(1704, 412, 200, 56, '#dbeafe', r=8, stroke=BLUE, sw=1.5)
    c.text(1804, 445, 'U2 · MPRLS Port', 13.5, BLUE, bold=True, anchor='middle')
    c.rect(1704, 480, 200, 62, '#e2e8f0', r=8, stroke='#475569', sw=1.5)
    c.text(1804, 508, 'U1 ESP32 + U3 Buffer', 13, INK, bold=True, anchor='middle')
    c.text(1804, 528, '+ SW1/SW2 + Protoboard', 12, MUTED, anchor='middle')
    c.rect(1704, 554, 200, 52, '#dcfce7', r=8, stroke=GREEN, sw=1.5)
    c.text(1804, 585, 'J1 LED Header (3-Pin)', 13, GREEN, bold=True, anchor='middle')
    c.rect(1704, 618, 200, 44, '#fef3c7', r=8, stroke=AMBER, sw=1.5)
    c.text(1804, 645, 'P1 + B1 (Isolated Pocket)', 12.5, '#92400e', bold=True, anchor='middle')

    # Step-by-step Physical Build Sequence Card
    c.rect(1035, 725, 890, 565, '#f8fafc', r=12, stroke=LINE, sw=2)
    c.text(1062, 764, 'Step-by-Step Physical Build Sequence', 18, INK, bold=True)
    psteps = [
        'Step 1 — Bench-Verify Breadboard First: Wire Diagram 02 on your breadboard using USB power ONLY (leave C2 space open, use 10 kΩ R2, keep LED brightness <= 25). Flash ESP32 firmware and verify MPRLS 0x18 pressure readings & Jewel Red/Yellow/Green LEDs in Serial Monitor.',
        'Step 2 — Seal the Pneumatic Core (M2 + M5 + M3 + M4): Fit the airtight bladder neck onto the M5 barb collar with zip-tie/O-ring. Run 15–25 cm of 3/32" silicone tube to the Equal 3/32" Tee. Connect branch 2 to MPRLS 2.5 mm metal port; put a 3 cm tube + plug/stopcock on branch 3 (do NOT use the one-way check valve!).',
        'Step 3 — Test Seal & Baseline: Inflate/equilibrate slightly via the service stub, plug it airtight, squeeze the bladder gently with your hand, and confirm delta_kPa rises smoothly and returns cleanly to 0 on release.',
        'Step 4 — Fit Soft Outer Sleeve (M1) & Neck Light Cap (M6): Slip the soft outer silicone sleeve/ball cover over the bladder. Mount the 7-LED Jewel + 330 Ω R1 (+ 1000 µF C2 once it arrives on the 30th!) inside the translucent neck diffuser cap OUTSIDE the grip area.',
        'Step 5 — Solder to FR4 Protoboard & Enclose in Pod (M7): Transfer breadboard circuit to the 4×6 cm double-sided FR4 board with J1 (3-pin JST-XH), SW1/SW2 edge buttons, and J_PWR (2-pin JST-PH). Keep ESP32 antenna clear and cushion LiPo B1 safely.',
    ]
    psy = 804
    for ps in psteps:
        psy = c.para(1062, psy, ps, 815, size=13.5, color=INK, leading=1.42) + 12

    return c.save()


def main():
    sheets = [build_sheet_1(), build_sheet_2(), build_sheet_3()]
    pdf_path = HERE / 'tinkercad-diagrams.pdf'
    pdf = cairo.PDFSurface(str(pdf_path), 1000, 720)
    for svg_path, _png_path in sheets:
        handle = Rsvg.Handle.new_from_file(str(svg_path))
        dim = handle.get_intrinsic_dimensions()
        vb = dim.out_viewbox
        pw = 1000.0
        ph = pw * vb.height / vb.width
        pdf.set_size(pw, ph)
        ctx = cairo.Context(pdf)
        vp = Rsvg.Rectangle()
        vp.x = vp.y = 0
        vp.width, vp.height = pw, ph
        handle.render_document(ctx, vp)
        ctx.show_page()
    pdf.finish()

    cards = []
    titles = [
        ('01-tinkercad-simulatable-arduino-breadboard', '01 / Tinkercad Simulatable Circuit (Arduino Uno + Force Sensor + Jewel)'),
        ('02-physical-esp32-breadboard-layout', '02 / Physical Breadboard Layout (ESP32 + MPRLS + AHCT125 + 10kΩ R2 + Reserved C2)'),
        ('03-portable-power-and-pneumatic-hookup', '03 / Portable Power + Physical Pneumatic Ball & Pod Assembly'),
    ]
    for slug, title in titles:
        cards.append(
            f'<a class="card" href="diagrams/svg/{slug}.svg">'
            f'<img src="diagrams/previews/{slug}.png" alt="{escape(title)}">'
            f'<div><strong>{escape(title)}</strong><span>Click to open full-size SVG</span></div></a>'
        )
    html = (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<title>STB-R1 Tinkercad & Breadboard Diagrams</title>'
        '<style>body{margin:0;font-family:system-ui,sans-serif;background:#f5f6f8;color:#19354c}'
        'header{background:#19354c;color:#fff;padding:28px 40px}'
        'main{max-width:1400px;margin:auto;padding:28px}'
        '.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(420px,1fr));gap:24px}'
        '.card{background:#fff;border:1px solid #cfd8df;border-radius:14px;overflow:hidden;text-decoration:none;color:inherit}'
        '.card img{width:100%;display:block;background:#fff}'
        '.card div{padding:16px} .card span{display:block;color:#526575;font-size:14px;margin-top:4px}'
        '</style></head><body>'
        '<header><h1>STB-R1 — Tinkercad & Physical Breadboard Circuits</h1>'
        '<p>Includes R2 = 10 kΩ modification, reserved space for 1000 µF 10V capacitor C2 (arriving 30th), and physical assembly guide.</p></header>'
        '<main><div class="grid">' + ''.join(cards) + '</div></main></body></html>'
    )
    (HERE / 'index.html').write_text(html)
    print('Regenerated Tinkercad SVG, PNG, PDF, and HTML gallery successfully.')


if __name__ == '__main__':
    main()
