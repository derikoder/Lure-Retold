#!/usr/bin/env python3
"""Usage: render_intro_soundtrack.py <intro_dir>      (web/assets/intro)
Writes the introduction's two soundtracks, each one file with the four tunes at their places; web/intro.js shows the pictures by the position of this file, like a video.
- soundtrack_amiga.ogg: Amiga sounds 1-4 (amiga_music.py) at the times measured in a recording of the Amiga game (notes/intro.md). Sound 1 is lowered to its level there.
- soundtrack_adlib.ogg: the DOS AdLib tracks music0..3.ogg at the DOS program's times.
Second 0 is the start of the first tune. After changing a time here, change the picture times in web/intro.js (INTRO_FILM) to match."""
import sys, os, subprocess, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import amiga_music as am
out = sys.argv[1]; HZ = 44100
AMIGA = dict(starts=[0.0, 39.60, 69.28, 120.80], stop=157.81, end=162.0, gain=[0.57, 1, 1, 1], fade=[0, 0, 0, 0])
ADLIB = dict(starts=[0.0, 32.60, 81.20, 116.80], stop=None, end=214.0, gain=[1, 1, 1, 1], fade=[2.8, 0, 0, 0], ends=[30.60, 81.20, 116.80, None])

def amiga(n):
    ch, notes, end = am.simulate(am.sound_seqs(n + 1), max_ticks=400 * am.TICK_HZ); return am.render(notes, end, tail=0.0)
def adlib(n):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{out}/music{n}.ogg', '-ac', '2', '-ar', str(HZ), '-f', 's16le', '-'], check=True, capture_output=True).stdout
    return np.frombuffer(raw, '<i2').reshape(-1, 2).astype(np.float32) / 32768

for name, S, tune in (('amiga', AMIGA, amiga), ('adlib', ADLIB, adlib)):
    if name == 'adlib' and not os.path.exists(f'{out}/music0.ogg'): continue                # the DOS tunes are not made by this project's build; the game plays the Amiga's
    mix = np.zeros((int(S['end'] * HZ), 2), np.float32); ends = S.get('ends') or S['starts'][1:] + [S['stop']]
    for n in range(4):
        x = tune(n) * S['gain'][n]; a = round(S['starts'][n] * HZ); b = min(len(mix), a + len(x), round(ends[n] * HZ) if ends[n] else len(mix)); x = x[:b - a].copy()
        k = min(len(x), 220); x[-k:] *= np.linspace(1, 0, k)[:, None]                      # 5 ms, so that the cut does not click
        if S['fade'][n]:                                                                    # the DOS fade: the volume halves every 0.4 s
            f = int(S['fade'][n] * HZ); x[-f:] *= (0.5 ** (np.arange(f) // int(.4 * HZ) + 1))[:, None]
        mix[a:b] += x
        print(f'{name}: sound {n + 1} from {a / HZ:.2f} to {b / HZ:.2f} s')
    wav = f'{out}/soundtrack_{name}.wav'; am.write_wav(wav, mix)
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', wav, '-c:a', 'libvorbis', '-q:a', '4', wav[:-3] + 'ogg'], check=True); os.remove(wav)
