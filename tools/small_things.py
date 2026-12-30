#!/usr/bin/env python3
"""Usage: small_things.py <web_dir>    Paints the small things of rooms 1 and 3 that no other script makes: the falling torch, sparks, water and rat of the cell, the bottle and knife of the guard room, and sets the light that falls on people in the cell."""
import sys, json
import numpy as np
from PIL import Image
from paint_cell import K, SS, Q, f32, V, sm, mix, norm, tex, N1, N2, N3, N4, kuwahara, small, png
from paint_rooms import gauss, shift
import sprite_kit as sk
P = 5
class Fig:
    """one frame being painted"""
    def __init__(s, w, h): s.w, s.h = w + 2 * P, h + 2 * P; ys, xs = np.mgrid[0:s.h * Q, 0:s.w * Q].astype(f32); s.x, s.y = (xs + .5) / Q - P, (ys + .5) / Q - P; s.c = np.zeros(s.x.shape + (3,), f32); s.a = np.zeros(s.x.shape, f32)
    def lay(s, c, a): s.c = mix(s.c, c, a[..., None]); s.a = np.maximum(s.a, a)
    def part(s, blobs, ramp, detail=None, cut=None, k=1.0, soft=.10, ink=.45, melt=7, grain=.05):
        """capsules (x0, y0, r0, x1, y1, r1) melted into one rounded form, toned through `ramp` (dark to light)"""
        x, y = s.x, s.y; best = np.full(x.shape, -9., f32); nx = np.zeros_like(x); ny = np.zeros_like(x); wt = np.zeros_like(x) + 1e-6
        for a, b, r0, c, d, r1 in blobs:
            vx, vy = c - a, d - b; t = np.clip(((x - a) * vx + (y - b) * vy) / (vx * vx + vy * vy + 1e-6), 0, 1); r = r0 + (r1 - r0) * t; ex, ey = x - a - t * vx, y - b - t * vy; f = 1 - np.sqrt(ex * ex + ey * ey) / r; w = np.exp(np.clip(f, -3, 1) * melt); best = np.maximum(best, f * np.minimum(r, 2.0)); nx += w * ex / r; ny += w * ey / r; wt += w
        nx, ny = nx / wt, ny / wt; nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, .05, 1)); L = np.clip((nx * .34 * s.key - ny * .62 + nz * .70), 0, 1.1) * k + grain * tex(N3, x / 22, y / 22, .5)
        if detail is not None: L = L + detail(x, y)
        d = best if cut is None else np.minimum(best, cut(x, y)); s.lay(tone(ramp, L) * (1 - ink * (1 - sm(d, .0, .45)))[..., None], sm(d, -soft, soft))
    key = 1.0
def tone(ramp, L):
    r = np.array(ramp, f32); t = np.linspace(.10, .98, len(r)); return np.stack([np.interp(L, t, r[:, j]) for j in range(3)], -1).astype(f32)
CHEST = [(.060, .026, .016), (.150, .070, .038), (.275, .140, .078), (.42, .235, .135), (.57, .350, .215)]
g2 = lambda x, y, a, b, c, d: np.exp(-(((x - a) / c) ** 2 + ((y - b) / d) ** 2))
ROPE = [(.075, .045, .022), (.19, .125, .060), (.34, .235, .120), (.50, .365, .200), (.66, .51, .30)]
GOLD = [(.11, .070, .012), (.26, .175, .030), (.44, .310, .060), (.60, .440, .110), (.74, .57, .20)]
def pack(F, w, h): c = F.c / np.maximum(F.a, 1e-3)[..., None]; c = mix(c, kuwahara(np.clip(c, 0, 1), 3), .75); return small(np.clip(c * .92, 0, 1), np.clip(F.a, 0, 1))[P * K:-P * K, P * K:-P * K]
def cell(web):
    d = f'{web}/handdrawn/room1'; m = json.load(open(f'{d}/manifest.json'))
    for i, n, kind in ((0x40e, 4, 'flame'), (0x41a, 7, None), (0x41b, 4, None), (0x41c, 4, 'rat')):
        rgb, al = sk.load(f'{web}/assets/room1/sprites/{i:04x}.png'); c, a = sk.paint_character(rgb, al, n, seed=i, style='drawn') if kind == 'rat' else sk.paint_sprite(rgb, al, n, kind, seed=i, style='drawn')
        sk.save(f'{d}/sprite_{i:04x}.png', c, a); m['files'][f'sprite_{i:04x}'] = f'sprite_{i:04x}.png'
    m['light'] = dict(ambient=.36, lights=[[213, 106, 90, .80], [150, 150, 150, .15]]); json.dump(m, open(f'{d}/manifest.json', 'w'), indent=1)
def guard_room(web):
    d = f'{web}/handdrawn/'
    F = Fig(16, 12); glass = [(.012, .026, .014), (.030, .070, .034), (.055, .125, .055), (.10, .205, .085), (.21, .34, .17)]; F.part([(2.0, 1.0, .72, 2.0, 4.2, .80), (2.0, 5.4, 1.85, 2.0, 9.4, 1.9)], glass, lambda x, y: .42 * g2(x, y, 3.0, 6.8, .28, 1.9) - .22 * g2(x, y, 1.6, 7.0, .8, 3) + .30 * g2(x, y, 2.35, 2.4, .18, 1.2), cut=lambda x, y: 11.0 - y); F.part([(1.4, .75, .42, 2.6, .75, .42)], ROPE); png(d + 'room3/sprite_2710.png', pack(F, 16, 12))
    F = Fig(16, 3); steel = [(.05, .05, .055), (.15, .15, .155), (.29, .285, .28), (.46, .45, .43), (.70, .68, .63)]; F.part([(5.0, .85, .62, 11.6, .85, .50), (11.6, .85, .50, 12.8, .7, .12)], steel, lambda x, y: -.30 * sm(y, .7, 1.2)); F.part([(.7, .8, .62, 3.8, .8, .55)], CHEST, lambda x, y: .16 * np.sin(x * 6)); F.part([(4.4, .3, .40, 4.4, 1.6, .40)], GOLD); png(d + 'room3/sprite_2713.png', pack(F, 16, 3))
def main(): cell(sys.argv[1]); guard_room(sys.argv[1])
if __name__ == '__main__': main()
