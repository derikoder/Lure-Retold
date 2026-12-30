"""Things of Room 12 (Magpie Courtyard): cobbles in rings traced from the original, old uneven brick, the door with its notice, the boarded window, the well."""
from shop_things import *
from yard_kit import *
from inn_things import IRON, iron_, curve_
from room_kit import band
from hall_cast import grow
BRK = ramp_of([(14, 7, 3), (42, 21, 8), (74, 40, 15), (104, 60, 26), (134, 84, 44), (166, 116, 76)])
CX, CY = 150., 113.
# the rings, from the outside in: how far each joint lies left, right, below and above the middle (measured in the original)
AL = np.array([123, 113, 103, 95, 85, 76.5, 68, 60, 51.5, 44, 37, 30, 24, 18], f32); AR = np.array([104, 96, 88, 80, 73, 66, 58, 50.5, 43, 36, 29, 22.5, 17], f32); AR = np.r_[112, AR].astype(f32)
BB = np.array([92, 83, 74.5, 63.5, 56.5, 49, 42.5, 35.5, 29.5, 25.5, 20, 15.5, 11, 7], f32); BT = np.array([38, 33, 28, 25.5, 23, 20.5, 18, 15.5, 13, 10.5, 8, 6, 4.5, 3], f32)
def rings(rgb, ch, region, skip):
    """follows the dark joints between the rings of cobbles, then the short joints across each ring; returns the outline of every cobble"""
    N = len(AL); n = 1500; th = np.linspace(-.02, 2 * np.pi - .02, n); ct, st = np.cos(th), np.sin(th); idx = np.arange(N)
    def at(rho, t=None):
        c, s = (ct, st) if t is None else (np.cos(t), np.sin(t)); return CX + np.where(c < 0, np.interp(rho, idx, AL), np.interp(rho, idx, AR)) * c, CY + np.where(s > 0, np.interp(rho, idx, BB), np.interp(rho, idx, BT)) * s
    l = lum_(ch / 255.); w = (~skip & region).astype(f32); loc = blur(l * w, 3.) / (blur(w, 3.) + .02); v = np.where(w > 0, np.clip(l / (loc + .03), 0, 1.6), .8).astype(f32); rim_ = grow(region, 1) & ~region; v = np.where(rim_, .05, np.where(region, v, 1.1)).astype(f32); v = blur(v, .45)
    def look(x, y):
        x, y = np.clip(x - .5, 0, 318.9), np.clip(y - .5, 0, 190.9); i, j = x.astype(int), y.astype(int); fx, fy = x - i, y - j; return (v[j, i] * (1 - fx) + v[j, i + 1] * fx) * (1 - fy) + (v[j + 1, i] * (1 - fx) + v[j + 1, i + 1] * fx) * fy
    off = np.linspace(-.40, .40, 33); J = []
    for k in range(N):
        C = np.stack([look(*at(k + d)) for d in off], 1) + .5 * off[None] ** 2; D = C[0].copy(); B = np.zeros((n, len(off)), int); pen = 26. * (off[:, None] - off[None]) ** 2 * 6
        for i in range(1, n): q = D[:, None] + pen; B[i] = q.argmin(0); D = C[i] + q.min(0)
        p = np.zeros(n, int); p[-1] = D.argmin()
        for i in range(n - 1, 0, -1): p[i - 1] = B[i, p[i]]
        J.append(blur(np.repeat((k + off[p])[None], 3, 0).astype(f32), 8.)[1])
    out = []
    for k in range(N - 1):
        a, b = J[k], J[k + 1]; xo, yo = at(a); xi, yi = at(b); xm, ym = at((a + b) / 2); s = np.r_[0, np.cumsum(np.hypot(np.diff(xm), np.diff(ym)))]; m = int(s[-1] / .25); q = np.arange(m) * .25; f = lambda z: np.interp(q, s, z); val = np.mean([look(f(xo) + (f(xi) - f(xo)) * u, f(yo) + (f(yi) - f(yo)) * u) for u in (.25, .4, .5, .6, .75)], 0); hgt = f(np.hypot(xo - xi, yo - yi)); best = np.full(m, -1e9); prev = np.zeros(m, int); best[0] = 0
        tx, ty = np.gradient(f(xm)), np.gradient(f(ym)); nx, ny = f(xi) - f(xo), f(yi) - f(yo); thick = np.abs(tx * ny - ty * nx) / np.maximum(np.hypot(tx, ty), 1e-4); hf = np.abs(tx) / np.maximum(np.hypot(tx, ty), 1e-4); pref = thick * (.85 + .85 * hf) + 1.1      # stones look long where the ring runs across the picture, short where it runs away from us
        for i in range(1, m):
            lo, hi = int(max(thick[i] * (.58 + .5 * hf[i]), 3.0) / .25), int((pref[i] * 1.6 + 2) / .25)
            if i < lo: continue
            r = np.arange(max(0, i - hi), i - lo + 1); L = (i - r) * .25; g = best[r] - .09 * np.abs(np.log(L / pref[i])); z = g.argmax(); best[i] = g[z] + (1.02 - val[i]) - .20; prev[i] = r[z]
        cut = [int(m - 1 - np.argmax(best[::-1][:40]))]
        while cut[-1] > 0: cut.append(prev[cut[-1]])
        cut = cut[::-1]; O_, I_ = np.stack([f(xo), f(yo)], 1), np.stack([f(xi), f(yi)], 1)
        for u, w_ in zip(cut, cut[1:]):
            p = np.array([O_[u], O_[w_], I_[w_], I_[u]]); g = np.array([p[0] * (1 - s_) * (1 - t) + p[1] * s_ * (1 - t) + p[2] * s_ * t + p[3] * (1 - s_) * t for s_ in (.15, .38, .62, .85) for t in (.2, .5, .8)]); ii, jj = g[:, 0].astype(int), g[:, 1].astype(int); ok = (ii >= 0) & (ii < 320) & (jj >= 0) & (jj < 192)
            if ok.all() and region[jj, ii].mean() > .36: out.append([tuple(z) for z in p])
    return out
slope = lambda y: .07 + .0026 * y      # how much the level lines of the right-hand houses run down to the right
def brickwork(o, light, panels, alpha):
    """old hand-made brick: courses that wander, no two bricks of one length or colour, worn corners, some sunk or broken; dim, in crumbling brown mortar"""
    r = np.random.default_rng(12); ys = [8.]; polys = []; X0, X1 = 160., 302.
    while ys[-1] < 122: ys.append(ys[-1] + r.uniform(2.6, 3.9))
    w1 = [r.uniform(-.28, .28, 40) for _ in ys]; yy = lambda k, x: ys[k] + slope(ys[k]) * (x - 252) + float(np.interp(x, np.linspace(X0, X1, 40), w1[k])); inside = lambda q: any(min(e_.min() for e_ in edges(p, V(*[a[0] for a in q]), V(*[a[1] for a in q]))) > -99 and min(a[0] for a in p) - 1 < max(a[0] for a in q) and max(a[0] for a in p) + 1 > min(a[0] for a in q) and min(a[1] for a in p) - 1 < max(a[1] for a in q) and max(a[1] for a in p) + 1 > min(a[1] for a in q) for p in panels)
    for k in range(len(ys) - 1):
        x = X0 - r.uniform(0, 6)
        while x < X1:
            l = r.choice((r.uniform(5.2, 7.8), r.uniform(3.0, 4.4)), p=(.74, .26)); j = lambda: r.uniform(-.24, .24); q = [(x + j(), yy(k, x) + j()), (x + l + j(), yy(k, x + l) + j()), (x + l + j(), yy(k + 1, x + l) + j()), (x + j(), yy(k + 1, x) + j())]; x += l
            if inside(q): polys.append(q)
    w = np.zeros_like(o) + V(.040, .026, .014) * (1 + .3 * tex(N1, GX / 10, GY / 10, 1.) + .25 * tex(N3, GX / 5, GY / 5, 1.))[..., None]; r = np.random.default_rng(5); sets = [[], [], [], []]
    for q in polys: sets[int(r.choice(4, p=(.48, .28, .16, .08)))].append(q)
    for i, (g, R) in enumerate(((1.12, BRK), (.84, BRK), (1.22, ramp_of([(13, 8, 5), (44, 26, 14), (80, 50, 28), (112, 76, 48), (146, 108, 78)])), (.48, BRK))): carved(w, sets[i], light, R, seed=60 + i, gap=.17, round_=.95, wob=.30, rough=1.5, own=.42, gain=g, mortar=(.17, .115, .065))
    dirt = np.clip(1 + .16 * tex(N1, GX / 40, GY / 46, 1.) + .10 * tex(N2, GX / 18, GY / 30, 1.), .55, 1.25)[..., None]
    for p in panels: al = alpha(p); inn = alpha([(x + 1.0, y + 1.5) for x, y in p], .8) * alpha(p, .5); o = (o * (1 - al[..., None]) + w * dirt * (.30 + .72 * sm(inn, .15, .95))[..., None] * al[..., None]).astype(f32)
    return o
def boarded(o, rgb, S_, lattice_, G, R):
    """the leaded window with three old boards nailed over it, none quite level"""
    b = Brush(); b.poly([(177.6, 40), (195, 44), (195, 66), (177.6, 62)], V(.012, .012, .012)); o[:] = b.onto(o, 1); lattice_(o, 180.4, 186.0, lambda x: 46.4 + 0 * x, lambda x: 61.6 + .17 * (x - 180), 7); lattice_(o, 187.6, 192.4, lambda x: 49 + 0 * x, lambda x: 61.8 + .17 * (x - 180), 8)
    G([(187.5, 48), (186.1, 48), (186.1, 63.4), (187.5, 63.6)], .34, 7); G([(178.6, 61.6), (178.6, 63.2), (193.2, 66.0), (193.2, 64.2)], .40, 8)
    for x0, x1, t, b_, s in ((178.0, 195.4, [(178, 41.0), (186, 43.2), (195.4, 46.4)], [(178, 45.2), (187, 47.6), (195.4, 50.4)], 71), (177.0, 195.6, [(177, 46.2), (187, 49.2), (195.6, 51.0)], [(177, 50.2), (186, 53.0), (195.6, 55.2)], 72), (177.4, 193.8, [(177.4, 51.3), (186, 54.2), (193.8, 57.0)], [(177.4, 55.6), (186, 58.9), (193.8, 61.8)], 73)):
        under(o, [(x0, b_[0][1]), (x1, b_[-1][1]), (x1 + .4, b_[-1][1] + 1.3), (x0 + .6, b_[0][1] + 1.3)], .8, .4); S_(x0, x1, t, b_, R, seed=s, r=2.4, gain=.90, fib=1.7)
        q = Brush()
        for x, k in ((x0 + 1.5, .5), (x1 - 1.6, .42)): y = (np.interp(x, [p[0] for p in t], [p[1] for p in t]) + np.interp(x, [p[0] for p in b_], [p[1] for p in b_])) / 2; q.oval(x + .1, y + .14, .44, .42, V(.02, .008, .006)); q.oval(x, y, .30, .28, ramp(np.array(k), IRON)); q.line([(x + .1, y + .5), (x + .2, y + 1.5)], .22, V(.07, .022, .012))
        o[:] = q.onto(o, .6)
def door(o, rgb, S_, R, hide):
    """five old planks hung in a dark frame, head and foot running with the level lines of the wall"""
    b = Brush(); b.poly([(240.2, 51.6), (265.6, 56.8), (265.6, 110), (240.2, 102)], V(.012, .008, .007)); o[:] = b.onto(o, 1.2); xs_ = (241.6, 246.3, 251.5, 256.0, 260.9, 264.9); T, B = lambda x: 54.0 + .205 * (x - 241.6), lambda x: 100.2 + .325 * (x - 241.6)
    for k, (a, b_) in enumerate(zip(xs_, xs_[1:])):
        d = (.0, .35, -.25, .3, .1)[k]; w = V(.0, .10, -.08, .05) * (1 if k % 2 else -1); ys = [T(a) + d, 70, 86, B(b_) + .6]; l_, r_ = [(y, a + .10 + v) for y, v in zip(ys, w)], [(y, b_ - .10 + v) for y, v in zip(ys, w[::-1])]; S_(T(a) + d, B(b_) - .2 - d * .4, l_, r_, R, seed=80 + k, vert=True, r=2.2, gain=.80, hide=hide)
    c, x, y = win(240, 52, 266, 111); m = np.minimum(y - T(x), B(x) - y); fr = sm(m, -.05, .25); o[c] = o[c] * (fr * (.30 + .70 * sm(y - T(x), .2, 7.5)) * (1 - .45 * sm(y - B(x), -9, 0)) * (.40 + .60 * sm(x, 241.2, 243.6)) * (1 - .55 * sm(x, 259.5, 264.6)))[..., None]
def notice(o):
    """the paper nailed to the door: grey with weather, its writing almost gone, one corner come loose and curling over"""
    P = V(.40, .40, .375); a = [(244.6, 67.0), (249, 68.2), (255.6, 69.8), (260.6, 74.2), (261.0, 80.6), (256.4, 79.3), (250.6, 77.9), (244.7, 76.0), (244.4, 71.5)]; under(o, [(x + .8, y + 1.1) for x, y in a], .75, .8); c, x, y = win(243, 65, 263, 83); v = y - .255 * (x - 244.6); wv = .22 * tex(N1, x / 9, y / 9, 1.)
    D = np.full(x.shape, 99., f32); inside_ = np.asarray((lambda b: (b.poly([(u * 1., w_ * 1.) for u, w_ in a], V(1, 1, 1)), b.im.filter(ImageFilter.GaussianBlur(Q * .12)))[1])(Brush()), f32)[..., 3][c] / 255
    g = 1 + .10 * tex(N1, x / 14, y / 11, 1.) + .06 * tex(N3, x / 5, y / 5, 1.) + .10 * np.sin(x * .55 + 1.) - .35 * sm(tex(N2, x / 12, y / 9, 1.), .5, 1.6); lay(o, c, P * (g * (.72 + .34 * sm(x, 262, 246)))[..., None], sm(inside_ + .12 * tex(N3, x / 5, y / 5, 1.) * (inside_ < .98), .42, .62)); r = np.random.default_rng(4); ink = np.zeros(x.shape, f32)
    for k, (yl, x0, x1) in enumerate(((69.2, 246.2, 254.6), (71.1, 245.8, 257.6), (72.6, 245.8, 256.6), (74.1, 246, 258.4), (75.3, 247, 252.4))):
        u = x0
        while u < x1: l = r.uniform(.8, 2.0) * (1.25 if k == 0 else 1); z = sm(np.minimum(x - u, u + l - x), -.05, .12) * np.exp(-((v - yl - .10 * np.sin((x - u) * 9 + k)) / (.20 if k else .28)) ** 2) * sm(tex(N1, x / 6 + k, y / 6, 1.), -1.2, .5); ink = np.maximum(ink, z); u += l + r.uniform(.35, .6)
    lay(o, c, V(.10, .095, .085) + 0 * x[..., None], ink * .62 * sm(inside_, .6, .9)); b = Brush(); b.poly([(255.4, 69.9), (260.7, 74.5), (258.2, 75.3), (256.2, 73.0)], V(.12, .12, .11)); o[:] = b.onto(o, 1.6); b = Brush(); b.poly([(255.4, 69.7), (257.6, 71.0), (260.7, 74.3), (258.6, 74.5), (256.4, 72.4)], V(.52, .52, .49)); b.line([(255.6, 70.1), (257.5, 71.7), (259.9, 74.3)], .42, V(.64, .64, .60)); b.line([(256.4, 72.4), (258.6, 74.5)], .20, V(.30, .30, .28)); o[:] = b.onto(o, .7); b = Brush()
    for u, w_ in ((246.0, 68.7), (246.2, 74.9), (259.6, 78.6)): b.oval(u + .1, w_ + .12, .42, .40, V(.05, .04, .035)); b.oval(u, w_, .28, .26, V(.26, .25, .24)); b.line([(u + .05, w_ + .45), (u + .1, w_ + 1.3)], .20, V(.24, .17, .11))
    o[:] = b.onto(o, .7)
def water(o, cx, cy):
    """down in the well: the dark inner stones, and black water that gives back only a little of the sky"""
    c, x, y = win(cx - 16, cy - 6, cx + 16, cy + 6); e = np.hypot((x - cx) / 15.0, (y - cy) / 4.85); an = np.arctan2((y - cy) / 4.85, (x - cx) / 15.0); k = an * 3.6 + .2; jd = np.abs(k - np.round(k)); st = (.095 + .035 * hash1(np.round(k - .5).astype(int) + 40, 3)) * (1 - .7 * np.exp(-(jd / .05) ** 2)) * (1 + .16 * tex(N3, x / 6, y / 6, 1.)); lay(o, c, ramp(np.clip(st * 1.15 * (.45 + .55 * sm(e, .72, 1.)), .01, 1), GREY), sm(1 - e, 0, .05))
    w = np.hypot((x - cx) / 14.5, (y - cy - 1.35) / 4.3); rp = tex(N1, x / 34, y / 5, 1.2); L = .020 + .050 * np.exp(-((x - cx + 3) / 7.5) ** 2 - ((y - cy - 2.2) / 1.5) ** 2) * (1 + .4 * rp); m = sm(1 - w, 0, .06) * sm(1 - e, 0, .05); lay(o, c, V(.86, .98, 1.05) * L[..., None], m); lay(o, c, V(.20, .225, .235) + 0 * x[..., None], m * .55 * sm(rp, .7, 1.5) * np.exp(-((y - cy - 2.6) / .55) ** 2) * np.exp(-((x - cx + 3) / 6.) ** 2))
def long_grain(o, x0, x1, top, bot, seed, vert=False, k=1.):
    """the grain of a weathered board: long fibres that run its whole length, bend round the knots and open into fine splits, no speckle"""
    O, gx, gy = (o.transpose(1, 0, 2), GY.T, GX.T) if vert else (o, GX, GY); f = lambda p, x: np.interp(x, [q[0] for q in p], [q[1] for q in p]); lo, hi = min(q[1] for q in top), max(q[1] for q in bot); c = (slice(int(max(lo, 0) * Q), int(hi * Q)), slice(int(max(x0, 0) * Q), int(x1 * Q))); x, y = gx[c], gy[c]; T, B = f(top, x), f(bot, x); r = np.random.default_rng(seed); wd = float(np.mean(B - T)); u, v = x - x0, (y - T) / (B - T) * wd
    for _ in range(max(1, int((x1 - x0) / 16))): kx, kv = r.uniform(3, x1 - x0 - 3), r.uniform(.3, .7) * wd; v = v + .55 * np.sign(v - kv) * np.exp(-np.abs(v - kv) / .9) * np.exp(-((u - kx) / 2.2) ** 2)
    def fib(dv, du):
        n = r.normal(0, 1, (int(wd / dv) + 14, int((x1 - x0) / du) + 5)).astype(f32); a, b = np.clip(v / dv + 5, 0, n.shape[0] - 2.01), np.clip(u / du + 1, 0, n.shape[1] - 2.01); i, j = a.astype(int), b.astype(int); p, q = a - i, b - j; p, q = p * p * (3 - 2 * p), q * q * (3 - 2 * q); return (n[i, j] * (1 - q) + n[i, j + 1] * q) * (1 - p) + (n[i + 1, j] * (1 - q) + n[i + 1, j + 1] * q) * p
    g = 1 + k * (.17 * fib(.30, 9.) + .13 * fib(.62, 14.)); s = fib(.42, 11.); g = g * (1 - .62 * k * sm(s, 1.15, 1.8)); O[c] = np.clip(O[c] * np.where((y > T) & (y < B), np.clip(g, .22, 1.5), 1)[..., None], 0, 1)
def lit_shape(rgb, ch, area_, skip):
    """where the original itself is stone and where joint: 1 on the stones, 0 in the dark between them, judged against the light round about"""
    l = lum_(ch / 255.); w = (area_ & ~skip).astype(f32); loc = blur(l * w, 3.2) / (blur(w, 3.2) + .02); v = np.where(w > 0, np.clip(l / (loc + .03), 0, 1.5), .95).astype(f32); return up(blur(v, .62))
def cobbles_(o, polys, light, shape, R, seed=1, gain=1.5, fit=.24, worn=1.):
    """field stones set by hand: each a worn lump with no straight side and no sharp corner, its outline taken from the original's own light and dark; no two touch, some sit deeper than others"""
    for k, p in enumerate(polys):
        p = np.array(p, f32); m = p.mean(0); i = k + seed * 131; r = lambda n: float(hash1(np.array(i), n))
        if np.ptp(p[:, 0]) < 1.6 or np.ptp(p[:, 1]) < 1.1: continue
        c, x, y = win(p[:, 0].min() - 1, p[:, 1].min() - 1, p[:, 0].max() + 1, p[:, 1].max() + 1)
        if min(x.shape) < 4: continue
        s = r(70) * 40; wx, wy = x + .42 * tex(N1, x / 34 + s, y / 34, 1.) + .13 * tex(N3, x / 20, y / 20 + s, 1.), y + .36 * tex(N2, x / 34, y / 34 + s, 1.) + .11 * tex(N1, x / 16 + s, y / 16, 1.); D = edges(p, wx, wy); hard = np.minimum.reduce(edges(p, x, y)); pair_ = min(float(np.max(np.minimum.reduce(D))), 5.); soft = 1.02 / worn / max(pair_ / 2.6, .5); acc = -np.log(sum(np.exp(-np.clip(q, -4, 30) * soft) for q in D)) / soft; top = float(acc.max())
        if top < -1.6 or (pair_ < 1.05 and m[1] > 116): continue
        lift = max(top, .62); d = (acc - top) + lift; u_ = d / lift      # 1 at the crown, 0 near the edge
        thin = min(pair_ / 2.6, 1.3); d = d + 1.15 * thin * np.clip(shape[c] - .86, -.75, .22) + (fit - .20 * r(75)) * thin; d = np.minimum(d, 1.6 * (hard - (.30 - fit + .16 * r(72)) * thin)); rd = max(min(pair_ * .85, 2.7), .6)
        e = np.clip(d / rd, 0, 1); g1, g2, g3, g4 = tex(N1, x / 24 + s, y / 24, 1.2), tex(N2, x / 14, y / 14 + s, 1.), tex(N3, x / 9 + s, y / 9, 1.), tex(N4, x / 18 + s, y / 18, 1.2); pit = sm(g4, 1.1, 1.9); h = rd * .80 * np.sqrt(np.clip(1 - (1 - e) ** 2, 0, 1)) + .17 * g1 + .09 * g2 + .035 * g3 - .16 * pit; h = blur(h.astype(f32), 1.5); gy, gx = np.gradient(h, 1. / Q); n = 1 / np.sqrt(1 + gx * gx + gy * gy); sh = .34 + .66 * np.clip((-gx * KEY[0] - gy * KEY[1] + KEY[2]) * n / KEY[2], 0, 1.75)
        li = light[np.clip((y - .01).astype(int), 0, 191), np.clip((x - .01).astype(int), 0, 319)]; ins = d > .3; t = float(li[ins].mean()) if ins.any() else float(li.mean()); L = t * gain * (.80 + .36 * r(73)) * sh * (.60 + .46 * e) * (1 + .06 * g1 + .05 * g2 + .05 * g3 - .12 * pit); hue = (V(1, 1, 1) + (r(74) - .5) * V(.045, .01, -.055) + V(.015, .005, -.02))
        lay(o, c, o[c] * .30, sm(d + .55, -.1, .6) * .75); lay(o, c, np.clip(ramp(np.clip(L, 0, 1), R) * hue, 0, 1).astype(f32), sm(d, -.06, .16))
def earth_(o, m, light, green):
    """trodden earth between the stones: brown, gritty, with small chips of stone; moss creeping where the original has its greenery"""
    l = up(light); g1, g2, g3 = tex(N1, GX / 26, GY / 22, 1.), tex(N2, GX / 9, GY / 8, 1.), tex(N3, GX / 4.5, GY / 4, 1.); e = V(.128, .092, .058) * ((.42 + 1.15 * np.clip(l, 0, .6)) * (1 + .20 * g1 + .20 * g2 + .17 * g3))[..., None]; chip = sm(tex(N4, GX / 5, GY / 4.4, 1.), 1.5, 2.); e = e * (1 - chip[..., None]) + V(.24, .225, .20) * (.5 + l)[..., None] * chip[..., None]
    ms = sm(up(blur(green.astype(f32), 2.2)) + .10 * g1 + .07 * g2, .13, .38)[..., None]; e = e * (1 - .72 * ms) + V(.050, .125, .022) * ((.65 + l) * (1 + .30 * g3 + .22 * g2))[..., None] * .72 * ms; a = m[..., None]; return (o * (1 - a) + np.clip(e, 0, 1) * a).astype(f32)
def worn_kerb(o, path, w, light, R, seed, step=7.5):
    """edging stones laid in a line: no two of one length, their ends and shoulders worn round by feet and weather, packed close with dark earth between"""
    r = np.random.default_rng(seed); p = np.array(path, f32); l = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; ws = np.broadcast_to(np.array(w, f32), len(p)); n = max(int(round(l[-1] / step)), 1); g = r.uniform(.62, 1.42, n); t = np.r_[0, np.cumsum(g) / g.sum()] * l[-1]; f = lambda q: np.stack([np.interp(q, l, p[:, j]) for j in (0, 1)], -1)
    d = f(np.minimum(t + .8, l[-1])) - f(np.maximum(t - .8, 0)); d /= np.hypot(*d.T)[:, None] + 1e-6; nn = np.stack([-d[:, 1], d[:, 0]], -1); c = f(t); hw = np.interp(t, l, ws) / 2; b = Brush(); b.poly([tuple(a) for a in c + nn * hw[:, None] * .86] + [tuple(a) for a in (c - nn * hw[:, None] * .86)[::-1]], V(.052, .040, .028)); o[:] = b.onto(o, 1.2); out = []
    for i in range(n): a, e = hw[i] * r.uniform(.90, 1.10, 2), hw[i + 1] * r.uniform(.90, 1.10, 2); k = r.uniform(-.35, .35, 2) * min(1, hw[i]); out.append([tuple(c[i] - nn[i] * a[0] + d[i] * k[0]), tuple(c[i + 1] - nn[i + 1] * e[0] + d[i + 1] * k[0]), tuple(c[i + 1] + nn[i + 1] * e[1] + d[i + 1] * k[1]), tuple(c[i] + nn[i] * a[1] + d[i] * k[1])])
    cobbles_(o, out, light, np.full((H, W), .98, f32), R, seed=seed, gain=1.12, fit=.42, worn=1.55)
def worn_rim(o, el, light, R, outer=(20.6, 8.8), inner=(14.7, 4.6), n=17):
    """the lip of the well: uneven stones, their inner edge rubbed smooth and hollow by ropes and buckets"""
    r = np.random.default_rng(48); g = r.uniform(.66, 1.38, n); an = np.r_[0, np.cumsum(g) / g.sum()] * 2 * np.pi + .13; b = Brush(); b.poly([el(t, outer[0] - .5, outer[1] - .4) for t in np.linspace(0, 2 * np.pi, 60)], V(.050, .043, .034)); o[:] = b.onto(o, 1); out = []
    for u, v in zip(an, an[1:]): a, e = r.uniform(-.5, .4), r.uniform(-.35, .3); m = (u + v) / 2; out.append([el(u, outer[0] + a, outer[1] + a * .5), el(m, outer[0] + a + .35, outer[1] + a * .5 + .15), el(v, outer[0] + a, outer[1] + a * .5), el(v, inner[0] + e, inner[1] + e * .4), el(u, inner[0] + e, inner[1] + e * .4)])
    cobbles_(o, out, light, np.full((H, W), .98, f32), R, seed=9, gain=1.08, fit=.40, worn=1.5)
# the cobbles seen through the archway, stone by stone from the original
FACE = [[(212.6, 104.6), (216, 102.4), (221, 101.8), (221.4, 104.6), (213.4, 107)], [(221.8, 101.8), (228, 103), (231.4, 106.4), (229, 108.6), (224.6, 105.6)], [(209.4, 109.4), (212.6, 106.4), (215.4, 106.6), (214.8, 109.6), (212, 110.6)], [(215, 107.2), (219.4, 105.4), (222.2, 109.4), (221, 111), (216.4, 110.2)], [(220.4, 105), (224.6, 105.8), (226, 107.4), (222.6, 108.8)], [(222.6, 109), (226, 107.6), (230.6, 109.4), (231, 113.4), (226.4, 113.8), (224.4, 112.8)], [(208.6, 110.8), (212, 110.4), (217, 112.4), (216, 114.4), (210.4, 114.4)], [(205.8, 113), (209, 112.6), (210.6, 115.8), (205.8, 116.4)], [(217.6, 111.2), (222, 111.4), (226.4, 115.2), (226, 117.6), (221.4, 117.4)], [(226.6, 114.2), (230.4, 113.8), (230, 117.8), (227.4, 118.2)], [(211.4, 115), (218.8, 114.4), (221, 117.6), (220.6, 119.2), (212.2, 119.2)], [(205.8, 116.8), (211, 116.4), (212, 120.4), (205.8, 121)], [(212.6, 119.6), (221.2, 119.5), (221.4, 124.6), (213.2, 124.8)], [(221.8, 118), (230.2, 118.6), (230.4, 123.8), (222, 123.9)], [(205.8, 121.4), (212.2, 121), (212.6, 126.4), (211, 127.4), (206, 127.4)], [(222, 124.3), (230.4, 124.2), (230.8, 130.4), (222.4, 130.4)], [(213, 125.2), (221.4, 125), (222, 130.4), (212, 130.8)], [(206.2, 127.8), (211.6, 127.6), (211.4, 131), (207, 131.6)], [(207.8, 132), (216.4, 131.2), (219, 134), (217.2, 137.8), (212, 139.4), (208, 138.4)], [(220.6, 130.9), (230.6, 130.9), (231, 134.8), (228.6, 137.6), (223, 138.2), (219.6, 135)], [(229.4, 137.8), (232, 136.6), (234.2, 138.6), (234.6, 144.2), (229, 145.2), (225, 141.6)], [(215, 140.4), (218.8, 138.4), (223.4, 139.4), (224, 142.2), (217, 142.6)], [(208.2, 139.6), (213.4, 140), (214.6, 142.8), (208.8, 144)], [(213, 143.4), (223, 142.8), (221.4, 145.6), (214.8, 146.8), (209.6, 145)], [(208.8, 145.6), (214.2, 147.2), (217, 149.4), (214, 151.6), (209, 151.4)], [(216.8, 149.4), (222, 145.8), (228, 145.4), (229.6, 148.8), (225.6, 152.2), (218, 152.4)], [(209.6, 152), (216.8, 152.6), (220, 154.8), (216, 158.2), (209.8, 158)], [(209.8, 158.6), (214.4, 159), (217.2, 163.2), (210.6, 165.2)], [(210.8, 165.6), (219, 163.6), (227.4, 162), (218, 167), (211, 171.2)]]
def through_arch(o, rgb, ch, green):
    """what the archway shows: the cobbled floor running on beyond it, and on its right the upright of the arch, a straight column of worn blocks like the one on the left"""
    edge = [(205.7, 127), (205.7, 113.2), (206.6, 111.4), (208.6, 108.8), (210.8, 106.4), (213.2, 104.2), (216, 102.6), (219, 101.8), (222.4, 101.5), (226, 102.0), (229.4, 103.2), (232.4, 105.0), (234.8, 107.2), (236.4, 109.8), (237.1, 113), (238.2, 124), (239.6, 138), (241.4, 150), (241.2, 154.6), (239.6, 158.4), (233, 160.4), (226.6, 162.6), (219, 166.4), (211, 171.4), (210.4, 160), (209, 150), (208.4, 138), (206.8, 131)]
    b = Brush(); b.poly(edge, V(1, 1, 1)); m = sm(blur(np.asarray(b.im, f32)[..., 3] / 255, 1.6) + .05 * tex(N1, GX / 12, GY / 12, 1.), .38, .66); li = field(ch, green, 1.6); F = earth_(o, m, li, green); one = np.full((H, W), .98, f32)      # the opening as the original cuts it out of the black
    lows = [[(217.6, 153.6), (224.6, 153), (226, 157.6), (224, 161.2), (217, 162.6), (215.6, 158.8)], [(225, 152.9), (233, 152.6), (233, 159.8), (226.4, 161)], [(228.6, 145.4), (233, 144.6), (233, 152.2), (229.4, 152.4)]]; cobbles_(F, FACE + lows, li, one, GREY, seed=31, gain=1.34, fit=.20)
    sh = (.82 + .18 * sm(GY, 101, 112)) * (1 - .55 * sm(GX - .02 * (GY - 107), 227.6, 230.6)); G = (F * sh[..., None]).astype(f32)      # a narrow shadow beside the column
    # the column: block on block, level beds; its head is cut by the curve of the arch, above that all is black
    L_, R_ = lambda y: 230.9 + .022 * (y - 107), lambda y: 237.2 + .082 * (y - 107); y0, y1 = 102.4, 158.6; r = np.random.default_rng(77); ys = [y1]
    while ys[-1] > y0 + 5: ys.append(ys[-1] - r.uniform(5.4, 8.4))
    ys[-1] = y0; b = Brush(); b.poly([(L_(y0) - 1.1, y0), (R_(y0) + .1, y0), (R_(y1) + .1, y1), (L_(y1) - 1.1, y1)], V(.040, .034, .027)); G = b.onto(G, 1).astype(f32); li = np.full((192, 320), .56, f32); face = []
    for b_, t in zip(ys, ys[1:]): a, c = r.uniform(-.25, .25, 2); face.append([(L_(t) + a, t), (R_(t) + c, t + r.uniform(-.12, .12)), (R_(b_) + c, b_), (L_(b_) + a, b_)])
    cobbles_(G, face, li, one, GREY, seed=77, gain=1.16, fit=.50, worn=.95); return mix(o, G, m[..., None]).astype(f32)
def weathered(plain, o, tilt=.040):
    """the sign after many winters: hung a little crooked, its three boards shrunk apart, paint bleached and flaking to grey wood, rust and dirt washed down it, a corner of the frame gone"""
    c, x, y = win(46, 0, 70, 24); s = o[c].copy(); X0, Y0, X1, Y1 = 49.6, 1.2, 65.6, 20.4; inn = sm(np.minimum.reduce([x - 51.8, 63.8 - x, y - 3.4, 18.2 - y]), -.05, .1); g = tex(N3, y / 4.2, x / 70, 1.); g2 = tex(N1, y / 7, x / 60, 1.); wood = V(.40, .37, .33) * (.74 + .15 * g + .13 * g2)[..., None]; l = lum_(s)[..., None]
    s = s * (1 - inn[..., None]) + (s * .56 + l * V(.23, .22, .20) + V(.055, .050, .042)) * inn[..., None]; jy = np.min([np.abs(y - a - .10 * np.sin(x * .8 + a)) for a in (8.35, 13.25)], 0)
    fl = tex(N4, x / 20, y / 15, 1.3) + .55 * tex(N3, y / 5, x / 44, 1.) + .45 * tex(N1, x / 34, y / 30, 1.) + 1.0 * np.exp(-(jy / .55) ** 2) + .75 * np.exp(-np.minimum(np.minimum(x - 51.8, 63.8 - x), np.minimum(y - 3.4, 18.2 - y)) / .6); keep = np.exp(-(((x - 58.2) / 3.0) ** 2 + ((y - 8.6) / 4.6) ** 2) ** 2) + .8 * np.exp(-(((x - 55.2) / 1.2) ** 2 + ((y - 9.4) / 1.9) ** 2)); f = sm(fl - 1.05 * keep, .78, 1.02) * inn; edge = np.exp(-((fl - 1.05 * keep - .76) / .10) ** 2) * inn; s = s * (1 - .30 * edge[..., None]); s = s * (1 - f[..., None]) + wood * f[..., None]
    fr = (1 - inn)[..., None]; s = s * (1 - fr) + (s * V(.70, .64, .55) * (1 + .16 * g + .10 * g2)[..., None]) * fr; s *= (1 - .85 * np.exp(-(jy / .13) ** 2) * inn)[..., None]
    run = np.zeros(x.shape, f32)
    for a, b_, w, L_ in ((53.2, 2.0, .55, 9.), (62.2, 2.0, .50, 12.), (57.4, 3.4, .42, 6.), (60.3, 3.4, .35, 5.)): run = np.maximum(run, np.exp(-((x - a - .16 * np.sin(y * .7 + a)) / w) ** 2) * sm(y, b_, b_ + .5) * np.exp(-np.maximum(y - b_, 0) / L_ * 1.6) * (.75 + .25 * g2))
    s = s * (1 - .50 * run[..., None]) + V(.17, .075, .030) * .50 * run[..., None]; s *= (1 - .30 * sm(y, 15, 20.4) * sm(tex(N1, x / 20, y / 14, 1.), -.8, 1.))[..., None]
    wv = .20 * tex(N1, x / 13, y / 13, 1.) + .10 * tex(N3, x / 6, y / 6, 1.); a = np.minimum.reduce([x - X0, X1 - x, y - Y0, Y1 - y]) - .16 - wv * .8; a = np.minimum(a, ((64.0 - x) + (20.6 - y)) * .72 + .55 + 2.2 * wv); a = np.minimum(a, (x - 49.2) * .8 + (y - 1.0) * .8 - .35 + wv); a = sm(a, -.06, .14)
    hx, hy = 53.2, 1.4; ct, st = np.cos(tilt), np.sin(tilt); u, v = hx + (x - hx) * ct + (y - hy) * st, hy - (x - hx) * st + (y - hy) * ct      # it hangs from the left hook, the right one has dropped
    def turned(m):
        X, Y_ = np.clip((u - x[0, 0]) * Q, 0, x.shape[1] - 1.01), np.clip((v - y[0, 0]) * Q, 0, x.shape[0] - 1.01); i, j = X.astype(int), Y_.astype(int); fx, fy = X - i, Y_ - j; fx, fy = (fx[..., None], fy[..., None]) if m.ndim == 3 else (fx, fy); return (m[j, i] * (1 - fx) + m[j, i + 1] * fx) * (1 - fy) + (m[j + 1, i] * (1 - fx) + m[j + 1, i + 1] * fx) * fy
    s, a = turned(s), turned(a.astype(f32)); d = blur(np.pad(a, 16)[8:-24, 6:-26].astype(f32), 5.); r = plain.copy(); r[c] = r[c] * (1 - .62 * d)[..., None]; r[c] = r[c] * (1 - a[..., None]) + np.clip(s, 0, 1) * a[..., None]; b = Brush()
    for q, y1 in ((53.2, 1.9), (62.0, 2.3)):
        for k, yl in enumerate(np.arange(-.6, y1 - .5, .62)): b.line([(q - .16 * (k % 2), yl), (q + .16 * (k % 2), yl + .62)], .42, V(.030, .022, .018)); b.line([(q - .16 * (k % 2) - .07, yl), (q + .16 * (k % 2) - .07, yl + .6)], .15, V(.24, .17, .12))
        b.oval(q, y1, .46, .46, V(.05, .032, .022)); b.oval(q - .08, y1 - .1, .20, .20, V(.30, .20, .13))
    return b.onto(r, .7).astype(f32)
