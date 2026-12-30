#!/usr/bin/env python3
"""Things taken from the original's own pixels: `settle` (a painted object gets the tones of the original's), `stones` (the shapes of single stones, traced), `figure` (a person cut out of a background, edges smoothed only)."""
import numpy as np
from PIL import Image
f32 = np.float32
LUM = np.array((.3, .59, .11), f32)
def _blur(a, s): from paint_cell import blur; return blur(a.astype(f32), s)
def _up(a, W, H): return np.stack([np.asarray(Image.fromarray(a[..., k].astype(f32)).resize((W, H), Image.BICUBIC)) for k in range(a.shape[-1])], -1)
def settle(o, a, rgb, gain=1.0, contrast=.6, reach=1.6, keep=0.0):
    """o: picture, a: how far each pixel belongs to the object (0..1), rgb: the original (192 x 320, 0..255). The object keeps its drawing (`contrast` of it) but takes the colour and light the original has at that place"""
    H, W = a.shape; q = W // 320; m = a.reshape(192, q, 320, q).mean((1, 3)); r = rgb.astype(f32) / 255; w = _blur(m, reach) + 1e-4; t = np.stack([_blur(r[..., k] * m, reach) / w for k in range(3)], -1); t = np.clip(_up(t, W, H), 0, 1)
    l = o @ LUM; lw = _blur(a, reach * q) + 1e-4; mean = _blur(l * a, reach * q) / lw + 1e-3; k = np.clip(l / mean, .15, 2.2) ** contrast
    return (o * (1 - a[..., None] * (1 - keep)) + np.clip(t * gain * k[..., None], 0, 1) * (a * (1 - keep))[..., None]).astype(f32)
def stones(rgb, box, q, dark=18, skip=None, soft=.55, at=None):
    """the stones inside box (x0, y0, x1, y1), which the original parts by black joints: (signed distance to the stone's edge in game pixels, number of the stone), q pixels per game pixel. at: (x, y, half width, half height) of every stone, to part those that touch"""
    x0, y0, x1, y1 = box; m = (rgb.astype(f32) @ LUM)[y0:y1, x0:x1] > dark
    if skip is not None: m &= ~skip[y0:y1, x0:x1]
    h, w = m.shape; lab = np.zeros((h, w), int); n = 0
    for sy, sx in np.argwhere(m):
        if lab[sy, sx]: continue
        n += 1; todo = [(sy, sx)]; lab[sy, sx] = n; size = 0
        while todo:
            y, x = todo.pop(); size += 1
            for v, u in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= v < h and 0 <= u < w and m[v, u] and not lab[v, u]: lab[v, u] = n; todo.append((v, u))
        if size < 5: lab[lab == n] = -1
    if at is not None: gy, gx = np.mgrid[y0:y1, x0:x1] + .5; lab = np.where(m, 1 + np.argmin(np.stack([(np.sqrt(((gx - a) / p) ** 2 + ((gy - b) / r) ** 2) - 1) * min(p, r) for a, b, p, r in at]), 0), 0); n = len(at)
    ids = [i for i in range(1, n + 1) if (lab == i).any()]; big = lambda a: np.asarray(Image.fromarray(np.pad(a.astype(f32), 2, 'edge')).resize(((w + 4) * q, (h + 4) * q), Image.BICUBIC))[2 * q:-2 * q, 2 * q:-2 * q]
    f = np.stack([_blur(big(lab == i), soft * q) for i in ids]); top = f.max(0); who = np.array(ids)[f.argmax(0)]; ins = top > .46
    e = ins[1::2, 1::2]; p = np.pad(e, 1, 'edge'); edge = np.argwhere(e & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:])).astype(f32); gy, gx = np.mgrid[0:e.shape[0], 0:e.shape[1]].astype(f32); d = np.full(e.shape, 1e9, f32)
    for k in range(0, len(edge), 64): b = edge[k:k + 64]; d = np.minimum(d, ((gy[..., None] - b[:, 0]) ** 2 + (gx[..., None] - b[:, 1]) ** 2).min(-1))
    d = np.sqrt(d) * 2 / q; d = np.asarray(Image.fromarray(d).resize((w * q, h * q), Image.BILINEAR)); return np.where(ins, d, -d).astype(f32), who
def figure(rgb, mask, box, soft=0):
    """a person who is part of the original's background: his own pixels, four times the size, edges smoothed only (finish 2); soft: his tones run into each other as well (for somebody who is part of the scenery)"""
    from sprite_finish import smooth, tidy
    x, y, w, h = box; a = np.dstack([rgb.astype(f32) / 255, mask.astype(f32)])[y:y + h, x:x + w].copy(); a[a[..., 3] < .5] = 0; b = tidy(smooth(np.pad(a, ((1, 1), (1, 1), (0, 0)))))
    if soft: m = b[..., 3]; g = _blur(m, soft) + 1e-4; c = np.stack([_blur(b[..., k] * m, soft) / g for k in range(3)], -1); b = np.dstack([c, np.clip((_blur(m, 1.4) - .5) * 2.4 + .5, 0, 1)])
    return b[4:-4, 4:-4].astype(f32)
