"""The gates of the Weregate (room 15): old wooden leaves shod with iron, the outline of a dragon scratched across the two of them, its neck arched over and its head low on the right, along the lines of the original; the vines are painted over the gates in one piece."""
from town_kit import *
LX = (9, 17, 24, 29, 30.8); RX = (45, 39, 35, 32, 30.8)                               # inner edge of the left and right leaf in the five positions (pixels of the picture)
LI = ((10, 89), (9, 90), (8, 91.6), (7, 94), (6, 94.5)); RI = ((9.4, 88.4), (8.4, 89.8), (7.4, 91.4), (6.4, 93.2), (6, 94.2))      # top and foot of that edge
ARCH = [(104, 53), (108, 46.4), (113, 41.8), (119, 38.8), (129.5, 37.4), (140, 38.4), (147, 41.4), (153, 46.8), (157.4, 53), (160, 62), (161, 75), (161, 126), (129.5, 126.8), (104, 128.8)]
def curve(p, closed=False, n=3):
    p = [np.array(q, f32) for q in p]
    for _ in range(n):
        z = [] if closed else [p[0]]
        for a, b in zip(p, p[1:] + p[:1] if closed else p[1:]): z += [a * .75 + b * .25, a * .25 + b * .75]
        p = z if closed else z + [p[-1]]
    return [tuple(q) for q in p]
def ribbon(p, w):
    """a limb: outline of a stroke along p whose half width runs through w"""
    c = np.array(curve(p)); t = np.gradient(c, axis=0); t /= np.hypot(t[:, 0], t[:, 1])[:, None] + 1e-6; n = np.stack([-t[:, 1], t[:, 0]], 1); h = np.interp(np.linspace(0, 1, len(c)), np.linspace(0, 1, len(w)), w)[:, None]; return [tuple(q) for q in c + n * h] + [tuple(q) for q in (c - n * h)[::-1]]
C_ = (slice(30 * Q, 134 * Q), slice(100 * Q, 166 * Q))
def mask_(p):
    b = Brush(); b.poly(p, V(1, 1, 1)); return (np.asarray(b.im, f32)[..., 3] / 255)[C_]
DRAGON = (
    # neck: rises from the shoulders, arches over and comes down on the right; head low and forward
    ([(136.4, 65.6), (138.6, 58.4), (142.4, 52.4), (147, 50.4), (151, 52.8), (153.2, 57.4)], .8), ([(141.6, 74), (143.6, 67), (144.4, 60.6), (146.4, 57.2), (148.6, 58), (149.6, 61.4)], .7),
    ([(153.2, 57.4), (154.6, 58.4), (155.9, 60.0), (155.5, 61.8), (155.6, 64.0), (156.6, 67.0), (157.9, 69.0), (158.2, 70.8), (157.2, 72.0), (156.0, 71.4)], .85), ([(156.0, 71.4), (154.8, 69.2), (153.2, 66.6), (152.0, 65.6)], .6), ([(152.6, 67.0), (153.8, 69.6), (154.8, 72.6), (154.4, 74.2), (152.8, 73.6), (150.8, 70.4), (149.8, 66.0), (149.6, 61.4)], .8),
    ([(155.4, 70.0), (155.2, 71.6)], .4), ([(154.0, 68.0), (153.9, 69.4)], .35), ([(153.0, 61.4), (154.0, 61.2), (154.8, 62.0)], .75), ([(156.8, 69.6), (157.3, 69.9)], .5), ([(152.8, 57.2), (153.8, 55.0), (155.8, 53.6)], .7), ([(151.4, 59.4), (152.6, 58.6), (152.8, 57.2)], .5), ([(147.6, 50.4), (148.6, 49.0), (149.6, 51.4)], .4), ([(143.0, 52.0), (142.6, 50.2), (145.2, 50.9)], .4),
    # the near wing: arm, then the long fingers as the original has them
    ([(128.4, 62.6), (125.2, 63.4), (122.6, 59.6), (120.4, 54.6), (117.8, 49.6)], .8), ([(117.8, 49.6), (116.8, 60), (113.4, 68.6), (111.6, 78), (111.5, 93.6)], .7), ([(117.9, 50), (116, 64), (115.6, 82), (117.4, 89.6)], .6), ([(118.1, 50), (118.6, 62), (118.8, 73), (119.6, 80)], .6), ([(118.6, 51), (121.4, 62), (121.8, 72), (121.8, 82)], .55), ([(111.5, 93.6), (113.6, 88.2), (117.4, 89.6), (117.8, 83.4), (119.8, 80.4), (121.8, 82)], .4),
    # the far wing behind the neck
    ([(133.6, 64), (131.4, 57), (132.2, 47.6)], .55), ([(132.2, 47.6), (134.4, 55), (136.4, 62)], .45),
    # back, belly, the folds of the flank
    ([(128.4, 62.6), (126.0, 68), (123.2, 76), (122.2, 82.6), (124.6, 88.2), (127.6, 92.2), (128.2, 96)], .75), ([(141.6, 74), (142.4, 80), (140.8, 86.4), (136.6, 92.6)], .7), ([(131.2, 70.6), (132.6, 75.6), (131.9, 81), (133.8, 86.4)], .45), ([(136.6, 67.6), (138.2, 73.4), (136.8, 79), (136.5, 84)], .45),
    # legs
    ([(122.4, 86), (117.4, 91.4), (114.6, 95), (114.3, 101.6), (116.4, 108.4), (113.6, 109.6)], .6), ([(125.6, 90.4), (119.4, 94.4), (117.6, 98.4), (118, 103), (119.2, 107.6), (116.4, 108.4)], .5), ([(140.8, 86.4), (143.6, 90.8), (144.5, 95.6), (143.8, 101.6), (142.4, 107), (145.4, 109)], .7), ([(137.4, 92.4), (140.6, 96.4), (141, 101.6), (139.6, 107.6), (142.4, 109.4)], .5), ([(142.4, 79.6), (145.4, 83.8), (145.6, 93.6), (148.4, 95.8)], .55),
    # the tail, curled between the feet
    ([(135.4, 93.4), (137.5, 99.4), (137, 107.4), (133.8, 111.4), (129, 111.2), (126.2, 107.2), (123.8, 105), (121.2, 106.4), (119.2, 110.6)], .7), ([(130.8, 93), (133.4, 98), (133.7, 104.6), (131.4, 108.2), (129.4, 106.8), (127, 103.6), (123.8, 102.4), (120.6, 104.8), (119.2, 110.6)], .55))
def dragon():
    """the carving: only an outline, scratched into the boards by hand long ago; deep here, all but worn away there"""
    x, y = GX[C_], GY[C_]; out = np.zeros(x.shape, f32)
    for k, (p, w) in enumerate(DRAGON):
        c = np.array(curve(p, n=3)); t = np.linspace(0, 1, len(c)); w_ = w * (.62 + .30 * np.sin(np.pi * np.clip(t * 1.15, 0, 1)) + .16 * np.sin(t * 17 + k * 2.1)); b = Brush(); [b.line([tuple(u), tuple(v)], z, V(1, 1, 1)) for u, v, z in zip(c, c[1:], w_)]; out = np.maximum(out, (np.asarray(b.im, f32)[..., 3] / 255)[C_] * (.80 + .2 * float(hash1(np.array(k), 9))))
    worn = sm(tex(N1, x / 40, y / 34, 1.) + .5 * tex(N3, x / 9, y / 40, 1.), -1.5, .5); return out * (.35 + .65 * worn)
def shut(rgb, sprite):
    """the two leaves shut, seen straight on: colour of the window C_"""
    x, y = GX[C_], GY[C_]; G_ = blur(dragon(), 1.0); h = on = np.zeros(x.shape, f32); a = sprite[:, 256:320]; full = np.zeros((192, 320, 4), f32); full[32:129, 99:163] = a; ok = (full[..., 3] > .5) & (full[..., :3].sum(-1) >= 0) & ~((full[..., 1] > full[..., 0] * 1.05)); warm = ok & (full[..., 0] > full[..., 2] * 1.5) | ok & (full[..., :3].sum(-1) < .02) & (np.mgrid[0:192, 0:320][1] != 129); warm[118:] = False; l = lum_(full[..., :3]) / .30; tone = up(blur(l * warm, 4.0) / (blur(warm.astype(f32), 4.0) + .02))[C_]; near = up(blur(l * warm, 1.0) / (blur(warm.astype(f32), 1.0) + .05))[C_]
    k = np.floor((x - 101.4) / 5.6 + .06 * np.sin(y / 17)); xb = x - 101.4 + .34 * np.sin(y / 17) - 5.6 * k; seam = np.minimum(xb, 5.6 - xb); g = tex(N3, x / 5 + k * .37, y / 130, 1.0); g1 = tex(N1, x / 8 + k * .53, y / 80, 1.0); check = np.exp(-(tex(N2, x / 7 + k * .7, y / 110, 1.0) / .05) ** 2)
    pit = tex(N4, x / 14, y / 20, 1.6); chip = sm(pit, 1.0, 1.8); hh = h * (1 - .22 * chip) - .30 * np.exp(-(seam / .22) ** 2) * (1 - .55 * on) + .035 * g - .10 * check + .02 * g1; hh = blur(hh.astype(f32), .9); gy, gx = np.gradient(hh, 1 / Q); slope = np.clip(-(gx * .62 + gy * .80), -1.6, 1.6) * -1; slope = -slope
    deep = np.clip(blur(hh, 1.0 * Q) - hh, 0, 1); L = (.10 + .56 * tone + .02 * near) * (1 + .22 * on * np.clip(h, 0, 1.2)) * (1 + .11 * g + .08 * g1 - .20 * check) * (.94 + .12 * hash1(k.astype(int), 5)) * np.clip(1 - .62 * slope, .25, 1.9) * (1 - .75 * deep) * (1 - .55 * np.exp(-(seam / .20) ** 2) * (1 - .6 * on)); worn = np.clip(-slope, 0, 1) * on; sha = np.clip(np.roll(np.roll(G_, 3, 0), 3, 1) - G_, 0, 1); L = L * (1 - .55 * sha) + G_ * (.20 + .15 * tone) * (1 + .15 * g)
    R = ((0, (.010, .004, .003)), (.18, (.105, .022, .016)), (.38, (.215, .062, .036)), (.62, (.385, .185, .090)), (.82, (.500, .285, .150)), (1, (.60, .38, .22))); o = ramp(np.clip(L, 0, 1), R).astype(f32); o = pc.kuwahara(o, 1)
    # iron shoes along the foot of the gates: forged plates with bands across, nailed, pitted and rusty
    top = np.interp(x, (104, 129.5, 145, 161), (121.4, 119.0, 118.0, 117.4)) + .14 * tex(N1, x / 22, y / 60, 1.0); foot = np.interp(x, (104, 129.5, 161), (128.8, 126.8, 126.0)); p = np.zeros(x.shape, f32) + .35; d = np.minimum(y - top, foot - y); p += .16 * sm(d, 0, .55); band = np.zeros(x.shape, f32)
    for bx in (106.4, 114, 124, 135.2, 145, 156): band = np.maximum(band, sm(np.abs(x - bx - .12 * np.sin(y * 1.3 + bx)), 1.05, .75))
    p += .62 * band
    for bx in (106.4, 114, 124, 135.2, 145, 156):
        for f in (.27, .74): yy = np.interp(bx, (104, 129.5, 161), (121.4, 119, 117.4)) * (1 - f) + f * np.interp(bx, (104, 129.5, 161), (128.8, 126.8, 126)); r = np.hypot(x - bx - .1 * np.sin(bx * 7 + f * 9), y - yy); p += .75 * np.sqrt(np.clip(1 - (r / .72) ** 2, 0, 1))
    n1, n2, n3 = tex(N1, x / 14, y / 14, 1.4), tex(N3, x / 40, y / 26, 1.2), tex(N4, x / 18, y / 18, 1.4); p = blur((p + .030 * n1 + .05 * n2 - .10 * sm(n3, .8, 1.7)).astype(f32), 1.0); gy, gx = np.gradient(p, 1 / Q); I = (.190 + .075 * band) * np.clip(1 + .75 * (gx * .6 + gy * .8), .30, 1.9) * (1 + .10 * n2 + .05 * n1) * np.interp(x, (104, 114, 140, 153, 161), (1.10, 1.10, 1.0, .72, .25)) * (1 - .4 * sm(y, foot - 1.6, foot)); col = I[..., None] * (V(1, .99, .97) + (V(1.10, .70, .46) - V(1, .99, .97)) * (.50 * sm(n3 + .5 * n2, .8, 1.8))[..., None]); m = sm(y - top, -.06, .08)[..., None]; o *= (1 - .55 * np.exp(-((y - top) / .7) ** 2) * (y < top))[..., None]; o = o * (1 - m) + col * m
    o *= (1 - sm(np.abs(x - 129.6), .62, .30))[..., None] * (1 - .35 * np.exp(-(np.abs(x - 129.6) / 1.1) ** 2))[..., None]; return np.clip(o, 0, 1).astype(f32), mask_(curve(ARCH[:10], n=2) + ARCH[10:])
def gates(rgb, web, veil, gain):
    """the moving picture: five positions of the gates with the vines painted whole in front. veil, gain: what hangs before the opening (o -> o * gain + veil)"""
    a = np.asarray(Image.open(f'{web}/assets/room15/sprites/271e.png').convert('RGBA'), f32) / 255; flat, al = shut(rgb, a); out = []; Y, X = np.mgrid[0:97 * Q, 0:64 * Q].astype(f32) / Q; h, w = al.shape
    see = 1 - gain[32 * Q:129 * Q, 99 * Q:163 * Q].mean(-1); cast = np.roll(np.roll(blur(see, 2.2), 7, 0), 6, 1); vl, gn = veil[32 * Q:129 * Q, 99 * Q:163 * Q], gain[32 * Q:129 * Q, 99 * Q:163 * Q]
    for f in range(5):
        o = np.zeros((97 * Q, 64 * Q, 4), f32)
        for hinge, inner, (t, b), shutx, (t0, b0) in ((5., LX[f], LI[f], LX[4], LI[4]), (62., RX[f], RI[f], RX[4], RI[4])):
            u = (X - hinge) / (inner - hinge); on = sm(u * abs(inner - hinge), -.05, .05) * sm((1 - u) * abs(inner - hinge), -.04, .10); u = np.clip(u, 0, 1); s = (b - t) / (b0 - t0); z = 1 + (s - 1) * u; ys = (Y - (t - t0 * s) * u) / z; xs = hinge + (shutx - hinge) * u; px, py = np.clip((xs + 99 - 100) * Q, 0, w - 1.01), np.clip((ys + 32 - 30) * Q, 0, h - 1.01); i, j = px.astype(int), py.astype(int); fx, fy = (px - i)[..., None], (py - j)[..., None]; src = np.dstack([flat, al]); v = (src[j, i] * (1 - fx) + src[j, i + 1] * fx) * (1 - fy) + (src[j + 1, i] * (1 - fx) + src[j + 1, i + 1] * fx) * fy
            shade = (.60, .74, .86, .96, 1.)[f] * (1 - (1 - (.72, .82, .90, .97, 1.)[f]) * u); m = (on * v[..., 3])[..., None]; o[..., :3] = o[..., :3] * (1 - m) + v[..., :3] * shade[..., None] * m; o[..., 3:] = np.maximum(o[..., 3:], m)
        o[..., :3] = o[..., :3] / np.maximum(o[..., 3:], 1e-3) * (1 - .55 * cast)[..., None]; o[..., :3] = o[..., :3] * gn + vl; out.append(down_(np.clip(o, 0, 1).astype(f32)))
    return np.concatenate(out, 1)
