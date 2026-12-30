"""Walls stone by stone, plane by plane, as measured on the original. A plane is a list of courses: `beds` are the heights of the bed joints at x0; on a wall that stands at an angle they all run to the vanishing point `vp`; the upright joints stand upright.
Used by rooms 42, 43, 45, 46 and 48 (room 44 has the same functions of its own). Joints are never plain black: MORTAR is a brown of the room."""
import numpy as np
from castle_kit import *
from yard_kit import carved
def to(vp, x0, y0): return lambda x: vp[1] + (y0 - vp[1]) * (x - vp[0]) / (x0 - vp[0])
def spans(*js): return list(zip(js, js[1:]))
def more(a, b, lo, hi, seed):
    """joints for the part of a course the original leaves in the dark: goes on in the same sizes"""
    out, k = [a], 0
    while out[-1] < b: out.append(out[-1] + lo + (hi - lo) * float(hash1(np.array(k + seed * 31), 17))); k += 1
    return out
def rows(beds, joints, vp=None, x0=0, dx=0):
    f = [to(vp, x0, y) if vp else (lambda x, y=y: y) for y in beds]
    return [[(a + dx, u(a)), (b + dx, u(b)), (b + dx, v(b)), (a + dx, v(a))] for (u, v), js in zip(zip(f, f[1:]), joints) for a, b in (js if isinstance(js[0], tuple) else spans(*js))]
def bed(o, area, mortar):
    """the brown of the joints under a whole plane"""
    a = inside((slice(None), slice(None)), area, .1); lay(o, (slice(None), slice(None)), V(*mortar) * (1 + .30 * tex(N3, GX / 22, GY / 22, .8) + .18 * tex(N1, GX / 22, GY / 22, .6))[..., None], a); return o
def wall(o, polys, R, seed, mortar, lum=.80, gap=.62, **kw):
    P = np.array([p for q in polys for p in q]); k = dict(round_=4.6, wob=.55, relief=.95, rough=.50, own=.30, mortar=mortar); k.update(kw); L = np.full((192, 320), lum, f32) if np.isscalar(lum) else lum; carved(o, polys, L, R, gap=gap, seed=seed, **k); return o
def keep_floor(o, w, fm): return mix(w, o, np.clip(fm, 0, 1)[..., None]).astype(f32)
def reveal(o, opening, left, depth, beds, R, seed, mortar, light=1.0, split=(.42, .62), foot=None, tint=(1, 1, 1), vault=12.0):
    """the thickness of the wall seen inside a doorway that stands at an angle: the far jamb, stone by stone, brightest at its corner and lost in the dark `depth` pixels in; the curve of the arch above it (`vault` pixels) stays dim. left: the outline of that corner, top to bottom, as (x, y); its beds lie level, as seen in the original"""
    ys, xs = [p[1] for p in left], [p[0] for p in left]; X = lambda y: float(np.interp(y, ys, xs)); w = np.zeros_like(o); full = (slice(None), slice(None)); q = []
    x0, x1 = min(xs) - 1, max(xs) + depth + 3; bed(w, [(x0, beds[0]), (x1, beds[0]), (x1, beds[-1]), (x0, beds[-1])], mortar)
    for k, (u, v) in enumerate(zip(beds, beds[1:])):
        s = split[k % len(split)] * depth; e = depth + 2
        for a, b in ((-.3, s), (s, e)): q.append([(X(u) + a, u), (X(u) + b, u), (X(v) + b, v), (X(v) + a, v)])
    wall(w, q, R, seed, mortar, lum=.86, gap=.42, round_=3.2, wob=.40); t = (GX - np.interp(GY, ys, xs)) / depth; k = np.clip(1 - t, 0, 1) ** 2.1 * (.22 + .78 * sm(GY, ys[0] + 3, ys[0] + 3 + vault)) * (1 + .40 * np.exp(-(np.maximum(t, 0) * depth / .9) ** 2)) * sm(t, -.12, .02)
    a = inside(full, opening, .15) * ((GY < foot) if foot else 1); return mix(o, np.clip(w * (k * light)[..., None] * V(*tint), 0, 1), (a * sm(t, -.12, .02) * (1 - sm(t, .96, 1.05)))[..., None]).astype(f32)
