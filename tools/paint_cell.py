#!/usr/bin/env python3
"""Usage: paint_cell.py <web_dir> [--preview file.png]
Paints Room 1 (the cell) for the hand-drawn set, web/handdrawn/room1/. Not a filter over the original pixels: the cell is built as a stage set in the original's own perspective, lit, and
painted. Art direction: notes/art_direction_room1.md. numpy + Pillow.

Space: the original is a one-point perspective with its vanishing point at screen (160, 114) - Diermot's eye level. With a focal length of 200 screen pixels and the eye 1.7 m above the floor
the back wall is 11.6 m away and the room 5.07 m wide. X right, Y up from the eye, Z away. Everything the game uses is placed by its original screen position."""
import sys, os, json, multiprocessing
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

K = 4; SS = 2; Q = K * SS                                  # K = pixels per game pixel in the result; painted SS times larger
W0, H0 = 320, 192; W, H = W0 * Q, H0 * Q
F, CX, CY = 200.0, 160.0, 114.0
EYE = 1.70; ZB = 11.60; HW = 2.535; VY = 1.585              # floor depth, back wall, half width, height where the vault springs
rng = np.random.default_rng(1992)
f32 = np.float32
def sm(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): return a + (b - a) * t
def V(*c): return np.array(c, f32)
def norm(v): return v / np.maximum(np.sqrt((v * v).sum(-1, keepdims=True)), 1e-6)

# ---------------- noise: tileable fields, sampled in metres ----------------
def field(n, beta, seed, lo=1, hi=1e9):
    r = np.random.default_rng(seed); fx = np.fft.fftfreq(n)[:, None] * n; fy = np.fft.rfftfreq(n)[None] * n; k = np.sqrt(fx * fx + fy * fy); k[0, 0] = 1
    s = np.fft.rfft2(r.standard_normal((n, n))) * k ** -beta * (k >= lo) * (k <= hi); s[0, 0] = 0; a = np.fft.irfft2(s, (n, n)); return (a / a.std()).astype(f32)
N1 = field(1024, 1.7, 1); N2 = field(1024, 1.7, 2); N3 = field(1024, 1.1, 3, 8); N4 = field(1024, 1.7, 4)
def tex(a, u, v, scale):
    """field `a` at (u, v); `scale` = metres per tile"""
    n = a.shape[0]; x = u / scale * n; y = v / scale * n; xi = np.floor(x).astype(np.int32); yi = np.floor(y).astype(np.int32); fx = (x - xi).astype(f32); fy = (y - yi).astype(f32)
    x0 = xi % n; x1 = (xi + 1) % n; y0 = yi % n; y1 = (yi + 1) % n
    return (a[y0, x0] * (1 - fx) + a[y0, x1] * fx) * (1 - fy) + (a[y1, x0] * (1 - fx) + a[y1, x1] * fx) * fy
def hash1(i, s): return np.random.default_rng(s).random(8192).astype(f32)[(i * 7919 + s * 131) % 8192]

# ---------------- stonework ----------------
def rbox(u, v, u0, u1, v0, v1, r):
    """distance to the edge of a rounded block, positive inside"""
    cx, cy = (u0 + u1) / 2, (v0 + v1) / 2; hx, hy = (u1 - u0) / 2 - r, (v1 - v0) / 2 - r; ax = np.abs(u - cx) - hx; ay = np.abs(v - cy) - hy
    return r - (np.sqrt(np.maximum(ax, 0) ** 2 + np.maximum(ay, 0) ** 2) + np.minimum(np.maximum(ax, ay), 0))
class Courses:
    """coursed rubble: courses of uneven height, blocks of uneven length, now and then one block split into two low ones"""
    def __init__(s, v0, v1, hmin, hmax, lmin, lmax, u0, u1, seed, gap=.015, rad=.075, warp=.035):
        r = np.random.default_rng(seed); s.v = [v0]
        while s.v[-1] < v1: s.v.append(s.v[-1] + r.uniform(hmin, hmax))
        s.v = np.array(s.v, f32); s.rows = []; s.gap, s.rad, s.warp, s.seed = gap, rad, warp, seed; m = 0
        for _ in range(len(s.v)):
            e = [u0 - r.uniform(0, lmax)]
            while e[-1] < u1: e.append(e[-1] + (r.uniform(lmin, lmax) if r.random() > .16 else r.uniform(lmin * .5, lmin)))
            s.rows.append(np.array(e, f32)); m = max(m, len(e))
        s.J = np.full((len(s.rows), m + 1), 1e3, f32)
        for i, e in enumerate(s.rows): s.J[i, :len(e)] = e
        s.split = r.random((len(s.rows), m + 1)) < .10; s.sv = r.uniform(.4, .6, (len(s.rows), m + 1)).astype(f32)
    def __call__(s, u, v):
        uu = u + s.warp * tex(N1, u, v, 3.1) + .010 * tex(N2, u, v, .9); vv = v + s.warp * .8 * tex(N2, u + 5, v, 2.7) + .008 * tex(N1, u, v + 3, .8)
        i = np.clip(np.searchsorted(s.v, vv) - 1, 0, len(s.v) - 2); e = s.J[i]                                      # (…, m)
        j = np.clip((e <= uu[..., None]).sum(-1) - 1, 0, s.J.shape[1] - 2)
        u0 = np.take_along_axis(e, j[..., None], -1)[..., 0]; u1 = np.take_along_axis(e, j[..., None] + 1, -1)[..., 0]; v0 = s.v[i]; v1 = s.v[i + 1]
        sp = s.split[i, j]; vm = mix(v0, v1, s.sv[i, j]); up = vv > vm; v0 = np.where(sp & up, vm, v0); v1 = np.where(sp & ~up, vm, v1)
        ident = (i * 97 + j * 2 + (sp & up)).astype(np.int32) + s.seed * 1000
        d = rbox(uu, vv, u0 + s.gap, u1 - s.gap, v0 + s.gap, v1 - s.gap, s.rad * (.6 + .8 * hash1(ident, 11)))
        return d, ident, (uu - (u0 + u1) / 2) / np.maximum(u1 - u0, .1), (vv - (v0 + v1) / 2) / np.maximum(v1 - v0, .1)

backM = Courses(-EYE, 5, .47, .57, .55, 1.15, -3, 3, 5); leftM = Courses(-EYE, 5, .47, .60, .55, 1.2, 1, 12.5, 6); rightM = Courses(-EYE, 5, .47, .60, .55, 1.2, 1, 12.5, 7)
vaultM = Courses(0, 9, .36, .46, .7, 1.4, 1, 12.5, 8, rad=.05); floorM = Courses(1, 13, .62, .95, .6, 1.25, -4, 4, 9, gap=.016, rad=.05, warp=.05)

# the door: an arched opening in the left wall; Z of its two sides, half width, spring and rise of the arch, depth of the reveal
DZ0, DZ1 = 6.50, 8.62; DZC = (DZ0 + DZ1) / 2; DA = (DZ1 - DZ0) / 2; DB = .56; DREV = .30
def jamb(z, y):
    """which stone of the doorway is level with (z, y): number, place across it 0..1. Uneven courses down each side, wedges over the arch; the same stones show on the wall and inside the opening"""
    far = z > DZC; c = (y + EYE) / .425 + .17 * np.sin(y * 3.3 + 2.1 * far) + .035 * tex(N2, z, y, .8); ang = np.arctan2(np.maximum(y, 0) / DB, (z - DZC) / DA) / np.pi; w = ang * 9 + .16 * np.sin(ang * 17.0) + .03 * tex(N1, z, y, .7)
    q = np.where(y > 0, w, c); k = np.floor(q); return np.where(y > 0, k, 50 + k + 40 * far).astype(np.int32), q - k
def door_out(z, y):
    """the opening as it was built: every stone stands a little further in or out, with worn corners"""
    k, f = jamb(z, y); worn = sm(np.abs(f - .5), .30, .52); return door_plain(z, y) + .055 * (hash1(k, 51) - .5) + .030 * worn + .014 * tex(N1, z * 1.3, y, 1.0)
def door_plain(z, y):
    """distance outside the opening's edge (negative = in the opening)"""
    a = np.sqrt(((z - DZC) / DA) ** 2 + (np.maximum(y, 0) / DB) ** 2); r = np.sqrt((z - DZC) ** 2 + np.maximum(y, 0) ** 2)
    return np.where(y > 0, r * (1 - 1 / np.maximum(a, 1e-3)), np.abs(z - DZC) - DA)
WX0, WX1, WY0, WY1 = -.20, .42, 1.45, 2.40; WTH = .42                  # the window: opening in the back wall and the wall's thickness
def win_in(x, y): return np.minimum(np.minimum(x - WX0, WX1 - x), np.minimum(y - WY0, WY1 - y + .0))

def dress(z, y):
    """the dressed stones round the door: wedges over the arch, long-and-short blocks down the sides. Returns distance inside a stone, id"""
    o = door_out(z, y); k, f = jamb(z, y); up = y > 0; r = np.sqrt((z - DZC) ** 2 + np.maximum(y, 0) ** 2) * np.pi / 9; th = np.where(up, np.where(k == 4, .47, .33 + .09 * hash1(k, 52)), np.where((k + (z > DZC)) % 2 == 0, .47, .31) - .05 * hash1(k, 53))
    ln = np.where(up, r, .425); e = .5 - np.abs(f - .5); a = np.minimum(o + .035, th - o); b = e * ln; q = .07; hx = np.maximum(q - a, 0); hy = np.maximum(q - b, 0); return np.minimum(np.minimum(a, b), q - np.sqrt(hx * hx + hy * hy)) - .006, k          # with rounded corners

def height(surf, u, v):
    """relief of a surface (metres towards the room) with what the painter needs to know about it: block id, distance inside the block"""
    d, i, lu, lv = {'back': backM, 'left': leftM, 'right': rightM, 'vault': vaultM, 'floor': floorM}[surf](u, v)
    if surf == 'left':
        dd, di = dress(u + .012 * tex(N1, u, v, 1.0), v + .012 * tex(N2, u, v, 1.1)); o = door_out(u, v); m = dd > -.02
        ring = (o < .50) & (dd > -.012); d = np.where(ring, dd, np.where(o < .28, np.minimum(d, .004), d)); i = np.where(ring, 90000 + di, i); lu = np.where(ring, 0, lu); lv = np.where(ring, 0, lv)
    if surf == 'back': d = np.minimum(d, -win_in(u, v) - .02)
    amp = {'floor': .020, 'vault': .035}.get(surf, .055)
    t1 = hash1(i, 21) - .5; t2 = hash1(i, 22) - .5; out = hash1(i, 23)
    body = amp * (1 - np.exp(-np.maximum(d, 0) / .035)) * (.75 + .5 * out)                                          # rounded arris, each block standing a little more or less proud
    rough = .011 * tex(N1, u + i * .37, v, 1.5) + .0040 * tex(N3, u, v + i * .11, 3.6)
    chip = -.02 * sm(tex(N4, u, v, 1.1), 1.35, 1.9)
    h = np.where(d > 0, body + .05 * (t1 * lu + t2 * lv) * (surf != 'floor') + rough + chip, -.018 + .5 * rough)
    return h.astype(f32), d.astype(f32), i

# ---------------- light ----------------
TORCH = V(2.34, .50, 9.55); T_COL = V(1.0, .50, .15); MOON_COL = V(.46, .66, 1.0)
WC = V((WX0 + WX1) / 2, (WY0 + WY1) / 2, ZB); MT = V(-.30, -EYE, 7.05); MD = (WC - MT) / np.linalg.norm(WC - MT)            # the moonlight's direction (towards the window) through the window's centre onto the floor
CRACK = V(2.535, -.68, 6.30)
def moon_vis(P, soft=.02):
    """1 where the point sees the moon through the barred window"""
    s = (ZB + .1 - P[..., 2]) / MD[2]; x = P[..., 0] + s * MD[0]; y = P[..., 1] + s * MD[1]
    v = sm(win_in(x, y), -soft, soft * 2.2) * (s > 0)
    for b in (160.5, 163.5, 166.5): bx = (b - CX) * ZB / F; v = v * sm(np.abs(x - bx), .010, .010 + soft * 1.6)
    return v
def torch_at(P, N, wrap=.12):
    L = TORCH - P; d2 = (L * L).sum(-1); d = np.sqrt(d2); nl = ((L * N).sum(-1) / d + wrap) / (1 + wrap); return np.maximum(nl, 0) / (d2 + .55) , d

def surfaces():
    """what each pixel sees: position, normal frame, surface and relief"""
    ys, xs = np.mgrid[0:H, 0:W].astype(f32); dx = ((xs + .5) / Q - CX) / F; dy = -((ys + .5) / Q - CY) / F
    big = 1e6
    tf = np.where(dy < -1e-5, -EYE / np.minimum(dy, -1e-5), big); ts = HW / np.maximum(np.abs(dx), 1e-6); tb = np.full_like(dx, ZB)
    a = dx * dx + dy * dy; b = -2 * dy * VY; c = VY * VY - HW * HW; tv = (-b + np.sqrt(np.maximum(b * b - 4 * a * c, 0))) / np.maximum(2 * a, 1e-9)
    ts = np.where(ts * dy > VY, big, ts); tv = np.where(tv * dy > VY, tv, big)
    t = np.minimum(np.minimum(tf, ts), np.minimum(tb, tv)); P = np.stack([dx * t, dy * t, t], -1)
    sid = np.where(t == tf, 0, np.where(t == tb, 1, np.where(t == tv, 4, np.where(dx < 0, 2, 3)))).astype(np.int8)
    return P, sid, dx, dy

NAMES = {0: 'floor', 1: 'back', 2: 'left', 3: 'right', 4: 'vault'}
def uv_frame(s, P):
    X, Y, Z = P[..., 0], P[..., 1], P[..., 2]; o = np.zeros_like(X); l = np.ones_like(X); st = lambda a, b, c: np.stack([a, b, c], -1)
    if s == 0: return X, Z, st(l, o, o), st(o, o, l), st(o, l, o)
    if s == 1: return X, Y, st(l, o, o), st(o, l, o), st(o, o, -l)
    if s == 2: return Z, Y, st(o, o, l), st(o, l, o), st(l, o, o)
    if s == 3: return Z, Y, st(o, o, l), st(o, l, o), st(-l, o, o)
    th = np.arctan2(Y - VY, -X); return Z, th * HW, st(o, o, l), st(np.sin(th), np.cos(th), o), st(np.cos(th), -np.sin(th), o)

STONES = np.array([[.47, .445, .41], [.51, .48, .43], [.41, .40, .385], [.49, .46, .42], [.44, .43, .40], [.55, .52, .465], [.40, .385, .375], [.46, .43, .385]], f32)          # the original's cold grey, barely warm
def mortar(u, v, damp):
    """colour of the joints: old lime and earth, moss where it is damp, slate where it is cold; a different mixture from place to place"""
    a = tex(N2, u + 3, v, 2.6); b = tex(N4, u, v + 7, 1.7); f = tex(N3, u, v, .9); c = np.ones(np.shape(u) + (3,), f32) * V(.135, .088, .052)
    c = mix(c, V(.088, .098, .120), sm(a, .1, 1.1)[..., None]); c = mix(c, V(.150, .070, .040), sm(-a, .5, 1.4)[..., None]); c = mix(c, V(.070, .108, .048), np.clip(sm(b, .2, 1.1) * (.35 + .9 * damp), 0, 1)[..., None]); return .56 * c * (1 + .20 * f + .12 * b)[..., None]
def bed(alb, mort, d, r, u, v, i):
    """a stone catches the light on its face and sinks into the mortar round it; no two stones are equally bright"""
    n = .030 * tex(N3, u, v, .9) + .022 * tex(N1, u, v, .7); k = sm(d + n * sm(d, 0, .05), -.004, r) ** 1.1; edge = 1 - .45 * np.exp(-((d - .012) / .014) ** 2)
    return mix(mort, alb * (.50 + .75 * hash1(i, 61))[..., None], k[..., None]) * edge[..., None]
def shade(P, s, open_mask=None):
    """albedo, normal, cavity, wetness of the points P on surface s"""
    u, v, tu, tv, n = uv_frame(s, P); nm = NAMES[s]; e = .007
    h, d, i = height(nm, u, v); hu, _, _ = height(nm, u + e, v); hv, _, _ = height(nm, u, v + e)
    N = norm(n - 1.15 * ((hu - h) / e)[..., None] * tu - 1.15 * ((hv - h) / e)[..., None] * tv)
    alb = STONES[(hash1(i, 31) * 8).astype(int) % 8] * (.80 + .42 * hash1(i, 32))[..., None]
    g1 = tex(N1, u, v, 2.3); g2 = tex(N2, u + 9, v, 5.0); g3 = tex(N3, u, v, 1.1); g4 = tex(N4, u, v + 4, 3.4)
    alb = alb * (1 + .10 * g1 + .07 * g3)[..., None]                                                                 # the paint: broad blotches, then short dabs
    alb = alb * mix(V(1, 1, 1), V(1.10, .98, .80), sm(g2, .2, 1.6)[..., None])                                         # iron stains
    if s == 0:                                                                                                         # flagstones, trodden earth and chaff over them
        k = litter(P[..., 0], P[..., 2]); alb = mix(alb * V(.62, .58, .54), V(.30, .20, .095) * (1 + .22 * g3 + .15 * g1)[..., None], (.86 * k)[..., None])
    Y = P[..., 1]; low = sm(-Y, .55, 1.75) if s else np.full_like(Y, .35)
    moss = sm(low * 1.35 + .30 * g1 + .22 * g3 + .25 * g4, .75, 1.5) * (1 - .35 * sm(d, .02, .10))                      # damp green creeping up from the floor, first along the joints
    alb = mix(alb, V(.135, .165, .085) * (1 + .35 * g3)[..., None], .72 * moss[..., None])
    wet = np.zeros_like(Y)
    if s == 1:                                                                                                        # water weeping from the window sill
        x = P[..., 0] + .05 * tex(N1, u, v, 1.9); run = np.zeros_like(x)
        for x0, w0, L in ((-.13, .045, 1.9), (.03, .03, 1.2), (.17, .06, 2.6), (.36, .035, 1.5)): run = np.maximum(run, np.exp(-((x - x0) / (w0 * (1 + .25 * (WY0 - Y)))) ** 2) * sm(Y, WY0 - L, WY0 - L + 1.0) * sm(WY0 + .02 - Y, 0, .06))
        wet = run; alb = alb * (1 - .55 * run)[..., None] * mix(V(1, 1, 1), V(.86, 1.02, .92), run[..., None])
    mort = mortar(u, v, low); mort = mort * np.where((i >= 90000) | ((s == 2) & (door_out(u, v) < .55)), 3.0, 1.0)[..., None]          # lime packed into the joints of the doorway
    if s: alb = bed(alb * np.where(i >= 90000, 1.30, 1.0)[..., None], mort, d, np.where(i >= 90000, .12, .24), u, v, i)
    else: alb = mix(mort, alb, sm(d, -.006, .010)[..., None])
    cav = mix(.42, 1.0, sm(d, -.015, .055)) * (1 - .10 * sm(-g1, .8, 2))
    return alb, N, cav.astype(f32), wet, d, i

def ao(P, s):
    X, Y, Z = P[..., 0], P[..., 1], P[..., 2]; c = lambda q, r: 1 - .62 * np.exp(-np.maximum(q, 0) / r); a = np.ones_like(X)
    if s != 0: a = a * c(Y + EYE, .42)
    if s != 1: a = a * c(ZB - Z, .55)
    if s in (0, 1): a = a * c(HW - np.abs(X), .50)
    return a

def light(P, N, A):
    """the three lights as separate layers (linear): cool ambient, torch, moon"""
    tl, d = torch_at(P, N); torch = (tl * 8.4 * np.exp(-np.maximum(d - 1.0, 0) / 3.1))[..., None] * mix(T_COL, V(1.0, .66, .34), np.exp(-d / .9)[..., None])
    bounce = (.62 * np.exp(-((P - V(1.5, -1.5, 9.2)) ** 2).sum(-1) / 9.0) * (.6 + .4 * N[..., 1]))[..., None] * V(.62, .30, .10)              # torchlight thrown back up by the straw
    up = .5 + .5 * N[..., 1]; win = np.exp(-((P - V(.1, .6, 11.0)) ** 2).sum(-1) / 22.0)
    amb = (V(.026, .050, .074) * (.55 + .75 * up)[..., None] + V(.044, .090, .135) * win[..., None]) * A[..., None]
    nl = np.maximum((N * MD).sum(-1), 0); moon = (nl * (.62 * moon_vis(P) + .38 * moon_vis(P, .09)) * 1.25)[..., None] * MOON_COL
    dc = CRACK - P; c2 = (dc * dc).sum(-1); ck = np.maximum((dc * N).sum(-1) / np.sqrt(c2 + 1e-6), 0) / (c2 + .05) * .055
    return amb, (torch + bounce) * A[..., None] ** .6 + ck[..., None] * V(1.0, .38, .08), moon

def air(P, dx, dy):
    """light caught by dust and smoke between the eye and the scene: the moon's shaft and the torch's halo (computed small, then enlarged)"""
    q = 4; Z = P[::q, ::q, 2]; x = dx[::q, ::q]; y = dy[::q, ::q]; n = 110; sh = np.zeros_like(Z); ha = np.zeros_like(Z)
    z0 = 4.0; dz = (np.maximum(Z, z0 + .01) - z0) / n
    for k in range(n):
        z = z0 + (k + .5) * dz; p = np.stack([x * z, y * z, z], -1); fall = np.exp(-((p - WC) ** 2).sum(-1) / 34.0)
        dust = 1 + .35 * tex(N1, p[..., 0] + .3 * z, p[..., 1], 5.0); sh += moon_vis(p, .045) * dz * fall * dust
        L = TORCH + V(-.05, .1, 0) - p; ha += dz / ((L * L).sum(-1) + .035)
    up = lambda a: np.asarray(Image.fromarray(a.astype(f32)).resize((W, H), Image.BICUBIC)); return up(sh), up(ha)

def architecture():
    P, sid, dx, dy = surfaces(); alb = np.zeros((H, W, 3), f32); N = np.zeros((H, W, 3), f32); cav = np.ones((H, W), f32); wet = np.zeros((H, W), f32); A = np.ones((H, W), f32); emit = np.zeros((H, W, 3), f32); D = np.zeros((H, W), f32)
    for s in range(5):
        m = sid == s; q = P[m]; a, n, c, w, d, i = shade(q, s); alb[m] = a; N[m] = n; cav[m] = c; wet[m] = w; A[m] = ao(q, s); D[m] = d
    # window: through the back wall
    m = (sid == 1) & (win_in(P[..., 0], P[..., 1]) > 0); x, y = dx[m], dy[m]; z = ZB + WTH; X, Y = x * z, y * z; sky = win_in(X, Y) > .02
    a = np.tile(V(.30, .30, .27), (m.sum(), 1)); n = np.zeros((m.sum(), 3), f32); top = Y > WY1 - .02; n[...] = V(0, 0, -1); n[top] = V(0, -1, 0); n[(X < WX0 + .02) & ~top] = V(1, 0, 0); n[(X > WX1 - .02) & ~top] = V(-1, 0, 0)
    alb[m] = a * (1 + .15 * tex(N3, X, Y, .8))[..., None]; N[m] = n; cav[m] = .8; q = P[m].copy(); q[:, 2] += .2; P[m] = q
    e = np.zeros((m.sum(), 3), f32); cloud = .5 + .5 * np.tanh(tex(N1, X, Y * 1.6, 2.2)); e[sky] = (V(.010, .021, .043) + V(.015, .028, .043) * cloud[..., None])[sky]; e[~sky] = V(.012, .022, .036); emit[m] = e; k = np.zeros((m.sum(), 3), f32); al = alb[m]; al[sky] = 0; alb[m] = al
    # door opening: reveal, threshold and the passage beyond
    dm = (sid == 2) & (door_out(P[..., 2], P[..., 1]) < 0)
    return P, sid, dx, dy, alb, N, cav, wet, A, emit, D, dm

# ---------------- straw ----------------
HX, HZ = 1.78, 8.95                                          # the bed: a heap slumped into the right-hand corner, under the torch
def heap(x, z):
    a = (x - HX - .10 * (z - HZ)) / .92; b = (z - HZ) / 1.75; r2 = a * a + b * b; n = .16 * tex(N1, x, z, 2.2)
    dent = 1 - .42 * np.exp(-(((x - 1.62) / .36) ** 2 + ((z - 8.6) / .75) ** 2)); return .56 * np.maximum(1 - r2 * (1 + n), 0) ** .85 * dent          # with the hollow where he sleeps
def litter(x, z):
    """how thickly straw covers the floor at (x, z), 0..1"""
    e = 1 - sm(((x - .15) / 2.35) ** 2 + ((z - 8.3) / 3.0) ** 2, .45, 1.15); n = .5 + .5 * np.tanh(.9 * tex(N1, x, z, 3.2) + .35 * tex(N2, x, z, 1.4))
    return np.clip(e * (.35 + .75 * n) + .9 * sm(heap(x, z), 0, .12), 0, 1)

def proj(P): return np.stack([CX + F * P[..., 0] / P[..., 2], CY - F * P[..., 1] / P[..., 2]], -1) * Q
def lamp(P, N, occl=1.0):
    amb, tor, mo = light(P, N, np.ones(P.shape[:-1], f32)); return amb * 2.0 * occl, tor * occl, mo

def straw_strokes():
    """every stalk as a short bent stroke in space: loose litter first, then the heap from the bottom up"""
    out = []
    def add(x, z, y, ang, tilt, ln, col, wd, N, occl):
        d = np.stack([np.cos(ang) * np.cos(tilt), np.sin(tilt), np.sin(ang) * np.cos(tilt)], -1); c = np.stack([x, y, z], -1); a = c - d * ln[:, None] / 2; b = c + d * ln[:, None] / 2; a[:, 1] = np.maximum(a[:, 1], -EYE + .004); b[:, 1] = np.maximum(b[:, 1], -EYE + .004)
        a[:, 0] = np.clip(a[:, 0], -9, HW - .01); b[:, 0] = np.clip(b[:, 0], -9, HW - .01); b[:, 2] = np.minimum(b[:, 2], ZB - .01); a[:, 2] = np.minimum(a[:, 2], ZB - .01)
        m = (a + b) / 2; m[:, 1] += rng.normal(0, .02, len(x)); L = lamp(m, N, occl[:, None]); out.append((a, m, b, col, wd, L, z))
    pal = np.array([[.78, .58, .27], [.66, .46, .20], [.86, .70, .38], [.52, .34, .15], [.60, .47, .26], [.42, .27, .12]], f32)
    n = 60000; x = rng.uniform(-2.5, 2.5, n).astype(f32); z = rng.uniform(4.6, 11.55, n).astype(f32); keep = rng.random(n) < litter(x, z) ** 1.35 * .80 + .012; x, z = x[keep], z[keep]; n = len(x)
    flow = .9 * tex(N1, x, z, 4.5); ang = rng.normal(0, .55, n) + flow
    add(x, z, -EYE + rng.uniform(.006, .035, n), ang, rng.normal(0, .05, n), rng.uniform(.10, .42, n), pal[rng.integers(0, 6, n)] * rng.uniform(.55, 1.05, (n, 1)), rng.uniform(.006, .011, n), norm(np.stack([rng.normal(0, .35, n), np.ones(n), rng.normal(0, .35, n)], -1)).astype(f32), rng.uniform(.45, 1, n))
    # the heap, in layers: dark and thick underneath, finer and lighter on top
    for lay, (n, lo, hi, dim) in enumerate(((5200, .0, .55, .30), (8000, .35, .95, .62), (6500, .80, 1.10, 1.0), (900, 1.0, 1.28, 1.25))):
        x = rng.normal(HX, .55, n * 3).astype(f32); z = rng.normal(HZ, .95, n * 3).astype(f32); h = heap(x, z); k = (h > .015) & (x < HW) & (z < ZB); x, z, h = x[k][:n], z[k][:n], h[k][:n]; m = len(x)
        gx = (heap(x + .05, z) - heap(x - .05, z)) / .1; gz = (heap(x, z + .05) - heap(x, z - .05)) / .1; N = norm(np.stack([-gx, np.ones(m), -gz], -1)).astype(f32); N = norm(N + rng.normal(0, .30, (m, 3))).astype(f32)
        a = np.arctan2(gz, gx) + rng.normal(0, .85, m); slope = np.sqrt(gx * gx + gz * gz); tilt = np.arctan(slope * np.cos(a - np.arctan2(gz, gx))) * .9 + rng.normal(0, .16 + .10 * (lay == 3), m)
        add(x, z, -EYE + h * rng.uniform(lo, hi, m), a, tilt, rng.uniform(.22, .60, m), pal[rng.integers(0, 6, m)] * dim * rng.uniform(.75, 1.15, (m, 1)), rng.uniform(.008, .014, m), N, np.full(m, 1.0) if lay > 1 else rng.uniform(.5, 1, m))
    return out

# ---------------- colour script ----------------
EXPO = dict(amb=.36, torch=1.12, moon=.80, air_moon=.035, air_torch=.0008)
def grade(lin):
    """film curve with violet-blue blacks and warm lights: the palette of the reference paintings"""
    o = 1 - np.exp(-np.maximum(lin, 0) * 2.55); o = np.clip(o, 0, 1) ** (1 / 2.05); y = (o * V(.3, .59, .11)).sum(-1, keepdims=True)
    o = o + (1 - sm(y, 0, .30)) * V(.010, .014, .034); o = y + (o - y) * 1.18; return np.clip(o, 0, 1)

def kuwahara(img, r):
    """brushwork: every pixel takes the mean of whichever quarter of its surroundings is the most even, which pulls tones together into dabs with crisp edges"""
    a = np.pad(img, ((r, r), (r, r), (0, 0)), 'edge').astype(np.float64); l = (a * np.array([.3, .59, .11])).sum(-1); box = lambda x: np.cumsum(np.cumsum(np.pad(x, ((1, 0), (1, 0)) + ((0, 0),) * (x.ndim - 2)), 0), 1)
    I, S1, S2 = box(a), box(l), box(l * l); h, w = img.shape[:2]; n = (r + 1) ** 2; best = np.full((h, w), 1e9); out = np.zeros_like(img, np.float64)
    for oy in (0, r):
        for ox in (0, r):
            g = lambda B: B[oy + r + 1:oy + r + 1 + h, ox + r + 1:ox + r + 1 + w] - B[oy:oy + h, ox + r + 1:ox + r + 1 + w] - B[oy + r + 1:oy + r + 1 + h, ox:ox + w] + B[oy:oy + h, ox:ox + w]
            m = g(S1) / n; var = g(S2) / n - m * m; k = var < best; best = np.where(k, var, best); out = np.where(k[..., None], g(I) / n, out)
    return out.astype(f32)
def blur(a, s):
    """gaussian blur of a float picture (three box passes)"""
    r = max(1, int(round(s * .98)))
    for ax in (0, 1):
        for _ in range(3):
            p = np.pad(a, [(r + 1, r) if k == ax else (0, 0) for k in range(a.ndim)], 'edge').astype(np.float64); c = np.cumsum(p, ax); n = a.shape[ax]; a = ((np.take(c, np.arange(2 * r + 1, 2 * r + 1 + n), ax) - np.take(c, np.arange(0, n), ax)) / (2 * r + 1)).astype(f32)
    return a
def paintwork(o):
    """painter's hand on the finished light: dabs, then drawn-in darks along the edges"""
    p = kuwahara(kuwahara(o, 5), 3); p = mix(o, p, .85); y = (p * V(.3, .59, .11)).sum(-1); line = np.clip((blur(y, 5) - blur(y, 1.4)) * 3.2, 0, .5); return p * (1 - line)[..., None]

# ---------------- props painted on the finished set ----------------
class Brush:
    """a transparent sheet at painting size; strokes are given in game pixels"""
    def __init__(s): s.im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)
    @staticmethod
    def c(col, a=1.0): return tuple(int(255 * min(1, max(0, v))) for v in col) + (int(255 * a),)
    def line(s, pts, w, col, a=1.0): s.d.line([(x * Q, y * Q) for x, y in pts], fill=s.c(col, a), width=max(1, round(w * Q)), joint='curve')
    def oval(s, x, y, rx, ry, col=None, w=None, a=1.0): s.d.ellipse([(x - rx) * Q, (y - ry) * Q, (x + rx) * Q, (y + ry) * Q], **({'fill': s.c(col, a)} if w is None else {'outline': s.c(col, a), 'width': max(1, round(w * Q))}))
    def poly(s, pts, col, a=1.0): s.d.polygon([(x * Q, y * Q) for x, y in pts], fill=s.c(col, a))
    def onto(s, o, soft=0, mul=False):
        a = np.asarray(s.im.filter(ImageFilter.GaussianBlur(soft)) if soft else s.im, f32) / 255; al = a[..., 3:]; rgb = a[..., :3] if not soft else a[..., :3]
        return o * (1 - al * (1 - rgb)) if mul else o * (1 - al) + rgb * al
def at(x, y, z): return V((x - CX) * z / F, (CY - y) * z / F, z)
def tone(P, N, alb): a, t, m = lamp(np.asarray(P, f32)[None], norm(np.asarray(N, f32))[None]); return grade((V(*alb) * (a * EXPO['amb'] + t * EXPO['torch'] + m * EXPO['moon']))[0])

def door_view(P, dx, dy, dm, theta=None):
    """the door's opening as painted light (linear colour) for the pixels `dm`: the reveal, the passage beyond and, with `theta`, the leaf standing at that angle (0 = shut).
    Also returns which of those pixels are leaf."""
    x, y = dx[dm], dy[dm]; n = len(x); col = np.zeros((n, 3), f32); hit = np.zeros(n, bool); leaf = np.zeros(n, bool); t0 = P[..., 2][dm]
    th_ = np.full(n, 1e6)
    for k in range(1, 49):                                                                                             # through the thickness of the wall
        X = -HW - DREV * k / 48; t = X / np.minimum(x, -1e-4); q = np.stack([x * t, y * t, t], -1); left = np.flatnonzero(~hit); ql = q[left]; m = np.zeros(n, bool); m[left] = (door_out(t[left], ql[:, 1]) > -.004) | (ql[:, 1] < -EYE)
        if m.any():
            e = .03; z_, y_ = t[m], q[m, 1]; g = np.stack([np.zeros(len(z_)), door_plain(z_, y_ + e) - door_plain(z_, y_ - e), door_plain(z_ + e, y_) - door_plain(z_ - e, y_)], -1); N = -norm(g); fl = y_ < -EYE; N[fl] = V(0, 1, 0); dep = -(X + HW)
            ids, f = jamb(z_, y_); u_ = dep * 1.0 + ids * .73; b_ = (.5 - np.abs(f - .5)) * .40 - .006; b_ = np.where(fl, .3 - .28 * np.exp(-((tex(N2, z_, u_ * 0 + dep, 1.1)) / .10) ** 2), b_); r_ = tex(N1, u_, y_, .9); r2_ = tex(N3, u_ * 1.4, y_, 1.0)
            N = norm(N + .30 * np.stack([tex(N2, u_, y_, .7), tex(N1, y_, u_, .8) - 1.6 * np.sign(.5 - f) * np.exp(-np.maximum(b_, 0) / .03) * ~fl, tex(N4, u_, y_, .7)], -1))          # rough faces, rounded towards the joints
            a = STONES[(hash1(ids + 90000, 31) * 8).astype(int) % 8] * (.80 + .42 * hash1(ids + 90000, 32))[:, None] * (1 + .13 * r_ + .10 * r2_)[:, None]; low = sm(-y_, .55, 1.75); moss = sm(low * 1.2 + .4 * r_ + .3 * r2_, .8, 1.6); a = mix(a, V(.135, .165, .085), .55 * moss[:, None])
            a = bed(a, 3.0 * mortar(u_, y_, low), b_, .12, u_, y_, ids + 90000); arris = np.exp(-dep / .035) * (.6 + .4 * r2_); a = a * (1 + .35 * arris)[:, None] * mix(1.0, .55, sm(dep, .04, DREV))[..., None]
            L = light(q[m], N.astype(f32), np.full(m.sum(), .75, f32)); c_ = a * (L[0] * 2 * EXPO['amb'] + L[1] * EXPO['torch']); col[m] = 1.15 * mix(c_, (c_ * V(.3, .59, .11)).sum(-1, keepdims=True) * V(1.06, 1.0, .92), .7); hit |= m; th_[m] = t[m]
    # the passage: black, with a breath of warm light from the guards' torches on its far wall and floor
    X = -HW - 2.0; t = X / np.minimum(x, -1e-4); Y = y * t; g = np.exp(-((t - 9.6) / 2.2) ** 2 - ((Y + .7) / 1.0) ** 2); d, i, _, _ = leftM(t, Y); back = V(.030, .013, .005) * (g * (.45 + .75 * sm(d, 0, .05)))[:, None]; col = np.where(hit[:, None], col, back)
    if theta is not None:
        h = V(-HW - DREV + .02, 0, DZ0 - .02); ct, st = np.cos(theta), np.sin(theta); den = x * ct + st; t = (h[0] * ct + h[2] * st) / np.where(np.abs(den) < 1e-4, 1e-4, den); q = np.stack([x * t, y * t, t], -1); w = (q - h) @ V(-st, 0, ct); yy = q[:, 1]
        # visible if it is a point of the leaf and nothing of the reveal stands in front of it
        inside = (door_plain(DZ0 + w, yy) < .06) & (w > 0) & (yy > -EYE + .035 + .022 * hash1(np.floor(np.clip(w, 0, 9) / .235).astype(int), 78) + .008 * tex(N3, w, yy, .6)) & (t > t0); X0 = -HW - DREV; front = q[:, 0] <= X0 + .05
        leaf = inside & front & (t < th_ + .01)
        pl = w / .235 + .10 * np.sin(yy * 1.3 + 2) + .16 * tex(N1, w * .4, yy * .8, 1.6) + .035 * tex(N3, w, yy, .9); k = np.floor(pl); fr = np.abs(pl - k - .5); b = hash1(k.astype(int), 77)
        grain = tex(N2, w * 5.5 + b * 7, yy * .55 + b * 3, 2.0); fine = tex(N3, w * 7, yy * .5, 2.4); a = mix(V(.215, .115, .052), V(.34, .20, .095), b[:, None]) * (1 + .22 * grain + .12 * fine)[:, None]; a = a * (1 - .85 * sm(fr, .455, .49))[:, None]
        a = a * mix(1, .55, sm(-yy, 1.0, 1.7))[:, None]; N = np.tile(V(ct, 0, st), (n, 1)); iron = np.zeros(n)
        for y0 in (-1.22, -.52, .12):                                                                                  # three hand-forged straps, tapering, with rivets
            hw = .062 * (1 - .32 * np.clip(w / 2.1, 0, 1)); s_ = np.abs(yy - y0 - .016 * np.sin(w * 3.1 + y0 * 5) - .007 * tex(N1, w, yy + y0, .5)); on = sm(hw - s_, -.004, .006); iron = np.maximum(iron, on)
            rv = np.sqrt(((w + .12) % .30 - .15) ** 2 + (yy - y0) ** 2); r_ = sm(.026 - rv, 0, .010); a = a * (1 - .55 * sm(s_ - hw, .0, .03) * 0 - .5 * (sm(.10 - s_, 0, .06) * (yy < y0) * (1 - on)))[:, None]
            a = mix(a, V(.150, .140, .135) * (1 + .3 * fine)[:, None], on[:, None]); a = mix(a, V(.36, .34, .32), (r_ * .8)[:, None]); N[:, 1] += on * np.clip((yy - y0) / .06, -1, 1) * .5
        rx, ry = w - 1.72, yy + .60; rr = np.sqrt(rx * rx + ry * ry); ring = sm(.020 - np.abs(rr - .085), 0, .008); pt = sm(.05 - np.sqrt(rx * rx + (ry - .085) ** 2), 0, .01); a = mix(a, V(.40, .37, .33), np.maximum(ring, pt * .7)[:, None])
        L = light(q, norm(N).astype(f32), np.ones(n, f32)); edge = sm(-door_out(DZ0 + w, yy) + .01, 0, .16) * (.82 + .18 * sm(tex(N2, w, yy, 1.2), -1, 1)); c = a * (L[0] * 2.6 * EXPO['amb'] + L[1] * EXPO['torch'] * 1.9) * (.35 + .65 * edge)[:, None]
        col = np.where(leaf[:, None], c, col)
    return col, leaf

def ironwork(o):
    """bars, chains, scratches, drain, bucket, torch plate and the crack, painted over the finished walls"""
    zb = ZB
    # bars, each with a cold edge; they are exactly the original's columns
    b = Brush()
    for i, x in enumerate((160.5, 163.5, 166.5)): b.line([(x, 72.2), (x + .05, 89.6)], 1.0, V(.030, .034, .045)); b.line([(x - .34, 72.6), (x - .30, 89.2)], .22, V(.20, .27, .38), .9)
    b.line([(156.6, 80.4), (167.2, 80.2)], .8, V(.035, .038, .05)); b.line([(156.6, 80.05), (167.2, 79.85)], .18, V(.18, .24, .34), .8); o = b.onto(o)
    # the prisoner's calendar, scratched above the bed
    r = np.random.default_rng(31); b = Brush(); sh = Brush(); lit = tone(at(188, 124, zb), (0, 0, -1), (.86, .78, .66)); y0 = 121.0; x0 = 176.6
    for row in range(3):
        x = x0 + r.uniform(-.4, .6)
        for grp in range((5, 5, 3)[row]):
            m = 5 if not (row == 2 and grp == 2) else 3
            for k in range(min(m, 4)): p = [(x + k * .82 + r.uniform(-.12, .12), y0 + r.uniform(-.2, .3)), (x + k * .82 + r.uniform(-.25, .25), y0 + 2.9 + r.uniform(-.3, .3))]; sh.line([(a + .17, c + .12) for a, c in p], .26, V(.05, .035, .03), .75); b.line(p, .24, lit, .80)
            if m == 5: p = [(x - .45, y0 + 2.3 + r.uniform(-.3, .3)), (x + 2.95, y0 + .7 + r.uniform(-.3, .3))]; sh.line([(a + .17, c + .12) for a, c in p], .26, V(.05, .035, .03), .75); b.line(p, .24, lit, .80)
            x += 4.55
        y0 += 4.3
    o = sh.onto(o); o = b.onto(o)
    # manacles on the back wall: a staple, two chains, open cuffs; their shadow falls away from the torch
    def chain(b, x0, y0, x1, y1, sag, col, hi, n):
        for k in range(n):
            t = (k + .5) / n; x = mix(x0, x1, t) + sag * np.sin(np.pi * t); y = mix(y0, y1, t); 
            if k % 2: b.oval(x, y, .46, .92, col, .34); b.line([(x + .34, y - .5), (x + .36, y + .35)], .20, hi, .9)
            else: b.line([(x, y - .85), (x, y + .85)], .52, col); b.line([(x + .16, y - .6), (x + .16, y + .5)], .20, hi, .9)
    def manacles(b, col, hi):
        for (x, y, ex, ey, sg) in ((130.2, 97.0, 129.4, 118.5, -.6), (138.6, 96.6, 139.6, 122.5, .7)):
            b.oval(x, y - 1.2, 1.35, 1.35, col, .55); b.line([(x + .75, y - 2.0), (x + 1.15, y - .9)], .24, hi); chain(b, x, y + .3, ex, ey, sg, col, hi, 15)
            b.oval(ex, ey + 2.5, 1.9, 2.2, col, .85); b.oval(ex + .25, ey + 2.4, 1.75, 2.0, hi, .18, .8); b.oval(ex - 1.7, ey + 3.5, .55, .55, col); b.line([(ex + 1.3, ey + 1.2), (ex + 1.9, ey + 2.4)], .26, hi)
    s_ = Brush(); manacles(s_, V(.02, .02, .035), V(.02, .02, .035)); a = np.asarray(s_.im.filter(ImageFilter.GaussianBlur(Q * .45)), f32)[..., 3] / 255; a = np.roll(np.roll(a, int(-1.7 * Q), 1), int(.9 * Q), 0); o = o * (1 - .62 * a)[..., None]
    b = Brush(); manacles(b, V(.105, .088, .085), tone(at(138, 108, zb - .1), (.5, .2, -1), (1.0, .82, .62)) * 1.05); o = b.onto(o)
    # drain at the foot of the wall
    b = Brush(); b.poly([(158.8, 143.6), (158.8, 139.6), (160.2, 138.4), (166.6, 138.4), (168.0, 139.6), (168.0, 143.6)], V(.012, .012, .02)); g = tone(at(164, 141, zb), (0, 0, -1), (.6, .55, .5))
    for x in (160.2, 161.9, 163.6, 165.3, 167.0): b.line([(x, 138.6), (x, 143.8)], .55, V(.07, .06, .06)); b.line([(x + .2, 138.9), (x + .2, 143.6)], .16, g, .9)
    b.line([(158.6, 138.6), (160.0, 137.9), (166.8, 137.9), (168.3, 138.7)], .35, g, .5); o = b.onto(o)
    # torch: only the iron plate it hangs from (torch and flame are the game's sprite)
    # slop bucket in the dark corner
    b = Brush(); P0 = at(124.5, 146, 10.9); c1 = tone(P0 + V(.2, 0, 0), (1, .3, -.3), (.42, .27, .14)); c0 = tone(P0, (-.3, 0, -1), (.30, .19, .10)) * .8 + .01; X, Y = 124.4, 146.6
    s_ = Brush(); s_.oval(X - 3.2, Y + .4, 7.2, 1.7, V(.01, .01, .02), a=.75); o = s_.onto(o, Q * .8)
    b.poly([(X - 3.9, Y - 7.4), (X + 3.9, Y - 7.4), (X + 3.2, Y), (X + 1.6, Y + .75), (X - 1.6, Y + .75), (X - 3.2, Y)], c0)
    for k, u in enumerate(np.linspace(-1, 1, 8)[:-1]): v_ = u + 2 / 7; q = mix(c0, c1, sm(np.array(u + .2), -.6, .9)) * (.88 + .24 * ((k * 37) % 5) / 5); b.poly([(X + 3.9 * u + .08, Y - 7.3), (X + 3.9 * v_ - .08, Y - 7.3), (X + 3.2 * v_ - .08, Y + .7 * (1 - v_ * v_)), (X + 3.2 * u + .08, Y + .7 * (1 - u * u))], q)
    for yy in (-5.4, -1.7): w_ = mix(3.9, 3.2, (yy + 7.4) / 7.4); b.line([(X + w_ * np.sin(a_), Y + yy + .75 * np.cos(a_)) for a_ in np.linspace(-1.5, 1.5, 15)], .75, V(.055, .05, .055)); b.line([(X + w_ * np.sin(a_), Y + yy - .2 + .75 * np.cos(a_)) for a_ in np.linspace(.3, 1.3, 8)], .2, c1 * 1.5, .9)
    b.oval(X, Y - 7.4, 3.9, .95, V(.02, .018, .02)); b.oval(X, Y - 7.4, 3.9, .95, c1 * 1.1, .28); b.line([(X - 3.7, Y - 7.5), (X - 4.6, Y - 4.6), (X - 2.4, Y - 2.6), (X + .8, Y - 2.4), (X + 3.2, Y - 4.4), (X + 3.8, Y - 7.4)], .3, V(.10, .09, .09)); o = b.onto(o)
    # the crack to the torture chamber: a dark split through the stone with fire behind it
    r = np.random.default_rng(8); path = [(243.6, 126.0), (242.2, 129.6), (242.7, 131.8), (240.6, 134.4), (240.9, 137.0), (238.6, 139.6), (238.9, 143.0), (237.2, 146.2)]; b = Brush()
    b.line(path, .55, V(.02, .012, .012)); 
    for k in range(3): i = r.integers(1, 6); q = path[i]; b.line([q, (q[0] + r.uniform(-4, 4), q[1] + r.uniform(1, 4))], .28, V(.03, .02, .02))
    hole = [(242.6, 132.2), (243.1, 134.0), (241.9, 135.4), (242.1, 137.6), (240.2, 138.9), (238.8, 138.2), (239.3, 136.4), (238.6, 135.0), (240.2, 133.6), (240.9, 132.4)]; big = [(240.8 + (x - 240.8) * 1.28, 135.6 + (y - 135.6) * 1.22) for x, y in hole]
    b.poly(big, V(.035, .018, .012)); b.poly(hole, V(.30, .075, .018)); b.poly([(240.8 + (x - 240.8) * .62 - .2, 136.1 + (y - 135.6) * .60) for x, y in hole], V(.62, .20, .040)); b.poly([(240.8 + (x - 240.8) * .28 - .4, 136.6 + (y - 135.6) * .30) for x, y in hole], V(.88, .42, .11)); o = b.onto(o, Q * .16)
    g = Brush(); g.poly(big, V(1.0, .42, .10), .8); a = np.asarray(g.im.filter(ImageFilter.GaussianBlur(Q * 2.6)), f32)[..., 3:] / 255; return np.clip(o + a * V(.40, .125, .024), 0, 1)

def PLAN_FOR(o, flash):
    global PLAN
    if PLAN is None: PLAN = plan(ORIG, o * vignette()); PLAN = np.maximum(PLAN, .62 * spot(240.8, 135.6, 5.5))          # (the crack keeps its fire: it is something to find)
    return mix(PLAN, 1, .35) if flash else PLAN
def vignette():
    xs = (np.arange(W) + .5) / Q; ys = (np.arange(H) + .5) / Q; return mix(1.0, .16, sm(((xs[None] - 164) / 150) ** 2 + ((ys[:, None] - 116) / 98) ** 2, .32, 1.55))[..., None]
def paint_background(flash=False):
    global rng; rng = np.random.default_rng(1992)                                                                       # the same straw in both pictures
    P, sid, dx, dy, alb, N, cav, wet, A, emit, D, dm = architecture(); amb, tor, mo = light(P, N, A * cav); E = dict(EXPO)
    if flash:                                                                                                          # lightning: the same set, lit for an instant through the window
        amb = amb * 5 * V(.75, .95, 1.25); mo = mo * 14; emit = emit * 30; E['air_moon'] *= 7
    sh, ha = air(P, dx, dy); under = np.exp(-np.maximum(np.where(sid == 0, 0, 9), 0)) * sm(heap(P[..., 0] + .12, P[..., 2] - .15), 0, .2) * (sid == 0)          # shade where the bed meets the floor
    spec = np.maximum((norm(norm(TORCH - P) + norm(-P)) * N).sum(-1), 0) ** 26 * (.05 + .55 * wet) * torch_at(P, N)[0]; specm = np.maximum((norm(V(*MD) + norm(-P)) * N).sum(-1), 0) ** 18 * (.05 + .9 * wet) * .10 * A
    lin = alb * (amb * 2.0 * E['amb'] + tor * E['torch'] + mo * E['moon']) * (1 - .75 * under)[..., None] + emit + spec[..., None] * T_COL * 1.4 + specm[..., None] * MOON_COL
    lin[dm] = door_view(P, dx, dy, dm)[0]
    air_ = np.clip(sh, 0, None)[..., None] * MOON_COL * E['air_moon'] + ha[..., None] * T_COL * E['air_torch']
    o = paintwork(grade(lin)); b = Brush(); al_ = E
    S = straw_strokes(); a = np.concatenate([q[0] for q in S[:1]]); parts = [S[0]] + S[1:]
    for a, m, c, col, wd, (la, lt, lm), z in parts:
        if flash: la = la * 5; lm = lm * 14
        g = grade(col * (la * E['amb'] + lt * E['torch'] + lm * E['moon'])); pa, pm, pc = proj(a), proj(m), proj(c); w = np.maximum(1, np.round(wd * F / z * Q)).astype(int); gi = (g * 255).astype(int); off = Q * .16
        for i in np.argsort(-z):
            p3 = [tuple(pa[i]), tuple(pm[i]), tuple(pc[i])]
            b.d.line([(x + off * .6, y + off) for x, y in p3], fill=(10, 7, 12, 105), width=int(w[i]) + 1); b.d.line(p3, fill=(*gi[i], 255), width=int(w[i]))
    o = b.onto(o); o = ironwork(o); G = PLAN_FOR(o, flash)
    o = np.clip(o * G, 0, 1)
    # the air last: it lies over everything, like a glaze
    lin2 = -np.log(1 - np.clip(o, 0, .985) ** 2.05) / 2.55; o = np.clip(1 - np.exp(-(lin2 + air_) * 2.55), 0, 1) ** (1 / 2.05)
    xs = (np.arange(W) + .5) / Q; ys = (np.arange(H) + .5) / Q; r2 = ((xs[None] - 164) / 150) ** 2 + ((ys[:, None] - 116) / 98) ** 2; o = o * mix(1.0, .16, sm(r2, .32, 1.55))[..., None]          # the farthest shadows
    return np.clip(o, 0, 1), P, sid, dx, dy, dm
def down(a): return a.reshape(H // SS, SS, W // SS, SS, -1).mean((1, 3))
def to_img(a): return Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8))

# ---------------- the original as lighting plan ----------------
def small_gauss(a, s): return blur(a.astype(f32), s)
def plan(orig, painted, s=5.0, gain=1.06, lift=(1.3, 1.5, 2.0)):
    """How much of the painting's light to keep at each place (H, W, 3) so that light, darkness and colour lie where the original picture has them: the ratio of the two pictures, both seen out of focus.
    orig: 320 x 192 RGB 0..255; painted: the finished painting (H, W, 3) 0..1. `lift` = the little that is left to see where the original is black."""
    o = small_gauss(np.asarray(orig, f32) / 255, s) * gain + V(*lift) / 255; p = small_gauss(painted.reshape(H0, Q, W0, Q, 3).mean((1, 3)), s) + 2 / 255; y = (o * V(.3, .59, .11)).sum(-1, keepdims=True) / (p * V(.3, .59, .11)).sum(-1, keepdims=True); c = o / p / y; c[..., 2] = np.minimum(c[..., 2], 1.30); g = np.clip(y * c ** .85, 0, 1.7)
    return np.clip(np.stack([np.asarray(Image.fromarray(g[..., k]).resize((W, H), Image.BICUBIC)) for k in range(3)], -1), 0, 1.7)
def spot(x, y, r): ys, xs = np.mgrid[0:H, 0:W].astype(f32); return np.exp(-((((xs + .5) / Q - x) ** 2 + ((ys + .5) / Q - y) ** 2) / r ** 2) ** 1.5)[..., None]
PLAN = None

# ---------------- moving parts ----------------
BOX = {'sprite_2711': [0, -13, 23, 72], 'sprite_040f': [-7, -21, 30, 46], 'sprite_0418': [-16, -34, 70, 94]}               # where the repainted sprites lie, relative to the original's top left corner (game pixels)

def tongue(gx, gy, x0, y0, w, h, ph, seed):
    """one flame: heat 0..1 for points (gx, gy) in game pixels; base at (x0, y0), `ph` 0..1 through its loop"""
    v = (y0 - gy) / h; o = seed * 1.7; sway = tex(N4, np.full_like(gx, o), v * .55 - ph, 1.0) * .16 + tex(N2, gx / w * .22 + o, v * .8 - ph * 2, 1.0) * .10; u = (gx - x0) / w + sway * np.clip(v, 0, 1) ** 1.1 * 2.1
    vv = np.clip(v, 0, 1); prof = np.sqrt(np.clip(vv * 9, 0, 1)) * (1 - vv) ** .75 * (1.02 - .25 * vv); lick = tex(N2, u * .30 + o * 3, v * .75 - ph * 2, 1.0) * .20 * vv ** .6
    q = np.where(v > 0, prof - np.abs(u) * 1.0 + lick, -(np.sqrt(np.maximum(-v * h / w, 0)) + np.abs(u)) + .22); return np.where(v > 1.25, -1, q) * 1.9
def fire_colour(t):
    """cel fire: four flat colours with soft joins"""
    c = V(.80, .16, .03) * np.ones(t.shape + (3,), f32); c = mix(c, V(.98, .42, .07), sm(t, .13, .22)[..., None]); c = mix(c, V(1.0, .72, .20), sm(t, .42, .52)[..., None]); c = mix(c, V(1.0, .95, .68), sm(t, .80, .92)[..., None]); return c, sm(t, 0, .10)
def grid(x0, y0, w, h): ys, xs = np.mgrid[0:h * Q, 0:w * Q].astype(f32); return x0 + (xs + .5) / Q, y0 + (ys + .5) / Q
def small(rgb, a):
    """shrink a painted frame (colour, alpha) without dark fringes"""
    h, w = a.shape; f = lambda z: z.reshape(h // SS, SS, w // SS, SS, -1).mean((1, 3)); al = f(a); c = f(rgb * a[..., None]) / np.maximum(al, 1e-4); return np.dstack([c, al])

def torch_frames():
    bx, by, bw, bh = BOX['sprite_040f']; x0, y0 = 205 + bx, 99 + by; gx, gy = grid(x0, y0, bw, bh); out = []; o = Image.new('RGBA', (bw * Q, bh * Q), (0, 0, 0, 0)); d = ImageDraw.Draw(o); p = lambda *c: [((x - x0) * Q, (y - y0) * Q) for x, y in c]; c = lambda r, g, b, a=255: (r, g, b, a)
    d.line(p((214.6, 121.5), (217.0, 113.0)), fill=c(20, 14, 18, 120), width=int(2.4 * Q))                              # its shadow on the wall
    d.polygon(p((212.6, 110.8), (215.2, 110.2), (215.5, 119.6), (213.0, 120.6)), fill=c(38, 31, 32)); d.line(p((212.7, 111.0), (213.1, 120.3)), fill=c(120, 84, 56), width=int(.3 * Q))
    d.line(p((213.2, 122.0), (210.0, 107.6)), fill=c(58, 34, 20), width=int(2.3 * Q)); d.line(p((212.6, 121.6), (209.5, 107.6)), fill=c(128, 76, 38), width=int(.6 * Q))
    for a, b in (((208.4, 113.2), (215.0, 112.0)), ((209.4, 118.4), (215.2, 117.2))): d.line(p(a, b), fill=c(34, 29, 32), width=int(1.15 * Q)); d.line(p((a[0], a[1] - .3), (b[0] - 2, b[1] - .2)), fill=c(168, 128, 88), width=int(.28 * Q))
    d.polygon(p((207.2, 107.9), (212.2, 106.9), (212.0, 103.6), (207.4, 104.2)), fill=c(46, 24, 16)); d.line(p((207.4, 106.6), (212.1, 105.6)), fill=c(150, 72, 26), width=int(.4 * Q)); d.line(p((207.4, 105.2), (212.0, 104.4)), fill=c(222, 120, 40), width=int(.4 * Q))
    st = np.asarray(o.filter(ImageFilter.GaussianBlur(.6)), f32) / 255
    for k in range(12):
        t = np.maximum(tongue(gx, gy, 209.7, 106.2, 4.5, 18, k / 12, 1), tongue(gx, gy, 208.7, 106.4, 3.2, 11, k / 12, 2.3)); col, a = fire_colour(t); al = a + st[..., 3] * (1 - a); rgb = (col * a[..., None] + st[..., :3] * (st[..., 3] * (1 - a))[..., None]) / np.maximum(al, 1e-4)[..., None]; out.append(small(rgb, al))
    return np.concatenate(out, 1)

def fire_frames():
    """the bed on fire"""
    bx, by, bw, bh = BOX['sprite_0418']; x0, y0 = 184 + bx, 96 + by; gx, gy = grid(x0, y0, bw, bh); out = []; r = np.random.default_rng(4); L = [(200, 151, 17, 47, 1), (190, 153, 12, 31, 2), (212, 152, 13, 36, 3), (183, 154, 7, 17, 4), (220, 155, 8, 20, 5), (205, 155, 14, 24, 6)]
    sp = [(r.uniform(184, 220), r.uniform(0, 1), r.uniform(.3, .75), r.uniform(-7, 7)) for _ in range(26)]
    ch = .80 * np.exp(-(((gx - 201) / 21) ** 4 + ((gy - 153.5) / 5.5) ** 4)) * (.75 + .25 * np.tanh(tex(N3, gx / 40, gy / 14, 1.0)))
    for k in range(12):
        ph = k / 12; t = np.full_like(gx, -1.0)
        for x, y, w, h, sd in L: t = np.maximum(t, tongue(gx, gy, x, y, w, h, (ph + sd * .31) % 1, sd) - .05 * (sd > 3))
        col, a = fire_colour(t * .92)
        for x, p0, rr, dr in sp: q = (p0 + ph) % 1; sx, sy = x + dr * q + 1.5 * np.sin(q * 9 + x), 140 - 70 * q; b = sm(rr * (1 - q) + .15 - np.sqrt((gx - sx) ** 2 + ((gy - sy) * .7) ** 2), 0, .2); col = mix(col, V(1, .66, .2), (b * (1 - a))[..., None]); a = np.maximum(a, b)
        halo = .34 * np.exp(-(((gx - 201) / 21) ** 2 + ((gy - 138) / 24) ** 2)); em = mix(V(.05, .025, .02), V(.75, .20, .03), sm(tex(N3, gx / 26, gy / 9 + ph * 0, 1.0) + .4 * np.sin(6.28 * ph + gx), 1.1, 1.9)[..., None])
        lay = [(col, a), (em, ch), (np.broadcast_to(V(1.0, .40, .08), col.shape), halo)]; al = np.zeros_like(a); rgb = np.zeros_like(col)
        for c_, a_ in lay: rgb += c_ * (a_ * (1 - al))[..., None]; al = al + a_ * (1 - al)
        edge = np.minimum(np.minimum(gx - x0, x0 + bw - gx), np.minimum(gy - y0, y0 + bh - gy)); al2 = al * sm(edge, 0, 4); out.append(small(rgb / np.maximum(al, 1e-4)[..., None], al2))
    return np.concatenate(out, 1)

# ---------------- the cast, as cel animation ----------------
def up(a, sig, hard=None):
    """enlarge a small map Q times through a gaussian of `sig` original pixels"""
    n = Q; b = np.repeat(np.repeat(a.astype(f32), n, 0), n, 1); return blur(b, sig * Q)
def cel_sheet(path, frames, ramps):
    """Redraw a sheet of the original's figures as cels: each material (warm = skin, hair and leather; blue; grey = linen and mail) becomes a smooth shape, painted in four flat tones that
    follow the original's shading, with a thin line in its own dark colour and the room's light on its edges (torch from the right, moon from the left)."""
    im = np.asarray(Image.open(path).convert('RGBA'), f32); h, wt = im.shape[:2]; fw = wt // frames; out = []
    for k in range(frames):
        g = np.pad(im[:, k * fw:(k + 1) * fw], ((3, 3), (3, 3), (0, 0))); al = g[..., 3] > 0; r, gr, b = g[..., 0], g[..., 1], g[..., 2]; mx = g[..., :3].max(-1); mn = g[..., :3].min(-1); sat = (mx - mn) / np.maximum(mx, 1); dark = al & (mx < 30)
        mats = [al & ~dark & (sat > .33) & (r > b), al & ~dark & (b > r * 1.12), al & ~dark & ~((sat > .33) & (r > b)) & ~(b > r * 1.12)]
        lab = np.where(mats[0], 1, np.where(mats[1], 2, np.where(mats[2], 3, 0)))
        for _ in range(8):                                                                                             # black pixels are the deepest shade of whatever they touch
            for sy, sx in ((0, 1), (0, -1), (1, 0), (-1, 0)): q = np.roll(np.roll(lab, sy, 0), sx, 1); lab = np.where((lab == 0) & al, q, lab)
        L = mx / 255; A = up(al, .52); ins = sm(A, .44, .56); w = np.stack([up(lab == m, .50) for m in (1, 2, 3)]); who = w.argmax(0); srt = np.sort(w, 0); seam = srt[2] - srt[1]
        col = np.zeros(A.shape + (3,), f32); wd = up(al, .42) + 1e-3; tone = up(L * al, .42) / wd
        for m in range(3):
            rmp, cuts = ramps[m]; c = np.ones_like(col) * V(*rmp[0])
            for j, q in enumerate(cuts): c = mix(c, V(*rmp[j + 1]), sm(tone, q - .022, q + .022)[..., None])
            col = np.where((who == m)[..., None], c, col)
        line = np.maximum(1 - sm(A, .52, .78), .75 * (1 - sm(seam, .03, .20)) * (srt[1] > .12)); col = col * (1 - .62 * line)[..., None]
        S_ = blur(A, 1.1 * Q); nx = (np.roll(S_, -2, 1) - np.roll(S_, 2, 1)) * Q; lit = sm(-nx, .55, 1.5) * sm(A, .55, .8); cool = sm(nx, .55, 1.5) * sm(A, .55, .8)
        col = col * (1 + .55 * lit[..., None] * V(1.25, .75, .30)) + .05 * lit[..., None] * V(1, .5, .15) + .035 * cool[..., None] * V(.5, .75, 1.1)
        c = (slice(3 * Q, -3 * Q),) * 2; out.append(small(np.clip(col, 0, 1)[c], ins[c]))
    return np.concatenate(out, 1)
SKIN = [(.20, .095, .075), (.40, .215, .135), (.61, .375, .25), (.79, .545, .39), (.91, .70, .53)]
CAST = {
    'sprite_03e8': (36, [(SKIN, (.33, .50, .67, .82)), ([(.045, .050, .10), (.115, .135, .235), (.190, .225, .36), (.27, .315, .46)], (.19, .35, .44)), ([(.15, .14, .13), (.38, .36, .32), (.60, .575, .51), (.755, .725, .645)], (.25, .44, .64))]),
    'sprite_03ea': (40, [([(.13, .075, .065), (.29, .175, .115), (.455, .295, .185), (.60, .42, .275), (.72, .54, .38)], (.33, .50, .67, .82)), ([(.06, .05, .09), (.17, .15, .22), (.32, .29, .38), (.46, .43, .52)], (.20, .38, .55)), ([(.085, .070, .085), (.24, .21, .23), (.42, .385, .40), (.62, .58, .58)], (.22, .42, .66))]),
}

def grille():
    """the view into the cell from the room next door: a stone grille close to the eye, all in shadow but for the light from the cell on its edges. The four openings are the original's."""
    ys, xs = np.mgrid[0:H, 0:W].astype(f32); x, y = (xs + .5) / Q, (ys + .5) / Q; wx = x + .55 * tex(N1, x, y, 46) + .22 * tex(N2, x, y, 13); wy = y + .55 * tex(N2, x, y, 46) + .2 * tex(N1, x, y, 13); d = np.full((H, W), -1e3, f32)
    for x0 in (85, 126, 167, 208): d = np.maximum(d, rbox(wx, wy, x0, x0 + 25, 90, 177, 3.2))                          # positive inside an opening
    out = -d; gx = np.gradient(blur(d, 5), axis=1) * Q; gy = np.gradient(blur(d, 5), axis=0) * Q; warmth = sm(x, 90, 225)
    rough = 1 + .30 * tex(N3, x, y, 60) + .22 * tex(N1, x, y, 24); face = np.exp(-np.maximum(out, 0) / 9.0); edge = np.exp(-np.maximum(out, 0) / 2.3)
    side = np.clip(.45 + .55 * gx * (x < 212) - .15 * gy, .12, 1)                                                      # edges that look towards the torch, low on the right, catch it
    lit = mix(V(.10, .16, .24), V(.78, .47, .20), warmth[..., None]) * (edge * side * .78 * rough)[..., None]; body = V(.050, .046, .060) * (face * rough)[..., None] + V(.007, .007, .013)
    o = kuwahara(np.clip(lit + body, 0, 1), 4); return np.dstack([down(o), down(sm(out, -.10, .10)[..., None])])
def png(path, a): Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(path, optimize=True); print(path, a.shape[1], 'x', a.shape[0], flush=True)

def main():
    global ORIG
    web = sys.argv[1]; ORIG = Image.open(os.path.join(web, 'assets', 'room1', 'bg.png')).convert('RGB'); dst = os.path.join(web, 'handdrawn', 'room1'); src = os.path.join(web, 'assets', 'room1'); os.makedirs(dst, exist_ok=True)
    jobs = [lambda: png(f'{dst}/sprite_040f.png', torch_frames()), lambda: png(f'{dst}/sprite_0418.png', fire_frames())] + [lambda n=n, f=f, c=c: png(f'{dst}/{n}.png', cel_sheet(f'{src}/sprites/{n[7:]}.png', f, c)) for n, (f, c) in CAST.items()]
    ps = [multiprocessing.get_context('fork').Process(target=j) for j in jobs]; [p.start() for p in ps]          # these do not depend on the room
    o, P, sid, dx, dy, dm = paint_background(); bg = down(o); png(f'{dst}/bg.png', bg)
    ps.append(multiprocessing.get_context('fork').Process(target=lambda: png(f'{dst}/flash.png', np.clip(down(paint_background(flash=True)[0]) - bg, 0, 1)))); ps[-1].start()          # lightning: the difference between the lit cell and this one
    # the wall in front of the doorway: the piece the characters walk behind
    ys, xs = np.mgrid[0:H, 0:W].astype(f32); gx, gy = (xs + .5) / Q, (ys + .5) / Q; near = (sid == 2) & ~dm & (P[..., 2] < DZC) & (gx > 51) & (gx < 91) & (gy > 94) & (gy < 166.5); al = down(near.astype(f32)[..., None]); png(f'{dst}/fg.png', np.dstack([bg * (al > 0), al]))
    gr = grille(); gr[..., :3] *= .62; png(f'{dst}/layer2.png', gr)
    # the door, four positions from open to shut
    bx, by, bw, bh = BOX['sprite_2711']; X0, Y0 = 81 + bx, 110 + by; fr = []
    for th in (1.571, .235, .13, 0.0):                                                   # (past 23 degrees it swings out of sight behind the wall)
        if th > 1.5: c = np.zeros((bh * K, bw * K, 4), f32)
        else:
            c_, leaf = door_view(P, dx, dy, dm, th); full = o.copy(); a = np.zeros((H, W), f32); g = grade(c_); r2 = ((gx[dm] - 164) / 150) ** 2 + ((gy[dm] - 116) / 98) ** 2; full[dm] = .40 * g * V(1.0, .97, .95) * mix(1.0, .16, sm(r2, .32, 1.55))[..., None]; a[dm] = leaf
            cut = (slice(Y0 * Q, (Y0 + bh) * Q), slice(X0 * Q, (X0 + bw) * Q)); w = kuwahara(full[cut], 2); c = small(w, a[cut])
        fr.append(c)
    png(f'{dst}/sprite_2711.png', np.concatenate(fr, 1))
    # light that the engine adds: the torch's flicker, and lightning through the window
    N = np.zeros_like(P); nm = {0: (0, 1, 0), 1: (0, 0, -1), 2: (1, 0, 0), 3: (-1, 0, 0)}
    for k, v in nm.items(): N[sid == k] = V(*v)
    m = sid == 4; q = P[m]; N[m] = norm(np.stack([-q[:, 0], VY - q[:, 1], np.zeros(len(q))], -1)); tl, d = torch_at(P, N, .3); g = 1 - np.exp(-tl * np.exp(-d / 3.2) * 3.0); g = g * (.35 + .9 * (o * V(.3, .59, .11)).sum(-1)); g[dm] *= .3
    halo = .30 * np.exp(-((gx - 209.5) ** 2 + (gy - 100) ** 2) / 260) + .16 * np.exp(-((gx - 209.5) ** 2 + (gy - 100) ** 2) / 1800); png(f'{dst}/glow.png', down((np.clip(g * .34 + halo, 0, 1) * .60)[..., None] * V(1.0, .55, .20) * np.clip(PLAN.mean(-1, keepdims=True) * 1.6 + halo[..., None], 0, 1)))
    mf = f'{dst}/manifest.json'; man = json.load(open(mf)) if os.path.exists(mf) else {'files': {}}; man.update(scale=K, boxes=BOX, glow='glow.png', flash='flash.png', shadows=True)
    for k in ('bg', 'fg', 'layer2', 'sprite_2711', 'sprite_040f', 'sprite_0418', *CAST): man['files'][k] = k + '.png'
    json.dump(man, open(mf, 'w'), indent=1)
    for p in ps:
        p.join()
        if p.exitcode: sys.exit('a piece failed')
if __name__ == '__main__': main()
