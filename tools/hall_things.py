"""The things of Room 31 (the Town Hall), traced from the original: the overturned table, the chair, the three crates, the spear racks."""
from fan_kit import *
from paint_blackfriars import curve
V2 = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
def quad_(A, B, C, D): return lambda s, t: V2(V2(A, B, s), V2(D, C, s), t)      # A-B top edge, D-C bottom edge
def part(f, s0, s1, t0, t1): return [f(s0, t0), f(s1, t0), f(s1, t1), f(s0, t1)]
def dark(o, polys, soft=1.2, c=(.020, .009, .003)):
    b = Brush(); [b.poly(q, V(*c)) for q in polys]; o[:] = b.onto(o, soft)
def long_(q):
    """the grain runs along a board: its corners in the order that `plank` wants"""
    d = lambda a, b: np.hypot(a[0] - b[0], a[1] - b[1]); return [q[0], q[3], q[2], q[1]] if d(q[0], q[1]) > d(q[1], q[2]) else q
def table(o, R):
    """on its side against the left wall: we see the underside, its frame and four legs that stick out into the room"""
    TN, TF, BF, BN = (22.6, 137.8), (48.6, 118.2), (49.4, 143.6), (24.0, 164.4); f = quad_(TN, TF, BF, BN); P = lambda q, l, s, **k: plank(o, long_(q), R, l, s, **{'chamfer': .3, **k})
    under(o, [TN, (TF[0] + 1.5, TF[1]), (BF[0] + 4, BF[1] + 1.5), (BN[0] + 6, BN[1] + 2.5), (BN[0] - 1, BN[1] + .5)], .7, 1.6)
    for k, (t0, t1) in enumerate(((0, .27), (.27, .52), (.52, .77), (.77, 1))): P(part(f, 0, 1, t0 + .006, t1 - .006), (.27, .23, .21, .17)[k], 400 + k)
    P([(TN[0] - .9, TN[1] - .5), (TF[0] - .5, TF[1] - .9), TF, (TN[0] + .1, TN[1] + .5)], .56, 405, chamfer=.2); P([(TN[0] - 1.1, TN[1] - .4), (TN[0] + .1, TN[1] + .3), BN, (BN[0] - 1.2, BN[1] - .5)], .40, 406, chamfer=.2)
    NT, FT, FB, NB = (32.4, 137.4), (45.4, 128.2), (45.8, 143.2), (33.2, 153.2); legs = ((FT, (57, 127.8), 2.0, 1.4, .46), (NT, (46.8, 138.0), 2.5, 1.7, .52), (FB, (59, 147.0), 2.0, 1.4, .50), (NB, (45.6, 158.6), 2.5, 1.7, .56))
    for (p, q, w, l, s) in ((FT, FB, 1.9, .34, 410), (NT, FT, 2.2, .36, 411), (NB, FB, 2.2, .30, 412), (NT, NB, 2.5, .42, 413)): under(o, bar((p[0] - .6, p[1] + 1.1), (q[0] - .6, q[1] + 1.1), w, w), .6, .7); P(bar(p, q, w, w), l, s)
    under(o, [(40, 159), (47, 159), (48, 161), (41, 161)], .55, .8); under(o, [(54, 147), (60, 147.4), (61, 149), (55, 149)], .55, .8)
    for k, (p, q, w0, w1, l) in enumerate(legs):
        under(o, bar((p[0], p[1] + 1.5), (q[0], q[1] + 1.5), w0, w1), .45, .8); p = V2(p, q, -.09); P(bar(p, q, w0, w1), l, 420 + k)
        d = V(q[0] - p[0], q[1] - p[1]); d = d / np.hypot(*d); n = V(-d[1], d[0]); e = [(q[0] + n[0] * a + d[0] * b_, q[1] + n[1] * a + d[1] * b_) for a, b_ in ((-w1 / 2, 0), (-w1 / 2, .5), (w1 / 2, .5), (w1 / 2, 0))]; P(e, l + .16, 430 + k, chamfer=.1)
def chair(o, R):
    """a plain spindle-backed chair that stands before the wainscot, facing us"""
    P = lambda q, l, s, **k: plank(o, long_(q), R, l, s, **{'chamfer': .3, **k})
    y0, y1, a, b_, d = (int(v * Q) for v in (102.6, 130.4, 148.6, 166, 14)); m = sm(np.minimum(GX - 148.8, 165.8 - GX), 0, .5)[y0:y1, a:b_, None]; o[y0:y1, a:b_] = o[y0:y1, a:b_] * (1 - m) + o[y0:y1, a + d:b_ + d] * m      # the wainscot goes on behind it
    under(o, [(150.6, 131.4), (164.6, 131.4), (167.5, 135), (152, 135)], .6, 1.0); under(o, [(153.8, 106), (164.4, 106), (164.6, 129), (154, 129)], .40, 1.6)
    for k, x in enumerate((153.4, 162.0)): P(bar((x, 121), (x + (.1 if k else -.1), 130.6), 1.2, 1.1), .34, 440 + k)
    P(bar((153, 127.2), (162.4, 127.2), .9, .9), .34, 442)
    hoop = [tuple(p) for p in curve([(153.3, 120.6), (152.0, 115.5), (151.7, 110.5), (152.9, 106.4), (155.0, 104.2), (157.6, 103.4), (160.2, 104.2), (162.3, 106.4), (163.5, 110.5), (163.2, 115.5), (161.9, 120.6)], 10)]      # one bent rod for a back
    b = Brush(); b.line([(x + .6, y + 1.0) for x, y in hoop], 2.0, V(.012, .005, .002), .75); o[:] = b.onto(o, 4)
    for k, (x, y) in enumerate(((155.3, 105.2), (157.6, 104.4), (159.9, 105.2))): P(bar((157.6 + (x - 157.6) * 1.05, y), (x, 120), .85, .85), .60, 444 + k)
    P(bar((152.4, 114.2), (162.8, 114.2), 1.2, 1.2), .52, 448); keep = o.copy(); b = Brush(); line_of(b, hoop, 1.3, R, .60); o[:] = b.onto(o, .7); ch = np.abs(o - keep).sum(-1, keepdims=True) > .01; o[:] = np.where(ch, o * (1 + .06 * tex(N1, GX / 9, GY / 14, 1.) + .05 * tex(N3, GX / 7, GY / 9, 1.))[..., None], o)
    for k, x in enumerate((151.8, 163.4)): P(bar((x, 122), (x + (.4 if k else -.4), 133.8), 1.6, 1.4), .72, 455 + k)
    P(bar((151.8, 129), (163.6, 129), 1.2, 1.2), .64, 457); under(o, [(151, 123.6), (164.4, 123.6), (164.4, 125), (151, 125)], .5, .5)
    f = quad_((152.6, 119.2), (162.6, 119.2), (164.8, 122.6), (150.4, 122.6)); [P(part(f, a, b_, 0, 1), l, 460 + k, chamfer=.2) for k, (a, b_, l) in enumerate(((0, .34, .66), (.34, .67, .70), (.67, 1, .62)))]
    P([(150.4, 122.5), (164.8, 122.5), (164.7, 124.1), (150.5, 124.1)], .80, 464)
def crate(o, R, P0, u, v, h, l=(.62, .38), n=3, seed=0, near=.93):
    """an open slatted box. P0: its nearest top corner; u, v: its two top edges from there; h: its height. Opposite edges stay parallel, uprights upright, the far side a little smaller"""
    at = lambda a, b, z=0.: (P0[0] + u[0] * a + v[0] * b, P0[1] + u[1] * a + v[1] * b + z * h * (1 - (1 - near) * b)); P = lambda q, l_, s, **k: plank(o, long_(q), R, l_ * .90, s, **{'chamfer': .3, **k}); lu, lv = np.hypot(*u), np.hypot(*v)
    dark(o, [[at(0, 0), at(1, 0), at(1, 1), at(0, 1)], [at(0, 0), at(1, 0), at(1, 0, 1), at(0, 0, 1)], [at(0, 0), at(0, 1), at(0, 1, 1), at(0, 0, 1)]], .8)
    inner = area_([at(0, 0), at(1, 0), at(1, 1), at(0, 1)]); keep = o.copy()      # the two far walls, seen from inside through the top
    for k in range(n):
        z0, z1 = (k + .10) / n, (k + .90) / n; P([at(0, 1, z0), at(1, 1, z0), at(1, 1, z1), at(0, 1, z1)], .27 - .06 * k, seed + k); P([at(1, 0, z0), at(1, 1, z0), at(1, 1, z1), at(1, 0, z1)], .33 - .07 * k, seed + 5 + k)
    o[:] = keep * (1 - inner) + o * inner
    for face, ll, L_, s_ in ((lambda a, z: at(0, a, z), l[1], lv, 10), (lambda a, z: at(a, 0, z), l[0], lu, 20)):
        w = min(2.0 / L_, .24)
        for k in range(n): z0, z1 = (k + .08) / n, (k + .92) / n; P([face(0, z0), face(1, z0), face(1, z1), face(0, z1)], ll - .05 * k, seed + s_ + k)
        for k, (a, b_) in enumerate(((0, w), (1 - w, 1))): P([face(a, 0), face(b_, 0), face(b_, 1.02), face(a, 1.02)], ll + .08, seed + s_ + 5 + k); [dot(o, face((a + b_) / 2, (j + .5) / n)) for j in range(n)]
    e = 1.0      # the rim, one board thick
    for k, (a, b_, l_) in enumerate((((0, 1), (1, 1), .60), ((1, 0), (1, 1), .70), ((0, 0), (0, 1), .66), ((0, 0), (1, 0), .84))):
        c = at(.5, .5); q = [at(*a), at(*b_), V2(at(*b_), c, e / 8), V2(at(*a), c, e / 8)]; P(q, l_, seed + 30 + k, chamfer=.15)
def area_(p):
    im = Image.new('L', (W, H), 0); ImageDraw.Draw(im).polygon([(x * Q, y * Q) for x, y in p], fill=255); return (np.asarray(im.filter(ImageFilter.GaussianBlur(.7)), f32) / 255)[..., None]
def dot(o, p): b = Brush(); b.oval(p[0], p[1], .24, .24, V(.05, .025, .012)); o[:] = b.onto(o, .6)
def crates(o, R):
    """three: the middle one lies across the rims of the other two"""
    under(o, [(134, 170), (154, 173.5), (165, 170), (188, 171), (192, 167), (193, 173), (186, 175.5), (136, 175)], .7, 1.6)
    crate(o, R, (152.6, 164.2), (-17.0, -3.4), (10.4, -6.0), 10.6, l=(.62, .28), seed=500); crate(o, R, (184.6, 162.4), (-18.4, -.4), (3.8, -7.6), 9.6, l=(.60, .34), seed=560)
    under(o, [(147, 157), (153, 163), (173, 161), (173, 163.6), (153, 166), (147, 160)], .65, .9); crate(o, R, (153.2, 151.2), (20.0, -2.0), (-7.2, -6.2), 11.8, l=(.68, .40), seed=620)
def rack(o, R, x0, x1, spears, clips, hooks):
    """a frame of two rails and two posts pegged to the wall; the spears stand in blocks on the lower rail and are held by brackets above"""
    P = lambda q, l, s, **k: plank(o, q, R, l, s, **{'chamfer': .35, **k}); Y0, Y1 = 57.2, 77.4
    for x in (x0, x1): under(o, bar((x + .9, 51.6), (x + .9, 80.4), 4, 4), .5, .8)
    for y in (Y0, Y1): under(o, bar((x0 - 2, y + 1.1), (x1 + 2, y + 1.1), 2.8, 2.8), .5, .8)
    for k, x in enumerate((x0, x1)): P(bar((x, 50.8), (x, 80.2), 3.6, 3.6), .38, 700 + k)
    for k, y in enumerate((Y0, Y1)): P(bar((x0 - 3, y), (x1 + 3, y), 2.7, 2.7), .43, 704 + k); [dot(o, (x + d, y)) for x in (x0, x1) for d in (-1, 1)]
    for p, q, l in spears: b = Brush(); b.line([(p[0] + .7, p[1] + .8), (q[0] + .7, q[1] + .8)], 1.0, V(.04, .016, .003), .7); o[:] = b.onto(o, 2.4); b = Brush(); line_of(b, [p, q], .95, R, l); o[:] = b.onto(o, .7)
    for k, (x, y) in enumerate(hooks):      # a block with the shaft let into it
        under(o, bar((x - 1.9, y + 1.0), (x + 2.3, y + 1.0), 2., 2.), .55, .5); P(bar((x - 2.1, y), (x + 2.1, y), 1.9, 1.9), .62, 710 + k); [dot(o, (x + d, y)) for d in (-1.4, 1.4)]
    for x, y in clips: b = Brush(); b.oval(x + .2, y + .3, 1.15, 1.15, V(.03, .02, .015)); b.oval(x, y, .95, .95, V(.26, .26, .265)); b.oval(x - .2, y - .25, .45, .45, V(.52, .52, .53)); o[:] = b.onto(o, .7)
def spearhead(o, A, e):
    """the iron at the top of a leaning spear: blade along the shaft, two lugs, and a collar that sits on the upright below. A: where the shaft enters, e: its direction downwards"""
    e = V(*e) / np.hypot(*e); n = V(-e[1], e[0]); f = lambda pts: [(A[0] + e[0] * t + n[0] * w, A[1] + e[1] * t + n[1] * w) for t, w in pts]; I = lambda l: V(l, l, l * 1.01); s = np.sign(e[0]); bl = [(-8.6, 0), (-5.4, .95), (-3.0, 1.35), (-1.6, .75), (2.0, .85), (2.0, -.85), (-1.6, -.75), (-3.0, -1.35), (-5.4, -.95)]
    under(o, [(x + .8, y + 1.) for x, y in f(bl)], .5, .5); c = f([(-1.2, 0)])[0]; ux = A[0] - s * .2; b = Brush(); b.poly([(ux - 1.0, c[1]), (ux + 1.0, c[1]), (ux + 1.0, c[1] + 4.2), (ux - 1.0, c[1] + 4.2)], I(.20)); b.poly([(ux - .7, c[1]), (ux - .1, c[1]), (ux - .1, c[1] + 4.0), (ux - .7, c[1] + 4.0)], I(.40))
    b.poly([(c[0] - s * 2.6, c[1] - .9), (c[0] + s * 3.4, c[1] - .7), (c[0] + s * 3.4, c[1] + .5), (c[0] - s * 1.6, c[1] + 1.2)], I(.26)); b.line([(c[0] - s * 2.4, c[1] - .6), (c[0] + s * 3.2, c[1] - .4)], .4, I(.50)); b.poly(f(bl), I(.24)); up = 1 if n[1] < 0 else -1; b.poly(f([(-8.6, 0), (-5.4, .9 * up), (-3.0, 1.3 * up), (-1.6, .7 * up), (2.0, .75 * up), (2.0, 0)]), I(.50)); b.line(f([(-8.3, 0), (2, 0)]), .25, I(.66)); [b.line(f([(t, -.85), (t, .85)]), .25, I(.10)) for t in (1.9, -1.2)]
    keep = o.copy(); o[:] = b.onto(o, .7); ch = np.abs(o - keep).sum(-1, keepdims=True) > .01; o[:] = np.where(ch, o * (1 + .12 * tex(N1, GX / 12, GY / 12, 1.))[..., None], o)
def thrown(o, wall, R):
    """a spear thrown at the wall: its point is buried through the banner, the shaft stands out towards us and the cloth is slit from there to the hem"""
    L_ = [(142.3, 59.6), (141.9, 61.6), (141.2, 63.4), (141.3, 65.2), (140.6, 67.2), (140.7, 69.2), (140.1, 71.4), (140.3, 73.4), (139.9, 75.6), (140.0, 80)]; R_ = [(142.3, 59.6), (142.6, 61.8), (143.1, 63.8), (142.8, 66), (143.3, 68), (143.1, 70), (143.6, 72), (143.3, 74), (143.8, 76), (143.7, 80)]; a = area_(L_ + R_[::-1]); hem = sm(80.6 - GY, 0, .4)[..., None]; a = a * hem
    sh = blur(a[..., 0], Q * .7); o *= (1 - .35 * sh * (1 - a[..., 0]))[..., None]; e_ = np.interp(GY, [p[1] for p in L_], [p[0] for p in L_]); o[:] = o * (1 - a) + wall * (.95 - .55 * np.exp(-(np.maximum(GX - e_, 0) / .9) ** 2))[..., None] * a
    G = lambda l: ramp(np.array(l), R); b = Brush()
    for E_, s_, l in ((L_, -1, .50), (R_, 1, .40)):      # the torn edges: a thin turned-back lip that shows the lining, and loose threads
        E_ = [p for p in E_ if p[1] < 77]; w = [.05, .30, .50, .28, .55, .30, .60, .32, .5]; b.poly(E_ + [(x + s_ * k, y + .1) for (x, y), k in list(zip(E_, w))[::-1]], G(l * .8)); b.line(E_, .2, G(l * 1.25)); [b.line([(x, y), (x - s_ * .55, y + .8)], .12, G(.42)) for x, y in E_[2::2]]
    o[:] = b.onto(o, .7); p, q = (132.4, 52.6), (141.4, 58.9); b = Brush(); b.line([(q[0] + .3, q[1] + .8), (p[0] + 1.6, p[1] + 4.6)], 1.2, V(.02, .008, .002), .6); o[:] = b.onto(o, 4)
    plank(o, bar(p, q, 1.55, 1.15), R, .70, 760, chamfer=.35); b = Brush(); I = lambda l: V(l, l, l * 1.01); b.oval(p[0], p[1], .72, .80, G(.30)); b.oval(p[0] - .05, p[1] - .05, .52, .60, G(.86))
    d = V(q[0] - p[0], q[1] - p[1]); d = d / np.hypot(*d); n = V(-d[1], d[0]); f = lambda pts: [(q[0] + d[0] * t + n[0] * w, q[1] + d[1] * t + n[1] * w) for t, w in pts]; b.poly(f([(-1.6, -.85), (.4, -.85), (1.2, -1.35), (2.3, -.7), (2.3, .7), (1.2, 1.35), (.4, .85), (-1.6, .85)]), I(.22)); b.poly(f([(-1.6, -.75), (.4, -.75), (1.2, -1.2), (2.2, -.6), (2.2, 0), (-1.6, 0)]), I(.48)); b.line(f([(2.4, -1.0), (2.5, 1.0)]), .5, V(.01, .006, .004)); o[:] = b.onto(o, .7)

def urn(o):
    """the pewter urn, knocked over: a true turned shape seen from one place. It lies with its mouth towards us and to the right, so foot, hoops, neck and mouth are all rings of the same slant"""
    under(o, [(68, 131.4), (84, 134), (91, 134.6), (90, 137.6), (72, 136)], .72, 1.1); c, x, y = win(60, 114, 95, 141); ph, st_, ct = np.radians(9.), .60, .80; e = V(np.cos(ph), np.sin(ph)); n = V(-e[1], e[0]); A = V(70.2, 125.9); S = np.linspace(0, 19.2, 260); prof = np.interp(S, (0, .9, 1.6, 3.2, 5.4, 7.6, 10., 12.6, 14.8, 16.4, 17.8, 19.2), (4.1, 4.2, 4.0, 5.3, 6.4, 6.7, 6.2, 4.9, 3.95, 3.9, 4.5, 5.5)); prof = np.convolve(np.pad(prof, 8, 'edge'), np.ones(17) / 17, 'valid'); dr = np.gradient(prof, S)
    u, v = (x - A[0]) * e[0] + (y - A[1]) * e[1], (x - A[0]) * n[0] + (y - A[1]) * n[1]; dent = .16 * tex(N1, x / 46, y / 46, 1.); hit = np.full(x.shape, -1); cov = np.zeros(x.shape, f32)
    for k, (s_, r_) in enumerate(zip(S, prof)): q = 1 - np.sqrt(((u - s_ * ct) / st_) ** 2 + v ** 2) / (r_ + dent * .5); hit = np.where(q >= 0, k, hit); cov = np.maximum(cov, sm(q * r_, -.12, .10))
    k = np.maximum(hit, 0); s_, r_ = S[k], prof[k]; ca, sa = np.clip((u - s_ * ct) / st_ / r_, -1, 1), np.clip(v / r_, -1, 1); q = np.hypot(ca, sa) + 1e-3; ca, sa = ca / q, sa / q; d_ = dr[k]; nu, nv, nz = -ca * st_ * 1. - d_ * ct, sa, ca * -ct * -1. - d_ * st_          # the way the metal faces, in the picture and towards us
    nu = ca * st_ - d_ * ct; nz = -ca * ct - d_ * st_; f = 1 / np.sqrt(1 + d_ ** 2); nu, nv, nz = nu * f, nv * f, np.abs(nz * f); nx, ny = nu * e[0] - nv * e[1], nu * e[1] + nv * e[0]; g1, g2, g3 = tex(N1, x / 26, y / 26, 1.), tex(N3, s_ / 9, sa * 2, 1.), tex(N2, x / 10, y / 10, 1.); lit = np.clip(-.50 * nx - .62 * ny + .60 * nz, 0, 1); L = .085 + .33 * lit + .05 * sm(ny, .75, 1.); L = blur(L.astype(f32), 2.5); L = L * (1 - .22 * sm(s_, 12.2, 14.6) * (1 - sm(s_, 16, 18)))
    for h, w in ((1.3, .28), (11.6, .30), (12.5, .20)): L = L * (1 - w * np.exp(-((s_ - h) / .20) ** 2) + w * .7 * np.exp(-((s_ - h + .45) / .24) ** 2))
    tarn = sm(g1 + .5 * g3, .3, 1.5); L = L * (1 + .06 * g2 + .05 * g3 - .30 * tarn); tint = lambda l: l[..., None] * (V(1., .985, .955) + tarn[..., None] * V(-.02, -.05, -.14)); lay(o, c, np.clip(tint(L), 0, 1), cov)
    M = 19.2 * ct; R1, R0 = prof[-1] + .25, prof[-1] - .75; ring = lambda R, du=0.: (1 - np.sqrt(((u - M - du) / st_) ** 2 + v ** 2) / (R + .06 * g1)) * R; th = np.arctan2(v, (u - M) / st_); face = .265 + .10 * np.cos(th + 2.2) + .02 * g3; lay(o, c, np.clip(tint(face * (1 - .25 * tarn)), 0, 1), sm(ring(R1), -.10, .12))          # the thick lip
    deep = np.clip(ring(R0) / R0, 0, 1); wallin = np.clip((u - M) / st_ / R0, -1, 1); lay(o, c, ((.012 + .13 * sm(wallin, -.1, .95) * (1 - sm(deep, .0, .62)) * (.75 - .4 * v / R0)))[..., None] * V(1, .95, .88), sm(ring(R0), -.10, .12)); hi = np.exp(-((ring(R1) - .30) / .15) ** 2) * sm(np.cos(th + 2.2), .1, 1.); lay(o, c, V(.46, .45, .42) * np.ones(x.shape + (1,), f32), .5 * hi)
def scrap(o, pts, l, folds=(), seed=None):
    """an old sheet of rag paper thrown down and trodden on: torn ragged edges, creases, a corner that lifts, damp stains, brown with age, traces of ink"""
    p = np.array(pts, f32); m = p.mean(0); i = float((abs(p[0][0]) * 7.3 + p[0][1] * 3.1) % 29); size = float(np.sqrt(np.ptp(p[:, 0]) * np.ptp(p[:, 1]))); c, x, y = win(p[:, 0].min() - 1.6, p[:, 1].min() - 1.6, p[:, 0].max() + 1.6, p[:, 1].max() + 2.2)
    z = loop_([(m + (q - m) * (1 + .10 * np.sin(k * 2.3 + i))) for k, q in enumerate(p)]) if len(pts) > 3 else pts; b = Brush(); b.poly([tuple(q) for q in z], V(1, 1, 1)); a = blur(np.asarray(b.im, f32)[..., 3] / 255, 3.)[c]; g1, g2, g3, g4 = tex(N1, x / 13 + i, y / 13, 1.), tex(N3, x / 5 + i, y / 5, 1.), tex(N2, x / 30 + i, y / 30, 1.), tex(N4, x / 20 + i, y / 20, 1.); al = sm(a + .13 * g1 + .09 * g2, .40, .56)
    sh = np.roll(np.roll(blur(al.astype(f32), 2.4), 6, 0), 4, 1); lay(o, c, np.zeros(x.shape + (3,), f32), .62 * sh * (1 - al))
    d1, d2, d3 = [V(np.cos(t), np.sin(t)) for t in (i, i + 1.2, i + 2.2)]; w = lambda d, k, s: np.abs(((((x - m[0]) * d[0] + (y - m[1]) * d[1]) / (size * s) + k + .015 * g3) % 1) - .5) * 2; hgt = .60 * w(d1, .3, 1.15) + .42 * w(d2, .1, .90) + .20 * w(d3, .7, .62); hgt = blur(hgt.astype(f32), .9) * size * .14 + .010 * g1; gy, gx = np.gradient(hgt, 1. / Q); lit = np.clip(1 + .52 * (gx * .55 + gy * .80), .62, 1.25); crease = np.clip(blur(np.hypot(*np.gradient(gx + .7 * gy)).astype(f32), .8) * 2.2, 0, 1); lit = lit * (1 - .20 * crease)
    stain = sm(g4 + .5 * g3, .2, 1.4); ring = np.exp(-((np.hypot(x - m[0] - size * .2, y - m[1]) - size * .30 + .3 * g1) / .22) ** 2); edge_ = sm(a, .85, .45); tone = l * (.86 if size > 5.5 else 1.02) * lit * (1 + .05 * g2) * (1 - .20 * stain - .16 * ring - .26 * edge_); hue = V(1.03, .955, .80) + (V(.98, .80, .56) - V(1.03, .955, .80)) * np.clip(.55 * stain + .5 * ring + .45 * edge_, 0, 1)[..., None]
    if size > 5.5:
        t = V(p[1][0] - p[0][0], p[1][1] - p[0][1]); t = t / np.hypot(*t); u, v = (x - m[0]) * t[0] + (y - m[1]) * t[1], -(x - m[0]) * t[1] + (y - m[1]) * t[0]; ln = np.abs(((v + .16 * np.sin(u * 5.3 + i) + .10 * np.sin(u * 11.) + .2 * g3) / 1.15) % 1 - .5) * 1.15; ink = sm(.17 - ln, -.02, .10) * (np.sin(u * 2.1 + np.floor(v / 1.15) * 2.7 + i) > -.55) * sm(a, .86, .97) * sm(g3 + .6 * g1, -1.2, .6); tone = tone * (1 - .42 * ink)
    lay(o, c, np.clip(tone[..., None] * hue, 0, 1).astype(f32), al)
def loop_(p):
    """a torn outline: each side broken into short uneven steps, corners a little blunted"""
    p = np.array(p, f32); r = np.random.default_rng(int(abs(p[0][0]) * 50)); out = []
    for a, b in zip(p, np.roll(p, -1, 0)):
        l = float(np.hypot(*(b - a))); n = V(-(b - a)[1], (b - a)[0]) / max(l, .01)
        for t in np.linspace(.06, .94, max(3, int(l / .8))): out.append(tuple(a + (b - a) * t + n * r.normal(0, .11)))
    return out
