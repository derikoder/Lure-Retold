#!/usr/bin/env python3
"""Usage: paint_castle_wall.py <web_dir> [--trace out.png]    Paints Room 13 (Castle Wall) by daylight. The courses and joints of the wall are traced from the original."""
from yard_kit import *
import well_kit as wk
import farm_kit as fk
F = lambda *p: (lambda x: float(np.interp(x, [a for a, _ in p], [b for _, b in p])))
LB = [F((0, 51.8), (130, 51.8), (173, 53)), F((0, 64.5), (320, 64.5)), F((0, 78.5), (30, 78), (75, 77), (105, 77), (130, 76), (185, 75.5)), F((0, 92), (35, 91.5), (75, 90.5), (100, 89), (120, 88.5), (150, 87.5), (197, 86.2)), F((0, 105), (30, 104.5), (55, 103.5), (80, 102.5), (100, 101.5), (120, 100), (155, 98.5), (197, 96.4)), F((0, 119.5), (28, 118.5), (45, 116.5), (70, 115), (107, 113), (120, 112), (140, 110.5), (155, 109), (200, 106.8)), F((0, 132.5), (30, 131), (55, 129.5), (76, 128), (110, 124.5), (130, 122.5), (142, 121.5), (160, 119.5), (200, 117)), F((0, 146.5), (30, 144.5), (62, 141.5), (76, 140.5), (108, 136.5), (140, 133), (160, 130.5), (200, 127)), F((0, 160.5), (25, 157), (45, 154), (65, 152), (106, 150), (160, 141), (200, 138))]
LJ = [((31, 58.5, 66.5, 99.5, 130, 150, 173.4, 185),), ((30.4, 34.6, 54, 71.6, 90.4, 110.6, 130, 150, 162, 176.6, 192),), ((-6, 4.4, 22.6, 46.4, 64, 80.6, 98.2, 116.4, 127.2, 134.4, 149.8, 167.4, 182.6, 197),), ((-4, 11, 32.6, 55.6, 73.6, 91, 108.6, 126.6, 141, 158.6, 174.6, 188.6, 197),), ((-14, .8, 19.6, 26, 44.6, 63.2, 80, 99, 117, 133, 150.6, 167, 181, 197)), ((-6, 14.4, 35.4, 54.6, 78, 104, 124, 141.6, 158.6, 175.4, 197)), ((-10, 6.4, 24.8, 46.6, 66.2, 78, 92, 110, 136, 150.4, 167.2, 181)), ((-6, 14.6, 36.6, 56.6, 78, 92, 110, 141, 160, 181, 197))]
EX = 241                                                         # the outer corner of the castle wall, from top to bottom
RB = [F((EX, 44.1), (320, 45)), F((EX, 53.4), (320, 52.8)), F((EX, 64.6), (290, 63.5), (320, 63)), F((EX, 76.4), (270, 75.5), (290, 74.5), (320, 73.3)), F((EX, 87.5), (270, 85.5), (300, 84.3), (320, 83.2)), F((EX, 98.5), (258, 96.8), (290, 95), (320, 93.4)), F((EX, 109.7), (265, 107.5), (285, 106), (310, 104), (320, 103.3)), F((EX, 121), (275, 118.5), (290, 117.3), (310, 114.8), (320, 113.6)), F((EX, 133), (270, 129.6), (288, 127.5), (308, 125.6), (320, 123)), F((EX, 142.6), (260, 138.8), (285, 135.5), (300, 133.2), (320, 131))]
RJ = [(259.6, 277.6, 294.4, 309, 326), (250.4, 269, 288, 305.4, 322), (260.4, 277.4, 295.6, 308.4, 326), (250.6, 268.6, 287.6, 302.6, 322), (259.6, 277.2, 294.2, 310.2, 328), (252.6, 271.2, 286.4, 300.4, 314.4, 330), (260, 275.4, 292.2, 308.4, 316.4, 332), (250.4, 267.4, 283.6, 299.4, 310, 326), (259, 276, 290.4, 308.6, 326)]
# above the eye (y 53) the courses fall away from the nearest corner on both sides, less and less towards the ledge
UB = [F((224, l), (EX, m), (320, q)) for l, m, q in ((-1, -3.2, 2.4), (9.4, 7.0, 11.6), (19.8, 17.6, 21.7), (30.2, 28.6, 31.7), (39.8, 38.6, 40.2))]; 
UJ = [(259.6, 272, 277, 294.2, 311.6, 318, 332), (253.6, 271.6, 286.6, 304, 311.6, 326), (249.8, 259.6, 271.6, 276, 294.6, 311.6, 316, 332), (254, 271.6, 277, 286.6, 301.6, 311.6, 326)]; UL = [(224, 237.4), (224, 232), (224, 232), (224, 232.4)]
TB = [F((130, y + 54 * a), (184, y), (189, y + .1), (224, y + 35 * b)) for y, a, b in ((-4.6, .115, .125), (1.2, .105, .115), (6.7, .092, .098), (13.4, .076, .082), (19.8, .060, .068), (26.2, .058, .078), (32.9, .049, .052), (39.8, .030, .026), (45.8, .017, .022))]
TJ = [(130, 140, 148.5, 166, 181, 199, 213, 224), (130, 141, 148.5, 166, 181, 197.4, 208.4, 217.4, 224), (130, 139, 148.5, 155.8, 166, 175.3, 184.4, 190, 204, 214.4, 224), (130, 137, 148.5, 156, 166, 172.4, 182.6, 188.6, 193.6, 203.4, 210, 224), (130, 137, 144.5, 155, 167.5, 181.6, 190.4, 203.6, 217.4, 224), (130, 137, 149, 163.4, 176.3, 182.6, 190, 199.6, 209.8, 224), (130, 138, 147.5, 157.3, 172.3, 180.8, 189.8, 204.8, 215.2, 224), (130, 137, 143.6, 154.2, 167, 181, 189.4, 198.8, 208.4, 213.4, 224)]
SB = [F((197, l), (EX, q)) for l, q in ((64.4, 64.6), (75.5, 76.4), (86.2, 87.5), (96.4, 98.5), (106.8, 109.7), (117, 121), (127, 133), (138, 142.6))]; SJ = [(197, 203.6, 218.6, 232), (197, 209, 224.6, 232), (197, 203.6, 216.6, 232.4), (197, 209, 224.6, 233), (197, 201.6, 216, 233.4), (197, 213, 233.4), (197, 221, 233.4)]
def laid(beds, joints):
    out = []
    for f, g, runs in zip(beds, beds[1:], joints):
        for js in runs if isinstance(runs[0], tuple) else (runs,): out += [[(a, f(a)), (b, f(b)), (b, g(b)), (a, g(a))] for a, b in zip(js, js[1:])]
    return out
def quoins(left, right, ends, joints, d=5.):
    """the stones that go round the outer corner, face by face; each is drawn d past the edge, on its own slope"""
    on = lambda f, s: f(EX) + (f(EX) - f(EX - s * 8)) * d / 8
    return [[(a, f(a)), (EX + d, on(f, 1)), (EX + d, on(g, 1)), (a, g(a))] for f, g, a in zip(left, left[1:], ends)], [[(EX - d, on(f, -1)), (q[0], f(q[0])), (q[0], g(q[0])), (EX - d, on(g, -1))] for f, g, q in zip(right, right[1:], joints)]
FL = [lambda x: 44.1, lambda x: 53.4]
POSTS = [((183.0, 158.6), (184.8, 188.6), 3.1), ((223.4, 149.6), (223.8, 181.6), 3.1), ((260.0, 142.6), (260.6, 173.4), 2.9), ((292.8, 135.6), (292.6, 165.6), 3.1)]
RAILS = [((224, 158.6), (260.4, 150.2), 2.7), ((260.4, 150.2), (292.8, 142.4), 2.6), ((292.8, 142.4), (322, 142.6), 2.5), ((168, 191.4), (184.6, 180.4), 2.6), ((184.6, 180), (223.8, 173.4), 2.6), ((223.8, 173.4), (260.6, 163.6), 2.7), ((260.6, 163.4), (292.6, 158.2), 2.6), ((292.6, 158.2), (322, 160.6), 2.4), ((162, 193.4), (182.8, 167.8), 2.3), ((184.4, 165.6), (210.4, 182.8), 2.1), ((136.6, 175.8), (149.6, 193.4), 2.5)]
CART = ((0, (.020, .010, .003)), (.25, (.225, .125, .025)), (.5, (.430, .280, .060)), (.75, (.600, .440, .130)), (1, (.780, .620, .270)))
WOOD = ((0, (.010, .005, .002)), (.25, (.120, .078, .042)), (.5, (.260, .165, .080)), (.75, (.450, .290, .110)), (1, (.640, .430, .170)))
def main():
    from paint_rooms import original
    from sprite_finish import sheet
    from hall_cast import grow
    web = sys.argv[1]; rgb = original(web, 13)[1].copy(); rgb[19:39, 233:EX] = np.median(rgb[19:39, 225:233].reshape(-1, 3), 0); rgb[53:76, 130:150] = rgb[53:76, 150:170]; rgb[19:39, EX:257] = rgb[19:39, 280:300].reshape(-1, 3).mean(0); a = rgb.astype(int); r, g, bl = a[..., 0], a[..., 1], a[..., 2]; yy, xx = np.mgrid[0:192, 0:320]; box = lambda x0, y0, x1, y1: (xx >= x0) & (xx < x1) & (yy >= y0) & (yy < y1)
    Lw, Rw, Uw, Tw, Sw = laid(LB, LJ), laid(RB, RJ), laid(UB, UJ), laid(TB, TJ), laid(SB, SJ); Q1, Q2 = [u + v for u, v in zip(quoins(FL + SB, RB, [227, 227] + [q[-1] for q in SJ], RJ), quoins(UB, UB, [q[-1] for q in UL], UJ))]; Uw += laid(UB, UL); Dk = [[(185, 53), (206, 53), (206, 64.4), (185, 64.4)], [(206, 53), (227, 53), (227, 64.4), (206, 64.4)], [(188, 64.6), (197, 64.6), (197, 75.5), (188, 75.5)]]
    if '--trace' in sys.argv: return show(rgb, Lw + Rw + Uw + Tw + Sw + Q1 + Q2 + Dk, sys.argv[sys.argv.index('--trace') + 1], (0, 0, 320, 162), 6)
    moss = (g > r * 1.03) & (g > bl * 1.6) & ((yy > 50) | box(256, 24, 264, 35) | box(199, 19, 207, 28)); straw = (r > 95) & (r > bl * 2) & box(108, 104, 232, 158); st = ~moss & ~straw & ((r - g < 34) & (r > 18)); y0 = lum_(rgb.astype(f32) / 255); pink = st & (bl * 1.0 > r * .72) & (r > 70) & (((yy > 51) | (xx > 130)) & (yy < 160)); zone = st & box(0, 53, 320, 158) & (y0 > .05); ST = own_ramp(rgb, zone & ((y0 < .30) | (bl > r * .76)), 8, 1.40); oliv = st & (bl < r * .62) & (r > 45) & box(150, 60, 320, 130); mort = tuple(np.median(rgb[oliv], 0) / 255 * 1.45) if oliv.any() else (.22, .19, .11); print('mortar', np.round(mort, 2))
    # ---- sky, far wall and trees
    o = np.zeros((H, W, 3), f32) + V(.05, .045, .03); tree = ((yy < 52) & (xx < 131) | box(0, 52, 18, 78)); far = box(70, 34, 80, 52) | box(80, 24, 92, 52) | box(98, 44, 112, 52); sky = tree & (bl > r * .95) & (r > 110); w = sky.astype(f32); sk = np.stack([up(blur(rgb[..., j] / 255 * w, 5) / (blur(w, 5) + 1e-3)) for j in range(3)], -1); m = sm(up(blur(tree.astype(f32), .4)), .4, .6)[..., None]; cl = tex(N2, GX / 40, GY / 22, .8); o = (o * (1 - m) + sk * (1 + .05 * cl)[..., None] * m).astype(f32); tinted(o, rgb, tree & ~sky, None, .10, .8, .5, 1, kuwa=3); roof = box(0, 71, 15, 76) & (r > bl + 40); tinted(o, rgb, roof, 'h', .1, .4, 1., 2)
    R_ = np.random.default_rng(13); b = Brush(); P = [(x, y) for y, x in zip(*np.where(tree & ~sky & ~far & ~roof & (yy < 53)))] * 2; R_.shuffle(P)
    for x, y in P:
        c = rgb[y, x] / 255 * R_.uniform(.55, 1.55); z = R_.uniform(.45, .95); t = R_.uniform(0, 6.28); u, v = np.cos(t) * z, np.sin(t) * z; px, py = x + R_.uniform(0, 1), y + R_.uniform(0, 1); b.poly([(px - u, py - v), (px - v * .55, py + u * .55), (px + u, py + v), (px + v * .55, py - u * .55)], np.clip(c, 0, 1))
    for y, x in zip(*np.where(sky & (yy < 50))): z = R_.uniform(.35, .7); b.oval(x + R_.uniform(.2, .8), y + R_.uniform(.2, .8), z, z * .8, np.clip(rgb[y, x] / 255 * R_.uniform(.9, 1.08), 0, 1), a=.85)
    o = b.onto(o)
    # ---- the wall, course by course
    b = Brush(); b.poly([(130, -1), (321, -1), (321, 134), (240, 143), (107, 152), (0, 162), (0, 78), (30, 77), (30, 52), (130, 52)], V(*mort) * .42); k_ = np.asarray(b.im, f32)[..., 3:] / 255; o = b.onto(o, 1); o = (o * (1 + k_ * (.26 * tex(N3, GX / 22, GY / 22, 1.0) + .20 * tex(N1, GX / 22, GY / 22, 2.0))[..., None])).astype(f32); li = field(rgb, moss | straw, 1.2); K_ = dict(gap=.34, round_=2.7, wob=.42, rough=.78, own=.30, bed=.1, mortar=mort, relief=.85)
    rub = [[(u, v), (u + 6.4, v), (u + 6.4, v + 4.8), (u, v + 4.8)] for k, v in enumerate(np.arange(52, 77, 5)) for u in ((18, 24.6) if k % 2 else (17, 21, 27.4))]; carved(o, rub, li * 0 + .085, ST, seed=9, **{**K_, 'round_': 1.2, 'gap': .2})
    for P_, s_ in ((Tw, 1), (Uw, 2), (Sw, 3), (Lw, 4), (Rw, 5), (Dk, 6)): carved(o, fk.worn(P_, s_), li, ST, seed=s_, **({**K_, 'round_': 1.5, 'gap': .26} if s_ == 1 else K_))
    o = wk.corner(o, Q1, Q2, EX, lambda t_, P_: carved(t_, fk.worn(P_, 8, tilt=.3), li, ST, seed=8, **K_))
    for q, l in (([(125, 46.8), (178, 46.8), (178, 53), (125, 53)], None), ([(178, 46.0), (227, 47.4), (227, 52), (178, 52)], None), ([(185.4, 53), (221.6, 53), (219.6, 57.8), (187, 57.8)], None), ([(190.4, 60), (218, 60), (215, 64), (191.6, 64)], None), ([(222, 39.4), (322, 40.6), (322, 42.8), (222, 41.4)], None), ([(222, 41.6), (322, 43.0), (322, 45), (222, 43.8)], None)): under(o, [(x, y + 1.5) for x, y in q], .75, .4); carved(o, [q], li, ST, seed=int(q[0][0]), **{**K_, 'gap': .10, 'round_': 1.1, 'rough': .4})
    for x, y1 in ((272.0, 33.4), (312.2, 36)): under(o, [(x - .1, -1), (x + 1.0, -1), (x + 1.0, y1), (x - .1, y1)], .92, .18); plank(o, [(x + 5.4, -2), (x + 1.2, -2), (x + 1.2, y1), (x + 5.4, y1)], ST, .30, int(x), grainy=.6)
    wall_ = up(blur((((yy > 52) | (xx > 131)) & (yy < 158)).astype(f32), .5))[..., None]; h_ = hold(o, rgb, moss | straw, 1.1, .75, 1.8, .01); o = (o * (1 - wall_) + h_ * wall_).astype(f32)
    # the tint of every stone and joint as the original has it: greyish pink blocks, olive joints and shade
    w = (~moss & ~straw & ~(box(158, 102, 233, 152) & (r > bl * 1.9)) & (y0 > .10) & ((yy > 52) | (xx > 131))).astype(f32); wide = lambda z: blur(z * w, 1.0) + .03 * blur(z * w, 7) + 1e-5; l0 = wide(y0); ch = np.stack([up(wide(rgb[..., j] / 255) / l0) for j in range(3)], -1); ly = lum_(o)[..., None]; tn = ly * ch; tn = tn * (ly / (lum_(tn)[..., None] + 1e-4)); o = (o * (1 - .92 * wall_) + np.clip(tn, 0, 1) * .92 * wall_).astype(f32)
    wk.niche(o, ST); wk.arris(o, EX, 43 if '--oldedge' not in sys.argv else 0, 143)
    e = GX - EX + .30 * tex(N1, GX / 22, GY / 22, 1.0) + .14 * tex(N3, GX / 22, GY / 22, 1.0); up_ = (GY > 2) & (GY < 40); mean = lambda m: np.array([np.median(o[..., j][m]) for j in range(3)], f32); lr = np.log(mean(up_ & (e > .6) & (e < 7)) / mean(up_ & (e < -.6) & (e > -7))); f = np.where(e < 0, .5 * sm(e, -10, 1.5), -.5 * sm(-e, -10, 1.5)).astype(f32) + .10 * tex(N2, GX / 30, GY / 26, 1.) * np.exp(-(e / 8) ** 2); up2 = sm(-GY, -42.6, -41.6)      # above the ledge the wall turns gently, as in the original: the shade fades over a few stones instead of ending at a line
    o = (o * np.exp((f * up2)[..., None] * lr)).astype(f32); wk.perched(o, ST)
    # ---- the ground
    base = F((0, 160), (15, 157.6), (30, 157), (45, 154.6), (60, 152.4), (75, 151), (110, 150.4), (165, 146), (190, 143.4), (238, 142.6), (260, 139), (285, 136), (300, 133.6), (320, 130.6)); line = np.array([base(x) for x in np.arange(320) + .5]); ground = yy + .5 > line[None] - .4; dark = (r < 78) & (r - bl < 52) & (g <= r) & box(130, 134, 320, 192) & ~box(150, 134, 236, 152); fence = grow(dark | ((r > 95) & (g > 58) & box(130, 134, 320, 192) & grow(dark, 1)), 0); hay = straw | box(110, 122, 164, 157) & (r > 90) & (r > bl * 2)
    o = earth(o, rgb, ground & ~fence & ~hay, 10, .06, 1.0, 1.0); L_ = np.interp(GX, np.arange(320) + .5, line); e = sm(GY - L_ + .5 * tex(N3, GX / 22, GY / 22, .8), -.5, .5)
    area = ground.astype(f32); full = earth(np.zeros_like(o), np.where((ground & ~fence & ~hay)[..., None], rgb, 0), ground & ~fence & ~hay, 10, .06); wt = (ground & ~fence & ~hay).astype(f32); fc = np.stack([blur(rgb[..., j].astype(f32) * wt, 3) / (blur(wt, 3) + 1e-3) for j in range(3)], -1); clean = np.where((ground & ~fence & ~hay)[..., None], rgb, fc); full = earth(np.zeros_like(o), clean, grow(ground, 3), 10, .06); o = o * (1 - e[..., None]) + full * e[..., None]
    grass = ground & ~hay & (clean[..., 1] > clean[..., 0] * .98) & (clean[..., 1] > clean[..., 2] * 1.5); b = Brush()
    for y, x in zip(*np.where(grass)):
        c = clean[y, x] / 255
        for _ in range(2 if y < 165 else 3): px, py = x + R_.uniform(0, 1), y + R_.uniform(.2, 1.1); l = R_.uniform(.7, 1.6) * (.7 + (y - 130) / 90); q = R_.normal(0, .5); b.poly([(px - .15, py), (px + q, py - l), (px + .15, py)], np.clip(c * R_.uniform(.6, 1.5), 0, 1))
    o = b.onto(o)
    wk.basin(o, ST, mort); wk.head(o, ST); film = wk.frames(o); wk.water(o); b = Brush()
    for y, x in zip(*np.where(grass & box(74, 149, 109, 155))):
        for _ in range(3): px, py = x + R_.uniform(0, 1), y + R_.uniform(.2, 1.1); q = R_.normal(0, .5); b.poly([(px - .15, py), (px + q, py - R_.uniform(.9, 2.0)), (px + .15, py)], np.clip(clean[y, x] / 255 * R_.uniform(.6, 1.5), 0, 1))
    o = b.onto(o)
    # moss: hanging from the joints, in tufts
    pt = [(x + .5, y + .5, np.clip(g[y, x] / 78, .4, 1.2)) for y, x in zip(*np.where(moss & ~ground & ~box(85, 118, 101, 128) & ~box(160, 136, 214, 148)))]; o = blades(o, pt, 1, 3, (.4, 1.4), .5, ((.170, .235, .040), (.235, .270, .055)), True, .18); o = blades(o, pt, 2, 2, (.3, .7), .8, ((.200, .270, .050), (.270, .300, .070)), False, .20)
    # ---- hay
    o = fk.stack(o)
    # ---- the cart
    o = fk.front_bale(fk.cart(o, CART)); b = Brush()
    for y, x in zip(*np.where(moss & box(162, 138, 184, 148))):
        for _ in range(5): px, py = x + R_.uniform(-.3, 1.3), y + R_.uniform(.6, 2.6); q = R_.normal(0, .5); b.poly([(px - .16, py), (px + q, py - R_.uniform(.9, 2.0)), (px + .16, py)], np.clip(V(.17, .24, .045) * R_.uniform(.5, 1.3), 0, 1))
    for _ in range(170): px, py = (R_.uniform(188, 209), R_.uniform(144.5, 149.4)) if R_.random() < .55 else (R_.uniform(163, 186), R_.uniform(149.6, 156)); t = R_.normal(.12, .30); l = R_.uniform(1.2, 3.6); b.line([(px, py + .16), (px + l * np.cos(t), py + l * np.sin(t) + .16)], .22, V(.08, .035, .01)); b.line([(px, py), (px + l * np.cos(t), py + l * np.sin(t))], .20, V(.62, .46, .13) * R_.uniform(.6, 1.2))
    o = b.onto(o)
    # ---- the fence in front of us
    for u, v, w in RAILS: under(o, [(u[0], u[1] + 1.6), (v[0], v[1] + 1.6), (v[0], v[1] + 3.2), (u[0], u[1] + 3.2)], .25, .8); plank(o, bar(u, v, w), WOOD, .30, int(u[0] + u[1]), chamfer=.6)
    for u, v, w in POSTS: under(o, [(v[0] - 2.6, v[1] - 1), (v[0] + 3, v[1] - 1), (v[0] + 2.4, v[1] + 1), (v[0] - 2, v[1] + 1)], .6, .8); plank(o, bar(u, v, w), WOOD, .30, int(u[0]), chamfer=.7); plank(o, bar((u[0] + w * .32, u[1] + .2), ((u[0] + v[0]) / 2 + w * .32, (u[1] + v[1]) / 2 + 3), .75), WOOD, .72, int(u[0]) + 1)
    fi = lambda q, k: (sheet(f'{web}/assets/room13/sprites/{q}.png', k), None); finish(None, web, 13, o, {'sprite_0463': (fk.goat(), None), 'sprite_0464': (film, None)}, light=dict(ambient=.95, lights=[]))
if __name__ == '__main__': main()
