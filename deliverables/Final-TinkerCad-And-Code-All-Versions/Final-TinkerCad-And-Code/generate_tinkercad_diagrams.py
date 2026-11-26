#!/usr/bin/env python3
"""Generate complete multi-version Tinkercad & physical breadboard diagrams
for Smart Therapy Ball (STB-R1), covering all 5 project configurations:
  01 / V1: Minimal USB Demo (HX710B + ESP32, NO Jewel / NO Battery)
  02 / V2: Full Wired USB (HX710B + ESP32 + AHCT125N + 10k R2 + Jewel, Reserved C2)
  03 / V3: Battery Portable Builds (4xAA + 1N4007 Diode vs Hi-Watt 9V + 7805 Regulator)
  04 / V4a: Tinkercad Native Simulation (Arduino Uno + Force Sensor + NeoPixel Jewel)
  05 / V4b: Tinkercad Native Simulation (Arduino Uno + Force Sensor + 3 Discrete LEDs, No Jewel)
  06 / V5 & Pneumatics: Airtight Ball Hookup (HX710B / MPRLS) + Future MPRLS/PowerBoost Upgrade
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
    f = ImageFont.truetype(BOLD_PATH if bold else FONT_PATH, max(8, round(size)))
    # Add 4% safety factor for SVG/Pango vs Pillow kerning differences
    return f.getlength(text) * 1.05


class TinkercadCanvas:
    def __init__(self, slug, title, subtitle, badge_right='HX710B (0-40 kPa) · All Versions Pack', width=2000, height=1440):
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
        self.text(44, 48, title, 28, '#ffffff', bold=True)
        self.text(44, 84, subtitle, 15.5, '#c7dce0')
        self.text(width - 44, 48, 'STB-R1 · Complete Versioned Build Pack', 17.5, '#9fd6cb', bold=True, anchor='end')
        self.text(width - 44, 80, badge_right, 14.5, '#ffd580', anchor='end')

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
        self.add(f'<path d="{path}" fill="none" stroke="#ffffff" stroke-width="{sw + 3}" stroke-linecap="round" stroke-linejoin="round" opacity="0.82"/>')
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

    def diode(self, x1, y1, x2, y2, label='D1: 1N4007 (-0.7V)', label_dy=-24):
        self.wire([(x1, y1), (x2, y2)], '#8c9ba5', sw=3.5)
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        self.rect(mx - 24, my - 11, 48, 22, '#1f2937', r=4, stroke='#0f172a', sw=1.5)
        # Silver cathode band on RIGHT (arrow/flow toward x2!)
        band_x = mx + 12 if x2 >= x1 else mx - 17
        self.rect(band_x, my - 10, 6, 20, '#e2e8f0', r=1, stroke='none')
        self.text(mx - 10 if x2 >= x1 else mx + 10, my + 4, 'A→K', 9.5, '#94a3b8', bold=True, anchor='middle')
        if label:
            self.pill(mx, my + label_dy, label, bg='#ecfdf5', fg='#166534', border=GREEN, size=11.5)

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

    def esp32_on_breadboard(self, hole, j2_used, j3_used, start_col=4):
        ex1, ex2 = hole('c', start_col)[0], hole('c', start_col + 18)[0]
        ey1, ey2 = hole('c', start_col)[1], hole('h', start_col)[1]
        self.rect(ex1 - 18, ey1 - 14, (ex2 - ex1) + 75, (ey2 - ey1) + 28, '#1e293b', r=10, stroke='#0f172a', sw=2.5)
        self.rect(ex1 - 12, ey1 - 8, 90, (ey2 - ey1) + 16, '#334155', r=6, stroke='#64748b', sw=1.5)
        self.text(ex1 + 33, (ey1 + ey2) / 2 + 5, 'ANTENNA', 13, '#cbd5e1', bold=True, anchor='middle')
        self.rect(ex1 + 92, ey1 + 10, 220, (ey2 - ey1) - 20, '#0f172a', r=6, stroke='#475569', sw=1.5)
        self.text(ex1 + 202, (ey1 + ey2) / 2 + 5, 'ESP32-WROOM-32E (38-Pin)', 14.5, '#ffffff', bold=True, anchor='middle')
        self.rect(ex2 + 24, (ey1 + ey2) / 2 - 18, 34, 36, '#cbd5e1', r=4, stroke='#64748b', sw=2)
        self.text(ex2 + 41, (ey1 + ey2) / 2 + 5, 'USB', 11, DARK, bold=True, anchor='middle')

        j2_labels = ['3V3', 'EN', 'VP', 'VN', '34', '35', '32', '33', '25', '26', '27', '14', '12', 'GND', '13', 'D2', 'D3', 'CMD', '5V']
        j3_labels = ['GND', '23', '22', 'TX', 'RX', '21', 'GND', '19', '18', '5', '17', '16', '4', '0', '2', '15', 'D1', 'D0', 'CLK']

        esp_j2, esp_j3 = {}, {}
        for idx in range(19):
            col = start_col + idx
            lbl2, lbl3 = j2_labels[idx], j3_labels[idx]
            p2, p3 = hole('c', col), hole('h', col)
            self.circle(p2[0], p2[1], 4.5, '#fbbf24' if lbl2 in j2_used else '#64748b', stroke='#111827', sw=1)
            self.circle(p3[0], p3[1], 4.5, '#fbbf24' if lbl3 in j3_used else '#64748b', stroke='#111827', sw=1)
            if lbl2 in j2_used:
                self.text(p2[0], p2[1] - 11, lbl2, 10.5, '#fef08a', bold=True, anchor='middle')
            if lbl3 in j3_used:
                self.text(p3[0], p3[1] + 19, lbl3, 10.5, '#fef08a', bold=True, anchor='middle')
            if lbl2 not in esp_j2:
                esp_j2[lbl2] = col
            if lbl3 not in esp_j3:
                esp_j3[lbl3] = col
        return esp_j2, esp_j3

    def hx710b_widget(self, x, y, title='HX710B · 0-40 kPa Sensor'):
        w, h = 250, 210
        self.rect(x, y, w, h, '#b91c1c', r=14, stroke='#7f1d1d', sw=3)
        self.rect(x + 22, y + 48, 70, 48, '#1e293b', r=4, stroke='#475569', sw=1.5)
        self.text(x + 57, y + 77, 'HX710B', 11.5, '#ffffff', bold=True, anchor='middle')
        # White transducer dome + 2.5mm metal tube port
        self.rect(x + 125, y + 36, 95, 76, '#f8fafc', r=10, stroke='#94a3b8', sw=2)
        self.circle(x + 172, y + 74, 24, '#cbd5e1', stroke='#475569', sw=2.5)
        self.circle(x + 172, y + 74, 11, '#334155', stroke='#0f172a', sw=1.5)
        self.text(x + w / 2, y + 24, title, 14, '#ffffff', bold=True, anchor='middle')
        self.text(x + 172, y + 126, '2.5mm Port', 11, '#fee2e2', bold=True, anchor='middle')

        pins = {}
        pin_names = ['GND', 'OUT', 'SCK', 'VCC']
        for i, pname in enumerate(pin_names):
            px = x + 38 + i * 58
            py = y + h - 24
            self.circle(px, py, 6.5, '#fbbf24', stroke='#111827', sw=1.5)
            self.text(px, py - 14, pname, 11.5, '#ffffff', bold=True, anchor='middle')
            pins[pname] = (px, py)
        return pins, (x + 172, y + 74)

    def jewel_widget(self, cx, cy, title='L1 · 7-LED NeoPixel Jewel'):
        self.circle(cx, cy, 60, '#222831', stroke='#11161c', sw=3)
        self.circle(cx, cy, 54, '#222831', stroke='#4b5563', sw=1)
        pts = [(0, 0), (0, -33), (29, -16), (29, 16), (0, 33), (-29, 16), (-29, -16)]
        for dx, dy in pts:
            self.rect(cx + dx - 8.5, cy + dy - 8.5, 17, 17, '#f8fafc', r=3, stroke='#94a3b8', sw=1.5)
            self.circle(cx + dx, cy + dy, 4.5, '#fef08a', stroke='#cbd5e1', sw=1)
        self.text(cx, cy - 72, title, 14.5, INK, bold=True, anchor='middle')
        px = cx - 48
        py = cy + 84
        self.rect(px - 26, py - 14, 150, 32, '#1e293b', r=6, stroke='#475569', sw=1.5)
        pins = {}
        for i, pname in enumerate(['PWR', 'GND', 'IN', 'OUT']):
            hx = px + i * 32
            self.circle(hx, py, 5.5, '#fbbf24', stroke='#92400e', sw=1.5)
            self.text(hx, py - 21, pname, 10.5, INK, bold=True, anchor='middle')
            pins[pname] = (hx, py)
        return pins

    def led_5mm(self, cx, cy, color, label):
        self.circle(cx, cy, 18, color, stroke=DARK, sw=2)
        self.circle(cx - 5, cy - 5, 5, '#ffffff', stroke='none')
        self.text(cx, cy - 26, label, 12.5, INK, bold=True, anchor='middle')
        return (cx - 7, cy + 18), (cx + 7, cy + 18)  # Anode (+), Cathode (-)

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
# SHEET 1 — V1: MINIMAL USB DEMO (HX710B + ESP32, NO JEWEL, NO BATTERY)
# ==============================================================================
def build_v1_minimal_usb():
    c = TinkercadCanvas(
        '01-V1-minimal-usb-hx710b-no-jewel',
        '01 / Version 1 — Minimal Working USB Prototype (HX710B + ESP32, NO Jewel / NO Battery)',
        'Fastest path for tomorrow\'s demo using ONLY parts in hand tonight: 4 sensor wires + 2 switches + Laptop Game',
        badge_right='Sketch: V1_esp32_hx710b_usb_minimal.ino'
    )

    # Left Card: ESP32 Straddle Breadboard
    c.rect(45, 136, 940, 560, '#ffffff', r=14, stroke=LINE, sw=2)
    c.text(72, 170, 'U1 · ESP32-DevKitC V4 (38-Pin) — Laptop USB Powered', 18.5, INK, bold=True)
    c.text(72, 195, 'Powered solely by Micro-USB data cable from laptop. Built-in GPIO2 LED + Web Serial game show all R/Y/G cues.', 13, MUTED)

    hole = c.breadboard(75, 285, cols=27, pitch=30, label='')
    esp_j2, esp_j3 = c.esp32_on_breadboard(
        hole,
        j2_used={'3V3', '32', '33', '26', '27', 'GND'},
        j3_used={'GND', '2', '25', '23', '19'}
    )

    # Laptop USB Box pointing to ESP32 USB connector
    c.rect(745, 225, 215, 70, '#ecfdf5', r=10, stroke=GREEN, sw=2)
    c.text(852, 255, 'Laptop Micro-USB', 14.5, GREEN, bold=True, anchor='middle')
    c.text(852, 278, 'Data Cable (115200 baud)', 12, DARK, anchor='middle')
    usb_x = hole('e', 22)[0] + 41
    usb_y = (hole('c', 4)[1] + hole('h', 4)[1]) / 2
    c.wire([(usb_x, usb_y), (usb_x, 260), (745, 260)], GREEN, sw=4.5, arrow=True)

    # Rails on ESP32 Breadboard
    c.wire([hole('a', esp_j2['3V3']), (hole('a', esp_j2['3V3'])[0], hole('top+', 4)[1]), hole('top+', 4)], ORANGE)
    c.wire([hole('a', esp_j2['GND']), (hole('a', esp_j2['GND'])[0], hole('top-', 17)[1]), hole('top-', 17)], DARK)
    c.wire([hole('bot+', 26), hole('top+', 26)], ORANGE, sw=3)
    c.pill(125, hole('top+', 1)[1] - 24, '3.3V Rail', bg='#fff7ed', fg=ORANGE, border=ORANGE, size=11)

    # Buttons SW1 & SW2 cleanly placed with zero wire/label collision
    for idx, (bx, gpio, title) in enumerate([
        (260, '26', 'SW1: Zero (IO26 → GND)'),
        (640, '27', 'SW2: Pause/Target (IO27 → GND)')
    ]):
        c.rect(bx - 48, 636, 96, 40, '#334155', r=8, stroke='#0f172a', sw=2)
        c.circle(bx, 656, 10, '#1e293b', stroke='#94a3b8', sw=2)
        c.pill(bx, 614, title, bg='#f3e8ff', fg=PURPLE, border=PURPLE, size=11)
        c.wire([hole('a', esp_j2[gpio]), (hole('a', esp_j2[gpio])[0], 240 + idx * 14), (48 + idx * 12, 240 + idx * 14), (48 + idx * 12, 656), (bx - 48, 656)], PURPLE)
        c.wire([(bx + 48, 656), (bx + 78, 656), (bx + 78, hole('bot-', 20)[1]), hole('bot-', 20)], DARK)

    # Top Right Card: HX710B Module + Air Connection
    c.rect(1015, 136, 940, 560, '#ffffff', r=14, stroke=LINE, sw=2)
    c.text(1042, 170, 'U2 · HX710B (0–40 kPa Gauge Air Pressure Module — ₹150)', 18.5, INK, bold=True)
    c.text(1042, 195, 'Connect VCC to 3.3V ONLY (matches ESP32 GPIO!). Gauge sensor reads ~0 kPa when relaxed.', 13, MUTED)

    hx_pins, hx_port = c.hx710b_widget(1080, 265)
    # Tube out to Sealed Ball Bladder graphic
    c.circle(1720, 345, 92, '#e0f2fe', stroke=BLUE, sw=3.5)
    c.text(1720, 338, 'Sealed Air', 15, INK, bold=True, anchor='middle')
    c.text(1720, 360, 'Bladder Ball', 14, BLUE, bold=True, anchor='middle')
    c.text(1720, 384, '(2.5mm ↔ 3/32")', 12, MUTED, anchor='middle')
    c.wire([hx_port, (1330, 340), (1330, 245), (1560, 245), (1560, 345), (1628, 345)], PURPLE, sw=6.5)
    c.pill(1445, 224, '3/32" Silicone Tube + Tee + Sealed Plug', bg='#f3e8ff', fg=PURPLE, border=PURPLE, size=12)

    # Route the 4 HX710B wires cleanly across gap between cards!
    c.wire([hx_pins['VCC'], (hx_pins['VCC'][0], 505), (996, 505), (996, hole('top+', 27)[1]), hole('top+', 27)], ORANGE, sw=4.5)
    c.wire([hx_pins['GND'], (hx_pins['GND'][0], 525), (1006, 525), (1006, hole('top-', 27)[1]), hole('top-', 27)], DARK, sw=4.5)
    c.wire([hx_pins['OUT'], (hx_pins['OUT'][0], 545), (985, 545), (985, 224), (hole('a', esp_j2['32'])[0], 224), hole('a', esp_j2['32'])], BLUE, sw=4.5)
    c.wire([hx_pins['SCK'], (hx_pins['SCK'][0], 565), (974, 565), (974, 210), (hole('a', esp_j2['33'])[0], 210), hole('a', esp_j2['33'])], TEAL, sw=4.5)

    c.pill(1205, 588, '4 Wires Total: VCC→3V3  |  GND→GND  |  OUT→IO32  |  SCK→IO33', bg='#eff6ff', fg=BLUE, border=BLUE, size=12.5)
    c.pill(1720, 505, 'Laptop Game (game/rehab_game_neeraj.html)', bg='#ecfdf5', fg='#166534', border=GREEN, size=13)
    c.para(1505, 540, 'Plays full Green/Yellow/Red gap game, Web Audio cues, and clinical progress tracking directly from USB Serial!', 410, size=13.5, color=MUTED)

    # Bottom Section: 3 Panels
    py = 724
    # Panel 1: Exact Pin-to-Pin Table
    c.rect(45, py, 630, 680, '#ffffff', r=14, stroke=LINE, sw=2)
    c.text(72, py + 38, 'Exact Wiring Table (V1 Minimal Build)', 18.5, INK, bold=True)
    rows = [
        ('Component Pin', 'Connect To', 'Notes / Purpose'),
        ('HX710B VCC', 'ESP32 3V3 (J2.01)', 'SAFE 3.3V logic for GPIO32!'),
        ('HX710B GND', 'ESP32 GND (J2.14)', 'Common ground reference'),
        ('HX710B OUT', 'ESP32 GPIO32 (J2.07)', '24-bit DOUT (40 Hz rate)'),
        ('HX710B SCK', 'ESP32 GPIO33 (J2.08)', '27-clock bit-bang SCK'),
        ('SW1 (Zero)', 'GPIO26 (J2.10) ↔ GND', 'Zero relaxed gauge offset'),
        ('SW2 (Mode)', 'GPIO27 (J2.11) ↔ GND', 'Pause (tap) / Target (hold)'),
        ('Onboard LED', 'GPIO2 (Built-in Blue)', 'Heartbeat / pass blink'),
        ('USB Port', 'Laptop USB-A/C', '115200 baud JSON to game'),
    ]
    ry = py + 82
    for idx, (a, b, d) in enumerate(rows):
        bg = '#e6f2f1' if idx == 0 else ('#f8fafc' if idx % 2 else '#ffffff')
        c.rect(65, ry - 20, 590, 48, bg, r=6, stroke='#e2e8f0', sw=1)
        c.text(77, ry + 7, a, 12.5, INK, bold=(idx == 0))
        c.text(215, ry + 7, b, 12.5, BLUE if idx else INK, bold=True)
        c.text(410, ry + 7, d, 12, MUTED if idx else INK, bold=(idx == 0))
        ry += 53

    # Panel 2: Optional 3 Discrete 5mm LEDs
    c.rect(700, py, 610, 680, '#ffffff', r=14, stroke=LINE, sw=2)
    c.text(726, py + 38, 'Optional: Have 3 Normal 5mm LEDs Instead of Jewel?', 18, INK, bold=True)
    c.para(726, py + 68, 'If you have plain Red, Yellow, and Green LEDs in your lab kit, flip USE_DISCRETE_RYG_LEDS to 1 in V1 code and wire them below. Otherwise leave them out — the Laptop Game displays everything!', 558, size=13.5, color=MUTED)

    for idx, (lx, col, name, pin) in enumerate([
        (810, RED, 'Red LED (Miss)', 'GPIO25'),
        (1005, AMBER, 'Yellow LED (Near)', 'GPIO23'),
        (1200, GREEN, 'Green LED (Pass)', 'GPIO19'),
    ]):
        a_pt, k_pt = c.led_5mm(lx, py + 235, col, name)
        c.resistor(lx, a_pt[1], lx, py + 340, '220 Ω', [RED, RED, '#7c3f00', '#eab308'], label_dy=-6, label_dx=58)
        c.pill(lx, py + 375, pin, bg='#f1f5f9', fg=INK, border=LINE, size=12)
        c.wire([(k_pt[0], k_pt[1]), (k_pt[0] + 18, k_pt[1]), (k_pt[0] + 18, py + 410), (760, py + 410)], DARK, sw=3)
    c.pill(815, py + 410, 'All 3 Short Legs (-) → GND', bg='#f1f5f9', fg=DARK, border=DARK, size=11.5)

    c.rect(726, py + 448, 558, 206, '#fffbeb', r=10, stroke=AMBER, sw=2)
    c.text(746, py + 478, 'Why We Avoided GPIO12 Here (Important ESP32 Rule)', 14.5, '#92400e', bold=True)
    c.para(746, py + 506, 'GPIO12 is an ESP32 boot-strapping pin (MTDI). Attaching random external LEDs/resistors to GPIO12 can corrupt flash voltage on boot! That is why this design safely assigns GPIO25, GPIO23, and GPIO19.', 518, size=13, color='#78350f')

    # Panel 3: Zero Extra Library Advantage & Viva Ready Box
    c.rect(1335, py, 620, 680, '#ecfdf5', r=14, stroke=GREEN, sw=2.5)
    c.text(1362, py + 38, 'Why V1 Is Bulletproof for Tomorrow Morning', 18.5, '#166534', bold=True)
    bullets = [
        '1. Zero Library Conflicts: V1 bit-bangs the 27-clock HX710B protocol directly in C++ (~25 lines) at full 40 samples/second — no wrong HX711 library needed!',
        '2. Works With ZERO Jewel Parts: Even if Adafruit NeoPixel Jewel, AHCT125N buffer, or 1000 uF capacitor have not arrived or wired yet, the game plays live.',
        '3. Interactive 3-Second Span Calibration: Open Serial Monitor or Game — send "c" and squeeze comfortably once to auto-scale 0–100% effort to your exact bladder tightness!',
        '4. Honest Clinical Units: HX710B measures gauge pressure (0 when relaxed), filtered via 35% EMA, evaluated AFTER release peak so over-squeezing misses the upper barrier!',
        '5. Ready to Upgrade Later: Add Diagram 02 (Jewel) whenever it arrives — HX710B pins (IO32, IO33) never move!',
    ]
    by = py + 74
    for b in bullets:
        by = c.para(1362, by, b, 540, size=13.5, color='#14532d', leading=1.4) + 12

    return c.save()


# ==============================================================================
# SHEET 2 — V2: FULL WIRED USB (HX710B + ESP32 + AHCT125N + 10k R2 + JEWEL)
# ==============================================================================
def build_v2_full_usb():
    c = TinkercadCanvas(
        '02-V2-full-usb-hx710b-with-jewel',
        '02 / Version 2 — Full Wired USB Build (HX710B + ESP32 + AHCT125N + Jewel)',
        'Updated Hardware Checklist (Mode A USB Only): HX710B on IO32/IO33, R2 = 10 kΩ, C2 (1000 µF) reserved until 30th',
        badge_right='Sketch: V2_esp32_hx710b_usb_jewel.ino'
    )

    # Top Left: ESP32 Straddle Breadboard
    c.rect(45, 136, 930, 480, '#ffffff', r=14, stroke=LINE, sw=2)
    c.text(70, 168, 'U1 · ESP32-DevKitC V4 (38-Pin) Straddling Twin Breadboard Halves', 18, INK, bold=True)
    c.text(70, 192, 'Laptop USB powers ESP32 (5V pin & 3V3 output). PowerBoost, LiPo B1, J_PWR, and SW3 are removed in USB mode.', 13, MUTED)

    hole_top = c.breadboard(75, 250, cols=26, pitch=30, label='')
    esp_j2, esp_j3 = c.esp32_on_breadboard(
        hole_top,
        j2_used={'3V3', '32', '33', '26', '27', 'GND', '5V'},
        j3_used={'GND', '18'}
    )

    # Top Right: HX710B + Jewel
    c.rect(1005, 136, 950, 480, '#ffffff', r=14, stroke=LINE, sw=2)
    c.text(1030, 168, 'U2 · HX710B (0–40 kPa) + L1 · 7-LED WS2812B Jewel', 18, INK, bold=True)
    c.text(1030, 192, 'HX710B runs on 3.3V (OUT→IO32, SCK→IO33). Jewel sits in ball neck cap via 3-pin J1 harness.', 13, MUTED)

    hx_pins, hx_port = c.hx710b_widget(1055, 265)
    c.wire([hx_port, (1300, 339), (1300, 224), (1495, 224)], PURPLE, sw=6.5, arrow=True)
    c.pill(1495, 224, '2.5mm Port → 3/32" Tube → Tee → Ball', bg='#f3e8ff', fg=PURPLE, border=PURPLE, size=12)

    jpins = c.jewel_widget(1765, 345, title='L1 · 7-LED WS2812B Jewel (Ball Neck)')
    c.pill(1765, 472, 'Leave OUT unconnected', bg='#f8fafc', fg=MUTED, border=LINE, size=11.5)

    # Main Bottom Breadboard (left gutter x=20..120 keeps card title untouched!)
    c.rect(45, 640, 1910, 515, '#ffffff', r=14, stroke=LINE, sw=2)
    c.text(120, 672, 'Main Pod Breadboard — U3 Buffer, R2 (10 kΩ), C1 (100nF), Reserved C2 (1000 µF), SW1/SW2 & J1', 18, INK, bold=True)
    c.text(120, 696, 'Top Rails: Red (+) = 5V_SYS, Blue (-) = GND   |   Bottom Rails: Orange (+) = 3V3, Blue (-) = GND', 13, MUTED)

    hole = c.breadboard(145, 748, cols=56, pitch=31, label='')
    c.rect(55, 760, 82, 46, '#fff1f2', r=6, stroke=RED, sw=1.5)
    c.text(96, 779, '5V_SYS', 11.5, RED, bold=True, anchor='middle')
    c.text(96, 798, 'GND', 11.5, DARK, bold=True, anchor='middle')
    c.rect(55, 1016, 82, 46, '#fff7ed', r=6, stroke=ORANGE, sw=1.5)
    c.text(96, 1035, '3V3', 11.5, ORANGE, bold=True, anchor='middle')
    c.text(96, 1054, 'GND', 11.5, DARK, bold=True, anchor='middle')
    c.wire([hole('top-', 1), hole('bot-', 1)], DARK, sw=4)

    # Power ESP32 -> Rails routed cleanly inside left wiring gutter x=20, 32, 42
    c.wire([hole_top('a', esp_j2['3V3']), (hole_top('a', esp_j2['3V3'])[0], 224), (20, 224), (20, 1122), (hole('bot+', 3)[0], 1122), hole('bot+', 3)], ORANGE)
    c.wire([hole_top('a', esp_j2['5V']), (hole_top('a', esp_j2['5V'])[0], 624), (32, 624), (32, 728), (hole('top+', 3)[0], 728), hole('top+', 3)], RED)
    c.wire([hole_top('j', esp_j3['GND']), (hole_top('j', esp_j3['GND'])[0], 600), (42, 600), (42, 716), (hole('top-', 2)[0], 716), hole('top-', 2)], DARK)

    # HX710B -> Rails + ESP32 IO32/IO33
    c.wire([hx_pins['VCC'], (hx_pins['VCC'][0], 505), (1026, 505), (1026, 1132), (hole('bot+', 6)[0], 1132), hole('bot+', 6)], ORANGE)
    c.wire([hx_pins['GND'], (hx_pins['GND'][0], 520), (1012, 520), (1012, 1144), (hole('bot-', 6)[0], 1144), hole('bot-', 6)], DARK)
    c.wire([hx_pins['OUT'], (hx_pins['OUT'][0], 542), (985, 542), (985, 222), (hole_top('a', esp_j2['32'])[0], 222), hole_top('a', esp_j2['32'])], BLUE)
    c.wire([hx_pins['SCK'], (hx_pins['SCK'][0], 562), (998, 562), (998, 206), (hole_top('a', esp_j2['33'])[0], 206), hole_top('a', esp_j2['33'])], TEAL)

    # U3: SN74AHCT125N (cols 16..22)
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

    c.wire([hole('b', 16), hole('top+', 16)], RED, sw=3.5)
    c.wire([hole('b', 17), hole('top+', 17)], RED, sw=3.5)
    c.wire([hole('c', 18), hole('top-', 18)], DARK, sw=3.5)
    c.wire([hole('b', 20), hole('top+', 20)], RED, sw=3.5)
    c.wire([hole('c', 21), hole('top-', 21)], DARK, sw=3.5)
    c.wire([hole('i', 16), hole('bot-', 16)], DARK, sw=3.5)

    # GPIO18 -> U3.2 (1A) + 10k R2
    c.wire([hole_top('j', esp_j3['18']), (hole_top('j', esp_j3['18'])[0], 612), (968, 612), (968, 720), (hole('a', 14)[0], 720), hole('a', 14)], GREEN)
    c.wire([hole('d', 14), (hole('d', 14)[0] - 12, hole('d', 14)[1]), (hole('d', 14)[0] - 12, hole('h', 14)[1]), hole('h', 14)], GREEN, sw=3.5)
    c.wire([hole('g', 14), hole('g', 17)], GREEN, sw=3.5)
    c.resistor(*hole('h', 10), *hole('h', 14), 'R2: 10 kΩ (Pull-down)', ['#7c3f00', '#111827', '#ea580c', '#eab308'], label_dy=24)
    c.wire([hole('j', 10), hole('bot-', 10)], DARK, sw=3.5)
    c.dot(*hole('h', 14), GREEN)

    c.wire([hole('i', 18), (hole('i', 18)[0], 1024), (hole('i', 33)[0], 1024), hole('i', 33)], GREEN)
    c.wire([hole('j', 19), (hole('j', 19)[0], 1006), (hole('j', 24)[0], 1006), hole('a', 24), hole('top+', 24)], RED, sw=3)
    c.wire([hole('i', 20), hole('bot-', 20)], DARK, sw=3.5)
    c.wire([hole('i', 22), hole('bot-', 22)], DARK, sw=3.5)

    # C1 (100nF) at col 15
    cx1, cy1 = hole('c', 15)
    c.wire([hole('top+', 15), hole('a', 15)], RED, sw=3)
    c.wire([hole('d', 15), hole('top-', 15)], DARK, sw=3)
    c.rect(cx1 - 10, cy1 - 12, 20, 22, '#d97706', r=7, stroke='#92400e', sw=1.5)
    c.text(cx1, cy1 + 4, '104', 9, '#ffffff', bold=True, anchor='middle')
    c.pill(cx1 - 38, cy1 - 34, 'C1: 100nF', bg='#ffffff', fg=INK, border='#cbd5e1', size=11)

    # C2 Reserved Space (cols 27..28)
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

    # J1 3-pin Header -> Jewel
    jx1, jy1 = hole('e', 31)
    c.rect(jx1 - 12, jy1 - 14, 86, 36, '#f8fafc', r=5, stroke='#475569', sw=2)
    c.pill(jx1 + 31, jy1 + 42, 'J1 (1:5V 2:GND 3:DATA)', bg='#f8fafc', fg=INK, border='#64748b', size=11)
    c.wire([hole('top+', 31), hole('d', 31)], RED, sw=3.5)
    c.wire([hole('top-', 32), hole('d', 32)], DARK, sw=3.5)
    c.wire([hole('e', 31), (hole('e', 31)[0], 732), (1560, 732), (1560, 560), (jpins['PWR'][0], 560), jpins['PWR']], RED)
    c.wire([hole('e', 32), (hole('e', 32)[0], 719), (1576, 719), (1576, 575), (jpins['GND'][0], 575), jpins['GND']], DARK)
    r1_in_x, r1_in_y = jpins['IN'][0] - 85, 594
    c.wire([hole('e', 33), (hole('e', 33)[0], 706), (1592, 706), (1592, r1_in_y), (r1_in_x, r1_in_y)], GREEN)
    c.resistor(r1_in_x, r1_in_y, jpins['IN'][0], r1_in_y, 'R1: 330 Ω', ['#ea580c', '#ea580c', '#7c3f00', '#eab308'], label_dy=24)
    c.wire([(jpins['IN'][0], r1_in_y), jpins['IN']], GREEN)

    # SW1 & SW2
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
        c.wire([hole('a', col_l), (hole('a', col_l)[0], 732 - idx * 14), (948 + idx * 14, 732 - idx * 14), (948 + idx * 14, 210 + idx * 14), (hole_top('a', esp_j2[gpio])[0], 210 + idx * 14), hole_top('a', esp_j2[gpio])], PURPLE)

    # Bottom 3 Cards
    by = 1178
    c.rect(45, by, 620, 235, '#ffffff', r=14, stroke=LINE, sw=2)
    c.text(70, by + 35, 'Sheet Updates: MPRLS → HX710B (Mode A USB)', 17, INK, bold=True)
    c.para(70, by + 66, '• Sensor Wires: VCC→3V3, GND→GND, OUT→IO32 (J2.07), SCK→IO33 (J2.08). I2C pins IO21/22 are free.', 550, size=13.5, color=MUTED)
    c.para(70, by + 124, '• Gauge Calibration: HX710B reads gauge pressure (~0 when relaxed), so atmospheric baseline headroom notes do not apply.', 550, size=13.5, color=TEAL, bold=True)
    c.para(70, by + 178, '• USB Mode Only: No PowerBoost 1000C, no LiPo B1, no J_PWR, and no SW3!', 550, size=13.5, color=MUTED)

    c.rect(690, by, 620, 235, '#ecfdf5', r=14, stroke=GREEN, sw=2.5)
    c.text(715, by + 35, 'Q: "If I Leave the Jewel Unplugged at J1 Tomorrow?"', 17, '#166534', bold=True)
    c.para(715, by + 66, 'YES — it still works safely! Because WS2812B data is 1-way output (ESP32 never waits for a reply from Jewel), leaving J1 open does NOT crash HX710B or the USB game.', 550, size=13.5, color='#14532d')
    c.para(715, by + 150, 'Just make sure R2 (10 kΩ) pulls U3 Pin 2 LOW and U3 unused /OE pins (4, 10, 13) are tied to 5V_SYS so U3 never oscillates!', 550, size=13.5, color='#166534', bold=True)

    c.rect(1335, by, 620, 235, '#fffbeb', r=14, stroke=AMBER, sw=2.5)
    c.text(1360, by + 35, 'Before 30th (Reserved C2 = 1000 µF 10V)', 17, '#92400e', bold=True)
    c.para(1360, by + 66, '1. Keep 2 adjacent holes open across 5V_SYS (+) & GND (-) until C2 arrives on 30th.', 550, size=13.5, color='#78350f')
    c.para(1360, by + 118, '2. Keep V2 firmware MAX_LED_BRIGHTNESS = 25/255 (~70 mA max) so USB 5V stays rock solid without brownouts.', 550, size=13.5, color='#78350f')
    c.para(1360, by + 172, '3. Never plug/unplug J1 Jewel while USB power is connected!', 550, size=13.5, color=RED, bold=True)

    return c.save()


# ==============================================================================
# SHEET 3 — V3: BATTERY PORTABLE OPTIONS (4xAA HOLDER vs HI-WATT 9V PHOTO)
# ==============================================================================
def build_v3_battery():
    c = TinkercadCanvas(
        '03-V3-battery-hx710b-4xAA-vs-9V',
        '03 / Version 3 — Battery Portable Builds (4×AA Pack vs Hi-Watt 9V Comparison)',
        'Answering "dono mein se jonsa better hai voh use krlo": Exact safe wiring for both batteries in your photo',
        badge_right='Sketch: V3_esp32_hx710b_battery_ble.ino (BLE + Standalone)'
    )

    # LEFT PANEL: RECOMMENDED 4xAA Pack + 1N4007 Diode
    c.rect(45, 136, 940, 825, '#ffffff', r=14, stroke=GREEN, sw=3)
    c.pill(210, 168, 'RECOMMENDED CHOICE FROM PHOTO', bg='#dcfce7', fg='#166534', border=GREEN, size=12)
    c.text(72, 210, 'Option A: 4×AA Battery Holder + 1N4007 Diode + SW3', 20, INK, bold=True)
    c.para(72, 236, 'Why 4×AA wins easily: AA Alkaline cells deliver ~2000+ mAh with low internal resistance (handles ESP32 BLE/Wi-Fi spikes + LEDs for hours), and sit close enough to 5V that ONE simple silicon diode makes the voltage safe!', 855, size=13.5, color=MUTED)

    # 4xAA Holder drawing (compact left-aligned)
    bx, by, bw, bh = 72, 320, 210, 200
    c.rect(bx, by, bw, bh, '#1e293b', r=12, stroke='#0f172a', sw=2.5)
    for i in range(4):
        sx = bx + 14 + i * 47
        c.rect(sx, by + 20, 40, 158, '#334155', r=6, stroke='#64748b', sw=1.5)
        if i < 2:
            c.rect(sx + 4, by + 26, 32, 146, '#b91c1c' if i == 0 else '#111827', r=4, stroke='#eab308', sw=1)
            c.text(sx + 20, by + 105, 'AA 1.5V', 9.5, '#ffffff', bold=True, anchor='middle')
        else:
            c.text(sx + 20, by + 98, 'Add', 9.5, '#94a3b8', anchor='middle')
            c.text(sx + 20, by + 114, 'AA #3/4', 9, '#94a3b8', anchor='middle')
    c.text(bx + bw / 2, by + 224, '4×AA Holder (4 × 1.5V = 6.0V)', 13.5, INK, bold=True, anchor='middle')
    c.text(bx + bw / 2, by + 244, '(Or 4×AA NiMH Rechargeable = 4.8V!)', 11.5, TEAL, bold=True, anchor='middle')

    # SW3 Switch (spaced right)
    swx, swy = 365, 360
    c.rect(swx - 36, swy - 22, 72, 44, '#334155', r=8, stroke='#0f172a', sw=2)
    c.circle(swx - 16, swy, 5.5, '#fbbf24', stroke='#000')
    c.circle(swx + 16, swy, 5.5, '#fbbf24', stroke='#000')
    c.text(swx, swy - 34, 'SW3 Power Switch', 12, INK, bold=True, anchor='middle')

    # Wire Battery + -> SW3 -> 1N4007 -> J_PWR
    c.wire([(bx + bw, by + 40), (swx - 16, by + 40)], RED, sw=4.5)
    c.diode(swx + 16, swy, 705, swy, label='D1: 1N4007 (~6.0V → ~5.3V)', label_dy=-30)

    # Clear NiMH note positioned nicely BELOW diode without colliding with J_PWR!
    c.pill(535, 424, 'If using 4×NiMH (4.8V) or 3×AA (4.5V), skip diode!', bg='#f8fafc', fg=MUTED, border=LINE, size=11)

    # J_PWR Safety Jumper (shifted clean right)
    jpx, jpy = 865, 415
    c.rect(jpx - 72, jpy - 46, 144, 92, '#fef2f2', r=10, stroke=RED, sw=2.5)
    c.text(jpx, jpy - 18, 'J_PWR Jumper', 14, RED, bold=True, anchor='middle')
    c.text(jpx, jpy + 6, '1: 5V_SYS | 2: GND', 11.5, INK, bold=True, anchor='middle')
    c.text(jpx, jpy + 28, 'UNPLUG FOR USB!', 11, RED, bold=True, anchor='middle')
    c.wire([(705, swy), (835, swy), (835, jpy - 46)], RED, sw=4.5)
    c.wire([(bx + bw, by + 160), (895, by + 160), (895, jpy + 46)], DARK, sw=4.5)

    # Filter cap & Load box
    c.rect(105, 625, 825, 295, '#f8fafc', r=12, stroke=LINE, sw=2)
    c.text(130, 660, 'Loads Fed Safely by Battery Mode (Works WITH or WITHOUT Jewel!)', 16, INK, bold=True)
    c.wire([(835, jpy + 46), (835, 594), (330, 594), (330, 625)], RED, sw=4.5, arrow=True)
    c.wire([(895, jpy + 46), (895, 608), (360, 608), (360, 625)], DARK, sw=4, arrow=True)

    loads = [
        ('ESP32 5V Pin (J2.19)', 'Onboard 3.3V regulator drops ~5.3V cleanly to 3.3V for MCU & BLE'),
        ('HX710B Sensor (IO32/33)', 'Powered from ESP32 3V3 pin (1.5 mA load — stays ultra steady)'),
        ('Optional 7-LED Jewel', 'If fitted: runs off 5V_SYS via AHCT125N + 330 Ω; if absent: flip HAS_NEOPIXEL_JEWEL to 0!'),
        ('Wireless BLE Mode (V3)', 'Broadcasts live pressure over Bluetooth Low Energy to Chrome Laptop Game without USB wires!'),
    ]
    ly = 695
    for title_l, desc_l in loads:
        c.text(135, ly, '• ' + title_l + ': ', 13.5, INK, bold=True)
        c.text(335, ly, desc_l, 13, MUTED)
        ly += 34
    c.rect(130, 835, 775, 64, '#fef2f2', r=8, stroke=RED, sw=2)
    c.text(150, 862, 'GOLDEN SAFETY RULE: Never connect 4×AA J_PWR and Laptop Micro-USB at the same time!', 14, '#991b1b', bold=True)
    c.text(150, 884, 'Always unplug J_PWR and turn SW3 OFF before connecting Micro-USB to flash code or charge your laptop link.', 13, '#7f1d1d')

    # TOP RIGHT PANEL: Hi-Watt 9V (Why Dangerous Directly + Mandatory Regulator)
    c.rect(1015, 136, 940, 470, '#fef2f2', r=14, stroke=RED, sw=2.5)
    c.pill(1170, 168, 'USE ONLY WITH 5V REGULATOR', bg='#fee2e2', fg='#991b1b', border=RED, size=12)
    c.text(1042, 210, 'Option B: Hi-Watt 9V (6F22 Carbon-Zinc) Battery', 20, '#991b1b', bold=True)
    c.para(1042, 236, 'DANGER if wired directly: 9V into ESP32 5V pin overheats the regulator, and 9V into a NeoPixel Jewel / AHCT125N INSTANTLY BURNS THEM (5.5V max!). If you MUST use the 9V battery, add an LM7805 or 5V Buck Module first:', 850, size=13.5, color='#7f1d1d', bold=True)

    # 9V Battery graphic
    c.rect(1055, 325, 160, 110, '#1e3a8a', r=10, stroke='#0f172a', sw=2.5)
    c.rect(1055, 325, 160, 32, '#eab308', r=4, stroke='none')
    c.text(1135, 347, 'HI-WATT 9V', 14, DARK, bold=True, anchor='middle')
    c.text(1135, 395, '6F22 Zinc-Carbon', 12, '#ffffff', anchor='middle')
    c.text(1135, 418, '~350 mAh Max', 11.5, '#bfdbfe', anchor='middle')

    # LM7805 / Buck Box
    c.rect(1380, 325, 210, 110, '#1f2937', r=10, stroke='#0f172a', sw=2)
    c.text(1485, 362, 'LM7805 / 5V Buck', 15, '#ffffff', bold=True, anchor='middle')
    c.text(1485, 386, 'Pin1:IN  Pin2:GND', 12, '#cbd5e1', anchor='middle')
    c.text(1485, 408, 'Pin3: REGULATED 5.0V', 12, '#86efac', bold=True, anchor='middle')

    c.wire([(1215, 355), (1380, 355)], RED, sw=4.5, arrow=True)
    c.wire([(1215, 415), (1315, 415), (1315, 470), (1485, 470), (1485, 435)], DARK, sw=4)
    c.text(1295, 344, '+9V (w/ 0.33µF cap)', 11, RED, bold=True, anchor='middle')
    c.wire([(1590, 365), (1735, 365)], GREEN, sw=4.5, arrow=True)
    c.text(1660, 352, '+5.0V Out', 12, GREEN, bold=True, anchor='middle')
    c.rect(1735, 330, 185, 95, '#ffffff', r=10, stroke=GREEN, sw=2)
    c.text(1827, 368, 'To J_PWR / 5V_SYS', 13.5, INK, bold=True, anchor='middle')
    c.text(1827, 392, '(Needs 0.1µF out cap)', 12, MUTED, anchor='middle')

    c.para(1042, 495, 'Reality Check for Viva / Tomorrow: Carbon-zinc 9V cells drop below 6.5V in ~15–25 mins when driving an ESP32 (plus LM7805 wastes 45% as heat!). Use Option A (4×AA + diode) for demos, or Laptop USB!', 885, size=13.5, color='#991b1b')

    # BOTTOM RIGHT PANEL: Comparison Table
    c.rect(1015, 628, 940, 333, '#ffffff', r=14, stroke=LINE, sw=2)
    c.text(1042, 666, 'Quick Decision Matrix — Which Power Source Should We Use?', 18, INK, bold=True)
    trows = [
        ('Power Source', 'Voltage / Wiring Needed', 'Battery Life & Safety Verdict'),
        ('Laptop USB (Mode A)', '0 extra parts — just Micro-USB cable', 'BEST for Khan Sir demo & Web Serial Game'),
        ('4×AA + 1N4007 Diode', '6.0V → ~5.3V into 5V_SYS (via J_PWR)', 'BEST Battery Option (~6–10 hrs, steady 3.3V)'),
        ('4×AA NiMH / 3×AA Alk.', '4.5V–4.8V directly into 5V_SYS', 'GOOD — no diode needed, zero voltage stress'),
        ('Hi-Watt 9V (6F22)', 'MUST use LM7805 / 5V Buck (never direct!)', 'POOR — dies in ~20 min under ESP32 current'),
        ('PowerBoost + LiPo (V5)', '5.2V load-sharing boost + JST LiPo', 'Future final portable version (skipped for now)'),
    ]
    ty = 702
    for idx, (col1, col2, col3) in enumerate(trows):
        bg = '#e6f2f1' if idx == 0 else ('#f8fafc' if idx % 2 else '#ffffff')
        c.rect(1038, ty - 18, 894, 40, bg, r=5, stroke='#e2e8f0', sw=1)
        c.text(1050, ty + 6, col1, 12.5, INK, bold=True if idx <= 2 else False)
        c.text(1275, ty + 6, col2, 12, MUTED if idx else INK, bold=(idx == 0))
        c.text(1585, ty + 6, col3, 12, GREEN if idx in (1, 2) else (RED if idx == 4 else INK), bold=(idx == 0 or idx == 4))
        ty += 42

    # FULL WIDTH BOTTOM STRIP: Wireless BLE + Standalone Instructions
    c.rect(45, 985, 1910, 420, '#f8fafc', r=14, stroke=LINE, sw=2)
    c.text(72, 1025, 'How Version 3 Code (V3_esp32_hx710b_battery_ble.ino) Runs on Battery Without Laptop Wires', 19, INK, bold=True)
    steps = [
        '1. Check HAS_NEOPIXEL_JEWEL at Line 31: Leave it = 1 if your 7-LED Jewel + AHCT125N are wired; change it to 0 if running Battery Mode WITHOUT the Jewel (onboard GPIO2 LED blinks Pass/Ready/Fault patterns automatically).',
        '2. Power Up Cleanly: Verify battery polarity (+ Red, - Black) with a multimeter first. Close SW3, verify 5V_SYS reads ~4.8V–5.3V BEFORE plugging ESP32, then insert J_PWR jumper.',
        '3. Connect Wirelessly to the Game (Optional): Open game/rehab_game_neeraj.html in Chrome/Edge → click "Sensor Connection" → "Connect Wirelessly via BLE" → pick "STB-R1 TherapyBall". Pressure streams live at 40 Hz with zero USB cord!',
        '4. Completely Laptop-Free Standalone Mode: Even with no phone/laptop connected, the HX710B + ESP32 runs the state machine standalone on battery and flashes Green / Yellow / Red on the Jewel (or GPIO2 LED). Press SW2 long (>0.8s) to cycle Easy/Medium/Firm gap!',
    ]
    sy = 1068
    for st in steps:
        sy = c.para(72, sy, st, 1850, size=14.5, color=INK, leading=1.42) + 14

    return c.save()


# ==============================================================================
# SHEET 4 — V4a: TINKERCAD SIMULATION (WITH JEWEL)
# ==============================================================================
def build_v4a_tinkercad_jewel():
    c = TinkercadCanvas(
        '04-V4a-tinkercad-sim-with-jewel',
        '04 / Version 4a — Tinkercad Native Simulation (With NeoPixel Jewel)',
        '100% Native tinkercad.com parts: simulates HX710B gauge squeeze response via Force Sensor + NeoPixel Jewel',
        badge_right='Sketch: V4a_tinkercad_sim_jewel.ino'
    )

    # Arduino Uno R3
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

    hole = c.breadboard(540, 360, cols=44, pitch=23, label='830-Point Breadboard (Tinkercad Wiring Grid)')
    c.wire([uno_coords['5V'], (uno_coords['5V'][0], 815), (562, 815), hole('bot+', 1)], RED)
    c.wire([uno_coords['GND'], (uno_coords['GND'][0], 835), (585, 835), hole('bot-', 1)], DARK)
    c.wire([hole('bot+', 43), (1582, hole('bot+', 43)[1]), (1582, hole('top+', 43)[1]), hole('top+', 43)], RED, sw=3.5)
    c.wire([hole('bot-', 43), (1600, hole('bot-', 43)[1]), (1600, hole('top-', 43)[1]), hole('top-', 43)], DARK, sw=3.5)

    fsr_x, fsr_y = 665, 250
    c.circle(fsr_x, fsr_y, 34, '#334155', stroke='#0f172a', sw=2.5)
    c.circle(fsr_x, fsr_y, 23, '#475569', stroke='#94a3b8', sw=1.5)
    c.text(fsr_x, fsr_y + 5, 'FSR', 14, '#ffffff', bold=True, anchor='middle')
    c.pill(fsr_x, fsr_y - 50, 'Force Sensor (HX710B Proxy)', bg='#ffffff', fg=INK, border=LINE, size=12)
    c.wire([(fsr_x - 10, fsr_y + 34), hole('a', 4)], '#64748b', sw=3.5)
    c.wire([(fsr_x + 10, fsr_y + 34), hole('a', 6)], '#64748b', sw=3.5)
    c.wire([hole('b', 4), hole('top+', 4)], RED)
    c.resistor(*hole('c', 6), *hole('c', 11), 'R2: 10 kΩ', ['#7c3f00', '#111827', '#ea580c', '#eab308'], label_dy=-20)
    c.wire([hole('e', 11), hole('bot-', 11)], DARK)
    c.wire([hole('e', 6), (hole('e', 6)[0], 860), (uno_coords['A0'][0], 860), uno_coords['A0']], TEAL)
    c.dot(*hole('c', 6), TEAL)

    for idx, (col_l, col_r, dpin, label) in enumerate([
        (16, 18, '2', 'SW1: Zero (D2)'),
        (23, 25, '3~', 'SW2: Target (D3)')
    ]):
        lx, ty = hole('e', col_l)
        rx, by = hole('f', col_r)
        c.rect(lx - 8, ty - 6, (rx - lx) + 16, (by - ty) + 12, '#334155', r=6, stroke='#0f172a', sw=2)
        c.circle((lx + rx) / 2, (ty + by) / 2, 13, '#1e293b', stroke='#94a3b8', sw=2)
        c.pill((lx + rx) / 2, ty - 22, label, bg='#f3e8ff', fg=PURPLE, border=PURPLE, size=12)
        y_bus = 285 - idx * 20
        c.wire([hole('a', col_l), (hole('a', col_l)[0], y_bus), (uno_coords[dpin][0], y_bus), uno_coords[dpin]], PURPLE)
        c.wire([hole('j', col_l), hole('bot-', col_l)], DARK)

    c.wire([uno_coords['6~'], (uno_coords['6~'][0], 145), (hole('b', 30)[0], 145), hole('b', 30)], GREEN)
    c.resistor(*hole('c', 30), *hole('c', 35), 'R1: 330 Ω', ['#ea580c', '#ea580c', '#7c3f00', '#eab308'], label_dy=-20)

    cx1, cy1 = hole('c', 37)
    c.wire([hole('top+', 37), hole('a', 37)], RED, sw=3)
    c.wire([hole('d', 37), hole('bot-', 37)], DARK, sw=3)
    c.rect(cx1 - 11, cy1 - 12, 22, 24, '#d97706', r=8, stroke='#92400e', sw=1.5)
    c.text(cx1, cy1 + 4, '104', 9.5, '#ffffff', bold=True, anchor='middle')
    c.pill(cx1, cy1 - 28, 'C1: 100nF', bg='#ffffff', fg=INK, border='#cbd5e1', size=11.5)

    c2_x = (hole('c', 40)[0] + hole('c', 41)[0]) / 2
    c2_y = hole('c', 40)[1]
    c.rect(c2_x - 38, c2_y - 34, 76, 68, '#fef3c7', r=10, stroke=AMBER, sw=2.5, dash='7 5')
    c.circle(c2_x - 13, c2_y, 6, '#ffffff', stroke=RED, sw=2.5)
    c.circle(c2_x + 13, c2_y, 6, '#ffffff', stroke=DARK, sw=2.5)
    c.text(c2_x - 13, c2_y + 18, '+', 13, RED, bold=True, anchor='middle')
    c.text(c2_x + 13, c2_y + 18, '-', 15, DARK, bold=True, anchor='middle')
    c.wire([(c2_x - 13, c2_y - 6), hole('top+', 40)], RED, sw=2.5, dash='4 3')
    c.wire([(c2_x + 13, c2_y - 6), hole('top-', 41)], DARK, sw=2.5, dash='4 3')
    c.pill(c2_x, hole('top+', 40)[1] - 46, 'C2: 1000 µF 10V', bg='#fef3c7', fg='#92400e', border=AMBER, size=11.5)

    jpins = c.jewel_widget(1815, 450, title='L1 · NeoPixel Jewel (7 LEDs)')
    c.wire([hole('top+', 43), (1675, hole('top+', 43)[1]), (1675, 595), (jpins['PWR'][0], 595), jpins['PWR']], RED)
    c.wire([hole('bot-', 43), (1655, hole('bot-', 43)[1]), (1655, 615), (jpins['GND'][0], 615), jpins['GND']], DARK)
    c.wire([hole('e', 35), (hole('e', 35)[0], 635), (jpins['IN'][0], 635), jpins['IN']], GREEN)

    py = 920
    c.rect(45, py, 760, 470, '#ffffff', r=14, stroke=LINE, sw=2)
    c.text(70, py + 38, 'Tinkercad Simulation → Real HX710B Physical Mapping', 18.5, INK, bold=True)
    rows = [
        ('Tinkercad Native Part', 'Physical V2 (HX710B Build)', 'Why Equivalent?'),
        ('Arduino Uno R3 (5V)', 'ESP32-DevKitC V4 (3.3V)', 'Identical state machine & filtered peak'),
        ('Force Sensor + 10 kΩ', 'HX710B (IO32 OUT, IO33 SCK)', 'Both output rising gauge squeeze magnitude'),
        ('Uno 5V D6 → 330 Ω', 'GPIO18 → AHCT125 → 330 Ω', 'ESP32 needs 3.3→5V buffer; Uno is already 5V'),
        ('10 kΩ Pull-down', 'R2 = 10 kΩ Pull-down (Pin 2)', 'Matches your available 10 kΩ resistor!'),
        ('1000 µF Polarized Cap', 'C2 = 1000 µF 10V (30th)', 'Simulate now; reserve space until 30th'),
        ('NeoPixel Jewel (7 LEDs)', '7-LED WS2812B Jewel', 'Identical WS2812B 1-wire protocol'),
    ]
    ry = py + 76
    for idx, (col1, col2, col3) in enumerate(rows):
        bg_row = '#e6f2f1' if idx == 0 else ('#f8fafc' if idx % 2 else '#ffffff')
        c.rect(66, ry - 22, 718, 46, bg_row, r=5, stroke='#e2e8f0', sw=1)
        c.text(78, ry + 6, col1, 13, INK, bold=(idx == 0))
        c.text(262, ry + 6, col2, 13, INK, bold=(idx == 0))
        c.text(495, ry + 6, col3, 12.5, MUTED if idx else INK, bold=(idx == 0))
        ry += 50

    c.rect(830, py, 560, 470, '#ffffff', r=14, stroke=LINE, sw=2)
    c.text(854, py + 38, 'How to Run Live in Tinkercad', 18.5, INK, bold=True)
    steps = [
        '1. Open tinkercad.com → Circuits → Create New Circuit.',
        '2. Drop Uno, Breadboard, Force Sensor, NeoPixel Jewel, 2 Buttons, 330 Ω, 10 kΩ, 100 nF.',
        '3. Code → switch Blocks to Text → paste V4a_tinkercad_sim_jewel.ino.',
        '4. Click "Start Simulation" → Serial Monitor → slide Force Sensor:',
        '   • Gentle squeeze & release → RED/YELLOW (Too Low)',
        '   • Mid squeeze in gap & release → GREEN (PASS!)',
        '   • Hard oversqueeze & release → passes green briefly, ends RED (Overshoot Miss!)',
    ]
    sy = py + 76
    for st in steps:
        sy = c.para(854, sy, st, 512, size=13.5, color=INK if st[0].isdigit() else TEAL, leading=1.4) + 10

    c.rect(1415, py, 540, 470, '#fffbeb', r=14, stroke=AMBER, sw=2.5)
    c.text(1440, py + 38, 'Honest Note for Viva Explanation', 18.5, '#92400e', bold=True)
    c.para(1440, py + 78, 'Tinkercad Circuits does NOT include HX710B, MPRLS, or ESP32 in its built-in simulator parts library.', 490, size=14.5, color='#78350f', bold=True)
    c.para(1440, py + 150, 'So Diagram 04/05 simulate our graded-squeeze algorithm live using native Tinkercad parts, while Diagrams 01, 02, and 03 give the exact breadboard layout for our physical ESP32 + HX710B circuit!', 490, size=14.5, color='#78350f')
    c.para(1440, py + 290, 'Need a Tinkercad version WITHOUT the NeoPixel Jewel too? See Diagram 05 (3 discrete Red/Yellow/Green 5mm LEDs)!', 490, size=14.5, color=BLUE, bold=True)
    return c.save()


# ==============================================================================
# SHEET 5 — V4b: TINKERCAD SIMULATION (NO JEWEL — 3 DISCRETE LEDs + OPTIONAL BATT)
# ==============================================================================
def build_v4b_tinkercad_no_jewel():
    c = TinkercadCanvas(
        '05-V4b-tinkercad-sim-no-jewel-3leds',
        '05 / Version 4b — Tinkercad No-Jewel Simulation (Uno + Force Sensor + 3 Discrete LEDs)',
        'Zero external libraries! Uses 3 plain Red/Yellow/Green 5mm LEDs (or Serial Monitor alone) — matches V1 No-Jewel approach',
        badge_right='Sketch: V4b_tinkercad_sim_no_jewel.ino'
    )

    ux, uy, uw, uh = 55, 230, 410, 560
    c.rect(ux, uy, uw, uh, '#008184', r=18, stroke='#005c5e', sw=3)
    c.rect(ux + 34, uy - 22, 95, 58, '#cbd5e1', r=4, stroke='#64748b', sw=2)
    c.text(ux + 82, uy + 12, 'USB', 13, DARK, bold=True, anchor='middle')
    c.text(ux + uw / 2, uy + 82, 'ARDUINO UNO R3', 22, '#ffffff', bold=True, anchor='middle')
    c.text(ux + uw / 2, uy + 106, 'No NeoPixel Library Required', 13.5, '#d1fae5', anchor='middle')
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

    uno_top_pins = ['13', '12', '11~', '10~', '9~', '8', '7', '6~', '5~', '4', '3~', '2', 'TX1', 'RX0']
    px0_top = ux + 50
    for i, pname in enumerate(uno_top_pins):
        px = px0_top + i * 24
        py = uy + 28
        used = pname in ('11~', '10~', '9~', '3~', '2')
        c.rect(px - 8, py - 8, 16, 16, '#111827', r=2, stroke='#94a3b8', sw=1)
        c.circle(px, py, 3.5, '#fbbf24' if used else '#64748b', stroke='none')
        c.text(px, py + 24, pname, 11, '#ffffff' if used else '#99d5d7', bold=used, anchor='middle')
        uno_coords[pname] = (px, py)

    hole = c.breadboard(540, 370, cols=48, pitch=27, label='830-Point Breadboard — No Jewel Needed (Only 3 Ordinary 5mm LEDs!)')
    c.wire([uno_coords['5V'], (uno_coords['5V'][0], 815), (562, 815), hole('bot+', 1)], RED)
    c.wire([uno_coords['GND'], (uno_coords['GND'][0], 835), (585, 835), hole('bot-', 1)], DARK)

    # FSR placed clearly below top wiring buses
    fsr_x, fsr_y = 675, 278
    c.circle(fsr_x, fsr_y, 32, '#334155', stroke='#0f172a', sw=2.5)
    c.circle(fsr_x, fsr_y, 21, '#475569', stroke='#94a3b8', sw=1.5)
    c.text(fsr_x, fsr_y + 5, 'FSR', 13.5, '#ffffff', bold=True, anchor='middle')
    c.pill(fsr_x, fsr_y - 46, 'Force Sensor (HX710B Proxy)', bg='#ffffff', fg=INK, border=LINE, size=11.5)
    c.wire([(fsr_x - 10, fsr_y + 32), hole('a', 4)], '#64748b', sw=3.5)
    c.wire([(fsr_x + 10, fsr_y + 32), hole('a', 6)], '#64748b', sw=3.5)
    c.wire([hole('b', 4), hole('top+', 4)], RED)
    c.resistor(*hole('c', 6), *hole('c', 11), 'R2: 10 kΩ', ['#7c3f00', '#111827', '#ea580c', '#eab308'], label_dy=-20)
    c.wire([hole('e', 11), hole('bot-', 11)], DARK)
    c.wire([hole('e', 6), (hole('e', 6)[0], 860), (uno_coords['A0'][0], 860), uno_coords['A0']], TEAL)
    c.dot(*hole('c', 6), TEAL)

    # Buttons SW1 & SW2
    for idx, (col_l, col_r, dpin, label) in enumerate([
        (16, 18, '2', 'SW1: Zero (D2)'),
        (22, 24, '3~', 'SW2: Target (D3~)')
    ]):
        lx, ty = hole('e', col_l)
        rx, by = hole('f', col_r)
        c.rect(lx - 8, ty - 6, (rx - lx) + 16, (by - ty) + 12, '#334155', r=6, stroke='#0f172a', sw=2)
        c.circle((lx + rx) / 2, (ty + by) / 2, 13, '#1e293b', stroke='#94a3b8', sw=2)
        c.pill((lx + rx) / 2, ty - 24, label, bg='#f3e8ff', fg=PURPLE, border=PURPLE, size=12)
        y_bus = 292 - idx * 20
        c.wire([hole('a', col_l), (hole('a', col_l)[0], y_bus), (uno_coords[dpin][0], y_bus), uno_coords[dpin]], PURPLE)
        c.wire([hole('j', col_l), hole('bot-', col_l)], DARK)

    # 3 Discrete LEDs on cols 30, 36, 42
    leds = [
        (30, '9~',  RED,   'Red LED (D9)',    155),
        (36, '10~', AMBER, 'Yellow LED (D10)', 175),
        (42, '11~', GREEN, 'Green LED (D11)', 195),
    ]
    for col, dpin, col_hex, lname, y_bus in leds:
        c.wire([uno_coords[dpin], (uno_coords[dpin][0], y_bus), (hole('a', col)[0], y_bus), hole('a', col)], col_hex)
        c.resistor(*hole('b', col), *hole('b', col + 3), '220 Ω', [RED, RED, '#7c3f00', '#eab308'], label_dy=-20)
        cx_led = (hole('c', col + 3)[0] + hole('c', col + 4)[0]) / 2
        cy_led = hole('d', col)[1] + 24
        c.circle(cx_led, cy_led, 17, col_hex, stroke=DARK, sw=2)
        c.circle(cx_led - 5, cy_led - 5, 4.5, '#ffffff')
        c.pill(cx_led, cy_led + 34, lname, bg='#ffffff', fg=INK, border=col_hex, size=11)
        c.wire([(cx_led - 6, cy_led + 17), hole('e', col + 3)], col_hex, sw=3)
        c.wire([(cx_led + 6, cy_led + 17), hole('e', col + 4)], DARK, sw=3)
        c.wire([hole('i', col + 4), hole('bot-', col + 4)], DARK, sw=3)

    # Bottom Panels
    py = 925
    c.rect(45, py, 940, 470, '#ffffff', r=14, stroke=LINE, sw=2)
    c.text(72, py + 40, 'Why Include a No-Jewel Tinkercad Circuit (V4b)?', 18.5, INK, bold=True)
    c.para(72, py + 78, 'Since you removed the RGB NeoPixel Jewel for tomorrow\'s prototype ("Remove RGB jewel abhi kr liye hai nhi mere pass abhi"), showing this clean 3-LED circuit in Tinkercad (or running V1 directly over Laptop USB!) proves the system does NOT depend on any single RGB module:', 885, size=14.5, color=INK)
    bullets = [
        '• Red LED (D9) lights for Far Miss OR Overshoot -> clear upper/lower error indication.',
        '• Yellow LED (D10) lights for Near Miss -> signals patient is almost inside the gap.',
        '• Green LED (D11) lights ONLY when filtered squeeze peak lands inside [L, U] after release!',
        '• If you don\'t even wire the 3 LEDs physically on your ESP32 (Version 1), the Laptop Web Serial game displays the exact same colors + animated obstacle + audio!',
    ]
    by = py + 185
    for b in bullets:
        by = c.para(72, by, b, 885, size=14, color=MUTED, leading=1.42) + 10

    c.rect(1015, py, 940, 470, '#f0fdf4', r=14, stroke=GREEN, sw=2.5)
    c.text(1042, py + 40, 'Tinkercad Optional Battery Simulation Note', 18.5, '#166534', bold=True)
    c.para(1042, py + 78, 'Want to show the Battery Version inside Tinkercad too?', 885, size=15, color=INK, bold=True)
    c.para(1042, py + 114, '1. Drag Tinkercad\'s "Battery 1.5V" (set Count = 4 AA = 6V) + a "Slideswitch" into Diagram 04 or 05.', 885, size=14, color='#14532d')
    c.para(1042, py + 158, '2. Wire Red (+) through the Switch + Diode (or Arduino barrel/VIN pin — Uno VIN accepts 7–12V!) and Black (-) to Uno GND, while keeping USB unplugged.', 885, size=14, color='#14532d')
    c.para(1042, py + 225, '3. Remember the Difference on Real ESP32 (Diagram 03): ESP32 + 4×AA uses a 1N4007 Diode into 5V pin (~5.3V), whereas Hi-Watt 9V needs an LM7805 5V regulator so it never fries the chip!', 885, size=14, color=RED, bold=True)

    return c.save()


# ==============================================================================
# SHEET 6 — V5 & PNEUMATICS: PHYSICAL BALL ASSEMBLY + FUTURE MPRLS/POWERBOOST
# ==============================================================================
def build_v5_pneumatics():
    c = TinkercadCanvas(
        '06-V5-future-mprls-powerboost-and-pneumatics',
        '06 / Physical Pneumatic Ball Assembly (HX710B & MPRLS) + Future MPRLS/PowerBoost Path',
        'Identical airtight 3/32" pneumatic hookup fits BOTH HX710B (Rs 150 now) and MPRLS (future upgrade)',
        badge_right='Pneumatic Build Guide + Sketch: V5_esp32_mprls_future.ino'
    )

    # LEFT PANEL: Physical Pneumatic Ball + Pod Assembly (Works for V1, V2, V3, V5!)
    c.rect(45, 136, 950, 1265, '#ffffff', r=14, stroke=LINE, sw=2)
    c.text(74, 178, 'A. Physical Ball, 3/32" Tubing & External Pod (Same for HX710B & MPRLS!)', 19, INK, bold=True)
    c.text(74, 204, 'Both HX710B and Adafruit MPRLS have a 2.5 mm pressure port — zero mechanical rework when upgrading!', 13.5, MUTED)

    bcx, bcy = 250, 445
    c.circle(bcx, bcy, 136, '#a7f3d0', stroke=TEAL, sw=4)
    c.circle(bcx, bcy, 108, '#e0f2fe', stroke=BLUE, sw=3.5)
    c.text(bcx, bcy - 10, 'SEALED AIR', 16.5, INK, bold=True, anchor='middle')
    c.text(bcx, bcy + 16, 'BLADDER (M2)', 14.5, BLUE, bold=True, anchor='middle')
    c.text(bcx, bcy + 42, '~62 mm inflated', 12.5, MUTED, anchor='middle')
    c.text(bcx, bcy - 150, 'M1 · Soft Outer Sleeve (~68 mm OD)', 13.5, TEAL, bold=True, anchor='middle')

    # Neck Light Cap (Optional — only when Jewel L1 is used!)
    c.rect(bcx + 110, bcy - 92, 60, 70, '#fef08a', r=12, stroke=AMBER, sw=2.5, dash='6 4')
    c.text(bcx + 140, bcy - 54, 'L1 (Opt.)', 11.5, INK, bold=True, anchor='middle')
    c.text(bcx + 140, bcy - 104, 'M6 Cap (Skip if V1)', 11.5, AMBER, bold=True, anchor='middle')

    tx, ty = 605, bcy
    c.wire([(bcx + 108, bcy), (tx - 16, ty)], PURPLE, sw=8)
    c.text(475, bcy - 16, 'M3 · 3/32" Tube', 12.5, PURPLE, bold=True, anchor='middle')
    c.wire([(bcx + 140, bcy - 22), (bcx + 140, bcy + 62), (655, bcy + 62), (655, 575), (725, 575)], GREEN, sw=3.5, dash='5 4', arrow=True)
    c.text(480, bcy + 82, 'J1 Harness (Only if Jewel wired)', 11.5, GREEN, bold=True, anchor='middle')

    c.rect(tx - 16, ty - 16, 32, 32, '#f1f5f9', r=6, stroke=PURPLE, sw=3)
    c.text(tx, ty + 5, 'T', 16, PURPLE, bold=True, anchor='middle')
    c.text(tx, ty + 34, 'M4 Equal Tee', 12, PURPLE, bold=True, anchor='middle')

    c.wire([(tx, ty - 16), (tx, ty - 108)], PURPLE, sw=7)
    c.rect(tx - 24, ty - 140, 48, 32, '#fee2e2', r=6, stroke=RED, sw=2)
    c.text(tx, ty - 119, 'PLUG', 12, RED, bold=True, anchor='middle')
    c.text(tx, ty - 170, '3cm Stub + Plug / Stopcock', 12, RED, bold=True, anchor='middle')
    c.text(tx, ty - 152, '(Closed during play! NO 1-way valve)', 11, MUTED, anchor='middle')
    c.wire([(tx + 16, ty), (725, ty)], PURPLE, sw=7, arrow=True)

    c.rect(708, 315, 255, 360, '#f8fafc', r=14, stroke=INK, sw=2.5)
    c.text(835, 348, 'M7 · Electronics Pod', 15.5, INK, bold=True, anchor='middle')
    c.text(835, 368, '(Smaller pod in USB mode!)', 12, MUTED, anchor='middle')
    c.rect(726, 405, 218, 56, '#fee2e2', r=8, stroke=RED, sw=1.5)
    c.text(835, 430, 'HX710B Port (or MPRLS)', 13, '#991b1b', bold=True, anchor='middle')
    c.text(835, 450, '2.5mm Stainless Nozzle', 11.5, MUTED, anchor='middle')
    c.rect(726, 474, 218, 60, '#e2e8f0', r=8, stroke='#475569', sw=1.5)
    c.text(835, 500, 'ESP32 (38-pin) + SW1/2', 12.5, INK, bold=True, anchor='middle')
    c.text(835, 520, '+ Optional U3 Buffer', 11.5, MUTED, anchor='middle')
    c.rect(726, 548, 218, 50, '#dcfce7', r=8, stroke=GREEN, sw=1.5)
    c.text(835, 578, 'Optional J1 LED Header', 12.5, GREEN, bold=True, anchor='middle')
    c.rect(726, 610, 218, 48, '#fef3c7', r=8, stroke=AMBER, sw=1.5)
    c.text(835, 639, 'USB Cord OR 4×AA Pack', 12.5, '#92400e', bold=True, anchor='middle')

    c.rect(74, 710, 890, 660, '#f8fafc', r=12, stroke=LINE, sw=2)
    c.text(100, 748, 'Step-by-Step Physical Ball & Sealing Instructions', 18, INK, bold=True)
    psteps = [
        '1. Seal the Bladder (M2 + M5): Slip the airtight bladder mouth onto a 3/32" barbed collar/adaptor and lock tightly with a zip-tie or silicone band so ZERO air leaks when squeezed hard.',
        '2. Connect Tee & HX710B (M3 + M4): Run 15–25 cm of 3/32" ID silicone tubing into the Equal Tee. Connect the second arm firmly onto the HX710B 2.5 mm metal nozzle (add a tiny zip-tie if loose).',
        '3. Seal the Service Port: Push a 3 cm tubing stub onto the third tee arm with a solid barbed plug or closed Luer stopcock. Adjust slight neutral puff of air while open, then seal airtight before pressing SW1 (Zero).',
        '4. Leak Check in Serial Monitor: Squeeze the ball steadily and HOLD for 3 seconds. Effort % should stay flat without dropping! If it drops rapidly, check the bladder zip-tie and HX710B nozzle seal.',
        '5. Outer Sleeve & Pod: Wrap bladder inside soft outer grip ball M1. Keep ESP32 + HX710B safely outside the hand in M7 pod.',
    ]
    py_s = 790
    for ps in psteps:
        py_s = c.para(100, py_s, ps, 835, size=14, color=INK, leading=1.42) + 14

    # RIGHT PANEL: Future Upgrade Reference (MPRLS + PowerBoost 1000C + LiPo)
    c.rect(1015, 136, 940, 1265, '#ffffff', r=14, stroke=LINE, sw=2)
    c.text(1042, 178, 'B. Future Upgrade Path (V5): MPRLS (I²C) + PowerBoost 1000C + LiPo', 18.5, INK, bold=True)
    c.text(1042, 204, 'Keep HX710B (~₹150) first! Upgrade to MPRLS (~₹1,600+) + PowerBoost (~₹2,800) later ONLY if needed.', 13.5, MUTED)

    # PowerBoost + LiPo + MPRLS block diagram
    c.rect(1055, 255, 230, 145, '#cbd5e1', r=12, stroke='#475569', sw=2)
    c.text(1170, 315, 'B1 · 3.7V 2500mAh LiPo', 15, INK, bold=True, anchor='middle')
    c.text(1170, 342, 'Check JST Polarity!', 12.5, RED, bold=True, anchor='middle')

    c.rect(1365, 255, 270, 145, '#0055aa', r=12, stroke='#003377', sw=2.5)
    c.text(1500, 305, 'P1 · PowerBoost 1000C', 15.5, '#ffffff', bold=True, anchor='middle')
    c.text(1500, 335, '5V Boost + Load Charger', 12.5, '#bfdbfe', anchor='middle')
    c.text(1500, 365, '5V + EN/SW3 + J_PWR', 12, '#fef08a', bold=True, anchor='middle')
    c.wire([(1285, 325), (1365, 325)], RED, sw=4.5, arrow=True)

    c.rect(1705, 255, 215, 145, '#0066cc', r=12, stroke='#004499', sw=2.5)
    c.text(1812, 300, 'U2 · MPRLS 0-25 PSI', 15, '#ffffff', bold=True, anchor='middle')
    c.text(1812, 330, 'I²C Addr: 0x18', 12.5, '#bfdbfe', anchor='middle')
    c.text(1812, 360, 'SDA→IO21 | SCL→IO22', 12, '#fef08a', bold=True, anchor='middle')

    # HX710B vs MPRLS Engineering Table
    c.text(1042, 460, 'HX710B (Current Lab Choice) vs MPRLS (Reference Upgrade)', 17, INK, bold=True)
    comp = [
        ('Feature', 'HX710B Module (V1/V2/V3)', 'Adafruit MPRLS (V5 Upgrade)'),
        ('Cost in India', '~₹100 – ₹170 (Saved >₹4,500!)', '~₹1,600 – ₹2,500+ (imported)'),
        ('Pressure Type', '0–40 kPa Gauge (~0 when relaxed)', '0–25 PSI (~172 kPa) Absolute'),
        ('Protocol / Pins', '2-Wire Clocked: OUT=IO32, SCK=IO33', 'I²C (0x18): SDA=IO21, SCL=IO22'),
        ('Sample Rate', '40 SPS via 27 SCK clock pulses', 'Fast I²C polling (~40–80 SPS)'),
        ('Tubing Nozzle', '2.5 mm port (fits 3/32" tube)', '2.5 mm stainless port (identical!)'),
        ('Power Supply', '3.3V from ESP32 J2.01 (1.5 mA)', '3.3V from ESP32 J2.01'),
    ]
    cy_t = 495
    for idx, (f1, f2, f3) in enumerate(comp):
        bg = '#e6f2f1' if idx == 0 else ('#f8fafc' if idx % 2 else '#ffffff')
        c.rect(1042, cy_t - 20, 885, 48, bg, r=5, stroke='#e2e8f0', sw=1)
        c.text(1056, cy_t + 7, f1, 13, INK, bold=True if idx == 0 else False)
        c.text(1245, cy_t + 7, f2, 12.5, TEAL if idx == 1 else INK, bold=(idx <= 1))
        c.text(1595, cy_t + 7, f3, 12.5, MUTED if idx else INK, bold=(idx == 0))
        cy_t += 52

    c.rect(1042, 885, 885, 485, '#eff6ff', r=12, stroke=BLUE, sw=2)
    c.text(1070, 926, 'Summary of All 5 Versions in Your ZIP Package', 18, INK, bold=True)
    vs = [
        '• Version 1 (V1): Minimal USB + HX710B + NO Jewel — RUN THIS TOMORROW for Khan Sir!',
        '• Version 2 (V2): Wired USB + HX710B + AHCT125N + 10 kΩ R2 + Jewel (C2 reserved until 30th).',
        '• Version 3 (V3): Battery Portable (4×AA + 1N4007 Diode recommended vs 9V + 7805) + BLE Wireless.',
        '• Version 4a/4b (V4): 100% Native Tinkercad Circuits Sims (4a = With Jewel, 4b = 3 LEDs No Jewel).',
        '• Version 5 (V5): Future MPRLS (I²C 0x18) + PowerBoost 1000C + 2500 mAh LiPo architecture.',
    ]
    vy = 972
    for v in vs:
        vy = c.para(1070, vy, v, 830, size=14.5, color=INK, leading=1.42) + 14
    c.para(1070, 1295, 'Bonus: Includes upgraded interactive Web Serial / Web BLE game at game/rehab_game_neeraj.html and complete Viva Defense answers!', 830, size=14.5, color=GREEN, bold=True)

    return c.save()


def main():
    sheets = [
        build_v1_minimal_usb(),
        build_v2_full_usb(),
        build_v3_battery(),
        build_v4a_tinkercad_jewel(),
        build_v4b_tinkercad_no_jewel(),
        build_v5_pneumatics(),
    ]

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

    titles = [
        ('01-V1-minimal-usb-hx710b-no-jewel', '01 / V1 — Minimal USB Demo (HX710B + ESP32, NO Jewel)'),
        ('02-V2-full-usb-hx710b-with-jewel', '02 / V2 — Full Wired USB (HX710B + AHCT125N + 10k R2 + Jewel)'),
        ('03-V3-battery-hx710b-4xAA-vs-9V', '03 / V3 — Battery Portable (4×AA + 1N4007 vs Hi-Watt 9V)'),
        ('04-V4a-tinkercad-sim-with-jewel', '04 / V4a — Tinkercad Native Sim (Uno + Force Sensor + Jewel)'),
        ('05-V4b-tinkercad-sim-no-jewel-3leds', '05 / V4b — Tinkercad Native No-Jewel Sim (Uno + 3 LEDs)'),
        ('06-V5-future-mprls-powerboost-and-pneumatics', '06 / V5 & Pneumatics — Ball Assembly + Future MPRLS/PowerBoost'),
    ]
    cards = []
    for slug, title in titles:
        cards.append(
            f'<a class="card" href="diagrams/svg/{slug}.svg">'
            f'<img src="diagrams/previews/{slug}.png" alt="{escape(title)}">'
            f'<div><strong>{escape(title)}</strong><span>Click to open crisp full-size SVG</span></div></a>'
        )

    html = (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<title>STB-R1 — All Versions Circuits &amp; Tinkercad Gallery</title>'
        '<style>body{margin:0;font-family:system-ui,sans-serif;background:#f5f6f8;color:#19354c}'
        'header{background:#19354c;color:#fff;padding:28px 40px}'
        'main{max-width:1460px;margin:auto;padding:28px}'
        '.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(440px,1fr));gap:24px}'
        '.card{background:#fff;border:1px solid #cfd8df;border-radius:14px;overflow:hidden;text-decoration:none;color:inherit;box-shadow:0 4px 12px rgba(25,53,76,.06)}'
        '.card img{width:100%;display:block;background:#fff}'
        '.card div{padding:16px} .card span{display:block;color:#526575;font-size:14px;margin-top:4px}'
        '</style></head><body>'
        '<header><h1>STB-R1 — All Versions Circuit &amp; Tinkercad Reference</h1>'
        '<p>Covers HX710B (0–40 kPa), No-Jewel USB (V1), With-Jewel USB (V2), 4×AA vs 9V Battery (V3), Tinkercad 4a/4b, and Future MPRLS/Pneumatics (V5).</p></header>'
        '<main><div class="grid">' + ''.join(cards) + '</div></main></body></html>'
    )
    (HERE / 'index.html').write_text(html)
    print(f'Generated {len(sheets)} SVGs, PNGs, 6-page PDF, and HTML gallery successfully.')


if __name__ == '__main__':
    main()
