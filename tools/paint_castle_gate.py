#!/usr/bin/env python3
"""Usage: paint_castle_gate.py <web_dir> [--trace out.png]    Paints Room 9 (the castle gate). Every stone is traced from the original."""
from yard_kit import *
WARM = ((0, (.012, .012, .010)), (.25, (.160, .160, .140)), (.50, (.345, .342, .300)), (.75, (.530, .525, .455)), (1, (.780, .775, .690)))
IRONG = ((0, (.010, .010, .009)), (.25, (.120, .120, .108)), (.50, (.300, .298, .262)), (.75, (.500, .495, .440)), (1, (.840, .835, .760)))
OCH = ((0, (.020, .008, .000)), (.25, (.170, .075, .000)), (.45, (.285, .145, .004)), (.65, (.390, .225, .012)), (.85, (.500, .320, .050)), (1, (.640, .450, .130)))
BIG = (-2, 11.5, 24.8, 37.2, 50.2, 62.2, 74.8, 87.3, 100.4, 114.2, 131.5)
q4 = lambda y0, y1, *xs_: [[(a, y0), (b, y0), (b, y1), (a, y1)] for a, b in zip(xs_, xs_[1:])]
LEFT = [(46, 60, 70, 81.4, 97, 114.4, 119.8), (50, 57.5, 66, 73.5, 80.6, 95, 109, 115, 119.8), (44, 55, 66, 74, 87, 103.6, 114.6, 119.8), (50, 60, 69, 81, 96.2, 108.6, 117.0, 119.8), (46, 57, 64, 76, 86.6, 103.2, 113.6, 119.8), (50, 59, 66.5, 80, 96.6, 109.6, 119.8), (46, 57.4, 65, 74, 88, 102.6, 111.2, 119.8), (50, 58, 65, 73.6, 87, 100.6, 110.6, 119.8), (47, 55.4, 65.3, 74, 85, 95.8, 114.4, 119.8), (45, 53.4, 61.4, 74.2, 87.4, 96.2, 103.2, 110.4, 119.8)]
RIGHT = [(199.8, 209, 220.6, 232, 243.4, 256, 270), (199.8, 205, 213, 226, 239, 248, 258, 272), (199.8, 205.6, 216.4, 222, 236, 246, 258, 270), (199.8, 203.6, 211.2, 217, 225, 237.6, 247.4, 256, 270), (199.8, 205.6, 211.4, 217.6, 226, 240, 253, 260, 272), (199.8, 203.4, 211.3, 223.4, 236, 249, 262, 272), (199.8, 204.6, 218.2, 232, 246, 256, 270), (199.8, 202.8, 210.8, 219, 231, 244, 256, 270), (199.8, 206.4, 225.4, 238, 252, 262, 272), (199.8, 203.4, 211.6, 224.2, 246.6, 261, 272)]
UP = (-2, 8.4, 16.4, 24.4, 32.4, 40.6, 48.6); UPJ = [(119.8, 130.4, 147.6, 163, 178, 192.6, 200), (119.8, 122.2, 137.4, 153, 169, 184.6, 200), (119.8, 129.4, 145, 160, 176.6, 191.6, 200), (119.8, 125.4, 140, 156, 172, 187, 200), (119.8, 131, 150, 170, 183.6, 193.6, 200), (119.8, 126, 150, 170, 187, 200)]
VOU = [((128.4, 44.0), (120.2, 43.8)), ((131.0, 37.2), (121.4, 37.2)), ((133.6, 33.2), (123.8, 32.2)), ((136.0, 28.6), (128.4, 27.6)), ((138.8, 24.8), (130.6, 22.2)), ((141.4, 21.8), (133.2, 16.6)), ((144.4, 18.2), (137.8, 13.2)), ((148.4, 15.4), (144.8, 7.8)), ((154.8, 13.2), (151.8, 3.0)), ((160.4, 12.4), (160.4, 2.6)), ((168.8, 13.8), (169.6, 3.2)), ((174.8, 17.2), (176.2, 7.4)), ((178.6, 20.8), (181.4, 11.6)), ((181.8, 24.6), (185.8, 16.0)), ((185.4, 29.8), (190.2, 22.6)), ((188.8, 35.8), (194.8, 29.8)), ((191.0, 42.8), (198.2, 38.6)), ((192.2, 50.4), (200.0, 50.4))]
JL = (43.9, 49.6, 55.5, 61.5, 65.6, 70.5, 74.5, 79.5, 87.4, 91.5, 98.5, 104.5, 114.4); JR = (50.4, 58.4, 65.4, 73.4, 78.0, 83.6, 89.4, 96.4, 102.6, 106.8, 113.6)
OPEN = [(128.2, 114)] + [i for i, _ in VOU] + [(192.0, 114)]
STAT = [(79, 74), (82, 77), (82.4, 70), (83.8, 68.4), (86.4, 72), (87, 66), (89, 66), (90.6, 70), (95, 70.2), (99.6, 73.6), (101.8, 79), (102.2, 92), (100.6, 100), (98, 102.2), (95, 101.8), (94.8, 106), (92.4, 111), (96, 114.8), (89, 115.6), (89, 104), (87.8, 98), (85.2, 97.8), (83.8, 102), (84, 110), (86, 115.6), (81, 116), (81.4, 110), (79, 105), (78, 97), (80, 90), (79.2, 84), (77.6, 90), (76, 97), (74, 103), (73.6, 112), (72.6, 112), (73, 98), (75, 92), (74.4, 80), (73.4, 75), (75, 73.5), (76.4, 80), (78.4, 79)]
STA2 = [(218.2, 78), (220, 74.4), (225, 70.6), (228, 73), (231, 76.8), (234.4, 80), (237.4, 86), (240, 90.6), (241.2, 94), (243, 97), (242.8, 104), (240.2, 109), (240.6, 115), (236, 115.4), (236.8, 109), (237.6, 102), (235.8, 97), (233.4, 94.5), (233, 100), (232, 103), (232.2, 111), (230.4, 115.4), (225.6, 115.4), (228, 110), (227, 101.4), (224, 102.2), (220.4, 100), (218, 93)]
def wall():
    P = []
    for y0, y1, l, r in zip(BIG, BIG[1:], LEFT, RIGHT): P += q4(y0, y1, *l) + q4(y0, y1, *r)
    U = [p for y0, y1, x in zip(UP, UP[1:], UPJ) for p in q4(y0, y1, *x)]; A = [[a[0], a[1], b[1], b[0]] for a, b in zip(VOU, VOU[1:])]; A += [p for y0, y1 in zip(JL, JL[1:]) for p in q4(y0, y1, 119.9, 128.3)] + [p for y0, y1 in zip(JR, JR[1:]) for p in q4(y0, y1, 192.0, 199.9)]; return P, U, A
SHADE = [[(40, 0), (114, 0), (115, 14), (110, 15), (111, 23), (96, 25), (87, 24.6), (87.4, 37), (81, 38), (81, 50), (86, 50.4), (92.4, 62), (98, 62), (97, 70), (91, 69), (87, 65), (82, 68), (80, 75), (72, 75), (56, 76), (54, 90), (50, 114), (40, 131)], [(222, 0), (290, 0), (290, 131), (247, 131), (246, 114), (243.6, 100), (240.6, 88), (232.4, 77), (226, 70), (223, 63), (224, 50.6), (229, 49), (215.4, 48), (215, 38), (221.4, 34), (222, 24), (219, 14)]]
SHORE = ((40, 134.2), (100, 134.2), (110, 131.6), (116, 126), (120, 118), (124, 113.2), (132, 111.8), (180, 111.8), (191, 113), (197, 119.4), (203, 127.4), (212, 131.6), (222, 133.6), (300, 134.4))
RUTS = [((149, 112), (151.5, 124), (155, 141), (159, 160), (166.5, 192)), ((182.6, 112), (188, 125), (195, 142), (205, 162), (219, 192)), ((142.4, 117), (141.4, 127), (134, 134.6), (122, 139.6), (100, 144)), ((186.4, 131), (180, 142), (166, 151), (150, 157), (128, 163), (104, 167)), ((206, 163), (180, 158), (160, 156))]
RIVETS = [((138.6, .95), (151.0, 1.0), (169.4, .85), (180.6, .50)), ((136.6, .95), (151.0, 1.0), (169.6, .85), (184.4, .48)), ((136.6, .92), (151.0, .95), (170.0, .80), (184.4, .46)), ((136.8, .95), (150.9, .95), (170.0, .66), (184.4, .36))]
def gates(o, rgb):
    """two leaves of dark beaten iron with four rows of rivets (metal, not wood). The pale shapes of the original are light on the metal, not fittings: a soft sheen, broken by the dents"""
    b = Brush(); b.poly(OPEN, V(1, 1, 1)); m = np.asarray(b.im, f32)[..., 3] / 255; c, x, y = win(127, 11, 194, 115); ins = sm(blur(m[2::Q, 2::Q], .4), .4, .6)
    l = lum_(rgb.astype(f32) / 255) * (ins > .5); l[112:] = l[111]; l[:18] = 0; E = (.80 * up(blur(l, 1.0)) + .55 * up(blur(l, 2.8)))[c]
    h = .60 * tex(N1, x / 15, y / 15, 1.0) + .22 * tex(N2, x / 10 + 3, y / 10, 1.0); h = blur(h.astype(f32), 7.0); gy, gx = np.gradient(h); n = np.clip((-gx * .60 - gy * .80) * Q * 1.9, -1, 1)          # hammered: every dent has a lit and a dark side
    fine = tex(N3, x / 4, y / 4, 1.0); away = 1 - .45 * sm(x, 160, 190); L = (.066 * away * (1 + .40 * n) + E * (1 + .34 * n)) * (1 + .05 * fine)
    rust = sm(tex(N2, x / 13 + 9, y / 34, 1.0), .5, 1.9)[..., None] * .30; q = ramp(L, IRONG); q = mix(q, lum_(q)[..., None] * V(1.30, .92, .62), rust); lay(o, c, q, m[c])
    for (row, py) in zip(RIVETS, (41.3, 60.4, 81.1, 100.8)):
        for px, k in row:
            r = 1.75; ring = [(px + .45 + r * 1.22 * np.cos(t), py + .65 + r * 1.22 * np.sin(t)) for t in np.linspace(0, 6.283, 28, endpoint=False)]; under(o, ring, .72, .45); ball(o, px, py, r, r, IRONG, .92 * k, px + py, (-.45, -.5), .05)
    # the seam between the leaves, a worn edge on either side of it; dark under the arch
    c, x, y = win(156, 12, 163, 113); o[c] = np.clip(o[c] * (1 + .55 * np.exp(-((x - 158.75) / .30) ** 2) + .30 * np.exp(-((x - 160.35) / .30) ** 2))[..., None], 0, 1); o[c] *= (1 - .94 * np.exp(-((x - 159.55) / .34) ** 2) * m[c])[..., None]
    e = up(blur(1 - ins, 1.6)); o[:] = o * (1 - .80 * m * sm(e, .10, .7))[..., None]
def road(o, rgb, gr):
    """the trodden road: the original's light, its ruts and wheel tracks, long dragged strokes and grit; green verges"""
    a = rgb.astype(int); brown = (a[..., 0] > a[..., 2] + 24) & (a[..., 0] >= a[..., 1]); area = (brown | gr) & (np.arange(192)[:, None] > 110); area[:, :44] = False; y = lum_(rgb.astype(f32) / 255); w = area.astype(f32); w0 = blur(w, .8) + .02; f = up(np.clip(blur(y * w, .8) / w0, 0, 1)); f = blur(f, 5); d = 60 / np.maximum(GY - 60, 22); X, Z = (GX - 160) * d / 22, d * 4; e0 = tex(N1, X * .18, Z * 2.6 + X * .10, 1.0); e1 = tex(N3, X * .20, Z * 3.4 + X * .12, 1.0); gr_ = grain(9, 1.0, 1.8, 3.2)
    h = blur((.10 * e0 + .06 * e1 + .20 * gr_).astype(f32), .9); lit = np.clip(1 + 1.0 * (h - np.roll(h, 4, 0)), .65, 1.4); f = np.clip(f + .9 * (f - blur(f, 30)), 0, 1); b = Brush(); b2 = Brush()
    for r in RUTS:
        t = np.linspace(0, len(r) - 1, 40); p = [tuple(np.interp(t_, range(len(r)), [q[j] for q in r]) for j in (0, 1)) for t_ in t]
        for u, v in zip(p, p[1:]): w_ = 1.0 + 2.0 * (u[1] - 112) / 80; b.line([u, v], w_, V(1, 1, 1)); b2.line([(u[0] + w_ * .8, u[1] + .1), (v[0] + w_ * .8, v[1] + .1)], w_ * .5, V(1, 1, 1))
    al = lambda q: np.asarray(q.im.filter(ImageFilter.GaussianBlur(Q * .55)), f32)[..., 3] / 255; brk = np.clip(.75 + .35 * tex(N1, GX / 22, GY / 22, .8), .2, 1.1)
    L = f * (1 + .045 * e0 + .035 * e1 + .06 * gr_) * lit * 1.02 * (1 - .34 * al(b) * brk) * (1 + .16 * al(b2) * brk); ys_ = np.array([lum_(V(*c)) for _, c in OCH]); col = pc.kuwahara(ramp(np.interp(L, ys_, [t for t, _ in OCH]), OCH).astype(f32), 2)
    # the shore of the road against wall and dark: filled between the scattered pixels, then given a soft crumbling edge
    from hall_cast import grow
    s_ = ~grow(~grow(area, 2), 2); s_[:111] = False; line = np.interp(GX, [q[0] for q in SHORE], [q[1] for q in SHORE]); e = up(blur(s_.astype(f32), .8)) + .10 * tex(N3, GX / 22, GY / 22, .8) + .06 * tex(N1, GX / 22, GY / 22, .5); m = sm(e, .36, .60) * sm(GY + .8 * tex(N3, GX / 22, GY / 22, .8) - line, -.5, .6); o *= (1 - .55 * np.exp(-((GY - line + .6) / 1.2) ** 2) * (GX > 44) * (GX < 262))[..., None]; s_ &= (np.arange(192)[:, None] + .5 > np.interp(np.arange(320) + .5, [q[0] for q in SHORE], [q[1] for q in SHORE])[None]); o[:] = o * (1 - m[..., None]) + col * m[..., None]
    g = up(blur((gr & s_).astype(f32), .9)) * m; o[:] = mix(o, V(.075, .175, .020) * (f / .26 * (1 + .2 * gr_))[..., None], (sm(g, .15, .7) * .85)[..., None]); return s_
def tufts(o, rgb, pts, seed=3):
    """the grass on the ground: single tufts one can make out, each a fan of blades, dark at the root and light at the tip, nearer ones larger; greens of the original"""
    R = np.random.default_rng(seed); g = np.zeros((192, 320), f32)
    for x, y, _ in pts: g[int(y), int(x)] = 1
    w_ = blur(g, 1.6) + 1e-3; mean = np.stack([blur(rgb[..., k] / 255 * g, 1.6) / w_ for k in range(3)], -1)                                    # single yellow pixels run into the green round them
    a = up(blur(g, .7))[..., None]; o = o * (1 - .50 * np.clip(a * 1.2, 0, 1)); b = Brush(); roots = []
    for x, y, _ in pts:
        if R.random() < .62: roots.append((y + R.uniform(-.5, .5), x + R.uniform(-.5, .5), mean[int(y), int(x)] * V(.86, 1, 1)))
    for y, x, c in sorted(roots, key=lambda q: q[0]):
        z = np.interp(y, (112, 134, 150, 190), (.62, .92, 1.15, 1.5)); t = R.uniform(.75, 1.25); n = R.integers(4, 7); lean = R.normal(0, .25)
        for k in R.permutation(n):
            e = ((k + .5) / n - .5) * 2.3 + lean + R.normal(0, .15); l = z * R.uniform(1.7, 3.0) * (1 - .16 * abs(e)); w = .19 * z; x0 = x + e * .22; tip = (x0 + e * l * .42, y - l); mid = (x0 + e * l * .13, y - l * .55); v = c * t * R.uniform(.75, 1.25)
            b.poly([(x0 - w, y), (mid[0] - w * .9, mid[1]), tip, (mid[0] + w * .9, mid[1]), (x0 + w, y)], np.clip(v * .40, 0, 1)); b.poly([(x0 - w * .5, y - l * .22), (mid[0] - w * .9, mid[1]), tip, (mid[0] + w * .15, mid[1])], np.clip(v * 1.18, 0, 1))
    return b.onto(o)
def main():
    from paint_rooms import original
    from sprite_finish import sheet
    web = sys.argv[1]; rgb = original(web, 9)[1]; P, U, A = wall()
    if '--trace' in sys.argv: return show(rgb, P + U + A, sys.argv[sys.argv.index('--trace') + 1], (44, 0, 276, 136), 8)
    a = rgb.astype(int); gr = (a[..., 1] > a[..., 2] + 22) & (a[..., 1] > a[..., 0] * .92); brown = (a[..., 0] > a[..., 2] + 24) & ~gr; li = field(rgb, gr | brown, 2.6); o = np.zeros((H, W, 3), f32) + V(.010, .010, .009)
    stones(o, P, li, WARM, seed=1, gap=.42, soft=1.25, own=.12, crown=.85); stones(o, U, li, WARM, seed=2, gap=.42, own=.12); stones(o, A, li, WARM, seed=3, gap=.36, soft=1.8, own=.14)
    # the pier has a rounded corner towards the gate
    for x0, k in ((119.8, 1), (199.8, -1)): o *= (1 - .55 * np.exp(-((GX - x0) / .8) ** 2) * (GY < 128))[..., None]
    b = Brush(); b.poly(OPEN, V(1, 1, 1)); hole = np.asarray(b.im, f32)[..., 3] / 255; skip = gr | brown | (np.asarray(Image.fromarray(hole).resize((320, 192), Image.BOX)) > .5); o = np.clip(o + .45 * (o - blur(o, 2.2)) + .25 * (o - blur(o, 14)), 0, 1).astype(f32); o = hold(o, rgb, skip, 1.9, .9); gates(o, rgb)
    o = dark_leaves(o, rgb, SHADE)
    clean = (floor_kit.filled(rgb, gr | brown) * 255).astype(np.uint8)
    for s_, R_ in ((STAT, 1), (STA2, 2)): under(o, s_, .55, .9, 1.2, .8); thing(o, clean, s_, WARM, .80, .36, .10, 1.7, R_)
    shore = road(o, rgb, gr); yy, xx = np.where(gr); R = np.random.default_rng(9); pt = [(x + .5, y + .5, np.clip(rgb[y, x, 1] / 82, .3, 1.2)) for y, x in zip(yy, xx)]
    fern = [q for q in pt if q[1] > 119 and not shore[int(q[1]), int(q[0])] or 122 < q[1] < 134 and q[0] < 118]; verge = [q for q in pt if q not in fern and q[1] > 112 and shore[int(q[1]), int(q[0])]]; moss = [q for q in pt if q not in fern and q not in verge]
    o = blades(o, moss, 1, 3, (.5, 1.7), .5, ((.080, .235, .030), (.200, .205, .012)), True, .20); o = blades(o, moss, 2, 2, (.3, .8), .8, ((.095, .270, .035), (.215, .215, .015)), False, .22); o = tufts(o, rgb, verge); o = blades(o, fern, 4, 2, (1.4, 3.4), 1.3, ((.075, .270, .030), (.185, .220, .012)), False, .17)
    # what stands black in front: leaves and branches at both sides
    fr = black(rgb, 1) * np.maximum(sm(GY, 129, 133) * np.maximum(1 - sm(GX, 100, 104), sm(GX, 244, 248)), 0); o = o * (1 - .97 * fr)[..., None]; o = o * (sm(GX, 42, 52) * sm(GX, 292, 280))[..., None]
    spr = {}
    for k in ('0465', '0466', '0467'): spr[f'sprite_{k}'] = (sheet(f'{web}/assets/room9/sprites/{k}.png', 4), None)
    finish(None, web, 9, o, spr, light=dict(ambient=.80, lights=[[160, 140, 90, .22]]))
if __name__ == '__main__': main()
