#!/usr/bin/env python3
"""Usage: paint_drawbridge.py <web_dir> [47|49]    Room 49 is the same view with the bridge let down. Paints Room 47: the drawbridge going up against a setting sun, the land of spires beyond, a dragon carved on a pillar, the gate tower."""
import json, os
from cave_kit import *
from cave_kit import calm as SMOOTH
from old_stone import old_wall
def relief(x, y, seed=1, k=1.0):
    """hewn, weathered rock: broad facets, cracks, grit; how much each point turns to the light (about 1)"""
    n1, n2, n3 = tex(N1, x / 34 + seed, y / 34, .9), tex(N2, x / 14 + seed, y / 17, .8), tex(N3, x / 20, y / 20 + seed, 1.0); cr = np.exp(-(tex(N2, x / 40 + seed * .7, y / 30, .7) / .035) ** 2); h = blur((.55 * n1 + .22 * np.abs(n2) + .07 * n3 - .30 * cr).astype(f32), 1.6); gy, gx = np.gradient(h, 1. / Q); return np.clip(1 + k * (.62 * gx * .55 + .62 * gy * .85), .12, 2.2) * (1 - .30 * cr) * (1 + .06 * n3)
def grit(shape, sx, sy, seed):
    """noise that never repeats; sx, sy in game pixels"""
    z = np.random.default_rng(seed).normal(0, 1, (int(shape[0] / (sy * Q) * 2) + 4, int(shape[1] / (sx * Q) * 2) + 4)).astype(f32); im = Image.fromarray(z).resize((int(z.shape[1] * sx * Q / 2), int(z.shape[0] * sy * Q / 2)), Image.BICUBIC); return np.asarray(im, f32)[:shape[0], :shape[1]]
def links(o, a, b, col, n0=.0, pitch=7.8, seed=1):
    """a chain drawn tight from a to b: links lying flat and links seen edge-on by turns"""
    a, b = V(*a), V(*b); l = float(np.hypot(*(b - a))); e = (b - a) / l; m = V(-e[1], e[0]); m = m if m[1] < 0 else -m; col = V(*col); B = Brush(); t = n0; k = 0
    while t < l:
        c = a + e * t
        if k % 2: B.line([tuple(c - e * 2.3), tuple(c + e * 2.3)], 1.15, col * .55); B.line([tuple(c - e * 2.0 + m * .22), tuple(c + e * 2.0 + m * .22)], .42, np.clip(col * 1.35, 0, 1))
        k += 1; t += pitch / 2
    t = n0; k = 0
    while t < l:
        c = a + e * t
        if k % 2 == 0:
            P = [tuple(c + e * 2.35 * np.cos(u) * (1 - .10 * np.cos(u) ** 2) + m * 1.45 * np.sin(u)) for u in np.linspace(0, 2 * np.pi, 25)]; B.line(P, .95, col * .5)
            for i in range(24): d = (V(*P[i]) + V(*P[i + 1])) / 2 - c; q = float(d @ V(-.5, -.86)) / 1.6; B.line([P[i], P[i + 1]], .5, np.clip(col * (1.0 + .55 * q), 0, 1))
        k += 1; t += pitch / 2
    o[:] = B.onto(o, 1.0)
def calm_(a, thr, r, n):
    """yard_kit has a calm() of its own; this is the one that keeps edges"""
    return SMOOTH(a, thr, r, n)
def sky_col(a): return (a[..., 0] > 150) & (a[..., 1] > 70)
def bridge(o, rgb, lit, y0, RL, RD):
    """the raised bridge seen from its side: four long boards running unbroken from top to foot, three cross pieces pegged over them, and the heavy side timber whose middle line meets the axle"""
    el, em, er = (lambda y: 170.2 + .484 * y), (lambda y: 179.7 + .486 * y), (lambda y: 186.9 + .486 * y); at = lambda f, y: el(y) + (em(y) - el(y)) * f; q = lambda f, g, u, v: [(at(f, u), u), (at(g, u), u), (at(g, v), v), (at(f, v), v)]
    b = Brush(); b.poly([(at(.04, -3), -3), (er(-3), -3), (er(191), 191), (at(.04, 191), 191)], V(.012, .004, .002)); o = b.onto(o, .4); keep = o.copy()
    for k, (f, g, l) in enumerate(((0, .27, 1.05), (.27, .52, .92), (.52, .78, 1.02), (.78, 1.0, .84))): plank(o, q(f + .004, g - .004, -3, 191), RL, .335 * l, 20 + k, .30, 1.35)
    ys_ = np.arange(192); n_ = lit.sum(1); pr = np.where(n_ > 2, (y0 * lit).sum(1) / np.maximum(n_, 1), 0); w = (n_ > 2).astype(f32); g_ = np.exp(-.5 * ((ys_[:, None] - ys_[None]) / 7.) ** 2); pr = (g_ @ (pr * w)) / (g_ @ w + 1e-5); pr = pr / pr[:150].mean()           # the light along it is the original's
    c, x, y = win(166, 0, 280, 192); m = sm(x - el(y), -.1, .1) * (1 - sm(x - em(y), -.1, .1)); sh = np.interp(y, ys_, pr) * (1 - .75 * sm(y, 177, 187)); o[c] = o[c] * (1 - m[..., None] * (1 - np.clip(sh, .1, 1.25))[..., None])
    for k, (u, v) in enumerate(((21.2, 26.8), (81.4, 89.4), (141.6, 148.8))):
        z = [(at(-.10, u), u), (at(1.0, u), u - .3), (at(1.0, v), v - .3), (at(-.10, v), v)]; under(o, [(z[3][0] + .4, v), (z[2][0], v - .3), (z[2][0] + .7, v + 1.5), (z[3][0] + 1.4, v + 1.5)], .75, .35, 0, 0); plank(o, [z[0], z[3], z[2], z[1]], RL, .40 * float(np.interp((u + v) / 2, ys_, pr)), 60 + k, .5, 1.2); b = Brush()
        for f in (.16, .78): X, Y = at(f, (u + v) / 2), (u + v) / 2; b.oval(X, Y, .52, .46, V(.05, .018, .004)); b.oval(X - .08, Y - .1, .32, .28, V(.30, .13, .03))
        o = b.onto(o, .5)
    plank(o, [(em(-3) + .3, -3), (er(-3), -3), (er(186), 186), (em(186) + .3, 186)], RD, .46, 50, .55, 1.2)
    b = Brush(); ir = V(.30, .235, .18); X, Y = 218.6, 70.6; n = V(.90, -.437); t = V(.437, .90); P = lambda a_, b_: tuple(V(X, Y) + n * a_ + t * b_)           # an iron plate nailed on the side timber, and the eye the chain hangs from
    b.poly([P(-1.7, -2.4), P(2.3, -2.4), P(2.3, 2.4), P(-1.7, 2.4)], ir * .16); b.poly([P(-1.4, -2.1), P(2.1, -2.1), P(2.1, 2.1), P(-1.4, 2.1)], ir * .50); b.line([P(-1.3, -2.0), P(2.0, -2.0)], .35, ir * .95); [b.oval(*P(.2, e), .36, .34, ir * .15) for e in (-1.4, 1.4)]
    E = [tuple(V(*P(3.0, 0)) + 1.15 * V(np.cos(a_), np.sin(a_))) for a_ in np.linspace(0, 6.283, 20)]; b.line(E, .95, ir * .22); b.line(E, .5, ir * .85); b.line([P(3.8, -.2), (225.4, 66.6)], .8, V(.40, .145, .012) * .9); return b.onto(o, .8)
FAR = (285.5, 14.4, 146.6, 170.6); NEAR = (285.5, 25.6, 140.8, 187.6)                    # the two chains when the bridge is down: top x, y, foot x, y
def eye_(o, x, y):
    """the staple in the side timber that the near chain ends in"""
    b = Brush(); ir = V(.36, .29, .22); b.oval(x, y - .1, 1.5, 1.1, ir * .22); E = [(x + 1.15 * np.cos(t), y - .2 + .85 * np.sin(t)) for t in np.linspace(0, 6.283, 20)]; b.line(E, .55, ir * .95); return b.onto(o, .7)
def lowered(o, b49, RL, RD):
    """the bridge let down: its boards seen along their edge, one above the other, on the heavy side timber; it runs from the dragon's foot to the block it turns on. The light along it is the original's"""
    XR = lambda y: np.interp(y, (170.6, 180, 189), (266.6, 272.4, 272.4)); under(o, [(24, 187.6), (264, 187.6), (264, 191.4), (24, 191.4)], .85, .7); b = Brush(); b.poly([(18, 170.8), (266.4, 170.8), (272.4, 180), (272.4, 188.4), (18, 188.4)], V(.014, .005, .003)); o = b.onto(o, .4)
    Y = lum_(b49.astype(f32) / 255); xs = np.arange(320); i = np.r_[(np.arange(26, 134), np.arange(150, 262))]; R_ = lambda y0_, y1_: (lambda p: (np.exp(-.5 * ((xs[:, None] - i[None]) / 9.) ** 2) @ p) / np.exp(-.5 * ((xs[:, None] - i[None]) / 9.) ** 2).sum(1))(Y[y0_:y1_][:, i].mean(0))
    for k, (u, v, y0_, y1_, R, l, gain) in enumerate(((171.0, 174.2, 171, 174, RL, .30, 1.), (174.7, 178.1, 175, 178, RL, .27, 1.), (178.6, 182.9, 179, 183, RL, .31, 1.), (183.4, 188.0, 184, 188, RD, .50, .55))):
        xe = float(XR((u + v) / 2)); l = l * .74; c, x, y = win(16, u - .6, xe + 1, v + .6); keep = o[c].copy(); plank(o, [(16, v), (16, u), (xe, u), (xe + (v - u) * .5, v)], R, l, 130 + k, .42, 1.3); pr = R_(y0_, y1_); pr = pr / pr[60:250].mean(); f = np.interp(x, xs, pr); o[c] = keep + (o[c] * np.clip(1 + gain * (f - 1) * 1.25, .12, 1.5)[..., None] - keep) * sm(np.abs(o[c] - keep).max(-1), 0, .004)[..., None]
    b = Brush()
    for x in np.arange(44, 262, 31.): b.oval(x + 1.3 * np.sin(x), 180.7, .42, .40, V(.04, .014, .004)); b.oval(x + 1.3 * np.sin(x) - .1, 180.6, .22, .20, V(.22, .10, .03))       # pegs through the boards
    o = b.onto(o, .5); b = Brush(); b.poly([(266.8, 170.6), (270.6, 170.6), (275.6, 180.4), (271, 180.4)], V(.012, .006, .004)); o = b.onto(o, .5); under(o, [(253, 170.8), (268, 170.8), (268, 172.2), (253.6, 172.2)], .5, .4); plank(o, [(253, 171), (253, 168.2), (267.4, 168.0), (268, 170.8)], RL, .30, 140, .5, 1.2); return o                 # the end board lies across them
def deck_end(o, done):
    """the plinth is painted after the bridge: put the bridge back over it"""
    c, x, y = win(16, 168, 60, 189); m = sm(y, 170.7, 170.95) * (1 - sm(y, 188.2, 188.5)); o[c] = o[c] * (1 - m[..., None]) + done[c] * m[..., None]
def dragon(o, rgb, ST, over=None):
    """the carved dragon round its pillar: the original's six stone tones and its dark lines taken apart, each made smooth and sharp along its own course, and put together again; only the grain of the stone is new"""
    from enlarge import flow
    a = rgb.astype(int); pal = np.array([(56, 16, 0), (65, 32, 16), (85, 32, 8), (105, 40, 12), (130, 56, 24), (146, 69, 28)]); block = (YY > 175) & (XX > 36 - (YY - 175) * 1.05) & (XX > 22); in_ = ST & ~block; is_ = lambda P: (np.abs(a[..., None, :] - np.array(P)).max(-1) < 2).any(-1)
    K = in_ & is_(pal); eye = in_ & (a[..., 1] == 0) & (a[..., 0] > 90) & (YY < 60); teeth = in_ & is_([(101, 77, 52), (134, 109, 77), (170, 146, 113)]) & (YY < 64) & (XX > 38); dark = in_ & (a.sum(-1) < 30); K |= in_ & (YY > 160) & ~greens(rgb) & ~dark; body = K | eye | teeth | dark; body |= closed(body, 1) & in_; KC = K.copy(); near_ = sum(np.roll(dark, (u, v), (0, 1)).astype(int) for u in (-1, 0, 1) for v in (-1, 0, 1)); K |= dark & (near_ == 1)                    # a single dark pixel is only a speck
    # the block it stands on: worn stones in the same colour, the claws come down in front of it
    R = [(0., (.010, .004, .002))] + [(float(lum_(np.array(c_, f32) / 255)) * 1.35, tuple(np.array(c_, f32) / 255)) for c_ in pal[2:]] + [(1., (.80, .44, .24))]
    b = Brush(); b.poly([(35, 176.6), (51.2, 176.6), (51.2, 183), (48.4, 193), (20, 193), (25, 186)], V(.040, .020, .010)); o[:] = b.onto(o, .8)
    W_ = [[(35.4, 177), (43.2, 177), (42.6, 182), (31.6, 182)], [(43.9, 177), (51, 177), (50.6, 182), (43.3, 182)], [(30.4, 182.7), (38.6, 182.7), (38.0, 187.8), (26.2, 187.8)], [(39.3, 182.7), (50.2, 182.7), (48.8, 187.8), (38.7, 187.8)], [(22, 188.5), (32.4, 188.5), (32.4, 193), (22, 193)], [(33.1, 188.5), (41, 188.5), (41, 193), (33.1, 193)], [(41.7, 188.5), (48.4, 188.5), (47.6, 193), (41.7, 193)]]
    carved(o, W_, np.where(YY < 188, .25, .17).astype(f32), tuple(R), seed=31, gap=.02, round_=1.5, wob=.42, relief=.8, rough=.9, own=.4, gain=1.05, mortar=(.110, .062, .034))
    if over: over(o)
    box = (slice(0, 192 * Q), slice(0, 66 * Q)); full = (XX < 66); bw = lambda m: np.repeat((m * 255).astype(np.uint8)[..., None], 3, 2)
    def edge(m, near, reach):
        c, A, _ = flow(bw(m), full, near, reach, .0); z = np.zeros((H, W), f32); z[c] = A[..., 0]; return z[box]
    x, y = GX[box], GY[box]; sil = edge(body, .42, 3.0); o[box] = o[box] * (1 - sm(sil, .46, .60)[..., None]) + V(.010, .004, .002) * sm(sil, .46, .60)[..., None]
    c, A, _ = flow(rgb, KC, .28, 1.6, .75); C = np.zeros((H, W, 3), f32); C[c] = A; C = C[box]; e = edge(K, .24, 2.2); cov = sm(e, .43, .57) * sm(sil, .44, .56)
    h = blur(sm(e, .30, .95).astype(f32), .22 * Q) * 1.1 + blur((lum_(C) * 3.2).astype(f32), .18 * Q); gy, gx = np.gradient(h, 1. / Q); rel = np.clip(1 + .17 * (gx * .55 + gy * .8), .7, 1.25); g1, g2, g3 = tex(N1, x / 16, y / 16, 1.), tex(N3, x / 7, y / 7, 1.), tex(N4, x / 15, y / 15, 1.3); pit = sm(g3, 1.3, 2.1)
    C = C * (rel * (1 + .07 * g1 + .08 * g2 - .30 * pit))[..., None]; lay(o, box, np.clip(C * .90, 0, 1).astype(f32), cov)
    e = sm(blur(up(eye.astype(f32))[box], .34 * Q), .40, .60); d = np.hypot((x - 45.6) / 2.6, (y - 52.8) / 2.1); lay(o, box, (V(.52, .0, .0) * (.45 + .75 * np.clip(1.1 - d, 0, 1))[..., None]).astype(f32), e)
    e = sm(blur(up(teeth.astype(f32))[box], .22 * Q), .36, .58); lay(o, box, (V(.50, .41, .29) * (1 - .35 * sm(y, 58.5, 61))[..., None]).astype(f32), e)
    gr = greens(rgb) & (XX < 16) & (YY > 178); o[:] = leafage(o, rgb, gr, 12, (.8, 1.35), .8, 1.1, .4)
def hinge(o, R):
    """what the bridge turns on: a heavy oak block let into the sill, and in its worn hole the end of the round axle"""
    under(o, [(264, 180), (284, 179), (286.4, 193), (264, 193)], .75, .8); q = [(265.4, 193), (265.2, 180.6), (283.8, 179.6), (284, 193)]
    c, x, y = win(264, 178, 285.5, 192.01); g, g1 = tex(N3, y / 5 + 3, x / 90, 1.), tex(N1, y / 7, x / 60, 1.); ck = np.exp(-(tex(N2, y / 9 + 2, x / 80, 1.) / .05) ** 2); D = np.minimum.reduce(edges(q, x, y)) + .14 * tex(N1, x / 14, y / 14, 1.); dx, dy = x - 274.6, y - 187.2; d = np.hypot(dx, dy) + .14 * tex(N1, np.arctan2(dy, dx) * .5, 0 * x, 1.)
    L = (.31 + .15 * np.exp(-(np.hypot(x - 276.5, y - 184) / 6.) ** 2)) * np.interp(x, (265, 268.5, 273, 284), (.30, .62, 1., .92)) * (1 + .24 * g + .20 * g1 - .45 * ck) * (1 + .35 * np.exp(-((y - 180.6 + (x - 265) * .054) / .45) ** 2)); lay(o, c, ramp(np.clip(L, .01, 1), R), sm(D, -.05, .2))
    lay(o, c, o[c] * .45, sm(d, 4.5, 3.5) * .8); lay(o, c, V(.012, .005, .003), sm(d, 3.75, 3.45)); u, v = dx - .25, dy - .3; r_ = np.hypot(u, v * 1.03) + .10 * tex(N2, np.arctan2(v, u) * .6, 0 * x + 2, 1.)                    # worn hole; the axle sits low in it
    sp = np.exp(-(np.abs(np.sin(np.arctan2(v, u) * 1.5 + .6)) * r_ / .16) ** 2) * sm(r_, 2.5, .4); A_ = (.27 + .05 * np.sin(r_ * 9 + .6 * tex(N1, x / 6, y / 6, 1.))) * (1 - .20 * u / 2.6 - .28 * v / 2.6) * (1 - .55 * sp) * (1 + .12 * tex(N3, x / 7, y / 7, 1.)) * (1 - .5 * sm(r_, 2.1, 2.8)); lay(o, c, ramp(np.clip(A_, .01, 1), R), sm(2.75 - r_, -.05, .2))
def main():
    from paint_rooms import original
    web = sys.argv[1]; down_ = '49' in sys.argv; n = 49 if down_ else 47; stage = next((q for q in sys.argv[2:] if not q.isdigit()), ''); _, rgb, L = original(web, 47); a = rgb.astype(int); r, g, b_ = a[..., 0], a[..., 1], a[..., 2]; sat = a.max(-1) - a.min(-1); y0 = lum_(rgb.astype(f32) / 255)
    beam = lambda y, s: (170.2 if s == 0 else 180.4 if s == 1 else 187.6) + .483 * y
    BM = (XX > beam(YY, 0) - 3.2) & (XX < beam(YY, 2) + 1) & (YY < 183); gr = greens(rgb) & (YY > 143); tower = (XX >= 283.6) & (YY < 172); CH = area([(214, 63), (284, 4), (286, 22), (222, 72)]) & (r < 170); ST = area([(-1, -1), (37, -1), (42, 9), (41, 16), (37, 25), (37, 36), (41, 42), (43, 40), (58, 58), (56, 63), (49, 62), (43, 60), (43.5, 90), (40, 118), (33, 141), (33, 168), (35, 172), (33, 177), (51, 177), (51, 192), (-1, 192)])
    if down_:            # with the bridge down the land behind it can be seen: those parts come from room 49's own picture, only its chains are taken out
        rgb47, lit47 = rgb, BM & (XX < beam(YY, 1) - 1) & (y0 > .05); b49 = original(web, 49)[1]; gone = (BM | CH | grow((rgb != b49).any(-1), 1) & (XX > 150)) & (YY < 171) & (XX < 283); rgb = np.where(gone[..., None], b49, rgb).astype(rgb.dtype); a = rgb.astype(int); r, g, b_ = a[..., 0], a[..., 1], a[..., 2]; sat = a.max(-1) - a.min(-1); y0 = lum_(rgb.astype(f32) / 255); gr = greens(rgb) & (YY > 143)
        links_ = sum((np.abs(XX + .5 - np.interp(YY + .5, (v0, v1), (u0, u1))) < 2.4).astype(int) for u0, v0, u1, v1 in (FAR, NEAR)) > 0; BM = links_ & (YY < 171) | BM & (YY >= 171); CH = links_ & gone; BM &= YY < 183
    # the far country, the sky and the low sun: everything that stands in front taken out first and the picture carried on behind it
    front = BM | CH | ST | tower; w = (~front).astype(f32); f = rgb.astype(f32) / 255; back = f.copy(); rr = 1.2
    for rr in (1.0, 2.0, 4.0, 9.0): z = np.dstack([blur(f[..., j] * w, rr) / (blur(w, rr) + 1e-4) for j in range(3)]); ok = blur(w, rr) > .02; back = np.where(((back == f).all(-1) & front & ok)[..., None], z, back)
    bl = lum_(back); rng = np.max([np.abs(np.roll(np.roll(back, u, 0), v, 1) - back).max(-1) for u in (-2, -1, 0, 1, 2) for v in (-2, -1, 0, 1, 2)], 0); flat = (rng < .085) & (YY < 95) & (back[..., 0] > .7); even = back.copy(); wt = flat.astype(f32); ev = np.dstack([blur(back[..., j] * wt, 2.2) / (blur(wt, 2.2) + 1e-3) for j in range(3)]); even[flat] = ev[flat]; even[:3] = np.where((YY[3:4] * 0 + 1)[..., None] > 0, even[3:4], even[:3])
    sky = (back[..., 0] > .765) & (back[..., 1] > .43) & (YY < 86); low = calm_(even, .075, 1, 1); c = np.where(sky[..., None], even, low); A = flow(big(c, .44, .6), 1.5); sk = sm(enlarge(blur(sky.astype(f32), .5), .4), .35, .65)[..., None]; far = sm(GY, 70, 125)[..., None]; rl = 1 + (relief(GX * 1.3, GY * 1.6, 4, .55) - 1)[..., None] * (.25 + .55 * far); land = pc.kuwahara((A * rl).astype(f32), 2); o = (land * (1 - sk) + A * sk).astype(f32)
    if stage == 'base': return finish(None, web, n, o)
    # the meadow: bushes one leaf after another, and the trodden path
    path = (r > g * 1.35) & (r > 55) & (YY > 153) & (XX > 138) & (XX < 262) & ~BM & ~((XX > 240) & (YY > 175)); path = closed(path, 1); o = earth(o, rgb, path, 5, .0, .8, 1.05)
    gm = gr & ~path; mead = closed(gm | (YY > 160) & (XX > 34) & (XX < 262) & ~path, 3) & ~path & (YY > 145); d_ = enlarge(blur(mead.astype(f32), .9), .5)[..., None]; dim = np.dstack([enlarge(blur(rgb[..., j] / 255. * mead, 1.8) / (blur(mead.astype(f32), 1.8) + 1e-2), .8) for j in range(3)]); o = (o * (1 - d_) + dim * .55 * (1 + .25 * grit((H, W), 1.6, .9, 3))[..., None] * d_).astype(f32); o = leafage(o, rgb, gm & (g > 18), 3, (.8, 1.5), .62, 1.0, .5); tops = gm & (g > 62) & (YY > 154); o = leafage(o, rgb, tops, 8, (.8, 1.35), .8, 1.2, .35)
    # the meadow lies far below and behind the bridge: it melts into haze, most at its far edge, a little less towards us; the path with it
    soft = [np.dstack([blur(o[..., j].astype(f32), k * Q) for j in range(3)]) for k in (.22, .50, .95)]; t_ = np.clip(np.interp(GY, (150, 168, 192), (2., 1.1, .35)), 0, 2)[..., None]; hz = soft[0] * np.clip(1 - t_, 0, 1) + soft[1] * (1 - np.abs(t_ - 1)).clip(0, 1) + soft[2] * np.clip(t_ - 1, 0, 1); mw = ((mead | path | gm) & (YY > 143) & ~BM).astype(f32); cl = lambda k: np.dstack([up(blur(rgb[..., j] / 255. * mw, k) / (blur(mw, k) + .03)) for j in range(3)]); own = cl(.85) * (1 - t_ / 2) + cl(1.25) * t_ / 2; own = np.clip(own + .9 * (own - cl(3.0)), 0, 1); hz = hz * .42 + own * .62 * np.where(GY < 165, sm(up(blur(mw, 1.6)), .05, .75), 1)[..., None]; md = sm(blur(up(((mead | path | gm) & (YY > 143)).astype(f32)), 1.2 * Q), .04, .45)[..., None]; o = (o * (1 - md) + hz * md).astype(f32)
    # chains, then the drawbridge itself
    if down_:
        keep = o.copy(); fall = sm(GY, 78, 112)[..., None]
        for (u0, v0, u1, v1), hi, lo_, ph in ((FAR, (.38, .135, .010), (.56, .30, .045), 0.), (NEAR, (.45, .165, .012), (.64, .37, .10), .3)): q_ = o.copy(); links(o, (u1, v1), (u0, v0), hi, ph); links(q_, (u1, v1), (u0, v0), lo_, ph); o = o * (1 - fall) + q_ * fall
    else:
        links(o, (218.6, 62.0), (287.5, 4.2), (.60, .27, .035)); links(o, (225.4, 66.4), (287.5, 16.0), (.45, .165, .012), .3)
    bx = lambda y, k: (beam(y, k), y); lit = lit47 if down_ else BM & (XX < beam(YY, 1) - 1) & (y0 > .05); RL = own_ramp(rgb47 if down_ else rgb, lit, 6, 1.15); RD = [(0, (.012, .004, .002)), (.3, (.060, .008, .004)), (.6, (.125, .020, .008)), (1, (.21, .050, .020))]
    if not down_: o = bridge(o, rgb, lit, y0, RL, RD)
    # the gate tower: rough blocks, each where the original has it
    b = Brush(); b.poly([(284.2, -1), (321, -1), (321, 193), (284, 193), (283.4, 100)], V(.030, .020, .013)); b.poly([(288, 171), (288, 86), (292, 80.5), (300, 80), (306, 84), (310, 92), (311.6, 100), (311.6, 171)], V(.006, .004, .003)); o = b.onto(o, 1.2)
    ar = (XX >= 284) & (YY < 192) & (y0 > .045) & ((YY < 170) | (XX >= 312)); GR = own_ramp(rgb, ar & (y0 > .06) & (r < b_ * 2.5), 6, 1.2); lab = segments(rgb, ar, 17, 7, 5, r=.40); W_ = hulls(lab, -.13, .8); old_wall(o, W_, field(rgb, None, .9), GR, seed=4, gap=.0, round_=2.6, relief=.62, gain=1.2, uneven=.45)
    # the sill, the block that carries the axle, the pillar with its dragon
    sill = (YY > 169) & (XX > 240) & (XX < 312) & (sat < 90) & (y0 > .10) & (b_ > 20); SR = own_ramp(rgb, sill, 6, 1.2); b = Brush(); b.poly([(240.6, 175.8), (254.8, 175.8), (260.8, 188.4), (264, 188.6), (265, 193), (248, 193), (247.6, 188.8), (242, 188.6)], V(.035, .026, .018)); b.poly([(270.6, 170.4), (300, 170.4), (312, 180), (312, 193), (284, 193), (283, 181), (273, 179)], V(.035, .026, .018)); o = b.onto(o, 1)
    # both ends of the sill are laid in short worn bricks, row behind row with staggered joints that slope the way the bridge does; the wall's face shows below them
    def paving(t, b, ys_, cuts, g=.22):
        """t, b: (y, left, right) of the far and the near edge; ys_: the rows; cuts: where each row is jointed, 0..1"""
        X = lambda u, y: (lambda f: (t[1] + (b[1] - t[1]) * f) * (1 - u) + (t[2] + (b[2] - t[2]) * f) * u)((y - t[0]) / (b[0] - t[0])); return [[(X(u, y) + g, y + g), (X(v, y) - g, y + g), (X(v, z) - g, z - g), (X(u, z) + g, z - g)] for y, z, c in zip(ys_, ys_[1:], cuts) for u, v in zip(c, c[1:])]
    e_ = lambda y: beam(y, 0) - .5; face = lambda y, z, xs: [[(u + .3, y), (v - .3, y), (v - .3, z), (u + .3, z)] for u, v in zip(xs, xs[1:])]
    P = paving((176.0, 240.8, e_(176)), (188.4, 242.4, e_(188.4)), (176.0, 179.8, 183.9, 188.4), ((0, .44, 1), (0, .24, .66, 1), (0, .40, .78, 1))) + face(189, 193, (248.2, 253.4, 259.0, 264.4))
    P += paving((170.8, 271.0, 299.8), (181.6, 276.2, 311.4), (170.8, 174.0, 177.6, 181.6), ((0, .24, .50, .76, 1), (0, .13, .37, .62, .87, 1), (0, .25, .49, .75, 1))) + face(182.6, 187.8, (284.2, 289.6, 295.8, 301.0, 306.4, 311.2)) + face(188.5, 193, (284.2, 286.8, 292.6, 298.2, 303.8, 311.2))
    carved(o, P, np.clip(blur(y0 * sill, 1.6) / (blur(sill.astype(f32), 1.6) + .02), 0, 1) * sm(320 - XX, 6, 34) * np.where(YY < 182, 1.0, .75), SR, seed=9, gap=.02, round_=1.2, wob=.34, relief=.75, rough=.7, gain=1.08, mortar=(.110, .080, .052))
    if down_: keep = o.copy(); o = lowered(o, b49, RL, RD); u0, v0, u1, v1 = NEAR; q_ = o.copy(); links(q_, (u1, v1), (u0, v0), (.50, .41, .30), .3); m_ = sm(GY, 168.5, 172)[..., None]; o = o * (1 - m_) + q_ * m_; o = eye_(o, 141.0, 187.0)
    hinge(o, own_ramp(rgb, (YY > 178.5) & (XX > 265) & (XX < 284) & (y0 > .08), 5, 1.2))
    before = o.copy(); dragon(o, rgb, ST, (lambda q: deck_end(q, before)) if down_ else None)
    finish(None, web, n, o, light=dict(ambient=.95, lights=[]))
    if down_:            # the near chain passes in front of people: cut the front layer to the chain as drawn, not to the original's pixels
        from PIL import Image
        u0, v0, u1, v1 = NEAR; bl, wh = np.zeros_like(o), np.ones_like(o); links(bl, (u1, v1), (u0, v0), (.5, .5, .5), .3); links(wh, (u1, v1), (u0, v0), (.5, .5, .5), .3); cov = np.clip(1 - (wh - bl).mean(-1), 0, 1); k_ = Q // 4; cov = cov.reshape(cov.shape[0] // k_, k_, cov.shape[1] // k_, k_).mean((1, 3))
        q = f'{web}/handdrawn/room49/fg.png'; im = np.array(Image.open(q).convert('RGBA')); yy, xx = np.mgrid[0:im.shape[0], 0:im.shape[1]] / 4.; near = (np.abs(xx - np.interp(yy, (v0, v1), (u0, u1))) < 7) & (yy > 80) & (xx < 283) & (xx > 130); im[..., 3] = np.where(near, (cov * 255).astype(np.uint8), im[..., 3]); Image.fromarray(im).save(q)
        # room 49's own moving figures are written by sprite_finish.py: keep them listed
        q = f'{web}/handdrawn/room49/manifest.json'; man = json.load(open(q)); man['files'].update({z[:-4]: z for z in sorted(os.listdir(f'{web}/handdrawn/room49')) if z.startswith('sprite_')}); json.dump(man, open(q, 'w'), indent=1)
if __name__ == '__main__': main()
