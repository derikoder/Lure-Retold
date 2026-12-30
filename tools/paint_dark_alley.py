#!/usr/bin/env python3
"""Usage: paint_dark_alley.py <web_dir>    Paints Rooms 21, 23, 24 and 27 (The Alley): the block wall in broken moonlight, ruined arches on both sides, moss, red earth."""
from roof_kit import *
from old_stone import old_wall as carved          # these alleys are built of old uneven stone in earthy mortar, like the rest of the town
W_ = [((41.6, 52.6), (174, 192.4, 207.6)), ((46.2, 52.8), (99, 121.4)), ((45.8, 52.8), (127, 135.4, 151.6)), ((42.0, 44.8), (128, 135.4, 153)), ((32.4, 41.2), (131, 145.6, 163)), ((36.6, 39), (163.6, 168.6)), ((53.6, 64.8), (90, 108.6, 131.2, 144.6, 163.6, 181.2, 203.4, 221.4, 238)), ((65.8, 77.8), (82, 100.2, 118.6, 137.4, 157.2, 175.6, 194.2, 213.4, 232, 240)), ((78.8, 89.6), (90, 109, 128.4, 147.4, 166.4, 186.2, 205.6, 222, 240)), ((90.4, 101.8), (82, 98, 118, 143.0, 155.6, 173.2, 193.2, 206.8, 224))]
# the window high in the tower: lintel, jambs, two thin mullions, sill, each traced
TOWER = [[(135.6, -1), (152, -1), (152, 3.9), (150.8, 4.9), (143.2, 4.9), (141, 2.4)], [(153, -1), (160.4, -1), (160.4, 1.9), (153, 1.9)], [(160.8, -1), (170, -1), (170.6, 1.9), (160.8, 1.9)], [(144.4, 6), (153.9, 6), (153.9, 14.8), (152.8, 16.9), (149, 16.9), (148, 13.8), (145.6, 10)], [(145, 18), (152, 18), (153.2, 19.9), (149, 19.9)],
    [(158.6, 8.6), (160, 8.6), (160, 19.9), (158.2, 19.9)], [(165.6, 6), (167, 6), (167, 20.2), (165.4, 20.2)], [(154, 20), (158.2, 20), (158.2, 21.1), (154, 21)], [(160, 20.6), (165, 20.2), (165, 22), (160, 21.9)], [(166, 20.2), (172, 20), (172, 23.9), (170.8, 23), (166, 22.8)],
    [(172, 6), (177, 6), (177.4, 8), (180, 8), (180, 14.4), (177, 16.9), (173.2, 16.9), (171.6, 12.6)], [(173, 18), (183, 17.6), (183, 22), (182, 24.9), (177, 24.8), (173, 23.9)], [(172, 2), (173.8, 2), (175.8, 4.9), (172.2, 4.8)], [(179, 2), (187, 2), (189, 4.6), (180.2, 4.9)], [(182, 6), (190, 6), (189, 7.9), (185.6, 9.9), (183, 8)], [(181, 9), (183, 10), (182.6, 12.8), (181, 12.9)]]
# ---- the two side walls run away from us to the back wall; everything level on them points to one vanishing point (VX, VY)
VX, VY = 160.5, 52.
def lv(yb, x, far=80.):
    """height at x of a level line that meets the back wall's corner at height yb"""
    return VY + (yb - VY) * abs(VX - x) / abs(VX - far)
def rows(x0, x1, ybs, cuts, far):
    """courses between two uprights, narrowing towards the back wall; cuts: upright joints of each course in turn"""
    out = []
    for k, (t, e) in enumerate(zip(ybs, ybs[1:])):
        js = (x0,) + tuple(cuts[k % len(cuts)]) + (x1,); out += [[(u, lv(t, u, far)), (v, lv(t, v, far)), (v, lv(e, v, far)), (u, lv(e, u, far))] for u, v in zip(js, js[1:])]
    return out
def smooth(p, n=10):
    p = np.array(p, float); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); out = []
    for i in range(1, len(p) - 2):
        for t in np.linspace(0, 1, n, endpoint=False): a, b, c, d = p[i - 1:i + 3]; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [p[-2]])
def ring(inner, outer, n):
    """arch stones between two curves, cut across at even steps"""
    a, b = smooth(inner), smooth(outer); f = lambda q, t: tuple(np.array([np.interp(t * (len(q) - 1), range(len(q)), q[:, k]) for k in (0, 1)])); out = []
    for k in range(n): t, m, e = k / n, (k + .5) / n, (k + 1) / n; out.append([f(a, t), f(b, t), f(b, m), f(b, e), f(a, e), f(a, m)])
    return out
def bough(b, p, w, seed):
    """a bare bough of the tree in front of us, black against the walls"""
    q = smooth(p, 12); m = len(q); R = np.random.default_rng(seed); ww = np.interp(np.linspace(0, len(w) - 1, m), range(len(w)), w); ww = ww * (1 + .16 * np.sin(np.arange(m) * .55 + R.uniform(0, 6)) + .10 * np.sin(np.arange(m) * 1.3 + R.uniform(0, 6))); t = np.gradient(q, axis=0); t /= np.hypot(*t.T)[:, None] + 1e-6; N = np.stack([t[:, 1], -t[:, 0]], -1); b.poly([tuple(z) for z in q + N * ww[:, None] / 2] + [tuple(z) for z in (q - N * ww[:, None] / 2)[::-1]], V(.004, .004, .004))
BOUGHS = (([(30, 46), (42, 41.4), (54, 37), (67, 35.2), (82, 36.6), (96, 40)], (7, 6, 5, 4.4, 4.6, 5)), ([(28, 104), (40, 94), (47.4, 82), (52.6, 68), (58.4, 54), (62.4, 43), (64.6, 33)], (12, 9, 6, 3.6, 2.6, 2.0, 1.4)), ([(52, 69.6), (52.6, 60), (51.8, 50), (52.6, 40)], (3.4, 2.4, 2.0, 1.4)), ([(46, 88), (51.6, 82.6), (55, 73), (57.4, 63)], (3.6, 2.0, 1.3, .5)),
    ([(296, 104), (285.6, 97), (277, 88.6), (269.6, 80.4), (262, 74.6), (254, 71)], (5, 3.4, 2.6, 2.2, 1.6, .7)), ([(275.6, 87), (272.4, 94), (271, 102), (270.6, 109)], (2.6, 2.6, 1.7, .5)), ([(296, 88), (287, 74), (277, 61.6), (265, 53), (250, 47.6)], (9, 7, 5.4, 4.6, 4.4)))
YB = (12, 18, 24, 30, 36, 42, 47.6, 53.2, 59.2, 65.3, 71.8, 78.3, 84.2, 90, 96.2, 102.4, 108.4, 114.6)
def side_wall(o, F_, left, g=lambda x: x):
    """one side wall with its pointed doorway. Worked out for the left; the right is its mirror, with a lower arch"""
    X = g if left else (lambda x: 321. - g(x)); far = X(80.); d = 0. if left else 11.; mir = lambda P: [[(X(x), y) for x, y in z] for z in P]; dk = V(.004, .004, .004); s_ = 1 if left else 2
    slope = lambda P: [(np.mean([q[1] for q in z]) - VY) / (np.mean([q[0] for q in z]) - VX) for z in P]; kw = dict(gap=.16, round_=1.5, wob=.16, bed=.05, relief=1.1, own=.18)
    wall = rows(X(35.5), X(51.4), YB, ((X(43.6),), (X(39.6), X(47.2))), far) + rows(X(51.4), X(80), YB[:8] if left else YB[:9], ((X(59), X(67.2), X(74)), (X(55), X(63.4), X(71), X(77))), far); carved(o, wall, F_, GREY, seed=200 + s_, gain=1.45, dirs=slope(wall), **kw)
    near_i = [(67.4, 48.6 + d), (64, 56.4 + d), (60.8, 65 + d), (58.7, 74.4 + d), (58, 85 + d)]; near_o = [(66.4, 37.6 + d), (59.6, 48 + d), (54.8, 58.4 + d), (52, 70.4 + d), (51.2, 85.8 + d * .9)]; far_i = [(67.4, 48.6 + d), (68.6, 54 + d), (69.7, 60 + d), (70.4, 67 + d)]; far_o = [(68.0, 38.6 + d), (73, 47.6 + d), (77, 55.4 + d), (80, 64.4 + d)]
    b = Brush(); b.poly([(X(x), y) for x, y in near_o + [(51.2, 150), (80, 124)] + far_o[::-1]], dk); o[:] = b.onto(o, 1.5)                          # the doorway cut through the wall
    ys_ = (67.4 + d, 75.6, 82.4, 90.8, 97.6, 106.2, 114.6) if left else (80.6, 88, 95.4, 102.4, 109.2, 115.4); rv = [[(70.4, t + .4), (73.8, t), (73.8, e), (70.4, e + .4)] for t, e in zip(ys_, ys_[1:])]; carved(o, mir(rv), F_, GREY, seed=210 + s_, gain=.62, **kw)          # the thickness of the wall, seen through the opening
    fj = [[(73.8, t), (80, t - 6.2 * (t - VY) / 83.6), (80, e - 6.2 * (e - VY) / 83.6), (73.8, e)] for t, e in zip(ys_, ys_[1:])]; P = mir(fj); carved(o, P, F_, GREY, seed=220 + s_, gain=1.7, dirs=slope(P), **kw)
    ny = (85.4, 94.8, 104.6, 114.2, 124.4, 133.6, 143) if left else (96, 105, 114.4, 123.6, 133, 142.4); nj = [[(51.2, t + 3.4 * (t - VY) / 106), (58, t - 3.4 * (t - VY) / 106), (58, e - 3.4 * (e - VY) / 106), (51.2, e + 3.4 * (e - VY) / 106)] for t, e in zip(ny, ny[1:])]; P = mir(nj); carved(o, P, F_, GREY, seed=230 + s_, gain=1.75, dirs=slope(P), **kw)
    carved(o, mir(ring(near_i, near_o, 5) + ring(far_i, far_o, 3)), F_, GREY, seed=240 + s_, gain=1.85, **kw)
def red_earth(o, rgb, red, st, top):
    """the trodden red earth lit in the middle, fading to black at its edges, crumb by crumb. st: masonry it must not cover; top: where it starts"""
    yy, xx = np.mgrid[0:192, 0:320]; y0 = lum_(rgb.astype(f32) / 255)
    rd = red & (yy > top - 1); w = rd.astype(f32); dens = blur(w, 2.4); col = np.stack([blur(rgb[..., j] * w, 1.7) / (blur(w, 1.7) + .03) for j in range(3)], -1); dn = blur(w, 1.1); gd = (dens > .06) & (yy > top) & ~st; o = earth(o, (col * np.clip(.18 + 1.0 * dn, 0, 1)[..., None] * V(.90, 1.0, 1.0)).astype(f32), gd, 10, lambda x, y: .16 * sm(-x, -150, -60), 1.4, 1.42); f = sm(up(blur(dens, 1.5)), .05, .30)[..., None] * (GY > top - 1)[..., None]; o = np.where((GY > top)[..., None] & (up(blur(gd.astype(f32), .8)) > .05)[..., None] & (up(blur(st.astype(f32), .8)) < .3)[..., None], o * f, o).astype(f32)
    b = Brush(); R = np.random.default_rng(4); blk = (rgb.max(-1) < 12) & (dens > .22) & (yy > top) & ~st; hl = np.clip(dens * 2.2, 0, 1)
    for y, x in zip(*np.where(rd | blk)):
        if R.random() < .75: c_ = rgb[y, x] / 255 * R.uniform(.8, 1.25); b.oval(x + R.uniform(0, 1), y + R.uniform(0, 1), R.uniform(.4, 1.1), R.uniform(.22, .44), c_, .62 * hl[y, x])
    o = b.onto(o, 1.4).astype(f32); b = Brush(); R = np.random.default_rng(3); ys_, xs_ = np.where((y0 > .36) & rd); [b.oval(x + R.uniform(0, 1), y + R.uniform(0, 1), R.uniform(.25, .6), R.uniform(.16, .34), np.clip(rgb[y, x] / 255 * R.uniform(.7, 1.15), 0, 1), .75) for y, x in zip(ys_, xs_)]; o = b.onto(o, 1.0).astype(f32)
    return o
def front(path):
    """what hides a person walking behind it: the near half of each side wall up to the edge of its doorway, nothing of the far half"""
    im = np.asarray(Image.open(path).convert('RGBA')).copy(); h, w = im.shape[:2]; k = w / 320; yy, xx = np.mgrid[0:h, 0:w] / k; m = Image.new('L', (w * 2, h * 2), 0); D = ImageDraw.Draw(m); arch = lambda d: [tuple(z) for z in smooth([(67.4, 48.6 + d), (64, 56.4 + d), (60.8, 65 + d), (58.7, 74.4 + d), (58, 85 + d)])]
    D.polygon([(x * k * 2, y * k * 2) for x, y in [(40, 42), (67.4, 42)] + arch(0) + [(58, 143), (40, 143)]], fill=255); D.polygon([((321 - x) * k * 2, y * k * 2) for x, y in [(40, 42), (67.4, 42)] + arch(11.) + [(58, 143), (40, 143)]], fill=255)
    near = np.asarray(m.resize((w, h), Image.LANCZOS)); zone = (xx > 48) & (xx < 84) | (xx > 236) & (xx < 273) & ((yy > 57) | (xx > 253.6)); im[..., 3] = np.where(zone, near, im[..., 3]); Image.fromarray(im).save(path)
def main():
    from paint_rooms import original, edge
    web = sys.argv[1]; rgb = original(web, 21)[1]; a = rgb.astype(int); r, g, bl = a[..., 0], a[..., 1], a[..., 2]; yy, xx = np.mgrid[0:192, 0:320]; box = lambda x0, y0, x1, y1: (xx >= x0) & (xx < x1) & (yy >= y0) & (yy < y1); sat = a.max(-1) - a.min(-1); y0 = lum_(rgb.astype(f32) / 255); gr = greens(rgb) | (g > r * 1.15) & (g > bl + 30); grey = (sat < 12) & (y0 > .08); red = (r > g * 1.7) & (r > 40) | (r > g + 45) & (r > bl + 60)
    o = np.zeros((H, W, 3), f32) + V(.004, .004, .004)
    # ---- the end wall: every block, then the shadows that fall across it with the original's own edges
    zone = box(81, 31, 241, 103); lit = (grey | gr) & zone; solid = shrink(grow(lit, 2), 2) | lit; edge_ = (xx > 196) | (xx < 128); solid |= shrink(grow(lit, 4), 4) & edge_; solid &= yy < 103; hard = np.where(edge_, blur(solid.astype(f32), 1.6) > .5, solid & (blur(solid.astype(f32), 1.2) > .42)); F_ = field(rgb, gr | ~solid, 1.4); wa = o.copy(); carved(wa, [[(u, t), (v, t), (v, e), (u, e)] for (t, e), js in W_ for u, v in zip(js, js[1:])], F_, GREY, seed=1, gap=.30, round_=2.3, wob=.20, gain=1.52, bed=.07, relief=1.05, own=.14); m = blur(np.asarray(edge(hard), f32).reshape(H, W), 2.0); far = sm(up(blur(grey.astype(f32) * zone + gr * zone, 2.2)), .10, .55); m = sm(m, .30, .70) * far; o = (o * (1 - m[..., None]) + wa * m[..., None]).astype(f32)
    # ---- broken arches, windows high up, the pillars left and right
    st = grey & ~zone & ~box(80, 100, 145, 115); st = closed(st, 1); tall = box(68, 50, 81, 118) | box(239, 60, 256, 118) | box(262, 107, 286, 142); st = np.where(tall, blur(closed(st, 2).astype(f32) , 1.7) > .47, st & (blur(st.astype(f32), 1.1) > .30)) & ~((xx > 249) & (xx < 262)); tw = box(136, 0, 153, 5) | box(144, 0, 184, 26) & ~((xx < 149) & (yy > 12) & (yy < 18)) | box(153, 0, 191, 10); st &= ~tw; near_ = box(35, 10, 81, 162) | box(241, 48, 290, 146); rough(o, rgb, st & ~near_, GREY, 3, .9, 1.62, 1.2); F2 = field(rgb, gr, 1.0)
    fr = np.zeros((H, W, 3), f32) + V(.004, .004, .004); F3 = field(rgb, gr, 3.2); side_wall(fr, F3, True); side_wall(fr, F3, False); seen = ((grey | gr) & near_).astype(f32); vis = sm(up(blur(seen, 4.6)), .07, .40) * sm(up(blur(near_.astype(f32), .5)), .3, .7)
    fl = lambda *z: up(blur(sum(box(*q) for q in z).clip(0, 1).astype(f32), 3.0)); vis = np.maximum(vis, .50 * fl((47, 40, 80, 144), (241, 57, 276, 142)) * sm(up(blur(near_.astype(f32), .5)), .3, .7)); b = Brush(); [bough(b, q, w_, 300 + k) for k, (q, w_) in enumerate(BOUGHS)]; fr = b.onto(fr * vis[..., None], 1.2).astype(f32); o = np.where((GX < 81)[..., None] | (GX > 241)[..., None] & (GY > 48)[..., None], np.maximum(o * (1 - sm(vis, 0, .1))[..., None], fr), o).astype(f32)
    carved(o, [[(x + (.42 if x > np.mean([q[0] for q in z]) else -.42), y + (.38 if y > np.mean([q[1] for q in z]) else -.38)) for x, y in z] for z in TOWER], field(rgb, gr, .5), GREY, seed=90, gap=.0, round_=.8, wob=.10, bed=.02, gain=1.5, relief=1.1)
    js = Brush(); J = [(103.8, 20, 104, 30), (117.4, 20, 117.6, 29), (112, 5, 118, 5.4)] + [(212.6, 17.4, 229, 17.8), (228, 18, 228.4, 27)]; [js.line([(u, v), ((u + p) / 2 + .2, (v + q) / 2 + .2), (p, q)], .55, V(.02, .02, .02), .75) for u, v, p, q in J]; o = js.onto(o, 1.6).astype(f32)
    # ---- red earth
    o = red_earth(o, rgb, red, st | box(35, 100, 58, 146) | box(70, 100, 81, 116), 104)
    # ---- moss in the joints, creeper, the bush with its red blossom
    mo = gr & (yy < 158); mm = up(blur(mo.astype(f32), 1.0)); o = (o * (1 - .60 * sm(mm, .25, .7))[..., None] + V(.012, .030, .003) * sm(mm, .2, .6)[..., None]).astype(f32); big = mo & (blur(mo.astype(f32), 1.6) > .42); o = ivy(rgb, big, 21, (.80, 1.40), 1.0, ((.110, .330, .010), (.290, .430, .040)), .55, 1.05, 105)(o, .6); o = ivy(rgb, mo & ~big, 22, (.50, .85), 1.0, ((.110, .310, .010), (.270, .400, .040)), .5, 1.0, 105)(o, .35)
    fl = box(80, 73, 111, 108) & (r > 90) & (g < r * .55) & (yy < 106); flowers(o, rgb, fl, 5, (.55, .85)); b = Brush(); [b.oval(x + .5, y + .5, .32, .30, V(.95, .34, .06)) for y, x in zip(*np.where(fl & (r > 170)))]; o = b.onto(o)
    for n in (27,): finish(None, web, n, o, {}, light=dict(ambient=.84, lights=[[160, 120, 120, .16]])); front(f'{web}/handdrawn/room{n}/fg.png'); from lift_light import lift; lift(web, n)       # rooms 21, 23 and 24 shared this picture in the original; they have lanes of their own now: paint_lanes.py
if __name__ == '__main__': main()
