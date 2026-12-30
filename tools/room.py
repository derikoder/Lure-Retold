#!/usr/bin/env python3
"""Usage: room.py <game_dir> <room_number> [out_dir]
Parses a room record straight out of Lure.exe (English v1.1 offsets from ScummVM devtools/create_lure)
and renders its background layers from the DiskN.vga files."""
import struct, sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lure_disk import Disk, vga_decode, palette_rgb
from PIL import Image

DATA_SEG = 0xAC50          # file offset base of the data segment (EN_ANY)
ROOM_HDR = 0xBF40          # table of 9-byte room header entries
WALK_AREAS = 0x2EB1        # random-walk bound rects (4 x u16 each)
BIAS = 0x80                # coordinates are stored +0x80

def parse_room(exe, n):
    off, rn, desc, _u, flags = struct.unpack_from('<HHHHB', exe, DATA_SEG + ROOM_HDR + n * 9)
    if not off or off == 0xFFFF or not rn:
        raise SystemExit(f'room {n} has no record')
    p = DATA_SEG + off
    actions, unk1, pixlist, nlayers = struct.unpack_from('<IHHB', exe, p); p += 9
    layers = struct.unpack_from('<4H', exe, p); p += 8
    seq, exit_time, area, walk_idx, cx0, cx1 = struct.unpack_from('<HIBBhh', exe, p); p += 12
    r = dict(room=n, hdr_off=hex(off), desc_id=desc, hdr_flags=flags, actions=hex(actions), unk1=unk1,
             pixel_list_off=hex(pixlist), num_layers=nlayers, layers=[hex(x) for x in layers[:nlayers]],
             sequence_off=hex(seq), exit_time=hex(exit_time), area_flag=area,
             clip_x=(cx0 - BIAS, cx1 - BIAS if cx1 else 0), exits=[])
    while True:
        xs, xe, ys, ye, seq_off = struct.unpack_from('<hhhhH', exe, p)
        if xs == -1: break
        p += 10
        e = dict(x=(xs - BIAS, xe - BIAS), y=(ys - BIAS, ye - BIAS), sequence_off=hex(seq_off))
        if seq_off == 0xFFFF:
            room, dirn, nx, ny = struct.unpack_from('<BBhh', exe, p); p += 6
            e.update(new_room=room, direction=dirn, new_xy=(nx - BIAS, ny - BIAS))
        r['exits'].append(e)
    xs, xe, ys, ye = struct.unpack_from('<4H', exe, DATA_SEG + WALK_AREAS + walk_idx * 8)
    r['walk_bounds'] = dict(x=(xs - BIAS, xe - BIAS), y=(ys - BIAS, ye - BIAS))
    anims = []
    if pixlist:
        q = DATA_SEG + pixlist
        while True:
            a, = struct.unpack_from('<H', exe, q); q += 2
            if a == 0: break
            anims.append(hex(a))
    r['pixel_list_anims'] = anims
    r['all_layers'] = [hex(x) for x in layers]
    return r, layers[:nlayers]

def render_layers(game, layers, out, n):
    disks = [Disk(f'{game}/Disk{i}.vga') for i in range(1, 5)]
    paths = []
    for i, lid in enumerate(layers):
        d = disks[((lid >> 14) & 3)]
        pid = (lid & 0xFFE0) - 1
        px = vga_decode(d.get(lid))
        im = Image.frombytes('P', (320, 192), px)
        pal = palette_rgb(d.get(pid)) if pid in d.entries else palette_rgb(d.get(lid + 1))
        flat = [c for rgb in pal for c in rgb]
        im.putpalette(flat + [0] * (768 - len(flat)))
        f = f'{out}/room{n}_layer{i}_{lid:04x}.png'; im.save(f); paths.append(f)
    return paths

if __name__ == '__main__':
    game, n = sys.argv[1], int(sys.argv[2])
    out = sys.argv[3] if len(sys.argv) > 3 else 'out/rooms'
    os.makedirs(out, exist_ok=True)
    exe = open(f'{game}/Lure.exe', 'rb').read()
    rec, layers = parse_room(exe, n)
    rec['rendered'] = render_layers(game, layers, out, n)
    json.dump(rec, open(f'{out}/room{n}.json', 'w'), indent=1)
    print(json.dumps(rec, indent=1))
