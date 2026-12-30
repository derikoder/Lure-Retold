#!/usr/bin/env python3
"""Usage: export_cursors.py <game_dir> <web_dir> -> web/assets/cursors.png (26 cursors of 16x16 side by side, RGBA, palette index 0 transparent) + cursors.json.
Cursor numbers (luredefs.h): 0 arrow, 1 disk, 2-9 clock, 10 cross, 11 up, 12 down, 13 left, 14 right, 15 camera, 16 talk, 17 menubar, 18-21 exit arrows with a '+' (= arrow + 7: the exit has a hotspot, e.g. a door), 23-25 fight."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lure_disk import Disk, palette_rgb
from PIL import Image
game, web = sys.argv[1:3]
exe = open(f'{game}/Lure.exe', 'rb').read()
pal = palette_rgb(exe[0xC0A7:0xC0A7 + 0x300])
raw = Disk(f'{game}/Disk1.vga').get(1)
n = len(raw) // 256
im = Image.new('RGBA', (16 * n, 16), (0, 0, 0, 0))
for c in range(n):
    for i in range(256):
        v = raw[c * 256 + i]
        if v: im.putpixel((c * 16 + i % 16, i // 16), pal[v] + (255,))
os.makedirs(f'{web}/assets', exist_ok=True); im.save(f'{web}/assets/cursors.png')
json.dump(dict(count=n, w=16, h=16), open(f'{web}/assets/cursors.json', 'w'))
print('cursors', n)
