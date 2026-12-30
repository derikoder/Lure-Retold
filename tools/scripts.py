#!/usr/bin/env python3
"""Usage: scripts.py <room> [game_dir]  -- dump a room's hotspot action tables and disassemble every script they reach.
Needs build/lure.dat (made from Lure.exe by third_party/create_lure). Formats from ScummVM engines/lure/scripts.cpp."""
import struct, sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from luredat import LureDat
from lure_strings import Strings

L = LureDat(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'build', 'lure.dat'))
HS = '<HHHHIHHBBHHHHHHHHhHbbHHHHHHHHHHBB'
HSZ = struct.calcsize(HS)
class STR: get = staticmethod(lambda i: '')
FIELDS = {0: 'ROOM_NUMBER', 1: 'CHARACTER_HOTSPOT_ID', 2: 'USE_HOTSPOT_ID', 3: 'ACTIVE_HOTSPOT_ID', 4: 'SEQUENCE_RESULT',
          5: 'GENERAL', 6: 'GIVE_TALK_INDEX', 7: 'NEW_ROOM_NUMBER', 8: 'OLD_ROOM_NUMBER', 9: 'CELL_DOOR_STATE', 10: 'TORCH_HIDE',
          15: 'PRISONER_DEAD', 18: 'BOTTLE_FILLED', 19: 'TALK_INDEX', 20: 'SACK_CUT', 76: 'ROOM_EXIT_ANIMATION', 82: 'AREA_FLAG'}
OPS = ['ABORT', 'ADD', 'SUB', 'MUL', 'DIV', 'EQ', 'NE', 'LT', 'GT', 'LTE', 'GTE', 'AND', 'OR', 'LAND', 'LOR', 'GET_FIELD',
       'SET_FIELD', 'PUSH', 'CALL', 'EXEC', 'END', 'JZ', 'JMP', 'ABORT2', 'ABORT3', 'RANDOM']
METHODS = ["ACTIVATE_HOTSPOT", "SET_HOTSPOT_SCRIPT", "ADD_SOUND2", "SET_HOTSPOT_FLAG_MASK", "CLEAR_SEQUENCE_DELAY_LIST",
 "DEACTIVATE_HOTSPOT_SET", "DEACTIVATE_HOTSPOT", "RESET_PATHFINDER", "ADD_DELAYED_SCRIPT", "KILL_SOUND", "IS_CHARACTER_IN_ROOM",
 "SET_HOTSPOT_DESC", "SET_HOTSPOT_NAME", "ADD_SOUND", "ENDGAME_SEQUENCE", "SETUP_PIG_FIGHT", "DISPLAY_DIALOG", "SETUP_SKORL_FIGHT",
 "REMOTE_ROOM_VIEW_SETUP", "SET_CHAR_SPEAKING_TO_ITSELF", "CHECK_CELL_DOOR", "PLAY_MUSIC", "IS_DOOR_BLOCKED", "IS_SKORL_IN_CELL",
 "PUSH_BRICKS", "CHARACTER_CHANGE_ROOM", "PAUSE_RATPOUCH", "SET_BLOCKING_HOTSPOT_SCRIPT", "DECREMENT_INVENTORY_ITEMS", "SET_TALKING",
 "SET_ACTION_CTR", "START_SPEAKING", "DISABLE_HOTSPOT", "CUT_SACK", "INCREASE_GROATS", "ENABLE_HOTSPOT", "DISPLAY_MESSAGE_2",
 "START_OIL_BURNER", "TRANSFORM_PLAYER", "JAIL_CLOSE", "CHECK_DROPPED_DESC", "MAKE_GOEWIN_FOLLOW", "CLOSE_DOOR", "FIX_GOEWIN", "OPEN_DOOR",
 "NPC_WAIT", "BRENDA_BODGE", "DISPLAY_MESSAGE", "SET_NEW_ACTION_SUPPORT_DATA", "SET_ACTION_SUPPORT_DATA", "GIVE_PLAYER_ITEM",
 "DECREASE_GROATS", "MAKE_GOEWIN_WORK", "MOVE_CHAR_TO_PLAYER", "SET_VILLAGE_SKORL_TICK_PROC", "FREE_GOEWIN", "BARMAN_SERVE", "GET_GROATS",
 "CHECK_HAS_BOOK", "ENABLE_GARGOYLE_TALK", "NORMAL_GOEWIN", "KILL_PLAYER", "ANIMATION_LOAD", "ADD_ACTIONS", "RANDOM_TO_GENERAL",
 "CHECK_CELL_DOOR2", "CHECK_SOUND"]
VERBS = {1: 'GET', 3: 'PUSH', 4: 'PULL', 5: 'OPERATE', 6: 'OPEN', 7: 'CLOSE', 8: 'LOCK', 9: 'UNLOCK', 10: 'USE', 11: 'GIVE', 12: 'TALK_TO',
         13: 'TELL', 14: 'BUY', 15: 'LOOK', 16: 'LOOK_AT', 17: 'LOOK_THROUGH', 18: 'ASK', 20: 'DRINK', 21: 'STATUS', 22: 'GO_TO', 23: 'RETURN',
         24: 'BRIBE', 25: 'EXAMINE'}

def hotspots():
    d = L.get(0x3f07); out = []; p = 0
    while struct.unpack_from('<H', d, p)[0] != 0xffff:
        f = struct.unpack_from(HS, d, p); p += HSZ
        k = ('id name desc desc2 actions act_off room layer load_flag load_off sx sy w h wc hc ycor wx wy tx ty color anim hs_script '
             'talk_script tick tick_timeout tick_script npc_sched char_mode delay flags hdr').split()
        out.append(dict(zip(k, f)))
    return out

def action_lists():
    d = L.get(0x3f10); r = {}; p = 0
    while struct.unpack_from('<H', d, p)[0] != 0xffff:
        rid, off = struct.unpack_from('<HH', d, p); p += 4
        n, = struct.unpack_from('<H', d, off)
        r[rid] = [(d[off + 2 + i * 3], struct.unpack_from('<H', d, off + 3 + i * 3)[0]) for i in range(n)]
    return r

def message(speaker, mid, S):
    """Hotspot::showMessage: look up message id for a speaking hotspot in resource 0x3f0f -> string id / talk id."""
    d = L.get(0x3f0f); mid &= 0x7fff; hdr_end, = struct.unpack_from('<H', d, 2); i = 0
    while i < hdr_end and struct.unpack_from('<H', d, i)[0] != speaker: i += 4
    if i == hdr_end: return 'puzzled (no message set)'
    p, = struct.unpack_from('<H', d, i + 2); val = None
    while True:
        a, = struct.unpack_from('<H', d, p)
        if a == 0xffff: val = 0x8c4; break
        if struct.unpack_from('<H', d, p + 2)[0] == mid: val = a; break
        p += 4
    if val == 0x76: return 'puzzled bubble'
    if val == 0x120: return 'exclamation bubble'
    if val >= 0x8000: return f'text {val & 0x7fff}: ' + repr(S.get(val & 0x7fff))
    return f'conversation {val:#x}'

def dis1(off, seen=None):
    """Disassemble a 'script 1' sequence (stack bytecode in resource 0x3f0c)."""
    s = L.get(0x3f0c); lines = []; start = off; pending = []
    while True:
        a = off; op = s[off]; off += 1; has = op & 1; op >>= 1; par = None
        if has: par = struct.unpack_from('<H', s, off)[0]; off += 2
        name = OPS[op] if op < len(OPS) else f'?{op}'
        txt = name
        if par is not None:
            if op in (15, 16): txt += f' {FIELDS.get(par >> 1, "field%d" % (par >> 1))}'
            elif op == 19: txt += f' {METHODS[par] if par < len(METHODS) else par}'
            elif op in (21, 22): txt += f' {off + (par - 65536 if par > 32767 else par):#06x}'
            elif op == 18: txt += f' {par:#06x}'
            else: txt += f' {par}'
        lines.append(f'  {a:#06x}: {txt}')
        if op == 17: last_push = par
        if op == 19 and METHODS[par] == 'DISPLAY_DIALOG': lines[-1] += f'    ; "{STR.get(last_push)}"'
        if op == 20 or op in (0, 23, 24):
            if op == 20 and off < len(s) and False: pass
            break
    return lines

def ops1(off):
    """Structured version of dis1: list of dicts, continues past END while forward jumps still target later code."""
    s = L.get(0x3f0c); ops = []; maxj = off
    while True:
        a = off; op = s[off]; off += 1; has = op & 1; op >>= 1; par = None
        if has: par = struct.unpack_from('<H', s, off)[0]; off += 2
        o = dict(a=a, op=OPS[op] if op < len(OPS) else f'?{op}')
        if par is not None:
            if op in (21, 22): par = off + (par - 65536 if par > 32767 else par); maxj = max(maxj, par)
            if op == 19: o['name'] = METHODS[par] if par < len(METHODS) else str(par)
            if op in (15, 16): o['name'] = FIELDS.get(par >> 1, f'field{par >> 1}'); par = par >> 1
            o['p'] = par
        ops.append(o)
        if op == 18 and par is not None: o['call'] = True
        if op in (0, 23, 24) or (op == 20 and off > maxj):
            have = {x['a'] for x in ops}                       # follow CALL targets so subroutines are part of the exported script
            for c in [x['p'] for x in ops if x.get('call')]:
                if c not in have:
                    sub = ops1(c); ops.extend(x for x in sub if x['a'] not in have); have |= {x['a'] for x in sub}
            return ops

def dis2(off):
    """Disassemble a hotspot animation script (resource 0x3f0d): int16 words, negatives = opcodes."""
    s = L.get(0x3f0d); lines = []; names = {-1: 'FRAME_CTR', -2: 'POSITION', -3: 'CHANGE_POS', -4: 'UNLOAD', -5: 'DIMENSIONS', -6: 'JUMP',
                                            -7: 'ANIMATION', -8: 'PLAY_SOUND', -9: 'STOP_SOUND', -10: 'ACTIONS'}
    nargs = {-1: 1, -2: 2, -3: 2, -4: 0, -5: 2, -6: 1, -7: 1, -8: 2, -9: 1, -10: 2}
    seen = set()
    while off not in seen:
        seen.add(off); a = off; w, = struct.unpack_from('<h', s, off); off += 2
        if w in names:
            args = [struct.unpack_from('<h', s, off + 2 * i)[0] for i in range(nargs[w])]; off += 2 * nargs[w]
            lines.append(f'  {a:#06x}: {names[w]} {args}')
            if w == -4: break
            if w == -6: off = args[0] & 0xffff
        else:
            lines.append(f'  {a:#06x}: FRAME {w}')
    return lines

if __name__ == '__main__':
    room = int(sys.argv[1]); game = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'build/dos')
    S = Strings(game); STR.get = S.get; al = action_lists(); hs = [h for h in hotspots() if h['room'] == room]
    for h in hs:
        print(f"\n== hotspot {h['id']:#06x} '{S.get(h['name'])}'  actions={h['actions']:#010x} act_off={h['act_off']:#06x} tick={h['tick']} "
              f"load_flag={h['load_flag']} load_off={h['load_off']:#06x} hs_script={h['hs_script']:#06x} anim={h['anim']:#06x}")
        if h['load_flag'] and h['load_off'] < 0xffff: print(' on-load script', hex(h['load_off'])); print('\n'.join(dis1(h['load_off'])))
        if h['hs_script'] != 0xffff and h['id'] < 0x7530: print(' anim script'); print('\n'.join(dis2(h['hs_script'])))
        for verb, so in al.get(h['act_off'], []):
            if so >= 0x8000: print(f" action {VERBS.get(verb, verb)} -> message {so & 0x7fff}: {message(0x3e8, so, S)}"); continue
            print(f" action {VERBS.get(verb, verb)} -> script {so:#06x}"); print('\n'.join(dis1(so)))

def ops2(off):
    """Structured hotspot-animation script: list of {a, op, args}; frame numbers are op 'FRAME' with args [n]. Follows to the first UNLOAD/loop."""
    s = L.get(0x3f0d); names = {-1: 'FRAME_CTR', -2: 'POSITION', -3: 'CHANGE_POS', -4: 'UNLOAD', -5: 'DIMENSIONS', -6: 'JUMP', -7: 'ANIMATION',
                                -8: 'PLAY_SOUND', -9: 'STOP_SOUND', -10: 'ACTIONS'}
    nargs = {-1: 1, -2: 2, -3: 2, -4: 0, -5: 2, -6: 1, -7: 1, -8: 2, -9: 1, -10: 2}
    out = []; todo = [off]; seen = set()
    while todo:
        o = todo.pop()
        while o not in seen:
            seen.add(o); a = o; w, = struct.unpack_from('<h', s, o); o += 2
            if w in names:
                args = [struct.unpack_from('<h', s, o + 2 * i)[0] for i in range(nargs[w])]; o += 2 * nargs[w]
                out.append(dict(a=a, op=names[w], args=args))
                if w == -4: break
                if w == -6: todo.append(args[0] & 0xffff); break
            else: out.append(dict(a=a, op='FRAME', args=[w]))
    return sorted(out, key=lambda x: x['a'])

# ---- NPC schedules (resource 0x3f06) ----
NPC_PARAMS = [0, 1, 0, 1, 1, 1, 1, 1, 1, 1, 2, 2, 1, 1, 1, 1, 1, 1, 2, 0, 1, 0, 1, 1, 1, 1, 0, 0, 2, 1, 1, 0, 0, 1, 1, 2, 2, 5, 2, 2, 1]
NPC_NAMES = {1: 'GET', 3: 'PUSH', 4: 'PULL', 5: 'OPERATE', 6: 'OPEN', 7: 'CLOSE', 8: 'LOCK', 9: 'UNLOCK', 10: 'USE', 11: 'GIVE', 12: 'TALK_TO', 13: 'TELL',
             14: 'BUY', 15: 'LOOK', 16: 'LOOK_AT', 17: 'LOOK_THROUGH', 18: 'ASK', 20: 'DRINK', 21: 'STATUS', 22: 'GO_TO', 23: 'RETURN', 24: 'BRIBE', 25: 'EXAMINE',
             28: 'SET_ROOM_AND_OFFSET', 29: 'TALK_TO_PLAYER', 30: 'EXEC_SCRIPT', 31: 'RESET_PAUSED_LIST', 32: 'SET_RAND_DEST', 33: 'WALKING_CHECK',
             34: 'SET_SUPPORT_OFFSET', 35: 'SUPPORT_OFFSET_COND', 36: 'DISPATCH_ACTION', 37: 'TALK_NPC_TO_NPC', 38: 'PAUSE', 39: 'START_TALKING', 40: 'JUMP_ADDRESS'}

def schedules():
    """Returns list of schedule sets (1-based id = index+1); each a list of (action, params). Schedule id of a hotspot = (set<<10)|instr."""
    d = L.get(0x3f06); p = 0
    while struct.unpack_from('<H', d, p)[0] != 0xffff: p += 2
    p += 2
    while struct.unpack_from('<H', d, p)[0] != 0xffff:   # random action sets: room, details, ids...
        n = struct.unpack_from('<H', d, p + 2)[0] & 0xff; p += 4 + 2 * n
    offs = []
    while True:
        p += 2; o = struct.unpack_from('<H', d, p)[0]
        if o == 0xffff: break
        offs.append(o)
    sets = []
    for o in offs:
        ins = []
        while True:
            a, = struct.unpack_from('<H', d, o)
            if a == 0: break
            n = NPC_PARAMS[a]; ins.append((NPC_NAMES.get(a, a), list(struct.unpack_from(f'<{n}H', d, o + 2)))); o += 2 + 2 * n
        sets.append(ins)
    return sets
