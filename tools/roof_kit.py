"""Tiled roofs laid the way the original draws them: course lines measured by hand, upright joints read from the original's pixels inside each course and leaning with the roof's own edge, every tile lapping over the course below."""
from town_kit import *
def cut(p, clip):
    """the part of tile p inside the convex outline clip"""
    clip = [np.array(c, f32) for c in clip]; s = np.sign(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(clip, clip[1:] + clip[:1]))); p = [np.array(q, f32) for q in p]
    for a, b in zip(clip, clip[1:] + clip[:1]):
        f = lambda q: s * ((b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0])); out = []
        for u, v in zip(p, p[1:] + p[:1]):
            fu, fv = f(u), f(v)
            if fu >= 0: out.append(u)
            if fu * fv < 0: out.append(u + (v - u) * fu / (fu - fv))
        p = out
        if len(p) < 3: return []
    return p
def joints(y, at_, n, w, last, u0, u1, var=.35, trust=1.0):
    """where the upright joints of one course stand, in 0..1 along it: the darkest places that give tiles about w wide and do not stand under a joint of the course above"""
    N = 160; us = np.linspace(u0, u1, N); v = np.zeros(N)
    for t in np.linspace(.25, .8, 5):
        x, yy = at_(us, t); xi, yi = np.clip(x - .5, 0, 318.99), np.clip(yy - .5, 0, 190.99); x0, y0 = xi.astype(int), yi.astype(int); fx, fy = xi - x0, yi - y0; v += (y[y0, x0] * (1 - fx) + y[y0, x0 + 1] * fx) * (1 - fy) + (y[y0 + 1, x0] * (1 - fx) + y[y0 + 1, x0 + 1] * fx) * fy
    v /= 5; loc = np.convolve(np.pad(v, 12, 'edge'), np.ones(25) / 25, 'valid'); cost = trust * (v - loc) / (loc.mean() + 1e-3) * 2.2
    if last is not None and len(last): cost = cost + .9 * np.exp(-(np.abs(us[:, None] - np.array(last)[None]).min(1) / (w * .16)) ** 2)
    best = np.full(N, 1e9); frm = np.full(N, -1); du = us[1] - us[0]
    for i in range(N):
        if us[i] - u0 < w * 1.05: best[i] = cost[i]                         # the first joint: a part tile at the edge
        for j in range(max(0, int(i - w * 1.6 / du)), int(i - w * .55 / du) + 1):
            if j >= 0 and i > j:
                c = best[j] + cost[i] + ((us[i] - us[j]) / w - 1) ** 2 / var
                if c < best[i]: best[i], frm[i] = c, j
    ok = [i for i in range(N) if u1 - us[i] < w * 1.05]; i = min(ok, key=lambda i: best[i]); out = []
    while i >= 0: out.append(float(us[i])); i = frm[i]
    return sorted(out)
def tile(o, p, R, lum, seed, gap=.16, lap=.5, ends=.10, rough=1.0, age=0.):
    """one tile, p = top left, top right, bottom right, bottom left (its top may lie under the course above): flat clay, darker where the upper course shades it, a lit lower edge, a thin shadow on the tile below"""
    p = np.array(p, f32); z = lambda n: float(hash1(np.array(seed + 77), n))
    if age: p = p + age * np.array([[z(i * 2 + 20) - .5, z(i * 2 + 21) - .5] for i in range(4)], f32) * V(.34, .50); p = p + (V(*(p[3] - p[0])) * age * .20 * (z(31) - .3) if z(30) > .90 else 0); lum = lum * (1 + age * (.62 * (z(32) - .5) - (.42 if z(33) > .93 else 0)))      # old roofs: no tile sits quite true, some have slipped, some are fired or weathered darker
    c, x, y = win(p[:, 0].min() - .6, p[:, 1].min() - .6, p[:, 0].max() + .6, p[:, 1].max() + 1.2)
    if min(x.shape) < 3: return
    D = edges(p, x, y); sh = edges(p + V(.10, lap), x, y); lay(o, c, ramp(np.full(x.shape, .035, f32), R), .72 * sm(np.minimum.reduce(sh), -.25, .25))
    r = lambda n: float(hash1(np.array(seed), n)); i = r(3) * 40; e = p[1] - p[0]; f = p[3] - p[0]; det = e[0] * f[1] - e[1] * f[0]
    if abs(det) < .1: return
    qx, qy = x - p[0][0], y - p[0][1]; v = np.clip((e[0] * qy - e[1] * qx) / det, 0, 1); u = np.clip((qx * f[1] - qy * f[0]) / det, 0, 1); sl = e[1] / (abs(e[0]) + 1e-3) * np.sign(e[0])
    d = -np.log(sum(np.exp(-np.clip(q, -6, 30) * 6) for q in D)) / 6 - gap; g1, g2, g3 = tex(N1, x / 22 + i, y / 22, 1.6), tex(N3, (x + sl * y) / 40 + i, (y - sl * x) / 9, 1.0), tex(N4, x / 22, y / 22 + i, 1.4); chip = sm(g3, 1.2, 1.9)
    low = np.exp(-np.clip(v, 0, 1) * 0) * np.exp(-(((1 - v) * np.hypot(*f) - .42) / .26) ** 2); L = lum * (.52 + .62 * sm(v, .05, .75)) * (1 + .30 * low) * (1 + rough * (.045 * g1 + .055 * g2 - .16 * chip)) * (.94 + .12 * (.5 - np.abs(u - .5)) * 2) * (1 - .45 * sm(v, .90, 1.0)) * (.88 + .24 * r(5))
    col = ramp(np.clip(L, 0, 1), R).astype(f32)
    if age:
        wu, wv = np.hypot(*e), np.hypot(*f); d = d - age * (.16 + .16 * np.clip(g1, -1, 1.5)) * sm(v, .55, .95)                                          # nibbled lower edge
        if z(34) > .74: cu = 0. if z(35) > .5 else 1.; d = np.minimum(d, np.hypot((u - cu) * wu, (v - 1) * wv) - age * (.35 + .75 * z(36)) + .10 * g1)          # a corner gone
        if z(37) > .90: col = col * (1 - .7 * np.exp(-(((u - .3 - .4 * z(38)) * wu + .16 * g1 - (v - .5) * (z(39) - .5) * wv) / .13) ** 2))[..., None]        # cracked through
        gy_ = lum_(col)[..., None]; k = age * (.10 + .40 * z(40) ** 2); col = col * (1 - k) + gy_ * V(1.06, .99, .90) * k
    lay(o, c, col, sm(d, -.07, .09))
def lay_roof(o, rgb, R, line, side, n, w, clip=None, gain=1.0, seed=1, u0=0., u1=1., lap=.35, lo=.10, hi=.58, trust=1.0, gap=.16, skip=None, age=0.):
    """n courses; line(k) and side(u, k) give the roof: side(u, k) = the point at u along course line k (k may be a fraction). w = width of a tile in u, a number or one for each course"""
    y = lum_(rgb.astype(f32) / 255); li = field(rgb, None, .6); last = None; rows = []
    if clip is not None: o[:] = o + (ramp(np.clip(.105 * (1 + .25 * tex(N3, GX / 22, GY / 22, 1.4)), 0, 1), R) - o) * sm(np.minimum.reduce(edges(clip, GX, GY)), -.08, .10)[..., None]
    for k in range(n):
        at_ = lambda u, t, k=k: side(u, k + t); wk = w(k) if callable(w) else w; js = joints(y, at_, n, wk, last, u0, u1, trust=trust); last = js; e = [u0 - wk * .02] + [j for j in js if u0 + wk * .22 < j < u1 - wk * .22] + [u1 + wk * .02]; rows.append(e)
    count = 0
    for k in range(n - 1, -1, -1):
        for a, b in zip(rows[k], rows[k][1:]):
            pt = lambda u, t: np.array([float(np.ravel(z)[0]) for z in side(np.array([u]), k + t)], f32); q = [pt(a, -lap * .6), pt(b, -lap * .6), pt(b, 1), pt(a, 1)]; m = sum(q) / 4
            cx, cy = np.clip([q[i][0] * f + q[j][0] * (1 - f) for i, j in ((0, 2), (1, 3)) for f in (.3, .5, .7)], 0, 319).astype(int), np.clip([q[i][1] * f + q[j][1] * (1 - f) for i, j in ((0, 2), (1, 3)) for f in (.3, .5, .7)], 0, 191).astype(int); l = float(li[cy, cx].mean())
            if skip is not None and skip(*m): continue
            if clip is not None:
                z = cut(q, clip)
                if len(z) < 3: continue
                z = np.array(z); 
                if np.ptp(z[:, 0]) < .5 or np.ptp(z[:, 1]) < .5: continue
                c_, x, y_ = win(q[0][0] - 3, q[0][1] - 1, q[2][0] + 3, q[2][1] + 3); s0, s1 = max(0, int((min(v[0] for v in q) - 2) * Q)), int((max(v[0] for v in q) + 2) * Q); t0, t1 = max(0, int((min(v[1] for v in q) - 2) * Q)), int((max(v[1] for v in q) + 3) * Q); c = (slice(t0, t1), slice(s0, s1)); keep = o[c].copy(); tile(o, q, R, min(max(l * gain, lo), hi), seed * 1000 + count, gap=gap, age=age); m_ = sm(np.minimum.reduce(edges(clip, GX[c], GY[c])), -.08, .10)[..., None]; o[c] = keep * (1 - m_) + o[c] * m_
            else: tile(o, q, R, min(max(l * gain, lo), hi), seed * 1000 + count, gap=gap, age=age)
            count += 1
    return rows
# ---- lettering: strokes of a broad pen held at a slant, one letter in a box 0..w x 0..1 (0 = top)
ABC = {'T': (.62, [[(.0, .06), (.62, .06)], [(.31, .06), (.31, 1)]]), 'h': (.48, [[(.06, 0), (.06, 1)], [(.06, .52), (.24, .40), (.40, .52), (.40, 1)]]), 'e': (.46, [[(.05, .70), (.40, .64), (.36, .46), (.20, .40), (.05, .56), (.05, .82), (.18, 1), (.40, .92)]]), 'v': (.46, [[(.02, .42), (.20, 1), (.40, .40)]]), 'r': (.38, [[(.06, .42), (.06, 1)], [(.06, .58), (.20, .42), (.34, .46)]]), 'd': (.48, [[(.40, .0), (.40, 1)], [(.40, .50), (.20, .40), (.05, .58), (.05, .84), (.20, 1), (.40, .88)]]), 'm': (.70, [[(.06, .42), (.06, 1)], [(.06, .54), (.20, .42), (.32, .54), (.32, 1)], [(.32, .54), (.48, .42), (.60, .54), (.60, 1)]]), 's': (.40, [[(.34, .48), (.18, .40), (.05, .52), (.10, .66), (.28, .74), (.34, .88), (.20, 1), (.03, .92)]]),
    'S': (.62, [[(.54, .16), (.36, .0), (.12, .06), (.04, .24), (.16, .42), (.42, .54), (.54, .74), (.44, .94), (.22, 1), (.02, .84)]]), 'A': (.66, [[(.32, .0), (.02, 1)], [(.32, .0), (.60, 1)], [(.12, .64), (.52, .64)]])}
def letters(s, x, y, h, to, wide=1.0, pen=.13, space=.10):
    """the strokes of a word as polygons; x, y = its top left corner, h its height, to(x, y) lays it on the board"""
    out = []; n = np.array((pen * h * .5, -pen * h * .28))
    for ch in s:
        w, st = ABC[ch]
        for q in st:
            q = [np.array((x + u * h * wide, y + v * h)) for u, v in q]
            for a, b in zip(q, q[1:]):
                pts = [a - n, a + n, b + n, b - n]; c = sum(pts) / 4; pts = sorted(pts, key=lambda p: np.arctan2(p[1] - c[1], p[0] - c[0])); out.append([to(*p) for p in pts]); 
            out += [[to(*(p + d)) for d in (np.array((-.035, -.05)) * h, np.array((.045, -.045)) * h, np.array((.035, .05)) * h, np.array((-.045, .045)) * h)] for p in q[1:-1]]
        x += (w * wide + space) * h
    return out, x
def width(s, h, wide=1.0, space=.10): return sum((ABC[c][0] * wide + space) * h for c in s) - space * h
def weather_roof(o, area, seed=0., lean=0.):
    """many winters on a roof: soot and rain runs down the slope, bleached and lichened patches, colour gone out of the clay. area: 0..1 over the whole picture; lean: how the runs slope"""
    rf = area * (o[..., 0] > o[..., 2] * 1.25); run = blur(tex(N1, (GX + lean * GY) / 70 + seed, GY / 420, 1.0).astype(f32), 5.); run = run / (run.std() + 1e-6); soot = sm(run + .5 * tex(N4, GX / 90 + seed, GY / 90, 1.0), .5, 2.2); bl_ = sm(tex(N4, GX / 34 + seed, GY / 26, 1.3) + .35 * tex(N1, GX / 12, GY / 12 + seed, 1.4), 1.1, 2.0); o[:] = o * (1.10 - .40 * soot * rf - .10 * (1 - rf))[..., None]
    L_ = lum_(o)[..., None]; k = (.62 * bl_ * rf)[..., None]; o[:] = o * (1 - k) + L_ * V(1.10, 1.08, .90) * k * 1.12; k = (.16 * rf)[..., None]; o[:] = o * (1 - k) + L_ * V(1.05, .98, .88) * k
def worn_roof(o, area, seed=0., amount=1.):
    """broken corners, slipped and missing bits, moss in the laps: for the roofs that are looked at closely"""
    rf = area * (o[..., 0] > o[..., 2] * 1.25); n1, n2, n3, n4 = tex(N1, GX / 26 + seed, GY / 22, 1.), tex(N2, GX / 9, GY / 7 + seed, 1.), tex(N3, GX / 4, GY / 3.4, 1.), tex(N4, GX / 13 + seed, GY / 9, 1.); L_ = lum_(o); lap = np.clip(blur(L_, 5.) - L_, 0, 1) * 6
    moss = sm(n1 + .5 * n2 + .9 * np.clip(lap, 0, 1), .75, 1.7) * rf * amount * .62; o[:] = o * (1 - moss[..., None]) + V(.120, .125, .050) * (.45 + 1.6 * L_ + .25 * n3)[..., None].clip(.1) * moss[..., None]
    chip = sm(n4 + .8 * np.clip(lap, 0, 1) + .35 * n3, 1.55, 1.75) * rf * amount; o[:] = o * (1 - .72 * chip)[..., None]; pale = sm(n2 - .7 * n1 + .3 * n3, 1.2, 2.0) * rf * amount * .4; o[:] = o * (1 - pale[..., None]) + (L_ * 1.2)[..., None] * V(1.02, .98, .88) * pale[..., None]; o[:] = o * (1 - .16 * rf * amount * sm(n1, -.6, 1.2))[..., None]
