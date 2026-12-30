"""Shared by the rooms indoors (30, 34, 36): boards traced from the original's own lines and light, iron brackets, and the light an open door throws across the room."""
from roof_kit import *
from castle_kit import rod, ball, STEEL
from paint_cell import up as enlarge
from concurrent.futures import ProcessPoolExecutor
YY, XX = np.mgrid[0:192, 0:320]
def ramp_of(cols, k=1.42):
    """a scale of one material through the original's own colours (0..255), dark to light"""
    out = [(0., (.006, .004, .003))]
    for c in cols:
        c = np.array(c, f32) / 255; t = float(lum_(c)) * k
        if t > out[-1][0] + .008: out.append((t, tuple(c)))
    t, c = out[-1]; out.append((max(1., t + .1), tuple(np.minimum(np.array(c) * (1. / max(t, .35)) ** .6, 1)))); return tuple(out)
def area(pts):
    """the pixels of the original inside an outline"""
    im = Image.new('L', (320 * 4, 192 * 4), 0); ImageDraw.Draw(im).polygon([(x * 4, y * 4) for x, y in pts], fill=255); return np.asarray(im.resize((320, 192), Image.BOX)) > 127
def band(o, rgb, x0, x1, top, bot, R, seed=1, gain=1.0, floor_=0., r=1.8, gap=.13, grainy=1.0, vert=False, hide=None, clip=None, lit=.22, dark=.45, tone=None, edge_=1.0, spread=.17):
    """one board from x0 to x1 between two lines (lists of points): its light is the original's own, read along the board and smoothed, so that it keeps its place but not its steps; long grain; one arris lit, one dark.
    vert: the board stands upright (then x0, x1 are heights and the points are (y, x)). hide: pixels that belong to something in front. tone: a fixed light in place of the original's"""
    y0 = lum_(rgb.astype(f32) / 255); w0 = np.ones(y0.shape, f32) if hide is None else (~hide).astype(f32); gx, gy = GX, GY; O = o
    if vert: y0, w0, gx, gy, O = y0.T, w0.T, GY.T, GX.T, o.transpose(1, 0, 2)
    f = lambda p, x: np.interp(x, [q[0] for q in p], [q[1] for q in p]); lo = min(q[1] for q in top) - 1; hi = max(q[1] for q in bot) + 1; h_, w_ = y0.shape; X0, X1, Y0, Y1 = max(x0 - .3, 0), min(x1 + .3, w_), max(lo, 0), min(hi, h_); c = (slice(int(Y0 * Q), int(Y1 * Q)), slice(int(X0 * Q), int(X1 * Q))); x, y = gx[c], gy[c]
    if min(x.shape) < 2: return
    xs_ = np.arange(int(max(x0, 0)), int(np.ceil(min(x1, w_)))) + .5; v_ = np.array([.14, .32, .5, .68, .86]); ys_ = np.clip(f(top, xs_)[:, None] * (1 - v_) + f(bot, xs_)[:, None] * v_ - .5, 0, h_ - 1.001); j = ys_.astype(int); t = ys_ - j; xi = np.minimum(xs_.astype(int), w_ - 1)[:, None]; s = lambda a: a[j, xi] * (1 - t) + a[j + 1, xi] * t
    if tone is None:
        wt = s(w0) ** 2 + 1e-5; va = s(y0 * w0) / (s(w0) + 1e-4); d = xs_[:, None] - xs_[None]; k1, k2 = np.exp(-.5 * (d / r) ** 2), np.exp(-.5 * (d / (6 * r)) ** 2); kv = np.exp(-.5 * ((v_[:, None] - v_[None]) / spread) ** 2); n1, d1 = k1 @ (va * wt) @ kv, k1 @ wt @ kv; n2, d2 = k2 @ (va * wt) @ kv, k2 @ wt @ kv; p = (n1 + .05 * n2 / d2) / (d1 + .05)
    else: p = np.repeat(np.array([tone(z) if callable(tone) else tone for z in xs_], f32)[:, None], 5, 1) / 1.42
    T, B = f(top, x), f(bot, x); wd = np.maximum(B - T, .05); v = np.clip((y - T) / wd, 0, 1); a = np.clip(x - xs_[0], 0, len(xs_) - 1.001); i = a.astype(int); a = a - i; q = np.clip((v - v_[0]) / (v_[1] - v_[0]), 0, 3.999); m = q.astype(int); q = q - m; P_ = (p[i, m] * (1 - a) + p[np.minimum(i + 1, len(xs_) - 1), m] * a) * (1 - q) + (p[i, m + 1] * (1 - a) + p[np.minimum(i + 1, len(xs_) - 1), m + 1] * a) * q
    n = v * float(np.mean(f(bot, xs_) - f(top, xs_))); kn = tex(N2, x / 30 + seed * 1.7, n / 14, .7); nn = n + .35 * kn; g = tex(N3, nn / 5 + seed * .3, x / 160, 1.0); g1 = tex(N1, nn / 7 + seed * .3, x / 90, 1.0); g2 = tex(N1, x / 24 + seed, n / 12, .6); split = np.exp(-(tex(N2, nn / 8 + seed, x / 120, 1.0) / .05) ** 2); d0, d1_ = y - T, B - y; ch = np.minimum(.5, wd * .2)
    L = (P_ * 1.42 * gain + floor_) * (1 + grainy * (.14 * g + .13 * g1 + .09 * g2) - .24 * grainy * split) * (1 + lit * np.exp(-(d0 / ch) ** 2) - dark * np.exp(-(d1_ / ch) ** 2)); e = np.minimum(np.minimum(d0, d1_), np.minimum(x - x0, x1 - x) + .1) + .05 * tex(N1, x / 22 + seed, n * .02, 1.6)
    cl = 1. if clip is None else sm(np.minimum.reduce(edges(clip, x, y) if not vert else edges(clip, y, x)), -.06, .10); lay(O, c, ramp(np.clip(P_ * 1.42 * gain * .26, 0, 1), R), sm(e, -.10, .02) * cl * edge_); lay(O, c, pc.kuwahara(ramp(np.clip(L, 0, 1), R).astype(f32), 1), sm(e - gap, -.06, .10) * cl)
def rays(vx, vy, js, x):
    """the heights at x of the lines that leave the vanishing point at the angles js"""
    return [vy + (x - vx) * float(np.tan(j)) for j in js]
def bracket(b, a, z, w=.9, lum=1.0):
    """a hand-forged shelf iron: from the front of the shelf (a) back under it to the wall, then down the wall to z"""
    c = lambda l: ramp(np.array(l * lum), STEEL); m = (z[0], a[1] + 1.6); b.line([a, m, z], w + .5, c(.03)); b.line([a, m, z], w, c(.42)); b.line([(a[0] - .2, a[1] - .1), (m[0] - .2, m[1])], w * .4, c(.95)); b.line([(z[0] - .2, m[1] + .4), (z[0] - .2, z[1] - .3)], w * .32, c(.75)); b.oval(z[0], z[1] - .7, .28, .28, c(.10))
def door_light(web, n, name, frames, at, o, rgb, soft=.55, most=9., lit=None):
    """the light an open door throws over floor and wall, in all its positions: my own painting made as much brighter as the original's is, inside the original's own outline. lit: the same boards painted in full light, for places that lie in the dark while the door is shut"""
    from paint_rooms import edge
    a = np.asarray(Image.open(f'{web}/assets/room{n}/sprites/{name}.png').convert('RGBA'), f32) / 255; w, h = a.shape[1] // frames, a.shape[0]; X, Y = at; out = []; y0, y1, x0, x1 = max(Y - 4, 0), min(Y + h + 4, 192), max(X - 4, 0), min(X + w + 4, 320); hh, ww = y1 - y0, x1 - x0; base = rgb[y0:y1, x0:x1].astype(f32) / 255; p = (o if lit is None else lit)[y0 * Q:y1 * Q, x0 * Q:x1 * Q]; small_ = p.reshape(hh, Q, ww, Q, 3).mean((1, 3)); pad = np.zeros((h + 8, frames * w, 4), f32); pad[4:-4] = a
    big = lambda z: blur(np.repeat(np.repeat(z.astype(f32), Q, 0), Q, 1), .6 * Q)
    for f in range(frames):
        z = np.zeros((h + 8, w + 8, 4), f32); z[4:-4, 4:-4] = a[:, f * w:(f + 1) * w]; z = z[y0 - Y + 4:y0 - Y + 4 + hh, x0 - X + 4:x0 - X + 4 + ww]; al = z[..., 3] > .5; z[..., :3] = np.where(al[..., None], z[..., :3], 0); al0 = al; al = closed(np.pad(al, 4), 2)[4:-4, 4:-4] if lit is not None and al.any() else al; m = al0.astype(f32); r = np.zeros((h * Q, w * Q, 4), f32)
        if al.any():
            av = lambda q, s=1.5: blur(q * m, s) / (blur(m, s) + 1e-3); T = np.dstack([av(z[..., i]) for i in range(3)]); lt = lum_(T); gain = np.clip(lt / (av(lum_(small_), 2.2) + .006), .8, most); T_, G_ = np.dstack([big(T[..., i]) for i in range(3)]), big(gain)[..., None]; body = p * G_; lm = lum_(body)[..., None]; body = .4 * body + .6 * lm * T_ / (lum_(T_)[..., None] + 1e-3); body = body + T_ * .22 * (1 - sm(lm, 0, .10)); body = body if lit is None else p * big(np.clip(blur(lt * m, 2.) / (blur(m, 2.) + 1e-3) / (blur(lum_(small_) * m, 3.) / (blur(m, 3.) + 1e-3) + .01), .5, 1.8))[..., None]; full = np.zeros((192, 320), bool); full[y0:y1, x0:x1] = al; e = sm(blur(np.asarray(edge(full), f32).reshape(H, W)[y0 * Q:y1 * Q, x0 * Q:x1 * Q], soft * Q), .30, .70); q = np.dstack([np.clip(body, 0, 1), e]); u0, v0 = max(Y - y0, 0), max(X - x0, 0); u1, v1 = min(Y + h, y1) - y0, min(X + w, x1) - x0; ay, ax = max(y0 - Y, 0), max(x0 - X, 0); r[ay * Q:(ay + u1 - u0) * Q, ax * Q:(ax + v1 - v0) * Q] = q[u0 * Q:u1 * Q, v0 * Q:v1 * Q]
        out.append(down_(r))
    return np.concatenate(out, 1)
def kept(web, n, name):
    """the sheet as it was painted last time (--room: only the room itself is painted again)"""
    f = f'{web}/handdrawn/room{n}/sprite_{name}.png'; return np.asarray(Image.open(f).convert('RGBA'), f32) / 255 if '--room' in sys.argv and os.path.exists(f) else None
def lathe(o, pts, R, lum=.6, seed=1, key=-.45, bands=(), RB=STEEL):
    """a turned or thrown vessel: pts = (height, middle, half width) from top to foot; light from the side `key`; bands = (height, thickness) of iron hoops"""
    ys_, xs_, ws = zip(*pts); c, x, y = win(min(a - b for a, b in zip(xs_, ws)) - 1, ys_[0] - 1, max(a + b for a, b in zip(xs_, ws)) + 1, ys_[-1] + 1); yy = np.clip(y, ys_[0], ys_[-1]); q = np.linspace(ys_[0], ys_[-1], 80); wq = np.convolve(np.pad(np.interp(q, ys_, ws), 4, 'edge'), np.ones(9) / 9, 'valid'); m, hw = np.interp(yy, ys_, xs_), np.maximum(np.interp(yy, q, wq), .1); u = np.clip((x - m) / hw, -1, 1); z = np.sqrt(1 - u * u); s = np.clip(.16 + .84 * np.maximum(u * key + z * .82, 0), 0, 1); hl = np.exp(-((u - key * .9) / .16) ** 2); g = 1 + .10 * tex(N3, x / 22 + seed, y / 9, 1.0) + .10 * tex(N1, x / 22 + seed, y / 22, .8); mk = sm((1 - np.abs((x - m) / hw)) * hw, -.05, .16) * sm(np.minimum(y - ys_[0], ys_[-1] - y), -.05, .15); lay(o, c, ramp(np.clip(lum * (s + .30 * hl) * g, 0, 1), R), mk)
    for yh, t in bands: d = np.abs(y - yh - .5 * z * .8); lay(o, c, ramp(np.clip((s * .55 + .5 * hl) * g, 0, 1), RB), sm(t / 2 - d, -.05, .12) * sm((1 - np.abs((x - m) / hw)) * hw + .25, -.05, .16))
def wicker(o, pts, R, lum=.6, seed=1, key=-.2):
    """a basket woven round a vessel: thin rods going over and under upright stakes"""
    ys_, xs_, ws = zip(*pts); c, x, y = win(min(a - b for a, b in zip(xs_, ws)) - 1, ys_[0] - 1, max(a + b for a, b in zip(xs_, ws)) + 1, ys_[-1] + 1); yy = np.clip(y, ys_[0], ys_[-1]); m, hw = np.interp(yy, ys_, xs_), np.maximum(np.interp(yy, ys_, ws), .1); u = np.clip((x - m) / hw, -1, 1); z = np.sqrt(1 - u * u); an = np.arcsin(u) * 3.2; row = (y - .7 * z) / .92; k = np.floor(row); fr = row - k; over = np.sin((an + (k % 2) * .5) * 2 * np.pi); L = lum * (.30 + .70 * np.maximum(u * key + z, 0)) * (.62 + .38 * over) * (.30 + .90 * np.sin(np.pi * fr) ** .7) * (1 + .18 * tex(N3, x / 9 + seed, y / 9, 1.)); d = np.minimum((1 - np.abs((x - m) / hw)) * hw, np.minimum(y - ys_[0], ys_[-1] - y + .3 * z)); lay(o, c, ramp(np.clip(L, 0, 1), R), sm(d + .10 * over, -.05, .2))
def jar(o, x0, x1, y0, y1, fill, level, label=True, lum=1.0):
    """a small glass jar: dark lid, thick glass, coloured liquid up to `level`, a paper label"""
    b = Brush(); w = x1 - x0; G = lambda l, a=1.: (V(l, l, l * 1.01) * lum, a); f = np.array(fill, f32); r = .5; sh = y0 + 1.5; body = [(x0 + r, sh), (x1 - r, sh), (x1, sh + .8), (x1, y1 - .4), (x1 - .4, y1), (x0 + .4, y1), (x0, y1 - .4), (x0, sh + .8)]; b.poly(body, *G(.20)); inn = lambda y: [(x0 + .45, y), (x1 - .45, y), (x1 - .45, y1 - .45), (x0 + .45, y1 - .45)]; b.poly(inn(sh + .7), *G(.115)); b.poly(inn(level), f * .62); b.poly([(x0 + .45, level), (x0 + w * .55, level), (x0 + w * .55, y1 - .45), (x0 + .45, y1 - .45)], f * .92); b.oval((x0 + x1) / 2, level, w / 2 - .45, .28, np.minimum(f * 1.35 + .05, 1)); b.poly([(x0 + .5, y0), (x1 - .5, y0), (x1 - .4, y0 + 1.5), (x0 + .4, y0 + 1.5)], *G(.34)); b.line([(x0 + .6, y0 + .3), (x1 - .7, y0 + .3)], .35, *G(.72)); b.line([(x1 - .75, sh + .9), (x1 - .75, y1 - .9)], .34, *G(.80, .85)); b.line([(x0 + .22, sh + 1), (x0 + .22, y1 - .6)], .26, *G(.48))
    if label: q = [(x0 + w * .20, y1 - 2.9), (x0 + w * .68, y1 - 2.9), (x0 + w * .68, y1 - 1.2), (x0 + w * .20, y1 - 1.2)]; b.poly(q, V(.62, .53, .38) * lum); [b.line([(x0 + w * .27, y), (x0 + w * .60, y)], .16, V(.20, .13, .08)) for y in (y1 - 2.4, y1 - 1.8)]
    o[:] = b.onto(o, .7)
