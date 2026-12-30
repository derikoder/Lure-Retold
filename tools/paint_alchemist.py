#!/usr/bin/env python3
"""Usage: paint_alchemist.py <web_dir>    Paints Room 30 (the room with the apparatus): lamplight on dark timbers, the chimney with its stone hearth, floor boards that run away to one point, the work table. Boards, posts and light are traced from the original."""
from room_kit import *
WOOD = ramp_of([(28, 2, 0), (40, 8, 0), (56, 16, 0), (73, 28, 8), (85, 36, 12), (97, 52, 20), (109, 73, 32), (117, 81, 40)])
SOOT = ((0, (.006, .006, .006)), (.12, (.075, .075, .076)), (.26, (.165, .165, .168)), (.42, (.290, .290, .295)), (.65, (.44, .44, .445)), (1, (.66, .66, .66)))
VP = (144.5, 62.); FL = (-1.02, -.93, -.84, -.757, -.681, -.605, -.499, -.424, -.349, -.270, -.198, -.125, -.050, .045, .125, .200, .275, .355, .430, .510, .600, .740, .889, 1.04)      # the joints of the floor, measured
def still(web, frames=range(45)):
    """the still, frame by frame: glass, copper pipes and stands drawn once; the coloured liquid, the swelling in the pipe and the smoke follow the original's pixels"""
    a = np.asarray(Image.open(f'{web}/assets/room30/sprites/0423.png').convert('RGBA')).astype(int); Z = 16; w, h = 48, 32; X, Y = 145, 94; out = []; yy, xx = np.mgrid[0:h * Z, 0:w * Z].astype(f32); gx, gy = xx / Z + X, yy / Z + Y; big = lambda m, s: blur(np.repeat(np.repeat(m.astype(f32), Z, 0), Z, 1), s * Z)
    def over(d, col, al): al = al[..., None]; n = al + d[..., 3:] * (1 - al); d[..., :3] = np.where(n > 1e-4, (np.array(col, f32) * al + d[..., :3] * d[..., 3:] * (1 - al)) / np.maximum(n, 1e-4), 0); d[..., 3:] = n
    def seg(p, r):
        d = np.full(gx.shape, 99., f32); q = curve_(p)
        for (x0, y0), (x1, y1) in zip(q, q[1:]): t = np.clip(((gx - x0) * (x1 - x0) + (gy - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2 + 1e-6), 0, 1); d = np.minimum(d, np.hypot(gx - x0 - t * (x1 - x0), gy - y0 - t * (y1 - y0)))
        return r - d
    from paint_blackfriars import curve
    curve_ = lambda p: curve(p, 8) if len(p) > 2 else np.array(p, float); cu = [seg([(158.8, 120.6), (158.7, 117.6), (157, 115.2), (154.4, 114.4), (152.8, 115.4), (152.4, 118)], .62), seg([(174, 112.4), (171.8, 113.2), (170.2, 115.4), (169.4, 118), (169.3, 121)], .62)]
    el = lambda cx, cy, rx, ry: (1 - np.hypot((gx - cx) / rx, (gy - cy) / ry)) * min(rx, ry); box = lambda x0, y0, x1, y1: np.minimum(np.minimum(gx - x0, x1 - gx), np.minimum(gy - y0, y1 - gy))
    flask = np.maximum(el(176.2, 121.2, 4.2, 4.0), box(175.3, 115.4, 177.4, 118.4)); bulb = np.maximum(el(176.6, 112.8, 3.1, 3.0), box(176.0, 109, 177.2, 110.6)); rec = np.maximum(el(152.7, 121.4, 2.3, 2.2), box(152.0, 117.2, 153.5, 120)); tubes = np.maximum.reduce([box(x - .9, 117.6, x + .9, 125.8) for x in (161.4, 164.4, 167.3)]); tubes = np.maximum(tubes, box(158.4, 120.9, 169.8, 122.3)); tap = np.maximum(seg([(179.6, 121.2), (182.8, 120.5)], .5), seg([(181.6, 119.2), (181.6, 121)], .38)); glass = np.maximum.reduce([flask, bulb, rec, tubes])
    memo = {}
    def seg_(p, r):
        k = (tuple(p), r)
        if k not in memo: memo[k] = seg(p, r)
        return memo[k]
    for f in frames:
        q = a[:, f * w:(f + 1) * w]; op = q[..., 3] > 127; r, g, b_ = q[..., 0], q[..., 1], q[..., 2]; blue = op & (b_ > r + 25) & (b_ > g); green = op & (g > r + 20) & (g > b_ + 20); brown = op & (r > b_ + 15); smoke = op & (np.abs(r - b_) < 10) & (np.mgrid[0:h, 0:w][0] < 15); b0 = a[:, :w]; smoke &= ~(b0[..., 3] > 127); d = np.zeros((h * Z, w * Z, 4), f32)
        over(d, (.05, .052, .054), .62 * sm(glass, 0, .12))
        for m, s in ((closed(np.pad(blue, 2), 1)[2:-2, 2:-2], .55), (green, .40)):
            if m.any(): c = q[m][:, :3].mean(0) / 255; cm = [blur(q[..., k] / 255. * (m & op), 1.) / (blur((m & op).astype(f32), 1.) + 1e-3) for k in range(3)]; C_ = np.dstack([big(z, .5) for z in cm]); over(d, C_ * 1.0, sm(big(m, s), .30, .55) * sm(glass, .10, .30))
        fl = sm(gy, 121.6, 121.9) * sm(rec, .25, .45); over(d, (.02, .30, .03), fl * .85); over(d, (.10, .11, .115), sm(gy, 123.6, 123.9) * sm(flask, .25, .45) * .5); over(d, (.02, .24, .02), sm(el(174.4, 124.4, 1.0, .5), 0, .3) * .8)
        rim = sm(glass, 0, .10) * sm(glass, .52, .26); over(d, np.dstack([.21 + .14 * sm(gx + gy, 280, 300)] * 3), rim * .95)
        for p, rr, l in (([(173.4, 121.6), (173.6, 119.6), (175, 118.6)], .34, .42), ([(174.6, 112.6), (174.9, 111.6), (175.9, 110.9)], .30, .38), ([(177.4, 124), (179, 122.8), (179.4, 121)], .28, .34), ([(178.7, 113.6), (178, 114.8), (177, 115.2)], .24, .30), ([(151.3, 121.6), (151.6, 120.4)], .24, .36), ([(160.9, 118.4), (160.9, 125)], .17, .32), ([(163.9, 118.4), (163.9, 125)], .17, .32), ([(166.8, 118.4), (166.8, 125)], .17, .32)): over(d, (l, l, l * 1.01), sm(seg_(p, rr), 0, .16) * .9)
        over(d, (.19, .19, .195), sm(tap, 0, .14)); over(d, (.40, .40, .40), sm(seg_([(179.8, 121), (182.6, 120.3)], .16), 0, .10) * .8)
        for p, rr in (([(147.6, 115.8), (147.6, 124.6)], .42), ([(145.4, 117.2), (151.8, 117.6)], .42), ([(166.5, 112.6), (166.5, 117)], .36), ([(165.4, 117), (168.2, 117)], .36)): s_ = seg_(p, rr); over(d, np.clip((.12 + .26 * sm(s_, .05, rr))[..., None] * np.ones(3, f32), 0, 1), sm(s_, 0, .12))
        bulge = np.where(brown & ~(b0[..., 0] > b0[..., 2] + 15), 1., 0.)
        for k, s_ in enumerate(cu): over(d, (.035, .012, .004), sm(s_ + .22, 0, .14)); l = .55 + .55 * sm(s_, .10, .5); over(d, np.array([.34, .175, .055], f32) * l[..., None], sm(s_, 0, .12)); over(d, (.66, .44, .18), sm(s_, .42, .60) * (.30 if k else .65))
        if bulge.any(): m = big(brown & (np.mgrid[0:h, 0:w][1] > 22), .55); over(d, np.array([.36, .185, .06], f32) * (.55 + .6 * sm(m, .4, .95))[..., None], sm(m, .38, .56))
        if smoke.any(): m = big(smoke, .95); l = np.dstack([big(np.where(smoke, r, 0), 1.0) / 255 / (big(smoke, 1.0) + .02)] * 3); over(d, np.clip(l * 1.25, 0, .4), np.clip(m * 1.5, 0, 1) * .85 * (1 + .12 * np.sin(gx * 2.1 + f) * np.sin(gy * 1.7)).clip(0, 1))
        z = d.reshape(h * K, Z // K, w * K, Z // K, 4); al = z[..., 3:].mean((1, 3)); rgb_ = (z[..., :3] * z[..., 3:]).mean((1, 3)) / np.maximum(al, 1e-4); out.append(np.dstack([rgb_, al]))
    return np.concatenate(out, 1)
def chunk(web, i): return still(web, range(i * 9, i * 9 + 9))
def main():
    from paint_rooms import original
    web = sys.argv[1]; pool = ProcessPoolExecutor(5); whole = lambda js: (lambda: np.concatenate([j.result() for j in js], 1)); job = lambda name, k, seed: (lambda q: (lambda: q) if q is not None else whole([pool.submit(chunk, web, i) for i in range(5)]) if name == '0423' else pool.submit(small, web, 30, name, k, .03, seed).result)(kept(web, 30, name)); s1, s2 = job('0423', 45, 3), job('0424', 2, 4); rgb = original(web, 30)[1]; a = rgb.astype(int); grey = (a.max(-1) - a.min(-1) < 10) & (a.sum(-1) > 40); o = np.zeros((H, W, 3), f32) + V(.004, .003, .003); S_ = lambda *k, **z: band(o, rgb, *k, **z)
    # ---- ceiling, beams, posts
    for k, (t, b) in enumerate(((22.8, 27), (27.9, 31.2), (31.4, 34.6), (34.9, 37.4))): S_(84, 212, [(0, t)], [(0, b)], WOOD, seed=k, r=2.6, gain=1.05)
    S_(58, 92, [(58, 28.6), (75, 31.6), (92, 38.2)], [(58, 37.6), (75, 39.8), (92, 44)], WOOD, seed=7, spread=.18); S_(202, 236, [(202, 38.4), (219, 31.6), (236, 29)], [(202, 44), (219, 39.6), (236, 37.6)], WOOD, seed=8, spread=.18)
    S_(98, 120, [(0, 38.6)], [(0, 45)], WOOD, seed=9); S_(173, 195, [(0, 38.6)], [(0, 45)], WOOD, seed=10)
    for k, (y0, y1, l, r) in enumerate(((36, 143, [(36, 50.4), (60, 48), (85, 46), (143, 46)], [(0, 57.1)]), (40, 101, [(40, 92), (62, 89.6), (80, 89), (101, 91.6)], [(0, 99.8)]), (41, 112, [(41, 195)], [(41, 201), (60, 204.2), (80, 206), (95, 206.6), (112, 203)]), (40, 156, [(40, 238), (120, 238), (156, 239)], [(40, 245), (70, 247.4), (85, 248.8), (120, 248.4), (156, 247)]))): S_(y0, y1, l, r, WOOD, seed=20 + k, vert=True, r=2.6, spread=.14, grainy=1.25)
    # ---- the sloping rail on its two legs
    for k, (y0, y1, l, r) in enumerate(((75, 121, [(75, 212.8), (92, 213.4), (121, 214.8)], [(75, 215), (95, 218.4), (110, 218.8), (121, 216.4)]), (81, 130, [(81, 230), (105, 229.8), (130, 228.6)], [(81, 232.4), (92, 233.8), (108, 232.8), (130, 230)]))): S_(y0, y1, l, r, WOOD, seed=30 + k, vert=True, r=2.)
    S_(200.5, 238, [(200, 68), (210, 69.6), (222, 72.8), (232, 76.6), (238, 81.6)], [(200, 72), (210, 74.6), (222, 78.6), (232, 82.2), (238, 84.6)], WOOD, seed=33, r=1.6, spread=.16)
    # ---- chimney breast: frame, limewashed panel, mantel
    P = np.zeros((192, 320), bool); P[45:69, 126:167] = True; tinted(o, rgb, P, None, .07, .95, 1.1, 3, relief=.5)
    S_(120.6, 127, [(0, 38)], [(0, 69.5)], WOOD, seed=40, grainy=0); S_(38, 70, [(0, 120.8)], [(0, 126.6)], WOOD, seed=41, vert=True); S_(38, 70, [(0, 166.2)], [(0, 172.2)], WOOD, seed=42, vert=True); S_(121, 172, [(0, 37.8)], [(0, 41)], WOOD, seed=43); S_(126.6, 166.2, [(0, 41)], [(0, 45.6)], WOOD, seed=44)
    under(o, [(126.6, 45.6), (166.2, 45.6), (166.2, 46.4), (126.6, 46.4)], .6, .5); under(o, [(126.6, 45.6), (127.4, 45.6), (127.4, 69), (126.6, 69)], .5, .5)
    # ---- the hearth: stones round a black mouth, the firedogs, the ledge
    ST = [[(x, t + .3 * np.sin(x * 1.7)), (x1, t + .3 * np.sin(x1 * 1.7)), (x1 + .2, e + .3 * np.sin(x1 * 2.3 + t)), (x - .1, e + .3 * np.sin(x * 2.3 + t))] for t, e, js in ((74.4, 78.2, (129.8, 133.6, 138.6, 142.6, 146.4, 151.4, 155, 160, 163)), (78.4, 82.2, (129.8, 134.2, 139.8, 146.4, 149.4, 153.8, 159.7, 163)), (82.5, 86.6, (129.8, 136.9, 143, 150.6, 158.4, 163))) for x, x1 in zip(js, js[1:])] + [[(133.6, 86.8), (138.4, 86.8), (137, 88.8), (133.6, 89.4)], [(154.4, 86.8), (159.6, 86.8), (159.6, 89.4), (156, 88.8)]]
    ST += [[(l, t), (r + d, t + .1), (r - d, e), (l, e - .1)] for t, e, d in ((86.8, 90, .2), (90.3, 93.8, -.2), (94.1, 97.8, .15), (98.1, 101.7, -.15), (102, 105, .1)) for l, r in ((129.8, 133.8), (159.6, 163))]; carved(o, ST, field(rgb, ~grey, 1.3), SOOT, seed=5, gap=.12, round_=1.1, wob=.22, rough=.9, own=.2, bed=.2, gain=1.5)
    for k, (l, r) in enumerate((((123.8), (129.9)), ((162.9), (169)))): S_(74, 115, [(0, l)], [(0, r)], WOOD, seed=45 + k, vert=True, r=2.)
    under(o, [(120, 73.6), (173, 73.6), (173, 75.6), (120, 75.6)], .8, .6); S_(119.8, 173.2, [(0, 68.9)], [(0, 74.1)], WOOD, seed=48, spread=.16)
    b = Brush(); rod(b, [(140.4, 100.4), (152.8, 100.4)], .55, SOOT, .62)
    for x in (140, 153.4): rod(b, [(x, 98.6), (x, 103.6)], .9, SOOT, 1.0); rod(b, [(x - 2.2, 100.2), (x + 1.4, 100.2)], .55, SOOT, .7); rod(b, [(x - 1.6, 104.2), (x, 102.8), (x + 1.6, 104.2)], .6, SOOT, .55)
    o[:] = b.onto(o, 1.0)
    for x in (140, 153.4): ball(o, x, 98.2, .8, .8, SOOT, .9)
    b = Brush(); b.poly([(135, 105.2), (161.6, 105.2), (160.4, 107.8), (155, 109.2), (147, 109.2), (138, 107.6)], V(1, 1, 1)); m = np.asarray(b.im, f32)[..., 3] / 255; L = up(blur(np.where(grey & (YY > 104) & (YY < 110), lum_(rgb / 255.), 0), .9)); q = ramp(np.clip(L * 2.1 * (1 + .2 * tex(N3, GX / 22, GY / 22, 1.)) + .02, 0, 1), SOOT); o[:] = o * (1 - m[..., None]) + q * m[..., None]
    # ---- the floor: every joint where the original has it
    hid = grey | area([(135, 128.6), (199, 128.6), (209, 143), (207, 151), (136, 151)]) | area([(140, 149), (147, 149), (147, 168), (140, 168)]) | area([(191, 149), (201, 149), (201, 168), (191, 168)]) | area([(206, 140), (248, 140), (248, 170), (206, 170)]) | area([(95.6, 98), (102, 98), (102, 168), (95.6, 168)])
    for k, (m0, m1) in enumerate(zip(FL, FL[1:])): f = lambda m: [(114, VP[0] + m * (114 - VP[1])), (164, VP[0] + m * (164 - VP[1]))]; S_(114, 163, f(m0), f(m1), WOOD, seed=50 + k, vert=True, hide=hid, r=2.4, gain=1.08, gap=.22, spread=.4, lit=.10)
    b = Brush(); b.poly([(140, 152), (200, 152), (214, 146), (243, 152), (236, 163), (205, 160), (190, 161), (150, 161)], V(0, 0, 0), .0); o[:] = b.onto(o, 2)
    lit = o.copy()
    for k, (m0, m1) in enumerate(zip(FL, FL[1:])): f = lambda m: [(114, VP[0] + m * (114 - VP[1])), (170, VP[0] + m * (170 - VP[1]))]; band(lit, rgb, 114, 168, f(m0), f(m1), WOOD, seed=50 + k, vert=True, tone=.25, gap=.22, lit=.10)
    LAY = o.copy()
    # ---- the work table
    b = Brush(); b.poly([(137, 141), (204.6, 141), (201, 149.6), (142, 149.6)], V(.006, .004, .004)); o[:] = b.onto(o, 1)
    for k, (y0, y1, l, r) in enumerate(((148.6, 167.8, [(148, 139.8), (156, 141), (168, 141)], [(148, 143.4), (156, 144.2), (168, 145.4)]), (148.6, 167.8, [(148, 193), (168, 194)], [(148, 196.8), (168, 197.8)]))): S_(y0, y1, l, r, WOOD, seed=70 + k, vert=True, hide=grey, r=2., floor_=.01)
    S_(141, 200, [(0, 146.6)], [(0, 150.2)], WOOD, seed=72, r=2.4); T_ = [(138, 129), (197.4, 129), (204.6, 142.4), (203, 144.4), (136, 144.4), (136, 140), (137.2, 133)]
    for k, (t, e) in enumerate(((128.9, 131.7), (131.7, 134.8), (134.8, 137.7), (137.7, 144.6))): S_(135.8, 205, [(0, t)], [(135, e), (160, e if k < 3 else 142.8), (205, e if k < 3 else 143.8)], WOOD, seed=74 + k, hide=grey, r=2.6, clip=T_ if k == 3 else [(138, 128.6), (197.4, 128.6), (202, 138), (136.4, 138)], gain=1.04)
    b = Brush(); G = lambda p, w, l=.9: rod(b, p, w, SOOT, l)
    G([(147.6, 124.2), (147.6, 134)], .62); G([(152.6, 130), (152.6, 133.8)], .6, 1.05); b.oval(148.8, 134.4, 3.9, .75, ramp(np.array(.10), SOOT)); b.oval(148.8, 134.1, 3.7, .62, ramp(np.array(.42), SOOT)); b.oval(147.2, 133.9, 1.6, .28, ramp(np.array(.8), SOOT)); G([(151, 134.6), (154.8, 134.6)], .5, .6)
    G([(166.6, 126), (166.6, 132)], .62, .75); b.oval(166.2, 132.4, 3.4, .72, ramp(np.array(.09), SOOT)); b.oval(166.2, 132.1, 3.2, .6, ramp(np.array(.36), SOOT)); b.oval(165.4, 131.9, 1.2, .3, ramp(np.array(.85), SOOT))
    G([(174.4, 126.4), (173.6, 130), (172.4, 134.4)], .7); G([(178.0, 126.4), (179.2, 131), (180.6, 134.4)], .7, .8); G([(173.8, 126.6), (178.8, 126.6)], .5, .8); G([(199.5, 157), (199.5, 166.6)], .5, .55); o[:] = b.onto(o, .8)
    # ---- the bench with the irons lying on it
    b = Brush(); b.poly([(209, 149), (239, 149), (239, 163.6), (212, 163.6)], V(.006, .004, .004)); o[:] = b.onto(o, 1); hb = grey
    S_(149, 167.6, [(149, 207.8), (160, 208.4), (167.6, 211)], [(149, 213), (158, 212.4), (163, 213.4), (167.6, 217)], WOOD, seed=80, vert=True, hide=hb); S_(207, 243, [(0, 140.9)], [(0, 144.6)], WOOD, seed=81, hide=hb, r=2.2); S_(207, 243, [(0, 144.6)], [(207, 149.6), (243, 148.4)], WOOD, seed=82, hide=hb, r=2.2)
    b = Brush(); [rod(b, [(217 + 1.35 * k, 143.4), (217.7 + 1.35 * k, 145.2)], .5, SOOT, .7) for k in range(12)]; rod(b, [(216.4, 143.2), (234, 143.2)], .5, SOOT, 1.0); rod(b, [(217.6, 145.3), (235, 145.3)], .45, SOOT, .7); rod(b, [(213, 140.4), (217, 144.6), (221.4, 151.2)], .8, SOOT, 1.0); rod(b, [(229.2, 140.4), (233, 144.4), (238.4, 150.4)], .8, SOOT, 1.0); o[:] = b.onto(o, .9)
    # ---- the door frame, nearest to us
    b = Brush(); b.poly([(57, 101), (102, 101), (102, 167), (96, 167), (96, 105.2), (64, 105.2), (64, 167), (57, 167)], V(.008, .004, .003)); o[:] = b.onto(o, 1)
    S_(105, 167, [(0, 61)], [(0, 64)], WOOD, seed=90, vert=True, r=3.); S_(101, 167, [(0, 99)], [(0, 102)], WOOD, seed=91, vert=True, r=3.); S_(60, 102, [(0, 98.9)], [(0, 101.4)], WOOD, seed=92, r=3.)
    finish(None, web, 30, o, {'sprite_0423': (s1(), None), 'sprite_0424': (s2(), None), 'sprite_2718': (door_light(web, 30, '2718', 6, (66, 125), o, rgb, lit=np.where((np.minimum(np.abs(o - LAY), 1).max(-1) > .004)[..., None], o, lit)), None)}, light=dict(ambient=.84, lights=[[150, 130, 120, .16]]))
if __name__ == '__main__': main()
