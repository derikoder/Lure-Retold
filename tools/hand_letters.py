"""Letters made by hand, stroke by stroke (no typeface): cut into stone, daubed with a brush or chalked on a slate. Each glyph: its width and its strokes, x to the right, y down from 0 (top) to 1 (the line)."""
import numpy as np
from town_kit import *
G_ = {
 'T': (.80, [[(0, .06), (.40, 0), (.80, .07)], [(.41, .02), (.39, 1)]]), 'H': (.80, [[(.06, 0), (.08, 1)], [(.72, .02), (.70, 1)], [(.07, .52), (.71, .47)]]), 'O': (.86, [[(.44, 0), (.12, .18), (.02, .52), (.16, .86), (.44, 1), (.72, .84), (.84, .50), (.70, .16), (.44, 0)]]),
 'W': (1.10, [[(0, .02), (.28, 1), (.54, .24), (.80, 1), (1.08, 0)]]), 'N': (.84, [[(.06, 1), (.08, 0), (.74, 1), (.76, 0)]]), 'A': (.86, [[(0, 1), (.42, 0), (.84, 1)], [(.18, .66), (.68, .64)]]), 'L': (.62, [[(.06, 0), (.08, .98), (.60, .94)]]), 'E': (.6, [[(.58, .02), (.06, .04), (.08, 1), (.60, .96)], [(.07, .5), (.48, .47)]]),
 'S': (.66, [[(.62, .14), (.36, 0), (.08, .16), (.16, .42), (.50, .56), (.62, .80), (.34, 1), (0, .86)]]), 'G': (.78, [[(.72, .16), (.42, 0), (.10, .24), (.04, .62), (.28, .98), (.62, .92), (.72, .58), (.44, .58)]]),
 'e': (.52, [[(.04, .70), (.46, .62), (.36, .42), (.12, .46), (.02, .74), (.18, .99), (.50, .90)]]), 'l': (.26, [[(.12, .02), (.08, .80), (.24, .98)]]), 'n': (.56, [[(.06, .42), (.08, 1)], [(.08, .60), (.32, .42), (.48, .58), (.50, 1)]]), 'a': (.56, [[(.46, .50), (.22, .42), (.04, .70), (.20, .98), (.44, .80), (.46, .44), (.54, .99)]]),
 'o': (.54, [[(.26, .42), (.04, .66), (.18, .98), (.46, .86), (.48, .56), (.26, .42)]]), 'u': (.56, [[(.04, .44), (.08, .86), (.28, .99), (.46, .82), (.48, .44)], [(.48, .7), (.54, 1)]]), 't': (.40, [[(.18, .12), (.16, .86), (.38, .98)], [(0, .42), (.38, .38)]]), 'w': (.74, [[(.02, .44), (.18, .98), (.36, .56), (.54, .98), (.72, .42)]]),
 'y': (.54, [[(.04, .44), (.12, .82), (.30, .92), (.48, .70)], [(.50, .44), (.40, 1.14), (.14, 1.32)]]), 'x': (.44, [[(.02, .44), (.42, .98)], [(.40, .42), (.02, 1)]]), 'i': (.18, [[(.08, .44), (.10, .98)]]), 'h': (.56, [[(.06, .0), (.08, 1)], [(.08, .60), (.30, .44), (.48, .58), (.50, 1)]]), ' ': (.42, []) }
def strokes(text, x, y, h, w=None, gap=.16, slope=0., seed=1, wob=.03):
    """the strokes of a line of writing: (x, y) its foot at the left, h its height, w the width it is to fill, slope its climb"""
    R = np.random.default_rng(seed); adv = sum(G_[c][0] + gap for c in text) - gap; k = (w / adv) if w else h; out = []; u = 0.
    for c in text:
        dy, sc = R.uniform(-.05, .05), R.uniform(.94, 1.06)
        for q in G_[c][1]:
            p = np.array(q, float); p = p + R.normal(0, wob, p.shape); X = x + (u + p[:, 0]) * k; Y = y - (1 - p[:, 1] * sc + dy) * h + slope * (X - x)
            if len(q) > 3 or c in 'SOGeaou':       # a rounded stroke
                t = np.arange(len(X)); s = np.linspace(0, len(X) - 1, len(X) * 5); f = lambda v: np.convolve(np.pad(np.interp(s, t, v), 2, 'edge'), [.1, .2, .4, .2, .1], 'valid'); X, Y = (f(X), f(Y)) if c not in 'WNEL' else (X, Y)
            out.append(list(zip(X, Y)))
        u += G_[c][0] + gap
    return out
def ink(lines, w, seed=1, uneven=.25):
    """how much of the stroke lies at each point, 0..1: thicker and thinner as the hand pressed"""
    R = np.random.default_rng(seed); K = 6; P = np.concatenate([np.array(q) for q in lines]); x0, y0 = np.floor(P.min(0) - 2); x1, y1 = np.ceil(P.max(0) + 2); w_, h_ = int((x1 - x0) * Q), int((y1 - y0) * Q); im = Image.new('L', (w_ * K, h_ * K), 0); d = ImageDraw.Draw(im); u = Q * K      # drawn six times larger, then brought down: fine strokes stay whole
    for q in lines:
        q = np.array(q); l = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; n = max(int(l[-1] / .06), 2); t = np.linspace(0, l[-1], n); X, Y = (np.interp(t, l, q[:, 0]) - x0) * u, (np.interp(t, l, q[:, 1]) - y0) * u; r = np.maximum(w / 2 * (1 + uneven * np.interp(t, np.linspace(0, l[-1] + 1e-6, 5), R.normal(0, 1, 5))), w * .25) * u
        for a, c, z in zip(X, Y, r): d.ellipse([a - z, c - z, a + z, c + z], fill=255)
    out = np.zeros((H, W), f32); g = np.asarray(im.resize((w_, h_), Image.BOX), f32) / 255; X0, Y0 = int(x0 * Q), int(y0 * Q); out[Y0:Y0 + h_, X0:X0 + w_] = g; return out
