#!/usr/bin/env python3
"""Usage: adlib_sounds.py <DOS dir> <web/assets/audio> <lure_adlib program>
Two noises of the first room exist only in the DOS version: the jangling keys before the Skorl comes in, and one of the small random noises. They are stored as notes for the AdLib card
(resource 0xD on Disk1.vga, one MIDI track each); third_party/adlib plays them. Writes <name>.ogg and render.json, the list the game looks at."""
import json, os, struct, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lure_disk import Disk
RATE, GAIN = 44100, 17.375                                                             # the AdLib card is quiet; one gain for both keeps their balance
SOUNDS = {'keys': 21, 'random50': 66}
def track(bank, n):
    """sound n of the bank: u8 count, u8, then a u32 offset for each"""
    at = lambda i: struct.unpack_from('<I', bank, 2 + 4 * i)[0]
    d = bank[at(n):at(n + 1) if n + 1 < bank[0] else len(bank)]
    if d[:1] in (b'C', b'c'):                                                          # packed: a table of 256 pairs of bytes, then the number of a pair for each two bytes
        d2 = b''.join(d[1 + 2 * i:3 + 2 * i] for i in d[0x201:]); d = d2[1:] if d[:1] == b'c' else d2
    if d[:4] != b'MThd': sys.exit(f'sound {n} was not found on Disk1.vga')
    return d
def main():
    dos, out, player = sys.argv[1:4]; os.makedirs(out, exist_ok=True); bank = Disk(f'{dos}/Disk1.vga').get(0xD); meta = {}
    for name, n in SOUNDS.items():
        x = np.frombuffer(subprocess.run([player, '8'], input=track(bank, n), stdout=subprocess.PIPE, check=True).stdout, '<i2').astype(np.float32)
        loud = np.flatnonzero(np.abs(x) > 3); assert len(loud), name
        x = np.clip(x[loud[0]:loud[-1] + int(.05 * RATE)] * GAIN, -32768, 32767).astype('<i2')
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 's16le', '-ar', str(RATE), '-ac', '2', '-i', '-', '-c:a', 'libvorbis', '-q:a', '5', f'{out}/{name}.ogg'], input=np.repeat(x, 2).tobytes(), check=True)
        meta[name] = dict(loop=False, seconds=round(len(x) / RATE, 3)); print(name, meta[name]['seconds'], 's')
    json.dump(meta, open(f'{out}/render.json', 'w'), indent=1)
if __name__ == '__main__': main()
