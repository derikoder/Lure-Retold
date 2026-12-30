#!/usr/bin/env python3
"""Usage: export_selena.py <game_dir> <web_dir> -> web/assets/selena/{selena.png, sparkle.png, selena.json}
Selena = player animation index 34 (resource 0x3f0b record), the sparkle = hotspot 0x425 (TRANSFORM_ID, script 0x630) that plays when Diermot drinks/undoes the potion."""
import sys, os, json, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lure_disk import Disk, palette_rgb
from hotspots import all_hotspots
from anim import frames, anim_record
import scripts as SC
from PIL import Image
game, web = sys.argv[1:3]; out = f'{web}/assets/selena'; os.makedirs(out, exist_ok=True)
exe = open(f'{game}/Lure.exe', 'rb').read(); disks = [Disk(f'{game}/Disk{i}.vga') for i in range(1, 5)]
get = lambda rid: disks[(rid >> 14) & 3].get(rid)
pal = palette_rgb(exe[0xC0A7:0xC0A7 + 0x300])
d = SC.L.get(0x3f0b); recs = []; p = 0
while struct.unpack_from('<H', d, p)[0] != 0xffff: recs.append(struct.unpack_from('<HHHHHHHBBBB', d, p)); p += 18
def moves(off):
    o = []
    while off:
        f, dx, dy = struct.unpack_from('<Hhh', d, off)
        if f == 0xffff: return o
        o.append([f, dx, dy]); off += 6
    return o
rid, animid, flags, up, down, left, right, uf, df, lf, rf = recs[34]
color = [h for h in all_hotspots(exe) if h['id'] == 0x3e8][0]['color']
def sheet(src, fl, w, h, color):
    fr = frames(src, fl, w, h, color); im = Image.new('RGBA', (w * len(fr), h))
    for k, f in enumerate(fr):
        px = Image.new('RGBA', (w, h))
        for i, b in enumerate(f):
            if b != color: px.putpixel((i % w, i // w), pal[b] + (255,))
        im.paste(px, (k * w, 0))
    return im, len(fr)
im, n = sheet(get(animid), flags, 32, 48, color); im.save(f'{out}/selena.png')
sp = [h for h in all_hotspots(exe) if h['id'] == 0x425][0]; a = anim_record(exe, sp['anim'])
im2, n2 = sheet(get(a['anim_id']), a['flags'], sp['w'], sp['h'], sp['color']); im2.save(f'{out}/sparkle.png')
hl = SC.L.get(0x3f0e); idx = [struct.unpack_from('<H', hl, 2 * i)[0] for i in range(len(hl) // 2)]
json.dump(dict(frames=n, start_frames=dict(up=uf, down=df, left=lf, right=rf), walk=dict(up=moves(up), down=moves(down), left=moves(left), right=moves(right)),
               sparkle=dict(frames=n2, w=sp['w'], h=sp['h'], ops=SC.ops2(0x630))), open(f'{out}/selena.json', 'w'))
print(n, 'selena frames,', n2, 'sparkle frames')
