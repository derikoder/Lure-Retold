#!/usr/bin/env python3
"""Usage: amiga_sfx.py <out_dir> [effect ...]      (default: all 66, plus "chute")
Renders the Amiga version's sound effects exactly as its program plays them (see notes/amiga.md, "Sound effects").
- Effect table at image 0x25a82, 6 bytes each: sequence, instrument, entry of the sample directory (image 0x29e74, 10-byte records: resource id .. size to load).
- The sequence (same language as the music, tools/amiga_music.py) gives note, volume, length and whether it repeats; the instrument gives the loop.
- The chute film starts sequence 96 directly (program 0x19c84-0x19cc0): the sample INS8 (disk 2, 0x416b), a note every 0.12 s falling by a semitone, 53 of them, then 1.8 s on the lowest."""
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import amiga_music as am
am.MASTER = [am.u32(0x2768a + 4 * i) + am.S for i in range(134)]
TABLE, DIRECTORY, OVER = 0x25a82, 0x29e74, 8
def effect(n): return tuple(am.u16(TABLE + 6 * n + k) for k in (0, 2, 4))
def sample(entry):
    rid, size = am.u16(DIRECTORY + 10 * entry), am.u16(DIRECTORY + 10 * entry + 8)
    disk = {0: 'Lure-0', 1: 'Lure-a', 2: 'Lure-b', 3: 'Lure-c'}[rid >> 14]
    return rid, np.frombuffer(am.SAMPLES[(disk, rid)]['body'], dtype=np.int8)[:size - 0x68].astype(np.float32) / 128      # the loader reads `size` bytes: some samples are cut short on purpose
def notes(seq, seconds):
    c = am.Chan(am.MASTER[seq]); unit = 3; out = []; t = 0
    while t < seconds * am.TICK_HZ:
        b = am.mem[c.pc]; a = am.mem[c.pc + 1]; c.pc += 1
        if b < 0x80: out.append((t, c.ins, am.u16(am.get_ins(c.ins)['ptab'] + 2 * (4 * b + c.tr)), c.vol & 0x3f)); t += c.dur
        elif b == 0x80: c.vol = a; c.pc += 1
        elif b == 0x88: c.pc = c.start; c.looped = True
        elif b == 0x8c: c.dur = a * unit; c.pc += 1
        elif b == 0x90: t += c.dur
        elif b == 0x94: unit = 750 // a; c.pc += 1
        elif b == 0xac: break
        elif b == 0xb8: c.tr = 0 if a == 0 else c.tr + am.s8(a); c.pc += 1
        elif b == 0xbc: c.tr = am.s8(a); c.pc += 1
        elif b == 0xd0: c.ins = a; c.pc += 1
        elif b in (0x84, 0x9c, 0xa0, 0xa4, 0xa8): c.pc += 1
        else: raise ValueError(f'command {b:#x} in sequence {seq}')
    return out, t, c.looped
def render(seq, data, seconds=6):
    """Mono, full volume (64) = 1.0. The sample is held between steps as Paula does, then band-limited to the output rate."""
    ev, end, looped = notes(seq, seconds); n = int(end / am.TICK_HZ * am.OUT_HZ); out = np.zeros(n * OVER, np.float32)
    for k, (t0, ins, per, vol) in enumerate(ev):
        I = am.get_ins(ins); a = int(t0 / am.TICK_HZ * am.OUT_HZ) * OVER; b = int(ev[k + 1][0] / am.TICK_HZ * am.OUT_HZ) * OVER if k + 1 < len(ev) else n * OVER
        p = (np.arange(b - a) * (am.PAULA / per / am.OUT_HZ / OVER)).astype(np.int64); L = min(len(data), 2 * am.u16(am.INS_TABLE + 14 * ins + 4))
        if I['loop']: p = np.where(p >= L, I['lstart'] + (p - I['lstart']) % max(L - I['lstart'], 1), p)
        ok = p < L; out[a:b][ok] = data[p[ok]] * vol / 64
    f = np.fft.rfft(out); hz = np.fft.rfftfreq(len(out), 1 / (am.OUT_HZ * OVER)); f *= (hz < am.OUT_HZ * .47)
    f /= 1 + 1j * hz / 4400                                                                              # the A500's fixed output filter (one RC stage, about 4.4 kHz)
    return np.fft.irfft(f, len(out))[::OVER].astype(np.float32), ev, looped
def get(n):
    if n == 'chute': return (96, 'INS8') + render(96, sample(87)[1], 20)
    q, _, d = effect(int(n)); rid, data = sample(d); return (q, f'{rid:04x}') + render(q, data)
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for n in sys.argv[2:] or [*range(66), 'chute']:
        try: q, rid, y, ev, looped = get(n)
        except Exception as e: print(n, 'skipped:', repr(e)[:80]); continue
        am.write_wav(f'{out}/sfx_{n}.wav', np.stack([y, y], 1) * .9)
        print(f'{n}: sequence {q}, sample {rid}, {len(y) / am.OUT_HZ:.2f} s, notes {len(ev)}, first rate {am.PAULA / ev[0][2]:.0f} Hz vol {ev[0][3]}{", repeats" if looped else ""}')
