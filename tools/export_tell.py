#!/usr/bin/env python3
"""Usage: export_tell.py <game_dir> <out.json>
Data the original's Tell menus filter on (ScummVM engines/lure/menu.cpp PopupMenu::ShowItems): per room the action mask (bit 21 = Go to), flags (0x80 found, 0x20 excluded from menus) and header flags
(era groups 1 cell, 2 town, 4 caves, 8 castle, matched with the mask set by script op SET_HOTSPOT_FLAG_MASK); per hotspot the action mask (bit n = action n+1), flags (0x10 only when in the same room), header flags and home room."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room import parse_room
from hotspots import all_hotspots
exe = open(f'{sys.argv[1]}/Lure.exe', 'rb').read()
rooms = {}
for n in range(1, 53):
    try: r, _ = parse_room(exe, n)
    except SystemExit: continue
    a = int(r['actions'], 16)
    rooms[n] = dict(mask=a & 0xfffffff, flags=(a >> 24) & 0xf0, hdr=r['hdr_flags'])
hs = {}
for h in all_hotspots(exe):
    a = int(h['actions'], 16)
    hs[h['id']] = dict(mask=a & 0xfffffff, flags=(a >> 24) & 0xf0, hdr=h['hdr_flags'], room=h['room'], name_id=h['name_id'])
json.dump(dict(rooms=rooms, hs=hs), open(sys.argv[2], 'w'), separators=(',', ':'))
print(len(rooms), 'rooms', len(hs), 'hotspots')
