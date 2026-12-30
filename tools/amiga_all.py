#!/usr/bin/env python3
"""Usage: amiga_all.py <game/amiga dir> <web/assets/amiga/all>
Exports every unique Amiga 8SVX sample (by name+content) as OGG for the audition page, plus index.json."""
import sys, os, json, wave, hashlib, subprocess, tempfile
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from amiga_disk import AmigaDisk, parse_8svx
src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True); seen = {}; idx = []
for f in ('Lure-0', 'Lure-a', 'Lure-b', 'Lure-c'):
    d = AmigaDisk(os.path.join(src, f + '.adf'))
    for rid in d.order:
        b = d.get(rid)
        if b[:6] != b'BBFORM': continue
        s = parse_8svx(b); body = s['body']; key = (s.get('name'), hashlib.md5(body).hexdigest())
        if key in seen: seen[key]['also'].append(f'{rid:#06x}'); continue
        name = ''.join(c if c.isalnum() or c in '._-' else '_' for c in s.get('name', 'x'))
        fn = f'{rid:04x}_{name}.ogg'
        x = np.frombuffer(body, dtype=np.int8).astype(np.float32)
        wav = tempfile.mktemp(suffix='.wav')
        with wave.open(wav, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(s['rate']); w.writeframes((x * 256).clip(-32768, 32767).astype('<i2').tobytes())
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', wav, '-ar', '44100', '-ac', '2', '-c:a', 'libvorbis', '-q:a', '5', os.path.join(out, fn)], check=True); os.remove(wav)
        e = dict(id=rid, hex=f'{rid:#06x}', name=s.get('name'), file=fn, disk=d.disk_no, rate=s['rate'], seconds=round(len(body) / s['rate'], 2),
                 oneshot=s['oneshot'], repeat=s['repeat'], also=[]); seen[key] = e; idx.append(e)
idx.sort(key=lambda e: (e['name'] or '').lower())
json.dump(idx, open(os.path.join(out, 'index.json'), 'w'), indent=1)
print(len(idx), 'unique samples ->', out)
