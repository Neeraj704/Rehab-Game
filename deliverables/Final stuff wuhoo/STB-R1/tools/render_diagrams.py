#!/usr/bin/env python3
"""Render SVG previews and a vector PDF using system librsvg and Cairo."""
import json
from pathlib import Path
import gi
import cairo
from PIL import Image, ImageDraw, ImageFont
from generate_diagrams import FONT

gi.require_version('Rsvg', '2.0')
from gi.repository import Rsvg

ROOT = Path(__file__).resolve().parents[1]


def render(handle, context, width, height):
    viewport = Rsvg.Rectangle()
    viewport.x = viewport.y = 0
    viewport.width, viewport.height = width, height
    if not handle.render_document(context, viewport):
        raise RuntimeError('SVG rendering failed')


def main():
    catalog = json.loads((ROOT / 'diagrams/catalog.json').read_text())
    previews = ROOT / 'diagrams/previews'
    previews.mkdir(exist_ok=True)
    pdf = cairo.PDFSurface(str(ROOT / 'diagrams/build-atlas.pdf'), 900, 700)
    contact = Image.new('RGB', (1800, ((len(catalog) + 2) // 3) * 530), '#f7f4ec')
    draw = ImageDraw.Draw(contact)
    font = ImageFont.truetype(FONT, 16)
    for i, sheet in enumerate(catalog):
        handle = Rsvg.Handle.new_from_file(str(ROOT / 'diagrams/svg' / sheet['file']))
        width = 1800 if i else 2000
        height = round(width * sheet['height'] / sheet['width'])
        surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, width, height)
        render(handle, cairo.Context(surface), width, height)
        target = previews / f'{Path(sheet["file"]).stem}.png'
        surface.write_to_png(str(target))
        with Image.open(target) as image:
            thumb = image.convert('RGB')
            thumb.thumbnail((565, 476))
            x, y = (i % 3) * 600, (i // 3) * 530
            contact.paste(thumb, (x + (600 - thumb.width) // 2, y + 29))
            draw.text((x + 15, y + 4), sheet['file'], fill='#19354c', font=font)
        # PDF pages contain the details at readable page dimensions, not the giant master.
        if i:
            page_width = 900
            page_height = page_width * sheet['height'] / sheet['width']
            pdf.set_size(page_width, page_height)
            context = cairo.Context(pdf)
            render(handle, context, page_width, page_height)
            context.show_page()
        print(f'Rendered {sheet["file"]}: {width} × {height}')
    pdf.finish()
    contact.save(previews / 'contact-sheet.png')
    print(f'Created {len(catalog)} PNG previews and a {len(catalog)-1}-page vector PDF.')


if __name__ == '__main__':
    main()
