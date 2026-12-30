"""Things of the road outside the castle (room 13): bales of straw as solid blocks, the tipped cart, and worn, uneven wall stones."""
from yard_kit import *
def worn(polys, seed=1, k=1.0, tilt=1.0):
    """no two stones alike: every traced block keeps its place, but its corners are knocked off by different amounts, its sides lean and bulge a little"""
    out = []
    for i, p in enumerate(polys):
        r = np.random.default_rng(seed * 1009 + i); p = np.array(p, f32); m = p.mean(0); h = min(np.ptp(p[:, 0]), np.ptp(p[:, 1])); z = k * min(h / 12, 1.); p = p + (m - p) / np.abs(m - p).max(0) * np.abs(r.normal(0, .20, p.shape)) * z * tilt; q = []; n = len(p)
        for j in range(n):
            a, b, c = p[j - 1], p[j], p[(j + 1) % n]; la, lc = np.hypot(*(a - b)), np.hypot(*(c - b)); ca, cc = min(r.uniform(.5, 3.0) * z, la * .4), min(r.uniform(.4, 2.2) * z, lc * .4)
            if abs((c - b)[0]) > abs((c - b)[1]): ca, cc = cc, ca * 1.25
            u, v = b + (a - b) / la * ca, b + (c - b) / lc * cc; q += [u, (u + v) / 2 * .42 + b * .58, v]; w = p[(j + 1) % n]; e = (w - b) / max(lc, .1); mid = (b + w) / 2; nn = V(-e[1], e[0]); nn = nn if nn @ (mid - m) > 0 else -nn; q.append(mid + nn * r.uniform(.05, .45) * z)
        out.append([tuple(t) for t in q])
    return out
HAY = ((0, (.040, .018, .004)), (.25, (.235, .125, .018)), (.5, (.450, .290, .045)), (.75, (.620, .455, .125)), (1, (.760, .620, .270)))
def bale(o, front, side, top, seed, straps=(.38, .80), lum=.62):
    """a truss of straw, trodden into a block and tied by hand: three faces, but no straight line and no sharp corner; pinched where the straw ropes hold it. front, side, top: corners (upper left, upper right, lower right, lower left)"""
    r = np.random.default_rng(seed); al = np.array(list(front) + list(side) + list(top), f32); c0, hf = (al.max(0) + al.min(0)) / 2, np.ptp(al, 0) / 2; ph = r.uniform(0, 6.28, 8)
    def warp(p):
        q = (p - c0) / hf; k = 1 - .15 * np.clip(q[0] ** 2 * q[1] ** 2, 0, 1.4) + .035 * (1 - min(abs(q[0]), 1) ** 2); x, y = p
        return V(c0[0] + (x - c0[0]) * k + .42 * np.sin(y * .55 + ph[0]) + .22 * np.sin(y * 1.5 + ph[1]), c0[1] + (y - c0[1]) * k + .40 * np.sin(x * .42 + ph[2]) + .26 * np.sin(x * 1.1 + ph[3]) + .55 * max(0, 1 - q[0] ** 2) * (q[1] < 0))
    def P(f, u, v):
        a, b, c, d = (V(*z) for z in f); p = (1 - u) * ((1 - v) * a + v * d) + u * ((1 - v) * b + v * c)
        if f is not side: n = sum(np.exp(-((u - s_) / .055) ** 2) for s_ in straps); p = p + V(0, .75 * n * (1 - v) if f is top else -.55 * n * v ** 3)
        return tuple(warp(p))
    col = lambda l: ramp(np.array([[l]], f32), HAY)[0, 0]; b = Brush(); E_ = np.linspace(0, 1, 14)
    for f, l in ((top, .74), (side, .26), (front, .50)): b.poly([P(f, t, 0) for t in E_] + [P(f, 1, t) for t in E_] + [P(f, t, 1) for t in E_[::-1]] + [P(f, 0, t) for t in E_[::-1]], col(l * lum * 1.1))
    size = lambda f: abs(sum(a[0] * c[1] - c[0] * a[1] for a, c in zip(f, list(f[1:]) + [f[0]]))) / 2
    def straw(f, l, n, long_, along):
        w = np.hypot(*(V(*f[1]) - V(*f[0]))); hh = max(np.hypot(*(V(*f[3]) - V(*f[0]))), 1)
        for u, v in r.uniform(0, 1, (int(size(f) * n), 2)):
            pinch = min(abs(u - s_) for s_ in straps) * w if along else 9; patch = 1 + .20 * np.sin(u * 7 + ph[4]) * np.sin(v * 5 + ph[5]) + .12 * np.sin(u * 15 + v * 11 + ph[6]); t = l * r.uniform(.42, 1.55) * patch * (1 - .55 * np.exp(-(pinch / .9) ** 2)) * (1 - .34 * np.exp(-(1 - v) * 7) * (f is not top) - .16 * np.exp(-u * 12) * along)
            d = r.uniform(.5, long_); g = r.normal(0, .26 if along else 1.2); b.line([P(f, u, v), P(f, min(u + d * np.cos(g) / w, 1.03), float(np.clip(v + d * np.sin(g) / hh, -.05, 1.05)))], r.uniform(.11, .24), col(np.clip(t * lum * 1.35, 0, 1)))
    straw(side, .33, 14, 1.3, False); straw(top, .95, 14, 3.0, True); straw(front, .74, 16, 3.4, True)
    for f, u0, v0, u1, v1, out in ((front, 0, 0, 1, 0, 0), (top, 0, 0, 1, 0, -1), (front, 0, 0, 0, 1, 0), (front, 1, 0, 1, 1, 1), (side, 0, 0, 0, 1, 2), (front, 0, 1, 1, 1, 3), (top, 0, 0, 0, 1, -1)):      # ends of straw sticking out all round
        n = int(np.hypot(*(V(*P(f, u1, v1)) - V(*P(f, u0, v0)))) * 6)
        for _ in range(n):
            k = r.random(); p = P(f, u0 + (u1 - u0) * k, v0 + (v1 - v0) * k); t = {0: r.uniform(0, 6.28), -1: r.normal(-1.57, .9), 1: r.normal(0, .8), 2: r.normal(3.14, .8), 3: r.normal(1.2, .7)}[out]; z = r.uniform(.3, .9) if r.random() < .84 else r.uniform(1.0, 2.2); e = (p[0] + z * np.cos(t), p[1] + z * np.sin(t)); b.line([p, ((p[0] + e[0]) / 2 + r.normal(0, .12), (p[1] + e[1]) / 2 + r.normal(0, .12)), (e[0], e[1] + .12 * z)], r.uniform(.11, .19), col(np.clip(r.uniform(.30, .95) * (.55 if out == 2 else 1) * lum * 1.25, 0, 1)))
    for s_ in straps:                                                                                                                          # ropes of twisted straw
        j = r.normal(0, .02, 3); path = [P(top, s_ + j[0] * (1 - t), t) for t in np.linspace(0, 1, 5)] + [P(front, s_ + j[1] * np.sin(t * 3), t) for t in np.linspace(.08, 1, 10)]; b.line([(x + .22, y + .12) for x, y in path], 1.05, V(.07, .034, .008), a=.62); b.line(path, .66, V(.30, .19, .055)); L_ = np.array(path)
        for a, c in zip(L_, L_[1:]):
            for t in np.arange(0, 1, .42 / max(np.hypot(*(c - a)), .4)): p = a + (c - a) * t; b.line([(p[0] - .28, p[1] + .14), (p[0] + .28, p[1] - .14)], .17, V(.60, .44, .16) * r.uniform(.75, 1.1))
    return b.onto(o)
def stack(o):
    under(o, [(108, 147), (137, 150), (138, 153), (117, 154), (109, 149.5)], .62, 1.1); under(o, [(106, 126), (112, 125), (112, 149), (105, 149)], .40, 1.6); under(o, [(136, 126.5), (139.4, 128), (139.4, 142), (136, 142)], .45, .9)
    o = bale(o, [(117.2, 139.6), (137.8, 138.4), (137.6, 150.2), (117.4, 152.2)], [(110.6, 136.6), (117.2, 139.6), (117.4, 152.2), (110.6, 148.4)], [(110.6, 136.6), (131.6, 135.6), (137.8, 138.4), (117.2, 139.6)], 1, (.33, .76), .68)
    under(o, [(111.8, 136.8), (118, 139.2), (137, 138.2), (137, 140.4), (118, 141.6), (111.8, 138.8)], .60, .45)
    return bale(o, [(118.4, 127.0), (138.0, 126.6), (137.3, 138.9), (117.6, 139.9)], [(111.6, 124.0), (118.4, 127.0), (117.6, 139.9), (111.2, 136.8)], [(111.6, 124.0), (132.2, 123.6), (138.0, 126.6), (118.4, 127.0)], 2, (.40, .74), .74)
def front_bale(o):
    under(o, [(133, 150), (142, 153.6), (165, 152), (166.4, 155.4), (144, 158.2), (134, 154.4)], .62, 1.0); under(o, [(133.6, 139.5), (137, 139), (137, 153), (133.6, 151)], .5, .8)
    return bale(o, [(142.2, 142.0), (165.2, 140.4), (164.8, 154.4), (142.6, 156.4)], [(135.4, 139.0), (142.2, 142.0), (142.6, 156.4), (135.6, 152.8)], [(135.4, 139.0), (158.8, 137.6), (165.2, 140.4), (142.2, 142.0)], 3, (.27, .70), .70)
AXLE = V(32.2, 6.2)                                                                                                                             # from the far hub to the near one
def wheel(o, c, G, U, lum, seed, spokes=10, turn=.25):
    """a wheel seen from the side, standing on the ground: G and U: its level and its upright radius on the picture, so rim, spokes and hub are foreshortened together. We look at its outer face; the thickness of the rim shows behind it, on the left, and inside it on the right"""
    c, G, U = V(*c), V(*G), V(*U); back = -AXLE / 32.2 * 2.0; at = lambda t, k=1., d=0.: tuple(c + G * np.cos(t) * k + U * np.sin(t) * k + back * d); T = np.linspace(0, 2 * np.pi, 73); D, M, Lt = V(.105, .055, .018), V(.430, .285, .060) * lum, V(.700, .520, .170) * lum; b = Brush(); r = np.random.default_rng(seed)
    for t, u in zip(T, T[1:]):
        b.poly([at(t, 1, 1), at(u, 1, 1), at(u, .87, 1), at(t, .87, 1)], D * .8); b.poly([at(t, 1), at(u, 1), at(u, 1, 1), at(t, 1, 1)], D * (1.25 + .9 * np.sin(t) + .5 * np.cos(t + 2.2)) * 1.1); b.poly([at(t, .87), at(u, .87), at(u, .87, 1), at(t, .87, 1)], D * (1.3 - .7 * np.sin(t)))
    for i in range(6): t = turn * .4 + i * np.pi / 3; b.line([at(t, 1), at(t, 1, 1)], .22, D * .4)
    for i in range(spokes):
        t = turn + i * 2 * np.pi / spokes; a, e = at(t, .10, .5), at(t, .90, .45); n = V(-(e[1] - a[1]), e[0] - a[0]); n = n / np.hypot(*n); w0, w1 = .82, .56; q = lambda p, w: tuple(V(*p) + n * w); b.poly([q(a, w0 + .16), q(e, w1 + .16), q(e, -w1 - .16), q(a, -w0 - .16)], D * .7); b.poly([q(a, w0), q(e, w1), q(e, -w1), q(a, -w0)], M * r.uniform(.85, 1.05)); s_ = 1 if n @ V(-.5, -.8) > 0 else -1; b.line([q(a, s_ * w0 * .5), q(e, s_ * w1 * .5)], .28, Lt * .9)
    for t, u in zip(T, T[1:]):
        f = 1 + .16 * np.sin(t) - .10 * np.cos(t); g = f * (1 + .07 * np.sin(t * 6 + seed)); b.poly([at(t, 1), at(u + .01, 1), at(u + .01, .87), at(t, .87)], M * g); b.poly([at(t, .985), at(u + .01, .985), at(u + .01, .955), at(t, .955)], Lt * g); b.poly([at(t, .895), at(u + .01, .895), at(u + .01, .87), at(t, .87)], M * .55)
    for i in range(6): t = turn * .4 + i * np.pi / 3; b.line([at(t, 1), at(t, .87)], .24, D * .6)
    for k, (z, q_) in enumerate(((.175, D * .8), (.155, M * .8))):
        for d in np.linspace(.9, -.9, 12): p = [tuple(V(*at(t, z, d))) for t in T[::4]]; b.poly(p, q_ * (1 + .25 * (d < -.1)))
    for z, d, q_ in ((.150, -.95, Lt * .82), (.085, -.95, D * .9), (.066, -1.25, M * .9), (.040, -1.3, Lt * .7)): b.poly([at(t, z, d) for t in T[::4]], q_)
    a_ = np.asarray(b.im, f32)[..., 3:] / 255; n = b.onto(o); return (n * (1 + .10 * grain(seed, 1.2, 2.4)[..., None] * a_)).astype(f32)
def cart(o, R):
    """a two-wheeled cart tipped forward on its shafts. The shafts run on as the two sides of the bed; the boards lie between them; front edge, back edge and axle run the same way"""
    mixp = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t); FF, FN, RF, RN = (163.6, 134.4), (189.4, 140.2), (205.4, 114.6), (231.2, 119.6)
    under(o, [(174, 150), (190, 143), (212, 139), (233, 140.5), (232, 145), (212, 148.4), (186, 150.6)], .68, 1.5)
    under(o, [(176, 108), (186, 104.0), (196, 112), (198, 122), (178, 126)], .32, 1.6); o = wheel(o, (187.4, 120.8), (8.7, -1.45), (.35, -16.0), .76, 3)
    plank(o, bar((146.5, 142.5), (205.8, 113.2), 2.3, 2.9), R, .50, 21, chamfer=.6)                                                          # far shaft and far side
    b = Brush(); b.poly([FF, RF, RN, (229, 126), (212, 135.5), (190.4, 144.6)], V(.050, .028, .012)); o = b.onto(o, 1)                     # the dark under and behind the boards
    cut = np.array([0, .165, .33, .50, .665, .83, 1]); r = np.random.default_rng(4)
    for i in range(6):
        a, c = cut[i] + .008, cut[i + 1] - .008; j = r.uniform(-.008, .008); p, q = mixp(mixp(FF, FN, a), mixp(RF, RN, a), j), mixp(mixp(FF, FN, c), mixp(RF, RN, c), j); u, w = mixp(RF, RN, a), mixp(RF, RN, c)
        plank(o, [p, q, (q[0] + .3, q[1] + 2.0), (p[0] + .3, p[1] + 2.0)], R, .26, 40 + i, chamfer=.3); plank(o, [p, q, w, u], R, (.46, .60, .52, .64, .55, .60)[i], 30 + i, chamfer=.5)
    s = [(163.6, 132.0), (163.8, 135.0), (205.8, 115.2), (205.6, 111.8)]; under(o, [s[1], s[2], (s[2][0] + 1, s[2][1] + 2), (s[1][0] + 1.4, s[1][1] + 1.8)], .55, .5); plank(o, s, R, .36, 22, chamfer=.5)     # inner face of the far side
    under(o, [(172, 152), (214, 131.8), (214, 134), (174, 154)], .55, .6); under(o, [mixp(FF, FN, .9), (187, 140), (229, 118.4), (228, 117)], .40, .5); plank(o, bar((169.8, 150.6), (231.4, 119.0), 3.7, 4.1), R, .66, 23, chamfer=.7)   # near shaft and near side
    under(o, [(207, 120), (213, 111), (214, 142), (209, 138)], .35, .9); return wheel(o, (219.8, 127.2), (9.0, -1.5), (.4, -16.9), 1.0, 4)
FUR = ((0, (.085, .070, .062)), (.25, (.270, .235, .212)), (.5, (.450, .400, .365)), (.75, (.625, .565, .520)), (1, (.760, .695, .645)))
def goat(n=4, Z=16):
    """the grazing goat, 32 x 28 game pixels a frame, in the pose, place and colours of the original: lean back, long legs with cloven hooves, short coat, head in the grass. Frames: head up a little, down, down with the jaw to one side, chewing"""
    x, y = np.meshgrid((np.arange(32 * Z) + .5) / Z, (np.arange(28 * Z) + .5) / Z); x, y = x.astype(f32), y.astype(f32); sheets = []; nz = lambda s_, k: (lambda a: a / a.std())(blur(np.random.default_rng(s_).normal(0, 1, x.shape).astype(f32), k)); n1, n2 = nz(1, Z * .5), nz(2, Z * .12)
    def shape(p):
        im = Image.new('L', (32 * Z, 28 * Z)); ImageDraw.Draw(im).polygon([(a * Z, b * Z) for a, b in p], fill=255); return blur(np.asarray(im, f32) / 255, Z * .16)
    def smooth(p, k=3):
        p = np.array(p, f32)
        for _ in range(k): q = np.roll(p, -1, 0); p = np.stack([p * .75 + q * .25, p * .25 + q * .75], 1).reshape(-1, 2)
        return p
    def limb(pts, ws):
        best = np.full(x.shape, -9., f32)
        for (a, w0), (c, w1) in zip(zip(pts, ws), zip(pts[1:], ws[1:])): a, c = V(*a), V(*c); v = c - a; t = np.clip(((x - a[0]) * v[0] + (y - a[1]) * v[1]) / (v @ v), 0, 1); best = np.maximum(best, w0 + (w1 - w0) * t - np.hypot(x - a[0] - t * v[0], y - a[1] - t * v[1]))
        return best
    for f in range(n):
        dy = (0, 1., 1., .1)[f]; jaw = (0, -.55, -.1, -.45)[f]; r = np.random.default_rng(7); C = np.zeros(x.shape + (3,), f32); A = np.zeros(x.shape, f32)
        def put(m, h, lum, dark=None, coat=0, flow=None):
            nonlocal C, A
            gy, gx = np.gradient(blur((h + .012 * n1 + .012 * n2).astype(f32), Z * .10), 1. / Z); k = 1 / np.sqrt(1 + gx * gx + gy * gy); sh = np.clip((gx * .42 + gy * .72 + .56) * k / .56, 0, 1.22); L = lum * (.34 + .66 * sh) * (1 + .018 * n1 + .025 * n2)
            if dark is not None: L = L * dark
            if coat:
                im = Image.new('L', (32 * Z, 28 * Z), 128); d = ImageDraw.Draw(im); ys, xs = np.where(m > .5); pick = r.integers(0, len(ys), coat)
                for a, c in zip(xs[pick], ys[pick]): u, v = flow(a / Z, c / Z); q = np.hypot(u, v) + 1e-3; l = r.uniform(.6, 1.5) * Z; d.line([(a, c), (a + u / q * l, c + v / q * l)], fill=int(np.clip(128 + r.normal(0, 52), 10, 246)), width=4)
                L = L * (1 + .42 * (blur(np.asarray(im, f32), 1.4) / 128 - 1))
            C = C * (1 - m[..., None]) + ramp(np.clip(L, 0, 1), FUR) * m[..., None]; A = np.maximum(A, m)
        rod = lambda q, w: np.sqrt(np.clip(np.clip(q, 0, w) * (2 * w - np.clip(q, 0, w)), 0, 99)); mk = lambda q: sm(q, -.07, .07)
        def leg(pts, ws, lum, top, join=0.):
            q = limb(pts, ws); put(mk(q) * (sm(y, pts[0][1], pts[0][1] + join) if join else 1), rod(q, .8), lum, mix(top, 1, sm(y, pts[0][1] + 1.5, pts[0][1] + 7))); e = V(*pts[-1]); hf = shape([(e[0] - .62, e[1] - .55), (e[0] + .42, e[1] - .6), (e[0] + 1.05, e[1] + .62), (e[0] - .55, e[1] + .62)]); put(sm(hf, .3, .7), .4 * hf, .30, 1 - .6 * np.exp(-((x - e[0] - .28) / .10) ** 2))
        leg([(7.2, 9.5), (6.7, 14), (6.7, 18.8), (7.4, 20.6), (7.6, 22.3)], [1.5, .72, .62, .60, .42], .50, .42); leg([(15.2, 11), (15.4, 15.5), (15.5, 19), (15.5, 22.4), (15.7, 24.3)], [1.6, .80, .62, .50, .44], .52, .30)                     # far legs
        q = shape(smooth([(4.2, 9), (9, 7.5), (17, 10), (17.2, 13.6), (15.2, 14.6), (13.2, 13.2), (10.6, 13.6), (8.2, 12.6), (6.4, 12.9), (4.6, 12.2)], 2)); put(sm(q, .3, .7), .9 * blur(q, Z * .8), .215)            # shade under the belly and chest
        nk = dy * .8; b_ = smooth([(.9, 6.6), (1.2, 3.6), (3.2, 1.2), (6, .1), (9.5, .2), (13, 1.2), (16, 3.0), (18, 6), (19.9, 9.6), (21.2, 14 + nk * .6), (22.1, 18.8 + nk), (20.6, 20.4 + nk), (18.4, 19 + nk), (17.4, 16 + nk * .6), (16.2, 13), (14.0, 11.6), (11.6, 12.4), (10.2, 10.4), (8.2, 8.7), (6.2, 8.9), (4.9, 11.2), (3.0, 13.2), (1.7, 11.4)]); m = shape(b_); in_ = blur(np.clip(m, 0, 1), Z * 1.15); g = lambda a, c, u, v, z: z * np.exp(-((x - a) / u) ** 2 - ((y - c) / v) ** 2)
        ribs = .05 * np.sin(x * 4.2 + y * .5) * np.exp(-((x - 9) / 2.4) ** 2 - ((y - 5) / 2.4) ** 2); put(sm(m, .3, .7), 3.0 * np.clip(in_ * 2 - 1, 0, 1) ** .6 + g(4.0, 7.2, 2.0, 3.0, .7) + g(13.0, 6.6, 1.9, 3.2, .7) - g(8.6, 7.4, 1.6, 1.4, .5) + ribs, .86, 1 - .42 * np.exp(-((x - 8) / 2.4) ** 2 - ((y - 9.2) / 1.5) ** 2) - .30 * np.exp(-((x - 14.8) / 1.6) ** 2 - ((y - 12.2) / 1.2) ** 2) - .22 * sm(x + .35 * y, 23.6, 27.2) * (y > 9), 1700, lambda a, c: (-.55 + .1 * a if a < 15 else .35, .75))
        leg([(3.1, 8.2), (2.85, 12.6), (2.75, 18.4), (3.55, 20.3), (3.7, 22.3)], [1.7, 1.0, .68, .62, .44], .84, 1., 4.6); leg([(12.2, 8), (11.85, 12.8), (11.6, 17), (11.6, 22), (11.75, 24.3)], [1.7, 1.05, .74, .52, .46], .86, 1., 5.)                 # near legs, growing out of thigh and shoulder
        q = limb([(1.5, 4.6), (.6, 6.0), (.7, 7.6)], [.55, .50, .12]); put(mk(q), rod(q, .5), .62)                                                                                                                                                                                            # tail
        hy = lambda p: [(a, c + dy) for a, c in p]
        for pts, ws, lu in (([(18.9, 19.7), (17.7, 20.2), (16.8, 21.0)], [.5, .66, .14], .60), ([(21.6, 19.2), (22.9, 19.1), (24.0, 19.6)], [.5, .62, .14], .70)): q = limb(hy(pts), ws); put(mk(q), .8 * rod(q, .6), lu, 1 - .45 * sm(q, .22, .5))                                      # ears
        hd = shape(smooth([(18.5, 18.4 + dy), (20.5, 17.3 + dy), (22.4, 18.6 + dy), (22.5, 21 + dy), (21.7, 23.2 + dy), (21.5 + jaw * .4, 25.4 + dy), (21.2 + jaw * .7, 26.8 + dy * .9), (19.2 + jaw, 26.7 + dy * .9), (18.9 + jaw * .7, 25.0 + dy), (19.0, 23.0 + dy), (18.3, 21.0 + dy)], 2)); ih = blur(hd, Z * .5); ey = lambda a, c: np.hypot((x - a) / .50, (y - c - dy) / .44)
        dk = 1 - .42 * sm(ey(19.35, 21.0), 1.05, .35) - .36 * sm(ey(21.85, 20.9), 1.0, .35) + .05 * np.exp(-((x - 19.35) / .7) ** 2 - ((y - dy - 20.25) / .28) ** 2) - .30 * np.exp(-((x - 19.0) / .35) ** 2 - ((y - dy - 22.8) / 1.0) ** 2) - .26 * np.exp(-((x - 21.9) / .35) ** 2 - ((y - dy - 22.8) / 1.0) ** 2) - .62 * np.exp(-((x - 19.75 - jaw * .8) / .28) ** 2 - ((y - 25.7 - dy) / .22) ** 2) - .58 * np.exp(-((x - 20.9 - jaw * .8) / .26) ** 2 - ((y - 25.7 - dy) / .22) ** 2) - .34 * sm(y - dy, 24.4, 25.6) - .20 * np.exp(-((y - dy - 18.4) / .5) ** 2)
        put(sm(hd, .3, .7), 1.5 * np.clip(ih * 2 - 1, 0, 1) ** .6 + .35 * np.exp(-((x - 20.6) / .6) ** 2) * ih, .93, np.clip(dk, .08, 1.1), 260, lambda a, c: (.05, .8))
        gl = np.exp(-((x - 19.2) / .13) ** 2 - ((y - 20.85 - dy) / .13) ** 2); C = C + .04 * gl[..., None]; k = Z // 4; d_ = lambda z: z.reshape(112, k, 128, k, -1).mean((1, 3)); al_ = d_(A); sheets.append(np.dstack([d_(C * A[..., None]) / np.maximum(al_, 1e-3), al_]))
    return np.clip(np.concatenate(sheets, 1), 0, 1).astype(f32)
