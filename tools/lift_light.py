#!/usr/bin/env python3
"""Usage: lift_light.py <web_dir> <room> [room ...] [--measure]
Brings the light of a hand-drawn room up to the original's, without touching the drawing: both pictures are averaged as the eye averages them (in linear light, over a wide soft window), and where the
painting is the darker of the two it is multiplied by a smooth field, the same for the bg, fg and layer2 pictures. Never darkens; true black stays black; a second run changes next to nothing.
The painters of rooms 27, 44 and 46 call lift() at their end. --measure only prints light painted / original."""
import os, sys
import numpy as np
from PIL import Image
CAP = {27: 1.9, 44: 1.6, 46: 1.6}                       # most light added anywhere (linear light)
SKIP = {46: [(136, 106, 206, 176), (0, 128, 136, 192)]}      # figures that lie differently in the original's picture: the light there is taken from around them
lin = lambda a: np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
enc = lambda a: np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-9) ** (1 / 2.4) - .055)
Y = np.array([.2126, .7152, .0722])
def soft(a, s):
    n = int(3 * s); k = np.exp(-(np.arange(-n, n + 1) / s) ** 2 / 2); k /= k.sum()
    for ax in (0, 1): a = np.apply_along_axis(lambda v: np.convolve(np.pad(v, n, mode='edge'), k, 'valid'), ax, a)
    return a
def light(web, n):
    o = lin(np.asarray(Image.open(f'{web}/assets/room{n}/bg.png').convert('RGB')) / 255.) @ Y
    d = lin(np.asarray(Image.open(f'{web}/handdrawn/room{n}/bg.png').convert('RGB')) / 255.) @ Y; q = d.shape[0] // o.shape[0]
    return o, d.reshape(o.shape[0], q, o.shape[1], q).mean((1, 3)), q
def measure(web, n):
    o, d, _ = light(web, n); a, b = soft(o, 5), soft(d, 5); m = a > .004; print('room %d painted/original as seen: %.2f' % (n, enc(b[m]).mean() / enc(a[m]).mean()))
def lift(web, n, strength=.85):
    o, d, q = light(web, n); w = np.ones_like(o)
    for x0, y0, x1, y1 in SKIP.get(n, []): w[y0:y1, x0:x1] = .02
    e = .0012; g = (soft(o * w, 14) + e) / (soft(d * w, 14) + e); g = soft(np.clip(g, 1, CAP.get(n, 1.6)) ** strength, 6)
    for f in ('bg', 'fg', 'layer2'):
        p = f'{web}/handdrawn/room{n}/{f}.png'
        if not os.path.exists(p): continue
        im = Image.open(p); a = np.asarray(im.convert('RGBA')).astype(np.float32) / 255; G = np.asarray(Image.fromarray(g.astype(np.float32)).resize(im.size, Image.BICUBIC))[..., None]
        c = lin(a[..., :3]); top = c.max(-1, keepdims=True); k = np.minimum(G, np.maximum(1, (1 - (1 - np.minimum(top, 1)) ** G) / np.maximum(top, 1e-6)))        # the brightest stones roll off instead of burning out
        out = np.concatenate([np.clip(enc(c * k), 0, 1), a[..., 3:]], -1); Image.fromarray((out * 255 + .5).astype(np.uint8), 'RGBA').convert(im.mode).save(p, optimize=True)
if __name__ == '__main__':
    web = sys.argv[1]
    for n in map(int, (a for a in sys.argv[2:] if a != '--measure')):
        measure(web, n)
        if '--measure' not in sys.argv: lift(web, n); measure(web, n)
