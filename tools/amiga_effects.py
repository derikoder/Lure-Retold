#!/usr/bin/env python3
"""Usage: amiga_effects.py <game/amiga dir> <web/assets/amiga> <work dir>     (after amiga_to_web.py and amiga_all.py)
The sounds that are put together from several samples or played by the Amiga program's own sequences: the catch, the falling bricks, the chute and landing, the laugh and echo of the ending. Adds them to audio.json."""
import json, os, subprocess, sys
src, out, tmp = sys.argv[1:4]; T = os.path.dirname(os.path.abspath(__file__)); os.makedirs(tmp, exist_ok=True)
def ff(*a): subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', *a], check=True)
A = f'{out}/all'; ogg = lambda q: ['-c:a', 'libvorbis', '-q:a', str(q)]
ff('-i', f'{A}/812b_swish2b.ogg', '-i', f'{A}/8127_landheavy2c.ogg', '-i', f'{A}/8127_landheavy2c.ogg', '-filter_complex',
   '[0]volume=0.8[a];[1]adelay=180|180,volume=2.2[b];[2]adelay=200|200,volume=1.0,asetrate=44100*0.7,aresample=44100[c];[a][b][c]amix=inputs=3:normalize=0,alimiter=limit=0.95', *ogg(6), f'{out}/catch.ogg')
subprocess.run([sys.executable, f'{T}/amiga_sfx.py', tmp, '14', '20', 'chute'], check=True)
for a, b in (('14', 'bricks'), ('chute', 'chuteFall'), ('20', 'landing')): ff('-i', f'{tmp}/sfx_{a}.wav', '-ar', '44100', '-ac', '2', *ogg(6), f'{out}/{b}.ogg')
for a, k, b in (('c139_femalaff', .78, 'endLaugh'), ('c13a_femeko10', 1.02, 'endEcho')): ff('-i', f'{A}/{a}.ogg', '-af', f'asetrate={round(44100 * k)},aresample=44100', *ogg(5), f'{out}/{b}.ogg')          # slower and lower, as the Amiga plays them
p = f'{out}/audio.json'; d = json.load(open(p))
d['catch'] = dict(source='swish2b, then landheavy2c twice', loop=False); d['bricks'] = dict(source='effect 14: grating1', loop=False); d['chuteFall'] = dict(source='sequence 96: INS8', loop=False); d['landing'] = dict(source='effect 20: landheavy2c', loop=False)
json.dump(d, open(p, 'w'), indent=1)
