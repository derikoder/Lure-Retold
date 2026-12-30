"""Kitchen tools and meat for room 43 without any drawn outline: old iron, worn wood and pewter in the original's dull tones, their edges just turning away into shade."""
from room_kit import *
IRON = ((0, (.012, .011, .012)), (.3, (.105, .102, .112)), (.6, (.270, .268, .300)), (1, (.60, .60, .63)))
PEWT = ((0, (.03, .022, .016)), (.35, (.170, .135, .098)), (.65, (.340, .292, .232)), (1, (.60, .54, .45)))
HOT = ((0, (.03, .005, .002)), (.25, (.230, .020, .008)), (.5, (.480, .190, .060)), (.75, (.780, .490, .280)), (1, (1.0, .90, .74)))
HAFT = ((0, (.03, .012, .005)), (.4, (.215, .100, .045)), (.7, (.400, .215, .110)), (1, (.62, .40, .25)))
def made(o, draw, R=IRON, lum=.52, seed=1, fat=.8, rough=1.0):
    """a thing made by hand: draw(b, white) gives its shape; the shape swells by `fat` px and is lit from the upper left"""
    lum = lum * (1.30 if R is IRON else 1.10); b = Brush(); draw(b, V(1, 1, 1)); a = np.asarray(b.im, f32)[..., 3] / 255; ys_, xs_ = np.where(a > .02)
    if not len(ys_): return o
    c = (slice(max(ys_.min() - 24, 0), ys_.max() + 24), slice(max(xs_.min() - 24, 0), xs_.max() + 24)); a, x, y = a[c], GX[c], GY[c]; g1, g2 = tex(N1, x / 14 + seed, y / 14, 1.), tex(N3, x / 7, y / 7 + seed, 1.); m = sm(blur(a, 1.6) + .05 * g1, .36, .66); d = np.clip(blur(a, fat * Q * .5) * 2 - 1, 0, 1); h = blur((np.sqrt(d) * fat + .02 * g2).astype(f32), 1.2); gy, gx = np.gradient(h, 1. / Q); L = lum * np.clip(.74 - .52 * (gx * KEY[0] + gy * KEY[1]), .28, 1.5) * (1 + rough * (.09 * g1 + .07 * g2)) * (.80 + .20 * sm(d, 0, .5)); rust = sm(g1 + .6 * g2, .8, 2.) * (R is IRON); col = ramp(np.clip(L, 0, 1), R).astype(f32); col = col * (1 - .5 * rust[..., None]) + lum_(col)[..., None] * V(1.35, .92, .62) * .5 * rust[..., None]; lay(o, c, np.clip(col, 0, 1).astype(f32), m); return o
def disc(o, x, y, a, b_, R, lum, seed, hollow=.5):
    """a round thing seen from the front: rim and a dished middle"""
    made(o, lambda b, w: b.oval(x, y, a, b_, w), R, lum, seed, .7); made(o, lambda b, w: b.oval(x + .15, y + .15, a * .74, b_ * .74, w), R, lum * hollow, seed + 1, .3); return o
def hung_tools(o):
    """knife and ladle on the wall"""
    made(o, lambda b, w: b.oval(195.4, 63.4, .95, 1.5, w, w=.7), IRON, .50, 1, .4); made(o, lambda b, w: b.poly([(194.4, 65.4), (196.5, 65.4), (196.8, 70), (196.5, 76.4), (194.2, 76.4), (194.1, 70)], w), HAFT, .62, 2, .9); made(o, lambda b, w: b.poly([(193.3, 76.2), (196.8, 76.2), (196.9, 82), (196.6, 87.4), (195.2, 84.9), (193.9, 80.8)], w), IRON, .66, 3, .5)
    made(o, lambda b, w: b.line([(220.9, 65.6), (220.7, 62.6), (222, 61.3), (223.3, 62.7), (223.0, 65.6), (222, 66.6), (220.9, 65.6)], .75, w), IRON, .54, 4, .4); made(o, lambda b, w: b.poly([(221.5, 66), (222.6, 66), (222.9, 80), (221.2, 80)], w), IRON, .60, 5, .6); return disc(o, 222, 82, 2.8, 2.8, IRON, .56, 6, .42)
def front_tools(o):
    """fork, pan and grid along the front of the range"""
    made(o, lambda b, w: (b.line([(214.4, 114.8), (214.4, 122.4)], .95, w), b.line([(212.5, 128), (212.6, 124.6), (213.4, 122.8), (214.4, 122.2), (215.5, 122.8), (216.3, 124.7), (216.5, 127.7)], .85, w)), IRON, .56, 11, .5); made(o, lambda b, w: b.line([(231, 114.8), (231.1, 121)], 1.0, w), IRON, .56, 12, .5); disc(o, 231, 124.6, 4.3, 4.0, IRON, .54, 13, .74)
    return made(o, lambda b, w: (b.line([(246.8, 114.8), (246.8, 122.6)], .9, w), [b.line(p, .8, w) for p in ([(242.3, 122.6), (251.3, 122.3)], [(242.6, 128.5), (250.9, 128.7)], [(242.6, 122.4), (242.7, 128.6)], [(245.4, 122.6), (245.3, 128.4)], [(248.1, 122.6), (248.3, 128.4)], [(251, 122.4), (250.9, 128.6)])]), IRON, .56, 15, .45)
def grid_on_chain(o):
    """the odd utensil on its chain, wooden handles down"""
    for k, x_ in enumerate((283.9, 288.2, 292.0)): made(o, lambda b, w: b.poly([(x_ - .7, 84), (x_ + .7, 84), (x_ + .95, 90), (x_ + .7, 95.4 - abs(x_ - 288) * .4), (x_ - .7, 95.4 - abs(x_ - 288) * .4), (x_ - .85, 90)], w), HAFT, .60, 21 + k, .8)
    for k in range(5): y0 = 58.6 + 3.9 * k; made(o, (lambda b, w: b.oval(287.4, y0 + 1.6, .95, 1.9, w, w=.6)) if k % 2 == 0 else (lambda b, w: b.line([(287.4, y0 - .4), (287.4, y0 + 3.6)], .65, w)), IRON, .50, 24 + k, .4)
    made(o, lambda b, w: (b.line([(283.4, 78.4), (292.9, 78.2)], 1.3, w), b.line([(283.5, 85.3), (292.8, 85.5)], 1.2, w), [b.line([(x_, 78), (x_ + d_, 85.4)], 1.1, w) for x_, d_ in ((283.8, .1), (286.7, -.1), (289.7, .1), (292.5, -.1))]), IRON, .54, 30, .5); return o
def stones_top(o):
    """bottle, covered dish and the pile of plates on the range"""
    made(o, lambda b, w: b.poly([(187.6, 95.4), (189.2, 95.4), (189.1, 98.8), (190.8, 100.6), (191.3, 102.6), (190.2, 104.4), (188.4, 104.8), (186.6, 104.4), (185.5, 102.6), (186, 100.6), (187.7, 98.8)], w), IRON, .54, 41, 1.6)
    made(o, lambda b, w: b.oval(199.8, 101.6, 7.2, 1.8, w), PEWT, .56, 42, .8); under(o, [(194.4, 100.6), (205.0, 100.6), (205.0, 102.2), (194.4, 102.2)], .35, .5); made(o, lambda b, w: b.poly([(194.4, 101.2), (195.2, 98.8), (197.4, 97.0), (199.0, 96.4), (199.0, 95.2), (200.2, 95.2), (200.2, 96.4), (202, 97.0), (204.2, 98.8), (204.9, 101.2), (202, 102), (197.4, 102)], w), PEWT, .60, 43, 2.2); return o
def plates(o):
    r = np.random.default_rng(4)
    for k in range(7):
        y0, dx = 102.2 - 2.15 * k, (.3, -.4, .2, .5, -.3, .1, -.2)[k]; under(o, [(224.4 + dx, y0 + .6), (235.6 + dx, y0 + .6), (235.6 + dx, y0 + 1.7), (224.4 + dx, y0 + 1.7)], .38, .35); made(o, lambda b, w: b.oval(230 + dx, y0, 6.3, 1.55, w), PEWT, .47 + .02 * k + r.uniform(-.03, .03), 50 + k, .6)
    return made(o, lambda b, w: b.oval(229.8, 88.9, 4.9, .95, w), PEWT, .32, 60, .3)
def hob(o):
    """the opening in the top of the range, over the fire: its two sides run back to the same far point as the joints of the slabs, the inner wall glows"""
    s = lambda x, d: x - (x - 224) / 9.9 * d / 7.3; yf, yb = 103.5, 99.4; d = yf - yb; q = [(241, yf), (279.4, yf), (s(279.4, d), yb), (s(241, d), yb)]; c, x, y = win(236, 97.5, 282, 105.5); g, g1 = tex(N3, x / 22, y / 9, 1.), tex(N1, x / 16, y / 16, 1.); t = np.clip((y - yb) / d, 0, 1); mid = np.exp(-((x - 259.5) / 11) ** 2); L = (.10 + .30 * t + .52 * mid * (.45 + .55 * t)) * (1 + .13 * g + .10 * g1); a = inside(c, q, .14); lay(o, c, ramp(np.clip(L, 0, 1), HOT), a)
    b = Brush(); b.line([q[3], q[2]], .55, V(.045, .010, .004)); b.line([q[3], q[0]], .45, V(.05, .014, .006)); b.line([q[2], q[1]], .5, V(.30, .12, .045)); b.line([q[0], q[1]], .5, V(.62, .40, .22)); return b.onto(o, 1.4).astype(f32)
def meat(o, rgb):
    """the carcass as the original has it: one low heap of raw flesh, a pale haunch curling round, the rest sinking into shadow on the left"""
    P_ = [(84.6, 104.4), (88.4, 100.2), (92.2, 96.0), (97.2, 93.4), (103, 92.2), (108.6, 93.0), (113, 96.0), (117.2, 100.2), (119.4, 103.6), (116.6, 105.6), (110, 104.8), (103, 105.4), (99, 107), (93.6, 106.4), (89, 105.6)]; under(o, [(86, 104), (120, 104), (119, 108), (88, 108.4)], .62, 1.2); c, x, y = win(82, 89, 123, 111)
    from enlarge import flow
    b = Brush(); b.poly(P_, V(1, 1, 1)); a_ = np.asarray(b.im, f32)[..., 3] / 255; r, g_ = rgb[..., 0].astype(int), rgb[..., 1].astype(int); ar = (a_[Q // 2::Q, Q // 2::Q] > .4) & ~((r > 110) & (g_ < 70) & (np.arange(320)[None] > 108)) & ~((np.arange(320)[None] > 106) & (np.arange(192)[:, None] > 100) & (g_ < 20)); c, A, _ = flow(rgb, ar, .34, 1.7, .9); x, y = GX[c], GY[c]; al = blur(a_, 5.)[c]; n1, n2 = tex(N1, x / 18, y / 18, 1.), tex(N3, x / 9, y / 9, 1.); m = sm(al + .05 * n1, .36, .62); l = lum_(A); A = A * .74 + l[..., None] * V(1.02, .80, .62) * .26; A = A + V(.075, .026, .012) * (1 - sm(l, .02, .20))[..., None]; lay(o, c, np.clip(A * (.80 * (1 + .07 * n1 + .06 * n2) * (.62 + .38 * sm(al, .45, .95)))[..., None], 0, 1).astype(f32), m)
    b = Brush(); b.oval(115.4, 106.2, 4.4, 1.7, V(.20, .012, .006)); b.oval(115.2, 106.0, 3.7, 1.25, V(.36, .018, .009)); b.poly([(114.6, 107), (116.0, 107), (115.7, 110.4), (115.3, 111.3), (115.0, 110.2)], V(.30, .014, .007)); b.line([(113, 105.6), (115.4, 105.2), (117, 105.4)], .3, V(.62, .16, .11)); return b.onto(o, 1.6).astype(f32)
