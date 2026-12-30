#!/usr/bin/env python3
"""Usage: hotspots.py <game_dir> [room]   -- list hotspots (all, or one room) from Lure.exe (English v1.1)."""
import struct, sys, json
DS = 0xAC50
TABLE_OFFS = [0x5d98, 0x5eb8, 0x623e, 0x63b1]
START_IDS  = [0x3e8, 0x408, 0x2710, 0x7530]   # NPCs/characters, room objects, extra objects, special
WALK_TO = 0xBC4B
HDR = '<HHHHB'                                  # offset, nameId, descId, descId2, hdrFlags
RES = '<IHHBHHHHHHBBHHHHHHBH7sH6sbb11sHBH'
BIAS = 0x80
OVERRIDES = 0x2A01       # clickable-rect overrides: id,xs,xe,ys,ye (u16, +0x80 biased), 0-terminated
VERBS = {0:'Get',2:'Push',3:'Pull',4:'Operate',5:'Open',6:'Close',7:'Lock',8:'Unlock',9:'Use',10:'Give',11:'Talk to',
         12:'Tell',13:'Buy',14:'Look',15:'Look at',16:'Look through',17:'Ask',19:'Drink',20:'Status',21:'Go to',
         22:'Return',23:'Bribe',24:'Examine'}   # bit n <=> action n+1 (ScummVM luredefs.h Action enum); 1,18 unknown

def verbs(actions):
    return [VERBS.get(b, f'bit{b}') for b in range(25) if actions >> b & 1]

def overrides(exe):
    t = {}; p = DS + OVERRIDES
    while True:
        i, xs, xe, ys, ye = struct.unpack_from('<5H', exe, p); p += 10
        if i == 0: break
        t[i] = dict(xs=xs - BIAS, xe=xe - BIAS, ys=ys - BIAS, ye=ye - BIAS)
    return t

def walk_table(exe):
    t = {}; p = DS + WALK_TO
    while True:
        i, x, y = struct.unpack_from('<HhH', exe, p); p += 6
        if i == 0: break
        t[i] = (x - BIAS, (y & 0x7fff) - BIAS, bool(y & 0x8000))
    return t

def all_hotspots(exe):
    walk = walk_table(exe); ov = overrides(exe); out = []
    for tn in range(4):
        idx = 0
        while True:
            off, name, d1, d2, hf = struct.unpack_from(HDR, exe, DS + TABLE_OFFS[tn] + idx * 9)
            if off == 0xFFFF: break
            if off == 0: idx += 1; continue
            f = struct.unpack_from(RES, exe, DS + off)
            (actions, actoff, room, sload, loadoff, _u, sx, sy, w, h, layer, flags, tick, w2, h2, ycor,
             ttimeout, anim, color, hsscript, _u1, talkscr, _u2, tx, ty, _u3, delay, cmode, tseq) = f
            hid = START_IDS[tn] + idx
            out.append(dict(id=hid, table=tn, name_id=name, desc_id=d1, desc_id2=d2, hdr_flags=hf, room=room,
                actions=f'{actions:#010x}', actions_off=actoff, x=sx - BIAS, y=sy - BIAS, w=w, h=h, layer=layer,
                flags=flags, tick_proc=tick, y_correction=ycor, w_copy=w2, h_copy=h2, tick_timeout=ttimeout, anim=anim, color=color,
                script=hsscript, talk_script=talkscr, talk_xy=(tx, ty), char_mode=cmode, tick_seq=tseq,
                load_flag=sload, load_off=loadoff, walk_to=walk.get(hid), verbs=verbs(actions & 0x1ffffff),
                override_rect=ov.get(hid), visual=tn != 3))
            if tn == 3:   # non-visual hotspots (ids >= 0x7530): geometry fields are not meaningful
                for k in ('x','y','w','h','layer','flags','tick_proc','y_correction','tick_timeout','anim','color',
                          'script','talk_script','talk_xy','char_mode','tick_seq','load_flag','load_off'): out[-1].pop(k)
            idx += 1
    return out

if __name__ == '__main__':
    exe = open(f'{sys.argv[1]}/Lure.exe', 'rb').read()
    hs = all_hotspots(exe)
    if len(sys.argv) > 2: hs = [h for h in hs if h['room'] == int(sys.argv[2])]
    print(json.dumps(hs, indent=1))
