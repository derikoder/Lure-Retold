#!/usr/bin/env python3
"""Usage: paint_gate.py <web_dir> [--keep file.npy] [--small | --room]    Paints Room 48 (the gate room) for the hand-drawn set: the room as a stage set (paint_stage.py), and its machinery (winch, chains, lever)
and torch flame. Notes: notes/art_direction_rooms.md."""
import sys
from paint_stage import *
from paint_sewer import Yard, Breach, finish_plain, calm
from paint_cellar import RED, IRON, KEEP, ramp, win, lay, under, timber

FLAME = (-3, -7, 22, 20)
HANG = dict(sprite_043b=(-12, 0, 28, 135), sprite_043c=(-13, 0, 30, 155))                    # room for the bend through the stone
class Gate(Yard): light = Stage.light
STONE = ((0, (.012, .008, .003)), (.16, (.140, .080, .012)), (.36, (.300, .205, .090)), (.56, (.430, .325, .205)), (.78, (.570, .455, .325)), (1, (.680, .610, .480)))
EARTH = ((0, (.010, .000, .000)), (.14, (.085, .016, .007)), (.32, (.205, .045, .016)), (.48, (.345, .118, .035)), (.62, (.445, .188, .060)), (.78, (.530, .275, .140)), (1, (.655, .400, .220)))
OAK = ((0, (.014, .003, .001)), (.18, (.140, .016, .006)), (.38, (.300, .080, .020)), (.58, (.450, .200, .070)), (.78, (.590, .330, .130)), (1, (.860, .620, .270)))
OCHRE = ((0, (.012, .007, .000)), (.25, (.150, .090, .004)), (.48, (.310, .200, .030)), (.70, (.520, .330, .150)), (1, (.740, .560, .340)))
lum_ = lambda a: (a * V(.3, .59, .11)).sum(-1)

def beam(o, a, b, w0, w1, R, seed, lum=1.0, lit=1, rough=.28):
    """a hewn timber lying any way between two points: long grain, splits, one side in the light"""
    a, b = V(*a), V(*b); l = float(np.hypot(*(b - a))); e = (b - a) / l; m = max(w0, w1); c, x, y = win(min(a[0], b[0]) - m, min(a[1], b[1]) - m, max(a[0], b[0]) + m, max(a[1], b[1]) + m); t = (x - a[0]) * e[0] + (y - a[1]) * e[1]; n = (y - a[1]) * e[0] - (x - a[0]) * e[1]; w = mix(w0, w1, np.clip(t / l, 0, 1)) / 2 * (1 + .05 * tex(N1, t / 22 + seed, 0 * t, 1.3)) ; n = n + rough * tex(N2, t / 22 + seed * .7, 0 * t + .3, 1.6); q = n / w
    g = tex(N3, n / 6 + seed * .3, t / 150, 1.0); g1 = tex(N1, n / 8 + seed * .3, t / 80, 1.0); split = np.exp(-(tex(N2, n / 9 + seed, t / 110, 1.0) / .07) ** 2); L = (.40 + .42 * sm(lit * q, .05, .75) - .22 * sm(-lit * q, .1, .9)) * (1 + .17 * g + .16 * g1) - .13 * split; lay(o, c, ramp(L * lum, R) * (.35 + .65 * sm((1 - np.abs(q)) * w, 0, .30))[..., None], sm((1 - np.abs(q)) * w, -.06, .10) * sm(np.minimum(t, l - t), -.08, .12))
def slate(o, pts, lum, seed, dark):
    """a stone showing through the trodden earth: pale where it is lit, a hollow of shadow on its far side"""
    p = V(*[c for q in pts for c in q]).reshape(-1, 2); b = Brush(); b.poly([(x + dark[0], y + dark[1]) for x, y in pts], V(.035, .010, .004)); o[:] = b.onto(o, 5); c, x, y = win(p[:, 0].min() - 1, p[:, 1].min() - 1, p[:, 0].max() + 1, p[:, 1].max() + 1); mid = p.mean(0); d = np.full(x.shape, 9., f32); wx, wy = x + .5 * tex(N1, x / 22 + seed, y / 22, .7), y + .35 * tex(N2, x / 22 + seed, y / 22, .7)
    for q0, q1 in zip(p, np.roll(p, -1, 0)): v = q1 - q0; n = V(-v[1], v[0]) / (np.hypot(*v) + 1e-6); n = n if n @ (mid - q0) > 0 else -n; d = np.minimum(d, (wx - q0[0]) * n[0] + (wy - q0[1]) * n[1])
    g = tex(N3, x / 22, y / 14, 1.1); g1 = tex(N1, x / 22, y / 14, 1.0); u = (x - p[:, 0].min()) / np.ptp(p[:, 0]); L = (.86 - .42 * u) * (1 + .20 * g + .16 * g1) * (.45 + .55 * sm(d, 0, 1.1)); lay(o, c, pc.kuwahara(ramp(L * lum, STONE) * V(.96, 1.02, 1.05), 2), sm(d, -.1, .3))

def stonework(s, rgb, F_):
    def ground(P):
        x, z = P[:, 0], P[:, 2]; e = .012; h = lambda x, z: .050 * tex(N1, x, z, 1.9) + .030 * tex(N2, x * .9 + z * .5, z * .22 - x * .1, 1.0) + .012 * tex(N2, x, z, .6) + .006 * tex(N3, x, z, .9); h0 = h(x, z); N = norm(st(-(h(x + e, z) - h0) / e, 1 + 0 * x, -(h(x, z + e) - h0) / e)); F_.append(h0); return V(.40, .30, .22) * (1 + .15 * tex(N1, x, z, 1.2) + .15 * tex(N3, x, z, .7))[:, None] * s.light(P, N.astype(f32), np.ones(len(x), f32))
    s.build(ground, lambda P: np.zeros((len(P), 3), f32)); print('built', flush=True); fm = s.sid == 0; g_ = grade(s.lin) * np.where(fm, 1, s.relief())[..., None]; y = lum_(g_)
    x, z = s.P[fm][:, 0], s.P[fm][:, 2]; rut = np.sin(3.0 * tex(N1, x * .5 + z * .35, z * .16 - x * .12, 1.6) + 7 * (x * .35 + z * .5)); yf = y[fm] * (1 + .16 * rut + .16 * tex(N3, x, z, .8) + .18 * tex(N1, x * 1.2 + z * .6, z * .3 - x * .1, .9)); y = y / (1 + .35 * y); o = ramp(y * 1.75, STONE) ; o[fm] = ramp(yf * 1.85, EARTH); o[~fm] = mix(o[~fm], g_[~fm], .16); o[s.open] *= .30
    o = paintwork(o); o = np.clip(o * (1 + .08 * tex(N3, GX / 22 + GY / 60, GY / 22, 1.6) + .05 * tex(N3, GX / 22, GY / 22, .7))[..., None], 0, 1); o = np.clip(o + .55 * (o - blur(o, 2.6)) + .35 * (o - blur(o, 14)), 0, 1).astype(f32); print('painted', flush=True); return o
def earth(o, rgb):
    """the trodden earth: the original's own light, smoothed, with long curving ruts and fine grit; its colour follows from how light it is (dark red to terracotta)"""
    y = lum_(rgb.astype(f32) / 255); f = np.asarray(Image.fromarray((y * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(2.6)).resize((W, H), Image.BICUBIC), f32) / 255
    d = 60 / np.maximum(GY - 45, 20); X, Z = (GX - 150) * d / 22, d * 5; bend = .55 * tex(N1, X * .35, Z * .35, 1.2); v = Z * 1.5 + X * .42 + bend; u = X - Z * .5
    rut = tex(N1, u * .05, v * .8, 1.0); fine = tex(N3, u * .035, v * 1.1, 1.0); w_ = v * 1.15 + .35 * tex(N2, u * .12, v * .3, 1.0); crease = np.exp(-((w_ - np.round(w_)) / .055) ** 2) * sm(tex(N1, u * .16 + 3, np.round(w_) * .37, 1.0), .0, .9); grit = tex(N3, X, Z * 1.4, .8); clod = tex(N2, X * .7, Z * 1.2, 1.1)
    L = f * (1 + .26 * rut + .24 * fine + .14 * grit + .04 * clod - .62 * crease + .42 * np.roll(crease, 7, 0)) + .008; ys = np.array([lum_(V(*c)) for _, c in EARTH]); pos = np.interp(L, ys, [t for t, _ in EARTH]); c = pc.kuwahara(ramp(pos, EARTH).astype(f32), 1)
    left, right = 121 + (82 - GX) * 25 / 42, 121 + (GX - 212) * 41 / 73; e0 = np.maximum(np.maximum(left, right), 121); c = c * (.30 + .70 * sm(GY - e0, 0, 9))[..., None]; edge = e0 + .5 * tex(N1, GX / 22, GY / 22, 1.0); return (mix(o, c, sm(GY - edge, -.3, .9)[..., None]) * (1 - .85 * np.exp(-((GY - e0) / 1.3) ** 2))[..., None]).astype(f32)
MORTAR = (.085, .056, .024)
def walls(o):
    """three planes measured on the original: the left wall runs to (203, 17), the right one to (85, 38), the back wall is flat"""
    from wall_kit import rows, wall, bed, to, more
    LV, RV = (203, 17), (85, 38); full = [(-2, -2), (322, -2), (322, 194), (-2, 194)]; bed(o, full, MORTAR); m = lambda k, a=212, b=322: more(a, b, 14, 18, k)
    wall(o, rows((-5, 7, 19, 31.5, 44, 56.5, 69, 81.7, 94.5, 107, 122), [(82, 92, 109, 126, 142, 159, 176, 192, 212), (82, 100, 117, 134, 151, 168, 184, 200, 212), (82, 92, 109, 126, 142, 159, 176, 192, 208, 212), (82, 101.5, 118, 134, 151.5, 168, 184.5, 200, 212), (82, 94, 110, 125.6, 140.8, 157.5, 175, 191, 207, 212), (82, 100, 114, 132, 149, 167, 183, 199, 212), (82, 95, 107, 123, 142, 160, 175.5, 190, 206, 212), (82, 99, 116, 132, 138.4, 149, 164.7, 180, 196, 212), (82, 92, 107, 124, 140, 158.5, 171, 187, 203, 212), (82, 88, 104, 120, 136, 152, 168, 184, 200, 212)]), STONE, 481, MORTAR)
    wall(o, rows((-8, 10, 28, 47, 66.5, 86, 104.5, 124, 146, 168, 190), [(-10, 8, 24, 38, 50, 61, 72, 82), (-2, 15, 31, 44, 56, 67, 76, 82), (0, 15, 28, 40.5, 49.3, 58.5, 66.4, 74.5, 82), (-6, 8, 22, 33.4, 44.2, 54.4, 63.4, 71.2, 78, 82), (-8, 6, 20, 29, 39.6, 49.6, 58.6, 67.8, 74.6, 82), (-6, 7, 21, 33.6, 44.2, 52.4, 68, 75.4, 82), (2, 15, 27, 40.6, 49.2, 52.4, 68, 72.6, 82), (-6, 8, 22, 33, 44.2, 52.6, 67.8, 76, 82), (0, 14, 28, 44.6, 56, 68, 73, 82), (-6, 8, 22, 36, 50)], LV, 40), STONE, 482, MORTAR)
    wall(o, rows((-1, 13, 27, 41, 55, 69, 83.5, 97.5, 112, 127, 143, 160, 178), [(212, 227, 244, 262, 280, 298, 316, 332), (212, 219, 235, 252, 268, 286, 304, 322), (212, 226, 243, 260, 276, 294, 312, 330), (212, 220, 236, 254, 270, 287, 305, 324), (212, 228, 252, 268, 283, 299, 318, 334), (212, 224, 234.6, 249.5, 261.5, 277, 292, 308, 324), (212, 216, 229, 241.7, 254.5, 273, 288, 304, 322), (212, 223.5, 235.5, 251, 268, 285.5, 302, 321), (212, 219.5, 229, 240.5, 254.5, 268, 284, 301, 320), (212, 222, 237.4, 244.6, 257, 272, 285, 303, 322), (236, 250, 268, 285, 304, 323), (270, 288, 308, 326)], RV, 240), STONE, 483, MORTAR)
    c = slice(None); o *= (1 - .55 * np.exp(-((GX - 82) / 1.6) ** 2) - .55 * np.exp(-((GX - 212) / 1.8) ** 2))[..., None]; return o.astype(f32)
def doorway(o):
    """the way out: a square opening in the left-hand wall seen from the side. The near edge stands straight and hides the passage; on the far side the thickness of the wall shows, stone by stone, going back into the dark"""
    x0, x1, xb = 52.0, 67.6, 57.4; foot = lambda x: 121 + (82 - x) * 25 / 42; c, x, y = win(46, 70, 74, 146); wob = .35 * tex(N1, y / 9, 0 * y + .2, .8) + .12 * tex(N3, y / 22, 0 * y, 1.0)
    ins = sm(x - x0 - wob, -.1, .2) * sm(x1 + wob - x, -.1, .2) * sm(foot(x) - y, -.1, .3) * sm(y - 77, 0, .3); near = np.exp(-(np.maximum(x0 + wob - x, 0) / .7) ** 2) * (x < x0 + wob) * (y > 82) * (y < foot(x)); o[c] *= (1 + .30 * near)[..., None]; lay(o, c, np.broadcast_to(V(.012, .008, .005), x.shape + (3,)), ins)
    base = 129.6 - (x1 - x) * .28; fl = sm(y - base, 0, .5) * sm(y - (foot(x) - 13), 0, 13) * (.35 + .65 * sm(x, 53, 66)); lay(o, c, ramp(.30 * fl * (1 + .3 * tex(N3, x / 22, y / 12, 1.0)), EARTH), ins * sm(y - base, -.1, .4))
    rows = (80.6, 89.6, 101.2, 114.4, 129.6)
    for k, (a, b) in enumerate(zip(rows, rows[1:])):
        m = (62.4, 60.4, 63.0, 61.0)[k]
        for n, (l, h) in enumerate(((m, x1 + .2), (xb, m))):
            up = (x1 - x) * .26; u, v = x + .4 * tex(N1, x / 14 + k, y / 14, .9), y + up + .4 * tex(N2, x / 14 + k, y / 14 + n, .9); d = np.minimum(np.minimum(u - l, h - u), np.minimum(v - a, b - v)) - .42; g = 1 + .20 * tex(N3, x / 22, y / 22, 1.1) + .17 * tex(N1, x / 22 + k, y / 22, .8); lit = sm(x, 55.5, 67.5) * (.55 + .45 * sm(y, 80, 92)); lay(o, c, pc.kuwahara(ramp((.10 + .40 * lit + .10 * np.exp(-((v - a - 1.2) / 1.0) ** 2) * lit) * g * (.45 + .55 * sm(d, 0, 1.2)), STONE).astype(f32), 2), sm(d, -.1, .3) * ins)
    under(o, [(52, 82), (68, 78), (68, 84), (52, 88)], .75, 1.2)
def room(web):
    from paint_rooms import original
    rgb = original(web, 48)[1]; s = Gate(150, 45, 2.6, 121, -40, (82, (40, 146)), (212, (285, 162)), [(44, 98, 3.2, 5.0), (150, 70, 3.0, 4.0)], 480, (.34, .46, .40, .78)); F_ = []
    o = walls(np.zeros((H, W, 3), f32))
    o = earth(o, rgb)
    doorway(o)
    beam(o, (49.6, 81.4), (70.4, 75.0), 6.8, 6.2, OCHRE, 3, 1.0, -1, .14)                                                        # the lintel over the way out
    # stones in the earthen floor
    for j, (p, dk, l) in enumerate((([(90, 138), (92.6, 131.4), (97, 131.8), (95.4, 138)], (3, -.4), .8), ([(127, 139.4), (133, 136.2), (143, 136.6), (147, 139.6)], (3.4, .2), .9), ([(176.4, 138), (184, 137.8), (193, 141.6), (183, 141.4)], (2, 0), .7), ([(97, 164), (102.4, 156), (106, 151), (109, 151.6), (106, 164)], (4.4, 0), 1.0), ([(116, 161.4), (121, 158.6), (125.6, 159), (124, 162)], (2.2, .2), .75), ([(150.4, 161.8), (157, 158.4), (167, 158.4), (171, 160.6), (164, 162)], (4, .2), .95), ([(123, 172), (131, 168.8), (140, 167), (150.6, 167.4), (148, 171.6), (136, 172.6)], (4, 0), .95), ([(72, 171), (77, 167.4), (84, 169), (91, 174), (84, 175.8), (76, 174)], (3, -2), .6), ([(178, 174.6), (184, 172.8), (190.4, 174), (187, 175.4)], (1.4, .5), .7), ([(202.6, 167.6), (206, 168), (222.6, 175), (219, 177), (212, 174.4)], (1, 1), .8), ([(227.4, 156), (233.6, 156), (243, 164), (245.4, 169.4), (236, 163)], (1.6, 1), .8), ([(117.4, 180), (121, 177.6), (126, 178.4), (126.6, 181.4), (120, 181.8)], (2.6, .3), .8), ([(113, 127.8), (118, 126.4), (126, 126.6), (124, 128.4)], (2.4, 0), .6))): slate(o, p, l, 60 + j, dk)
    # the rack of spears: two rails behind the posts, the spears before them, then the posts, and the middle rail over everything
    under(o, [(94, 117), (138, 117), (142, 123), (92, 123)], .7, 1.2); rail = lambda y0, y1, l, sd, dx=0: beam(o, (96, (y0 + y1) / 2), (138 - dx, (y0 + y1) / 2), y1 - y0, y1 - y0, OAK, sd, l, -1, .10)
    rail(78.8, 82.8, 1.12, 11); rail(110, 114, 1.12, 12); b = Brush()
    for j, x in enumerate((107.5, 111.5, 115.5, 119.5, 124.5)):
        y0 = (67.4, 68.4, 66.4, 68.2, 66.8)[j]; b.line([(x + .55, y0 + 5), (x + .55, 117)], 1.1, V(.03, .012, .004)); b.line([(x, y0 + 5), (x, 117)], 1.05, V(.42, .235, .125)); b.line([(x - .2, y0 + 5), (x - .2, 117)], .40, V(.80, .60, .40)); b.poly([(x, y0), (x + .95, y0 + 2.6), (x + .45, y0 + 5.6), (x - .45, y0 + 5.6), (x - .95, y0 + 2.6)], V(.22, .165, .11)); b.poly([(x, y0), (x, y0 + 5.6), (x - .45, y0 + 5.6), (x - .95, y0 + 2.6)], V(.66, .53, .39)); b.line([(x - .6, y0 + 5.7), (x + .6, y0 + 5.7)], .5, V(.36, .25, .15))
    o = b.onto(o).astype(f32)
    timber(o, (100, 104.4), (100, 104.4), 70, 118, OCHRE, 13, -1, 90, 1.05, .10); timber(o, (130, 134.4), (130, 134.4), 70, 119.4, RED, 14, -1, 90, .95, .10); rail(117, 120.6, .74, 15); under(o, [(97, 89.4), (137, 89.4), (137, 91.4), (97, 91.4)], .6, .4); rail(85.8, 90, 1.16, 16); b = Brush()
    for x in (102.2, 132.2): b.oval(x + .2, 88.2, .65, .65, V(.05, .02, .01)); b.oval(x, 87.9, .5, .5, V(.55, .46, .36))
    o = b.onto(o).astype(f32)
    # the pole leaning in the corner
    under(o, [(168, 116), (208, 43), (213, 45), (174, 117)], .55, 1.4); beam(o, (204.8, 41), (164.4, 115), 3.4, 1.5, RED, 17, .62, 1, .10); beam(o, (199.6, 50.6), (166.4, 111.4), 4.8, 2.4, OCHRE, 18, 1.02, 1, .12)
    # the lantern in its niche on the right-hand wall
    c, x, y = win(226, 26, 254, 70); o[c] *= (1 - .85 * np.exp(-(np.maximum(np.abs(x - 240) - 7.5, 0) / 1.8) ** 2 - (np.maximum(np.abs(y - 48) - 17, 0) / 2.0) ** 2))[..., None]; g = 1 + .16 * tex(N3, x / 22, y / 22, 1.2) + .13 * tex(N1, x / 22, y / 22, .8); hw = np.interp(y, (30, 33, 38, 43.4), (.4, 2.5, 4.9, 6.3)); q = (x - 240.2) / hw; lay(o, c, ramp((.80 - .28 * q ** 2 - .10 * q) * g, STONE), sm((1 - np.abs(q)) * hw, 0, .3) * sm(y, 29.8, 30.4) * sm(43.6 - y, 0, .3)); lay(o, c, ramp((.62 - .5 * (y - 45)) * g, STONE), sm(9.6 - np.abs(x - 239.8), 0, .4) * sm(y, 44.2, 44.5) * sm(46.0 - y, 0, .3))
    for x0, x1 in ((234.4, 239.6), (241.2, 246.8)): q = (x - x0) / (x1 - x0) * 2 - 1; lay(o, c, ramp((.74 - .34 * np.abs(q) ** 2.2 + .10 * np.cos(y * .5)) * g, STONE) * V(1.06, 1.0, .90), sm((1 - np.abs(q)) * 2.6, 0, .3) * sm(y, 46.4, 46.8) * sm(58.4 - y, 0, .4))
    hw = np.interp(y, (59, 62, 65.4), (5.2, 6.4, 5.0)); q = (x - 240.6) / hw; lay(o, c, ramp((.60 - .26 * q ** 2 - .05 * (y - 60)) * g, STONE), sm((1 - np.abs(q)) * hw, 0, .3) * sm(y, 58.9, 59.3) * sm(65.6 - y, 0, .4)); b = Brush(); [b.line([(xx, 46.4), (xx, 58.6)], .5, V(.05, .032, .015)) for xx in (234.2, 247.0)]; b.line([(240.4, 46.4), (240.4, 58.6)], .8, V(.055, .035, .016)); b.line([(230.4, 46.3), (249.4, 46.3)], .35, V(.03, .018, .006)); b.line([(230.6, 44.6), (249, 44.6)], .3, V(.70, .60, .46)); o = b.onto(o).astype(f32)
    # the two stones in the wall that carry the rods the chains are led round
    for ex, ey, rx, ry, hx, hy, l, sd in ((224.4, 121.6, 6.6, 6.2, 224.8, 122.4, .80, 91), (256.4, 141.4, 6.8, 8.2, 257.2, 142.2, 1.05, 92)):
        under(o, [(ex + rx * 1.12 * np.cos(z) + .8, ey + ry * 1.12 * np.sin(z) + 1) for z in np.linspace(0, 6.283, 24)], .85, 1.0); c, x, y = win(ex - 9, ey - 10, ex + 9, ey + 10); u, v = (x - ex) / rx, (y - ey) / ry; q = np.sqrt(u * u + v * v) * (1 + .09 * tex(N1, x / 22 + sd, y / 22, .9)); g = 1 + .17 * tex(N3, x / 22, y / 22, 1.1) + .15 * tex(N1, x / 22, y / 22, .8)
        L = (.60 - .30 * u - .20 * v - .18 * q ** 3 ) * g * l; lay(o, c, ramp(L, STONE), sm(1 - q, 0, .06)); t_ = (x - hx) * .88 + (y - hy - 2.2) * .475; n_ = (y - hy - 2.2) * .88 - (x - hx) * .475; o[c] *= (1 - .62 * np.exp(-(n_ / 1.7) ** 2) * sm(8 - np.abs(t_), 0, 2))[..., None]
    # roof timbers: the far frame first, then the near one
    beam(o, (66, 20.4), (201, 20.4), 3.4, 3.4, OAK, 21, 0.85, 1, .12); beam(o, (89.4, 20.6), (67.4, 42.6), 2.6, 3.2, OAK, 22, 0.87, -1, .12); beam(o, (199.6, 20.4), (223, 42.6), 2.8, 3.2, OAK, 23, 0.85, 1, .12); under(o, [(33, 14), (276, 14), (276, 17), (33, 17)], .6, .8)
    beam(o, (33, 10.6), (276, 11.2), 7.4, 7.0, OAK, 24, 0.92, 1, .18); beam(o, (67.4, 6.6), (24.6, 51.4), 5.6, 6.4, OAK, 25, 0.99, -1, .18); beam(o, (239.4, 5.0), (281, 49), 5.4, 6.2, OAK, 26, 0.94, 1, .18)
    # the torch's holder
    b = Brush(); b.poly([(38.6, 104), (43.4, 104), (42.6, 108), (39.4, 108)], V(.10, .075, .055)); b.line([(41, 101), (41, 117.5)], 2.1, V(.26, .10, .045)); b.line([(40.5, 101), (40.6, 117)], .6, V(.72, .42, .22)); b.line([(38.4, 104.2), (43.6, 104.2)], .8, V(.46, .37, .27)); b.line([(39.2, 108), (42.8, 108)], .6, V(.30, .23, .16)); o = shadow(o, lambda z: z.line([(42, 104), (42.6, 118)], 2.2, V(0, 0, 0)), .6, .8, .6, .6); o = b.onto(o).astype(f32)
    # the bench: a slatted top on stout legs, in front of the wall
    under(o, [(24, 160), (74, 150), (78, 168), (60, 180), (26, 180)], .72, 2.0); timber(o, (67.6, 71.2), (67.6, 71), 149, 163, OCHRE, 33, 1, None, .62, .12)
    for x0, x1 in ((31.2, 35.4), (52.2, 56.8)): timber(o, (x0, x1), (x0 + .2, x1 - .2), 160, 177.6, OCHRE, int(x0), 1, None, .98, .14)
    under(o, [(28, 160.6), (62, 160.6), (62, 164), (28, 164)], .7, .6)
    b = Brush(); b.poly([(60.4, 155.4), (71.4, 141), (71.6, 150.4), (60.6, 160.8)], V(.150, .092, .012)); b.line([(60.9, 156.2), (71.3, 142.4)], .5, V(.36, .235, .07)); b.line([(60.8, 160.2), (71.3, 150.0)], .5, V(.03, .018, .004)); o = b.onto(o).astype(f32)
    for k in range(6): x0 = 26.2 + 5.9 * k; xt = 43.4 + 4.85 * k; y1 = 156.4; b = Brush(); b.poly([(x0, y1), (xt, 141), (xt + 3.9, 141), (x0 + 4.9, y1)], V(1, 1, 1)); m = np.asarray(b.im, f32)[..., 3] / 255; c, x, y = win(x0 - 1, 140, xt + 6, 162); t = np.clip((y - 141) / (y1 - 141), 0, 1); q = (x - mix(xt, x0, t)) / mix(3.9, 4.9, t); g = tex(N3, q * .8 + k * .37, t * .10, 1.0); L = (.80 - .36 * sm(q, .35, .95) - .10 * k / 5) * (1 + .20 * g) * (.25 + .75 * sm(np.minimum(q, 1 - q), 0, .10)); lay(o, c, ramp(L, OCHRE), m[c]); q2 = (x - x0) / 4.9; L = (.55 + .10 * np.sin(k * 3.)) * (1 + .22 * tex(N3, q2 * .5 + k, y / 20, 1.0)) * (.3 + .7 * sm(np.minimum(q2, 1 - q2), 0, .1)); lay(o, c, ramp(L, OCHRE), sm(np.minimum(q2, 1 - q2) * 4.9, -.05, .1) * sm(y, y1 - .05, y1 + .1) * sm(160.8 - y, 0, .2))
    # where the machinery stands
    for p in ([(164, 127), (177, 127), (182, 132), (166, 132)], [(184, 159), (216, 159), (222, 165), (186, 165)], [(145, 160.6), (159, 160.6), (163, 165), (147, 165)]): under(o, p, .8, 1.2)
    G = lum_(pc.plan(rgb, o))[..., None]; mid = np.clip(o * G, 0, 1); G = G * mix(1, lum_(pc.plan(rgb, mid, s=3.0))[..., None], .75); o = calm(o * G) * (sm(GY, 2, 8) * sm(GY, 190, 182))[..., None]
    finish_plain(s, web, 48, o, {}, lambda z: z, dict(ambient=.46, lights=[[41, 98, 70, .55], [140, 150, 95, .42]])); dst = f'{web}/handdrawn/room48'; g = np.exp(-(((GX - 41) / 90) ** 2 + ((GY - 98) / 90) ** 2) * 2.2); png(f'{dst}/glow.png', down(np.clip(o * g[..., None] * .24 * V(1.1, .95, .8), 0, 1))); m = json.load(open(f'{dst}/manifest.json')); m.update(glow='glow.png', lamps=[1100], boxes={'sprite_044c': list(FLAME), **{k: list(v) for k, v in HANG.items()}}); json.dump(m, open(f'{dst}/manifest.json', 'w'), indent=1)

# ---------------- the machinery ----------------
def cut(draw, x0, y0, w, h):
    """a thing by itself, with its transparency: drawn once over black and once over white"""
    z = []
    for v in (0., 1.): o = np.full((H, W, 3), v, f32); draw(o); z.append(o[int(y0 * Q) + PAD:int((y0 + h) * Q) + PAD, int(x0 * Q):int((x0 + w) * Q)])
    a = np.clip(1 - (z[1] - z[0]).mean(-1), 0, 1); c = z[0] / np.maximum(a, 1e-3)[..., None]; f = lambda t: t.reshape(int(h) * K, SS, int(w) * K, SS, -1).mean((1, 3)); A = f(a); return np.dstack([np.clip(f(c * a[..., None]) / np.maximum(A, 1e-3), 0, 1), A])
PAD = 0
def chain(b, pts, phase, lum=1.0, size=1.0, pitch=9.0, tint=(1, 1, 1)):
    """links by turns seen flat and edge on, along a line; `phase` 0..1 moves it by one pair of links"""
    p = np.array(pts, f32); d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; at = lambda t: V(np.interp(t, d, p[:, 0]), np.interp(t, d, p[:, 1])); t = -pitch + phase * pitch; n = V(*tint); dk, md, hi = n * .055 * lum, n * .36 * lum, n * .74 * lum
    while t < d[-1]:
        for k in (1, 0):
            a, e = t + (0 if k == 0 else pitch * .47), t + (pitch * .60 if k == 0 else pitch * 1.07); a_, e_ = max(a, 0), min(e, d[-1])
            if e_ - a_ < .8: continue
            u, v = at(a_), at(e_); w = (v - u) / (np.hypot(*(v - u)) + 1e-6); q = V(-w[1], w[0]); q = q if q[1] < 0 or (abs(q[1]) < 1e-3 and q[0] < 0) else -q; r = 1.25 * size
            if k: b.line([tuple(u), tuple(v)], 1.25 * size, dk); b.line([tuple(u), tuple(v)], .85 * size, md); b.line([tuple(u + q * .2 * size), tuple(v + q * .2 * size)], .32 * size, hi)
            else:
                L = np.hypot(*(v - u)) / 2; m = (u + v) / 2; el = lambda r_, g=0: [tuple(m + w * np.sign(np.cos(z)) * (max(L - r_, 0)) + w * r_ * np.cos(z) + q * r_ * np.sin(z) + q * g) for z in np.linspace(0, 6.283, 26)]; b.line(el(r), 1.0 * size, dk); b.line(el(r), .72 * size, md); b.line(el(r)[1:12], .34 * size, hi)
        t += pitch
def bend(k):
    """the whole run of a chain: down from the roof, through its stone, along to the winch; and the x where the winch's picture hands over to the hanging chain's"""
    x, y, rx, ry, end = ((226.5, 125.6, 3.6, 3.6, 199.6), (258.5, 145.6, 3.8, 3.8, 208.))[k]; return [(x, -3), (x, y - ry)] + [(x - rx + rx * np.cos(a), y - ry + ry * np.sin(a)) for a in np.linspace(0, 1.5708, 12)[1:]] + ([(203, y), (200.4, y - .7), (197.4, y - 3.2)] if k == 0 else [(end, y)]), (219., 250.)[k]
def iron(o, a, b_, w, lum=1.0, worn=None):
    """a forged bar between two points: dark, rusty in patches, light along its upper edge; `worn` = point rubbed bright"""
    a, b_ = V(*a), V(*b_); m0 = Brush(); m0.line([tuple(a), tuple(b_)], w + .75, V(.022, .017, .013)); o[:] = m0.onto(o); m = Brush(); m.line([tuple(a), tuple(b_)], w, V(1, 1, 1)); m = np.asarray(m.im, f32)[..., 3] / 255; c, x, y = win(min(a[0], b_[0]) - w, min(a[1], b_[1]) - w, max(a[0], b_[0]) + w, max(a[1], b_[1]) + w)
    e = (b_ - a) / np.hypot(*(b_ - a)); q = V(e[1], -e[0]); q = q if q[1] < 0 or (abs(q[1]) < .05 and q[0] < 0) else -q; n = ((x - a[0]) * q[0] + (y - a[1]) * q[1]) / w; g = 1 + .22 * tex(N3, x / 22, y / 22, 1.2) + .20 * tex(N1, x / 22, y / 22, .8); wr = 0 * x if worn is None else np.exp(-((x - worn[0]) ** 2 + (y - worn[1]) ** 2) / 5.5)
    L = (.15 + .30 * np.exp(-((n - .20) / .20) ** 2) * (1 + .7 * wr) + .06 * wr - .06 * sm(-n, .1, .5)) * g * lum; rust = np.clip(.45 + .5 * tex(N2, x / 22, y / 22, .9) - .6 * wr, 0, 1)[..., None]; lay(o, c, L[..., None] * mix(V(1.0, .95, .87), V(1.15, .70, .42), rust), m[c])
WALL, OUT = V(.88, .475), V(-1., .12)                                        # on screen: along the right-hand wall towards us, and straight out of it into the room
def guide(o, k, dy, front):
    """what a chain is led round: an iron bar held off the wall by two forged brackets (a bolted plate, an arm with a brace under it, a ring the bar goes through). `front` = the part before the chain"""
    C = V(*((223.0, 121.9), (254.9, 141.8))[k]) + V(0, dy); l = (6.6, 7.4)[k]; ends = [C - WALL * l, C + WALL * l]; arm = 6.4; dk = V(.022, .017, .013)
    if not front:
        for c in ends:
            w = c - OUT * arm; pl = lambda a, h: [tuple(w + WALL * u * a + V(0, v * h)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; under(o, [(x + .9, y + 1.0) for x, y in pl(2.5, 5.6)], .7, .8); b = Brush(); b.poly(pl(2.3, 5.4), dk); b.poly(pl(1.85, 4.9), V(.185, .135, .095)); q = pl(1.85, 4.9); b.line([q[0], q[1]], .5, V(.42, .345, .26)); b.line([q[0], q[3]], .5, V(.36, .29, .215))
            for v in (-3.5, 3.6): z = w + V(0, v); b.oval(z[0] + .1, z[1] + .15, .95, .95, dk); b.oval(*z, .72, .72, V(.27, .215, .16)); b.oval(z[0] - .2, z[1] - .22, .32, .32, V(.60, .52, .42))
            o[:] = b.onto(o); iron(o, w + V(0, 3.4) + OUT * .4, c - OUT * 1.6 + V(0, .5), 1.05, .85); iron(o, w, c, 1.9, 1.05)
        return
    iron(o, C - WALL * (l + 1.6), C + WALL * (l + 1.6), 2.5, 1.05, C + WALL * .8)
    for c in ends: b = Brush(); b.oval(*c, 1.55, 2.55, dk); b.oval(*c, 1.2, 2.2, V(.25, .19, .14)); b.line([(c[0] - .55, c[1] - 1.5), (c[0] - .75, c[1] + .9)], .5, V(.55, .46, .36)); o[:] = b.onto(o)
    z = C + WALL * (l + 1.7); b = Brush(); b.oval(*z, 1.45, 1.6, dk); b.oval(*z, 1.1, 1.25, V(.23, .18, .135)); b.oval(z[0] - .2, z[1] - .3, .45, .45, V(.50, .42, .33)); o[:] = b.onto(o)
def winch(o, f):
    c0, c1, r0, r1 = V(173.4, 111.6), V(196.6, 137.4), 6.8, 11.6; ax = (c1 - c0) / np.hypot(*(c1 - c0)); n = V(ax[1], -ax[0]); ph = f / 4; dk = V(.012, .004, .002); b = Brush()
    b.poly([(167.2, 112), (175, 112), (176.4, 129.6), (163, 129.6)], dk); o[:] = b.onto(o); timber(o, (168.2, 174.6), (164, 175.6), 112, 129, OAK, 5, -1, None, .80, .12)       # the far trestle
    for k in range(4):                                                       # the bars it is turned by
        a = 2.45 + ph * 1.5708 + k * 1.5708; e = V(np.cos(a) * 1.0, -np.sin(a)); p0, p1 = c0 - ax * 2.5 + e * 2, c0 - ax * 2.5 + e * 12.2
        if e[0] < .35: beam(o, p0, p1, 2.0, 1.5, OAK, 50 + k, 1.05, -1, .05)
    c, x, y = win(160, 98, 214, 156); t = ((x - c0[0]) * ax[0] + (y - c0[1]) * ax[1]) / np.hypot(*(c1 - c0)); q0 = (x - c0[0]) * n[0] + (y - c0[1]) * n[1]; r = mix(r0, r1, np.clip(t, -.3, 1.1)); q = np.clip(q0 / r, -1, 1); cq = np.sqrt(1 - q * q); tt = t * np.hypot(*(c1 - c0)) + .50 * r * cq; ins = sm((1 - np.abs(q0 / r)) * r, -.05, .15) * sm(tt, -1.2, -.8) * sm(33.5 - tt, 0, .4)
    th = np.arcsin(np.clip(q, -.999, .999)); w = th / .56 + ph; k = np.floor(w); fr = np.minimum(w - k, 1 - w + k); g = tex(N3, w * .45, tt / 95, 1.0); tone = np.array([.86, 1.1, .74, 1.0, .92, 1.16, .80, 1.05])[np.mod(k.astype(int) - 0, 8)]; L = (.13 + .72 * np.exp(-((th - .30) / .52) ** 2)) * tone * (1 + .24 * g) * (.12 + .88 * sm(fr, .03, .17)) * (.80 + .20 * sm(tt, 0, 12)) * (1 - .55 * sm(tt, 24, 33)); b = Brush(); out = [tuple(c0 + n * r0 * 1.0 * np.sin(z) - ax * r0 * .55 * np.cos(z) + ax * .4) for z in np.linspace(-1.57, 1.57, 16)]; b.line(out, .9, dk); b.line([tuple(c0 + n * (r0 + .2)), tuple(c1 - ax * 5 + n * (mix(r0, r1, .84) + .2))], .8, dk); b.line([tuple(c0 - n * (r0 + .2)), tuple(c1 - n * (r1 + .2))], .8, dk); o[:] = b.onto(o); lay(o, c, ramp(L, OAK), ins)
    ring = lambda t_, s0=-1., s1=1.: [tuple(c0 + (c1 - c0) * t_ + n * (mix(r0, r1, t_) + .55) * np.sin(z) - ax * (mix(r0, r1, t_)) * .50 * np.cos(z)) for z in np.linspace(s0 * 1.5, s1 * 1.5, 24)]; b = Brush()
    for t_, l in ((.17, 1.05), (.27, .90), (.62, 1.12), (.73, .96)): chain(b, ring(t_), ph, l, .95, 7.0, (1, .97, .92))
    chain(b, [(169.8, 119), (171.4, 124.4), (174.6, 129.4), (178.8, 136.6), (182.4, 142.8), (187, 146.8)], ph, .72, .85, 9, (.98, 1, .98)); sh = Brush(); [sh.line([(x_ + .9, y_ + 1.2) for x_, y_ in ring(t_)], 2.4, V(0, 0, 0)) for t_ in (.25, .70)]; k_ = np.asarray(sh.im.filter(ImageFilter.GaussianBlur(4)), f32)[..., 3][c] / 255 * ins; o[c] *= (1 - .55 * k_)[..., None]; o[:] = b.onto(o)
    for k in (0, 1): p, xs = bend(k); b = Brush(); chain(b, p, ph, (.66, .78)[k], .95, 9, (.97, 1, .95)); e = int(xs * Q); o[int(118 * Q):, :e] = b.onto(o)[int(118 * Q):, :e]
    # the near trestle
    b = Brush(); b.poly([(191, 134), (207, 134), (209.0, 140), (214.6, 162.2), (204.4, 162.2), (200.4, 149), (197.8, 162.2), (185.4, 162.2), (189.4, 145)], dk); b.oval(198.4, 136.6, 9.9, 8.7, dk); o[:] = b.onto(o)
    c, x, y = win(186, 126, 212, 150); e = np.sqrt(((x - 198.4) / 9.6) ** 2 + ((y - 136.6) / 8.4) ** 2); an = np.arctan2(y - 136.6, x - 198.4); w = an / 1.0472 + ph * .5; fr = np.abs(w - np.round(w)); L = (.30 + .12 * np.cos(an + 1.9)) * (1 + .2 * tex(N3, x / 40, y / 40, 1.0)) * (.25 + .75 * sm(fr, .03, .12)); lay(o, c, ramp(L, OAK), sm(1 - e, 0, .05))
    beam(o, (204.6, 134.6), (209.4, 161.8), 7.8, 9.8, OAK, 61, .96, -1, .12); beam(o, (196.4, 135), (191.6, 161.8), 9.0, 11.6, OAK, 62, 1.06, 1, .12); beam(o, (190.6, 137), (207.4, 137), 4.4, 4.4, OAK, 63, 1.28, -1, .08)
    b = Brush(); b.oval(200.4, 142.6, 3.2, 3.2, V(.055, .045, .038)); b.oval(200.4, 142.6, 3.0, 3.0, V(.33, .29, .24), w=.55); b.oval(200.4, 142.6, 2.0, 2.0, V(.012, .008, .006)); b.oval(200.4, 142.6, 1.0, 1.0, V(.17, .14, .11)); b.oval(200.1, 142.3, .4, .4, V(.45, .39, .32))
    for px, py in ((192.6, 137), (206, 137)): b.oval(px, py, .6, .6, V(.05, .03, .02)); b.oval(px - .1, py - .1, .4, .4, V(.44, .36, .28))
    o[:] = b.onto(o)
def lever(o, tip, rod):
    dk, md, hi = V(.040, .034, .030), V(.255, .235, .215), V(.44, .41, .375); b = Brush(); b.poly([(145.8, 142.2), (158.6, 142.2), (158.6, 163.6), (145.8, 163.6)], V(.012, .004, .002)); o[:] = b.onto(o); beam(o, (152.2, 142.6), (152.3, 163.3), 12.2, 12.4, OAK, 71, .95, 1, .10); b = Brush()
    n1 = lambda s, k: np.sin(s * .37 + k) * .5 + np.sin(s * .83 + 2.1 * k) * .3 + np.sin(s * 1.9 + k * .7) * .2      # forged by hand: never quite straight, never one thickness
    def iron(p, q, w, ref, k, bow=.0):
        p, q = V(*p), V(*q); L = np.hypot(*(q - p)); e = (q - p) / (L + 1e-6); n = V(-e[1], e[0]); n = n if n[1] < 0 or (n[1] == 0 and n[0] < 0) else -n; m = max(int(L / .45), 3); s = np.linspace(0, L, m); z = s + ref; c = p + s[:, None] * e + (n * (.09 * n1(z * .6, k) + bow * np.sin(np.pi * s / L))[:, None]); r = w / 2 * (1 + .08 * n1(z * .9, k + 1.3))
        for g, col in ((1.16, dk), (.90, md)): b.poly([tuple(v) for v in c + n * (r * g)[:, None]] + [tuple(v) for v in (c - n * (r * g)[:, None])[::-1]], col)
        for i in range(m - 1):
            t = n1(z[i] * 1.3, k + 4); f = np.clip(.5 + .5 * t, 0, 1); b.line([tuple(c[i] + n * r[i] * .42), tuple(c[i + 1] + n * r[i + 1] * .42)], .16 + .22 * f, md + (hi - md) * f)
            if t < -.45: b.oval(*(c[i] - n * r[i] * .25), .26, .20, V(.20, .105, .055), a=.7)      # a little rust in the hollows
    ref = rod[0][2] or rod[0][1]
    for x0, x1, m in rod: iron((x0, 142.2), (x1, 142.2), 1.55, x0 - ref + 60, .6)
    if rod[0][2]: m = rod[0][2]; b.line([(m, 141.0), (m + .1, 143.3)], 1.0, V(.26, .10, .04)); b.line([(m - .3, 141.2), (m - .25, 142.6)], .28, V(.50, .27, .11))
    p = V(152.9, 147.4); t = V(*tip); iron(tuple(p), tuple(t), 2.0, 7., 2.2, .22); b.oval(t[0], t[1] + .3, .95, .85, dk); b.oval(t[0], t[1] + .3, .72, .62, md); b.oval(t[0] - .2, t[1] + .1, .3, .24, hi)
    b.poly([(p[0] + (2.95 + .16 * n1(z * 2.2, 3)) * np.cos(z), p[1] + (2.9 + .16 * n1(z * 2.6, 1)) * np.sin(z)) for z in np.linspace(0, 6.1, 26)], dk); b.poly([(p[0] + (2.55 + .16 * n1(z * 2.2, 3)) * np.cos(z), p[1] + (2.5 + .16 * n1(z * 2.6, 1)) * np.sin(z)) for z in np.linspace(0, 6.1, 26)], md); b.oval(p[0] - .35, p[1] - .45, 1.5, 1.4, V(.275, .250, .228)); b.oval(*p, 1.15, 1.1, V(.026, .022, .020)); b.oval(p[0] - .1, p[1] - .1, .6, .55, V(.20, .18, .165)); o[:] = b.onto(o)
def small_things(web):
    dst = f'{web}/handdrawn/room48'; src = f'{web}/assets/room48/sprites'
    png(f'{dst}/sprite_043a.png', np.concatenate([cut(lambda o: winch(o, f), 161, 99, 96, 64) for f in range(4)], 1))
    a = np.asarray(Image.open(f'{src}/043d.png').convert('RGBA')); out = []
    for f in range(8):
        q = a[:, f * 80:f * 80 + 80]; al = q[..., 3] > 127; ys, xs = np.where(al); i = ys.argmin(); r = np.where(al[14])[0]; m = np.where(al[14] & (q[14, :, 0].astype(int) > q[14, :, 2] + 40))[0]; g = np.where(np.diff(r) > 1)[0]; part = np.split(r, g + 1); rod = [(p[0] + 134., p[-1] + 135., (m.mean() + 134.5) if len(m) and k == 0 else 0) for k, p in enumerate(part)]; tip = (xs[ys == ys[i]].mean() + 134.5, ys[i] + 127.3); out.append(cut(lambda o: lever(o, tip, rod), 134, 127, 80, 37))
    png(f'{dst}/sprite_043d.png', np.concatenate(out, 1))
    for n, X in (('b', 225), ('c', 257)):                                    # the chains to the ceiling: hidden behind the roof beam where the original leaves a gap; painted 40 lower, the picture has no room above
        a = np.asarray(Image.open(f'{src}/043{n}.png').convert('RGBA'))[..., 3] > 127; h = a.shape[0]; cx = np.where(a.any(0).reshape(4, 16).any(0))[0].mean() + X + .5; row = np.repeat(a.any(1), K).astype(f32); fr = []
        for f in range(4):
            k = 'bc'.index(n); p, xs = bend(k); bx = HANG[f'sprite_043{n}']
            def go(o):
                guide(o, k, 23, False); keep = o.copy(); b = Brush(); chain(b, [(u, v + 23) for u, v in p], f / 4, (.66, .78)[k], .95, 9, (.97, 1, .95)); o[:] = b.onto(o); e = int(xs * Q); o[int(130 * Q):, :e] = keep[int(130 * Q):, :e]; guide(o, k, 23, True)
            z = cut(go, X + bx[0], 20, bx[2], bx[3]); z[:len(row), :, 3] *= row[:, None]; fr.append(z)
        png(f'{dst}/sprite_043{n}.png', np.concatenate(fr, 1))
    box = FLAME; png(f'{dst}/sprite_044c.png', flames(33, 93, box, [(41, 103.4, 3.4, 12, 1), (40.4, 103.4, 2.4, 7.5, 2.3)])); m = json.load(open(f'{dst}/manifest.json')); m.setdefault('boxes', {}).update({'sprite_044c': list(box), **{k: list(v) for k, v in HANG.items()}}); json.dump(m, open(f'{dst}/manifest.json', 'w'), indent=1)
if __name__ == '__main__':
    if '--small' not in sys.argv: room(sys.argv[1])
    if '--room' not in sys.argv: small_things(sys.argv[1])
