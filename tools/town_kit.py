"""Shared by the streets (17, 18): plaster between black timbers, leaded panes, roof tiles, cobbles, flowers; everything stands where the original has it."""
from yard_kit import *
from hall_cast import grow
shrink = lambda m, k=1: ~grow(~m, k)
opened = lambda m, k=1: grow(shrink(m, k), k) & m
OAK = ((0, (.010, .009, .008)), (.5, (.085, .078, .070)), (1, (.230, .215, .195)))
def frame(o, L_, R=OAK, lum=.42, seed=1):
    """the dark timbers: (start, end, width)"""
    for k, (a, b, w) in enumerate(L_): plank(o, bar(a, b, w), R, lum * (.85 + .3 * float(hash1(np.array(k + seed), 7))), seed + k, chamfer=.5)
def plaster(o, rgb, m, seed=1, gain=1.0):
    """limewashed panels with the original's soft light: dark towards the wood, trowel marks, a few hair cracks"""
    m = parts(m, 12) > 0; w = m.astype(f32); c = np.stack([up(blur(rgb[..., j] / 255 * w, .7) / (blur(w, .7) + 1e-3)) for j in range(3)], -1); a = sm(up(blur(w, 1.0)) + .02 * tex(N1, GX / 20 + seed, GY / 20, 1.2), .40, .56); o[:] = o * (1 - a[..., None]) + np.clip(c * gain, 0, 1) * a[..., None]; g = .035 * tex(N2, GX / 30 + seed, GY / 30, .9) + .04 * tex(N1, GX / 9, GY / 14 + seed, 1.2) + .02 * tex(N3, GX / 8, GY / 8, 1.0); cr = np.exp(-(tex(N2, GX / 24 + seed * .7, GY / 24, .55) / .022) ** 2) * sm(tex(N1, GX / 26, GY / 26 + seed, .7), .7, 1.3); o *= (1 + a * (g - .30 * cr))[..., None]
def panes(o, q, cx, cy, px, py, lum=.42, seed=1, bars=(), tint=(1, 1, 1), square=False, skew=0.):
    """leaded glass filling the outline q; a crossing of the leads lies at (cx, cy), the next px to the side and py below; bars: upright glazing bars (x, y0, y1)"""
    c, x, y = win(min(p[0] for p in q), min(p[1] for p in q), max(p[0] for p in q), max(p[1] for p in q)); u, v = (x - cx) / px, (y - skew * (x - cx) - cy) / py; p_, q_ = (u, v) if square else (u + v, u - v); ip, iq = np.floor(p_), np.floor(q_); f = np.minimum(np.minimum(p_ - ip, 1 - p_ + ip) * (px if square else px * .707), np.minimum(q_ - iq, 1 - q_ + iq) * (py if square else py * .707)); i = (ip * 31 + iq * 57 + 900 + seed).astype(int); m = sm(np.minimum.reduce(edges(q, x, y)), -.05, .15)
    glass = V(.030, .034, .036) * (.35 + 1.5 * hash1(i, 91) ** 3 + .9 * (hash1(i, 92) > .88) * (p_ - ip))[..., None]; lay(o, c, glass, m); L = lum * (.72 + .5 * hash1((ip * 3 + iq + 500).astype(int), 94)); knot = np.exp(-(np.maximum(np.abs(p_ - np.round(p_)), np.abs(q_ - np.round(q_))) * min(px, py) / .42) ** 2); d = np.clip(1.15 - f / .30, 0, 1); lay(o, c, np.clip(V(*tint) * (L * (.75 + .35 * d) + .22 * knot)[..., None], 0, 1), sm(.31 - f, -.02, .16) * m)
    for bx, y0, y1 in bars: b = Brush(); b.line([(bx, y0), (bx, y1)], 1.15, V(.10, .10, .10)); b.line([(bx - .1, y0), (bx - .1, y1)], .62, V(*tint) * lum * 1.1); o[:] = b.onto(o)
def cobbles(o, rgb, m, R, seed=1, gain=1.75, floor=16, shade=1.6):
    """the fine paving, stone by stone from the original's own speckle, on dark earth"""
    y = lum_(rgb.astype(f32) / 255); w = m.astype(f32); lt = blur(y * w, shade) / (blur(w, shade) + .02); a = sm(up(blur(w, .5)), .35, .6); bed = ramp(np.clip(up(lt) * .80 * (1 + .25 * grain(seed, 1.2, 2.6)), 0, 1), R); o[:] = o * (1 - a[..., None]) + bed * a[..., None]; P = hulls(tiles(rgb, m, 1.1, 1.3, 1.0, 1.0, floor, 2, 3, 5), -.42, .5); carved(o, P, .62 * lt + .38 * y, R, seed=seed, gap=.0, round_=1.0, wob=.12, rough=.55, own=.26, bed=.34, gain=gain); return P
def flowers(o, rgb, m, seed=4, r_=(.5, .85)):
    """blossoms in the original's colours, one for each coloured pixel or two"""
    R = np.random.default_rng(seed); b = Brush(); a = rgb.astype(f32) / 255
    for y, x in zip(*np.where(m)):
        c = a[y, x]; r = R.uniform(*r_); t0 = R.uniform(0, 6); px, py = x + R.uniform(.25, .75), y + R.uniform(.25, .75); b.oval(px + .15, py + .3, r * 1.2, r, V(.01, .02, .01), a=.6)
        for k in range(5): t = t0 + k * 1.2566; b.oval(px + r * .60 * np.cos(t), py + r * .52 * np.sin(t), r * .48, r * .42, np.clip(c * (.92 + .30 * np.sin(-t)), 0, 1))
        b.oval(px, py, r * .26, r * .22, V(.80, .62, .20))
    o[:] = b.onto(o)
def leafage(o, rgb, m, seed=1, size=(1.3, 2.2), near=.8, gain=1.1, shade=.75, lean=.75):
    """bushes of plain pointed leaves, one where the original has a stroke of green, in that green, hanging over each other"""
    R = np.random.default_rng(seed); ys_, xs_ = np.where(m); L_ = []; cell = {}
    for i in R.permutation(len(xs_)):
        px, py = xs_[i] + R.uniform(0, 1), ys_[i] + R.uniform(-.3, .7); k = (int(px // 2), int(py // 2))
        if all((px - q[0]) ** 2 + (py - q[1]) ** 2 > near for a in (-1, 0, 1) for b_ in (-1, 0, 1) for q in cell.get((k[0] + a, k[1] + b_), ())): q = (px, py, rgb[ys_[i], xs_[i]] / 255 * gain * R.uniform(.62, 1.32), R.uniform(*size)); L_.append(q); cell.setdefault(k, []).append(q)
    s = Brush(); b = Brush(); [s.oval(x + .2, y + .9, z * .6, z * .6, V(0, 0, 0)) for x, y, c, z in L_]; sh = np.asarray(s.im.filter(ImageFilter.GaussianBlur(Q * .45)), f32)[..., 3:] / 255; o = (o * (1 - shade * sh)).astype(f32)
    for x, y, c, z in sorted(L_, key=lambda q: -q[1]):
        a = np.pi / 2 + R.normal(0, lean); u, v = np.cos(a), np.sin(a); T = lambda l, w: (x + (l * u - w * v) * z, y + (l * v + w * u) * z); E = [(-.35, 0), (-.05, .27), (.30, .25), (.95, 0)]; e2 = [(l, -w) for l, w in E]; d = -1 if u > 0 else 1
        b.poly([T(l + .05, w * 1.25) for l, w in E + e2[::-1]], V(.004, .012, .004)); b.poly([T(*q) for q in E] , np.clip(c * (1.18 if d < 0 else .80), 0, 1)); b.poly([T(*q) for q in e2], np.clip(c * (.80 if d < 0 else 1.18), 0, 1)); b.line([T(-.3, 0), T(.8, 0)], .10, np.clip(c * 1.45, 0, 1), .7)
    return b.onto(o).astype(f32)
def rough(o, rgb, m, R, seed=1, r=1.0, gain=1.4, relief=1.0, soft=.5):
    """weathered masonry seen only where light falls on it: the original's shape with a clean edge, its light smoothed out of the speckle, chisel marks and pits on it"""
    from paint_rooms import edge
    y = lum_(rgb.astype(f32) / 255); w = m.astype(f32); lt = up(blur(y * w, r) / (blur(w, r) + .03)); al = blur(np.asarray(edge(m), f32).reshape(H, W), soft * Q * .5); g1, g2, g3 = tex(N1, GX / 22 + seed, GY / 22, 1.2), tex(N3, GX / 22, GY / 22 + seed, .9), tex(N2, GX / 14 + seed, GY / 14, .8); pit = sm(tex(N4, GX / 22 + seed, GY / 22, 1.2), .9, 1.7); h = blur((3.2 * lt + .26 * g1 + .13 * g2 + .30 * g3 - .4 * pit).astype(f32), 1.1); gy, gx = np.gradient(h, 1. / Q); sh = np.clip(1 + relief * .55 * (gx * .55 + gy * .75), .45, 1.7); L = lt * gain * sh * (1 + .06 * g1 + .05 * g2 - .16 * pit); a = sm(al, .36, .64)[..., None]; o[:] = o * (1 - a) + pc.kuwahara(ramp(np.clip(L, 0, 1), R).astype(f32), 1) * a
def closed(m, k=1): return shrink(grow(m, k), k) | m
OAK2 = ((0, (.007, .005, .004)), (.5, (.058, .044, .034)), (1, (.190, .145, .108)))
def timbered(o, rgb, m, L_, R=OAK2, seed=1, gain=1.0, braces=(), lum=.46, hide=None):
    """a timber frame with its limewashed panels: plaster fills each panel right up to the wood, the wood fills everything between the panels (as in the original, where it is one black frame); hewn by hand, so no edge is quite straight, worn pale along the arrises, pegged at the joints"""
    m = parts(m, 12) > 0; w = m.astype(f32); whole = shrink(grow(np.pad(m, 16, mode='edge'), 13), 13)[16:-16, 16:-16] | m
    if hide is not None: whole &= ~hide
    reg = sm(up(blur(whole.astype(f32), .7)), .35, .65); g0 = tex(N3, GX / 6, GY / 60, 1.0); o[:] = o * (1 - reg[..., None]) + ramp(np.clip(.20 * (1 + .15 * g0), 0, 1), R) * reg[..., None]
    # the panels: the original's soft light, running on under the edge of the wood; brush marks, stains below the beams, hair cracks, a few places where it has fallen away
    c = np.stack([up(blur(rgb[..., j] / 255 * w, .7) / (blur(w, .7) + 1e-3)) for j in range(3)], -1); al = up(blur(w, .85)); wx = .22 * tex(N1, GX / 26 + seed, GY / 26, 1.) + .10 * tex(N3, GX / 9, GY / 9 + seed, 1.); a = sm(al + .13 * wx, .30, .46); n1, n2, n3 = tex(N1, GX / 20 + seed, GY / 20, 1.2), tex(N2, GX / 30 + seed, GY / 30, .9), tex(N3, GX / 7, GY / 5, 1.)
    cr = np.exp(-(tex(N2, GX / 24 + seed * .7, GY / 24, .55) / .024) ** 2) * sm(tex(N1, GX / 26, GY / 26 + seed, .7), .5, 1.2); run = blur(tex(N1, GX / 34 + seed, GY / 260, 1.).astype(f32), 3.); run = sm(run / (run.std() + 1e-6), .8, 2.2); fall = sm(tex(N4, GX / 26 + seed, GY / 26, 1.) + .3 * n1, 1.9, 2.1) * 0
    P = np.clip(c * gain * (1 + .04 * n1 + .05 * n2 + .025 * n3 - .30 * cr - .20 * run)[..., None], 0, 1); P = P * (V(1.0, .985, .95) - .10 * run[..., None] * V(0, .3, .7)); sh = np.clip(np.roll(np.roll(a, 5, 0), 4, 1), 0, 1); P = P * (.58 + .42 * sh)[..., None]; o[:] = o * (1 - a[..., None]) + P * a[..., None]
    under_, pan = o.copy(), a
    for a, b_, wd in [(p[i], p[i + 1], wd) for p, wd in braces for i in range(len(p) - 1)]: plank(o, bar(a, b_, wd), R, lum * .9, seed + 50, chamfer=.3, wob=.2)
    slant = lambda a, b_: min(abs(b_[0] - a[0]), abs(b_[1] - a[1])) > .22 * max(abs(b_[0] - a[0]), abs(b_[1] - a[1])); keep = sm(up(blur(m.astype(f32), .9)), .62, .74)[..., None]
    for k, (a, b_, wd) in enumerate(L_):                                                 # braces first, let into the posts and rails at both ends
        if slant(a, b_): p, q = V(*a), V(*b_); e = (q - p) / np.hypot(*(q - p)) * 4.5; t_ = o.copy(); plank(t_, bar(tuple(p - e), tuple(q + e), wd * 1.04), R, lum * (.82 + .3 * float(hash1(np.array(k + seed), 7))), seed + k, chamfer=.45, wob=.24, grainy=1.25); o[:] = o * keep + t_ * (1 - keep)
    for k, (a, b_, wd) in enumerate(L_):
        if not slant(a, b_): plank(o, bar(a, b_, wd * 1.04), R, lum * (.82 + .3 * float(hash1(np.array(k + seed), 7))), seed + k, chamfer=.45, wob=.24, grainy=1.25)
    b = Brush(); r = np.random.default_rng(seed)
    for a, b_, wd in L_:
        a, b_ = V(*a), V(*b_); l = np.hypot(*(b_ - a))
        if wd < 4.4 or l < 16 or slant(a, b_): continue
        e = (b_ - a) / l; n = V(-e[1], e[0])
        for q, s in ((a, 1), (b_, -1)): p = q + e * s * r.uniform(2.6, 3.6) + n * r.uniform(-.8, .8); b.oval(p[0], p[1], .52, .52, V(.004, .003, .003)); b.oval(p[0] - .06, p[1] - .06, .36, .36, V(.075, .056, .042))
    o[:] = b.onto(o)
    a = pan * (1 - sm(np.abs(o - under_).sum(-1), .004, .02))      # what is left showing of the plaster
    # worn arrises: a thin broken light along the wood where it faces the sky
    gy, gx = np.gradient(blur(a, 2.0)); rim = np.clip((gx * .55 + gy * .84) * 9 * -1, 0, 1) * (1 - a) * reg; rim2 = np.clip((gx * .55 + gy * .84) * 9, 0, 1) * (1 - a) * reg; wear = sm(tex(N1, GX / 30, GY / 30 + seed, 1.) + .5 * n3, -.6, 1.2); o[:] = np.clip(o * (1 - .5 * rim2)[..., None] + (rim * wear)[..., None] * V(.105, .080, .058), 0, 1)
