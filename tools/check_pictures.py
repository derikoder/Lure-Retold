#!/usr/bin/env python3
"""Usage: check_pictures.py [--original-alleys]      after a build: are the repainted pictures the same as the ones made on the author's computer?
       check_pictures.py --write [--original-alleys]    makes the list again from the pictures that are here now (only after changing a paint script)
The list, tools/pictures.json, holds no pictures and nothing they could be made from: for each one its size, a checksum, and for each of 4 x 3 parts six sums of all its values, taken with plus and minus
signs in a fixed random order. The checksum tells whether a picture is exactly the same. If not, the sums tell how far off it is and where, so that a shade nobody can see is not mistaken for a fault.
Never stops a build. The result is also written to build/picture-check.txt."""
import glob, hashlib, json, os, platform, sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import numpy as np, PIL
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); LIST = f'{ROOT}/tools/pictures.json'; SUMS = 6; SLIGHT = 1.5      # SLIGHT: the average difference, in shades of 256, up to which a part counts as nearly the same
ALLEYS = tuple(f'handdrawn/room{n}/' for n in range(21, 26))
@lru_cache(2)
def signs(n):
    """n bytes of fixed random bits (splitmix64: whole numbers only, so the same on every computer)"""
    with np.errstate(over='ignore'):
        z = np.arange(1, n + 1, dtype=np.uint64) * np.uint64(0x9E3779B97F4A7C15)
        z = (z ^ (z >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9); z = (z ^ (z >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
    return ((z ^ (z >> np.uint64(31))) >> np.uint64(40)).astype(np.uint8)
def parts(h, w): return [(slice(h * j // 3, h * (j + 1) // 3), slice(w * i // 4, w * (i + 1) // 4)) for j in range(3) for i in range(4)]
def sums(v, r):
    v = v.astype(np.float64); return [int(v.sum() - 2 * np.dot(v, (r >> k & 1).astype(np.float64))) for k in range(SUMS)]                    # whole numbers far below 2^53: exact
def measure(name):
    p = f'{ROOT}/web/{name}'
    if not os.path.exists(p): return name, None
    try: a = np.array(Image.open(p).convert('RGBA'))
    except Exception: return name, None
    a[a[..., 3] == 0] = 0; h, w = a.shape[:2]; r = signs(1280 * 768 * 4 if a.size <= 1280 * 768 * 4 else a.size)[:a.size].reshape(a.shape)                                  # what lies under a see-through pixel does not count
    return name, [w, h, hashlib.sha256(a.tobytes()).hexdigest()[:16], [x for s in parts(h, w) for x in sums(a[s].ravel(), r[s].ravel())]]
def off(a, b):
    """the average difference of each part, estimated from the sums"""
    w, h = a[:2]; d = np.subtract(a[3], b[3], dtype=float).reshape(12, SUMS); n = [max(1, (s[0].stop - s[0].start) * (s[1].stop - s[1].start) * 4) for s in parts(h, w)]
    return np.sqrt((d ** 2).mean(1) / n)
def place(name):
    f = name.split('/')
    return f'room {f[1][4:]}, {f[2]}' if f[1].startswith('room') else name
def spot(k): return ('top', 'middle', 'bottom')[k // 4] + ' ' + ('far left', 'left', 'right', 'far right')[k % 4]
def system():
    try: name = next(l.split('=', 1)[1].strip().strip('"') for l in open('/etc/os-release') if l.startswith('PRETTY_NAME='))
    except Exception: name = platform.system()
    return f'{name}, {platform.machine()}, Python {platform.python_version()}, numpy {np.__version__}, Pillow {PIL.__version__}'
def main():
    kind = 'original' if '--original-alleys' in sys.argv else 'new'; write = '--write' in sys.argv; ref = json.load(open(LIST)) if os.path.exists(LIST) else dict(pictures={}, new={}, original={})
    if write: names = sorted(os.path.relpath(f, f'{ROOT}/web').replace(os.sep, '/') for f in glob.glob(f'{ROOT}/web/handdrawn/**/*.png', recursive=True)) + ['assets/intro/title_retold.png', 'assets/map/town.png']
    else: want = {**ref['pictures'], **ref[kind]}; names = sorted(want)
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as pool: got = dict(pool.map(measure, names, chunksize=4))
    if write:
        ref['pictures'] = {n: g for n, g in got.items() if not n.startswith(ALLEYS)}; ref[kind] = {n: g for n, g in got.items() if n.startswith(ALLEYS)}
        with open(LIST, 'w') as f: f.write('{\n' + ',\n'.join(f'"{k}": {{\n' + ',\n'.join(f'{json.dumps(n)}: {json.dumps(g, separators=(",", ":"))}' for n, g in ref[k].items()) + '\n}' for k in ('pictures', 'new', 'original')) + '\n}\n')
        print(f'{len(got)} pictures written to tools/pictures.json'); return
    same = 0; slight = []; faults = []
    for n in names:
        g, r = got[n], want[n]
        if g is None: faults.append(f'{place(n)}: missing or unreadable')
        elif g[:2] != r[:2]: faults.append(f'{place(n)}: the size is {g[0]} x {g[1]} instead of {r[0]} x {r[1]}')
        elif g[2] == r[2]: same += 1
        else:
            d = off(g, r); k = int(d.argmax())
            (slight if d[k] <= SLIGHT else faults).append(f'{place(n)}: ' + ('too small to see' if d[k] <= SLIGHT else f'differs, most at the {spot(k)} (about {d[k]:.0f} shades of 256 on average there)'))
    out = [f'{same} of {len(names)} pictures are exactly the same as on the author\'s computer.']
    if slight: out += [f'Differences too small to see, and harmless: {len(slight)}'] + ['  ' + x for x in slight[:10]] + ([f'  ... and {len(slight) - 10} more'] if len(slight) > 10 else [])
    if faults: out += [f'Real differences: {len(faults)}. Please look at these in the game:'] + ['  ' + x for x in faults]
    out += [f'System: {system()}; alleys: {kind}']
    print('\n'.join('  ' + x for x in out)); os.makedirs(f'{ROOT}/build', exist_ok=True); open(f'{ROOT}/build/picture-check.txt', 'w').write('\n'.join(out) + '\n')
    print('  Please tell the project how it went ("Tested so far" in README.md). These lines are also in build/picture-check.txt.')
if __name__ == '__main__': main()
