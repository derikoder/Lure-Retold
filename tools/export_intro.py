#!/usr/bin/env python3
"""Usage: export_intro.py <game_dir> <out_dir>
Exports the introduction screens (ScummVM engines/lure/intro.cpp): still screens 0x18/0x1a/0x1e/0x1c (palette = id+1) and 0x22 (palette 0x21), and the animated screens
0x40, 0x42, 0x44, 0x24, 0x46, 0x48 (palettes 0..4 of the collection 0x32) as 320x200 PNG frames, plus intro.json (timings, in ms)."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lure_disk import Disk, vga_decode, palette_rgb
from anim_seq import decode_frames
from PIL import Image
game, out = sys.argv[1], sys.argv[2]
disks = [Disk(f'{game}/Disk{i}.vga') for i in range(1, 5)]
get = lambda r: disks[(r >> 14) & 3].get(r)
os.makedirs(out, exist_ok=True)
def flat(pal): f = [c for rgb in pal for c in rgb]; return f + [0] * (768 - len(f))
def png(screen, pal, path):
    im = Image.frombytes('P', (320, 200), bytes(screen)); im.putpalette(flat(pal)); im.convert('RGB').save(path)
coll = get(0x32); subs = [palette_rgb(coll[i * 192:(i + 1) * 192]) for i in range(len(coll) // 192)]
# the original patches palette 0 (text of the first screen): entries 0x22.. are white in the data
subs[0][0x22] = (0xE3,) * 3; subs[0][0x24] = (0xC3,) * 3; subs[0][0x26] = (0x92,) * 3; subs[0][0x27] = (0x71,) * 3; subs[0][0x28] = (0, 0, 0)
meta = {'stills': {}, 'anims': {}}
for sid, pid in ((0x18, 0x19), (0x1a, 0x1b), (0x1e, 0x1f), (0x1c, 0x1d), (0x22, 0x21)):
    data = vga_decode(get(sid), max_out=300000)
    png(bytes(320 * 8) + data[:61440], palette_rgb(get(pid)), f'{out}/still_{sid:02x}.png'); meta['stills'][hex(sid)] = f'still_{sid:02x}.png'
for sid, pi in ((0x40, 0), (0x42, 1), (0x44, 2), (0x24, 3), (0x46, 3), (0x48, 4)):
    data = vga_decode(get(sid), max_out=300000); frames = decode_frames(data, get(sid + 1))
    os.makedirs(f'{out}/a{sid:02x}', exist_ok=True)
    for i, f in enumerate(frames): png(f, subs[pi], f'{out}/a{sid:02x}/{i:03d}.png')
    meta['anims'][hex(sid)] = len(frames); print(hex(sid), len(frames), 'frames')
json.dump(meta, open(f'{out}/intro.json', 'w'), indent=1)
