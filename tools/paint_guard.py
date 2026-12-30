#!/usr/bin/env python3
"""Usage: paint_guard.py <web_dir>    Paints Room 3 (the guard room) for the hand-drawn set as a stage set (paint_stage.py). Notes: notes/art_direction_rooms.md. Run paint_rooms.py for the people and small things first."""
import sys
from paint_stage import *

def main():
    web = sys.argv[1]; s = Stage(150, 99.2, 1.60, 134.5, 62, (69, (26, 158)), (248, (286, 162)), [(232.5, 91, .42, 4.6)], 300)
    u0, t0 = s.along(3, 262.5); u1, t1 = s.along(3, 281.0); s.doors[3].append(Door((u0 + u1) / 2, (u1 - u0) / 2, s.high(99, t0), .36, .55, 5, 1.0, .26))
    u0, t0 = s.along(2, 45.5); u1, t1 = s.along(2, 27.5); s.doors[2].append(Door((u0 + u1) / 2, (u1 - u0) / 2, s.high(98, t0), .36, .40, 9, .9, .26))
    def ground(P):
        x, z = P[:, 0], P[:, 2]; h = lambda x, z: .020 * tex(N1, x, z, 1.6) + .008 * tex(N2, x, z, .7) + .004 * tex(N3, x, z, 1.4); e = .01; h0 = h(x, z); N = norm(st(-(h(x + e, z) - h0) / e, 1 + 0 * x, -(h(x, z + e) - h0) / e)); a = V(.36, .27, .085) * (1 + .20 * tex(N1, x, z, 1.4) + .13 * tex(N3, x, z, .8))[:, None]; return a * s.light(P, N, np.ones(len(x), f32))
    def ceiling(P):
        x, z = P[:, 0], P[:, 2]; q = x / .435 + .03 * tex(N1, z, x, 3.0); k = np.floor(q); f = q - k; a, g = wood(z, f * .435, (k + 60).astype(np.int32), (.42, .28, .155)); n = norm(st(.16 * g + .5 * (sm(f, .90, 1) - sm(1 - f, .90, 1)), -1 + 0 * g, 0 * g)); gap = sm(np.minimum(f, 1 - f) * .435, .006, .022); nail = np.exp(-(((f - .5) * .435 / .02) ** 2 + (((z + .3) % 1.9 - .95) / .02) ** 2)); L = V(2.9, .1, 8.2) - P; d2 = (L * L).sum(-1)
        return a * (gap * (1 - .6 * nail))[:, None] * (s.light(P, n, np.ones(len(x), f32)) + (3.4 / (d2 + 1.4))[:, None] * V(1.0, .70, .42))
    s.build(ground, ceiling); print('built', flush=True)
    s.lin[(GY > 61.0) & (GY < 62.6) & (s.sid == 1)] *= .25; s.quad([(69, 60.7), (248, 60.7), (248, 62.2), (69, 62.2)], 8, .07, 3, lum=.5)                  # the wall plate
    # the weapon rack
    for x in (152.4, 160.4, 191.4): s.shade([(x + .6, 92), (x + 2.2, 92), (x + 2.2, 128), (x + .6, 128)], .5, .5)
    for y in (102.6, 122.2): s.shade([(143, y), (205, y), (205, y + 1.6), (143, y + 1.6)], .55, .5)
    for j, (x, y) in enumerate(((152.4, 88), (160.4, 87), (191.4, 90))): s.quad([(x - .5, y), (x - .5, 129), (x + .5, 129), (x + .5, y)], 1.8, .05, 20 + j, (.46, .29, .15), .9)
    for j, y in enumerate((100.7, 119.9)): s.quad([(143, y), (204.5, y), (204.5, y + 1.9), (143, y + 1.9)], 2.8, .085, 30 + j, (.44, .28, .15), .8)
    # the table
    s.shade([(140, 160), (146, 140), (216, 140), (222, 160), (190, 164)], .35, 2.5)
    lg = (.25, .165, .095)
    for j, (x, w, y0, y1) in enumerate(((160.5, 4.0, 137, 153.5), (199, 4.0, 137, 153.5))): s.quad([(x, y0), (x, y1), (x + w, y1), (x + w, y0)], .8, .17, 40 + j, lg, .30)
    s.strip([(153, 147.6), (160, 144.5), (168, 141), (180, 138.8), (193, 140.8), (201, 144.2), (209, 147.6)], 2.1, 46, lg, .36, .4)
    for j, (x, w, y0, y1) in enumerate(((148.7, 5.0, 137, 160), (209.2, 5.0, 137, 160))): s.quad([(x, y0), (x, y1), (x + w, y1), (x + w, y0)], 1.0, .2, 42 + j, lg, .42)
    s.quad([(143.2, 135.2), (218, 135.2), (217, 139.4), (144.4, 139.4)], 3.4, .19, 45, (.33, .215, .12), .45); s.quad([(152.5, 127.8), (208, 127.8), (218.4, 135.4), (142.8, 135.4)], 3.4, .9, 47, (.44, .30, .17), .95, 4, .5)
    s.shade([(57, 142), (79, 142), (81, 145), (56, 147)], .8, 1.6)
    # the grille: a hole through the wall with its own lintel, jambs and worn sill
    c = (slice(86 * Q, 104 * Q), slice(95 * Q, 119 * Q)); x, y = GX[c] + .28 * tex(N1, GX[c] / 22, GY[c] / 22, .55), GY[c] + .22 * tex(N2, GX[c] / 22, GY[c] / 22, .55); d = np.full(x.shape, -9., f32); i = np.zeros(x.shape, int)
    for j, (x0, y0, x1, y1) in enumerate(((98.4, 87.8, 115.4, 91.5), (97.8, 91.5, 101.2, 95.3), (98.3, 95.3, 101.2, 98.0), (112.8, 91.5, 115.6, 94.6), (112.8, 94.6, 116.2, 98.0), (97.2, 98.0, 107.6, 100.9), (107.6, 98.0, 116.8, 100.7))): f = np.minimum(np.minimum(x - x0, x1 - x), np.minimum(y - y0, y1 - y)) / 22; n = f > d; d = np.where(n, f, d); i = np.where(n, 700 + j, i)
    s.lin[c] = np.where((d > -.02)[..., None], s.masonry(c, d, i, 1.0, .03, .07) * 1.25, s.lin[c]); w_ = np.minimum(np.minimum(x - 101.2, 112.8 - x), np.minimum(y - 91.5, 98.0 - y)); lit = np.maximum(sm(x, 103.0, 101.4) * .75, sm(y, 96.7, 97.9) * .9) * sm(y, 91.6, 94.5); hole = V(.0012, .001, .0012) + V(.030, .025, .020) * (lit * (1 + .35 * tex(N3, x / 22, y / 22, .8)))[..., None]; s.lin[c] = np.where((w_ > 0)[..., None], hole, s.lin[c])
    o = paintwork(grade(s.lin)); print('painted', flush=True); fl = (s.sid == 0) & (np.abs(s.lin).sum(-1) > 0); obj = np.zeros((H, W), bool); b = Brush()
    for p in ([(143, 134), (218, 134), (218, 139.6), (143, 139.6)], [(148.7, 137), (153.7, 137), (153.7, 160), (148.7, 160)], [(209.2, 137), (214.2, 137), (214.2, 160), (209.2, 160)], [(160.5, 137), (164.5, 137), (164.5, 153), (160.5, 153)], [(199, 137), (203, 137), (203, 153), (199, 153)], [(60, 116), (79, 116), (79, 144.5), (60, 144.5)]): b.poly(p, V(1, 1, 1))
    b.line([(153, 147.6), (160, 144.5), (168, 141), (180, 138.8), (193, 140.8), (201, 144.2), (209, 147.6)], 2.1, V(1, 1, 1)); obj = np.asarray(b.im)[..., 3] > 0
    o = straw(s, o, 110000, lambda x, z: .55 + .25 * np.tanh(tex(N1, x, z, 3.2)), [(.62, .47, .14), (.48, .35, .10), (.74, .58, .20), (.34, .24, .07)], seed=33, mask=fl & ~obj)
    f_ = (fl & ~obj)[..., None]; q = shadow(o, lambda b: (b.poly([(150, 154.5), (153, 161), (110, 166.5), (62, 173), (52, 170), (104, 162)], V(0, 0, 0)), b.poly([(197, 156), (211, 160.5), (203, 174), (185, 174)], V(0, 0, 0)), b.poly([(160, 151), (164, 154), (140, 159), (138, 157)], V(0, 0, 0))), 0, 0, 1.0, .62); o = np.where(f_, q, o)
    # what hangs on the walls
    steel, dk, brass = V(.62, .61, .62), V(.045, .042, .045), V(.66, .47, .10)
    def swords(b, c=None):
        z = lambda v: V(*v) if c is None else c
        for (x0, y0), (x1, y1) in (((26.0, 60.8), (40.2, 82.0)), ((44.2, 67.2), (29.6, 80.6))):
            d = V(x1 - x0, y1 - y0); d /= np.linalg.norm(d); n = V(-d[1], d[0]); p = lambda t, k: tuple(V(x0, y0) + d * t + n * k); L = float(np.hypot(x1 - x0, y1 - y0)); b.poly([p(0, 0), p(2.4, .75), p(L, .95), p(L, -.95), p(2.4, -.75)], z(steel * .42)); b.poly([p(0, 0), p(2.4, .75), p(L, .95), p(L, .1), p(2, .1)], z(steel * 1.15)); b.line([p(2.5, 0), p(L, 0)], .16, z(dk))
            b.line([p(L + .3, -3.1), p(L + .3, 3.1)], 1.25, z(brass * .55)); b.line([p(L + .1, -3.0), p(L + .1, 3.0)], .45, z(brass * 1.35)); b.line([p(L + .8, 0), p(L + 3.4, 0)], 1.1, z((.22, .12, .06))); b.oval(*p(L + 4.0, 0), .95, .95, z(brass * .8)); b.oval(p(L + 4, 0)[0] - .2, p(L + 4, 0)[1] - .25, .4, .4, z(brass * 1.5))
    o = shadow(o, lambda b: swords(b, V(0, 0, 0)), -.9, 1.2, .5, .65); b = Brush(); swords(b); o = b.onto(o)
    def heads(b, c=None):
        z = lambda v: V(*v) if c is None else c
        b.poly([(152.4, 84.6), (153.6, 88.5), (152.9, 92.6), (151.9, 92.6), (151.2, 88.5)], z(steel * .55)); b.poly([(152.4, 84.6), (153.6, 88.5), (152.9, 92.6), (152.4, 92.6)], z(steel * 1.3))
        b.poly([(160.4, 89.4), (163.0, 89.0), (163.9, 86.4), (165.2, 86.5), (167.2, 90.6), (166.4, 95.4), (164.9, 96.0), (163.6, 92.4), (160.4, 92.0)], z(steel * .75)); b.poly([(164.9, 86.5), (165.4, 86.7), (167.3, 90.6), (166.4, 95.4), (165.5, 95.8), (166.1, 91.0)], z(steel * 1.2)); b.poly([(160.2, 90.0), (156.8, 90.5), (156.8, 91.6), (160.2, 91.9)], z(steel * .6)); b.line([(160.4, 87.0), (160.4, 89.4)], .7, z(steel * .9))
        for k in (-1, 1): f = lambda *p: [(191.4 + k * x, y) for x, y in p]; b.poly(f((.4, 92.4), (3.4, 90.0), (6.2, 90.6), (6.6, 95.0), (5.2, 99.6), (3.2, 98.8), (2.4, 96.4), (.4, 96.6)), z(steel * (.85 if k > 0 else .65))); b.poly(f((5.3, 90.4), (6.2, 90.6), (6.7, 95.0), (5.2, 99.6), (4.6, 99.2), (5.7, 95.0)), z(steel * 1.4)); b.line(f((1, 93.0), (3.4, 91.0)), .25, z(steel * 1.3))
        b.line([(191.4, 87.6), (191.4, 92)], .8, z(steel)); b.line([(190.9, 91.8), (190.9, 97.2)], .5, z(dk))
    o = shadow(o, lambda b: heads(b, V(0, 0, 0)), .9, 1.3, .5, .7); b = Brush(); heads(b); o = b.onto(o)
    # its bars: hand-forged, pitted, each a little out of true; the torch catches their right-hand edges
    b = Brush()
    for j, bx in enumerate((103.2, 105.5, 107.7, 109.9, 111.8)):
        p = [(bx + .13 * np.sin(j * 2.7 + t * 2.2), 91.7 + 6.5 * t) for t in np.linspace(0, 1, 7)]; g = .75 + .22 * np.sin(j * 1.9 + 1); b.line(p, .95, V(.085, .070, .060) * g); b.line([(x + .24, y) for x, y in p[1:]], .34, V(.36, .30, .24) * g); b.line([(x + .1, y) for x, y in p[2:4]], .5, V(.25, .14, .075) * g); b.oval(bx, 98.1, .7, .3, V(.03, .025, .022))
    b.line([(101.3, 94.2), (112.7, 94.4)], .8, V(.10, .082, .068)); b.line([(101.6, 93.95), (112.6, 94.15)], .25, V(.33, .28, .22)); o = b.onto(o, .92)
    # the torch's bracket
    def br(b, c=None):
        z = lambda *v: V(*v) if c is None else c; b.poly([(229.6, 100.4), (235.4, 100.4), (235.0, 102.2), (230.0, 102.2)], z(.33, .30, .25)); b.line([(229.7, 100.6), (235.3, 100.6)], .35, z(.72, .66, .56)); b.line([(232.5, 97.4), (232.5, 109.6)], 1.7, z(.20, .115, .06)); b.line([(232.9, 97.4), (232.9, 109.2)], .45, z(.56, .34, .17)); b.poly([(231.0, 95.4), (234.0, 95.4), (233.7, 98.4), (231.3, 98.4)], z(.14, .07, .045)); b.line([(231.1, 96.0), (233.9, 96.0)], .5, z(.86, .44, .14)); b.poly([(230.8, 105.2), (234.2, 105.2), (233.5, 109.0), (231.5, 109.0)], z(.35, .32, .27)); b.line([(231, 105.4), (234, 105.4)], .3, z(.7, .66, .58))
    o = shadow(o, lambda b: br(b, V(0, 0, 0)), .2, 2.0, .6, .6); b = Brush(); br(b); o = b.onto(o)
    # skulls over the way out, with their red plumes
    bone = [(.10, .085, .070), (.24, .215, .18), (.44, .41, .35), (.66, .63, .55), (.86, .83, .74)]; red = [(.10, .008, .008), (.25, .012, .010), (.42, .022, .015), (.60, .05, .03), (.75, .14, .08)]
    o = blobs(o, [(264.6, 77.5, 1.6, 266.2, 72.5, 1.3), (266.2, 72.5, 1.2, 266.8, 71.4, .6)], red); b = Brush(); b.line([(281.0, 67.0), (276.4, 79.0)], .9, V(.34, .20, .08)); b.line([(280.7, 67.2), (276.2, 78.6)], .3, V(.66, .44, .20)); o = b.onto(o); o = blobs(o, [(281.6, 68.4, 1.5, 282.6, 74.2, 2.1), (282.6, 74.2, 2.1, 285.0, 81.0, .8)], red, detail=lambda x, y: .15 * np.sin(x * 3 + y * 1.2))
    for hx, hy, r, k in ((264.4, 80.6, .92, 1), (279.6, 80.4, 1.02, 1), (271.6, 78.4, 1.10, 1)):
        g = lambda x, y, a, b, c, d: np.exp(-(((x - hx - a * r) / (c * r)) ** 2 + ((y - hy - b * r) / (d * r)) ** 2) ** 2)
        def det(x, y, g=g, hx=hx, hy=hy, r=r): return -1.3 * g(x, y, -1.55, .55, 1.05, 1.0) - 1.3 * g(x, y, 1.35, .55, 1.0, 1.0) - 1.0 * g(x, y, -.05, 2.3, .5, .75) - .55 * (np.abs(np.sin((x - hx) * 3.4 / r)) < .4) * sm(y, hy + 3.3 * r, hy + 3.5 * r) - .4 * g(x, y, -3.0, 2.3, .8, 1.2)
        o = shadow(o, lambda b: b.oval(hx, hy + 1, 4 * r, 4 * r, V(0, 0, 0)), -.8, 1.2, .7, .6); o = blobs(o, [(hx, hy - 1.0 * r, 3.8 * r, hx, hy + .4 * r, 3.5 * r), (hx - .1, hy + 2.2 * r, 2.1 * r, hx - .1, hy + 4.0 * r, 1.7 * r)], bone, key=(-.45, .5, .7), detail=det, rough=.03, seed=hx)
    # the sack, tied at the neck
    hemp = [(.10, .058, .030), (.23, .135, .070), (.40, .245, .135), (.58, .375, .215), (.76, .53, .33)]; o = shadow(o, lambda b: b.oval(241, 137, 12, 2.2, V(0, 0, 0)), 0, 0, 1.2, .8)
    o = blobs(o, [(250.6, 123.6, 1.3, 252.4, 121.2, 2.0), (247.2, 122.8, 1.0, 248.6, 121.4, 1.2)], hemp, rough=.05); o = blobs(o, [(236.6, 132.6, 5.0, 243.0, 131.0, 6.2), (243.0, 131.0, 6.2, 246.4, 127.2, 6.0), (246.4, 127, 5.0, 249.8, 123.8, 1.6)], hemp, key=(-.35, .75, .55), rough=.05, detail=lambda x, y: -.22 * np.exp(-((x - 240.2 - .35 * (y - 131)) / .55) ** 2) - .16 * np.exp(-((y - 128.6 - .5 * (x - 246)) / .45) ** 2) * (x > 243) + .035 * np.sin(x * 9) * np.sin(y * 9), cut=lambda x, y: 138.2 - y)
    b = Brush(); b.line([(248.4, 122.6), (251.4, 124.8)], .7, V(.13, .07, .035)); b.line([(248.6, 122.4), (251.4, 124.4)], .25, V(.62, .42, .22)); o = b.onto(o)
    lb = Brush()
    for p in ([(148.7, 139.4), (153.7, 139.4), (153.7, 160), (148.7, 160)], [(209.2, 139.4), (214.2, 139.4), (214.2, 160), (209.2, 160)], [(160.5, 139.4), (164.5, 139.4), (164.5, 153), (160.5, 153)], [(199, 139.4), (203, 139.4), (203, 153), (199, 153)]): lb.poly(p, V(1, 1, 1))
    lb.line([(153, 147.6), (160, 144.5), (168, 141), (180, 138.8), (193, 140.8), (201, 144.2), (209, 147.6)], 2.1, V(1, 1, 1)); tb = Brush(); tb.poly([(152.5, 127.8), (208, 127.8), (218.4, 135.4), (218, 139.4), (143.2, 139.4), (142.8, 135.4)], V(1, 1, 1)); leg, top = (np.asarray(b.im, f32)[..., 3:] / 255 for b in (lb, tb))
    def barrel(o):
        """as the original has it: open top with an iron rim, one band round the belly and one at the foot, a lock hanging from the band; the left side is lost in the dark, the torch finds the right"""
        from paint_cell import kuwahara
        X0, X1, Y0, Y1 = 60.4, 78.9, 117.0, 142.4; cx, hw = (X0 + X1) / 2, (X1 - X0) / 2; c = (slice(112 * Q, 147 * Q), slice(57 * Q, 82 * Q)); x, y = GX[c], GY[c]; v = np.clip((y - Y0) / (Y1 - Y0), 0, 1); wd = hw * (.885 + .115 * np.clip(np.sin(np.pi * v), 0, 1) ** .8) + .05 * tex(N1, y / 22, 0 * y, .5); q = (x - cx) / wd; sag = 1.7 * np.sqrt(np.clip(1 - q * q, 0, 1)); yy = y - sag; body = sm(1 - np.abs(q), 0, .03) * sm(yy, Y0 - .3, Y0) * sm(Y1 - yy, -.1, .2)
        th = np.arcsin(np.clip(q, -.999, .999)); L = np.clip(.02 + .95 * sm(th, -.75, 1.15) ** 1.5 * (1 - .35 * sm(th, 1.15, 1.55)), 0, 1); f = th / .33 + .25; k = np.floor(f); fr = np.minimum(f - k, 1 - f + k); r = np.random.default_rng(9).uniform(.62, 1.12, 40)[k.astype(int) + 15]
        grain = tex(N3, th * 3.2 + k * 2.3, y / 34, .7) * .5 + tex(N1, th * 5 + k, y / 60, .5) * .5; wood_ = mix(V(.020, .014, .008), mix(V(.150, .098, .052), V(.335, .232, .130), sm(L, .25, .95)[..., None]), sm(L * r * (1 + .28 * grain), .04, .85)[..., None]) * (.10 + .90 * sm(fr, .02, .17))[..., None] * (1 - .35 * sm(v, .75, 1) - .22 * sm(.12 - v, 0, .12))[..., None]
        col = wood_; iron = V(.40, .375, .335); wear = tex(N3, th * 2, y / 22, .5)
        for yb, h in ((Y0 + 13.0, 1.75), (Y1 - .85, 1.7)): e = (yy - yb + .06 * tex(N1, th, 0 * th + yb, .6)) / (h / 2); on = sm(1 - np.abs(e), 0, .12); under = np.exp(-np.maximum(yy - yb - h / 2, 0) / .55) * (yy > yb); col = col * (1 - .75 * under * (1 - on))[..., None]; t = (.07 + .78 * L ** 1.4) * (1 - .55 * np.clip(e, -.2, 1)) * (1 + .22 * wear); col = mix(col, mix(iron, V(.33, .185, .095), (.55 * sm(wear, .1, 1.0))[..., None]) * t[..., None], on[..., None])
        out = o[c].copy(); out = mix(out, col, body[..., None])
        e = np.sqrt(((x - cx) / (hw * .885)) ** 2 + ((y - Y0) / 1.95) ** 2); rim = sm(1.0 - e, 0, .035); inn = sm(.80 - e, 0, .05); a = np.arctan2((y - Y0) / 1.95, (x - cx) / (hw * .885)); g = (.11 + .60 * np.clip(np.cos(a - .35), 0, 1) ** 1.6 + .07 * np.sin(a)) * (1 + .20 * wear); out = mix(out, iron * 1.05 * g[..., None], rim[..., None]); out = mix(out, V(.010, .007, .006) + V(.13, .080, .038) * (sm(-(x - cx) / hw, .15, .85) * .55 * sm(Y0 + .6 - y, 0, 1.6))[..., None], inn[..., None])
        out = mix(out, kuwahara(np.clip(out, 0, 1), 3), .8); o = o.copy(); o[c] = np.where((body + rim > .001)[..., None], out, o[c])
        b = Brush(); lx, ly = 69.7, 133.0                                       # the lock and its hasp
        b.poly([(lx - .9, ly - 2.0), (lx + .9, ly - 2.0), (lx + .7, ly + .2), (lx - .7, ly + .2)], V(.115, .106, .096)); b.line([(lx + .35, ly - 1.8), (lx + .3, ly)], .3, V(.36, .33, .29)); b.poly([(lx - 1.45, ly + .5), (lx + 1.45, ly + .5), (lx + 1.3, ly + 3.0), (lx + .35, ly + 4.0), (lx - .35, ly + 4.0), (lx - 1.3, ly + 3.0)], V(.045, .038, .034)); b.poly([(lx - 1.2, ly + .7), (lx + 1.25, ly + .7), (lx + 1.1, ly + 2.8), (lx + .2, ly + 3.7), (lx - 1.05, ly + 2.8)], V(.125, .115, .104)); b.poly([(lx + .55, ly + .7), (lx + 1.25, ly + .7), (lx + 1.1, ly + 2.8), (lx + .55, ly + 3.3)], V(.26, .24, .205)); b.oval(lx - .05, ly + 1.7, .32, .36, V(.02, .015, .013)); b.line([(lx - .05, ly + 1.8), (lx - .05, ly + 2.6)], .3, V(.02, .015, .013))
        r = np.random.default_rng(3)
        for _ in range(46): px = r.uniform(60.5, 79.5); py = 143.6 + r.uniform(-.5, 1.3) - .9 * ((px - cx) / hw) ** 2; d = r.normal(0, 1.0); g = .35 + .75 * sm(px, 62, 80); b.line([(px - 1.1, py + d * .45), (px, py - .15), (px + 1.1, py - d * .45)], .22, V(.25, .185, .055) * float(g) * r.uniform(.5, 1.1))
        return b.onto(o, .95)
    def after(o):                                                             # the table's own brown, not the straw's yellow
        from paint_rooms import original
        from trace_kit import settle
        rgb = original(web, 3)[1]; w = lambda draw: (lambda b: (draw(b), np.asarray(b.im, f32)[..., 3] / 255)[1])(Brush()); one = V(1, 1, 1)
        def rack(b):
            for x, y in ((152.4, 88), (160.4, 87), (191.4, 90)): b.poly([(x - .55, y), (x - .55, 127.8), (x + .55, 127.8), (x + .55, y)], one)
            for y in (100.7, 119.9): b.poly([(143, y), (204.5, y), (204.5, y + 1.9), (143, y + 1.9)], one)
        o = settle(o, w(rack), rgb, .74, .7); o = settle(o, w(lambda b: heads(b, one)), rgb, .74, .55); o = settle(o, w(lambda b: swords(b, one)), rgb, .86, .55, reach=1.0)
        y = (o * V(.3, .59, .11)).sum(-1, keepdims=True); o = mix(o, y * V(1.28, .95, .60) * .62, leg); return barrel(mix(o, y * V(1.36, .95, .52), top))
    box = (-5, -14, 24, 26); fl = flames(226, 87, box, [(232.4, 96.4, 3.4, 13, 1), (231.8, 96.6, 2.5, 8, 2.3)])
    finish(s, web, 3, o, {'sprite_0409': (fl, box)}, [1033], [(232, 92, 70, .20), (232, 92, 16, .25)], after, dict(ambient=0.34, lights=[[232, 92, 95, 0.80], [150, 150, 150, 0.18]]))
if __name__ == '__main__': main()
