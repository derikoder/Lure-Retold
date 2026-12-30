#!/usr/bin/env python3
"""Usage: make_chars.py <game_dir> <web_dir> -> web/assets/chars.json + world.json
chars.json: every walking character (ids 0x3e9..0x407 with walk frames) with the room whose export holds its sprite sheet.
world.json: all NPC schedule sets (resource 0x3f06), the character offset table, and the scripts they run (closure over delayed scripts), plus strings used."""
import sys, os, json, glob, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scripts as SC
from lure_strings import Strings
game, web = sys.argv[1:3]
S = Strings(game)
chars = {}; rooms = {}
for p in sorted(glob.glob(f'{web}/assets/room*/room.json')):
    n = int(os.path.basename(os.path.dirname(p))[4:]); r = json.load(open(p))
    rooms[str(n)] = dict(walk_bounds=r['walk_bounds'], exit_walk=r['exit_walk'], exits=r['exits'], pathgrid=r['pathgrid'], desc=r['desc'], hs_walk={str(h['id']): h['walk_to'] for h in r['hotspots'] if h.get('walk_to')}, exit_hotspots=r.get('exit_hotspots', []), hotspots=[])
    for h in r['hotspots']:
        if 0x3e9 <= h['id'] <= 0x407 and h.get('walk'):
            c = {k: v for k, v in h.items() if k not in ('anim_ops', 'rack_ops1', 'rack_ops2')}; c['room'] = n; chars[str(h['id'])] = c
hs = {h['id']: h for h in SC.hotspots()}
for k, c in chars.items(): c['sched'] = hs[int(k)]['npc_sched']
if '1002' in chars:                                              # 1011: the castle's gatekeeper Skorl (not in any room at the start, room 99); he is the same guard model as the cell Skorl 1002, so he walks on that sheet
    chars['1011'] = dict(chars['1002'], id=1011, sched=hs[1011]['npc_sched'])
sets = SC.schedules(); d = SC.L.get(0x3f06); p = 0; co = []
while True:
    v, = struct.unpack_from('<H', d, p); p += 2
    if v == 0xffff: break
    co.append(v)
rand_actions = {}                                                # the followers' random actions per room (ScummVM res.cpp): [schedule id (set << 10 | index), repeat-once flag]
while True:
    room, = struct.unpack_from('<H', d, p)
    if room == 0xffff: break
    det, = struct.unpack_from('<H', d, p + 2); p += 4; n = det & 0xff; ent = []
    for i in range(n):
        sid, = struct.unpack_from('<H', d, p); p += 2; ent.append([sid, int(not det & (0x100 << i))])
    rand_actions[str(room)] = ent
scripts, strings = {}, {}
def addscr(o):
    if o in scripts: return
    try: scripts[o] = SC.ops1(o)
    except Exception: return
    ops = scripts[o]; pushes = []
    for i, x in enumerate(ops):
        if x['op'] == 'PUSH': pushes.append(x['p'])
        if x['op'] == 'EXEC':
            if x.get('name') == 'ADD_DELAYED_SCRIPT' and pushes: addscr(pushes[-1])
            if x.get('name') in ('DISPLAY_DIALOG', 'SET_CHAR_SPEAKING_TO_ITSELF', 'START_SPEAKING', 'DISPLAY_MESSAGE', 'SET_TALKING', 'DISPLAY_MESSAGE_2', 'SET_HOTSPOT_DESC', 'SET_HOTSPOT_NAME'):
                for k in pushes[-3:]:
                    if k < 0x2000:
                        try: strings[k] = S.get(k)
                        except Exception: pass
for _x in (3255,): addscr(_x)                                    # 0xCB7: change back from Selena
for c in chars.values():                                        # scripts behind each character's own actions (Talk to, Give, ...)
    for v in (c.get('actions') or {}).values():
        if 'script' in v: addscr(v['script'])
for s in sets:
    for a, pp in s:
        if a in ('EXEC_SCRIPT', 'SUPPORT_OFFSET_COND'): addscr(pp[0])
        if a == 'TALK_NPC_TO_NPC':
            for k in (pp[1], pp[3]):
                if k:
                    try: strings[k] = S.get(k)
                    except Exception: pass

# every hotspot's non-visual data (name, descriptions, verbs, actions, flags, start room): scripts hand items/objects to the player or move them between rooms that are not loaded
from hotspots import all_hotspots
exe = open(f'{game}/Lure.exe', 'rb').read()
al = SC.action_lists(); allhs = {}; byid = {h['id']: h for h in SC.hotspots()}
for h in all_hotspots(exe):
    sh = byid.get(h['id'])
    if not sh: continue
    acts = {}
    for verb, so in al.get(sh['act_off'], []):
        vn = SC.VERBS.get(verb, str(verb))
        if so >= 0x8000: acts[vn] = dict(msg=SC.message(0x3e8, so, S))
        else: acts[vn] = dict(script=so); addscr(so)
    def g(i):
        try: return S.get(i) if i else ''
        except Exception: return ''
    allhs[str(h['id'])] = dict(id=h['id'], name_id=h['name_id'], name=g(h['name_id']), desc=g(h['desc_id']), desc2=g(h['desc_id2']), verbs=h['verbs'], actions=acts, hflags=(sh['actions'] >> 24) & 0xf0, room=h['room'], walk_to=h['walk_to'][:2] if h['walk_to'] else None)
json.dump(allhs, open(f'{web}/assets/hotspots.json', 'w'))
for _i in range(0, 4000):                                      # every dialogue/message string, so any script can speak any line
    if _i not in strings:
        try:
            _t = S.get(_i)
            if _t: strings[_i] = _t
        except Exception: pass

# exit joins (resource 0x3f0a): doors whose two sides open and close together; the closed frame is each side's destFrame, open = frame 0
joins = []; _d = SC.L.get(0x3f0a); _p = 0
while struct.unpack_from('<H', _d, _p)[0] != 0xffff:
    h1, c1, d1, o1, cl1, h2, c2, d2, o2, cl2, bl = struct.unpack_from('<HBBBBHBBBBB', _d, _p); _p += 13
    joins.append(dict(h1=h1, f1=d1, os1=o1, cs1=cl1, h2=h2, f2=d2, os2=o2, cs2=cl2, blocked=bl))

# hotspot animation scripts (resource 0x3f0e index -> script-2 offset): SET_HOTSPOT_SCRIPT re-points a hotspot at one of these
_hl = SC.L.get(0x3f0e); hs_scripts = {}
for _i in range(len(_hl) // 2):
    try: hs_scripts[str(_i)] = SC.ops2(struct.unpack_from('<H', _hl, 2 * _i)[0])
    except Exception: pass
json.dump(chars, open(f'{web}/assets/chars.json', 'w'))
json.dump(dict(sets={str(i + 1): [[a, pp] for a, pp in s] for i, s in enumerate(sets)}, char_offsets=co, random_actions=rand_actions, rooms=rooms, joins=joins, hs_scripts=hs_scripts, scripts={str(k): v for k, v in scripts.items()}, strings={str(k): v for k, v in strings.items()}), open(f'{web}/assets/world.json', 'w'))
print({k: (v['room'], v['name']) for k, v in chars.items()}, len(scripts), 'scripts', len(sets), 'sets')
