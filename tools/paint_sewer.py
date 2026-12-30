#!/usr/bin/env python3
"""Usage: paint_sewer.py <web_dir>    Paints Room 7 (the sewer outlet) for the hand-drawn set as a stage set (paint_stage.py). Notes: notes/art_direction_rooms.md. A corner in the open at night: no torch, a cold
even light from above. Diermot's fall (sprite_0416) belongs to sprite_finish.py and is left alone."""
import sys
from paint_stage import *

class Yard(Stage):
    def light(s, P, N, A):
        key = norm(V(-.38, .72, -.62)[None])[0]; d = np.maximum((N @ key + .18) / 1.18, 0); up = .5 + .5 * N[..., 1]
        return (V(.080, .084, .090) * (.5 + .8 * up)[..., None]) * A[..., None] + (d * .50)[..., None] * V(1.0, 1.0, .99) * A[..., None] ** .6
    def relief(s):
        """the original's stones are cushions: bright on the crown, turning away into the joint; the corners of the yard are nearly black. A factor for the finished tones (H, W)"""
        out = np.ones((H, W), f32)
        for k in (1, 2, 3):
            m = (s.sid == k) & ~s.open; A, tu, n = s.walls[k]; P = s.P[m]; u, v = (P - A) @ tu, P[..., 1]; d, i, lu, lv = s.co[k](u, v); a = lu - {1: 0, 2: -.10, 3: -.10}[k] - .24 * (hash1(i, 71) - .5); b = lv - .13 - .18 * (hash1(i, 72) - .5); e = np.clip(1 - (a / .60) ** 2 - (b / .66) ** 2, 0, 1)
            q = np.abs(u) if k != 1 else np.minimum(P[..., 0] - s.walls[2][0][0], s.walls[3][0][0] - P[..., 0]); face = (.36 + .86 * e ** .75 + .22 * lv) * (.70 + .60 * hash1(i, 73)); edge = sm(d, -.004, .045); out[m] = mix(.62, face, edge) * (1 - .82 * np.exp(-np.maximum(q, 0) / .24))
        return out
class Breach(Door):
    """a hole broken through a wall: no dressed stones round it, its edge follows whichever stones have stayed"""
    def out(s, u, y):
        """distance outside the outline `s.pts` (metres along the wall, height)"""
        p = s.pts; best = np.full(np.shape(u), 1e9, f32); ins = np.zeros(np.shape(u), bool); u = u + .030 * tex(N1, u, y, .8) + .010 * tex(N3, u, y, .9); y = y + .024 * tex(N2, u, y, .8)
        for a, b in zip(p, np.roll(p, -1, 0)):
            e = b - a; t = np.clip(((u - a[0]) * e[0] + (y - a[1]) * e[1]) / (e @ e), 0, 1); best = np.minimum(best, (u - a[0] - t * e[0]) ** 2 + (y - a[1] - t * e[1]) ** 2)
            if a[1] != b[1]: ins ^= ((a[1] > y) != (b[1] > y)) & (u < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0])
        return np.where(ins, -1, 1) * np.sqrt(best)
    def dress(s, u, y): return np.full(np.shape(u), -1., f32), np.zeros(np.shape(u), np.int32), s.out(u, y)

def main():
    from paint_rooms import original
    web = sys.argv[1]; rgb = original(web, 7)[1]; s = Yard(147, 80, 1.5, 117, -70, (115, (66, 152)), (180, (230, 152)), [], 700, (.31, .39, .36, .78))
    u0, t0 = s.along(2, 101); u1, t1 = s.along(2, 82.5); s.doors[2].append(Breach((u0 + u1) / 2, abs(u1 - u0) / 2, s.high(91, (t0 + t1) / 2), .30, .9, 3, .30, .0)); hole = []
    for x, y in ((83, 83.5), (89, 82), (96, 82.5), (98.5, 87), (95.5, 91), (100, 93.5), (100.5, 99), (98.5, 102.5), (101.5, 106), (104, 111), (102.5, 114.5), (98, 116.5), (102, 119.5), (104, 124), (102, 134), (79, 152), (78.4, 127), (82.4, 125.6), (84.6, 122.5), (84.8, 114.5), (82, 110.5), (80.8, 106), (80.6, 98), (80, 94), (82.6, 90)): u, t = s.along(2, x); hole.append((u, s.high(y, t)))
    s.doors[2][-1].pts = np.array(hole, f32)
    def ground(P):
        x, z = P[:, 0], P[:, 2]; mx, mz = (128 - s.cx) * 1.5 / 53, 1.5 * F / 53; e = .012
        h = lambda x, z: .34 * np.exp(-((x - mx) / .75) ** 2 - ((z - mz) / .95) ** 2) + .055 * tex(N1, x, z, 1.7) + .030 * tex(N2, x, z, .7) + .012 * tex(N3, x, z, 1.0)
        h0 = h(x, z); N = norm(st(-(h(x + e, z) - h0) / e, 1 + 0 * x, -(h(x, z + e) - h0) / e)); a = V(.36, .235, .13) * (1 + .22 * tex(N1, x, z, 1.3) + .16 * tex(N3, x, z, .7))[:, None]; return a * s.light(P, N, np.ones(len(x), f32)) * 1.3
    s.build(ground, lambda P: np.zeros((len(P), 3), f32)); print('built', flush=True)
    # the mouth of the sewer: a ring of wedge stones, the pipe going back into the dark, its floor worn and wet
    X, Y, R0, R1 = 163.6, 69.6, 10.0, 13.9; c = (slice(53 * Q, 87 * Q), slice(147 * Q, 181 * Q)); x, y = GX[c] + .25 * tex(N1, GX[c] / 22, GY[c] / 22, .55), GY[c] + .25 * tex(N2, GX[c] / 22, GY[c] / 22, .55); r = np.hypot(x - X, y - Y); a = np.arctan2(y - Y, x - X); w = (a / (2 * np.pi) + .5) * 13 + .12 * np.sin(a * 5); k = np.floor(w); f = w - k
    R1_ = R1 + .7 * (hash1(k.astype(int), 51) - .5); d = np.minimum(np.minimum(r - R0, R1_ - r), (.5 - np.abs(f - .5)) * 2 * np.pi * r / 13) / 22; s.lin[c] = np.where(((r > R0) & (r < R1_ + .5))[..., None], s.masonry(c, d, 700 + k.astype(int), 1.0, .05, .07) * 1.25, s.lin[c])
    hit = np.zeros(x.shape, f32); an = np.zeros(x.shape, f32); todo = r <= R0
    for t in np.linspace(0, 1, 90): qx, qy, qr = X - 7.6 * t, Y - 3.6 * t, R0 * (1 - .86 * t); rr = np.hypot(x - qx, y - qy); m = todo & (rr >= qr); hit[m] = t; an[m] = np.arctan2(y - qy, x - qx)[m]; todo &= ~m
    hit[todo] = 1; dep = np.log(1 / (1 - .86 * hit)); row = dep * 3.4 + .06 * tex(N1, an, dep, 1.3); kr = np.floor(row); wv = (an / (2 * np.pi) + .5) * 9 + .5 * (kr % 2); jn = np.minimum(np.minimum(wv % 1, 1 - wv % 1) * 3.0, np.minimum(row % 1, 1 - row % 1) * 1.6); kd = (kr * 31 + np.floor(wv)).astype(np.int32)
    lit = (.10 + .90 * np.clip(np.cos(an - .55), 0, 1) ** 1.2) * np.exp(-dep / .75) * (.55 + .75 * hash1(np.abs(kd), 74)); s.lin[c] = np.where((r <= R0)[..., None], (V(.21, .21, .21) * (lit * (.10 + .90 * sm(jn, .05, .42)) * (1 + .25 * tex(N3, x / 22, y / 22, 1.3)))[..., None]), s.lin[c]); s.lin[c] *= (1 - .75 * np.exp(-((r - R0) / .5) ** 2))[..., None]
    # the slabs over the drain, worn round at the edges
    def slab(p, seed, lum=1.0, thick=0.0):
        p = np.array(p, f32); mid = p.mean(0); x0, y0 = np.floor(p.min(0) - 1).astype(int); x1, y1 = np.ceil(p.max(0) + 2 + thick).astype(int); c = (slice(y0 * Q, y1 * Q), slice(x0 * Q, x1 * Q)); gx, gy = GX[c] + .3 * tex(N1, GX[c] / 22 + seed, GY[c] / 22, .7), GY[c] + .22 * tex(N2, GX[c] / 22 + seed, GY[c] / 22, .7)
        def inside(gy): 
            d = np.full(gx.shape, 9., f32)
            for q0, q1 in zip(p, np.roll(p, -1, 0)): e = q1 - q0; n = V(-e[1], e[0]) / (np.hypot(*e) + 1e-6); n = n if n @ (mid - q0) > 0 else -n; d = -np.log(np.exp(-d * 2.2) + np.exp(-((gx - q0[0]) * n[0] + (gy - q0[1]) * n[1]) * 2.2)) / 2.2
            return d
        d = inside(gy); g = tex(N1, gx / 22, gy / 12, 3.1); g3 = tex(N3, gx / 22, gy / 12, 1.9); crack = np.exp(-(tex(N2, gx / 22, gy / 12, 3.7) / .045) ** 2) * sm(tex(N4, gx / 22, gy / 12, 4.1), -.2, .6); col = mix(V(.044, .044, .045), V(.038, .043, .030), sm(tex(N4, gx / 22 + 3, gy / 12, 2.9), .3, 1.5)[..., None]) * (lum * (1 + .22 * g + .22 * g3) * (1 - .6 * crack) * (.72 + .5 * sm(gy, p[:, 1].min(), p[:, 1].max())) * (.70 + .5 * sm(d, .6, 3.4)) * (1 + (3.4 + .9 * g3) * np.exp(-((d - .60) / .40) ** 2) * (.55 + .45 * sm(gy, p[:, 1].max(), p[:, 1].min()))))[..., None]
        if thick: b = sm(inside(gy - thick), -.05, .2)[..., None]; s.lin[c] = mix(s.lin[c], V(.075, .075, .078) * (lum * (1 + .2 * g3))[..., None], b)
        s.lin[c] = mix(mix(s.lin[c], V(.002, .002, .002), sm(d, -.8, -.1)[..., None]), col, sm(d, -.05, .25)[..., None])
    s.shade([(136, 119), (188, 118), (213, 146), (150, 147)], .97, .8)
    # the steps of the gutter under the outfall: worn stone edges catch the light from the left, black between them
    c = (slice(117 * Q, 134 * Q), slice(150 * Q, 190 * Q)); x, y = GX[c], GY[c]; col = np.zeros(x.shape + (3,), f32); al = np.zeros(x.shape, f32)
    for j, (xa, xb, yt, th) in enumerate(((152.0, 178.5, 120.2, 2.4), (152.8, 181.5, 122.7, 2.8), (153.6, 185.0, 125.6, 3.6), (155.8, 188.5, 129.2, 3.6))):
        e = y - yt - .22 * tex(N1, x / 22 + j * .7, 0 * x, 1.1) - .10 * tex(N3, x / 22 + j, 0 * x, .9); m = sm(e, -.10, .12) * sm(x, xa - .2, xa + .3) * sm(xb - x, 0, 1.5) * sm(yt + th - y, -.1, .1); w_ = (x - xa) / 14.5 + .37 * j + .25; k = np.floor(w_); jn = np.minimum(w_ - k, k + 1 - w_) * 7; fade = np.exp(-np.maximum(x - xa - 8, 0) / 11.0) * (1 - .15 * (x - xa) / 30); g = tex(N3, x / 22, y / 10 + j, 1.5)
        L = (.80 * np.exp(-((e - .48) / .40) ** 2) + .009 * sm(e, .5, 1.0)) * fade * (.75 + .5 * hash1((k + 9 * j).astype(int), 75)) * (1 + .22 * g) * (.12 + .88 * sm(jn, .10, .55)); col = mix(col, (V(.44, .44, .45) * L[..., None]), m[..., None]); al = np.maximum(al, m)
    s.lin[c] = mix(s.lin[c], col, al[..., None])
    slab([(136.6, 122.0), (149.6, 121.8), (152.0, 125.6), (136.2, 125.9)], 1, .72, .8); slab([(136.4, 127.4), (153.4, 127.2), (156.0, 132.0), (137.2, 133.0)], 2, .85, .7)
    slab([(149.8, 134.4), (166.6, 134.2), (170.4, 144.6), (150.6, 145.0)], 3, 1.0, .9); slab([(168.8, 134.2), (178.6, 134.6), (185.2, 144.0), (175.0, 145.0), (170.4, 139.4)], 4, .95, .9); slab([(182.6, 134.4), (196.6, 134.2), (209.4, 144.6), (190.2, 145.0)], 5, 1.0, .9)
    c_ = np.interp(GX, (70, 86, 98, 108, 117, 126, 137, 150, 215, 232), (152, 148.5, 141, 133, 124.5, 120.6, 121.5, 143, 145.5, 150)) + .8 * tex(N1, GX / 22, 0 * GX, 1.3) + .5 * tex(N3, GX / 22, GY / 22, 1.0); fm = (s.sid == 0) & ~s.open
    heap = np.where(fm, (.02 + .98 * sm(GY - c_ + 1.6 * tex(N3, GX / 22, GY / 22, .9), -1.6, 6.0) ** .8 * (1 - .85 * sm(GY, 148, 157))) * (.62 + .62 * np.exp(-((GX - 137) / 24) ** 2 - ((GY - 136) / 10) ** 2)) * np.clip(1 + .30 * tex(N1, GX / 22, GY / 9, 1.5) + .20 * tex(N2, GX / 22, GY / 9, .8) + .16 * tex(N3, GX / 22, GY / 11, 1.0), .25, 1.7) * (1 - .55 * sm(GX, 205, 226)), 1); keep = ((GX > 135.5) & (GY > 117) & (GY < 146.3)); heap = np.where(keep, np.maximum(heap, sm(GX, 135.5, 137)), heap)
    slabs = Brush(); [slabs.poly(q, V(1, 1, 1)) for q in ([(136, 121.7), (150, 121.7), (157, 133.2), (136, 133.2)], [(149, 133.8), (197, 133.8), (210, 145.6), (149, 145.6)], [(150, 117), (190, 117), (190, 134), (150, 134)])]; slabs = np.asarray(slabs.im, f32)[..., 3:] / 255 * keep[..., None]
    heap = np.where((GX > 149) & (GY < 146.3) & (slabs[..., 0] < .5) & fm, .05, heap); heap = np.where((GX > 134) & (GY < 121.6) & fm, .05, heap); heap = np.where(slabs[..., 0] > .5, 1, heap); g_ = grade(s.lin) * heap[..., None]; g_ = np.where(s.open[..., None], g_ * .24, g_); y = (g_ * V(.3, .59, .11)).sum(-1, keepdims=True); rel = s.relief(); rel[53 * Q:87 * Q, 147 * Q:181 * Q] = np.where(r < R1 + .6, 1, rel[53 * Q:87 * Q, 147 * Q:181 * Q]); g_ = g_ * np.where(fm, 1, rel)[..., None]; y = y * np.where(fm, 1, rel)[..., None]; cold = mix(y * V(1.0, 1.0, 1.02), g_, .45); earth = y * mix(mix(V(2.0, .62, .25), V(1.52, .88, .30), sm(y, .04, .20)), V(1.30, .93, .62), sm(y, .24, .55)); g_ = np.where(fm[..., None], mix(earth, cold, slabs), cold)             # cold grey stone, brown earth: the original's two colours
    o = paintwork(g_); o = np.clip(o * (1 + np.where(fm, .05, .085) * tex(N3, GX / 22 + GY / 60, GY / 22, 1.6) + .05 * tex(N3, GX / 22, GY / 22, .7))[..., None], 0, 1); o = np.clip(o + .55 * (o - blur(o, 2.6)) + .35 * (o - blur(o, 14)), 0, 1); print('painted', flush=True)
    fl = (s.sid == 0) & ~s.open; R = np.random.default_rng(7); at_ = lambda x, y: rgb[int(np.clip(y, 0, 191)), int(np.clip(x, 0, 319))] / 255
    # loose earth: clods and pebbles where the original scatters its browns
    ys_, xs_ = np.where((rgb[..., 0] > rgb[..., 2] + 20) & (np.arange(192)[:, None] > 119)); b = Brush()
    for i in R.permutation(len(xs_)):
        for _ in range(2):
            px, py = xs_[i] + R.uniform(-.3, 1.3), ys_[i] + R.uniform(-.3, 1.3); g = at_(xs_[i], ys_[i]); q = R.uniform(.16, .50) if R.random() < .9 else R.uniform(.55, 1.05); a_ = R.uniform(.35, .85)
            if R.random() < .3: b.oval(px + .1, py + .16, q * 1.1, q * .62, V(.03, .016, .010), a=.6); b.oval(px, py, q, q * .6, g * R.uniform(.7, 1.0), a=a_); b.oval(px - q * .25, py - q * .22, q * .45, q * .22, np.minimum(g * 1.35, 1), a=a_ * .8)
            else: d_ = R.normal(0, .5); b.line([(px - q, py - d_ * q), (px + q, py + d_ * q)], .20, g * R.uniform(.6, 1.1), a=a_ * .8)
    o = np.where(fl[..., None], b.onto(o, .6), o)
    # rusty pins left in the walls
    for px, py in ((110.4, 81.6), (185.4, 81.6), (211.6, 92.6)): b = Brush(); b.oval(px + .3, py + .5, 1.1, .8, V(0, 0, 0), a=.6); b.oval(px, py, .85, .65, V(.20, .085, .04)); b.oval(px - .2, py - .2, .35, .25, V(.42, .22, .11)); b.line([(px, py + .6), (px + .1, py + 3.6)], .7, V(.17, .07, .035), a=.35); o = b.onto(o, 1.2)
    # ivy and weeds: real leaves, sharp, each with its own light side and rib, hung like shingles where the original is green; laid over the finished light so that nothing softens them
    gr = (rgb[..., 1] > rgb[..., 0] * 1.35 + 6) & (rgb[..., 1] > rgb[..., 2] * 1.35 + 6); ys_, xs_ = np.where(gr); L_ = []
    for i in R.permutation(len(xs_)):
        px, py = xs_[i] + R.uniform(0, 1), ys_[i] + R.uniform(0, 1); g = rgb[ys_[i], xs_[i], 1] / 105
        if all((px - q[0]) ** 2 + (py - q[1]) ** 2 > 1.15 for q in L_): L_.append((px, py, g, R.uniform(1.05, 1.75)))
    weed = [q for q in L_ if q[1] > 96 and q[0] < 200 or q[1] > 143]; leaf = sorted([q for q in L_ if q not in weed], key=lambda q: -q[1]); pale = Brush(); b = Brush()
    for px, py, g, z in leaf: pale.oval(px + .7, py + 1.0, z, z, V(0, 0, 0))
    for i in range(0, len(leaf), 4):                                       # stems
        px, py = leaf[i][:2]; near = [q for q in leaf if 1.5 < np.hypot(q[0] - px, q[1] - py) < 5 and q[1] < py]
        if near: q = near[R.integers(len(near))]; b.line([(px, py), ((px + q[0]) / 2 + R.normal(0, .4), (py + q[1]) / 2 + .4), (q[0], q[1])], .26, V(.13, .10, .05))
    for px, py, g, z in weed:
        for _ in range(3): h = R.uniform(1.6, 4.2); l = R.normal(0, 1.0); x0 = px + R.uniform(-.8, .8); b.poly([(x0 - .20, py + 1), (x0 + l * .45 - .12, py + 1 - h * .6), (x0 + l, py + 1 - h), (x0 + l * .45 + .14, py + 1 - h * .55), (x0 + .20, py + 1)], (V(.035, .205, .030) if R.random() < .7 else V(.085, .22, .03)) * (.45 + .8 * g) * R.uniform(.6, 1.25))
    lobes = [(0, 1.05), (.26, .52), (.80, .50), (.60, .02), (.86, -.46), (.32, -.44), (0, -.24)]; full = lobes + [(-u, v) for u, v in lobes[-2:0:-1]]
    for px, py, g, z in leaf:
        an = R.normal(0, .55); cd, sd = np.cos(an), np.sin(an); T = lambda u, v, k=1.0: (px + (u * cd - v * sd) * z * k, py + (u * sd + v * cd) * z * k); g = np.clip(.30 + .62 * g, .3, 1) * R.uniform(.62, 1.18); base = (V(.045, .300, .040) if R.random() < .75 else V(.115, .310, .050)) * g
        b.poly([(u + .12, v + .22) for u, v in (T(*q, 1.10) for q in full)], V(.004, .022, .006)); b.poly([T(*q) for q in full], base * .70); b.poly([T(-u, v) for u, v in lobes], base * 1.28); b.line([T(0, -.24), T(0, .95)], .14, base * 2.0); b.line([T(0, -.1), T(-.58, .38)], .11, base * 1.75); b.line([T(0, -.1), T(-.62, -.34)], .11, base * 1.6); b.line([T(0, -.1), T(.58, .38)], .10, base * 1.15)
    ivy_, under = b, np.asarray(pale.im.filter(ImageFilter.GaussianBlur(Q * .45)), f32)[..., 3:] / 255
    # the few flowers
    b = Brush()
    for px, py, col in ((70, 148.6, (.62, .10, .08)), (68.8, 149.8, (.32, .19, .45)), (113.4, 112.6, (.60, .50, .47)), (113.4, 114.6, (.60, .09, .07)), (119.6, 113.2, (.46, .40, .60)), (121.6, 117.2, (.36, .23, .50)), (122.8, 115.8, (.50, .46, .60))):
        b.line([(px, py), (px + .4, py + 3)], .22, V(.02, .10, .015))
        for t in range(5): t = t * 1.257 + px; b.oval(px + .62 * np.cos(t), py + .5 * np.sin(t), .50, .42, V(*col) * (.85 + .25 * np.sin(t - 2)))
        b.oval(px, py, .28, .25, V(.62, .47, .12))
    petals = b
    def sludge(o, t):
        """the outfall: a thin run along the floor of the pipe that widens towards us, rolls over the lip and drops straight; t runs 0..1 and closes on itself"""
        c = (slice(63 * Q, 121 * Q), slice(150 * Q, 178 * Q)); x, y = GX[c], GY[c]; o = o.copy(); z = o[c].copy(); bed_ = z.copy()
        # in the pipe: a flat wet film lying in the round of the floor, wider as it comes nearer
        yy = np.clip(y, 65.5, 81); xc = np.interp(yy, (65.5, 69, 73, 77, 81), (156.4, 158.0, 160.2, 162.2, 163.6)); wd = np.interp(yy, (65.5, 69, 73, 77, 81), (.6, 1.2, 2.1, 2.9, 3.2)); q = (x - xc) / wd + .10 * tex(N1, y / 9, 0 * y + .2, 1.0); lip = 80.4 - .9 * q * q; film = sm(1 - np.abs(q), 0, .18) * sm(y, 65.3, 67) * sm(lip + .5 - y, 0, .5); near = sm(y, 67, 80)
        rip = np.sin(2 * np.pi * (y / 4.5 - 2 * t) - 2.2 * q * q + .8 * tex(N2, x / 22, y / 22, .8)); f_ = V(.150, .055, .018) * (.55 + .95 * near)[..., None] + (V(.46, .33, .19) * (np.clip(rip, 0, 1) ** 5 * .75 * near + .85 * np.exp(-((lip - y - .5) / .55) ** 2) * (1 - .5 * np.abs(q)))[..., None]); z = mix(z, bed_ * .12 + f_, (film * .93)[..., None])
        # over the lip it breaks into strands, close together at the top, thinning and parting as they fall
        drop = np.maximum(y - 79.6, 0); shade_ = np.exp(-(np.maximum(np.abs(x - 164.9) - 2.4, 0) / 1.3) ** 2) * sm(y, 80, 83) * sm(119 - y, 0, 2); wet = np.exp(-((x - 163.6) / 6.0) ** 2) * sm(y, 94, 117) * .4; z = z * (1 - np.maximum(.55 * shade_, wet))[..., None]; rr = np.random.default_rng(11)
        veil = sm(1 - np.abs((x - 163.5) / (2.7 + .006 * drop)), 0, .28) * sm(y, 79.8, 80.8) * sm(118 - y, 0, 1.5); vg = tex(N1, x / 5.5, (y - 18 * t) / 18, 1.0) + .6 * tex(N3, x / 7, (y - 18 * t) / 18, 1.0); z = mix(z, V(.205, .085, .028) * (1 + .22 * vg)[..., None], (veil * np.clip(1.02 - .007 * drop + .10 * vg, 0, .97))[..., None])
        for n, (x0, w, k) in enumerate(((160.95, .34, .5), (161.7, .60, .75), (162.5, .85, 1.05), (163.3, .80, 1.2), (164.2, .80, .8), (165.1, .60, .55), (165.8, .34, .4))):
            ph = rr.random(); sx = x0 + (x0 - 163.5) * .004 * drop + (.04 + .003 * drop) * np.sin(2 * np.pi * (y / 18 - t) + 6.3 * ph) + .02 * np.sin(2 * np.pi * (y / 6 - t) + 9 * ph); sw = w * (1 + .16 * np.sin(2 * np.pi * (y / 9 - t + ph))) * np.interp(drop, (0, 3, 38), (1.25, 1.0, .80)); e = (x - sx) / sw; end = (118.4, 118.8, 119, 119, 119, 118.6, 118.2)[n]
            gap = np.clip(.95 + .75 * np.sin(2 * np.pi * (y / 18 - t) + 17 * ph) * sm(drop, 6, 30), 0, 1) if n in (0, 1, 5, 6) else 1.0; a = sm(1 - np.abs(e), 0, .85) * sm(y, 79.4 + .3 * abs(n - 3), 80.6 + .3 * abs(n - 3)) * sm(end - y, 0, 1) * gap; body = mix(V(.20, .080, .024), V(.36, .205, .080), np.clip(.5 - .5 * e, 0, 1)[..., None]) * (.75 + .30 * k)
            gl = np.exp(-((e + .15) / .34) ** 2) * np.clip(.16 + 1.0 * np.sin(2 * np.pi * (y / 9 - t) + 11 * ph) * np.sin(2 * np.pi * (y / 18 - t) + 5 * ph + 1), 0, 1) * k * np.interp(drop, (0, 12, 38), (1.15, .85, .55)); z = mix(z, np.clip(body + V(.50, .42, .31) * gl[..., None], 0, 1), (a * .75)[..., None])
        o[c] = z
        # where it lands: a brown pool on the top step, seeping over the edges of the steps below
        b = Brush(); pool = lambda k, dx=0, dy=0: [(163.8 + dx + (9.0 + 1.0 * np.sin(3 * u + 1)) * k * np.cos(u), 118.7 + dy + (1.45 + .15 * np.sin(5 * u)) * k * np.sin(u)) for u in np.linspace(0, 6.283, 40, endpoint=False)]; b.poly(pool(1), V(.075, .022, .010)); b.poly(pool(.86, .1, .05), V(.175, .080, .024)); b.poly(pool(.55, -.6, .0), V(.275, .150, .055))
        for px, y0, y1, w in ((160.2, 119.6, 123.0, .9), (166.4, 119.7, 122.2, .7)): b.line([(px, y0), (px + .2, (y0 + y1) / 2), (px + .1, y1)], w, V(.185, .080, .025)); b.line([(px - .12, y0), (px + .05, y1 - .8)], w * .35, V(.42, .27, .13)); b.oval(px + .1, y1, w * .62, .45, V(.22, .10, .035))
        for u in (t % 1, (t + .5) % 1): b.oval(163.6, 118.5, 1.6 + 6.0 * u, .35 + .85 * u, V(.52, .37, .21), w=.22, a=float(.85 * (1 - u)))
        r_ = np.random.default_rng(5)
        for _ in range(12): vx, vy, ph = r_.normal(0, 3.0), r_.uniform(1.4, 3.6), r_.random(); u = (ph + t) % 1; b.oval(163.6 + vx * u, 117.9 - vy * 4 * u * (1 - u), .26, .26, V(.50, .35, .20), a=float(1 - u * .6))
        o = b.onto(o); return petals.onto(ivy_.onto(o * (1 - .72 * under)))
    spr = {}; clean = {}
    def after(z): 
        for t in range(3): full = down(sludge(z, t / 3)); spr.setdefault('f', []).append(full[60 * K:122 * K, 150 * K:176 * K])
        m = np.zeros((62 * K, 26 * K, 1), f32); yy, xx = np.mgrid[0:62 * K, 0:26 * K]; m[..., 0] = sm(np.minimum(np.minimum(xx, 26 * K - 1 - xx), np.minimum(yy, 62 * K - 1 - yy)).astype(f32), 0, 6); sprites['sprite_0417'] = (np.concatenate([np.dstack([q, m]) for q in spr['f']], 1), (-3, -5, 26, 62)); return sludge(z, 0)
    sprites = {}; bare = o; first = sludge(o, 0)
    # the light is measured with the sludge in place, then laid on the picture without it, so that its three frames can be painted over a clean wall
    one = lambda G: (G * V(.3, .59, .11)).sum(-1, keepdims=True); G = one(pc.plan(rgb, first)); mid = np.clip(first * G, 0, 1); G = G * mix(1, one(pc.plan(rgb, mid, s=3.0)), .75); finish_plain(s, web, 7, calm(bare * G) * (sm(GX, 57, 72) * sm(GX, 240, 224) * sm(GY, 3, 13) * sm(GY, 163, 151))[..., None], sprites, after)
def calm(o):
    """no stone burns out: the brightest greys are drawn together, as the original's stop at (182, 182, 182)"""
    y = (o * V(.3, .59, .11)).sum(-1, keepdims=True); return np.clip(o * np.where(y > .50, (.50 + .22 * (1 - np.exp(-(y - .50) / .22))) / np.maximum(y, .01), 1), 0, 1)
def finish_plain(s, web, n, o, sprites, after, light=dict(ambient=.62, lights=[[165, 105, 85, .40]])):
    """like finish(), for a picture whose light is already set"""
    from paint_rooms import original, edge
    y = (o * V(.3, .59, .11)).sum(-1); o[..., 2] = np.minimum(o[..., 2], y * 1.06 + .006); o = after(o); L = original(web, n)[2]; dst = f'{web}/handdrawn/room{n}'; bg = down(o); png(f'{dst}/bg.png', bg)
    for k, im in L.items(): png(f'{dst}/{k}.png', np.dstack([bg, down(edge(np.asarray(im)[..., 3] > 127)[..., None])]))
    man = json.load(open(f'{dst}/manifest.json')); man['boxes'] = {}; [man.pop(k, None) for k in ('glow', 'lamps')]; man.update(shadows=True, scale=K, light=light)
    for k, (im, box) in sprites.items(): png(f'{dst}/{k}.png', im); man['files'][k] = k + '.png'; man['boxes'][k] = list(box)
    json.dump(man, open(f'{dst}/manifest.json', 'w'), indent=1)
if __name__ == '__main__': main()
