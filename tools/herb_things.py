"""Things of Room 34 (the herb shop), traced from the original: the shelves on their hand-forged iron brackets, the Skorl mask."""
from room_kit import *
def side(left):
    """a point by a side wall. s: nearness (1 = front end of the shelf), u: 0 at the wall, 1 at the shelf's front edge, h: height below the eye"""
    return (lambda s, u, h: (158 - s * (106 - 8 * u), 52 + s * h)) if left else (lambda s, u, h: (164 + s * (105 - 8 * u), 52 + s * h))
def back(X, u, h): return 160 + (X - 160) * (1 + .07 * u), 52 + h * (1 + .07 * u)
SHAPES = {'leg': ((0, 1.10), (.30, .84), (.52, .74), (.68, 1.05), (.80, 1.42), (.90, 1.18), (1, .30)), 'arm': ((0, 1.12), (.35, .92), (.7, .84), (1, 1.05)), 'lip': ((0, .92), (.45, .84), (.75, 1.10), (.92, 1.16), (1, .72)), 'end': ((0, 1.0), (.12, 1.18), (.30, .92), (.62, .86), (.80, 1.10), (1, .95))}
def strap(o, q, R, l0, l1, nails=(), shape='arm'):
    """hand-forged iron filling roughly the corners q = near start, far start, far end, near end: drawn out under the hammer, so its width swells and thins, its edges waver and no two are alike; blackened, with rust in the hollows. nails: heads that stand proud of it"""
    P = np.array(q, f32); sd = float(P.sum() * 1.37 % 97); r = np.random.default_rng(int(sd * 100)); ts = np.linspace(0, 1, 26); k = np.interp(ts, *zip(*SHAPES[shape])); L_, R_ = [], []
    for t, w in zip(ts, k):
        a, b_ = P[0] + (P[3] - P[0]) * t, P[1] + (P[2] - P[1]) * t; m, d = (a + b_) / 2, (b_ - a) / 2; n = d / max(float(np.hypot(*d)), .01); bend = .13 * np.sin(t * 3.1 + sd) * np.sin(np.pi * t); f = lambda z: .085 * np.sin(t * 9 + sd * z) + .055 * np.sin(t * 21 + sd * 2.3 * z); L_.append(tuple(m - d * w + n * (bend + f(1.)))); R_.append(tuple(m + d * w + n * (bend + f(1.7))))
    pts = L_ + R_[::-1]; A = np.array(pts); c, x, y = win(A[:, 0].min() - .8, A[:, 1].min() - .8, A[:, 0].max() + .8, A[:, 1].max() + .8); im = Image.new('L', (W, H), 0); ImageDraw.Draw(im).polygon([(u * Q, v * Q) for u, v in pts], fill=255); m = np.asarray(im.filter(ImageFilter.GaussianBlur(.7)), f32)[c] / 255; core = np.asarray(im.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2)), f32)[c] / 255
    a, b_ = (P[0] + P[1]) / 2, (P[2] + P[3]) / 2; e = b_ - a; t = np.clip(((x - a[0]) * e[0] + (y - a[1]) * e[1]) / float(e @ e), 0, 1); z = 1.5 * blur(m, 2.6)
    for _ in range(int(5 + 3 * np.hypot(*e))): i_ = r.integers(0, len(ts)); w_ = r.uniform(.1, .9); hx, hy = np.array(L_[i_]) * w_ + np.array(R_[i_]) * (1 - w_); z = z - r.uniform(.10, .24) * np.exp(-((x - hx) ** 2 + (y - hy) ** 2) / r.uniform(.22, .42) ** 2)      # the marks of the hammer
    gy, gx = np.gradient(z); L = .60 * (l0 + (l1 - l0) * t) * (1 + .10 * tex(N1, x / 10 + sd, y / 10, 1.)) + (gx * -.5 + gy * -.8) * Q * .125; L = L * (.30 + .70 * core); col = ramp(np.clip(L, .025, 1), R); rust = sm(tex(N2, x / 11 + sd, y / 11, 1.) + .5 * tex(N3, x / 6, y / 6 + sd, 1.), .25, 1.6)[..., None] * .55; col = col * V(1.03, .97, .92); col = col * (1 - rust) + lum_(col)[..., None] * V(1.75, .82, .42) * rust; lay(o, c, col, m)
    b = Brush()
    for p in nails:
        u, v = p[0] + r.uniform(-.12, .12), p[1] + r.uniform(-.12, .12); h = [(u + .40 * k_ * np.cos(g), v + .38 * k_ * np.sin(g)) for g, k_ in zip(np.arange(5) * 1.257 + r.uniform(0, 1.2), r.uniform(.82, 1.15, 5))]; b.poly([(u + (a_ - u) * 1.12 + .16, v + (c_ - v) * 1.12 + .22) for a_, c_ in h], V(.012, .008, .006), .9); b.poly(h, V(.20, .175, .155)); b.poly([(u + (a_ - u) * .62 - .09, v + (c_ - v) * .62 - .11) for a_, c_ in h], V(.40, .37, .34)); b.oval(u - .13, v - .16, .11, .10, V(.66, .63, .59))
    o[:] = b.onto(o, .7)
def side_shelf(o, W_, I_, left, h, seed):
    """h: height of the board's top below the eye"""
    p = side(left); th, S0, S1 = 1.7, 1.0, .665; n = .0072; bot = h + th; leg = bot + (7.6 if h > 12 else 6.0)
    under(o, [p(S0, 0, bot), p(S1, 0, bot), p(S1, 0, bot + 3.4), p(S0, 0, bot + 3.4)], .6, .7)
    for k, s in enumerate((S0 - .006, .844, .695)):      # the legs, nailed to the wall under the board
        w = n if k else n * .9; under(o, [p(s + w - .012, 0, bot), p(s - w - .012, 0, bot), p(s - w - .012, 0, leg + .5), p(s + w - .012, 0, leg + .5)], .45, .4); top_ = bot - .5; strap(o, [p(s + w, 0, top_), p(s - w, 0, top_), p(s - w, 0, leg), p(s + w, 0, leg)], I_, .28, .66, [p(s, 0, leg - (leg - top_) * .20)], 'leg')
        q = [p(s, 0, bot), p(s, 0, bot + 1.0), p(s, 1, bot + 1.0), p(s, 1, bot)]; strap(o, q, I_, .20, .5)
    p_ = lambda q, l, s_, **k: plank(o, q, W_, l, s_, **{'chamfer': .25, **k})
    if h > 12: p_([p(S0, 0, h), p(S0, 1, h), p(S1, 1, h), p(S1, 0, h)], .60, seed)
    p_([p(S0, 1, h), p(S0, 1, bot), p(S1, 1, bot), p(S1, 1, h)], .56, seed + 1)
    q = [p(S0, 0, h), p(S0, 0, bot), p(S0, 1, bot), p(S0, 1, h)]; p_(q, .42, seed + 2)
    under(o, [p(S1 + .03, 1, h), p(S1, 1, h), p(S1, 1, bot), p(S1 + .03, 1, bot)], .3, .8)
    strap(o, [p(S0, 0, h + .5), p(S0, 0, bot + .3), p(S0, 1, bot + .3), p(S0, 1, h + .5)], I_, .24, .74, [p(S0, .24, h + 1.25)], 'end')      # the front iron lies along the end of the board
    for k, s in enumerate((S0 - .004, .844, .695)): strap(o, [p(s + n * 1.05, 1, bot + 1.0), p(s - n * 1.05, 1, bot + 1.0), p(s - n * 1.05, 1, h - .35), p(s + n * 1.05, 1, h - .55)], I_, .36, .80 if k != 1 else .60, (), 'lip')      # each arm ends in a lip turned up over the edge
def back_shelf(o, W_, I_, y, seed):
    """y: height of the board's front edge in the picture"""
    h = (y - 52) / 1.07; bot = h + 2.2; X0, X1 = 104.2, 157.8; leg = bot + 5.9; pl = lambda q, l, s_: plank(o, q, W_, l, s_, chamfer=.25); under(o, [back(X0, 0, bot), back(X1, 0, bot), back(X1, 0, bot + 3.6), back(X0, 0, bot + 3.6)], .6, .7)
    for X, lean in ((105.0, .12), (130.7, -.18), (156.8, .10)):
        under(o, [back(X - .2, 0, bot), back(X + 1.5, 0, bot), back(X + 1.5, 0, leg + .5), back(X - .2, 0, leg + .5)], .45, .4); strap(o, [back(X - .75, 0, bot + .6), back(X + .75, 0, bot + .6), back(X + .75 + lean, 0, leg), back(X - .75 + lean, 0, leg)], I_, .30, .62, [back(X + lean, 0, leg - (leg - bot - .6) * .20)], 'leg')
    pl([back(X0, 1, h), back(X0, 0, h), back(X1, 0, h), back(X1, 1, h)], .56, seed); pl([back(X0, 1, h), back(X0, 1, bot), back(X1, 1, bot), back(X1, 1, h)], .64, seed + 1)
    strap(o, [back(X0, 0, h), back(X0 + 1.1, 0, h), back(X0 + 1.1, 1, h), back(X0, 1, h)], I_, .22, .45)
    for X in (105.0, 130.7, 156.8): X = X if X > 106 else X0 + .7; strap(o, [back(X - .7, 1, bot + .6), back(X + .7, 1, bot + .6), back(X + .7, 1, h - .3), back(X - .7, 1, h - .6)], I_, .38, .84, (), 'lip')
def shelves(o, W_, I_):
    back_shelf(o, W_, I_, 72.6, 130); back_shelf(o, W_, I_, 86.6, 134)
    for left in (True, False): side_shelf(o, W_, I_, left, 5.0, 140 if left else 150); side_shelf(o, W_, I_, left, 34.6, 145 if left else 155)
def mask(o, R):
    """a Skorl's face as a mask, leaning on the wall: bald brow, two eye holes, broad snout, tusks, heavy jaw"""
    O = [(83.0, 45.8), (84.8, 46.5), (85.9, 48.0), (86.0, 49.8), (85.6, 51.2), (86.3, 53.0), (86.2, 54.8), (85.0, 56.1), (82.0, 56.2), (80.8, 55.0), (80.5, 53.0), (80.9, 51.2), (80.4, 49.7), (80.5, 47.9), (81.4, 46.5)]; from paint_blackfriars import curve
    O = [tuple(p) for p in curve(O + O[:1], 6)]; under(o, [(x + 1.0, y + .7) for x, y in O], .55, .6); c, x, y = win(79, 44.6, 88, 57.6); im = Image.new('L', (W, H), 0); ImageDraw.Draw(im).polygon([(a * Q, b_ * Q) for a, b_ in O], fill=255); m = np.asarray(im.filter(ImageFilter.GaussianBlur(.8)), f32)[c] / 255
    g = lambda cx, cy, rx, ry: np.exp(-((x - cx) / rx) ** 2 - ((y - cy) / ry) ** 2); z = 2.4 * blur(m, Q * .9) + 1.1 * g(83.2, 47.8, 2.4, 1.9) + .55 * g(83.3, 49.2, 3.0, .75) - .55 * (g(81.9, 50.7, .8, .5) + g(84.9, 50.7, .8, .5)) + 1.0 * g(83.4, 51.0, .95, 1.1) + 1.0 * g(83.4, 54.5, 2.9, .95) - .3 * g(83.4, 52.8, 1.6, .3) + .3 * (g(81.4, 52.2, .6, .8) + g(85.5, 52.2, .6, .8))
    gy, gx = np.gradient(z); L = .56 + (-gx * -.62 + gy * .95) * Q * .27 + .05 * tex(N1, x / 9, y / 9, 1.) + .04 * tex(N3, x / 7, y / 7, 1.); L = L * (1 - .18 * sm(x, 84.6, 86.2)) + .12 * g(83.2, 54.2, 2.4, .5) + .08 * g(82.4, 48., 1.3, 1.1); lay(o, c, ramp(np.clip(L, .06, 1), R), m)
    D = V(.050, .020, .016); b = Brush(); b.poly([(81.1, 50.0), (82.5, 50.55), (82.4, 50.95), (81.6, 50.9)], D); b.poly([(85.6, 50.0), (84.3, 50.55), (84.4, 50.95), (85.1, 50.9)], D); [b.oval(q, 51.7, .2, .14, D) for q in (83.05, 83.8)]; b.poly([(82.2, 52.55), (83.4, 52.4), (84.7, 52.55), (84.7, 52.9), (83.4, 52.95), (82.2, 52.9)], D)
    b.line([(80.9, 49.75), (82.6, 50.4), (83.4, 50.5), (84.2, 50.4), (85.7, 49.75)], .2, ramp(np.array(.20), R), .6)
    for q, s in ((82.0, -1), (85.0, 1)): b.poly([(q - .36, 53.5), (q + .36, 53.5), (q + .25 * s, 51.75)], V(.80, .77, .70)); b.line([(q - .06, 53.2), (q + .18 * s, 52.1)], .16, V(.97, .95, .90))
    [b.line(q, .16, ramp(np.array(.22), R), .7) for q in ([(82.2, 48.4), (83.2, 48.15), (84.3, 48.4)], [(82.5, 55.3), (83.4, 55.45), (84.3, 55.3)])]; o[:] = b.onto(o, .7)
def curved(pts, n=8):
    from paint_blackfriars import curve
    return [tuple(p) for p in curve(pts, n)]
def filled(pts, soft=.8):
    im = Image.new('L', (W, H), 0); ImageDraw.Draw(im).polygon([(a * Q, b_ * Q) for a, b_ in pts], fill=255); return np.asarray(im.filter(ImageFilter.GaussianBlur(soft)), f32) / 255
def vessel(prof):
    """the round body for a profile (height, half width): widths by a smooth curve"""
    p = np.array(curved([(a, b_) for a, b_ in prof], 10), f32); return lambda y: np.interp(y, p[:, 0], p[:, 1])
def pot(o, cx, y0, y1, rim, belly, yb, foot, yh, seed, lum, ear, CL, I_):
    """a big-bellied clay pot, seen a little from above: most of it in shadow, one narrow light, an iron hoop that follows the round. y0 mouth, y1 floor, yb widest, yh hoop"""
    w = vessel([(y0, rim), (y0 + 1.6, rim * .80), (y0 + 3.4, rim * .95), ((y0 + yb) / 2 + 1.2, belly * .86), (yb, belly), ((yb + y1) / 2 + .5, belly * .86), (y1 - 1.6, foot * 1.12), (y1, foot)]); b = Brush(); b.oval(cx + 1.8, y1 - .2, belly * 1.05, 1.5, V(0, 0, 0), .75); o[:] = b.onto(o, 6)
    q = curved([(cx - rim * .85, y0 + 1.2), (cx - belly * .80, y0 + 1.5), (cx - belly * .98, y0 + 3.4), (cx - belly * .80, y0 + 5.6)]); b = Brush(); b.line(q, 1.5, ramp(np.array(.05), CL)); b.line(q, 1.0, ramp(np.array(ear), CL)); b.line([(a - .1, c - .2) for a, c in q[:len(q) * 2 // 3]], .3, ramp(np.array(ear * 1.6), CL), .8); o[:] = b.onto(o, 1.)
    c, x, y = win(cx - belly - 1.5, y0 - 2, cx + belly + 1.5, y1 + 2); wob = .10 * tex(N1, x / 40 + seed, y / 9, 1.); hw = np.maximum(w(np.clip(y, y0, y1)) + wob, .2); u = np.clip((x - cx) / hw, -1, 1); z = np.sqrt(1 - u * u); yy = np.clip((y - y0) / (y1 - y0), 0, 1)
    up = .80 + .28 * np.exp(-((y - (yb - 3)) / 4.2) ** 2) - .34 * sm(yy, .72, 1.0); L = .06 + .13 * sm(u, .7, -.6) + lum * .92 * np.exp(-(np.abs(u + .20) / np.where(u < -.2, .52, .42)) ** 1.8) * up; g = 1 + .10 * tex(N1, x / 16 + seed, y / 12, 1.) + .06 * tex(N3, x / 9, y / 9 + seed, 1.) + .09 * tex(N2, x / 34, y / 26 + seed, 1.) - .30 * sm(tex(N2, x / 26 + seed, y / 20, 1.), .3, 1.6) + .02 * np.sin(y * 5 + .8 * u); foot_y = y1 + .26 * foot * (z - 1) + .3
    m = sm((1 - np.abs((x - cx) / hw)) * hw, -.05, .22) * sm(y - y0, -.05, .15) * sm(foot_y - y, -.05, .2); lay(o, c, ramp(np.clip(L * g, .02, 1), CL), m)
    d = np.abs(y - (yh - 1.0 + .20 * belly * z)); H_ = .09 + .50 * np.exp(-((u + .22) / .24) ** 2) + .13 * sm(u, .3, -.9); H_ = H_ * (1 + .16 * tex(N1, x / 9, y / 9 + seed, 1.) + .12 * tex(N3, x / 7, y / 7, 1.)) * (1 - .35 * sm(d, .35, .75)); e = sm((1.03 - np.abs((x - cx) / hw)) * hw, -.05, .2); lay(o, c, o[c] * .35, sm(1.15 - d, 0, .35) * e * .8); lay(o, c, ramp(np.clip(H_, .02, 1), I_), sm(.78 - d, -.05, .15) * e)
    b = Brush(); C = lambda l: ramp(np.array(l), CL); b.oval(cx, y0, rim + .25, rim * .30 + .25, C(.10)); b.oval(cx, y0 - .1, rim, rim * .30, C(.20 + .16 * lum)); b.oval(cx + .1, y0 + .05, rim * .76, rim * .20, C(.03)); b.line([(cx + rim * .92 * np.cos(t), y0 - .05 + rim * .27 * np.sin(t)) for t in np.linspace(1.7, 3.3, 14)], .32, C(.34 + .4 * lum), .7); o[:] = b.onto(o, 1.4)
def demijohn(o, cx, y0, ys_, y1, neck, wide, foot, seed, CL, WK):
    """a dusty clay bottle standing in a coarse straw basket: thick strands over and under, no two alike. ys_: where the basket begins"""
    b = Brush(); b.oval(cx + 1.4, y1 - .1, foot * 1.5, 1.2, V(0, 0, 0), .75); o[:] = b.onto(o, 5); r = np.random.default_rng(seed)
    w = vessel([(y0, neck), (y0 + 1.4, neck * .82), (y0 + 3.6, neck * 1.0), ((y0 + ys_) / 2 + 1.2, wide * .70), (ys_ - 1.2, wide * .98), (ys_ + 1, wide)]); c, x, y = win(cx - wide - 1.5, y0 - 1.4, cx + wide + 1.5, ys_ + 2.4); hw = np.maximum(w(np.clip(y, y0, ys_ + 1)), .2); u = np.clip((x - cx) / hw, -1, 1); z = np.sqrt(1 - u * u)
    L = (.27 + .56 * np.exp(-(np.abs(u - .06) / .56) ** 2.)) * (1 - .30 * sm(y, ys_ - 2.6, ys_ + .6)) * (1 + .09 * tex(N1, x / 18 + seed, y / 14, 1.) + .05 * tex(N3, x / 9, y / 9, 1.) - .20 * sm(tex(N2, x / 24 + seed, y / 18, 1.), .6, 1.6)); lay(o, c, ramp(np.clip(L, .02, 1), CL), sm((1 - np.abs((x - cx) / hw)) * hw, -.05, .22) * sm(y - y0, -.05, .15) * sm(ys_ + .3 * wide * z * .5 - y + .6, 0, .2))
    b = Brush(); C = lambda l: ramp(np.array(l), CL); b.oval(cx, y0, neck + .2, neck * .32 + .15, C(.14)); b.oval(cx, y0 - .1, neck, neck * .30, C(.50)); b.oval(cx + .05, y0, neck * .66, neck * .17, C(.05)); o[:] = b.onto(o, 1.)
    n = max(4, int(round((y1 - ys_) / 1.45))); hs = np.linspace(ys_, y1 - .75, n + 1); wd = vessel([(ys_ - .1, wide * 1.04), ((ys_ + y1) / 2, wide * .93), (y1, foot)])
    for k, h in enumerate(hs):
        W1 = float(wd(h)) * (1 + r.uniform(-.025, .025)); sg = .16 * W1; th = (y1 - ys_) / n * (.64 if k else .74) * r.uniform(.94, 1.08); c, x, y = win(cx - W1 - 1, h - 1.6, cx + W1 + 1, h + sg + 1.8); u = np.clip((x - cx) / W1, -1, 1); z = np.sqrt(1 - u * u); mid = h + sg * (z - .4) + .08 * np.sin(x * r.uniform(.5, 1.2) + k * 2.3) + .07 * tex(N1, x / 12 + k, 0 * y + seed, 1.); v = (y - mid) / th; an = np.arcsin(np.clip(u, -.999, .999)); s_ = an * W1 / 1.75 + k * .5 + .16 * tex(N2, x / 14 + k, 0 * y + seed, 1.); fr = s_ - np.floor(s_); hs_ = hash1(np.floor(s_).astype(int) + 40 + k * 17, seed)
        L = (.20 + .52 * np.maximum(.10 * u + z * .95, 0) ** 1.6) * (1 - .50 * np.clip(np.abs(v + .22), 0, 1.2) ** 1.6) * (.72 + .42 * hs_) * (.42 + .72 * np.sin(np.pi * fr) ** .8) * (1 + .12 * tex(N3, x / 6 + k, y / 6, 1.)) * (1 - .22 * k / n); e = (1 - np.abs((x - cx) / W1)) * W1; lay(o, c, V(.05, .010, .002) * np.ones(x.shape + (1,), f32), sm(1.22 - np.abs(v), 0, .25) * sm(e, -.1, .2)); lay(o, c, ramp(np.clip(L, .02, 1), WK), sm(1 - np.abs(v), 0, .25) * sm(e, -.1, .25))
    for _ in range(16): t = r.uniform(-.8, .8); h = r.uniform(ys_, y1 - 1.5); W1 = float(wd(h)) * np.sin(t * 1.4); b = Brush(); b.line([(cx + W1, h + .8), (cx + W1 + r.uniform(-.9, .9), h + r.uniform(-.5, 1.4))], .16, ramp(np.array(r.uniform(.4, .8)), WK), .8); o[:] = b.onto(o, .6)
def sack(o, SK):
    """a slumped sack of coarse cloth with its neck rolled down over the grain; the deep fold on the left is the original's. Returns its outline"""
    O = curved([(70.6, 125.6), (73.0, 123.6), (77.0, 122.6), (81.4, 122.7), (85.0, 124.6), (86.6, 127.6), (86.9, 130.4), (88.4, 133.4), (89.3, 136.8), (88.3, 139.4), (85.4, 140.4), (81.0, 140.9), (76.4, 140.2), (72.2, 139.9), (69.4, 138.6), (68.9, 135.8), (70.1, 132.8), (71.0, 130.2), (69.9, 128.0), (70.6, 125.6)], 8); under(o, [(68, 137.6), (90, 137.6), (93, 141.4), (70, 142)], .75, .9); m = filled(O, 1.4); c, x, y = win(66, 120, 92, 143); r = np.random.default_rng(4); M = m[c]
    g = lambda cx, cy, rx, ry, a=0.: np.exp(-(((x - cx) * np.cos(a) + (y - cy) * np.sin(a)) / rx) ** 2 - ((-(x - cx) * np.sin(a) + (y - cy) * np.cos(a)) / ry) ** 2)
    def ln(p, w): return np.exp(-(np.minimum.reduce([np.hypot(x - a, y - b_) for a, b_ in curved(p, 10)]) / w) ** 2)
    z = 4.2 * blur(M, Q * 1.6) + 1.5 * g(74.2, 135.6, 3.4, 2.6, .5) + 1.7 * g(85.6, 136.2, 2.4, 3.6) + .8 * g(80.6, 137.4, 3.0, 2.2); folds = (([(73.4, 130.4), (75.6, 132.8), (78.0, 135.0), (78.6, 137.4)], .62, 1.5), ([(80.0, 132.8), (80.9, 134.8), (80.7, 136.8)], .42, .6), ([(84.4, 131.6), (83.6, 134.4), (83.9, 136.8), (83.5, 138.2)], .42, .7), ([(71.2, 131.6), (71.8, 134.0), (70.6, 137.0)], .40, .6), ([(86.6, 131.2), (87.0, 134.0), (87.6, 136.4)], .36, .5))
    for p, w_, d in folds: z = z - d * ln(p, w_) + .35 * d * ln([(a + .9, b_ - .2) for a, b_ in p], w_ * 1.1)
    z = z + .10 * tex(N1, x / 26, y / 26, .9); gy, gx = np.gradient(z); L = .44 + (gx * -.40 + gy * .62) * Q * .17 + .20 * g(75.4, 134.4, 1.9, 2.3, .6) + .20 * g(86.4, 134.6, 1.5, 3.4) - .24 * ln(folds[0][0], .8) - .30 * sm(y, 137.4, 141) - .14 * sm(x, 72, 69); weave = np.sin((x * .94 + y * .34 + .06 * z) * 12.5) * np.sin((y * .94 - x * .34 + .06 * z) * 12.5); L = L * (1 + .09 * weave + .07 * tex(N3, x / 9, y / 9, 1.) - .14 * sm(tex(N2, x / 30, y / 24, 1.), .6, 1.7)); lay(o, c, ramp(np.clip(L, .03, 1), SK), M)
    th, cx, cy = .20, 78.6, 127.2; rot = lambda a, b_: (cx + a * np.cos(th) - b_ * np.sin(th), cy + a * np.sin(th) + b_ * np.cos(th)); X = (x - cx) * np.cos(th) + (y - cy) * np.sin(th); Y = -(x - cx) * np.sin(th) + (y - cy) * np.cos(th); an = np.arctan2(Y / 4.2, X / 7.9); wob = .30 * np.sin(an * 3 + 1.) + .20 * np.sin(an * 5 + .4) + .12 * np.sin(an * 9 + 2); rr = np.hypot(X / 7.9, Y / 4.2); dist = (rr - .90) * 5.4 - .5 * wob      # the rolled neck: a thick soft ring with gathers
    lay(o, c, o[c] * .30, sm(2.3 - dist, 0, 1.1) * sm(Y, -.5, 2.) * .75); t = np.clip(dist / 1.0, -1, 1); round_ = np.sqrt(1 - t * t); gather = np.sin(an * 17 + 1.6 * np.sin(an * 3) + 1.2 * t); lay_ = (.30 + .42 * np.clip(round_ * .7 - t * np.sin(an) * .55 - t * np.cos(an) * .25, 0, 1.2)) * (1 + .20 * gather * (.4 + .6 * np.abs(t))) * (1 + .08 * weave + .06 * tex(N3, x / 9, y / 9, 1.)); lay(o, c, ramp(np.clip(lay_, .04, 1), SK), sm(1.0 - np.abs(dist), 0, .28))
    inn = sm(-.88 - dist, -.1, .3); mound = 1 - (X / 6.2) ** 2 - ((Y + .3) / 3.1) ** 2; lay(o, c, ramp(np.clip(.20 + .20 * np.clip(mound, 0, 1), 0, 1), SK), inn)      # the grain: small, heaped, dark at the edge
    b = Brush()
    for _ in range(1100):
        a, q = r.uniform(0, 2 * np.pi), np.sqrt(r.uniform(0, 1)); gx_, gy_ = rot(6.5 * q * np.cos(a), 3.2 * q * np.sin(a)); l = .22 + .46 * (1 - q ** 2.2) * r.uniform(.6, 1.15) + .10 * (gx_ < cx) * r.uniform(0, 1); s = r.uniform(.13, .2); b.oval(gx_ + .06, gy_ + .09, s * 1.2, s, ramp(np.array(l * .35), SK), .8); b.oval(gx_, gy_, s * 1.25, s * .85, ramp(np.array(min(l, .95)), SK))
    k = b.onto(o, .7); o[c] = o[c] * (1 - inn[..., None]) + k[c] * inn[..., None]
    return m[..., None]
