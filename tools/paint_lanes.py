#!/usr/bin/env python3
"""Usage: paint_lanes.py <web_dir> [room ...]    Paints new cobbled lanes for the alleys round West Street and Smithy Street (rooms 21-25). There is no original to trace:
they are composed afresh from the materials of rooms 17, 18 and 19 (their colours, their paving), round the walkable ground of the game. 21 West Street end, 22 the bend with
the lych-gate, 23 behind the smithy, 24 along the wood, 25 the gap between the houses on to the Market Place. Rooms 8, 11 and 27 keep the old alleys (paint_alley.py, paint_dark_alley.py)."""
from town_kit import *
from roof_kit import *
from old_stone import old_wall
from room_kit import area
from paint_rooms import original
yy, xx = np.mgrid[0:192, 0:320]; WEB = sys.argv[1]
DW = ((0, (.008, .005, .004)), (.5, (.066, .046, .040)), (1, (.205, .148, .126)))
BARK = ((0, (.010, .007, .005)), (.4, (.075, .052, .036)), (.75, (.190, .135, .092)), (1, (.330, .250, .180)))
IRON = ((0, (.008, .007, .007)), (.5, (.070, .062, .056)), (1, (.190, .165, .145)))
HUES = ((.030, .290, .020), (.190, .370, .050))
def quilt(a, ok, ph=18, pw=24, ov=6, seed=4):
    """a street's worth of room 18's own cobbles, never turned or mirrored: overlapping pieces from all over its street, each joined to the last along the line where the two agree best"""
    R = np.random.default_rng(seed); g = lum_(a.astype(f32) / 255); out = np.zeros((192 + ph, 320 + pw, 3), np.uint8); og = np.zeros(out.shape[:2], f32); used = np.zeros((192, 320), f32)
    I = np.pad((~ok).astype(np.int32).cumsum(0).cumsum(1), ((1, 0), (1, 0))); bad = I[ph:, pw:] - I[:-ph, pw:] - I[ph:, :-pw] + I[:-ph, :-pw]; sy, sx = np.where(bad[118:] <= ph * pw * .035); sy = sy + 118
    def seam(e):      # the cheapest path down through e
        c = e.copy()
        for k in range(1, len(c)): p = np.pad(c[k - 1], 1, constant_values=9e9); c[k] += np.minimum(np.minimum(p[:-2], p[1:-1]), p[2:])
        x = int(c[-1].argmin()); w = [x]
        for k in range(len(c) - 2, -1, -1): l = max(x - 1, 0); x = l + int(c[k][l:x + 2].argmin()); w.append(x)
        return w[::-1]
    for y in range(0, 192, ph - ov):
        for x in range(0, 320, pw - ov):
            best = None
            for k in R.choice(len(sy), min(260, len(sy)), replace=False):
                v, u = sy[k], sx[k]; q = g[v:v + ph, u:u + pw]; e = 40. * used[v:v + ph, u:u + pw].mean()
                if x: e += ((q[:, :ov] - og[y:y + ph, x:x + ov]) ** 2).sum() * 4
                if y: e += ((q[:ov] - og[y:y + ov, x:x + pw]) ** 2).sum() * 4
                if best is None or e < best[0]: best = (e, v, u)
            _, v, u = best; used[v:v + ph, u:u + pw] += .02; q = g[v:v + ph, u:u + pw]; m = np.ones((ph, pw), bool)
            if x:
                for r, c in enumerate(seam((q[:, :ov] - og[y:y + ph, x:x + ov]) ** 2)): m[r, :c] = False
            if y:
                for c, r in enumerate(seam(((q[:ov] - og[y:y + ov, x:x + pw]) ** 2).T)): m[:r, c] = False
            out[y:y + ph, x:x + pw][m] = a[v:v + ph, u:u + pw][m]; og[y:y + ph, x:x + pw][m] = q[m]
    return out[:192, :320]
def mats():
    a17, a18, a19 = (original(WEB, n)[1] for n in (17, 18, 19)); s = lambda a: a.max(-1).astype(int) - a.min(-1); r = lambda a: a.astype(int)
    roof = (r(a18)[..., 0] > r(a18)[..., 2] * 1.5) & (yy < 20) & (xx > 60); st = (s(a18) < 36) & (xx > 69) & (xx < 125) & (yy > 84) & (yy < 118) & (a18.max(-1) > 30); bk = (r(a18)[..., 0] > r(a18)[..., 2] * 1.35) & (yy > 126) & (yy < 146) & (xx < 60)
    cob = quilt(a18, (s(a18) < 16) & (a18.max(-1) > 20))
    e = a19[150:176, 60:300]; e = np.concatenate([e, e[::-1]], 0); e = np.concatenate([e, e[:, ::-1]], 1); el = lum_(e.astype(f32) / 255); e = (np.clip(el[..., None] * V(1.75, 1.08, .58) + .012, 0, 1) * 255).astype(np.uint8)
    pk = (r(a18)[..., 0] > r(a18)[..., 1] * 1.16) & (r(a18)[..., 0] > r(a18)[..., 2] * 1.06) & (r(a18)[..., 0] < r(a18)[..., 2] * 2.3) & (a18.max(-1) > 26) & (xx < 34) & (yy > 14) & (yy < 112); cp_ = (s(a18) < 36) & (a18.max(-1) > 30) & (yy > 119) & (yy < 130) & (xx < 60)
    rd = (r(a17)[..., 0] > r(a17)[..., 2] * 1.4) & (r(a17)[..., 0] >= r(a17)[..., 1]) & (a17.max(-1) > 30); bx = lambda x0, y0, x1, y1: (xx >= x0) & (xx < x1) & (yy >= y0) & (yy < y1)
    return dict(shed17=own_ramp(a17, rd & bx(0, 40, 46, 80), 7), brick17=own_ramp(a17, rd & bx(0, 147, 29, 164) | rd & bx(43, 136, 80, 156), 6, 1.35), cope17=own_ramp(a17, (s(a17) < 42) & (a17.max(-1) > 34) & bx(0, 137, 29, 148), 6), pink=own_ramp(a18, pk, 7, 1.5), brick18=own_ramp(a18, bk, 6, 1.35), cope18=own_ramp(a18, cp_, 6), tile=own_ramp(a18, roof, 7), stone=own_ramp(a18, st, 6), brick=[(k, tuple(.62 * np.array(c) + .38 * np.array((1.0, .78, .60)) * float(np.dot(c, (.3, .59, .11))))) for k, c in own_ramp(a18, bk, 6, 1.35)], cob=cob, soil=np.tile(e, (4, 1, 1))[:192, 30:350])
def nz(seed, r): a = blur(np.random.default_rng(seed).normal(size=(192, 320)).astype(f32), r); return a / a.std()
def line(*p): return np.interp(xx, [q[0] for q in p], [q[1] for q in p])
def flat(v): return np.full((192, 320, 3), v, np.uint8)
def paving(o, M, m, seed=7, gain=1.75): cobbles(o, M['cob'], m, GREY, seed, gain)
def leaves(o, blobs, seed, lum=1.0, size=(.75, 1.35), fray=.40, near=.9, a=.6, hues=None):
    """bushes, hedges, ivy: heaps of leaves lit from above on the left. blobs: (cx, cy, rx, ry)"""
    m = np.zeros((192, 320), bool); g = np.zeros((192, 320), f32); n = nz(seed, 2.2); n2 = nz(seed + 1, 1.0)
    for cx, cy, rx, ry in blobs:
        u, v = (xx - cx) / rx, (yy - cy) / ry; d = np.hypot(u, v) + fray * .5 * n + fray * .45 * n2; q = d < 1; l = .46 - .46 * v - .20 * u + .22 * n2 + .20 * n; g = np.where(q & (l > g), l, g); m |= q
    img = flat(0); img[..., 1] = np.clip(112 * lum * np.clip(g, .06, 1.1), 0, 255); return ivy(img, m, seed, size, near, hues or HUES, .6, 1.25, 110)(o, a)
def wallrows(x0, x1, top, bot, n, w, seed):
    """courses of uneven stones between two lines; w: mean length of a stone"""
    r = np.random.default_rng(seed); out = []; t = np.cumsum([0] + list(r.uniform(.8, 1.2, n))); t /= t[-1]
    for k in range(n):
        js = [x0]
        while js[-1] < x1 - w * .7: js.append(js[-1] + w * r.uniform(.6, 1.45) * (1 if js[-1] > x0 else r.uniform(.4, 1)))
        js[-1] = x1; f = lambda x, q: top(x) + (bot(x) - top(x)) * q; out += [[(a, f(a, t[k])), (b, f(b, t[k])), (b, f(b, t[k + 1])), (a, f(a, t[k + 1]))] for a, b in zip(js, js[1:])]
    return out
def P(*p): return lambda x: float(np.interp(x, [q[0] for q in p], [q[1] for q in p]))
def light(cx=150, cy=90, rx=150, ry=90, hi=.50, lo=.10): d = np.hypot((xx - cx) / rx, (yy - cy) / ry); return (lo + (hi - lo) * np.clip(1.15 - d, 0, 1)).astype(f32)
def masonry(o, M, x0, x1, top, bot, n, w, seed, L, R=None, cope=None, gain=1.25):
    old_wall(o, wallrows(x0, x1, top, bot, n, w, seed), L, R or M['stone'], seed=seed, gain=gain, round_=1.5, wob=.2, own=.24)
    if cope: old_wall(o, wallrows(x0 - 1, x1 + 1, lambda x: top(x) - cope, lambda x: top(x) + .6, 1, w * 1.35, seed + 1), np.clip(L * 1.25, 0, 1), M['stone'], seed=seed + 1, gain=gain * 1.1, round_=1.6)
def house(o, box, T_, seed, dim=1.0, win=()):
    """a timbered front: box = its outline; T_: timbers (start, end, width). The plaster is whatever the wood leaves free"""
    im = Image.new('L', (1280, 768)); d = ImageDraw.Draw(im); d.polygon([(x * 4, y * 4) for x, y in box], fill=255); [d.line([(a[0] * 4, a[1] * 4), (b[0] * 4, b[1] * 4)], fill=0, width=int(w * 4)) for a, b, w in T_]; d.line([(x * 4, y * 4) for x, y in box + box[:1]], fill=0, width=10)
    [d.polygon([(x * 4, y * 4) for x, y in ((a - 1.6, b - 1.6), (c + 1.6, b - 1.6), (c + 1.6, e + 1.6), (a - 1.6, e + 1.6))], fill=0) for a, b, c, e in win]
    m = np.asarray(im.resize((320, 192), Image.BOX)) > 150; s = blur(m.astype(f32), 3.4); v = np.clip(22 + 180 * sm(s, .28, .98), 0, 200) * dim * (1 + .05 * nz(seed, 3)); img = flat(0); img[:] = np.clip(v, 0, 255)[..., None]; timbered(o, img, m, T_, DW, seed=seed, gain=1.0)
    for k, (a, b, c, e) in enumerate(win): br = Brush(); br.poly([(a, b), (c, b), (c, e), (a, e)], V(.004, .004, .004)); o[:] = br.onto(o); panes(o, [(a, b), (c, b), (c, e), (a, e)], (a + c) / 2, (b + e) / 2, 6, 6, .40 * dim, seed + k, (((a + c) / 2, b, e),))
def tiled(o, M, q, n, w, seed, gain=1.0):
    """a roof plane q = top left, top right, bottom right, bottom left, n courses"""
    q = [V(*p) for p in q]; side = lambda u, k: tuple((1.1 * np.sin(np.pi * np.clip(u, 0, 1)) * (1 - .6 * k / n) + .35 * np.sin(u * 17 + k * 2.1) if i else .5 * np.sin(k * 2.7 + seed)) + (q[0][i] + (q[1][i] - q[0][i]) * u) * (1 - k / n) + (q[3][i] + (q[2][i] - q[3][i]) * u) * k / n for i in (0, 1)); img = flat(105); before = lum_(o).copy()
    lay_roof(o, img, M['tile'], None, side, n, w, clip=[tuple(p) for p in q], gain=1.0 * gain, seed=seed, lo=.16, gap=.24, trust=0., age=1.); a = up(blur(area([tuple(p) for p in q]).astype(f32), .5)); weather_roof(o, a, seed, .2); worn_roof(o, a, seed + 2., 1.)
def trunk(o, pts, ws, seed, lum=.62):
    """a tree trunk or bough: bark in long ridges, lit from the left"""
    p = np.array(pts, float); t = np.linspace(0, len(p) - 1, 60); c = np.stack([np.interp(t, range(len(p)), p[:, k]) for k in (0, 1)], 1); w = np.interp(t, range(len(ws)), ws) / 2; r = np.random.default_rng(seed); w = w * (1 + .07 * np.sin(t * 5 + r.uniform(0, 6)) + .04 * np.sin(t * 13)); g = np.gradient(c, axis=0); g /= np.hypot(*g.T)[:, None]; n = np.stack([-g[:, 1], g[:, 0]], 1)
    b = Brush(); b.poly([tuple(z) for z in np.concatenate([c + n * w[:, None], (c - n * w[:, None])[::-1]])], V(1, 1, 1)); a = np.asarray(b.im.filter(ImageFilter.GaussianBlur(Q * .12)), f32)[..., 3] / 255
    if abs(p[-1] - p[0])[1] >= abs(p[-1] - p[0])[0]: i = np.argsort(c[:, 1]); mid, hw, v, h = np.interp(GY, c[i, 1], c[i, 0]), np.interp(GY, c[i, 1], w[i]), GX, GY
    else: i = np.argsort(c[:, 0]); mid, hw, v, h = np.interp(GX, c[i, 0], c[i, 1]), np.interp(GX, c[i, 0], w[i]), GY, GX
    u = (v - mid) / np.maximum(hw, .3); q = tex(N1, h / 60 + seed, h / 60, 1.); ridge = tex(N3, (v - mid + .9 * q) / 4.5, h / 34 + seed, 1.2) + .6 * tex(N1, (v - mid) / 2.6, h / 22, 1.0); L = lum * (.24 + .76 * np.sqrt(np.clip(1 - (u + .38) ** 2 / 1.95, 0, 1))) * (1 + .24 * ridge - .5 * np.exp(-(ridge / .16) ** 2)); o[:] = o * (1 - a[..., None]) + ramp(np.clip(L, 0, 1), BARK) * a[..., None]
def fade(o, f): o *= np.clip(f, 0, 1).astype(f32)[..., None]
def ground(o, M, m, seed, cx, cy, rx, ry, lo=.12, soil=None):
    """cobbles, lit in the middle of the lane and lost in the dark at its ends; soil: 0..1, where they give way to trodden earth"""
    g = np.zeros_like(o); paving(g, M, m, seed); d = np.hypot((GX - cx) / rx, (GY - cy) / ry); 
    if soil is not None: e = earth(np.zeros_like(o), M['soil'], m, seed + 3, 0., 1.0, .85); s = np.clip(soil(GX, GY) + .16 * tex(N1, GX / 22, GY / 16, 1.) + .10 * tex(N3, GX / 6, GY / 5, 1.), 0, 1); s = sm(s, .40, .60)[..., None]; g = g * (1 - s) + e * s
    fade(g, lo + (1 - lo) * sm(1.25 - d, 0, .75)); a = sm(up(blur(m.astype(f32), .6)), .35, .62)[..., None]; o[:] = o * (1 - a) + g * a
def weeds(o, pts, seed, n=60, k=.7):
    """tufts of grass along a line, in the joints and at the foot of the walls"""
    r = np.random.default_rng(seed); q = np.array(pts, float); t = r.uniform(0, len(q) - 1, n); o[:] = blades(o, [(float(np.interp(z, range(len(q)), q[:, 0])) + r.normal(0, 1.2), float(np.interp(z, range(len(q)), q[:, 1])) + r.normal(0, .7), k * r.uniform(.5, 1.2)) for z in t], seed, 4, (1.2, 3.8), .9, ((.045, .230, .020), (.150, .240, .030)))
def blooms(o, spots, seed):
    r = np.random.default_rng(seed); m = np.zeros((192, 320), bool); img = flat(0); C_ = ((205, 60, 40), (120, 130, 200), (215, 205, 200), (220, 110, 50))
    for x, y, n, c in spots:
        for _ in range(n): u, v = int(x + r.normal(0, 3)), int(y + r.normal(0, 1.8)); m[v, u] = True; img[v, u] = C_[c]
    flowers(o, img, m, seed, (.5, .85))
def both(paint, seedcanvas=.9):
    """paint the things in front once over black and once over light: what does not differ is solid. Returns colour and how solid it is"""
    a, b = np.zeros((H, W, 3), f32), np.full((H, W, 3), seedcanvas, f32); a, b = paint(a), paint(b); return a, np.clip(1 - np.abs(b - a).mean(-1) / seedcanvas, 0, 1)
def pillar(o, M, x0, x1, y0, y1, seed, L=.46, tilt=0.):
    """a stone gate pillar with its cap"""
    li = (L * (1.05 - .55 * (xx - x0) / (x1 - x0))).clip(.05, 1).astype(f32); n = int((y1 - y0) / 7.4); r = np.random.default_rng(seed); ys_ = np.linspace(y0, y1, n + 1); q = []
    for k, (a, b) in enumerate(zip(ys_, ys_[1:])): c = x0 + (x1 - x0) * (.38 if k % 2 else .62) + r.uniform(-1, 1); q += [[(x0, a), (c, a), (c, b), (x0, b)], [(c, a), (x1, a), (x1, b), (c, b)]]
    old_wall(o, q, li, M['stone'], seed=seed, gain=1.25, round_=1.6); old_wall(o, [[(x0 - 2, y0 - 4.6), (x1 + 2, y0 - 4.2), (x1 + 2, y0 + .4), (x0 - 2, y0)]], li * 1.2, M['stone'], seed=seed + 1, gain=1.25); old_wall(o, [[(x0 + 2, y0 - 9), ((x0 + x1) / 2, y0 - 12), (x1 - 2, y0 - 8.6), (x1 - .5, y0 - 4.4), (x0 + .5, y0 - 4.4)]], li * 1.2, M['stone'], seed=seed + 2, gain=1.25)
def ends(o, x0, x1, w=30): o *= (.10 + .90 * sm(GX + 5 * tex(N1, GX / 40, GY / 40, 1.), x0, x0 + w) * sm(-GX + 5 * tex(N2, GX / 40, GY / 40, 1.), -x1, -x1 + w))[..., None]
def save(n, o, cover=None, lights=None, desc=None):
    dst = f'{WEB}/handdrawn/room{n}'; os.makedirs(dst, exist_ok=True); man = dict(scale=K, files={'bg': 'bg.png'}, shadows=True, boxes={}, light=dict(ambient=.88, lights=lights or []), desc=desc)
    ends(o, *DARK[n]); a = cover
    y = lum_(o)[..., None]; o = np.clip(o * sm(y, .010, .034), 0, 1).astype(f32); bg = down(o); png(f'{dst}/bg.png', bg)
    if n in (21, 23): man['cover'] = [5, 5, 17]
    if cover is not None: a = np.maximum(a, ((GX < HIDE[n][0]) | (GX > HIDE[n][1])).astype(f32))      # beyond the posts it is dark: whoever walks on is gone
    if cover is not None: png(f'{dst}/fg.png', np.dstack([bg, down(sm(a, .4, .8).astype(f32)[..., None])])); man['files']['fg'] = 'fg.png'
    json.dump(man, open(f'{dst}/manifest.json', 'w'), indent=1); print('room', n)
def wood(o, seed, trees, crowns, lum=.40):
    """trees standing back in the dark, behind a wall: dim, a little out of focus"""
    t = np.zeros_like(o); [trunk(t, p, w, seed + k, lum * .8) for k, (p, w) in enumerate(trees)]; t = leaves(t, crowns, seed + 20, lum, (1.0, 1.7), .34, 1.2); t = np.stack([blur(t[..., j], 1.6) for j in range(3)], -1); a = sm(lum_(t), .004, .02)[..., None]; o[:] = o * (1 - a) + t * a
OPEN = lambda x: float(np.interp(x, (35, 51.2, 58, 70.4, 80), (32.4, 46.8, 53.4, 74.4, 83.8)))      # the openings half as wide again as in the original
def arches(o, M, seed, vines=(), sides=(True, False)):
    """the original's two pointed doorways in the angled side walls (paint_dark_alley.py), as a garden wall with open archways: the lane is seen running on through them. Returns the picture and what hides people"""
    import paint_dark_alley as D; D.GREY = M['stone']; F_ = light(160, 105, 135, 75, .56, .16)
    def walls(c): c = c.copy(); [D.side_wall(c, F_, z, OPEN) for z in sides]; old_wall(c, [[(321 - OPEN(x), y) for x, y in ((70.4, 77), (80, 74.4), (80, 79.4), (70.4, 81.4))]] + [[(OPEN(x), y) for x, y in ((70.4, 66.4), (80, 63.8), (80, 67), (70.4, 68.4))]] * (True in sides), F_, M['stone'], seed=seed + 3, gain=1.3); return c
    f, a = both(walls); b, n, d_ = Brush(), Brush(), V(1, 1, 1); h = Brush()
    # the way on, seen through the openings: the same paving running out into the night, a low dim hedge far off
    y_ = np.interp(np.minimum(xx, 321 - xx), (20, 50, 80), (117, 110, 106)); way = np.zeros_like(o); way = leaves(way, [(40, 104, 26, 9), (72, 101, 16, 7), (281, 106, 26, 9), (249, 104, 16, 7)], seed + 9, .42, (.6, 1.0), .5); way = np.stack([blur(way[..., j], 1.8) for j in range(3)], -1); pv = np.zeros_like(o); mm = (yy > y_) & (yy < 150) & ((xx < 92) | (xx > 229)); paving(pv, M, mm, seed + 11); pa = sm(up(blur(mm.astype(f32), .6)), .35, .62)[..., None]; way = way * (1 - pa) + pv * pa * (.14 + .80 * sm(GY, 106, 134))[..., None]
    for left in sides:
        X = OPEN if left else (lambda x: 321. - OPEN(x)); d = 0. if left else 11.; mir = lambda p: [(X(x), y) for x, y in p]; T = (lambda x: 33.5 + d + (x - 80) * .16 + .8 * np.sin(x * .7))
        top = [(x, T(x)) for x in np.arange(80.6, 34, -2.)]; near = [tuple(q) for q in D.smooth([(67.4, 48.6 + d), (64, 56.4 + d), (60.8, 65 + d), (58.7, 74.4 + d), (58, 85 + d)])]; far = [(67.4, 48.6 + d), (68.6, 54 + d), (69.7, 60 + d), (70.4, 67 + d)]
        h.poly(mir(near[::-1] + far + [(70.4, 115.5), (58, 142)]), d_)
        b.poly(mir(top + [(35, 151), (51, 144.4), (58, 141.6), (58, 85 + d)] + near[::-1] + far + [(70.4, 115), (73.8, 114.4), (80.6, 109)]), d_)
        n.poly(mir([(67.4, T(67.4))] + [q for q in top if q[0] < 67] + [(35, 151), (51, 144.4), (58, 141.6), (58, 85 + d)] + near[::-1]), d_)
        capq = [[(u, T(u) - 4.2), (v, T(v) - 4.2), (v, T(v) + .8), (u, T(u) + .8)] for u, v in zip((35, 44, 52, 61, 69, 76), (44, 52, 61, 69, 76, 82))]
        def cope(c, q=[mir(z) for z in capq]): c = c.copy(); old_wall(c, q, np.clip(F_ * 1.2, 0, 1), M['stone'], seed=seed + left, gain=1.3, round_=1.6); return c
        cf, ca = both(cope); f = f * (1 - ca[..., None]) + cf * ca[..., None]; a = np.maximum(a, ca); [k.poly(mir([(35, T(35) - 5), (82, T(82) - 5), (82, T(82) + 1), (35, T(35) + 1)]), d_) for k in (b,)]; n.poly(mir([(35, T(35) - 5), (67.4, T(67.4) - 5), (67.4, T(67.4) + 1), (35, T(35) + 1)]), d_)
    al = np.asarray(b.im, f32)[..., 3] / 255 * sm(a, .3, .7); nr = np.asarray(n.im, f32)[..., 3] / 255
    ho = np.asarray(h.im, f32)[..., 3:] / 255; o = o * (1 - ho) + way * ho;
    o = o * (1 - al[..., None]) + f * al[..., None]
    if vines: v, va = both(lambda c: leaves(c, vines, seed + 7, .95)); o = o * (1 - va[..., None]) + v * va[..., None]; nr = np.maximum(nr, va * ((GX < 58) | (GX > 263)))
    return o, nr * (al + (va if vines else 0)).clip(0, 1)
def lift(o, d=8): z = np.zeros_like(o); z[:-d * Q] = o[d * Q:]; return z      # people may stand as far back as line 103: the walls, houses and paving go up to there
HIDE = {21: (48, 999), 23: (42, 999), 24: (-9, 279)}
DARK = {21: (12, 338), 22: (30, 246), 23: (22, 338), 24: (2, 299), 25: (28, 246)}
def garden17(o, M):
    """the left side of West Street (room 17) running on into the lane: the lean-to's tiled roof sloping down to its end, the ivy under it, the coping stones and the reddish brick wall, 48 lines higher up, as far as people step up between the two rooms. x here = x there + 319"""
    G17 = ((.020, .300, .010), (.200, .370, .008)); top = P((40, 90), (60, 86.4), (90, 83), (130, 81), (185, 81), (225, 82.8), (245, 86.2), (268, 90), (326, 90.8)); bot = lambda x: top(x) + np.interp(x, (60, 200, 268), (6.8, 7.2, 8.8)); foot = P((40, 113), (60, 109), (90, 105), (130, 103.4), (185, 103.4), (225, 104.8), (245, 109), (268, 114.6), (326, 116.4))
    # the end of the lean-to: posts, a rail, limewashed panels mostly lost behind the ivy
    T = [((279, 48), (279, 92), 5), ((299, 40), (299, 92), 4.6), ((276, 66), (326, 64), 4.4), ((276, 54.6), (326, 29.6), 5)]; house(o, [(277, 53), (326, 30), (326, 92), (277, 92)], T, 831, .84)
    tp = lambda u: V(32.8 * u + 318.6, 11.4 - 16.2 * u); bt = lambda u: V(45 * u + 318.6, 34.4 - 24.2 * u); lean = lambda u, k: (lambda t: (tp(u)[0] * (1 - t) + bt(u)[0] * t, tp(u)[1] * (1 - t) + bt(u)[1] * t))(k / 6); q = [(284.6, 28.4), (326, 7.8), (326, 26.8), (276.4, 53.6), (273.8, 52)]
    under(o, [(275, 54), (326, 28), (326, 33), (276, 59)], .6, 1.2); lay_roof(o, flat(100), M['shed17'], None, lean, 6, .098, clip=q, gain=1.0, seed=804, lo=.16, gap=.16, trust=0., u0=-1.06, u1=.24, age=1.); a = up(blur(area(q).astype(f32), .5)); weather_roof(o, a, 2., .3)
    o[:] = np.where((area(q).repeat(Q, 0).repeat(Q, 1))[..., None], o * np.interp((GY - (11.4 + .494 * (318.6 - GX))) / 20, (0, .3, .8), (.66, .88, 1.08))[..., None], o); plank(o, bar((284.0, 27.4), (274.6, 53.0), 1.6), M['tile'], .36, 806, wob=.2)
    o = leaves(o, [(316, 46, 12, 13), (304, 56, 9, 9), (318, 68, 14, 16), (300, 76, 11, 12), (286, 84, 13, 9), (276, 64, 4, 14), (274, 82, 9, 10), (262, 84, 12, 8), (312, 84, 14, 8)], 871, .95, (.75, 1.35), .5, hues=G17)
    o = leaves(o, [(238, 79, 18, 8), (208, 77, 18, 8), (176, 76, 20, 9), (140, 76, 22, 9), (104, 78, 20, 9), (74, 82, 16, 9)], 872, .78, (.75, 1.35), hues=G17); blooms(o, [(108, 76, 7, 2), (160, 74, 7, 1), (214, 76, 7, 0), (250, 80, 5, 1)], 873)
    b = Brush(); b.poly([(x, top(x) + 1.5) for x in range(40, 327, 6)] + [(x, foot(x)) for x in range(326, 39, -6)], V(.070, .032, .010)); o = b.onto(o); K_ = dict(gap=.02, rough=.6, own=.16, bed=.10); r = np.random.default_rng(88); L = np.interp(xx, (40, 110, 230, 326), (.62, 1, 1, .95)).astype(f32); bk = []
    for k in range(4):
        x = 330 - (k % 2) * 4.4; h = lambda x, k=k: bot(x) + (foot(x) - bot(x)) * k / 4
        while x > 42: w = r.uniform(7.2, 9.6); u, v = x - w + .5, x - .3; bk.append([(u, h(u) + .35), (v, h(v) + .35), (v, h(v, k + 1) - .3), (u, h(u, k + 1) - .3)]); x -= w
    carved(o, bk, .32 * L, M['brick17'], seed=881, gain=1.4, round_=1.3, wob=.28, **K_); J = [325.8, 318.8, 308.8]
    while J[-1] > 46: J.append(J[-1] - r.uniform(9.2, 11.0))
    under(o, [(x, bot(x)) for x in range(40, 327, 6)] + [(x, bot(x) + 1.6) for x in range(326, 39, -6)], .55, .7); carved(o, [[(u + .15, top(u) + r.uniform(-.25, .25)), (v - .15, top(v) + r.uniform(-.25, .25)), (v - .15, bot(v)), (u + .15, bot(u))] for v, u in zip(J, J[1:])], .55 * L, M['cope17'], seed=882, gain=1.3, round_=2.3, wob=.26, **{**K_, 'gap': .05})
    o = leaves(o, [(316, 111, 12, 7), (298, 109, 13, 7), (278, 110, 10, 6), (262, 100, 7, 11), (248, 105, 11, 5), (222, 90, 8, 8), (208, 100, 13, 4), (166, 100, 11, 4), (150, 88, 8, 7), (112, 101, 12, 4), (88, 95, 7, 9)], 883, 1.0, (.75, 1.35), hues=G17); blooms(o, [(292, 107, 5, 3), (290, 106, 5, 1), (164, 99, 4, 1)], 884)
    weeds(o, [(x, foot(x) + .6) for x in range(84, 320, 24)], 885, 90); r = np.random.default_rng(89); o = blades(o, [(x, y, .7 * r.uniform(.5, 1.2)) for x, y in zip(r.uniform(236, 319, 60), r.uniform(120, 150, 60)) if r.random() < (x - 225) / 95], 886, 3, (1.0, 2.8), .9, ((.040, .230, .015), (.130, .240, .020))); return o
def gate22(o, M):
    """the tiled lych-gate at the top of room 22, seen from the lane on its other side: it stands in the side wall, so we look along it, at its near gable and the slope of its roof. Same posts, braces, five courses of tiles and stone wall. Returns the picture and what hides people"""
    fy = lambda x: 44.6 + .933 * (149 - x); b = Brush(); b.poly([(0, 70), (74, 70), (78, 82), (80, 110), (60, 128), (0, 170)], V(1, 1, 1)); ho = np.asarray(b.im.filter(ImageFilter.GaussianBlur(Q * .5)), f32)[..., 3:] / 255
    # the way on: the paving runs out into the night, a dim hedge beyond, as through the archways
    way = leaves(np.zeros_like(o), [(40, 104, 26, 9), (66, 101, 14, 7)], 219, .42, (.6, 1.0), .5); way = np.stack([blur(way[..., j], 1.8) for j in range(3)], -1); mm = (yy > np.interp(xx, (20, 50, 80), (117, 110, 106))) & (yy < 172) & (xx < 92) & (xx > 45); pv = np.zeros_like(o); paving(pv, M, mm, 221); pa = sm(up(blur(mm.astype(f32), .6)), .35, .62)[..., None]
    way = way * (1 - pa) + pv * pa * (.14 + .80 * sm(GY, 106, 134))[..., None]; keep = sm(GY, 0., 1.) * (GY < fy(GX) + 1); o = o * (1 - ho * keep[..., None]) + way * ho * keep[..., None]
    L = light(110, 110, 100, 70); wt = lambda x: fy(x) - .44 * (149 - x); masonry(o, M, 73, 82, wt, fy, 5, 6.0, 340, L, cope=3.6)
    under(o, [(46, 139), (53, 139), (53, 143), (46, 146)], .55, 1.2); under(o, [(69, 116), (75, 116), (75, 119), (69, 120)], .5, 1.0)
    for k, (a, c, w, l) in enumerate((((71.6, 60), (72.0, fy(72) + .6), 4.4, .72), ((70.6, 77), (64.0, 65.4), 2.6, .70), ((46.4, 66.7), (77, 61.8), 5.0, .70), ((50.4, 83), (58.4, 67), 3.0, .74))): plank(o, bar(a, c, w), BARK, l, 380 + k, chamfer=.5, wob=.24, grainy=1.25)
    masonry(o, M, 20, 47, wt, fy, 5, 9.0, 350, L, cope=5.2); plank(o, bar((49.4, 62), (48.8, fy(49) + 1.4), 5.6), BARK, .80, 386, chamfer=.5, wob=.24, grainy=1.25)
    # the near gable: weathered boards, a tie beam on the post
    A, G0, G1 = (43.4, 40), (28.6, 65), (57.6, 64); b = Brush(); b.poly([A, G1, G0], V(.006, .005, .004)); o = b.onto(o)
    for k, x in enumerate(np.arange(31.5, 57, 4.1)): t = np.interp(x, (G0[0], A[0], G1[0]), (G0[1], A[1], G1[1])); plank(o, bar((x, t + .8), (x + .1, 64), 3.8), BARK, .40 + .05 * np.sin(k * 2.3), 390 + k, chamfer=.3, wob=.2, grainy=1.3)
    plank(o, bar((29.4, 65.4), (57, 64.8), 4.0), BARK, .72, 402, chamfer=.5, wob=.24, grainy=1.25)
    q = [A, (76, 43), (86, 58.6), (57.8, 65.2)]; tiled(o, M, q, 5, .15, 33); plank(o, bar((42.4, 39.8), (77, 42.8), 2.4), M['tile'], .42, 366, wob=.2)
    [plank(o, bar(a, c, 2.4), BARK, l, 404 + k, chamfer=.5, wob=.2, grainy=1.25) for k, (a, c, l) in enumerate(((((43.6, 39.6), (28.0, 66.2), .62)), (((43.0, 39.6), (58.0, 65.8), .84))))]
    under(o, [(58, 65.4), (86, 58.8), (86, 60.8), (58, 68)], .45, .8)
    vines = [(41, 101, 6, 6), (43, 88, 4.4, 9), (30, 108, 9, 6), (42, 145, 9, 6), (33, 153, 9, 7)]; b = Brush(); b.poly([(0, 97), (20, 104), (46, 92), (46, 62), (52.3, 62), (51.8, fy(49) + 1.6), (46, fy(46) + .5), (20, fy(20)), (0, 185)], V(1, 1, 1)); cover = np.asarray(b.im, f32)[..., 3] / 255
    v, va = both(lambda c: leaves(c, vines, 217, 1.0)); o = o * (1 - va[..., None]) + v * va[..., None]; cover = np.maximum(cover, va); o = leaves(o, [(81, 106, 6, 5), (80, 84, 6, 4)], 218, 1.0); o *= (1 - sm(-GX + 4 * tex(N1, GX / 30, GY / 30, 1.), -38, -20) * sm(GY, 74, 84))[..., None]; return o, cover
def r21(M):
    """from West Street: the lean-to at the left of room 17 comes to its end, its garden wall runs on along the lane; the tiled gate of room 22 at the far end"""
    o = np.zeros((H, W, 3), f32); wood(o, 5, [([(104, 98), (106, 60), (102, 30)], (7, 5.4, 3.4)), ([(170, 98), (167, 62), (172, 34)], (6, 4.6, 3)), ([(228, 98), (231, 64), (226, 34)], (6.6, 5, 3)), ([(106, 56), (120, 40)], (3, 1.6))], [(96, 42, 30, 20), (128, 34, 26, 16), (164, 40, 32, 20), (196, 50, 24, 16), (230, 42, 28, 18), (140, 60, 26, 12), (100, 70, 22, 10), (212, 72, 24, 10), (250, 62, 14, 12)], .40)
    m = (yy > line((30, 124), (60, 118), (90, 111), (130, 109), (185, 109), (225, 110), (245, 115), (268, 120), (320, 122))) & (yy < line((36, 168), (70, 176), (150, 181), (230, 179), (280, 172), (320, 163)) + 1.2 * nz(3, 2.)) & (xx > 34 + .03 * np.maximum(yy - 150, 0) ** 2); ground(o, M, m, 7, 190, 146, 160, 40)
    weeds(o, [(60, 174), (150, 180), (240, 177), (318, 164)], 8, 130, .5); o = garden17(lift(o), M)
    o, cover = gate22(o, M)
    save(21, o, cover, [[160, 125, 120, .14]], 'A cobbled lane beside the garden wall of West Street. It runs between the low end of the inn and a lychgate on wooden posts.')
def garden18(o, M):
    """the left side of Smithy Street (room 18) running on into the lane: the timbered wing, its flower bed, the pale coping stones and the brown brick wall, all 32 lines higher up, as far as people step up between the two rooms. x here = x there + 319"""
    PK, G18 = M['pink'], ((.120, .330, .130), (.300, .450, .150))
    T = [((250, -8), (250, 80), 6), ((292.6, -8), (292.6, 80), 4.6), ((271, -8), (271, 20), 4), ((281.6, 55), (281.6, 80), 4), ((246, 20), (326, 20), 4), ((246, 41.6), (326, 41.6), 5), ((246, 55.4), (326, 55.4), 4.4), ((246, 77), (326, 77), 4), ((272, 41), (256, 20), 4.6)]
    house(o, [(247, -8), (326, -8), (326, 79), (247, 79)], T, 731, 1.0); b = Brush(); [b.poly([(u, t), (v, t), (v, e), (u, e)], V(.004, .004, .004)) for u, t, v, e in ((273, -8, 290.4, 18.6), (257, 58, 279.6, 76), (305.6, 58, 326, 76))]; o = b.onto(o)
    for k, (u, t, v, e, cx, cy, dx, dy) in enumerate(((274, -8, 289.6, 17.4, 277.8, 4.6, 4.0, 6.2), (258, 59.4, 267, 76.2, 260.8, 63.6, 2.9, 3.1), (269.6, 59.4, 279, 76.2, 272.2, 65.6, 2.9, 3.1), (307.6, 59.4, 326, 76.4, 311, 63.6, 2.9, 3.1))): panes(o, [(u, t), (v, t), (v, e), (u, e)], cx, cy, dx, dy, .46, 740 + k, square=True)
    for k, (a, c, w) in enumerate((((247, 19.4), (326, 19.0), 2.7), ((247, 41.4), (326, 40.8), 2.9), ((247, 55.6), (326, 55.0), 3.2), ((250, -4), (250, 78), 3.4), ((292.4, -4), (292.4, 40), 3.6), ((273, -4), (273, 19), 3.0), ((290.2, -4), (290.2, 19), 2.4), ((268.3, 57), (268.3, 76), 2.2), ((281.2, 57), (281.2, 77), 2.6), ((305.6, 57), (305.6, 77), 2.8), ((256.2, 57), (256.2, 77), 2.4), ((255, 77.2), (283, 77.0), 3.0), ((304, 76.8), (326, 76.4), 3.0), ((271, 40), (256.6, 21), 2.2))): plank(o, bar(a, c, w), PK, .52, 760 + k, chamfer=.4, wob=.2)
    o[:int(3.4 * Q)] *= np.where(GX > 244, 0, 1)[:int(3.4 * Q), :, None]
    # the garden behind the wall: dark earth, ivy up the corner and along the beams, the great flowers
    top = P((40, 90), (60, 86.4), (90, 83), (130, 81), (185, 81), (225, 82.6), (245, 85.6), (268, 88.6), (326, 89.4)); bot = lambda x: top(x) + np.interp(x, (60, 200, 268), (6.6, 6.8, 7.8)); foot = P((40, 113), (60, 109), (90, 105), (130, 103.4), (185, 103.4), (225, 104.6), (245, 108.4), (268, 113.6), (326, 115.2))
    o = leaves(o, [(248, 12, 5, 24), (246, 44, 6, 22), (249, 70, 8, 14), (262, 42, 9, 4), (283, 20, 8, 3.6), (300, 42, 10, 3), (270, 56, 8, 2.6), (316, 55, 7, 2.6), (293, 66, 4, 14)], 771, 1.05, (.75, 1.35), .5, hues=G18)
    o = leaves(o, [(236, 80, 16, 8), (256, 83, 14, 8), (278, 84, 14, 7), (300, 85, 14, 6.6), (320, 85, 12, 6), (208, 77, 18, 8), (176, 76, 20, 9), (140, 76, 22, 9), (104, 78, 20, 9), (74, 82, 16, 9)], 772, .80, (.75, 1.35), hues=G18); blooms(o, [(100, 76, 7, 1), (124, 74, 7, 2), (150, 74, 8, 3), (182, 74, 7, 0), (212, 76, 7, 1)], 773); b = Brush()
    for cx, cy, z, c, h_, t0 in ((311, 83.4, 4.8, (.42, .47, .72), (.95, .62, .28), .4), (300, 78.6, 4.8, (.80, .20, .16), (.86, .52, .34), .2), (288.6, 83.6, 4.6, (.80, .79, .78), (.80, .22, .16), .6), (275, 79.4, 4.4, (.44, .50, .74), (.98, .68, .34), .1), (262, 82, 4.0, (.72, .18, .14), (.80, .50, .36), .8), (238, 78.6, 3.4, (.46, .52, .76), (.98, .72, .40), .3)):
        c = V(*c); b.oval(cx + .5, cy + .9, z, z * .78, V(.01, .02, .01), a=.7)          # the flowers of room 18
        for k in range(6):
            t = t0 + k * 1.0472; u, v = np.cos(t), np.sin(t) * .76; pu, pv = -np.sin(t), np.cos(t) * .76; s = 1 - .22 * np.sin(t + .7); p_ = lambda l, w_: (cx + u * z * l + pu * z * w_, cy + v * z * l + pv * z * w_); b.poly([p_(.12, 0), p_(.42, .25), p_(.80, .30), p_(1.0, .12), p_(1.0, -.12), p_(.80, -.30), p_(.42, -.25)], np.clip(c * s * .82, 0, 1)); b.poly([p_(.2, 0), p_(.45, .16), p_(.80, .20), p_(.92, 0), p_(.80, -.16), p_(.45, -.12)], np.clip(c * s * 1.12, 0, 1)); b.line([p_(.2, 0), p_(.85, 0)], .16, c * s * .70)
        for k in range(9): t = k * .7; b.oval(cx + .75 * np.cos(t), cy + .55 * np.sin(t), .42, .34, V(*h_) * (.85 + .2 * np.sin(-t)))
    o = b.onto(o); K_ = dict(gap=.02, rough=.6, own=.14, bed=.10); r = np.random.default_rng(78); L = np.interp(xx, (40, 110, 230, 326), (.62, 1, 1, .95)).astype(f32)
    b = Brush(); b.poly([(x, top(x) + 1.5) for x in range(40, 327, 6)] + [(x, foot(x)) for x in range(326, 39, -6)], V(.095, .058, .014)); o = b.onto(o); bk = []
    for k in range(4):
        x = 330 - (k % 2) * 4.4; h0 = lambda x, k=k: bot(x) + (foot(x) - bot(x)) * k / 4; h1 = lambda x, k=k: bot(x) + (foot(x) - bot(x)) * (k + 1) / 4
        while x > 42: w = r.uniform(7.2, 9.6); u, v = x - w + .5, x - .3; bk.append([(u, h0(u) + .35), (v, h0(v) + .35), (v, h1(v) - .3), (u, h1(u) - .3)]); x -= w
    carved(o, bk, .34 * L, M['brick18'], seed=781, gain=1.45, round_=1.3, wob=.24, **K_); J = [325.6, 316]
    while J[-1] > 46: J.append(J[-1] - r.uniform(8.6, 10.6))
    under(o, [(x, bot(x)) for x in range(40, 327, 6)] + [(x, bot(x) + 1.6) for x in range(326, 39, -6)], .55, .7); carved(o, [[(u + .15, top(u) + r.uniform(-.25, .25)), (v - .15, top(v) + r.uniform(-.25, .25)), (v - .15, bot(v)), (u + .15, bot(u))] for v, u in zip(J, J[1:])], .55 * L, M['cope18'], seed=782, gain=1.4, round_=2.6, wob=.24, **{**K_, 'gap': .05})
    # ivy spilling over the wall and grown up from its foot, as in room 18
    o = leaves(o, [(306, 108, 15, 7), (322, 111, 7, 4), (282, 108, 9, 6), (264, 96, 6, 12), (250, 104, 11, 6), (240, 92, 7, 9), (196, 99, 13, 5), (184, 88, 8, 7), (150, 101, 9, 3.4), (112, 100, 12, 5), (118, 87, 7, 6), (76, 104, 9, 5)], 783, 1.05, (.75, 1.35), hues=G18); weeds(o, [(x, foot(x) + .6) for x in range(84, 320, 24)], 784, 90); return o
def r23(M):
    """behind the smithy: the wing, the flower bed and the garden wall from the left of room 18 run on along the lane; an old archway at the far end"""
    o = np.zeros((H, W, 3), f32); wood(o, 105, [([(120, 98), (118, 58), (124, 26)], (7, 5.4, 3)), ([(119, 54), (100, 36)], (3.4, 1.6)), ([(196, 98), (193, 60), (199, 28)], (7, 5.4, 3))], [(112, 38, 34, 20), (142, 46, 24, 16), (84, 54, 24, 16), (194, 40, 32, 20), (216, 56, 20, 15), (168, 60, 20, 14), (110, 72, 22, 9), (184, 76, 22, 9)], .38)
    m = (yy > line((30, 124), (60, 118), (90, 111), (130, 109), (185, 109), (225, 110), (245, 114), (268, 119), (320, 121))) & (yy < line((36, 166), (70, 175), (150, 181), (230, 180), (280, 172), (320, 162)) + 1.2 * nz(13, 2.)) & (xx > 34 + .03 * np.maximum(yy - 150, 0) ** 2); ground(o, M, m, 17, 190, 146, 160, 40)
    weeds(o, [(60, 172), (150, 180), (240, 178)], 18, 90, .5); o = garden18(lift(o), M)
    o, cover = arches(o, M, 230, [(44, 143, 11, 7), (59, 142, 5, 3), (50, 40, 15, 7), (42, 62, 6, 18), (82, 106, 6, 5)], (True,))
    save(23, o, cover, [[165, 125, 120, .14]], 'A cobbled lane beside the garden wall of Smithy Street, with flowers and ivy spilling over the stones. It runs between a timbered house and an old stone archway.')
def house18(o):
    """the end of the house that stands at the right of Smithy Street (room 18, x 235-320): the same storeys, overhang, beams and panes, 38 lines higher up because the ground is"""
    LIT = ((0, (.02, .010, .008)), (.5, (.230, .120, .100)), (1, (.560, .330, .280))); r_ = lambda x: 40.6 + .022 * (x - 20)
    U = [((9, -8), (9, 40), 8), ((61, -8), (61, 41), 7.4), ((112, -8), (112, 42), 5.6), ((57, 22.4), (5, 21.6), 7.4), ((107, 1), (81, 38), 7), ((0, 45), (115, 47.4), 7.4), ((0, 40), (115, 42), 3)]
    G = [((22, 47), (22, 110), 6.4), ((52.4, 47), (52.4, 110), 6.4), ((78.6, 47), (78.6, 108), 5.6), ((99.4, 47), (99.4, 104), 6.4), ((50, 53.4), (80, 54), 4), ((50, 84.6), (80, 85.2), 5)]
    house(o, [(0, 46), (102, 48), (102, 104), (0, 110)], G, 641, 1.06, [(56, 58, 75.6, 82)]); under(o, [(0, 48), (103, 50), (103, 57), (0, 55)], .6, 1.6); house(o, [(0, -8), (114.6, -8), (114.6, 44), (0, 42)], U, 631, 1.10, [(17, -8, 53, 16.6)])
    for k, (a, c, w) in enumerate((((-1, r_(0) - .4), (115.6, r_(115) - .2), 1.8), ((64.4, -2), (64.6, 39.6), 1.4), ((13.4, -2), (13.6, 39), 1.4), ((14, 18.6), (57, 19.2), 1.5), ((103.6, 1), (79.2, 35.4), 1.3), ((55.4, 56), (55.6, 84), 1.3), ((55, 83), (76.6, 83.4), 1.5), ((25.6, 50), (25.8, 84), 1.3), ((96.2, 52), (96.2, 88), 1.3))): plank(o, bar(a, c, w), LIT, .62, 660 + k, chamfer=.2, wob=.22)
    o[:int(3.4 * Q)] *= np.where(GX < 118, 0, 1)[:int(3.4 * Q), :, None]
    under(o, [(0, 104), (70, 102), (104, 99), (104, 107), (70, 112), (0, 115)], .6, 1.8); o = leaves(o, [(4, 90, 18, 22), (30, 96, 18, 15), (52, 99, 13, 11), (68, 99, 11, 9), (84, 98, 9, 6), (98, 96, 9, 8), (17, 76, 8, 9)], 670, 1.12, (.85, 1.45), .36); blooms(o, [(30, 92, 6, 0), (68, 96, 5, 2)], 671); weeds(o, [(14, 113), (60, 111), (100, 104)], 672, 60); return o
def r24(M):
    """from Smithy Street towards the market: the house at the right of room 18 comes to its end on the left, a tumbled wall, the wood behind"""
    o = np.zeros((H, W, 3), f32); wood(o, 205, [([(132, 100), (130, 62), (134, 18)], (8, 6.4, 4)), ([(164, 100), (166, 60), (160, 14)], (6.6, 5, 3)), ([(206, 104), (203, 64), (208, 20)], (8.6, 6.8, 4)), ([(236, 102), (238, 66), (232, 30)], (6, 4.6, 3)), ([(204, 60), (186, 38)], (4, 1.8)), ([(131, 56), (146, 38)], (3.6, 1.6))], [(128, 28, 30, 18), (160, 22, 28, 15), (196, 30, 30, 18), (230, 36, 28, 18), (252, 58, 16, 18), (146, 74, 18, 10), (184, 78, 18, 9), (222, 80, 18, 9)], .40)
    L = light(150, 100, 150, 60)
    old_wall(o, [q for q in wallrows(100, 262, P((100, 91), (146, 94), (160, 99), (174, 105), (188, 104), (204, 95), (262, 91)), P((110, 111), (180, 110.6), (262, 114)), 4, 10, 250)], L, M['stone'], seed=250, gain=1.25); old_wall(o, wallrows(100, 152, P((100, 87), (152, 91)), P((100, 91.6), (152, 95)), 1, 13, 252) + wallrows(212, 262, P((212, 89), (262, 86)), P((212, 94), (262, 91.6)), 1, 13, 253), L * 1.2, M['stone'], seed=252, gain=1.3)
    m = (yy > line((0, 121), (60, 119), (84, 112), (100, 110), (180, 110), (235, 111), (262, 118), (292, 124))) & (yy < line((0, 170), (70, 176), (150, 181), (230, 179), (290, 169)) + 1.2 * nz(23, 2.)) & (xx < 287 - .03 * np.maximum(yy - 150, 0) ** 2); ground(o, M, m, 27, 130, 146, 160, 40)
    under(o, [(56, 113), (111, 109), (262, 111), (262, 117), (111, 114), (56, 119)], .5, 1.6); old_wall(o, [[(166, 106.6), (175, 105.4), (178, 108.6), (175, 112.4), (167, 112)], [(180, 106), (187, 105.4), (189, 109.6), (181, 110.6)], [(157, 107.6), (162, 107), (163.6, 110.2), (158, 111.2)]], L * 1.15, M['stone'], seed=255, gain=1.3)
    o = leaves(o, [(133, 104, 12, 7), (128, 92, 6, 12), (152, 104, 9, 6), (194, 102, 12, 8), (240, 104, 18, 8), (250, 92, 12, 8), (222, 92, 8, 5), (174, 104, 8, 4)], 260); blooms(o, [(196, 100, 4, 2), (240, 102, 6, 1)], 29); weeds(o, [(118, 112), (180, 112), (230, 113)], 25, 110); weeds(o, [(60, 174), (150, 180), (240, 177)], 28, 90, .5)
    o = house18(lift(o)); o, cover = arches(o, M, 240, [(276, 142, 11, 7), (262, 142, 5, 4), (268, 47, 15, 6), (280, 68, 7, 20), (239, 109, 7, 5)], (False,))
    save(24, o, cover, [[150, 125, 120, .14]], 'A cobbled lane along the edge of the wood, where the old wall has tumbled down. It runs between the last timbered house of Smithy Street and an old stone archway.')
LANE = lambda s: (yy > 126) & (xx > np.interp(yy, (126, 134, 142, 150, 164, 192), (111, 107, 92, 78, 72, 64)) + 1.0 * nz(s, 2.)) & (xx < np.interp(yy, (126, 134, 142, 150, 164, 178, 192), (146, 151, 170, 192, 214, 224, 230)) + 1.0 * nz(s + 1, 2.))
def r22(M):
    """the bend: a tiled lych-gate in the garden wall"""
    o = np.zeros((H, W, 3), f32); wood(o, 305, [([(76, 92), (79, 56), (74, 16)], (8, 6.4, 4)), ([(188, 92), (185, 58), (190, 18)], (8, 6, 4)), ([(80, 52), (96, 34)], (3.6, 1.6)), ([(184, 54), (168, 34)], (3.6, 1.6))], [(76, 26, 32, 19), (106, 24, 22, 14), (62, 52, 20, 16), (186, 28, 32, 19), (156, 22, 22, 13), (206, 54, 20, 16), (90, 62, 16, 12), (172, 64, 16, 12)], .42); L = light(130, 110, 130, 70)
    masonry(o, M, 46, 106, P((46, 100), (106, 94)), P((46, 146), (80, 142), (106, 132)), 5, 10.5, 340, L, cope=4.6); masonry(o, M, 151, 224, P((151, 94), (224, 101)), P((151, 132), (180, 144), (224, 152)), 5, 10.5, 350, L, cope=4.6)
    b = Brush(); b.poly([(108, 70), (149, 70), (149, 132), (108, 132)], V(.004, .004, .004)); o = b.onto(o); m = LANE(33) & (yy < 193); ground(o, M, m, 37, 142, 164, 100, 48, .10); fade(o, np.where((GX > 108) & (GX < 149), sm(GY, 122, 140) + (GY < 122) * 0, 1) if False else np.where((GX > 109) & (GX < 148) & (GY > 100) & (GY < 146), .10 + .90 * sm(GY, 124, 144), 1))
    under(o, [(46, 142), (80, 139), (108, 129), (108, 136), (80, 147), (46, 152)], .5, 1.6); under(o, [(149, 129), (180, 141), (224, 149), (224, 157), (180, 149), (149, 136)], .5, 1.6)
    for k, (a, b_, w) in enumerate((((107.4, 68), (106.4, 134), 5.6), ((149.6, 68), (150.6, 134), 5.6), ((99, 70), (158, 70), 5.4), ((108.4, 86), (117, 72.6), 3.2), ((148.6, 86), (140, 72.6), 3.2))): plank(o, bar(a, b_, w), BARK, .78, 360 + k, chamfer=.5, wob=.24, grainy=1.25)
    tiled(o, M, [(104, 45), (153, 45), (163, 69), (94, 69)], 5, .15, 33); plank(o, bar((103, 45), (154, 45), 2.6), M['tile'], .42, 366, wob=.2); under(o, [(96, 70), (161, 70), (161, 74), (96, 74)], .5, 1.0)
    o = leaves(o, [(56, 138, 20, 14), (84, 138, 12, 7), (52, 166, 18, 24), (46, 188, 24, 12), (64, 98, 15, 7), (98, 92, 7, 12), (92, 76, 7, 9), (158, 134, 8, 5), (166, 98, 11, 6), (206, 146, 20, 12), (222, 168, 14, 22), (236, 188, 18, 12), (216, 104, 14, 8)], 370, 1.0); blooms(o, [(58, 131, 8, 0), (84, 135, 5, 2), (204, 141, 7, 1), (214, 150, 5, 0)], 39)
    weeds(o, [(80, 147), (74, 162), (68, 188)], 35, 80); weeds(o, [(172, 145), (200, 156), (222, 180)], 36, 80); save(22, o, None, [[140, 160, 110, .15]], 'A lychgate stands where the lane passes through the garden walls. The cobbles are worn hollow and green with age.')
def market_gate(o, y1=126., k=.72, xl=104.5, xr=145.4):
    """the little stone gate of the Market Place (room 19, paint_market.py), stone for stone, seen from further off. It must stay like the one in room 19 , not like the walls beside it: y1 = its foot, k = its size, xl / xr = left side of each pillar"""
    from paint_market import LP, RP
    Y0 = y1 - 82 * k; sy = lambda y: Y0 + (y - 111.4) * k; F_ = (.40 * np.interp(yy, (Y0, y1), (.86, 1.12)) * (1 + .10 * nz(77, 2.))).clip(.05, 1).astype(f32); dark = np.zeros((192, 320), f32) + .045
    for q, (st, x0, b0) in enumerate(((LP, xl, 53.6), (RP, xr, 103.8))):
        sx = lambda x: x0 + (x - b0) * k; st = [(sy(t), sx(xb), sx(a - 1.1), sx(b_ + .3), d * .62 * k) for t, xb, a, b_, d in st if t < 191]; e_ = [z[0] for z in st[1:]] + [y1 + .8]; b = Brush(); [b.poly([(z[1], z[0] - .2), (z[3] - .5, z[0] - .2), (z[3] - .5, e + .2), (z[1], e + .2)], V(.006, .006, .006)) for z, e in zip(st, e_)]; under(o, [(x0 - 1, y1 - 2), (x0 + 11, y1 - 2), (x0 + 11, y1 + 2.4), (x0 - 3, y1 + 2.4)], .6, 1.0); o = b.onto(o, 1)
        for i, ((t, xb, a, c, d), e) in enumerate(zip(st, e_)):
            m_ = (t + e) / 2; carved(o, [[(xb + .4, t + .4), (a + .9, t + .2), (a + 1.1 + d, e - .1), (xb + .7, e - .2)]], dark, GREY, seed=130 * (q + 1) + i, gap=.08, round_=1.7, bed=.02, own=.4)
            carved(o, [[(a, t + .2), ((a + c) / 2, t - .1), (c - .5, t + .15), (c + .1, m_ - .2), (c - .4, e - .45), (c - 1.2, e + .1), (a + d + .6, e), (a + d * .7, m_)]], F_, GREY, seed=160 * (q + 1) + i, gap=.02, round_=1.7, wob=.26, bed=.04, gain=1.55, relief=1.25)
    a, c = xl - 1.6, xr + 13.6; js = [a + (c - a) * t for t in (0, .16, .33, .52, .69, .85, 1)]; tp, bt = lambda x: np.interp(x, (a, a + 20, c), (sy(106.6), sy(106.4), sy(110.4))), lambda x: np.interp(x, (a, a + 20, c), (sy(109.6), sy(110.4), sy(113.4)))
    under(o, [(a, sy(110)), (c, sy(114)), (c, sy(115.4)), (a, sy(111.6))], .55, 1.0); carved(o, [[(u, tp(u)), (v, tp(v)), (v, bt(v)), (u, bt(u))] for u, v in zip(js, js[1:])], F_ * .7 + .12, GREY, seed=9, gap=.02, round_=1.1, gain=1.35, bed=.05)
    # its creepers, hanging where they hang in room 19
    b = Brush(); runs = ((a + .8, 107, 116), (a + 9, 107, 110), (a + 18, 107, 120), (a + 21, 107, 113), (a + 31, 107, 115), (a + 36, 108, 112), (c - 6, 110, 117), (c - 2, 110, 124), (xl + 9, 131, 142), (xr + 7, 123, 147), (xr + 5, 134, 141))
    for x_, t0, t1 in runs:
        p = [(x_ + .3 * np.sin(t * 1.1 + x_), sy(t)) for t in np.linspace(t0, t1, int(t1 - t0) + 2)]; b.line(p, .40, V(.03, .08, .02)); b.line(p, .20, V(.16, .27, .09))
    return leaves(b.onto(o), [(x_, (sy(t0) + sy(t1)) / 2, 1.15, (sy(t1) - sy(t0)) / 2 + .6) for x_, t0, t1 in runs], 78, 1.0, (.55, .95), .12, .5, .4)
def r25(M):
    """the lane to the Market Place: nothing but green on both sides, as on the map; the cobbles give way to brown earth, and the little stone gate of room 19 stands at the end"""
    o = np.zeros((H, W, 3), f32); wood(o, 505, [([(54, 116), (57, 70), (50, 20)], (9, 7, 4.4)), ([(220, 118), (216, 70), (223, 20)], (9, 7, 4.4))], [(50, 34, 26, 20), (66, 48, 18, 14), (40, 60, 16, 18), (222, 34, 26, 20), (206, 48, 18, 14), (234, 60, 16, 18)], .42)      # trees only at the far sides: beyond the gate lies the open market
    m = (yy > 99) & (yy <= 125) & (xx > np.interp(yy, (99, 112, 125), (88, 98, 101))) & (xx < np.interp(yy, (99, 112, 125), (176, 166, 158))) | (yy > 125) & (xx > np.interp(yy, (97, 104, 112, 125, 128, 134, 142, 150, 164, 192), (124, 121, 118, 102, 99, 88, 75, 71, 68, 62)) + .8 * nz(45, 2.)) & (xx < np.interp(yy, (97, 104, 112, 125, 128, 134, 142, 150, 164, 192), (140, 143, 146, 150, 158, 168, 182, 210, 218, 232)) + .8 * nz(46, 2.))
    ground(o, M, m, 47, 142, 160, 104, 60, .10, lambda x, y: 1.0 - (y - 126) / 52 + .0016 * (x - 128)); la = sm(up(blur(m.astype(f32), .6)), .3, .6); fade(o, 1 - la * (1 - (.10 + .90 * sm(GY, 96, 124)))); L = light(140, 124, 125, 70)
    tl, bl, tr, br = P((38, 121), (80, 117), (107, 107)), P((38, 150), (80, 142.6), (107, 128)), P((154, 107), (180, 114), (234, 124)), P((154, 127), (180, 142), (234, 156)); shade = L * np.interp(xx, (100, 126, 136, 150, 164, 178), (1, 1.12, 1.16, 1.16, 1.12, 1)).astype(f32)
    for a, b_, t_, q, sd in ((38, 107, tl, bl, 520), (154, 234, tr, br, 530)):
        old_wall(o, wallrows(a, b_, lambda x: t_(x) + (q(x) - t_(x)) * .24, q, 3, 8.6, sd), shade, M['stone'], seed=sd, gain=1.3, round_=1.5, wob=.2, own=.24); old_wall(o, wallrows(a, b_, t_, lambda x: t_(x) + (q(x) - t_(x)) * .27, 1, 10.5, sd + 1), np.clip(shade * 1.25, 0, 1), M['stone'], seed=sd + 1, gain=1.35, round_=1.6)
    o = leaves(o, [(48, 108, 22, 17), (72, 110, 17, 10), (90, 112, 9, 4), (176, 110, 9, 4), (194, 110, 15, 8), (214, 112, 18, 13), (230, 122, 16, 18), (46, 154, 18, 13), (62, 160, 13, 11), (50, 180, 20, 18), (84, 141, 9, 4), (198, 149, 11, 6), (222, 160, 15, 12), (234, 182, 16, 16), (222, 172, 9, 10)], 470); blooms(o, [(74, 105, 8, 0), (52, 104, 6, 2), (196, 147, 5, 1), (210, 107, 8, 3), (50, 146, 5, 1)], 49); weeds(o, [(96, 137), (78, 148), (70, 188)], 45, 80); weeds(o, [(170, 135), (196, 152), (220, 178)], 46, 80)
    o = np.clip(o * (1 + .16 * np.exp(-((GX - 131) / 52) ** 2 - ((GY - 116) / 34) ** 2))[..., None] * V(1.02, 1.0, .97), 0, 1).astype(f32)      # a soft light gathers at the gate
    o = market_gate(o); weeds(o, [(101, 129), (108, 127.6), (116, 127)], 47, 16, .6); weeds(o, [(144, 127), (152, 127.6), (159, 130)], 48, 16, .6)
    save(25, o, None, [[140, 160, 110, .15]], 'Hedges grow over the low walls on both sides of the lane. A little stone gate marks the place where the cobbles give way to the brown earth of the Market Place.')
if __name__ == '__main__':
    M = mats(); todo = [int(n) for n in sys.argv[2:]] or [21, 22, 23, 24, 25]; [globals()[f'r{n}'](M) for n in todo]
