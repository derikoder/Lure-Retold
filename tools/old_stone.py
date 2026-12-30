"""Old walling for the alleys: the original's own blocks, but none cut true: worn corners, sides that wander, a cracked one here and there, bedded in brown earthy mortar."""
from yard_kit import *
EARTHY = (.172, .122, .076)
def old_wall(o, polys, light, R, gap=.2, seed=1, wob=.2, round_=1.5, relief=1.0, rough=1.0, own=.22, dirs=None, bed=.1, gain=1.0, uneven=1.0):
    r = np.random.default_rng(seed * 31 + 7); out, sl = [], []; d_ = None if dirs is None else np.ravel(dirs); b = Brush(); li = up(blur(light.astype(f32), 1.0)); mid = [np.mean(p, 0) for p in polys]
    for k, p in enumerate(polys):                                                        # the bed the stones sit in, grown a little so that no gap stays black
        q = np.array(p, f32); m = q.mean(0); b.poly([tuple(m + (z - m) * (1 + .5 / max(np.hypot(*(z - m)), 1))) for z in q], V(1, 1, 1))
    a = blur(np.asarray(b.im, f32)[..., 3] / 255, 1.2); g1, g2, g3 = tex(N1, GX / 22, GY / 20, 1.), tex(N2, GX / 9, GY / 8, 1.), tex(N3, GX / 4.5, GY / 4, 1.); chip = sm(tex(N4, GX / 5, GY / 4.4, 1.), 1.5, 2.); e = V(*EARTHY) * ((.10 + 1.75 * np.clip(li, 0, .7)) * (1 + .18 * g1 + .18 * g2 + .14 * g3))[..., None]; e = e * (1 - .7 * chip[..., None]) + V(.22, .205, .18) * (.2 + 1.2 * li)[..., None] * .7 * chip[..., None]; o[:] = o * (1 - a[..., None]) + np.clip(e, 0, 1) * a[..., None]
    for k, p in enumerate(polys):
        q = np.array(p, f32); n = len(q); m = q.mean(0); s = min(np.ptp(q[:, 0]), np.ptp(q[:, 1])); j = uneven * min(s * .13, .95); z = []
        for i in range(n):
            u, v = q[i], q[(i + 1) % n]; c = (m - u) / (np.hypot(*(m - u)) + 1e-3); w = u + c * r.uniform(.05, 1.0) * j * 1.25 + r.normal(0, .22, 2) * j; z.append(w); l = np.hypot(*(v - u))
            if l > 4: t = r.uniform(.3, .7); h = u + (v - u) * t; c = (m - h) / (np.hypot(*(m - h)) + 1e-3); z.append(h + c * r.uniform(-.22, .34) * j)
        z = np.array(z); wide = np.ptp(q[:, 0]) > 13 and n == 4 and r.random() < .16
        if wide:                                                                         # split by frost
            t = r.uniform(.35, .65); A, B = q[0] + (q[1] - q[0]) * t, q[3] + (q[2] - q[3]) * (t + r.uniform(-.12, .12)); g = V(.22, 0); parts_ = [np.array([z[0], A - g, B - g, q[3] + (m - q[3]) * .06]), np.array([A + g, q[1] + (m - q[1]) * .06, q[2] + (m - q[2]) * .07, B + g])]
        else: parts_ = [z]
        for y in parts_: out.append([tuple(i) for i in y]); sl.append(0. if d_ is None else float(d_[k % len(d_)]))
    tone = np.random.default_rng(seed + 5)
    for k, (p, s) in enumerate(zip(out, sl)): stone_(o, p, light, R, gap * .7, seed * 211 + k, max(round_, 1.9), relief, own, s, gain * tone.uniform(.80, 1.14), tone.normal(0, 1))
def stone_(o, p, light, R, gap, seed, round_, relief, own, sl, gain, hue):
    """one worn block, laid on what is already there"""
    p = np.array(p, f32); m = p.mean(0)
    if p[:, 0].max() < .5 or p[:, 0].min() > 319.5 or p[:, 1].max() < .5 or p[:, 1].min() > 191.5: return
    c, x, y = win(p[:, 0].min() - 1, p[:, 1].min() - 1, p[:, 0].max() + 1, p[:, 1].max() + 1)
    if min(x.shape) < 4: return
    i = float(hash1(np.array(seed), 70)) * 40; wx, wy = x + .30 * tex(N1, x / 30 + i, y / 30, 1.) + .10 * tex(N3, x / 11, y / 11 + i, 1.), y + .28 * tex(N2, x / 30, y / 30 + i, 1.) + .10 * tex(N1, x / 11 + i, y / 11, 1.); D = edges(p, wx, wy); s_ = min(np.ptp(p[:, 0]), np.ptp(p[:, 1])); k = 1.5 if s_ > 5 else 2.4; d = -np.log(sum(np.exp(-np.clip(q, -6, 30) * k) for q in D)) / k - gap * .5; rd = min(round_, s_ * .32)
    g1, g2, g3 = tex(N1, x / 22 + i, y / 22, 1.3), tex(N3, (x + sl * y * .3) / 26, (y - sl * x) / 11 + i, 1.2), tex(N2, x / 9 + i, y / 9, 1.); pit = sm(tex(N4, x / 18 + i, y / 18, 1.2), 1.0, 1.8); flake = sm(tex(N2, x / 24 + i, y / 24, 1.0), .5, 1.3) * np.exp(-np.maximum(d, 0) / 1.2); crack = np.exp(-(tex(N1, x / 30 + i, y / 30, .6) / .018) ** 2) * (hash1(np.array(seed), 71) > .72)
    e = np.clip(d / rd, 0, 1); h = rd * np.sqrt(np.clip(1 - (1 - e) ** 2, 0, 1)) * .85 + .20 * g1 + .10 * g2 + .05 * g3 - .32 * pit - .55 * flake - .30 * crack; h = blur(h.astype(f32), 1.3); gy, gx = np.gradient(h, 1. / Q); gx, gy = gx * relief, gy * relief; n = 1 / np.sqrt(1 + gx * gx + gy * gy); sh = .30 + .70 * np.clip((-gx * KEY[0] - gy * KEY[1] + KEY[2]) * n / KEY[2], 0, 2.)
    li = light[np.clip((y - .01).astype(int), 0, 191), np.clip((x - .01).astype(int), 0, 319)]; ins = d > .5; t = float(li[ins].mean()) if ins.any() else float(li.mean()); L = t * 1.10 * gain * sh * (.60 + .46 * e) * (1 + .07 * g1 + .06 * g2 + .05 * g3 - .16 * pit); col = pc.kuwahara(ramp(np.clip(L, 0, 1), R).astype(f32), 1) * (V(1.015, 1, .97) + hue * V(.018, .002, -.022)); lay(o, c, np.clip(col, 0, 1).astype(f32), sm(d, -.10, .20))
