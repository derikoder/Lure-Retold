#!/usr/bin/env python3
"""Usage: amiga_to_web.py <game/amiga dir> <web/assets/amiga>
Converts the Amiga 8SVX samples used by room 1 / 4 to OGG, named like the engine's sfx names, and writes audio.json.
Mapping is by the sample names stored in the disks (Audio Master II exports): drip1, flames1d, doropen1b, dorsqweeclose1b, squeeek2, unlock."""
import sys, os, json, wave, subprocess, tempfile
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from amiga_disk import AmigaDisk, parse_8svx

# engine name -> (disk file, resource id, mode, note)
MAP = {
    'drip':        ('Lure-a', 0x411b, 'once', 'drip1'),
    'fire':        ('Lure-a', 0x4171, 'loop', 'flames1d: 236-sample attack dropped, 15256-sample sustain loops'),
    'distantFire': ('Lure-a', 0x4171, 'loop', 'flames1d (room 4 plays it at descriptor volume 4/128)'),
    'rat':         ('Lure-a', 0x411c, 'once', 'squeeek2'),
    'doorOpen':    ('Lure-a', 0x4119, 'once', 'doropen1b'),
    'doorClose':   ('Lure-a', 0x4120, 'once', 'rolslam1b (door slam; plays when the door reaches its closed frame)'),
    'doorSqueak':  ('Lure-a', 0x411a, 'trim:5854', 'dorsqweeclose1b truncated to the 5958 bytes the game loads (the cut tail is a thud); hinge squeak while the door moves'),
    'bolt':        ('Lure-a', 0x411d, 'once', 'unlock'),
    'rack':        ('Lure-a', 0x4172, 'once', 'rak1 (the rack creaking; whole sample, 0.34 s)'),
    'thunder':     ('Lure-a', 0x4118, 'once', 'thunder3 (window lightning; Amiga only)'),
    # 'catch' is built by hand: swish2b + landheavy2c layered (see audio.json), not generated here
}
src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True); meta = {}
disks = {}
for name, (disk, rid, mode, note) in MAP.items():
    d = disks.setdefault(disk, AmigaDisk(os.path.join(src, disk + '.adf')))
    s = parse_8svx(d.get(rid)); body = np.frombuffer(s['body'], dtype=np.int8).astype(np.float32)
    info = dict(source=note, resource=hex(rid), disk=d.disk_no, rate=s['rate'], loop=(mode == 'loop'))
    if mode.startswith('trim:'): body = body[:int(mode.split(':')[1])]
    if mode == 'loop':
        body = body[s['oneshot']:]                                        # sustain part only
        info['loop_seam_jump'] = round(float(abs(body[0] - body[-1])) / 128, 3)
    wav = tempfile.mktemp(suffix='.wav')
    with wave.open(wav, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(s['rate'])
        w.writeframes((body * 256).clip(-32768, 32767).astype('<i2').tobytes())
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', wav, '-ar', '44100', '-ac', '2', '-c:a', 'libvorbis', '-q:a', '6', os.path.join(out, name + '.ogg')], check=True)
    os.remove(wav); info['seconds'] = round(len(body) / s['rate'], 3); meta[name] = info
    print(f'{name:12s} <- {note:60s} {info["seconds"]:5.2f}s' + (f' seam jump {info["loop_seam_jump"]}' if mode == 'loop' else ''))
json.dump(meta, open(os.path.join(out, 'audio.json'), 'w'), indent=1)
