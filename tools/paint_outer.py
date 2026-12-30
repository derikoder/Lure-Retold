#!/usr/bin/env python3
"""Usage: paint_outer.py <web_dir>
Paints Room 2 (the outer cell) for the hand-drawn set, web/handdrawn/room2/, the way paint_cell.py paints Room 1: a stage set in the original's own space, lit, then painted with the same brushes.
Art direction: notes/art_direction_room2.md. Run paint_cell.py first (it paints the cast).

Space: vanishing point at screen (161, 55), focal length 200; 22 screen pixels to the metre on the back wall, 9.1 m away. The eye is 2.64 m above the floor and the room 8.64 m wide."""
import sys, os, json
import numpy as np
from PIL import Image, ImageFilter
import paint_cell as pc
from paint_cell import K, SS, Q, W, H, F, f32, V, sm, mix, norm, tex, hash1, N1, N2, N3, N4, Courses, STONES, Brush, blur, kuwahara, paintwork, grade, down, small, grid, tongue, fire_colour, png

CX, CY, EYE, ZB, HW = 161.0, 55.0, 2.64, 9.10, 4.32
pc.CX, pc.CY, pc.EYE, pc.ZB, pc.HW = CX, CY, EYE, ZB, HW                       # (for its proj)
RY, RK = 1.32, .32                                                            # the roof: height at the back wall, rise towards the viewer
rng = np.random.default_rng(1993)
st = lambda *c: np.stack(np.broadcast_arrays(*c), -1).astype(f32)
def wx(x, z=ZB): return (x - CX) * z / F
def wy(y, z=ZB): return (CY - y) * z / F

# ---------------- where things stand ----------------
XL, XR, DA, DSP, DREV = wx(112.5), wx(207.7), .525, wy(80), .42                  # the two arches: centres, half width, spring; depth of the wall
def door_out(x, y, xc):
    """distance outside the opening's edge (negative = in the opening)"""
    return np.where(y > DSP, np.sqrt((x - xc) ** 2 + np.maximum(y - DSP, 0) ** 2) - DA, np.abs(x - xc) - DA)
PX, PZ, PR = .015, 7.10, .245                                                   # the post
RB = 1.30                                                                     # the ring of stones round its foot
T1, T2 = V(wx(142.0), wy(69.5), 8.72), V(wx(178.0), wy(69.5), 8.72); T_COL, MOON_COL = pc.T_COL, pc.MOON_COL
GR = V(-2.15, RY + RK * (ZB - 6.35), 6.35); MAN = V(-4.25, -.95, 7.60); MD = norm((GR - MAN)[None])[0]              # the grating in the roof and the moonlight through it onto the prisoner

backM = Courses(-EYE, 3, .36, .45, .45, .95, -5, 5, 21, rad=.06); leftM = Courses(-EYE, 4, .40, .52, .5, 1.05, 1, 10, 22); rightM = Courses(-EYE, 4, .38, .48, .42, .85, 1, 10, 33, rad=.065)
floorM = Courses(1, 11, .55, .85, .6, 1.2, -5, 5, 24, gap=.018, rad=.07, warp=.07)

# the loose stones: every block of the right-hand wall whose middle lies in this patch (depth, height)
def find_loose():
    z, y = np.meshgrid(np.linspace(5.5, 9.1, 720), np.linspace(-EYE, 0, 528)); i = rightM(z, y)[1]; ids = np.unique(i); out = {}
    for k in ids:
        m = i == k; zc, yc = z[m].mean(), y[m].mean()
        if ((zc - 7.38) / .74) ** 2 * (yc > -1.6) + (abs(zc - 7.38) > .70) * (yc <= -1.6) < 1 and yc < -.92: out[int(k)] = (float(zc), float(yc))
    return out
LOOSE = find_loose(); LID = np.array(sorted(LOOSE), np.int32)

def height(s, u, v):
    d, i, lu, lv = {1: backM, 2: leftM, 3: rightM, 0: floorM}[s](u, v); bump = 0
    if s == 1:
        uu, vv = u + .010 * tex(N1, u, v, 1.0), v + .010 * tex(N2, u, v, 1.1)
        for n, xc in ((0, XL), (1, XR)):                                             # dressed stones round the arches: voussoirs, keystone, long-and-short quoins
            o = door_out(uu, vv, xc); ang = np.arctan2(np.maximum(vv - DSP, 0), uu - xc) / np.pi; k = np.floor(ang * 9); r = np.sqrt((uu - xc) ** 2 + np.maximum(vv - DSP, 0) ** 2) * np.pi / 9
            th = np.where(k == 4, .33, .235); dv = np.minimum(np.minimum(o - .008, th - o), (.5 - np.abs(ang * 9 - k - .5)) * r - .011)
            q = (vv + EYE) / .30; row = np.floor(q); far = uu > xc; dq = np.minimum(np.minimum(o - .008, np.where((row + far) % 2 == 0, .33, .22) - o), (.5 - np.abs(q - row - .5)) * .30 - .011)
            up = vv > DSP; dd = np.where(up, dv, dq); ring = (o < np.where(up, .245, .34)) & (dd > -.022); d = np.where(ring, dd, np.where(o < .235, np.minimum(d, -.01), d))
            i = np.where(ring, 90000 + n * 200 + np.where(up, k, 50 + row + 40 * far), i).astype(np.int32); lu = np.where(ring, 0, lu); lv = np.where(ring, 0, lv); bump = bump + .035 * ring
    if s == 3: lo = np.isin(i, LID); d = d - .016 * lo; bump = lo * (.018 + .05 * hash1(i, 41))                     # loose: wider joints, standing proud
    rough = .011 * tex(N1, u + i * .37, v, 1.5) + .0040 * tex(N3, u, v + i * .11, 3.6); body = (.022 if s == 0 else .05) * (1 - np.exp(-np.maximum(d, 0) / .033)) * (.75 + .5 * hash1(i, 23)) + bump
    h = np.where(d > 0, body + .05 * ((hash1(i, 21) - .5) * lu + (hash1(i, 22) - .5) * lv) * (s != 0) + rough - .02 * sm(tex(N4, u, v, 1.1), 1.35, 1.9), -.018 + .5 * rough)
    return h.astype(f32), d.astype(f32), i

def ring_stones(x, z):
    """the paving round the post: inner cobbles, outer wedges. distance inside a stone, id, radius"""
    dx, dz = x - PX + .02 * tex(N1, x, z, 1.2), z - PZ + .02 * tex(N2, x, z, 1.3); r = np.sqrt(dx * dx + dz * dz); a = np.arctan2(dz, dx) / (2 * np.pi) + .5; d = np.full_like(r, -1.0); i = np.zeros(r.shape, np.int32)
    for k, (r0, r1, n, ph) in enumerate(((.20, .52, 8, .03), (.52, .84, 13, .4), (.84, RB, 15, .2))):
        q = a * n + ph; j = np.floor(q); jit = .0; dd = np.minimum(np.minimum(r - r0, r1 - r) - .012, (.5 - np.abs(q - j - .5)) * r * 2 * np.pi / n - .014); m = (r >= r0) & (r < r1); d = np.where(m, dd, d); i = np.where(m, 700 + k * 40 + (j % n), i)
    return d, i.astype(np.int32), r

def bare(x, z):
    """where the flagstones show through the trodden earth, 0..1"""
    n = tex(N1, x + 3, z, 4.2) + .5 * tex(N2, x, z, 1.7); return sm(n, .75, 1.25)
def ground(x, z):
    """height of the floor, distance inside a stone, id, how much is earth"""
    h, d, i = height(0, x, z); e = 1 - bare(x, z); rd, ri, r = ring_stones(x, z); a = np.arctan2(z - PZ, x - PX)
    ruts = .020 * tex(N1, r * 2.3, a * .32 + 3, 1.6) + .010 * tex(N2, r * 3, a * .5, 1.1) + .006 * tex(N3, x, z, 1.6)       # earth worn into rings by feet going round the post
    h = mix(h, .012 + ruts, e); m = r < RB; hr = np.where(rd > 0, .05 * (1 - np.exp(-np.maximum(rd, 0) / .035)) + .008 * tex(N1, x, z, 1.1), -.02) + .05 * (1 - r / RB); k = sm(RB - r, -.05, .03)
    dirt2 = k * sm(tex(N2, x + 2, z, 1.9), .55, 1.2) * .8; h = mix(h, hr, k * (1 - .7 * dirt2)); return h.astype(f32), np.where(m, rd, d).astype(f32), np.where(m, ri, i), np.where(m, dirt2, e).astype(f32), r

# ---------------- light ----------------
def post_shadow(P, T, soft=.10):
    """how much of torch T the post lets through"""
    ax, az = PX - T[0], PZ - T[2]; bx, bz = P[..., 0] - T[0], P[..., 2] - T[2]; l2 = bx * bx + bz * bz + 1e-6; t = np.clip((ax * bx + az * bz) / l2, 0, 1); d = np.sqrt((t * bx - ax) ** 2 + (t * bz - az) ** 2)
    pen = soft * (.35 + np.maximum(np.sqrt(l2) - 1.8, 0) * .45); return np.where(t >= 1, 1, sm(d, PR - pen, PR + pen))
def grating(P, soft=.02):
    """1 where the point sees the moon through the grating"""
    k = (GR[1] - P[..., 1]) / MD[1]; x = P[..., 0] + k * MD[0] - GR[0]; z = P[..., 2] + k * MD[2] - GR[2]; v = sm(.52 - np.abs(x), -soft, soft * 2) * sm(.62 - np.abs(z), -soft, soft * 2) * (k > 0)
    for b in (-.30, -.10, .10, .30): v = v * sm(np.abs(x - b), .012, .014 + soft * 1.5)
    return v
def light(P, N, A, shadow=True):
    tor = np.zeros(P.shape, f32)
    for T in (T1, T2):
        L = T - P; d2 = (L * L).sum(-1); d = np.sqrt(d2); nl = np.maximum(((L * N).sum(-1) / d + .16) / 1.16, 0); q = nl / (d2 + .42) * 4.3 * np.exp(-np.maximum(d - 1.0, 0) / 3.0)
        if shadow: q = q * post_shadow(P, T)
        tor += q[..., None] * mix(T_COL, V(1.0, .66, .34), np.exp(-d / .9)[..., None])
    L = V(2.4, .7, 3.6) - P; d2 = (L * L).sum(-1); fill = np.maximum((L * N).sum(-1) / np.sqrt(d2), 0) / (d2 + 6) * 1.25          # firelight from somewhere behind the viewer, so that what faces us is not lost
    bounce = .30 * np.exp(-((P - V(0, -2.4, 8.2)) ** 2).sum(-1) / 9.0) * (.55 - .45 * N[..., 1]); up = .5 + .5 * N[..., 1]
    amb = (V(.026, .050, .074) * (.6 + .75 * up)[..., None] + V(.040, .085, .125) * np.exp(-((P - V(-3.6, -.3, 7.2)) ** 2).sum(-1) / 9.0)[..., None]) * A[..., None]
    moon = (np.maximum((N * MD).sum(-1), 0) * (.6 * grating(P) + .4 * grating(P, .08)) * 1.15)[..., None] * MOON_COL
    return amb, (tor + bounce[..., None] * V(.62, .30, .10) + fill[..., None] * V(1.0, .78, .55)) * A[..., None] ** .6, moon
E = dict(amb=.40, torch=1.05, moon=0.0, air_moon=0.0, air_torch=.0009)          # (no moonbeam: the original has none; its place in the roof stays dark)
def lit(alb, L, k=1.0): return alb * (L[0] * 2 * E['amb'] + L[1] * E['torch'] + L[2] * E['moon']) * k

def ao(P, s):
    X, Y, Z = P[..., 0], P[..., 1], P[..., 2]; c = lambda q, r, k=.62: 1 - k * np.exp(-np.maximum(q, 0) / r); a = np.ones_like(X)
    if s != 0: a = a * c(Y + EYE, .36)
    if s != 1: a = a * c(ZB - Z, .5)
    if s in (0, 1): a = a * c(HW - np.abs(X), .5)
    if s == 0: a = a * c(np.sqrt((X - PX) ** 2 + (Z - PZ) ** 2) - PR, .20, .75)
    if s: a = a * c(RY + RK * (ZB - Z) - Y, .45)
    return a * (1 - .35 * sm(Y, .2, 1.8))

def wall_shade(P, s):
    """albedo, normal, cavity of points on a wall (1 back, 2 left, 3 right) or the floor (0)"""
    X, Y, Z = P[..., 0], P[..., 1], P[..., 2]; o = np.zeros_like(X); l = np.ones_like(X); e = .007
    u, v = (X, Z) if s == 0 else (X, Y) if s == 1 else (Z, Y); tu = st(l, o, o) if s < 2 else st(o, o, l); tv = st(o, o, l) if s == 0 else st(o, l, o); n = {0: st(o, l, o), 1: st(o, o, -l), 2: st(l, o, o), 3: st(-l, o, o)}[s]
    if s == 0: h, d, i, earth, r = ground(u, v); hu = ground(u + e, v)[0]; hv = ground(u, v + e)[0]
    else: h, d, i = height(s, u, v); hu = height(s, u + e, v)[0]; hv = height(s, u, v + e)[0]; earth = None
    N = norm(n - 1.15 * ((hu - h) / e)[..., None] * tu - 1.15 * ((hv - h) / e)[..., None] * tv)
    alb = STONES[(hash1(i, 31) * 8).astype(int) % 8] * (.80 + .42 * hash1(i, 32))[..., None]; g1 = tex(N1, u, v, 2.3); g2 = tex(N2, u + 9, v, 5.0); g3 = tex(N3, u, v, 1.1); g4 = tex(N4, u, v + 4, 3.4)
    alb = alb * (1 + .10 * g1 + .07 * g3)[..., None] * mix(V(1, 1, 1), V(1.10, .98, .80), sm(g2, .2, 1.6)[..., None])
    low = sm(-Y, 1.1, 2.6) if s else np.full_like(Y, .30); moss = sm(low * 1.35 + .30 * g1 + .22 * g3 + .25 * g4, .75, 1.5) * (1 - .35 * sm(d, .02, .10)); alb = mix(alb, V(.135, .165, .085) * (1 + .35 * g3)[..., None], (.70 if s else .4) * moss[..., None])
    if s == 1:                                                                    # soot over the torches
        for T in (T1, T2): alb = alb * (1 - .62 * np.exp(-((X - T[0] + .04 * g1) / (.13 + .16 * np.maximum(Y - T[1], 0))) ** 2) * sm(Y, T[1] + .12, T[1] + .5) * sm(T[1] + 1.9 - Y, 0, 1.3))[..., None]
    mort = pc.mortar(u, v, low)
    if s == 3: mort = mix(mort, V(.012, .009, .008), .85 * np.isin(i, LID)[..., None])          # nothing holds the loose ones: their joints stay black
    alb = pc.bed(alb, mort, d, np.where(i >= 90000, .06, .21) if s else .13, u, v, i); cav = mix(.42, 1.0, sm(d, -.015, .055)) * (1 - .10 * sm(-g1, .8, 2))
    if s == 0:
        a = np.arctan2(Z - PZ, X - PX); band = tex(N1, r * 2.3, a * .32 + 3, 1.6); mud = mix(V(.215, .130, .068), V(.40, .265, .140), sm(band + .5 * g3, -1.0, 1.4)[..., None]) * (1 + .13 * g1 + .10 * g3)[..., None]
        ring = r < RB; alb = np.where(ring[..., None], alb * V(.40, .42, .37), alb * V(.62, .58, .52)); alb = mix(alb, mud, (earth * .97)[..., None]); cav = mix(cav, 1.0, earth * .9)
        cav = cav * (1 - .38 * np.exp(-((r - RB) / .07) ** 2))
    return alb.astype(f32), N.astype(f32), cav.astype(f32), i

def wood(along, across, seed, tone=(.30, .185, .095)):
    """hewn timber: colour factor and relief from the grain"""
    b = hash1(np.asarray(seed), 77); grain = tex(N2, across * 5.2 + b * 7, along * .42 + b * 3, 2.0); fine = tex(N3, across * 7, along * .45 + b, 2.4)
    split = sm(np.abs(tex(N4, across * 6.0 + b * 5, along * .30, 2.0)), .0, .11); c = mix(V(*tone) * .72, V(*tone) * 1.28, b[..., None]) * (1 + .24 * grain + .13 * fine)[..., None] * (.52 + .48 * split)[..., None]; return c.astype(f32), grain * .5 + fine * .3

# ---------------- the set ----------------
def march_opening(dx, dy, inside, axis):
    """through the thickness of a wall. inside(u, y) = in the opening. Returns the points hit, their normals, and whether anything was hit"""
    n = len(dx); hit = np.zeros(n, bool); P = np.zeros((n, 3), f32); N = np.zeros((n, 3), f32); steps = 28
    for k in range(1, steps + 1):
        t = (ZB + DREV * k / steps) / np.ones(n) if axis == 'back' else (HW + DREV * k / steps) / np.maximum(dx, 1e-4)
        q = st(dx * t, dy * t, t); u = q[:, 0] if axis == 'back' else q[:, 2]; y = q[:, 1]; e = .03; fl = y < -EYE; m = ~hit & (fl | ~inside(u, y))
        if m.any():
            f = lambda a, b: inside(a, b).astype(f32); gu = f(u + e, y) - f(u - e, y) + f(u + 2 * e, y) - f(u - 2 * e, y); gy = f(u, y + e) - f(u, y - e) + f(u, y + 2 * e) - f(u, y - 2 * e); g = st(gu, gy, 0 * gu) if axis == 'back' else st(0 * gu, gy, gu)
            g[fl] = V(0, 1, 0); P[m] = q[m]; N[m] = norm(g + 1e-5)[m]; hit |= m
    return P, N, hit

class Set: pass
def build():
    S = Set(); ys, xs = np.mgrid[0:H, 0:W].astype(f32); S.gx, S.gy = (xs + .5) / Q, (ys + .5) / Q; dx = (S.gx - CX) / F; dy = -(S.gy - CY) / F; S.dx, S.dy = dx, dy; big = 1e6
    tf = np.where(dy < -1e-5, -EYE / np.minimum(dy, -1e-5), big); ts = HW / np.maximum(np.abs(dx), 1e-6); tr = (RY + RK * ZB) / np.maximum(dy + RK, 1e-5); t = np.minimum(np.minimum(tf, ts), np.minimum(np.full_like(dx, ZB), tr)); P = st(dx * t, dy * t, t)
    sid = np.where(t == tf, 0, np.where(t == ZB, 1, np.where(t == tr, 4, np.where(dx < 0, 2, 3)))).astype(np.int8); lin = np.zeros((H, W, 3), f32); S.bid = np.zeros((H, W), np.int32)
    for s in range(4):
        m = sid == s; q = P[m]; a, n, c, i = wall_shade(q, s); A = ao(q, s) * c; L = light(q, n, A); lin[m] = lit(a, L); S.bid[m] = i if s == 3 else 0
        if s == 1:                                                                # the tie beam's shadow falls up the wall, not down: only a dark line under it
            lin[m] *= (1 - .5 * np.exp(-np.maximum(.84 - q[:, 1], 0) / .10))[:, None]
    # roof boards, then the timbers under them (boxes in a space sheared along the slope)
    m = sid == 4; q = P[m]; k = np.floor(q[:, 2] / .27); a, g = wood(q[:, 0], q[:, 2], k.astype(np.int32) % 4096, (.17, .115, .075)); a = a * (1 - .8 * sm(np.abs(q[:, 2] / .27 - k - .5), .44, .49))[:, None]; n = norm(st(0 * g, -1 + 0 * g, -RK + .25 * g)); lin[m] = lit(a, light(q, n, np.full(len(g), .55, f32)))
    m = m & (np.abs(P[..., 0] - GR[0]) < .52) & (np.abs(P[..., 2] - GR[2]) < .62); lin[m] = V(.004, .007, .012)                                                # the night through the grating
    tz = t.copy(); ln = np.maximum(dy + RK, 1e-5)
    def box(x0, x1, slope, lo, hi, z0, z1, seed, tone, along):
        """one timber; lo..hi = height (measured from the roof plane if `slope`)"""
        c = RY + RK * ZB if slope else 0.0; r = RK if slope else 0.0; e = lambda a, b: (a, b); sgn = lambda v: np.where(np.abs(v) < 1e-7, 1e-7, v); vx, vy = sgn(dx), sgn(dy + r)
        a0, a1 = x0 / vx, x1 / vx; b0, b1 = (lo + c) / vy, (hi + c) / vy; tn = np.maximum(np.maximum(np.minimum(a0, a1), np.minimum(b0, b1)), z0); tx = np.minimum(np.minimum(np.maximum(a0, a1), np.maximum(b0, b1)), z1); h = (tn < tx) & (tn < tz - 1e-4) & (tn > 0)
        if not h.any(): return
        T = tn[h]; q = st(dx[h] * T, dy[h] * T, T); fx = np.isclose(T, np.minimum(a0, a1)[h], rtol=1e-5); fz = ~fx & (T <= z0 + 1e-5); n = np.zeros_like(q); n[:] = norm(V(0, -1, -r)[None]); n[fx] = st(-np.sign(dx[h]), 0 * T, 0 * T)[fx]; n[fz] = V(0, 0, -1)
        hh = q[:, 1] - (c - r * q[:, 2] if slope else 0); al, ac = (q[:, 2], np.where(fx, hh, q[:, 0])) if along == 'z' else (q[:, 0], np.where(fz, hh, q[:, 2])); a, g = wood(al, ac, np.full(len(T), seed), tone); n = norm(n + .16 * st(g, g, 0 * g))
        w = np.where(fx | fz, np.minimum(hh - lo, hi - hh), np.minimum(q[:, 0] - x0, x1 - q[:, 0]) if along == 'z' else np.minimum(q[:, 2] - z0, z1 - q[:, 2])); wear = 1 + .55 * np.exp(-np.maximum(w, 0) / .022)
        lin[h] = lit(a * wear[:, None], light(q, n.astype(f32), np.full(len(T), .8, f32))); tz[h] = T
    box(-HW, HW, False, .86, 1.09, ZB - .26, ZB, 3, (.31, .185, .10), 'x')
    for j, x in enumerate((-3.75, -2.42, -1.11, .015, 1.14, 2.45, 3.78)): w = .135 + .02 * (j % 2); box(x - w, x + w, True, -.245, 0, 1.5, ZB, 11 + j, (.33, .20, .11), 'z')
    # the arches
    S.arch = []
    for xc in (XL, XR):
        m = (sid == 1) & (door_out(P[..., 0], P[..., 1], xc) < 0) & (tz >= ZB); x, y = dx[m], dy[m]; q, n, hit = march_opening(x, y, lambda u, v: door_out(u, v, xc) < 0, 'back'); r = np.floor((q[:, 1] + EYE) / .30); j = np.abs((q[:, 1] + EYE) / .30 - r - .5)
        a = V(.44, .40, .34) * (.8 + .4 * hash1(r.astype(np.int32) + 9, 5))[:, None] * (1 - .6 * sm(j, .44, .48) * (n[:, 1] < .5))[:, None] * (1 + .12 * tex(N1, q[:, 2] * 2, q[:, 1], 1.1))[:, None]; c = lit(a, light(q, n, np.full(len(x), .7, f32)), .62)
        t_ = 13.0; X, Y = x * t_, y * t_; d = backM(X, Y)[0]; gl = np.exp(-((Y + 2.1) / 1.3) ** 2 - ((X - xc * 1.35) / .9) ** 2) * (.4 + .8 * sm(d, 0, .05)); back = (V(.0022, .0050, .0100) if xc < 0 else V(.026, .0095, .0024)) * (gl * (.25 + .75 * sm(-Y, 1.0, 3.6)))[:, None]          # moonlight from the cell; firelight from the way out
        zf = -EYE / np.minimum(y, -1e-4); fl = zf < t_; back = np.where(fl[:, None], (V(.0040, .0080, .0150) if xc < 0 else V(.050, .021, .0065)) * (np.exp(-(zf - 9.5) / 1.5) * (1 + .22 * tex(N1, x * zf, zf, 1.6) + .16 * tex(N3, x * zf, zf, 1.6)))[:, None], back)          # floor going back into the dark
        lin[m] = np.where(hit[:, None], c, back); S.arch.append(m)
    # the hole behind the loose stones
    lo = (sid == 3) & np.isin(S.bid, LID); S.loose = lo; S.solid = lin.copy(); x, y = dx[lo], dy[lo]
    q, n, hit = march_opening(x, y, lambda u, v: np.isin(rightM(u, v)[1], LID), 'right'); a = V(.36, .31, .27) * (1 + .20 * tex(N1, q[:, 0] * 2, q[:, 1], .9) + .15 * tex(N3, q[:, 2], q[:, 1], .9))[:, None]; c = lit(a, light(q, n, np.full(len(x), .6, f32)), .85)
    ed = leftM(q[:, 0] * 1.6 + 2, q[:, 1])[0]; c = c * (mix(.30, 1.0, sm(ed, -.01, .03)) * mix(1.0, .35, sm(q[:, 0], HW + .05, HW + DREV)))[:, None]
    t_ = (HW + 2.2) / x; Y, Z = y * t_, t_; gl = np.exp(-((Y + 3.4) / 1.5) ** 2 - ((Z - 11.0) / 2.6) ** 2) * (.5 + .7 * sm(leftM(Z, Y)[0], 0, .05)); lin[lo] = np.where(hit[:, None], c, np.where((Y < -EYE)[:, None], V(.026, .0046, .0010) * (np.exp(-np.maximum(-EYE / np.minimum(y, -1e-4) * x - HW, 0) / 1.1) * (1 + .25 * tex(N1, Z * 2, Y * 2, 1.5) + .18 * tex(N3, Z, Y, 1.5)))[:, None], V(.018, .0032, .0008) * (gl * sm(-Y, .6, 2.8))[:, None]))             # and far down, the red cave
    # the post
    ox, oz = -PX, -PZ; rr = PR * (1 + .10 * np.clip(-(dy * PZ), -1.6, 2.6) / 2.6); a_ = dx * dx + 1; b_ = 2 * (dx * ox + oz); disc = b_ * b_ - 4 * a_ * (ox * ox + oz * oz - rr * rr); tp = (-b_ - np.sqrt(np.maximum(disc, 0))) / (2 * a_); yp = dy * tp
    m = (disc > 0) & (yp > -EYE + .03) & (yp < RY + RK * (ZB - PZ) - .22); T = tp[m]; q = st(dx[m] * T, dy[m] * T, T); n0 = norm(st(q[:, 0] - PX, 0 * T, q[:, 2] - PZ)); th = np.arctan2(n0[:, 0], -n0[:, 2]); nf = np.floor(th / (np.pi / 5) + .5); thf = nf * np.pi / 5; n1 = st(np.sin(thf), 0 * T, -np.cos(thf))          # hewn to ten flats with the adze
    kn = np.zeros(len(T)); u = th * PR; v = q[:, 1].copy()
    for ku, kv in ((-.02, -1.30), (.10, -.35), (-.13, .55)): e_ = np.exp(-(((u - ku) / .065) ** 2 + ((q[:, 1] - kv) / .11) ** 2)); kn = np.maximum(kn, e_); u = u + .05 * e_ * np.sign(u - ku + 1e-4)
    a, g = wood(v, u * 1.2, np.full(len(T), 40), (.37, .225, .12)); a = a * (1 - .62 * sm(kn, .70, .93))[:, None] * (1 - .25 * sm(kn, .35, .6) * (1 - sm(kn, .6, .75)))[:, None]
    adze = tex(N1, u * 3 + nf * .7, v * 1.1, 1.3); n = norm(mix(n0, n1, .12) + st(.10 * g, .10 * adze, 0 * g)); edge = np.exp(-(np.abs(th / (np.pi / 5) + .5 - np.floor(th / (np.pi / 5) + .5) - .0) * PR * .63 / .010)); a = a * (1 + .06 * edge)[:, None]
    a = mix(a, V(.10, .085, .060), (.65 * sm(-v, 1.9, 2.6))[:, None])                                                   # damp and dirt at the foot
    iron = np.zeros(len(T))
    for y0 in (1.02, 1.28): on = sm(.055 - np.abs(v - y0), -.004, .006); iron = np.maximum(iron, on)
    a = mix(a, V(.17, .155, .15) * (1 + .3 * g)[:, None], iron[:, None]); L = light(q, n.astype(f32), 1 - .5 * np.exp(-(v + EYE) / .16) * np.ones(len(T)), shadow=False); rim = sm(np.abs(np.sin(th)), .80, .98) * np.exp(-((v + .75) / 1.5) ** 2); lin[m] = lit(a, L) + a * (rim * .25)[:, None] * V(1.0, .60, .26); S.post = m; S.postz = T
    S.P, S.sid, S.lin, S.tz = P, sid, lin, np.where(m, tp, tz); return S

def air(S):
    q = 4; Z = S.tz[::q, ::q]; x = S.dx[::q, ::q]; y = S.dy[::q, ::q]; n = 110; sh = np.zeros_like(Z); ha = np.zeros_like(Z); z0 = 3.6; dz = (np.maximum(Z, z0 + .01) - z0) / n
    for k in range(n):
        z = z0 + (k + .5) * dz; p = st(x * z, y * z, z); sh += grating(p, .05) * dz * (1 + .35 * tex(N1, p[..., 0] + .3 * z, p[..., 1], 5.0)) * np.exp(-np.maximum(GR[1] - p[..., 1], 0) / 3.2)
        for T in (T1, T2): L = T + V(0, .1, 0) - p; ha += dz / ((L * L).sum(-1) + .045)
    up = lambda a: np.asarray(Image.fromarray(a.astype(f32)).resize((W, H), Image.BICUBIC)); return up(sh)[..., None] * MOON_COL * E['air_moon'] + up(ha)[..., None] * T_COL * E['air_torch']
def vignette(S): r2 = ((S.gx - 161) / 158) ** 2 + ((S.gy - 98) / 96) ** 2; return mix(1.0, .13, sm(r2, .34, 1.50))[..., None]
def glaze(o, a): l = -np.log(1 - np.clip(o, 0, .985) ** 2.05) / 2.55; return np.clip(1 - np.exp(-(l + a) * 2.55), 0, 1) ** (1 / 2.05)

# ---------------- straw trodden into the floor ----------------
def straw(o):
    n = 26000; x = rng.uniform(-HW, HW, n).astype(f32); z = rng.uniform(3.4, ZB - .03, n).astype(f32); r = np.sqrt((x - PX) ** 2 + (z - PZ) ** 2); d = sm(tex(N1, x, z, 3.6) + .5 * tex(N2, x, z, 1.5), -.3, 1.7) * np.where(r < RB, .10, .50) + .02; k = rng.random(n) < d; x, z = x[k], z[k]; n = len(x)
    a = np.arctan2(z - PZ, x - PX) + np.pi / 2 + rng.normal(0, .55, n); ln = rng.uniform(.08, .30, n); P = st(x, np.full(n, -EYE + .02), z); D = st(np.cos(a), 0 * a, np.sin(a)) * ln[:, None] / 2; bend = st(-np.sin(a), 0 * a, np.cos(a)) * (rng.normal(0, .07, n) * ln)[:, None]
    pal = np.array([[.66, .48, .22], [.52, .35, .16], [.74, .58, .30], [.40, .26, .12]], f32)[rng.integers(0, 4, n)] * rng.uniform(.55, 1.05, (n, 1)); N = norm(st(rng.normal(0, .3, n), np.ones(n), rng.normal(0, .3, n))); g = grade(lit(pal, light(P, N.astype(f32), ao(P, 0)))); cl = lambda q: np.stack([np.clip(q[:, 0], -HW, HW), q[:, 1], np.minimum(q[:, 2], ZB)], -1)
    pa, pm, pb = pc.proj(cl(P - D)), pc.proj(P + bend), pc.proj(cl(P + D)); b = Brush(); w = np.maximum(1, np.round(.0085 * F / z * Q)).astype(int); gi = (g * 255).astype(int)
    for i in np.argsort(-z): p = [tuple(pa[i]), tuple(pm[i]), tuple(pb[i])]; b.d.line([(u + 1, v + 1.5) for u, v in p], fill=(10, 7, 12, 95), width=int(w[i]) + 1); b.d.line(p, fill=(*gi[i], 235), width=int(w[i]))
    return b.onto(o)

# ---------------- props ----------------
def tone(P, N, alb): return grade(lit(V(*alb), light(np.asarray(P, f32)[None], norm(np.asarray(N, f32)[None]), np.ones(1, f32))))[0]
def at(x, y, z): return V(wx(x, z), wy(y, z), z)
def cast(o, draw, dx, dy, soft, a=.6): b = Brush(); draw(b); k = np.asarray(b.im.filter(ImageFilter.GaussianBlur(Q * soft)), f32)[..., 3] / 255; return o * (1 - a * np.roll(np.roll(k, int(dx * Q), 1), int(dy * Q), 0))[..., None]
def chain(b, x0, y0, x1, y1, sag, col, hi, n, s=1.0):
    for k in range(n):
        t = (k + .5) / n; x, y = mix(x0, x1, t) + sag * np.sin(np.pi * t), mix(y0, y1, t)
        if k % 2: b.oval(x, y, .46 * s, .92 * s, col, .34 * s); b.line([(x + .34 * s, y - .5 * s), (x + .36 * s, y + .35 * s)], .20 * s, hi, .9)
        else: b.line([(x, y - .85 * s), (x, y + .85 * s)], .52 * s, col); b.line([(x + .16 * s, y - .6 * s), (x + .16 * s, y + .5 * s)], .20 * s, hi, .9)
def AXES(b, steel, haft, lit=None):
    """crossed axes over the right-hand arch, outlines read off the original; lit: only the light that falls on the blades from above"""
    m = lambda p: [(416 - x, y) for x, y in p]; blade = [(205.0, 49.6), (204.7, 47.6), (203.2, 46.9), (201.6, 47.7), (199.2, 46.8), (196.2, 46.9), (195.6, 48.4), (198.2, 50.0), (200.3, 51.3), (201.7, 53.2), (203.2, 54.2), (203.9, 51.4)]
    if lit is not None:                                                        # the ground edge, and the ridge where the head is forged onto the haft
        for g in (lambda p: p, m): b.poly(g([(195.6, 48.4), (198.2, 50.0), (200.3, 51.3), (201.7, 53.2), (203.2, 54.2), (202.7, 52.4), (201.2, 50.4), (198.9, 49.0), (196.3, 47.8)]), lit); b.line(g([(196.8, 47.2), (199.2, 47.2), (201.6, 48.1), (203.1, 47.3)]), .3, lit, .7)
        return
    if haft is not None:
        for g in (lambda p: p, m): b.line(g([(203.6, 49.0), (212.6, 57.7)]), 1.15, haft)
    if steel is not None:
        for g in (lambda p: p, m): b.poly(g(blade), steel)
def his_shape(rgb, sprite=None):
    """the prisoner in the original's own pixels (`figure` in trace_kit.py); sprite: his head and shoulders in one of the three positions"""
    from trace_kit import figure
    a = rgb.astype(int).copy(); r, g, b_ = a[..., 0], a[..., 1], a[..., 2]; m = ((r > 1.6 * b_) | (g >= r + 3)) & (r > 20); k = np.zeros_like(m); k[66:123, 42:53] = True; m &= k
    if sprite is not None: q = sprite[..., 3] > 127; a[71:87, 42:58][q] = sprite[..., :3][q]; m[71:87, 42:58] |= q
    for y in range(72, 94):                                                    # the hollows between arms and chest are his own shadow, not wall
        x = np.flatnonzero(m[y]); a[y, x[0]:x[-1] + 1][~m[y, x[0]:x[-1] + 1]] = (18, 11, 8); m[y, x[0]:x[-1] + 1] = True
    return figure(a, m, (38, 60, 22, 68), soft=1.15)
def round_post(bg, post, rgb):
    """the column's light, across its width, is the original's: dark at both edges, brightest right of the middle; it is what makes it round"""
    from trace_kit import LUM
    h = post.shape[0]; xs = np.arange(post.shape[1]) + .5; l = bg @ LUM; u = np.full(post.shape, -1., f32); n = 28; got = np.zeros(n); cnt = np.zeros(n) + 1e-6
    for y in range(h):
        x = np.flatnonzero(post[y] > .5)
        if len(x): u[y] = (xs - x[0]) / (x[-1] + 1 - x[0])
    for y in range(60 * K, 125 * K): ok = (u[y] >= 0) & (u[y] < 1); np.add.at(got, (u[y][ok] * n).astype(int), l[y][ok]); np.add.at(cnt, (u[y][ok] * n).astype(int), 1)
    got /= cnt; c = (np.arange(n) + .5) / n; src = (rgb[70:122, 154:169].astype(f32) / 255 @ LUM).mean(0); src = src.max() * (src / src.max()) ** 1.35; src[[0, -1]] *= .7; want = np.interp(c, (np.arange(15) + .5) / 15, src); want = np.convolve(np.pad(want, 2, 'edge'), [.1, .2, .4, .2, .1], 'valid'); k = want / np.maximum(got, .02); k *= got.mean() / want.mean() * .98; k = np.convolve(np.pad(k, 1, 'edge'), [.25, .5, .25], 'valid')
    return bg * mix(1.0, np.interp(np.clip(u, 0, 1), c, k), post)[..., None].astype(f32)
def props(o):
    # crossed axes over the right-hand arch
    both = lambda b: AXES(b, V(0, 0, 0), V(0, 0, 0)); o = cast(o, both, .6, 1.0, .5, .55); b = Brush(); AXES(b, V(.24, .235, .235), V(.40, .25, .15)); AXES(b, None, None, V(.46, .455, .44)); o = b.onto(o)
    # torch brackets; the flames are the game's sprites
    for x in (141.9, 177.9):
        def br(b, f=None):
            c = lambda *v: V(*v) if f is None else f; b.line([(x + 1.6, 86.0), (x, 73.2)], 1.9, c(.17, .095, .05)); b.line([(x + 1.0, 85.6), (x - .6, 73.4)], .45, c(.50, .29, .14)); b.oval(x + 1.7, 86.2, .95, .7, c(.13, .075, .045))
            b.poly([(x - 1.5, 74.6), (x + 1.6, 74.2), (x + 1.7, 71.5), (x - 1.5, 71.7)], c(.14, .07, .045)); b.line([(x - 1.4, 72.4), (x + 1.6, 72.1)], .5, c(.86, .44, .14)); b.line([(x - 1.4, 73.7), (x + 1.6, 73.4)], .4, c(.50, .22, .08))
            for y in (77.2, 81.6): b.line([(x - 1.2, y), (x + 2.4, y - .3)], 1.05, c(.12, .10, .105)); b.line([(x - 1.1, y - .3), (x + 1.6, y - .5)], .28, c(.62, .46, .32))
        o = cast(o, lambda b: br(b, V(0, 0, 0)), (-.3 if x < 160 else .7), 2.2, .7, .55); b = Brush(); br(b); o = b.onto(o)
    # a hook on a chain from the rafter, in the dark between the prisoner and the cell door
    ir, hi = V(.060, .056, .070), tone(at(84, 40, 8), (1, .2, -.4), (.8, .66, .5)) * .9 + .05
    def hook(b, c, h): chain(b, 85.5, 15.5, 85.5, 43.5, 0, c, h, 17, 1.0); p = [(85.5 + 2.3 * np.sin(k), 47.7 - 2.3 * np.cos(k)) for k in np.linspace(0, 4.4, 16)]; b.line([(85.5, 43.6), (85.5, 45.4)], .9, c); b.line(p, .85, c); b.line([(x + .22, y) for x, y in p[1:9]], .26, h)
    o = cast(o, lambda b: hook(b, ir, ir), -3.4, 2.4, .9, .5); b = Brush(); hook(b, ir, hi); o = b.onto(o)
    # the water bowl, tipped over, out of the prisoner's reach
    c1 = tone(at(66, 122, 8), (.5, .8, -.6), (.50, .33, .20)); s_ = Brush(); s_.oval(65.5, 123.6, 5.6, 1.5, V(.01, .01, .02), a=.7); s_.poly([(68.5, 122.8), (76.5, 122.2), (79.5, 123.4), (74.5, 124.8), (69.0, 124.5)], V(.03, .02, .02), .55); o = s_.onto(o, Q * .5)
    b = Brush(); b.poly([(61.6, 122.8), (62.2, 119.8), (64.2, 118.3), (66.8, 118.6), (68.8, 121.0), (69.0, 123.6), (66.0, 124.2)], c1 * .48); b.oval(68.0, 121.2, 1.35, 2.75, c1 * 1.15); b.oval(68.25, 121.3, .95, 2.2, V(.045, .032, .035)); b.line([(63.2, 119.5), (64.6, 118.8), (66.6, 119.0)], .4, c1 * 1.2); o = b.onto(o); return o

# ---------------- the prisoner ----------------
def over(o, c, x, y):
    """lay a painted piece (final size) on a painted picture (final size)"""
    h, w = c.shape[:2]; s = (slice(y * K, y * K + h), slice(x * K, x * K + w)); o[s] = o[s] * (1 - c[..., 3:]) + c[..., :3] * c[..., 3:]; return o

# ---------------- the cell door ----------------
DBOX = [0, -4, 32, 64]; FIG = V(.90, .88, .86)                                 # how much light falls on the prisoner
def door_frame(S, th):
    """the leaf at angle th from shut; hinged on the right, it swings towards us"""
    x0, y0, w, h = 96 + DBOX[0], 64 + DBOX[1], DBOX[2], DBOX[3]; cut = (slice(y0 * Q, (y0 + h) * Q), slice(x0 * Q, (x0 + w) * Q)); dx, dy = S.dx[cut], S.dy[cut]; ct, sn = np.cos(th), np.sin(th); hg = V(XL + DA - .01, 0, ZB + .03); D = V(-ct, 0, -sn); N0 = V(sn, 0, -ct); wide = 2 * DA - .02; thick = .075
    lin = np.zeros(dx.shape + (3,), f32); a = np.zeros(dx.shape, f32)
    def face(org, n, u):
        den = dx * n[0] + n[2]; t = (org @ n) / np.where(np.abs(den) < 1e-5, 1e-5, den); q = st(dx * t, dy * t, t); return q, (q - org) @ u, t
    q, e, t = face(hg + D * wide, D, -N0); m = (e > 0) & (e < thick) & (q[..., 1] > -EYE + .03) & (q[..., 1] < DSP) & (t > 0) & (th > .1)                      # the edge of the leaf
    if m.any(): al, g = wood(q[..., 1][m], e[m], np.full(m.sum(), 7), (.26, .15, .075)); lin[m] = lit(al, light(q[m], np.tile(D, (m.sum(), 1)).astype(f32), np.ones(m.sum(), f32)), .7); a[m] = 1
    q, u, t = face(hg, N0, D); y = q[..., 1]; o = door_out(XL + DA - u, y, XL); m = (u > 0) & (u < wide) & (o < .0) & (y > -EYE + .03) & (t > 0); u, y, qq = u[m], y[m], q[m]; f = u / .175 + .05 * np.sin(y * 2); k = np.floor(f); al, g = wood(y, u, (k + 3).astype(np.int32), (.34, .20, .10)); al = al * (1 - .85 * sm(np.abs(f - k - .5), .43, .48))[:, None] * mix(1, .6, sm(-y, 2.0, 2.65))[:, None]
    n = np.tile(N0, (len(u), 1)).astype(f32); iron = np.zeros(len(u)); riv = np.zeros(len(u))
    for y1 in (-2.22, -1.62, -1.05): s_ = np.abs(y - y1); on = sm(.055 - s_, -.003, .005); iron = np.maximum(iron, on); al = al * (1 - .5 * sm(.10 - s_, 0, .05) * (y < y1) * (1 - on))[:, None]; riv = np.maximum(riv, sm(.022 - np.sqrt(((u + .06) % .175 - .0875) ** 2 + (y - y1) ** 2), 0, .008)); n[:, 1] += on * np.clip((y - y1) / .05, -1, 1) * .5
    lock = sm(.115 - np.maximum(np.abs(u - .86), np.abs(y + 1.62) * .62), -.003, .006); iron = np.maximum(iron, lock); edge = -door_out(XL + DA - u, y, XL); iron = np.maximum(iron, sm(.045 - edge, 0, .006) * (y > DSP)); al = mix(al, V(.20, .185, .18) * (1 + .25 * g)[:, None], iron[:, None]); al = mix(al, V(.46, .43, .39), (.8 * riv)[:, None])
    key = np.maximum(sm(.024 - np.sqrt((u - .86) ** 2 + (y + 1.60) ** 2), 0, .006), sm(.011 - np.abs(u - .86), 0, .005) * (y < -1.60) * (y > -1.68)); al = al * (1 - .95 * key)[:, None]
    lin[m] = lit(al, light(qq, norm(n).astype(f32), np.ones(len(u), f32)), .80) * (.45 + .55 * sm(edge, 0, .07))[:, None]; a[m] = 1; g = kuwahara(grade(lin), 2) * vignette(S)[cut]; return small(g * .62, a)

def flames(bx, by, seed):
    """a torch's twelve flames, for a sprite whose top left corner is at (bx, by)"""
    x, y, w, h = bx + FBOX[0], by + FBOX[1], FBOX[2], FBOX[3]; gx, gy = grid(x, y, w, h); out = []; fx = bx + 5.9
    for k in range(12): p = (k / 12 + seed * .37) % 1; t = np.maximum(tongue(gx, gy, fx, 72.6, 3.4, 14.0, p, seed), tongue(gx, gy, fx - .7, 72.8, 2.5, 8.5, p, seed + 1.3)); c, a = fire_colour(t); out.append(small(c, a))
    return np.concatenate(out, 1)
FBOX = [-4, -14, 24, 26]

def main():
    web = sys.argv[1]; dst = os.path.join(web, 'handdrawn', 'room2'); os.makedirs(dst, exist_ok=True); S = build(); print('built', flush=True); A, vg = air(S), vignette(S)
    def finish(lin): return props(straw_on(paintwork(grade(lin))))
    first = {}
    def straw_on(o):
        global rng; rng = np.random.default_rng(1993); p = o; q = straw(o); return np.where(S.post[..., None], p, q)
    raw = finish(S.lin); wall = paintwork(grade(S.solid)); solid = np.where(S.loose[..., None], wall, raw)
    from trace_kit import settle
    rgb = np.asarray(Image.open(os.path.join(web, 'assets', 'room2', 'bg.png')).convert('RGB')); px, py, pw, ph = 38, 60, 22, 68; hd = np.asarray(Image.open(os.path.join(web, 'assets', 'room2', 'sprites', '0412.png')).convert('RGBA')); him = [his_shape(rgb, hd[:, k * 16:k * 16 + 16]) for k in range(3)]; c = him[0].copy()
    sh = np.zeros((H, W), f32); sh[py * Q:(py + ph) * Q, px * Q:(px + pw) * Q] = np.repeat(np.repeat(c[..., 3], SS, 0), SS, 1); sh = np.roll(np.roll(blur(sh, Q * .9), int(-1.6 * Q), 1), int(1.2 * Q), 0); raw = raw * (1 - .62 * sh)[..., None]           # his shadow on the wall
    orig = Image.open(os.path.join(web, 'assets', 'room2', 'bg.png')).convert('RGB'); q = Image.open(os.path.join(web, 'assets', 'room2', 'sprites', '2714.png')).convert('RGBA').crop((96, 0, 128, 64)); orig.paste(q, (264, 72), q)          # the original with its wall whole
    G = pc.plan(orig, solid * vg); hole = np.where(S.loose[..., None], np.minimum(G, .55), G); fin = lambda o, G=G: down(np.clip(glaze(np.clip(o * G, 0, 1), A) * vg, 0, 1)); c[..., :3] *= FIG; bg = fin(raw, hole); ax = Brush(); AXES(ax, V(1, 1, 1), None); bg = settle(bg, down((np.asarray(ax.im, f32)[..., 3] / 255)[..., None])[..., 0], rgb, .86, .85); bg = round_post(bg, down(S.post.astype(f32)[..., None])[..., 0], rgb); bg = over(bg, c, px, py).astype(f32); full = fin(solid); png(f'{dst}/bg.png', bg)
    # what the characters walk behind: the post, and the wall this side of the hole
    near = (S.sid == 3) & ~S.loose & (S.P[..., 2] < 7.38); al = down((S.post | near).astype(f32)[..., None]); png(f'{dst}/fg.png', np.dstack([bg * (al > 0), al]))
    png(f'{dst}/sprite_0412.png', np.concatenate([h_ * np.append(FIG, 1) for h_ in him], 1)); png(f'{dst}/sprite_2712.png', np.concatenate([door_frame(S, t) for t in (1.50, 1.12, .78, .42, 0)], 1))
    png(f'{dst}/sprite_0408.png', flames(136, 63, 1)); png(f'{dst}/sprite_041e.png', flames(172, 63, 2))
    # the loose stones: 0 = gone ... 3 = the whole wall; the top courses go first
    ix = np.argwhere(S.loose); y0, x0 = ix.min(0) // Q; y1, x1 = ix.max(0) // Q + 1; BB = [int(x0 - 264), int(y0 - 72), int(x1 - x0), int(y1 - y0)]; order = sorted(LOOSE, key=lambda k: -LOOSE[k][1]); fr = []
    for part in (0, .34, .68, 1):
        keep = order[len(order) - int(round(part * len(order))):]; m = down((S.loose & np.isin(S.bid, keep)).astype(f32)[..., None]) if keep else np.zeros(bg.shape[:2] + (1,), f32); fr.append(np.dstack([full * (m > 0), m])[y0 * K:y1 * K, x0 * K:x1 * K])
    png(f'{dst}/sprite_2714.png', np.concatenate(fr, 1)); print('loose stones', len(order), 'box', BB)
    # flicker
    N = np.zeros_like(S.P)
    for k, v in {0: (0, 1, 0), 1: (0, 0, -1), 2: (1, 0, 0), 3: (-1, 0, 0), 4: (0, -1, 0)}.items(): N[S.sid == k] = V(*v)
    g = 0; halo = 0
    for T, x in ((T1, 141.9), (T2, 177.9)): L = T - S.P; d2 = (L * L).sum(-1); d = np.sqrt(d2); g = g + np.maximum(((L * N).sum(-1) / d + .3) / 1.3, 0) / (d2 + .5) * np.exp(-d / 3.2) * post_shadow(S.P, T); r2 = (S.gx - x) ** 2 + (S.gy - 68) ** 2; halo = halo + .26 * np.exp(-r2 / 150) + .13 * np.exp(-r2 / 1100)
    g = (1 - np.exp(-g * 2.4)) * (.35 + .9 * (np.repeat(np.repeat(bg, SS, 0), SS, 1) * V(.3, .59, .11)).sum(-1)); g[S.arch[0] | S.arch[1]] *= .3; g[S.post] *= .25; png(f'{dst}/glow.png', down((np.clip(g * .32 + halo, 0, 1) * .55)[..., None] * V(1.0, .55, .20) * np.clip(G.mean(-1, keepdims=True) * 1.6 + np.minimum(halo, 1)[..., None], 0, 1)))
    names = ['bg', 'fg', 'sprite_0412', 'sprite_2712', 'sprite_0408', 'sprite_041e', 'sprite_2714']; man = dict(scale=K, files={k: k + '.png' for k in names}, boxes={'sprite_0412': [px - 42, py - 71, pw, ph], 'sprite_2712': DBOX, 'sprite_0408': FBOX, 'sprite_041e': FBOX, 'sprite_2714': BB}, glow='glow.png', lamps=[1032, 1054], shadows=True)
    json.dump(man, open(f'{dst}/manifest.json', 'w'), indent=1); ip = os.path.join(web, 'handdrawn', 'index.json'); ix = json.load(open(ip)); ix['rooms'] = sorted(set(ix['rooms']) | {2}); json.dump(ix, open(ip, 'w'))
if __name__ == '__main__': main()
