"""Enlarging the small moving things of the original (sparks, drops, the rat, the torch): the dither of the 1992 pictures is dissolved, outlines are smoothed, fire gets a pale heart and a red edge."""
import numpy as np
from PIL import Image
K = 4
def shift(a, dy, dx):
    """a moved by (dy, dx), edges repeated"""
    h, w = a.shape[:2]
    ys = np.clip(np.arange(h) - dy, 0, h - 1); xs = np.clip(np.arange(w) - dx, 0, w - 1)
    return a[ys][:, xs]
def gauss(a, s):
    if s <= 0: return a
    if s > 6:                                               # big blurs: do them small and enlarge
        f = int(s // 3); h, w = a.shape[:2]
        small = resize(a, (max(1, w // f), max(1, h // f)), Image.BILINEAR)
        return resize(gauss(small, s / f), (w, h), Image.BICUBIC)
    r = int(np.ceil(3 * s)); k = np.exp(-0.5 * (np.arange(-r, r + 1) / s) ** 2); k /= k.sum()
    out = np.zeros_like(a, dtype=np.float32)
    for i, wgt in enumerate(k): out += wgt * shift(a, i - r, 0)
    a2 = out; out = np.zeros_like(a, dtype=np.float32)
    for i, wgt in enumerate(k): out += wgt * shift(a2, 0, i - r)
    return out
def resize(a, size, how=Image.BICUBIC):
    a = np.asarray(a, dtype=np.float32)
    if a.ndim == 2: return np.asarray(Image.fromarray(a, 'F').resize(size, how), dtype=np.float32)
    return np.stack([resize(a[..., c], size, how) for c in range(a.shape[2])], -1)
def dilate(a, r):
    out = a.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dy * dy + dx * dx <= r * r + 1: out = np.maximum(out, shift(a, dy, dx))
    return out
def erode(a, r): return -dilate(-a, r)
def fbm(h, w, rng, base=64, octaves=5, gain=0.5):
    """smooth random field in -1..1: octaves of enlarged random grids"""
    out = np.zeros((h, w), np.float32); amp = 1.0; tot = 0.0; cell = base
    for _ in range(octaves):
        gh, gw = max(2, h // cell + 2), max(2, w // cell + 2)
        g = rng.random((gh, gw)).astype(np.float32) * 2 - 1
        out += amp * resize(g, (w, h), Image.BICUBIC); tot += amp; amp *= gain; cell = max(1, cell // 2)
    return out / tot
def smooth(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def dedither(rgb, alpha=None):
    """A pixel that is unlike all (or all but one) of its four neighbours is part of a dither pattern, not of a shape: mix it with them. Lines (mortar, edges) have like
    neighbours along them and stay. Two rounds: strong patterns first (a shade against black, as in the fades into the dark), then the gentle ones (two neighbouring
    shades inside a stone), where only neighbours of a nearby shade are mixed in so that the black next to a thin bright shape does not eat into it."""
    # The mixing is done in linear light, the way the eye (and an old monitor) blends a dither: black and a grey checkered look brighter than their plain average.
    g = rgb.astype(np.float32); a = (g / 255.0) ** 2.2
    for tol, near in ((40.0, None), (40.0, None), (20.0, 70.0), (20.0, 70.0)):
        nbg = [shift(g, 1, 0), shift(g, -1, 0), shift(g, 0, 1), shift(g, 0, -1)]; nb = [shift(a, 1, 0), shift(a, -1, 0), shift(a, 0, 1), shift(a, 0, -1)]
        dist = [np.abs(n - g).sum(-1) for n in nbg]
        like = sum((q < tol).astype(np.float32) for q in dist)
        wts = [np.ones(a.shape[:2], np.float32) if near is None else (q < near).astype(np.float32) for q in dist]
        if alpha is not None: wts = [w * shift(alpha, dy, dx) for w, (dy, dx) in zip(wts, ((1, 0), (-1, 0), (0, 1), (0, -1)))]
        wsum = sum(wts); mean = sum(n * w[..., None] for n, w in zip(nb, wts)) / np.maximum(wsum, 1e-6)[..., None]
        m = ((like <= 1) & (wsum > 0))[..., None]
        a = np.where(m, 0.5 * a + 0.5 * mean, a); g = 255.0 * np.clip(a, 0, 1) ** (1 / 2.2)
    return g
def load(path):
    im = np.asarray(Image.open(path).convert('RGBA'), dtype=np.float32)
    return im[..., :3], im[..., 3] / 255.0
def save(path, rgb, alpha=None):
    rgb = np.clip(np.nan_to_num(rgb), 0, 255)
    a = np.full(rgb.shape[:2], 255.0, np.float32) if alpha is None else np.clip(alpha, 0, 1) * 255
    rgb = rgb * (a > 0)[..., None]                                                    # nothing under fully transparent pixels: smaller files
    Image.fromarray(np.dstack([rgb, a]).round().astype(np.uint8), 'RGBA').save(path, optimize=True)
def scale2x(c):
    """Scale2x (EPX) on a map of colour codes: doubles the size and turns pixel staircases into clean diagonals without inventing colours"""
    A = shift(c, 1, 0); B = shift(c, 0, -1); C = shift(c, 0, 1); D = shift(c, -1, 0)            # up, right, left, down neighbours
    h, w = c.shape; out = np.empty((h * 2, w * 2), c.dtype)
    out[0::2, 0::2] = np.where((C == A) & (C != D) & (A != B), A, c); out[0::2, 1::2] = np.where((A == B) & (A != C) & (B != D), B, c)
    out[1::2, 0::2] = np.where((D == C) & (D != B) & (C != A), C, c); out[1::2, 1::2] = np.where((B == D) & (B != A) & (D != C), D, c)
    return out
def codes(rgb): return (rgb[..., 0].astype(np.int64) << 16 | rgb[..., 1].astype(np.int64) << 8 | rgb[..., 2].astype(np.int64)) + 1
def crisp(rgb, keep, ink=False):
    """Flat-coloured drawing with one-pixel features (a person, an axe, a skull): the pixels in `keep` doubled twice with Scale2x - every feature stays, outlines come out
    clean - then softened a little and shaded gently from the upper left. Returns colour and alpha, K times the size."""
    code = codes(rgb); code[~keep] = 0
    big = scale2x(scale2x(code)); A = (big > 0).astype(np.float32); v = big - 1
    col = np.stack([(v >> 16) & 255, (v >> 8) & 255, v & 255], -1).astype(np.float32) * A[..., None]
    line = None
    if ink:                                                                            # hand-drawn style: flat colour with a thin darker edge round the figure (cel animation)
        rim = A * (1 - erode(A, 1))
        line = np.clip(gauss(rim, 0.6) * 1.4, 0, 1)
        grey = col.mean(-1, keepdims=True); col = np.clip(grey + (col - grey) * 1.18, 0, 255) * A[..., None]      # and slightly stronger colours
    As = gauss(A, 0.8); col = gauss(col, 0.8) / np.maximum(As, 0.05)[..., None]                  # anti-alias (colour averaged over the figure only, so no dark fringe)
    if line is not None: col = col * (1 - 0.55 * line)[..., None]                       # the edge: the figure's own colour, darker
    body = gauss(A, 3.0); gx = shift(body, 0, -1) - shift(body, 0, 1); gy = shift(body, -1, 0) - shift(body, 1, 0)
    return np.clip(col * np.clip(1 + 2.2 * (-0.55 * gx - 0.8 * gy), 0.82, 1.22)[..., None], 0, 255), smooth(As, 0.30, 0.70)
def ramp(v, pts, mid=0.38):
    """colour for tone v (0..1) along a three-colour ramp"""
    v = np.clip(v, 0, 1)[..., None]; a = np.clip(v / mid, 0, 1); b = np.clip((v - mid) / (1 - mid), 0, 1)
    return (pts[0] * (1 - a) + pts[1] * a) * (1 - b) + pts[2] * b
def paint_sprite(rgb, alpha, frames, kind=None, seed=7, style=None):
    """A sprite sheet (frames side by side), frame by frame so nothing leaks from one frame into the next: de-dither, enlarge K times with a clean anti-aliased outline."""
    h, wtot = alpha.shape; fw = wtot // frames; outs = []
    for f in range(frames):
        c = rgb[:, f * fw:(f + 1) * fw]; a = alpha[:, f * fw:(f + 1) * fw]
        c = np.pad(c, ((2, 2), (2, 2), (0, 0))); a = np.pad(a, ((2, 2), (2, 2)))
        d = dedither(c, a) * a[..., None]                                               # premultiplied, so transparent pixels add no colour
        size = (a.shape[1] * K, a.shape[0] * K)
        A = np.clip(resize(a, size), 0, 1); P = resize(d, size)
        col = P / np.maximum(A, 0.08)[..., None]; col = np.clip(col, 0, 255)
        dens = resize(gauss(a, 1.2), size)                                               # solid shapes get a rounded outline (no pixel staircase); lone pixels and thin lines (sparks, the torch's stick) keep theirs
        A2 = np.maximum(smooth(resize(gauss(a, 0.6), size), 0.38, 0.62), smooth(A, 0.30, 0.62) * (1 - smooth(dens, 0.30, 0.50)))
        if kind == 'flame': col = flame(col, A2, style)
        if kind == 'wood': col = wood(col, np.random.default_rng(seed))
        if kind == 'wood' and style == 'drawn': col = col * np.array([0.55, 0.64, 0.58], np.float32)      # the door stands in the green shadow, away from the torch
        outs.append((col[2 * K:-2 * K, 2 * K:-2 * K], A2[2 * K:-2 * K, 2 * K:-2 * K]))
    return np.concatenate([o[0] for o in outs], 1), np.concatenate([o[1] for o in outs], 1)
def flame(col, A, style=None):
    """fire: the original flames are one flat peach colour with a darker edge. Give them depth: a pale hot heart, orange flesh and a red edge (only on flame-coloured
    pixels, so the torch's bracket is left alone)"""
    fl = smooth(col[..., 0], 170, 215) * smooth(col[..., 0] - col[..., 2], 60, 110)
    depth = gauss(A * fl, 4.0) * 0.55 + gauss(A * fl, 9.0) * 0.45                      # how far inside the flame a pixel is
    red = np.array([226, 84, 24], np.float32); orange = np.array([255, 158, 62], np.float32); hot = np.array([255, 240, 184], np.float32)
    t = smooth(depth, 0.25, 0.60)[..., None]; t2 = smooth(depth, 0.60, 0.92)[..., None]
    if style == 'drawn': t = smooth(depth, 0.36, 0.42)[..., None]; t2 = smooth(depth, 0.70, 0.76)[..., None]      # hand-drawn: three flat bands of colour, as in cel animation
    ramp = (red * (1 - t) + orange * t) * (1 - t2) + hot * t2
    k = (0.9 if style == 'drawn' else 0.6) * fl[..., None]
    return col * (1 - k) + ramp * k
def wood(col, rng):
    """the door: planks with a grain running down them"""
    H, W = col.shape[:2]
    g = resize(rng.random((max(2, H // 24), W)).astype(np.float32) * 2 - 1, (W, H))   # streaks: change quickly across the door, slowly down it
    g = gauss(g, 0.8) * 0.16 + fbm(H, W, rng, base=10, octaves=2) * 0.06
    return col * (1 + g)[..., None]
def paint_character(rgb, alpha, frames, seed=3, style=None):
    """People (Diermot, the Skorl, Ratpouch ...): flat colours and one-pixel features (eyes, belts), so no de-dithering: `crisp`, frame by frame, plus a faint cloth/skin grain."""
    h, wtot = alpha.shape; fw = wtot // frames; outs = []; rng = np.random.default_rng(seed)
    grain = fbm(h * K, fw * K, rng, base=5, octaves=2)
    for f in range(frames):
        c = np.pad(rgb[:, f * fw:(f + 1) * fw], ((2, 2), (2, 2), (0, 0))); a = np.pad(alpha[:, f * fw:(f + 1) * fw], ((2, 2), (2, 2)))
        col, A = crisp(c, a >= 0.5, ink=style == 'drawn')
        outs.append((np.clip(col[2 * K:-2 * K, 2 * K:-2 * K] * (1 + (0.0 if style == 'drawn' else 0.05) * grain)[..., None], 0, 255), A[2 * K:-2 * K, 2 * K:-2 * K]))
    return np.concatenate([o[0] for o in outs], 1), np.concatenate([o[1] for o in outs], 1)
