#!/usr/bin/env python3
"""Writes the nine moving room pictures for the profile page, with today's tool counts. Usage: python source/rooms.py OUT_DIR room=count ...   (needs Pillow with AVIF)"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent
def draw(room, count, out):
    base, font, frames = Image.open(HERE / f'rooms/{room}.avif'), ImageFont.truetype(str(HERE / 'plate-bold.ttf'), 33), []
    for i in range(base.n_frames):
        base.seek(i); im = base.convert('RGB'); ImageDraw.Draw(im).text(PLACE.get(room, (40, 352)), f'{count} tools', font=font, fill='#FFC04D', anchor='ls'); frames.append(im)
    kw = dict(save_all=True, append_images=frames[1:], duration=125)
    frames[0].save(out / f'room-{room}.avif', 'AVIF', quality=58, subsampling='4:2:0', speed=4, **kw)
    frames[0].save(out / f'room-{room}.webp', 'WEBP', loop=0, quality=74, method=5, **kw)
PLACE = {'mac': (70, 318)}          # where the count stands, if not at the usual place
if __name__ == '__main__':
    out = Path(sys.argv[1])
    for a in sys.argv[2:]: r, c = a.split('='); draw(r, int(c), out); print(r, c)
