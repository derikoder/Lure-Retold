#!/usr/bin/env python3
"""Stage sets for the hand-drawn rooms after 1 and 2: a room as a real space (floor, ceiling, back wall, two side walls that may splay), built from the perspective lines of the original, with
coursed masonry, arched doorways cut through the walls, timber and straw; lit, then painted with the brushes of room 1 (paint_cell.py). Used by paint_guard.py and paint_torture.py."""
import json, os
import numpy as np
from PIL import Image, ImageFilter
import paint_cell as pc
from paint_cell import K, SS, Q, W, H, F, f32, V, sm, mix, norm, tex, hash1, N1, N2, N3, N4, Courses, STONES, Brush, blur, kuwahara, paintwork, grade, down, small, grid, tongue, fire_colour, png
from paint_outer import wood
st = lambda *c: np.stack(np.broadcast_arrays(*c), -1).astype(f32)
ys, xs = np.mgrid[0:H, 0:W].astype(f32); GX, GY = (xs + .5) / Q, (ys + .5) / Q; del xs, ys

class Door:
    """an arched opening: centre along the wall, half width, spring height, rise, depth of the reveal"""
    def __init__(s, uc, half, spring, rise, deep, seed, stone=1.0, w=.30): s.uc, s.a, s.y, s.b, s.deep, s.seed, s.stone, s.w = uc, half, spring, rise, deep, seed, stone, w
    def plain(s, u, y):
        v = np.maximum(y - s.y, 0); a = np.sqrt(((u - s.uc) / s.a) ** 2 + (v / s.b) ** 2); r = np.sqrt((u - s.uc) ** 2 + v * v); return np.where(y > s.y, r * (1 - 1 / np.maximum(a, 1e-3)), np.abs(u - s.uc) - s.a)
    def jamb(s, u, y):
        far = u > s.uc; c = (y + 9) / .36 + .17 * np.sin(y * 3.3 + 2.1 * far + s.seed) + .035 * tex(N2, u, y, .8); ang = np.arctan2(np.maximum(y - s.y, 0) / s.b, (u - s.uc) / s.a) / np.pi; w = ang * 9 + .14 * np.sin(ang * 17 + s.seed); q = np.where(y > s.y, w, c); k = np.floor(q); return np.where(y > s.y, k, 50 + k + 60 * far).astype(np.int32), q - k
    def out(s, u, y):
        k, f = s.jamb(u, y); return s.plain(u, y) + .045 * (hash1(k + s.seed, 51) - .5) + .026 * sm(np.abs(f - .5), .30, .52) + .012 * tex(N1, u * 1.3, y, 1.0)
    def dress(s, u, y):
        """distance inside a dressed stone of the surround, id"""
        o = s.out(u, y); k, f = s.jamb(u, y); up = y > s.y; r = np.sqrt((u - s.uc) ** 2 + np.maximum(y - s.y, 0) ** 2) * np.pi / 9; far = u > s.uc
        th = s.w * np.where(up, np.where(k == 4, 1.35, .95 + .25 * hash1(k, 52)), np.where((k + far) % 2 == 0, 1.35, .9) - .15 * hash1(k, 53)); e = .5 - np.abs(f - .5); a = np.minimum(o + .035, th - o); b = e * np.where(up, r, .36); q = .06; hx = np.maximum(q - a, 0); hy = np.maximum(q - b, 0)
        return np.minimum(np.minimum(a, b), q - np.sqrt(hx * hx + hy * hy)) - .008, k, o

class Stage:
    def __init__(s, cx, cy, eye, floor_y, ceil_y, left, right, lamps, seed, course=(.38, .47, .40, .85)):
        """floor_y / ceil_y: where the back wall meets floor and ceiling; left / right: (screen x of the corner, a point (x, y) further along the foot of that wall); lamps: (x, y, distance from the back wall, power)"""
        s.cx, s.cy, s.eye = cx, cy, eye; s.zb = eye * F / (floor_y - cy); s.ceil = (cy - ceil_y) * s.zb / F; s.dx, s.dy = (GX - cx) / F, -(GY - cy) / F; s.walls = {}
        fl = lambda x, y: np.array([(x - cx) * eye / (y - cy), 0, eye * F / (y - cy)])
        for k, (xc, p) in ((2, left), (3, right)):
            A = fl(xc, floor_y); B = fl(*p); d = (B - A) / np.linalg.norm(B - A); n = np.array([-d[2], 0, d[0]]); n = n if n[0] * (1 if k == 2 else -1) > 0 else -n; s.walls[k] = (A.astype(f32), d.astype(f32), n.astype(f32))
        s.walls[1] = (V(0, 0, s.zb), V(1, 0, 0), V(0, 0, -1)); s.doors = {1: [], 2: [], 3: []}; s.co = {k: Courses(-eye, s.ceil + 2, *course, -7, 9, seed + k, rad=.06) for k in (1, 2, 3)}; s.floorM = Courses(1, 14, .5, .85, .55, 1.15, -8, 8, seed + 9, gap=.018, rad=.09, warp=.08)
        s.T = [(V((x - cx) * (s.zb - q) / F, (cy - y) * (s.zb - q) / F, s.zb - q), p) for x, y, q, p in lamps]; s.hue = V(1, 1, 1)
    def along(s, k, x):
        """distance along wall k at screen column x"""
        A, d, n = s.walls[k]; r = V((x - s.cx) / F, 0, 1); t = (n @ A) / (n @ r); return float((r * t - A) @ d), t
    def high(s, y, t): return (s.cy - y) * t / F
    def light(s, P, N, A):
        t = np.zeros(P.shape, f32)
        for T, p in s.T: L = T - P; d2 = (L * L).sum(-1); d = np.sqrt(d2); q = np.maximum(((L * N).sum(-1) / d + .16) / 1.16, 0) / (d2 + .45) * p * np.exp(-np.maximum(d - 1, 0) / 3.4); t += q[..., None] * mix(pc.T_COL, V(1.0, .66, .34), np.exp(-d / .9)[..., None])
        L = V(1.6, 1.5, 3.2) - P; d2 = (L * L).sum(-1); fill = np.maximum((L * N).sum(-1) / np.sqrt(d2), 0) / (d2 + 6) * 3.4; up = .5 + .5 * N[..., 1]
        return (V(.042, .047, .052) * (.6 + .75 * up)[..., None] * .8) * A[..., None] + (t + fill[..., None] * V(1.0, .84, .66)) * A[..., None] ** .6
    def height(s, k, u, v):
        d, i, lu, lv = s.co[k](u, v); ring = np.zeros(np.shape(u), bool); bump = 0
        for n, D in enumerate(s.doors[k]):
            dd, di, o = D.dress(u + .010 * tex(N1, u, v, 1.0), v + .010 * tex(N2, u, v, 1.1)); r = (o < D.w * 1.6) & (dd > -.012); d = np.where(r, dd, np.where(o < D.w * .9, np.minimum(d, .004), d)); i = np.where(r, 90000 + 300 * n + di, i); lu = np.where(r, 0, lu); lv = np.where(r, 0, lv); ring |= r
        rough = .011 * tex(N1, u + i * .37, v, 1.5) + .0045 * tex(N3, u, v + i * .11, 3.4); body = .055 * (1 - np.exp(-np.maximum(d, 0) / .035)) * (.75 + .5 * hash1(i, 23)) + .03 * ring
        h = np.where(d > 0, body + .055 * ((hash1(i, 21) - .5) * lu + (hash1(i, 22) - .5) * lv) + rough - .02 * sm(tex(N4, u, v, 1.1), 1.35, 1.9), -.018 + .5 * rough); return h.astype(f32), d.astype(f32), i, ring
    def stone(s, u, v, i, low, moss=.6):
        alb = STONES[(hash1(i, 31) * 8).astype(int) % 8] * (.80 + .42 * hash1(i, 32))[..., None]; g1 = tex(N1, u, v, 2.3); g2 = tex(N2, u + 9, v, 5.0); g3 = tex(N3, u, v, 1.1); g4 = tex(N4, u, v + 4, 3.4)
        alb = alb * (1 + .10 * g1 + .07 * g3)[..., None] * mix(V(1, 1, 1), V(1.10, .98, .80), sm(g2, .2, 1.6)[..., None]); m = sm(low * 1.3 + .30 * g1 + .22 * g3 + .25 * g4, .8, 1.5); return mix(alb, V(.135, .150, .085) * (1 + .35 * g3)[..., None], moss * m[..., None]), g1, g3
    def wall(s, P, k):
        A, tu, n = s.walls[k]; tv = V(0, 1, 0); u = (P - A) @ tu; v = P[..., 1]; e = .007; h, d, i, ring = s.height(k, u, v); hu = s.height(k, u + e, v)[0]; hv = s.height(k, u, v + e)[0]
        N = norm(n - 1.2 * ((hu - h) / e)[..., None] * tu - 1.2 * ((hv - h) / e)[..., None] * tv); low = sm(-v, s.eye * .35, s.eye); alb, g1, g3 = s.stone(u, v, i, low); mo = pc.mortar(u, v, low) * np.where(ring, 2.0, 1.0)[..., None]
        alb = pc.bed(alb * np.where(ring, 1.2, 1.0)[..., None], mo, d, np.where(ring, .11, .20), u, v, i); cav = mix(.42, 1.0, sm(d, -.015, .055)) * (1 - .10 * sm(-g1, .8, 2)); c = lambda q, r, a=.6: 1 - a * np.exp(-np.maximum(q, 0) / r)
        ao = c(v + s.eye, .34) * c(s.ceil - v, .35) * (c(np.abs(u), .4) if k != 1 else c(np.minimum(P[..., 0] - s.walls[2][0][0], s.walls[3][0][0] - P[..., 0]), .4)); return alb * s.light(P, N.astype(f32), (cav * ao).astype(f32))
    def reveal(s, x, y, k, D):
        """the light seen through a doorway: the thickness of the wall, then the dark"""
        A, tu, n = s.walls[k]; m0 = len(x); col = np.zeros((m0, 3), f32); hit = np.zeros(m0, bool); ray = st(x, y, 1 + 0 * x); den = ray @ n
        for j in range(1, 41):
            dep = D.deep * j / 40; t = (n @ A - dep) / den; q = ray * t[:, None]; u = (q - A) @ tu; Y = q[:, 1]; m = ~hit & ((D.out(u, Y) > 0) | (Y < -s.eye))
            if not m.any(): continue
            u_, y_ = u[m], Y[m]; e = .03; gu = D.plain(u_ + e, y_) - D.plain(u_ - e, y_); gy = D.plain(u_, y_ + e) - D.plain(u_, y_ - e); N = -norm(gu[:, None] * tu + gy[:, None] * V(0, 1, 0) + 1e-6); fl = y_ < -s.eye; N[fl] = V(0, 1, 0)
            ids, f = D.jamb(u_, y_); half = np.floor(dep / D.deep * 1.7 + .4 * (ids % 2)).astype(np.int32); ids = ids * 3 + half; b = np.minimum((.5 - np.abs(f - .5)) * .36, .5) - .008; b = np.where(fl, .2, b); w_ = dep + ids * .73
            N = norm(N + .28 * np.stack([tex(N2, w_, y_, .7), tex(N1, y_, w_, .8) - 1.5 * np.sign(.5 - f) * np.exp(-np.maximum(b, 0) / .03) * ~fl, tex(N4, w_, y_, .7)], -1)); low = sm(-y_, s.eye * .35, s.eye); a, _, r2 = s.stone(w_, y_, ids + 7000, low); a = pc.bed(a, 1.8 * pc.mortar(w_, y_, low), b, .10, w_, y_, ids + 7000)
            a = a * (1 + .4 * np.exp(-dep / .03) * (.6 + .4 * r2))[:, None] * mix(1.0, .10, sm(dep, D.deep * .25, D.deep)) ; col[m] = a * s.light(q[m], N.astype(f32), np.full(m.sum(), .8, f32)) * D.stone; hit |= m
        return col
    def build(s, ground, ceiling):
        """ground(P) and ceiling(P) give the light of those surfaces"""
        big = 1e6; dx, dy = s.dx, s.dy; ts = {0: np.where(dy < -1e-5, -s.eye / np.minimum(dy, -1e-5), big), 1: np.full_like(dx, s.zb), 4: np.where(dy > 1e-5, s.ceil / np.maximum(dy, 1e-5), big)}
        for k in (2, 3): A, d, n = s.walls[k]; den = dx * n[0] + n[2]; t = (n @ A) / np.where(np.abs(den) < 1e-6, 1e-6, den); ts[k] = np.where((t > 0) & ((dx < 0) == (k == 2)), t, big)
        ks = [0, 1, 2, 3, 4]; T = np.stack([ts[k] for k in ks]); s.sid = T.argmin(0).astype(np.int8); t = T.min(0); del T; s.P = st(dx * t, dy * t, t); s.lin = np.zeros((H, W, 3), f32); s.open = np.zeros((H, W), bool)
        for k in ks:
            m = s.sid == k
            if not m.any(): continue
            q = s.P[m]; s.lin[m] = ground(q) if k == 0 else ceiling(q) if k == 4 else s.wall(q, k)
        for k in (1, 2, 3):
            A, tu, n = s.walls[k]
            for D in s.doors[k]:
                m = s.sid == k; m[m] = D.out((s.P[m] - A) @ tu, s.P[m][:, 1]) < 0; s.open |= m; s.lin[m] = s.reveal(dx[m], dy[m], k, D)
        return s
    # ---------------- woodwork and props, in the plane of the picture ----------------
    def masonry(s, c, d, i, relief=1.0, out=.0, r=.11):
        """single stones set into the back wall, on the pixels c: d = metres to the nearest joint, i = which stone; colour, joints and light are the wall's own"""
        x, y = GX[c] / 22, GY[c] / 22; h = relief * .055 * (1 - np.exp(-np.maximum(d, 0) / (r * .32))) + .011 * tex(N1, x + i * .37, y, 1.5) + .0045 * tex(N3, x, y + i * .11, 3.4); h = blur(h.astype(f32), 1.2); k = Q * F / s.zb; N = norm(st(-np.gradient(h, axis=1) * k * 1.2, np.gradient(h, axis=0) * k * 1.2, -np.ones_like(h))); P = st((GX[c] - s.cx) * s.zb / F, (s.cy - GY[c]) * s.zb / F, np.full(h.shape, s.zb - out, f32)); i = i.astype(np.int32); al, _, _ = s.stone(P[..., 0], P[..., 1], i, 0 * h, 0); al = pc.bed(al, pc.mortar(P[..., 0], P[..., 1], 0 * h), d.astype(f32), r, P[..., 0], P[..., 1], i); return al * s.light(P, N, mix(.42, 1.0, sm(d, -.015, .055)).astype(f32))
    def quad(s, pts, long, wide, seed, tone=(.33, .20, .11), lum=.55, boards=1, bevel=.35, side=0.0):
        """a timber or a row of boards seen as a quadrilateral a b c d (a-b = along the grain, a-d = across), `long` x `wide` metres; bevel lights the upper edge, side = shade towards d"""
        a = np.array([[x, y, 1, 0, 0, 0, -X * x, -X * y] if j == 0 else [0, 0, 0, x, y, 1, -X * x, -X * y] for (x, y), T in zip(pts, ((0, 0), (1, 0), (1, 1), (0, 1))) for j, X in enumerate(T)], float); h = np.linalg.solve(a, np.array([X for T in ((0, 0), (1, 0), (1, 1), (0, 1)) for X in T], float))
        x0, x1 = int(max(min(p[0] for p in pts) - 1, 0) * Q), int(min(max(p[0] for p in pts) + 1, 320) * Q); y0, y1 = int(max(min(p[1] for p in pts) - 1, 0) * Q), int(min(max(p[1] for p in pts) + 1, 192) * Q); c = (slice(y0, y1), slice(x0, x1)); gx, gy = GX[c], GY[c]; w = h[6] * gx + h[7] * gy + 1; p, q = ((h[0] * gx + h[1] * gy + h[2]) / w).astype(f32), ((h[3] * gx + h[4] * gy + h[5]) / w).astype(f32)
        wob = .010 * tex(N1, p * long + seed, q * 0 + seed * .3, 1.3); m = (p > 0) & (p < 1) & (q > wob * 2) & (q < 1 + wob * 2)
        if not m.any(): return
        p, q = p[m], np.clip(q[m], 0, 1); b = np.floor(q * boards); fr = q * boards - b; al, g = wood(p * long + seed * 1.7, q * wide, (seed * 13 + b).astype(np.int32) % 4000, tone); ed = np.minimum(fr, 1 - fr) * wide / boards
        k = lum * (1 + .20 * g) * (1 - side * q) * (1 + bevel * np.exp(-fr * wide / boards / .022) - .45 * np.exp(-(1 - fr) * wide / boards / .022)); k = k * (.35 + .65 * sm(ed, 0, .012)) * (1 - .35 * np.exp(-np.minimum(p, 1 - p) * long / .02)); s.lin[c][m] = al * k[:, None] * V(1.0, .86, .68)
    def strip(s, pts, w, seed, tone=(.36, .22, .13), lum=.6, hi=.6, lit=-1):
        """a bent timber: centre line in screen points, width w (or a pair); the edge on the `lit` side catches the light"""
        pts = np.array(pts, f32); k = np.linspace(0, len(pts) - 1, 60); t = np.arange(len(pts)); pts = np.stack([np.interp(k, t, pts[:, j]) for j in (0, 1)], -1); w0, w1 = w if hasattr(w, '__len__') else (w, w); mx = max(w0, w1); c = (slice(int(max(pts[:, 1].min() - mx, 0) * Q), int((pts[:, 1].max() + mx) * Q)), slice(int(max(pts[:, 0].min() - mx, 0) * Q), int((pts[:, 0].max() + mx) * Q))); gx, gy = GX[c], GY[c]
        best = np.full(gx.shape, 1e9, f32); al_ = np.zeros(gx.shape, f32); sd = np.zeros(gx.shape, f32); L = 0; tot = np.sqrt((np.diff(pts, axis=0) ** 2).sum(1)).sum()
        for a, b in zip(pts[:-1], pts[1:]):
            e = b - a; l = np.sqrt(e @ e) + 1e-6; t_ = np.clip(((gx - a[0]) * e[0] + (gy - a[1]) * e[1]) / (l * l), 0, 1); ox, oy = gx - a[0] - t_ * e[0], gy - a[1] - t_ * e[1]; d = np.sqrt(ox * ox + oy * oy); n = d < best; best = np.where(n, d, best); al_ = np.where(n, L + t_ * l, al_); sd = np.where(n, np.sign(e[0] * oy - e[1] * ox) * d, sd); L += l
        wd = mix(w0, w1, al_ / tot) / 2 * (1 + .05 * tex(N1, al_ / 22 + seed, 0 * al_, 1.1)); m = best < wd; q = sd[m] / wd[m]; al, g = wood(al_[m] / 22 + seed * 1.3, sd[m] / 22, np.full(m.sum(), seed), tone); lo = lit * q
        s.lin[c][m] = al * (lum * (1 + .2 * g) * (.62 + hi * sm(lo, .25, .85) + .16 * lo) * (.45 + .55 * sm(1 - np.abs(q), 0, .16)))[:, None] * V(1.0, .86, .68)
    def shade(s, pts, a, soft=1.0):
        b = Brush(); b.poly(pts, V(0, 0, 0)); k = np.asarray(b.im.filter(ImageFilter.GaussianBlur(Q * soft)), f32)[..., 3] / 255; s.lin *= (1 - a * k)[..., None]

def blobs(o, parts, ramp, key=(.55, .62, .56), detail=None, cut=None, ink=.6, rough=.0, seed=0):
    """a rounded thing drawn from capsules (x0, y0, r0, x1, y1, r1) melted together, toned in five steps"""
    P = np.array(parts, f32); x0 = int(max((np.minimum(P[:, 0] - P[:, 2], P[:, 3] - P[:, 5])).min() - 1, 0)); x1 = int((np.maximum(P[:, 0] + P[:, 2], P[:, 3] + P[:, 5])).max() + 2); y0 = int((np.minimum(P[:, 1] - P[:, 2], P[:, 4] - P[:, 5])).min() - 1); y1 = int((np.maximum(P[:, 1] + P[:, 2], P[:, 4] + P[:, 5])).max() + 2); x, y = grid(x0, y0, x1 - x0, y1 - y0)
    best = np.full(x.shape, -9., f32); nx = np.zeros_like(x); ny = np.zeros_like(x); wt = np.zeros_like(x) + 1e-6; key = norm(V(*key)[None])[0]
    for a, b, r0, c, d, r1 in parts:
        vx, vy = c - a, d - b; t = np.clip(((x - a) * vx + (y - b) * vy) / (vx * vx + vy * vy + 1e-6), 0, 1); r = r0 + (r1 - r0) * t; ex, ey = x - a - t * vx, y - b - t * vy; f = 1 - np.sqrt(ex * ex + ey * ey) / r; w = np.exp(np.clip(f, -3, 1) * 7); best = np.maximum(best, f * np.minimum(r, 2.5)); nx += w * ex / r; ny += w * ey / r; wt += w
    nx, ny = nx / wt, ny / wt; nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, .05, 1)); L = np.clip(nx * key[0] - ny * key[1] + nz * key[2], 0, 1) + rough * tex(N3, x / 22 + seed, y / 22, .6) + rough * tex(N1, x / 22 + seed, y / 22, .5)
    if detail is not None: L = L + detail(x, y)
    c = np.ones(x.shape + (3,), f32) * V(*ramp[0])
    for j, q in enumerate((.17, .40, .64, .86)): c = mix(c, V(*ramp[j + 1]), sm(L, q - .06, q + .06)[..., None])
    d = best if cut is None else np.minimum(best, cut(x, y)); c = c * (1 - ink * (1 - sm(d, .05, .35)))[..., None]; a = sm(d, -.06, .06)[..., None]; s = (slice(y0 * Q, y1 * Q), slice(x0 * Q, x1 * Q)); o[s] = o[s] * (1 - a) + np.clip(c, 0, 1) * a; return o
def shadow(o, draw, dx, dy, soft, a=.6): b = Brush(); draw(b); k = np.asarray(b.im.filter(ImageFilter.GaussianBlur(Q * soft)), f32)[..., 3] / 255; return o * (1 - a * np.roll(np.roll(k, int(dx * Q), 1), int(dy * Q), 0))[..., None]
def straw(s, o, n, dens, pal, ln=(.08, .30), seed=1, mask=None):
    """stalks trodden into the floor"""
    r = np.random.default_rng(seed); x = r.uniform(-7, 7, n).astype(f32); z = r.uniform(3.0, s.zb - .03, n).astype(f32); px, py = s.cx + F * x / z, s.cy + F * s.eye / z; ok = (px > 1) & (px < 318) & (py < 190); ix = np.clip((px * Q).astype(int), 0, W - 1); iy = np.clip((py * Q).astype(int), 0, H - 1); ok &= (s.sid[iy, ix] == 0) & (r.random(n) < dens(x, z)); x, z = x[ok], z[ok]; n = len(x)
    a = .9 * tex(N1, x, z, 4.5) + r.normal(0, .6, n); l = r.uniform(*ln, n); P = st(x, np.full(n, -s.eye + .02), z); D = st(np.cos(a), 0 * a, np.sin(a)) * l[:, None] / 2; B = st(-np.sin(a), 0 * a, np.cos(a)) * (r.normal(0, .07, n) * l)[:, None]; al = np.array(pal, f32)[r.integers(0, len(pal), n)] * r.uniform(.5, 1.1, (n, 1)); N = norm(st(r.normal(0, .3, n), np.ones(n), r.normal(0, .3, n))).astype(f32); g = (grade(al * s.light(P, N, np.ones(n, f32))) * 255).astype(int); pr = lambda q: np.stack([s.cx + F * q[:, 0] / q[:, 2], s.cy - F * q[:, 1] / q[:, 2]], -1) * Q
    pa, pm, pb = pr(P - D), pr(P + B), pr(P + D); w = np.maximum(1, np.round(.0085 * F / z * Q)).astype(int); b = Brush()
    for i in np.argsort(-z): p = [tuple(pa[i]), tuple(pm[i]), tuple(pb[i])]; b.d.line([(u + 1, v + 1.5) for u, v in p], fill=(10, 7, 8, 95), width=int(w[i]) + 1); b.d.line(p, fill=(*g[i], 235), width=int(w[i]))
    q = b.onto(o); return q if mask is None else np.where(mask[..., None], q, o)
def flames(x0, y0, box, tongues, frames=12):
    """sprite frames of a fire: tongues (x, y of the base, width, height, seed) in screen pixels; box = (dx, dy, w, h) from the original sprite's corner (x0, y0)"""
    gx, gy = grid(x0 + box[0], y0 + box[1], box[2], box[3]); out = []
    for k in range(frames):
        t = np.full_like(gx, -1.)
        for x, y, w, h, sd in tongues: t = np.maximum(t, tongue(gx, gy, x, y, w, h, (k / frames + sd * .31) % 1, sd))
        c, a = fire_colour(t); out.append(small(c, a))
    return np.concatenate(out, 1)
def finish(s, web, n, o, sprites, lamps, glow_at, after=None, light=None):
    """the painting takes its light from the original; layers in front, flicker and manifest"""
    from paint_rooms import original, edge
    r, rgb, L = original(web, n); G = pc.plan(rgb, o); o = np.clip(o * G, 0, 1); G2 = pc.plan(rgb, o, s=3.0); o = np.clip(o * mix(1, G2, .75), 0, 1); y = (o * V(.3, .59, .11)).sum(-1); o[..., 2] = np.minimum(o[..., 2], y * 1.02 + .004); o = after(o) if after else o; dst = f'{web}/handdrawn/room{n}'; bg = down(o); png(f'{dst}/bg.png', bg)
    for k, im in L.items(): png(f'{dst}/{k}.png', np.dstack([bg, down(edge(np.asarray(im)[..., 3] > 127)[..., None])]))
    man = json.load(open(f'{dst}/manifest.json')); man['boxes'] = {}; man['light'] = light
    for k, (im, box) in sprites.items(): png(f'{dst}/{k}.png', im); man['files'][k] = k + '.png'; man['boxes'][k] = list(box)
    g = sum(a * np.exp(-((GX - x) ** 2 + (GY - y) ** 2) / R ** 2) for x, y, R, a in glow_at); png(f'{dst}/glow.png', down(np.clip(o * g[..., None] * V(1.1, .9, .7), 0, 1))); man.update(glow='glow.png', lamps=lamps, shadows=True, scale=K); json.dump(man, open(f'{dst}/manifest.json', 'w'), indent=1)
