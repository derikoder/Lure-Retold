#!/usr/bin/env python3
"""Usage: export_goewin.py <game_dir> <web_dir> -> web/assets/goewin/{goewin.png,goewin.json}: the walking Goewin (the captive animation's ANIMATION op 23848 switches to this record)."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lure_disk import Disk, palette_rgb
from hotspots import all_hotspots
from anim import frames, anim_record
from PIL import Image
game, web = sys.argv[1:3]; out = f'{web}/assets/goewin'; os.makedirs(out, exist_ok=True)
exe = open(f'{game}/Lure.exe', 'rb').read(); disks = [Disk(f'{game}/Disk{i}.vga') for i in range(1, 5)]
get = lambda rid: disks[(rid >> 14) & 3].get(rid)
pal = palette_rgb(exe[0xC0A7:0xC0A7 + 0x300])
import struct
a = anim_record(exe, 23848); h = [x for x in all_hotspots(exe) if x['id'] == 0x3ef][0]; color = h['color']
fr = frames(get(a['anim_id']), a['flags'], 32, 48, color)
im = Image.new('RGBA', (32 * len(fr), 48))
for k, f in enumerate(fr):
    for i, b in enumerate(f):
        if b != color: im.putpixel((k * 32 + i % 32, i // 32), pal[b] + (255,))
im.save(f'{out}/goewin.png')
def moves(off):
    o = []
    while off:
        f, dx, dy = struct.unpack_from('<Hhh', exe, 0xAC50 + off)
        if f == 0xffff: return o
        o.append([f, dx, dy]); off += 6
    return o
json.dump(dict(frames=len(fr), start_frames=dict(up=a['up_frame'], down=a['down_frame'], left=a['left_frame'], right=a['right_frame']), walk={d: moves(a[d]) for d in ('up', 'down', 'left', 'right')}), open(f'{out}/goewin.json', 'w'))
print(len(fr), 'frames', a)
