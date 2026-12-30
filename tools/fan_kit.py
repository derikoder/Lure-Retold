"""Boards that run to a vanishing point: found in the original (`converge`, `cracks_at`), and painted board by board (`fan`)."""
from room_kit import *
def sample(rgb, mask):
    """how dark each pixel is against its own surroundings, and how far it can be trusted"""
    y = lum_(rgb.astype(f32) / 255) * mask; w = mask.astype(f32); m = blur(y, 3.) / (blur(w, 3.) + 1e-3) + .012; q = np.clip(y / m, 0, 2.2); return q, w * sm(m, .03, .09)
def profile(q, w, vp, lo, hi, n, flat=False, reach=None):
    """the mean of q along every ray: a floor's ray has the slope dx/dy = s, a wall's (flat) dy/dx = s"""
    ys, xs = np.where(w > .02); a, b = (ys - vp[1] + .5, xs - vp[0] + .5) if flat else (xs - vp[0] + .5, ys - vp[1] + .5); s = a / np.where(np.abs(b) < 4, 1e9, b); ok = (s > lo) & (s < hi); k = (s[ok] - lo) / (hi - lo) * (n - 1); i = k.astype(int); f = k - i; ww = w[ys, xs][ok]; v = q[ys, xs][ok] * ww; N, D = np.zeros(n + 1), np.zeros(n + 1)
    for j, g in ((i, 1 - f), (i + 1, f)): np.add.at(N, j, v * g); np.add.at(D, j, ww * g)
    return N[:n], D[:n]
def converge(rgb, mask, vx, vy, lo, hi, n=400, flat=False):
    """the vanishing point that makes the joints sharpest"""
    q, w = sample(rgb, mask); best = (-1,)
    for x in vx:
        for y in vy:
            N, D = profile(q, w, (x, y), lo, hi, n, flat); ok = D > D.mean() * .15; p = N / (D + 1e-3); s = np.convolve(p, np.ones(9) / 9, 'same'); v = float((((p - s) ** 2) * D)[ok].sum() / D[ok].sum()); best = max(best, (v, x, y))
    return best
def cracks_at(rgb, mask, vp, lo, hi, n=900, flat=False, soft=2.2, depth=.10, near=5):
    """the slopes of the joints"""
    q, w = sample(rgb, mask); N, D = profile(q, w, vp, lo, hi, n, flat); g = np.exp(-.5 * (np.arange(-12, 13) / soft) ** 2); p = np.convolve(N, g, 'same') / (np.convolve(D, g, 'same') + 1e-2); d = np.convolve(D, g, 'same'); wide = np.convolve(p, np.ones(41) / 41, 'same'); out = []
    for i in range(1, n - 1):
        if d[i] > d.mean() * .08 and p[i] == p[max(0, i - near):i + near + 1].min() and p[i] < wide[i] * (1 - depth): out.append(lo + (hi - lo) * i / (n - 1))
    return out
def daub(o, rgb, mask, R, hide=None, r=1.1, seed=1, gain=1.0, soft=.8, rough=1.0):
    """a wall of clay and limewash: the original's pools of light without their steps, trowelled and pitted"""
    y0 = lum_(rgb.astype(f32) / 255); w = (mask if hide is None else mask & ~hide).astype(f32); B0 = blur(y0 * w, 4.) / (blur(w, 4.) + .004); hd = .10 * blur((mask & (w < .5)).astype(f32), 1.); L = up((blur(y0 * w, r) + hd * B0) / (blur(w, r) + .015 + hd)); g1, g2, g3 = tex(N1, GX / 40 + seed, GY / 40, .8), tex(N2, GX / 16, GY / 22 + seed, .9), tex(N3, GX / 16 + seed, GY / 16, 1.0); pit = sm(tex(N4, GX / 22, GY / 22 + seed, 1.1), 1.3, 2.0); hgt = blur((.30 * g1 + .06 * g2 + .035 * g3 - .30 * pit).astype(f32), 1.8); gy, gx = np.gradient(hgt, 1. / Q); hair = np.exp(-(tex(N2, GX / 34 + seed, GY / 34, .55) / .012) ** 2) * sm(tex(N1, GX / 30, GY / 30 + seed, .7), .8, 1.5)
    L = L * 1.42 * gain * (1 + rough * (.05 * g1 + .04 * g2 + .03 * g3 - .12 * pit - .22 * hair)) * np.clip(1 + .5 * rough * (gx * .5 + gy * .8), .78, 1.22); m = sm(up(blur(mask.astype(f32), soft)), .35, .65)[..., None]; o[:] = o * (1 - m) + ramp(np.clip(L, 0, 1), R) * m
def fan(o, rgb, vp, js, y0, y1, R, cuts=None, seed=1, flat=False, hide=None, clip=None, **kw):
    """boards between the rays js of one vanishing point; cuts: {number of the board: where it is butted against the next}"""
    for k, (a, b) in enumerate(zip(js, js[1:])):
        p, c = (vp[0], vp[1]) if flat else (vp[1], vp[0]); f = lambda m: [(y0, c + m * (y0 - p)), (y1, c + m * (y1 - p))]; t, u = f(a), f(b)
        if t[0][1] + t[1][1] > u[0][1] + u[1][1]: t, u = u, t
        e = [y0] + sorted((cuts or {}).get(k, [])) + [y1]
        for i, (s, v) in enumerate(zip(e, e[1:])): band(o, rgb, s, v, t, u, R, seed=seed + k * 3 + i, vert=not flat, hide=hide, clip=clip, **kw)
def rubble(o, rgb, reg, R, floor=26, join=5, small=4, gain=1.5, seed=3, reach=1.2, shrink=-.04, contrast=.75, **kw):
    """a wall or chimney of field stones: each traced, set in relief, and given back the original's own colours"""
    lab = segments(rgb, reg, floor, join, small, r=.42); po = hulls(lab, shrink, .75); p = o.copy(); z = dict(gap=.05, round_=1.5, wob=.24, rough=.9, own=.10, bed=.16); z.update(kw); carved(p, po, field(rgb, ~reg | (lum_(rgb.astype(f32)) < floor), 1.3), R, seed=seed, gain=gain, **z); b = Brush()
    for h in po: b.poly(h, (1, 1, 1))
    a = np.asarray(b.im.filter(ImageFilter.GaussianBlur(Q * .3)), f32)[..., 3] / 255; p = settle(p, a, rgb, 1.0, contrast, reach); w = sm(up(blur(reg.astype(f32), .7)), .3, .6)[..., None]; o[:] = o * (1 - w) + p * w; return po
def close(web, n, o, sprites=None, light=None):
    """`finish`, but the people already in the folder stay in the list"""
    f = f'{web}/handdrawn/room{n}/manifest.json'; old = json.load(open(f)).get('files', {}); finish(None, web, n, o, sprites, light=light); m = json.load(open(f)); [m['files'].setdefault(k, v) for k, v in old.items()]; json.dump(m, open(f, 'w'), indent=1)
from trace_kit import settle
def line_of(b, pts, w, R, lum): b.line(pts, w + .35, ramp(np.array(lum * .12), R)); b.line(pts, w, ramp(np.array(lum), R)); b.line([(x - w * .22, y - w * .22) for x, y in pts], w * .35, ramp(np.array(min(lum * 1.7, 1.)), R))
def filled(js, step):
    """joints missed between two others are put back where the spacing asks for them"""
    out = [js[0]]
    for b in js[1:]:
        a = out[-1]; n = max(1, int(round((b - a) / step))); out += [a + (b - a) * i / n for i in range(1, n + 1)]
    return out
def butts(rgb, mask, vp, js, y0, y1, cut=.42, apart=9):
    """where a floor board ends against the next one: a short dark bar across the middle of the board"""
    y = lum_(rgb.astype(f32) / 255); out = {}
    for k, (a, b) in enumerate(zip(js, js[1:])):
        v = np.full(192, np.nan)
        for r in range(int(y0), int(y1)):
            xs = [vp[0] + (a + (b - a) * t) * (r + .5 - vp[1]) for t in (.3, .5, .7)]; q = [(y[r, int(x)], mask[r, int(x)]) for x in xs if 0 <= x < 320]
            if q and all(m for _, m in q): v[r] = np.mean([z for z, _ in q])
        for r in range(int(y0) + 3, int(y1) - 3):
            n = np.r_[v[r - 3:r - 1], v[r + 2:r + 4]]
            if np.isfinite(n).all() and np.isfinite(v[r]) and min(n[:2].mean(), n[2:].mean()) > .05 and v[r] < cut * n.mean() and (not out.get(k) or r - out[k][-1] > apart): out.setdefault(k, []).append(r + .5)
    return out
def courses(beds, joints, x0s, x1s, lean=0.):
    """bricks between traced courses: beds = lines (lists of points), joints = the x of the upright joints of each course, x0s / x1s = the ends of each course"""
    f = lambda p, x: float(np.interp(x, [q[0] for q in p], [q[1] for q in p])); g = lambda p, x: f(p, x) if p[0][0] <= x <= p[-1][0] else (p[0][1] + (x - p[0][0]) * (p[1][1] - p[0][1]) / (p[1][0] - p[0][0]) if x < p[0][0] else p[-1][1] + (x - p[-1][0]) * (p[-1][1] - p[-2][1]) / (p[-1][0] - p[-2][0])); out = []
    for t, b, js, a, z in zip(beds, beds[1:], joints, x0s, x1s):
        for l, r in zip([a] + list(js), list(js) + [z]): xs = np.array([l, r]); out.append([(x, g(t, x)) for x in xs] + [(x, g(b, x)) for x in xs[::-1]])
    return out
def bricks(o, rgb, polys, R, seed=1, gain=1.45, hide=None, r=1.4, **kw):
    z = dict(gap=.16, round_=.9, wob=.26, rough=.85, own=.16, bed=.20); z.update(kw); w = np.ones((192, 320), bool) if hide is None else ~hide; y = lum_(rgb.astype(f32) / 255); y = np.where(w, y, 0); wf = w.astype(f32); F_ = (blur(y, r) + .02 * blur(y, 6.) / (blur(wf, 6.) + .01)) / (blur(wf, r) + .02)
    for k, p in enumerate(polys):
        L = np.array(p); h = L[:len(L) // 2]; 
        cx = np.linspace(0, 1, max(2, int(np.ptp(L[:, 0]) / 5) + 1)); carved(o, [p], F_, R, seed=seed * 50 + k, gain=gain, **z)
    # the light runs on over the whole wall as it does in the original
    b = Brush(); [b.poly(p, (1, 1, 1)) for p in polys]; m = sm(np.asarray(b.im.filter(ImageFilter.GaussianBlur(Q * .3)), f32)[..., 3] / 255, .3, .7); o[:] = settle(o, m, np.dstack([ (blur(np.where(w, rgb[..., j], 0).astype(f32), .7) + .02 * blur(np.where(w, rgb[..., j], 0).astype(f32), 5.) / (blur(wf, 5.) + .01)) / (blur(wf, .7) + .02) for j in range(3)]), 1.0, .85, 1.3); g = sm(up(blur(y, 1.8)), .012, .070)[..., None]; o[:] = o * (1 - m[..., None] * (1 - g))
def cask_end(o, rgb, cx, cy, r, ang, R, n=6, seed=1, gain=1.0):
    """the head of a barrel lying on its side: boards, a chime all round, light from the original"""
    c, x, y = win(cx - r - 1, cy - r - 1, cx + r + 1, cy + r + 1); d = np.hypot(x - cx, y - cy); L0 = up(blur(lum_(rgb.astype(f32) / 255), 1.7))[c]; u, v = (x - cx) * np.cos(ang) + (y - cy) * np.sin(ang), -(x - cx) * np.sin(ang) + (y - cy) * np.cos(ang); wd = 2 * r / n; k = np.floor((v + r) / wd); f = (v + r) / wd - k; j = np.minimum(f, 1 - f) * wd; g = tex(N3, v / 5 + k * .7 + seed, u / 130, 1.) + .8 * tex(N1, v / 7 + k, u / 80 + seed, 1.); L = L0 * 1.42 * gain * (1 + .16 * g) * (.88 + .24 * hash1((k + seed * 11).astype(int), 3)) * (1 - .78 * np.exp(-(j / .26) ** 2)) * (1 + .22 * np.exp(-((f * wd - .6) / .3) ** 2)); L = L * sm(r - 1.5 - d, -.9, .9) ** .6; lay(o, c, ramp(np.clip(L, 0, 1), R), sm(r - 1.2 - d, 0, .15))
    a = np.arctan2(y - cy, x - cx); ring = 1 - np.abs(d - (r - .7)) / .85; Lr = (L0 * 1.42 * gain * 1.15 + .04) * (1 + .28 * np.cos(a + 2.2)) * (.55 + .6 * np.clip(ring, 0, 1)) * (1 + .12 * tex(N3, a * 2 + seed, d / 9, 1.)); lay(o, c, ramp(np.clip(Lr, 0, 1), R), sm(ring, 0, .22))
def cloth(o, k=.05):
    """the weave of a cloth, as a factor for what is painted there"""
    return 1 + k * (np.sin(GX * 2 * np.pi / .62) * .5 + np.sin(GY * 2 * np.pi / .58) * .5 + .8 * tex(N3, GX / 14, GY / 14, 1.) + .7 * tex(N1, GX / 30, GY / 22, 1.))
def flames(o, web, n, name, frames, at, mouth, back, soft=.42, logs=None):
    """a fire in its opening: the back wall and the logs are painted once, the tongues of flame follow the original frame by frame"""
    a = np.asarray(Image.open(f'{web}/assets/room{n}/sprites/{name}.png').convert('RGBA'), f32) / 255; w, h = a.shape[1] // frames, a.shape[0]; X, Y = at; c = (slice(Y * Q, (Y + h) * Q), slice(X * Q, (X + w) * Q)); b = Brush(); b.poly(mouth, (1, 1, 1)); m = np.asarray(b.im.filter(ImageFilter.GaussianBlur(1.2)), f32)[c][..., 3] / 255; out = []; pad = 4
    big_ = lambda z, s: blur(np.repeat(np.repeat(np.pad(z.astype(f32), pad), Q, 0), Q, 1), s * Q)[pad * Q:-pad * Q, pad * Q:-pad * Q]
    for f in range(frames):
        z = a[:, f * w:(f + 1) * w]; r_, g_, b_ = z[..., 0], z[..., 1], z[..., 2]; hot = (z[..., 3] > .5) & (r_ > .58) & ((r_ - b_ > .47) | (b_ > .75)); hv = np.where(hot, .35 * r_ + .65 * g_ + .5 * b_, 0); F = big_(hot, soft); T = big_(hv, soft) / (F + .05); body = sm(F, .30, .62); core = np.clip(T * sm(F, .3, .95), 0, 1.5); col = np.dstack([np.interp(core, (0, .35, .6, .9, 1.4), v) for v in ((.55, .86, .98, 1., 1.), (.07, .26, .52, .74, .92), (.0, .01, .03, .16, .62))]); glow = big_(hot, 2.6)[..., None]; p = back[c] * (1 + 1.5 * glow) + V(.16, .035, .0) * glow * .6; p = p * (1 - body[..., None]) + col * body[..., None]
        if logs is not None: la = logs[c][..., 3:] * (1 - .45 * body[..., None]); p = p * (1 - la) + logs[c][..., :3] * (1 + .9 * glow) * la
        out.append(down_(np.dstack([np.clip(p, 0, 1), m])))
    return np.concatenate(out, 1)
def half(P):
    """one side of the convex outline round points sorted by x"""
    H_ = []
    for p in P:
        while len(H_) > 1 and (H_[-1][0] - H_[-2][0]) * (p[1] - H_[-2][1]) - (H_[-1][1] - H_[-2][1]) * (p[0] - H_[-2][0]) <= 0: H_.pop()
        H_.append(p)
    return H_
def beam(web, n, name, frames, at, o, rgb, lit=None, amount=.9, gain=1.):
    """the slanting patch of light an open door throws on the floor: its outline and colour in every position are the original's (what is brighter than with the door shut), the boards or carpet in it are my own painting, lit; with the door shut there is nothing to draw"""
    a = np.asarray(Image.open(f'{web}/assets/room{n}/sprites/{name}.png').convert('RGBA'), f32) / 255; w, h = a.shape[1] // frames, a.shape[0]; X, Y = at; x1, y1 = min(X + w, 320), min(Y + h, 192); base = rgb[Y:y1, X:x1].astype(f32) / 255; hh, ww = base.shape[:2]
    fr = [np.where(z[..., 3:] > .5, z[..., :3], base) for z in (a[:hh, f * w:f * w + ww] for f in range(frames))]; shut = blur(lum_(fr[-1]), 1.1); src = (o if lit is None else lit)[Y * Q:y1 * Q, X * Q:x1 * Q]; out = []
    for z in fr:
        r = np.zeros((h * Q, w * Q, 4), f32); d = blur(lum_(z), 1.1) - shut; m = blur((d > .035).astype(f32), 1.) > .62; pts = [(float(x), float(y)) for x, y in zip(*np.nonzero(m)[::-1])]
        if len(pts) > 25:
            pts.sort()
            hull = half(pts)[:-1] + half(pts[::-1])[:-1]; im = Image.new('L', (ww * Q, hh * Q), 0); ImageDraw.Draw(im).polygon([((x + .5) * Q, (y + .5) * Q) for x, y in hull], fill=255); al = np.asarray(im.filter(ImageFilter.GaussianBlur(.55 * Q)), f32) / 255
            M = m.astype(f32); W_ = blur(M, 5.) + .06; mean_ = (z * M[..., None]).sum((0, 1)) / M.sum(); T = np.dstack([np.asarray(Image.fromarray(((blur(z[..., i] * M, 5.) + .06 * mean_[i]) / W_).astype(f32)).resize((ww * Q, hh * Q), Image.BILINEAR)) for i in range(3)]); L = lum_(src); body = T * (L / (blur(L, 2.5 * Q) + .012))[..., None].clip(.30, 1.8) * gain; body = np.maximum(body, src)
            r[:hh * Q, :ww * Q, :3] = np.clip(body, 0, 1); r[:hh * Q, :ww * Q, 3] = al * amount
        out.append(np.asarray(Image.fromarray((np.clip(r, 0, 1) * 255).astype(np.uint8), 'RGBA').resize((w * 4, h * 4), Image.BOX), f32) / 255)
    print('beam', name, [int((z[..., 3] > .4).sum() / 16) for z in out]); return np.concatenate(out, 1)
