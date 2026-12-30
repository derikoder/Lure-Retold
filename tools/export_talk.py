#!/usr/bin/env python3
"""Usage: export_talk.py <game_dir> <web_dir> -> web/assets/talk.json
Conversation data (resources 0x3f11 header, 0x3f12 data; ScummVM Resources ctor / TalkData / talkAnimHandler):
 headers: {characterId: [talk record id per game-wide talk index]}; give: [record ids for 'Give' conversations];
 records: {id: {entries: [[preSeq, descId, postSeq]...], responses: [[preSeq, descId, postSeq]...]}}; strings: every string id used; scripts: every sequence they run."""
import sys, os, json, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scripts as SC
from lure_strings import Strings
game, web = sys.argv[1:3]
S = Strings(game); L = SC.L
hd = L.get(0x3f11); heads = {}; p = 0
while struct.unpack_from('<H', hd, p)[0] != 0xffff:
    cid, off = struct.unpack_from('<HH', hd, p); p += 4
    lst = []; q = off
    while struct.unpack_from('<H', hd, q)[0] != 0xffff: lst.append(struct.unpack_from('<H', hd, q)[0]); q += 2
    heads[cid] = lst
d = L.get(0x3f12); NUM_GIVE = 6
give = list(struct.unpack_from(f'<{NUM_GIVE}H', d, 0)); base = NUM_GIVE * 2
recs = {}; p = base
while struct.unpack_from('<H', d, p)[0] != 0xffff:
    rid, loff, roff = struct.unpack_from('<HHH', d, p); p += 6
    def lst(o):
        out = []; q = base + o
        while struct.unpack_from('<H', d, q)[0] != 0xffff: out.append(list(struct.unpack_from('<HHH', d, q))); q += 6
        return out
    recs[rid] = dict(entries=lst(loff), responses=lst(roff))
strings, scripts = {}, {}
def addstr(i):
    try: strings[i] = S.get(i)
    except Exception: pass
def addscr(o):
    if o and o not in scripts:
        try: scripts[o] = SC.ops1(o)
        except Exception: return
        pushes = []
        for x in scripts[o]:
            if x['op'] == 'PUSH': pushes.append(x['p'])
            if x['op'] == 'EXEC' and x.get('name') == 'ADD_DELAYED_SCRIPT' and pushes: addscr(pushes[-1])          # a conversation can start a script later (the barrel sequence): export it too
for rid, r in recs.items():
    for e in r['entries']:
        addscr(e[0] & 0x3fff); addstr(e[1] & 0x3fff)
        if e[2] & 0x8000: addscr(e[2] & 0x7fff)
    for e in r['responses']:
        addscr(e[0])
        if e[1] & 0x8000: addscr(e[1] & 0x7fff)
        else: addstr(e[1])
        if e[2] not in (0xffff,) and e[2] & 0x8000: addscr(e[2] & 0x7fff)
# strings used by the scripts those conversations run
for ops in list(scripts.values()):
    pushes = []
    for o in ops:
        if o['op'] == 'PUSH': pushes.append(o['p'])
        if o['op'] == 'EXEC' and o.get('name') in ('DISPLAY_DIALOG', 'SET_CHAR_SPEAKING_TO_ITSELF', 'START_SPEAKING', 'DISPLAY_MESSAGE', 'SET_TALKING', 'DISPLAY_MESSAGE_2', 'SET_HOTSPOT_NAME', 'SET_HOTSPOT_DESC'):
            for k in pushes[-3:]:
                if k < 0x2000: addstr(k)
json.dump(dict(headers={str(k): v for k, v in heads.items()}, give=give, records={str(k): v for k, v in recs.items()}, strings={str(k): v for k, v in strings.items()},
               scripts={str(k): v for k, v in scripts.items()}), open(f'{web}/assets/talk.json', 'w'))
print(len(recs), 'records,', len(strings), 'strings,', len(scripts), 'scripts')
