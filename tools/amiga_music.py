#!/usr/bin/env python3
"""Usage: amiga_music.py <out_dir> [sound ...]      (default: every sound that has music data)
Decodes and renders the Amiga version's music. All findings come from reading the 68000 program in Lure-0 (see notes/amiga.md, "Music"):
- Addresses stored in the program's code and tables are 0xC00 lower than where the data sits in our memory image (tools/amiga_mem.py layout): image = stored + 0xC00.
- 16 "sounds" (table at image 0x2764a, 4 bytes each) name the sequence number played on each of the four Paula channels. Sequence numbers index a master table of start addresses (image 0x2768a, 116 longs).
- A sequence is a byte stream: 0x00-0x7f = note (semitone number); 0x80+ = command (jump table of 22 handlers, command byte = 0x80 + 4*index):
    80 v vol   84 x skip   88 loop to start   8c n duration = n * unit   90 hold (wait the last duration)   94 t tempo: unit = 750 // t (global, all channels)   98 N b.. duration = sum * unit
    9c e envelope record (all zero in the data: unused)   a0 a4 x skip   a8 f flags   ac stop   b0 n call sequence n   b4 return   b8 s transpose += s (0 = reset)   bc s transpose = s
    c0 n repeat n times (start)   c4 repeat end   c8 / cc portamento (unused)   d0 i select instrument i   d4 n goto sequence n
- Pitch: period = table[4 * note + transpose] (quarter-semitone steps; one table per octave shift, all one continuous table at image 0x2728a), Paula rate = 3546895 / period.
- Instruments (14-byte records at image 0x2995e): loop flag, loop start, length in words, sample pointer, period table. 54..77 are the INS samples 0x13b..0x152 (loop from byte `loop start`); 0..8 are tiny
  single-cycle waveforms stored in the program; 78..80 are samples on other disks (matched by length).
- The player runs once per tick; 50 ticks a second is assumed (PAL vertical blank; the routine that calls it was not located).
Channels 0 and 3 are mixed left, 1 and 2 right, as Paula does."""
import sys, os, struct, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from amiga_disk import AmigaDisk, parse_8svx
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'build', 'amiga')
S = 0xc00; TICK_HZ = 50; PAULA = 3546895; OUT_HZ = 44100
d0 = AmigaDisk(os.path.join(ROOT, 'Lure-0.adf')); raw = d0.data; r3 = d0.get(3)
mem = bytearray(0x40000); mem[0:len(r3)] = r3; mem[0x1fe00:0x3fe00] = raw[0x1fe00:0x3fe00]
u16 = lambda a: struct.unpack_from('>H', mem, a)[0]; u32 = lambda a: struct.unpack_from('>I', mem, a)[0]
MASTER = [u32(0x2768a + 4 * i) + S for i in range(116)]          # 116 entries: the last eight belong to sounds 5 and 7
SOUND_TABLE = 0x2764a; INS_TABLE = 0x28d5e + S
s8 = lambda b: b - 256 if b >= 128 else b

def all_samples():
    out = {}
    for n in ('Lure-0', 'Lure-a', 'Lure-b', 'Lure-c'):
        d = AmigaDisk(os.path.join(ROOT, n + '.adf'))
        for rid in d.order:
            b = d.get(rid)
            if b[:2] == b'BB' and b[2:6] == b'FORM':
                try: out[(n, rid)] = parse_8svx(b)
                except Exception: pass
    return out
SAMPLES = all_samples()

def instrument(n):
    a = INS_TABLE + 14 * n; loop, lstart, words = struct.unpack_from('>HHH', mem, a); ptr = u32(a + 6); ptab = u32(a + 10) + S
    if ptr:                                                        # a waveform stored in the program
        data = np.frombuffer(bytes(mem[ptr + S: ptr + S + 2 * words]), dtype=np.int8).astype(np.float32) / 128
    else:
        sid = 0x13b + (n - 54) if 54 <= n <= 77 else None
        cands = [s for (disk, rid), s in SAMPLES.items() if len(s['body']) == 2 * words and (sid is None or rid == sid or disk != 'Lure-0')] if True else []
        if sid is not None:
            c = [s for (disk, rid), s in SAMPLES.items() if disk == 'Lure-0' and rid == sid]; cands = c or cands
        data = np.frombuffer(cands[0]['body'], dtype=np.int8).astype(np.float32) / 128 if cands else np.zeros(2 * words, np.float32)
    return dict(loop=(loop == 0xffff), lstart=lstart, data=data, ptab=ptab)
_ins = {}
def get_ins(n):
    if n not in _ins: _ins[n] = instrument(n)
    return _ins[n]

class Chan:
    def __init__(self, start):
        self.start = start; self.pc = start; self.stack = []; self.loops = []; self.cnt = 0; self.dur = 0; self.vol = 0; self.ins = 0; self.tr = 0; self.alive = True; self.looped = False

def simulate(seqs, max_ticks=60 * TICK_HZ, stop_on_loop=True):
    """Run the four channels tick by tick. Returns per-channel note lists (start_tick, instrument, period, volume) and the tick at which the tune loops or ends."""
    ch = [Chan(MASTER[q]) if q < 116 and MASTER[q] > 0xc00 else None for q in seqs]
    unit = [3]; notes = [[] for _ in ch]; end_tick = None; ended = [False] * 4
    for tick in range(max_ticks):
        for ci in range(3, -1, -1):
            c = ch[ci]
            if c is None or not c.alive: continue
            if c.cnt > 0: c.cnt -= 1;
            if c.cnt > 0: continue
            while c.alive:                                          # fetch until something takes time
                b = mem[c.pc]; c.pc += 1
                if b < 0x80:
                    n = get_ins(c.ins); idx = 4 * b + c.tr
                    per = u16(n['ptab'] + 2 * idx) if 0 <= idx < 600 else 0
                    notes[ci].append((tick, c.ins, per, c.vol & 0x3f)); c.cnt = c.dur; break
                if b == 0x80: c.vol = mem[c.pc]; c.pc += 1
                elif b in (0x84, 0xa0, 0xa4, 0xa8, 0xc8): c.pc += 1
                elif b == 0x88:
                    c.looped = True; c.pc = c.start
                    if stop_on_loop: ended[ci] = True; c.alive = False; break
                elif b == 0x8c: c.dur = mem[c.pc] * unit[0]; c.pc += 1
                elif b == 0x90: c.cnt = c.dur; break
                elif b == 0x94: unit[0] = max(750 // max(mem[c.pc], 1), 1); c.pc += 1
                elif b == 0x98:
                    n = mem[c.pc]; c.pc += 1; c.dur = sum(mem[c.pc:c.pc + n]) * unit[0]; c.pc += n
                elif b == 0x9c: c.pc += 1
                elif b == 0xac: c.alive = False; ended[ci] = True; c.cnt = 0; break
                elif b == 0xb0: n = mem[c.pc]; c.pc += 1; c.stack.append(c.pc); c.pc = MASTER[n]
                elif b == 0xb4:
                    if not c.stack: c.alive = False; break
                    c.pc = c.stack.pop()
                elif b == 0xb8:
                    s = s8(mem[c.pc]); c.pc += 1; c.tr = 0 if s == 0 else c.tr + s
                elif b == 0xbc: c.tr = s8(mem[c.pc]); c.pc += 1
                elif b == 0xc0: n = mem[c.pc]; c.pc += 1; c.loops.append([c.pc, n])
                elif b == 0xc4:
                    if c.loops:
                        L = c.loops[-1]; L[1] -= 1
                        if L[1] > 0: c.pc = L[0]
                        else: c.loops.pop()
                elif b == 0xcc: pass
                elif b == 0xd0: c.ins = mem[c.pc]; c.pc += 1
                elif b == 0xd4: n = mem[c.pc]; c.pc += 1; c.pc = MASTER[n]
                else: c.alive = False; break
        if all((c is None) or (not c.alive and c.cnt == 0) for c in ch):
            end_tick = tick; break
    return ch, notes, (end_tick if end_tick is not None else max_ticks)

def render(notes, total_ticks, tail=1.5):
    n = int((total_ticks / TICK_HZ + tail) * OUT_HZ); left = np.zeros(n, np.float32); right = np.zeros(n, np.float32)
    for ci, ev in enumerate(notes):
        out = left if ci in (0, 3) else right
        for k, (t0, ins, per, vol) in enumerate(ev):
            if per < 60: continue
            a = int(t0 / TICK_HZ * OUT_HZ); b = int(ev[k + 1][0] / TICK_HZ * OUT_HZ) if k + 1 < len(ev) else n
            if b <= a: continue
            I = get_ins(ins); data = I['data']; L = len(data)
            if L < 2: continue
            pos = np.arange(b - a) * (PAULA / per / OUT_HZ)
            if I['loop'] and I['lstart'] < L:
                ls = I['lstart']; pos = np.where(pos >= ls, ls + (pos - ls) % (L - ls), pos)
                idx = pos.astype(np.int64)
            else:
                idx = pos.astype(np.int64)
            ok = idx < L; seg = np.zeros(b - a, np.float32); seg[ok] = data[idx[ok]]
            out[a:b] += seg * (vol / 64.0) * 0.5
    peak = max(np.abs(left).max(), np.abs(right).max(), 1e-6)
    return np.stack([left, right], 1) * (0.85 / peak)

def sound_seqs(n): return list(mem[SOUND_TABLE + 4 * n: SOUND_TABLE + 4 * n + 4])

def write_wav(path, stereo):
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(OUT_HZ); w.writeframes((np.clip(stereo, -1, 1) * 32767).astype('<i2').tobytes())

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    args = sys.argv[2:]; ticks = int(args[args.index('--ticks') + 1]) if '--ticks' in args else 60 * TICK_HZ; args = args[:args.index('--ticks')] if '--ticks' in args else args          # --ticks: play on for longer than a minute
    sounds = [int(x) for x in args] or [1, 2, 3, 4, 5, 6, 7] + list(range(8, 16))
    for n in sounds:
        seqs = sound_seqs(n)
        if all(q >= 116 or MASTER[q] <= 0xc00 for q in seqs): print('sound', n, 'has no sequences'); continue
        ch, notes, end = simulate(seqs, max_ticks=ticks); st = render(notes, end)
        write_wav(f'{out}/sound{n:02d}.wav', st)
        print(f'sound {n:2d}: seqs {seqs}  {end / TICK_HZ:6.1f} s  notes/channel {[len(x) for x in notes]}  loops {[bool(c and c.looped) for c in ch]}')
