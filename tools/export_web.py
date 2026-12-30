#!/usr/bin/env python3
"""Usage: export_web.py <game_dir> <room> <web_dir>
Exports a room as web-ready assets: web/assets/roomN/{bg.png, fg.png, sprites/*.png, room.json}.
Sprite sheets are RGBA with palette index 0 (== colour offset) transparent. Coordinates in room.json are
in 320x192 'logical' pixels (menubar row removed)."""
import sys, os, json, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lure_disk import Disk, vga_decode, palette_rgb
from hotspots import all_hotspots
from anim import anim_record, frames, DS
from room import parse_room
from lure_strings import Strings
from PIL import Image
import scripts as SC
from luredat import LureDat

game, room, web = sys.argv[1], int(sys.argv[2]), sys.argv[3]
out = f'{web}/assets/room{room}'; os.makedirs(f'{out}/sprites', exist_ok=True)
exe = open(f'{game}/Lure.exe', 'rb').read()
disks = [Disk(f'{game}/Disk{i}.vga') for i in range(1, 5)]
get = lambda rid: disks[(rid >> 14) & 3].get(rid)
rec, layers = parse_room(exe, room)
S = Strings(game)

pid = (layers[0] & 0xFFE0) - 1
pal = palette_rgb(exe[0xC0A7:0xC0A7 + 0x300]); rp = palette_rgb(get(pid)); pal[:len(rp)] = rp
sub = palette_rgb(exe[DS + 0x1757:DS + 0x1757 + 180] + exe[DS + 0x180B:DS + 0x180B + 24])
pal[129:189] = sub[:60]; pal[220:228] = sub[60:68]

def to_rgba(idx_bytes, w, h, transparent=None):
    im = Image.new('RGBA', (w, h)); px = im.load()
    for i, v in enumerate(idx_bytes):
        px[i % w, i // w] = (0, 0, 0, 0) if v == transparent else (*pal[v], 255)
    return im

all_layers = [int(x, 16) for x in rec['all_layers']]
layer_files = []; layer_occ = {}
for i, lid in enumerate(all_layers):
    if i >= len(layers) and not (i == len(layers) and lid in {d for dk in disks for d in dk.entries}): continue
    try: px = vga_decode(get(lid))
    except Exception: continue
    name = ('bg', 'fg')[i] if i < 2 else f'layer{i}'
    to_rgba(px, 320, 192, transparent=0 if i else None).save(f'{out}/{name}.png'); layer_files.append(name)
    if i >= 1:                                   # cell occupancy per foreground layer (Room: 40x24 cells of 8px; '0' empty 0xff, '1' has pixels, '2' = 0xfe neighbour extension)
        cells = [['1' if any(px[(cy * 8 + yy) * 320 + cx * 8 + xx] for yy in range(8) for xx in range(8)) else '0' for cx in range(40)] for cy in range(24)]
        for cx in range(40):                     # Room::layersPostProcess (first pass): occupied runs extend by one cell sideways where their neighbour was occupied on the previous row
            prior = nxt = False
            for cy in range(24):
                if cells[cy][cx] == '0': prior = nxt = False; continue
                if prior and cx > 0 and cells[cy][cx - 1] == '0': cells[cy][cx - 1] = '2'
                if nxt and cx < 39 and cells[cy][cx + 1] == '0': cells[cy][cx + 1] = '2'
                prior = cx > 0 and cells[cy][cx - 1] != '0'; nxt = cx < 39 and cells[cy][cx + 1] != '0'
        layer_occ[name] = [''.join(r) for r in cells]

def moves(off):
    if off < 0x5000: return None
    p, lst = DS + off, []
    while True:
        f, dx, dy = struct.unpack_from('<Hhh', exe, p); p += 6
        if f == 0xFFFF: return lst
        lst.append([f, dx, dy])

hs = []
EXTRA = {0x40e: 'falling torch', 0x3ea: 'Skorl'} if room == 1 else ({0x3e9: 'Ratpouch'} if room == 4 else ({0x271c: 'Tinderbox'} if room == 28 else ({0x438: 'Skorl (cellar)', 0x439: 'Skorl drinking'} if room == 42 else {})))   # Ratpouch (room 5 at game start) is moved to room 4 when the serf is freed
for h in all_hotspots(exe):
    if h['room'] != room and h['id'] not in EXTRA: continue
    e = dict(id=h['id'], name_id=h['name_id'], name=S.get(h['name_id']), desc=S.get(h['desc_id']), desc2=S.get(h['desc_id2']),
             verbs=h['verbs'], walk_to=h['walk_to'][:2] if h['walk_to'] else None, visual=h['visual'])
    r = h['override_rect']
    if r: e['rect'] = [r['xs'], r['ys'] - 8, r['xe'], r['ye'] - 8]
    if h['visual']:
        a = anim_record(exe, h['anim'])
        e.update(x=h['x'], y=h['y'] - 8, w=h['w'], h=h['h'], layer=h['layer'], load_off=h['load_off'], flags=h['flags'], hcopy=h['h_copy'], wcopy=h['w_copy'], ycorr=h['y_correction'])
        if not r: e['rect'] = [h['x'], h['y'] - 8, h['x'] + h['w'], h['y'] - 8 + h['h']]
        if h['id'] == 0x410: e['rect'], e['low'] = [36, 130, 126, 158], True             # the rack: the data's box lies to the right of the picture of it; `low` = the man and the cord on it come first
        try: src = get(a['anim_id'])
        except KeyError: hs.append(e); continue
        try: fr = frames(src, a['flags'], h['w'], h['h'], h['color'])
        except IndexError:
            print('skipping sprite for', hex(h['id']), '(variable frame sizes)'); e['sprite_failed'] = True; hs.append(e); continue
        sheet = Image.new('RGBA', (h['w'] * len(fr), h['h']))
        for k, f in enumerate(fr):
            sheet.paste(to_rgba(f, h['w'], h['h'], transparent=h['color']), (k * h['w'], 0))
        fn = f"sprites/{h['id']:04x}.png"; sheet.save(f'{out}/{fn}')
        if h['id'] == 0x436 and room == 35:       # Ewan's alternate (32 px wide) animation, EWAN_ALT_ANIM_INDEX 24 of the animation table (resource 0x3f0b)
            _t = SC.L.get(0x3f0b); _recs = []; _q = 0
            while struct.unpack_from('<H', _t, _q)[0] != 0xffff: _recs.append(struct.unpack_from('<HHHHHHHBBBB', _t, _q)); _q += 18
            _aid, _afl = _recs[24][1], _recs[24][2]
            _fr = frames(get(_aid), _afl, 32, 23, h['color']); _sh = Image.new('RGBA', (32 * len(_fr), 23))
            for k, f in enumerate(_fr): _sh.paste(to_rgba(f, 32, 23, transparent=h['color']), (k * 32, 0))
            _sh.save(f'{out}/sprites/0436_alt.png'); e['alt_sprite'] = 'sprites/0436_alt.png'; e['alt_frames'] = len(_fr)
        if h['id'] == 0x411 and room == 4:       # the freed serf (script 0x384): frames 3-7 have their own sizes (DIMENSIONS, width in 16 px units); sheet cells are 48x27
            import anim as _an
            num, = struct.unpack_from('<H', src, 0); hdr = struct.unpack_from(f'<{num}H', src, 2)
            total = sum((hh + 31) // 32 for hh in hdr); dest = _an.decode_data(src, (num + 1) * 2 + 6, (total + 0x81) << 4)
            dims = {3: (3, 25), 4: (3, 26), 5: (2, 26), 6: (2, 27), 7: (1, 27)}; off = 0x40 + sum(hdr[k] >> 1 for k in range(3))
            for k in range(3): pass
            vs = Image.new('RGBA', (48 * 5, 27)); vd = []
            for k in range(3, 8):
                fw, fh = dims[k][0] * 16, dims[k][1]; pos = off; rows = bytearray()
                for _ in range(fh):
                    for _ in range(fw // 2):
                        b = dest[pos]; pos += 1; rows += bytes([h['color'] + (b >> 4), h['color'] + (b & 0xf)])
                vs.paste(to_rgba(bytes(rows), fw, fh, transparent=h['color']), ((k - 3) * 48, 0)); vd.append([fw, fh]); off += hdr[k] >> 1
            vs.save(f'{out}/sprites/0411_freed.png'); e['freed_sprite'] = 'sprites/0411_freed.png'; e['freed_dims'] = vd
        e.update(sprite=fn, frames=len(fr), start_frames=dict(up=a['up_frame'], down=a['down_frame'], left=a['left_frame'], right=a['right_frame']),
                 walk={d: moves(a[d]) for d in ('up', 'down', 'left', 'right')} if 0x3e8 <= h['id'] <= 0x407 else None)
    hs.append(e)

# --- path grid (resource 0x3f13: 40x24 cells of 8px, MSB first, 1 = blocked) and action scripts ---
LD = SC.L
g = LD.get(0x3f13)[(room - 1) * 120:room * 120]
pathgrid = [''.join('1' if g[y * 5 + (x >> 3)] & (0x80 >> (x & 7)) else '0' for x in range(40)) for y in range(24)]
al = SC.action_lists(); byid = {h['id']: h for h in SC.hotspots() if h['room'] == room or h['id'] in EXTRA}
scripts_out = {}
for e in hs:
    h = byid.get(e['id'])
    if not h: continue
    acts = {}
    for verb, so in al.get(h['act_off'], []):
        vn = SC.VERBS.get(verb, str(verb))
        if so >= 0x8000: acts[vn] = dict(msg=SC.message(0x3e8, so, S))
        else:
            acts[vn] = dict(script=so)
            if so not in scripts_out: scripts_out[so] = SC.ops1(so)
    e['actions'] = acts
    e['hflags'] = (h['actions'] >> 24) & 0xf0          # HotspotData::flags: 0x80 found, 0x40 skip until found/enabled, 0x20 excluded from the menu
    if h['id'] < 0x7530 and h['hs_script'] != 0xffff and h['hs_script'] != 0 and h['id'] not in (0x3e8, 0x2711, 0x41b, 0x3ea): e['anim_ops'] = SC.ops2(h['hs_script'])
def _close(scripts):                                    # also export scripts started later by ADD_DELAYED_SCRIPT (the PUSH just before the EXEC is the script offset)
    todo = list(scripts.values())
    while todo:
        ops = todo.pop()
        for i, o in enumerate(ops):
            if o['op'] == 'EXEC' and o.get('name') == 'ADD_DELAYED_SCRIPT' and i and ops[i - 1]['op'] == 'PUSH' and ops[i - 1]['p'] not in scripts:
                scripts[ops[i - 1]['p']] = SC.ops1(ops[i - 1]['p']); todo.append(scripts[ops[i - 1]['p']])
_close(scripts_out)
STRINGS = {119: S.get(119), 368: S.get(368), 0xcb: S.get(0xcb), 0xcc: S.get(0xcc), 0x8c: S.get(0x8c)}
for ops in scripts_out.values():
    last = None; prev = None; pushes = []
    for o in ops:
        if o['op'] == 'PUSH': prev, last = last, o['p']; pushes.append(o['p'])
        if o['op'] == 'PUSH': pass
        if o['op'] == 'EXEC' and o.get('name') in ('DISPLAY_DIALOG', 'SET_CHAR_SPEAKING_TO_ITSELF', 'START_SPEAKING', 'DISPLAY_MESSAGE', 'SET_TALKING', 'DISPLAY_MESSAGE_2', 'SET_HOTSPOT_DESC'):
            for k in (last, prev, pushes[-3] if len(pushes) >= 3 else None):
                try:
                    if k is not None and k < 0x2000: STRINGS[k] = S.get(k)
                except Exception: pass
# --- Skorl (hotspot 0x3ea) NPC schedule: sets 22 (patrol/visit cycle), 8 (fire reaction), 10 (leaving); + the scripts they run ---
SKORL = None
if room == 1:
    _sets = SC.schedules(); _co = []
    _d = SC.L.get(0x3f06); _p = 0
    while True:
        _v, = struct.unpack_from('<H', _d, _p); _p += 2
        if _v == 0xffff: break
        _co.append(_v)
    SKORL = dict(char_offsets=_co, sets={str(n): [[a, pp] for a, pp in _sets[n - 1]] for n in (22, 8, 10)})
    for _n, _st in SKORL['sets'].items():
        for a, pp in _st:
            if a in ('EXEC_SCRIPT', 'SUPPORT_OFFSET_COND') and pp[0] not in scripts_out: scripts_out[pp[0]] = SC.ops1(pp[0])
    for _id in (368, 0xcb, 0xcc, 0x8c): STRINGS_EXTRA = None
# walk-to coordinates for leaving through each exit (resource 0x3f14, 88 bytes per room: 6 x (x.w,y.w,room.w) + roomIndex[52])
_ec = SC.L.get(0x3f14); _o = (room - 1) * 88
EXIT_WALK = {}
_idx = _ec[_o:_o + 52]                                              # roomIndex[destRoom-1] -> entry number (lure.dat output layout: index first, then 6 entries)
for _dest in range(1, 53):
    _k = _idx[_dest - 1]
    if _k >= 6: continue
    _x, _y, _r = struct.unpack_from('<hHH', _ec, _o + 52 + _k * 6)
    if (_x or _y) and any(e.get('new_room') == _dest for e in rec['exits']): EXIT_WALK[str(_dest)] = [(_x & 0xfff8) | 5, _y & 0x7ff8, 1 if _y & 0x8000 else 0]
if room == 4:
    for _e in hs:
        if _e['id'] == 0x411:
            _e['rack_ops1'] = SC.ops2(0x35c)      # RACK_SERF_SCRIPT_ID_1: stretched on the rack while the Skorl operates it (creaks, frames 1-2, back to 0)
            _e['rack_ops2'] = SC.ops2(0x384)      # RACK_SERF_SCRIPT_ID_2: the freed serf (not used yet)
    scripts_out[0x5c6] = SC.ops1(0x5c6)           # first time you watch: the serf pleads (string 152)
    for _i in (150, 151, 152): STRINGS[_i] = S.get(_i)
# exit hotspots (resource 0x3f09, Room::checkRoomExits): mouse rectangles (screen rows, menubar included) that show a direction arrow; cursor + 7 when the exit is a hotspot (door)
_eh = SC.L.get(0x3f09); _eo = struct.unpack_from('<H', _eh, room * 2)[0]; EXIT_HOTSPOTS = []
while _eo not in (0, 0xffff) and struct.unpack_from('<H', _eh, _eo)[0] != 0xffff:
    _hid, _xs, _xe, _ys, _ye, _cur, _dest = struct.unpack_from('<Hhhhh HH', _eh, _eo); _eo += 14
    EXIT_HOTSPOTS.append(dict(hotspot=_hid, x=[_xs, _xe], y=[_ys, _ye], cursor=_cur, dest=_dest))
RESULTS = {}
if rec['sequence_off'] != '0xffff':
    scripts_out[int(rec['sequence_off'], 16)] = SC.ops1(int(rec['sequence_off'], 16))   # run on room entry (Room::setRoomNumber)
_snd = SC.L.get(0x3f18)
def _desc(n): sn, ch, nc, fl, vol = _snd[n * 5:n * 5 + 5]; return dict(desc=n, midi=sn & 0x7f, loop=bool(sn & 0x80), volume=vol, restore=bool(fl & 2))
ROOM_SOUNDS = {1: {'distantFire': _desc(21), 'doorSqueak': dict(desc=None, midi=None, loop=False, volume=128, restore=False), 'catch': dict(desc=None, midi=41, loop=False, volume=128, restore=False), **{f'random{n}': _desc(n) for n in range(44, 51)}, 'ambience': _desc(19), 'rat': _desc(5), 'drip': _desc(6), 'fire': _desc(8), 'doorClose': _desc(9), 'doorOpen': _desc(10), 'keys': _desc(14), 'bolt': _desc(25)},
               2: {'distantFire': _desc(21)}, 4: {'distantFire': _desc(21), 'rat': _desc(5), 'rack': _desc(20)}}.get(room, {})
for ops in scripts_out.values():
    for i, o in enumerate(ops):
        if o['op'] == 'SET_FIELD' and o.get('name') == 'SEQUENCE_RESULT' and i and ops[i - 1]['op'] == 'PUSH' and ops[i - 1]['p'] > 1:
            RESULTS[ops[i - 1]['p']] = SC.message(0x3e8, ops[i - 1]['p'], S)
for _m in range(1, 80): RESULTS[_m] = SC.message(0x3e8, _m, S)       # all of Diermot's stock replies (Hotspot::showMessage ids); 2/4 = door jammed / already open
SPEAKER_MSGS = {str(_sp): {str(_m): SC.message(_sp, _m, S) for _m in range(1, 80)} for _sp in (0x3e9, 0x3ea, 0x40c, 0x412)}
for _i in (156, 259, 248, 351, 359, 250, 253, 2799, 237, 215, 240, 216, 267, 169, 367, 2101, 278): STRINGS[_i] = S.get(_i)
json.dump(dict(room=room, width=320, height=192, desc=S.get(rec['desc_id']), layers=[hex(l) for l in layers], all_layers=rec['all_layers'], num_layers=len(layers), layer_files=layer_files, layer_occ=layer_occ,
               walk_bounds=rec['walk_bounds'], exits=rec['exits'], hotspots=hs, pathgrid=pathgrid,
               scripts={str(k): v for k, v in scripts_out.items()}, strings={str(k): v for k, v in STRINGS.items()}, results={str(k): v for k, v in RESULTS.items()},
               sounds=ROOM_SOUNDS, skorl=SKORL, exit_walk=EXIT_WALK, exit_hotspots=EXIT_HOTSPOTS, speaker_msgs=SPEAKER_MSGS, entry=hex(int(rec['sequence_off'], 16)) if rec['sequence_off'] != '0xffff' else None,
               
               ), open(f'{out}/room.json', 'w'), indent=1)
print('exported', len(hs), 'hotspots to', out)
