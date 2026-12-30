#!/usr/bin/env python3
"""Usage: anim_seq.py <game_dir> <screen_id> <palette_id> <out_dir> [fps]
Decode a full-screen frame-delta animation (ScummVM AnimationSequence, VGA): resource <screen_id> = vga-compressed
[initial 320x200 screen][frame pixel runs], resource <screen_id+1> = (copy,skip) run lengths per frame, <palette_id> = 6-bit palette.
Writes out_dir/frame_NNN.png (320x200 RGB, including the 8-row menubar area) and out_dir/meta.json."""
import sys, os, json, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lure_disk import Disk, vga_decode, palette_rgb
from PIL import Image

W, H = 320, 200
SCREEN = W * H

def decode_frames(data, lines):
    """Yield the screen (bytearray 64000) after the initial image and after each delta frame."""
    screen = bytearray(data[:SCREEN]); pix = SCREEN; ln = 0; frames = [bytes(screen)]
    while pix < len(data) - 1 and ln < len(lines) - 1:
        pos = 0; dst = 0
        while pos < SCREEN:
            n = lines[ln]; ln += 1
            if n == 0: n = struct.unpack_from('<H', lines, ln)[0]; ln += 2
            screen[dst:dst + n] = data[pix:pix + n]; dst += n; pos += n; pix += n
            n = lines[ln]; ln += 1
            if n == 0: n = struct.unpack_from('<H', lines, ln)[0]; ln += 2
            dst += n; pos += n
        frames.append(bytes(screen))
    return frames

if __name__ == '__main__':
    game, sid, pid, out = sys.argv[1], int(sys.argv[2], 0), int(sys.argv[3], 0), sys.argv[4]
    fps = float(sys.argv[5]) if len(sys.argv) > 5 else 10
    disks = [Disk(f'{game}/Disk{i}.vga') for i in range(1, 5)]
    get = lambda r: disks[(r >> 14) & 3].get(r)
    data = vga_decode(get(sid), max_out=300000)
    lines = get(sid + 1)
    pal = palette_rgb(get(pid)); flat = [c for rgb in pal for c in rgb]; flat += [0] * (768 - len(flat))
    frames = decode_frames(data, lines)
    os.makedirs(out, exist_ok=True)
    for i, f in enumerate(frames):
        im = Image.frombytes('P', (W, H), f); im.putpalette(flat); im.convert('RGB').save(f'{out}/frame_{i:03d}.png')
    json.dump(dict(frames=len(frames), width=W, height=H, fps=fps, screen_id=hex(sid), palette_id=hex(pid), decoded_bytes=len(data), line_bytes=len(lines)),
              open(f'{out}/meta.json', 'w'), indent=1)
    print(len(frames), 'frames', len(data), 'pixel bytes', len(lines), 'line bytes')
