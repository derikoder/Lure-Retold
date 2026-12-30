"""The spring in the castle wall (room 13): a round basin, a niche and a carved head with the water running from its mouth."""
from yard_kit import *
CX, RX, SAG = 90.8, 15.6, 3.0                                    # the basin: middle, half width, and how far its courses hang down in the middle
COURSE = (128.6, 136.4, 144.2, 152.0)                            # its courses, at the middle
JOINT = ((74, 81.2, 90.2, 99.2, 108), (74, 78.4, 86.6, 97.4, 104.2, 108), (74, 82.6, 93.2, 102.4, 108))
TONE = ((75, .20), (78, .25), (82, .34), (88, .47), (94, .57), (98, .61), (102, .55), (106.4, .34))     # its light from side to side, read from the original
BOX = (85, 118, 101, 128)                                        # where the game animates the water
def toned(L, R):
    """the original's stone at the lightness L: olive in the shade, greyish pink in the light"""
    L = np.clip(L, 0, 1); c = np.stack([np.interp(L, [.14, .24, .36], q) for q in ((1.17, 1.16, 1.12), (1.0, .985, .975), (.52, .66, .87))], -1); return (c * (L / lum_(c))[..., None]).astype(f32)
YAW = .50                                                        # the wall is turned this far (radians): it looks to the right of us
def niche(o, R):
    """the wall looks to the right, so we see the back of the niche moved to the left and the inner side of its right edge"""
    c, x, y = win(72, 100, 110, 130); w1, w2 = .22 * tex(N1, x / 22, y / 22, 1.1), .18 * tex(N2, x / 22, y / 22, 1.3); g = tex(N3, x / 22, y / 22, 1.2) + .7 * tex(N1, x / 22, y / 22, 3)
    arch = lambda cx, cy, a, b: (1 - np.where(y < cy, np.hypot((x - cx) / a, (y - cy) / b), np.abs(x - cx) / a)) * a
    d, back = arch(CX, 119, 15.3, 15.6) + w1, arch(CX - 5, 117.6, 15.3, 15.2) + w2; side = (x - CX) / 15.3
    B = np.interp(side, [-1, -.4, .2, .65], [.25, .225, .185, .15]) * (1 - .18 * sm(y, 112, 104)) * (1 + .055 * g) * (1 - .30 * np.exp(-np.maximum(back, 0) / 1.1) * (side > -.4)); J = np.interp(d, [0, 1.2, 4.8], [.155, .125, .085]) * (1 + .07 * g)
    L = mix(J, B, sm(back, -.18, .18)); L = L * (1 - .30 * np.exp(-np.maximum(d, 0) / .5) * (side < .2)); lay(o, c, pc.kuwahara(toned(L, R).astype(f32), 2), sm(d, -.12, .22)); rim = np.exp(-((d + .30) / .35) ** 2) * sm(side, .1, .6) * (y < 126); o[c] = o[c] * (1 + .28 * rim)[..., None]
def basin(o, R, mort):
    under(o, [(71.5, 131), (78, 128), (78, 151), (70.5, 151)], .50, 1.3); under(o, [(104, 131), (107.4, 130), (108, 150), (104, 151)], .40, .8); under(o, [(74, 149.4), (108, 149.4), (106, 153.0), (91, 154.0), (76, 153.0)], .60, .7)
    P = [[(a, f), (b, f), (b, g), (a, g)] for f, g, js in zip(COURSE, COURSE[1:], JOINT) for a, b in zip(js, js[1:])]; T = np.zeros_like(o); carved(T, P, np.full((192, 320), .34, f32), R, seed=7, gap=.32, round_=2.2, wob=.2, rough=.62, own=.16, bed=.1, mortar=mort, relief=.85)
    c, x, y = win(74, 120, 108, 154); u = (x - CX) / RX; k = SAG * (1 - np.sqrt(np.clip(1 - u * u, 0, 1))); l = lum_(T); r = np.clip((y + k) * Q - .5, 0, H - 2); i = r.astype(int); f = r - i; j = np.clip((x * Q).astype(int), 0, W - 1); L = (l[i, j] * (1 - f) + l[i + 1, j] * f) / .34
    L = L * np.interp(x, *zip(*TONE)) * (1 - .22 * sm(y + k, 141, 152)); ins = sm((1 - np.abs(u)) * RX, -.05, .25) * sm(y + k, COURSE[0] - .1, COURSE[0] + .15) * sm(COURSE[3] - y - k, -.1, .25); lay(o, c, toned(L, R), ins)
    # the round top edge, and the hollow inside it
    cy = COURSE[0] - SAG; e = lambda a, b, y0: (1 - np.hypot((x - CX) / a, (y - y0) / b)) * b; g = tex(N3, x / 22, y / 22, 1.4); q = np.arctan2((y - cy) / SAG, u); L = np.interp(x, *zip(*TONE)) * .80 * (1 + .06 * g) * (1 - .45 * sum(np.exp(-((q - a) / .02) ** 2) for a in (.45, 1.02, 1.6, 2.2, 2.7, -.5, -2.6)))
    lay(o, c, toned(L, R), sm(e(RX, SAG, cy), -.05, .15)); lay(o, c, toned(.075 + 0 * x, R), sm(e(13.0, 2.05, cy - .05), -.05, .15))
def head(o, R):
    """horns, ears, scowling brow, broad nose and an open mouth, carved in the round and turned with the wall: a small model, looked at from YAW"""
    m0 = 86.0; K2 = (-.34, -.62, .70); cs, sn = np.cos(YAW), np.sin(YAW); gx_, gy_ = np.arange(-14, 14, 1 / Q, dtype=f32), np.arange(104, 128, 1 / Q, dtype=f32); u, y = np.meshgrid(gx_, gy_); X = np.abs(u); dm = lambda x0, y0, a, b, z: z * np.exp(-((X - x0) / a) ** 2 - ((y - y0) / b) ** 2)
    def tube(pts, r0, r1, z0, z1):
        best, zc = np.full(u.shape, -9., f32), np.zeros(u.shape, f32)
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            a, b = V(*a), V(*b); v = b - a; t = np.clip(((X - a[0]) * v[0] + (y - a[1]) * v[1]) / (v @ v), 0, 1); k = (i + t) / (len(pts) - 1); w = r0 + (r1 - r0) * k; q = w - np.hypot(X - a[0] - t * v[0], y - a[1] - t * v[1]); zc = np.where(q > best, z0 + (z1 - z0) * k, zc); best = np.maximum(best, q)
        return best, zc
    g1, g3 = tex(N1, u / 22 + 4, y / 22, 1.5), tex(N3, u / 22, y / 22 + 2, 1.0); grit = .24 * g1 + .13 * g3 - .55 * sm(tex(N4, u / 22, y / 22, 1.6), .8, 1.6)
    sk = (u / 7.4) ** 2 + np.where(y < 117.5, (y - 117.5) / 6.6, (y - 117.5) / 7.5) ** 2; brow = tube([(.5, 116.0), (2.6, 114.8), (5.2, 113.9), (6.4, 114.6)], .95, .55, 0, 0)[0]; eye = np.hypot((X - 3.2) / 1.55, (y - 116.9 + .16 * (X - 3.2)) / .95); mo = np.hypot(u / 3.9, (y - 122.2) / 1.75)
    hs = 6.6 * np.sqrt(np.clip(1 - sk, 0, 1)) + 1.5 * sm(brow, -.5, .8) + dm(0, 118.6, 1.5, 1.5, 2.0) + dm(1.5, 119.4, .8, .7, .7) + dm(4.6, 119.4, 1.6, 1.3, 1.1) + dm(0, 113.0, .5, 1.6, -.5) + dm(0, 121.4, 4.2, 2.4, 1.5) - 1.6 * sm(eye, 1.25, .6) + .6 * sm(eye, .55, .1) + .9 * np.exp(-((mo - 1.18) / .20) ** 2) - 3.4 * sm(mo, 1.05, .75) + grit
    hs = np.where(sk < 1, hs, -9); dark = (1 - .55 * sm(eye, 1.2, .7) * (1 - .6 * sm(eye, .5, .2))) * (1 - .88 * sm(mo, 1.02, .80)); parts = [(np.full(u.shape, -1., f32), hs, dark)]
    for pts, r0, r1, z0, z1, fl in (([(3.2, 113.4), (5.4, 111.6), (6.9, 109.8), (6.9, 107.8)], 1.7, .35, 4.6, 3.4, 1.), ([(6.0, 118.8), (8.6, 118.2), (11.2, 116.2)], 2.0, .3, 2.2, 1.2, .55)):
        q, zc = tube(pts, r0, r1, z0, z1); t = fl * np.sqrt(np.clip(q * (2 * r0 - q), 0, 9)); cup = tube([(7.0, 118.6), (9.8, 117.3)], .8, .25, 0, 0)[0] if fl < 1 else q * 0 - 9; parts.append((np.where(q > 0, zc - t - .2, 99), np.where(q > 0, zc + t - .7 * sm(cup, 0, .5) + .6 * grit, -9), 1 - .35 * sm(cup, 0, .5)))
    c, ox, oy = win(70, 104, 106, 128); k_ = .72; sx, sy = (ox - 88.9) / k_ + 88.4, (oy - 123.1) / k_ + 123.5; row = np.clip(((sy - 104) * Q).astype(int), 0, len(gy_) - 1); Z, sh, dk = np.full(sx.shape, -9., f32), np.zeros(sx.shape, f32), np.ones(sx.shape, f32)
    for lo, hi, a in parts:
        s = blur(np.maximum(hi, -1).astype(f32), 1.3); gy, gx = np.gradient(s, 1. / Q); n = 1 / np.sqrt(1 + gx * gx + gy * gy); nx, ny, nz = -gx * n, -gy * n, n; nx, nz = nx * cs + nz * sn, nz * cs - nx * sn; l = np.clip((nx * K2[0] + ny * K2[1] + nz * K2[2]) / K2[2], 0, 1.5); done = np.zeros(sx.shape, bool)
        for z in np.arange(12, 0, -.08):
            col = np.clip((((sx - m0 - z * sn) / cs + 14) * Q).astype(int), 0, len(gx_) - 1); hit = ~done & (hi[row, col] >= z) & (lo[row, col] <= z)
            if hit.any(): new = hit & (z > Z); r_, c_ = row[new], col[new]; Z[new] = z; sh[new] = l[r_, c_]; dk[new] = a[r_, c_]; done |= hit
    solid = (Z > 0).astype(f32); mask = sm(blur(solid, 1.2), .30, .70); k = blur(solid, .8) + 1e-3; L = blur(sh * solid, .8) / k; dk = blur(dk * solid, .8) / k
    L = .33 * (.26 + .74 * L) * np.interp(sx, [78, 84, 90, 95, 100], [1.0, 1.08, 1.02, .88, .78]) * dk * (1 + .075 * tex(N1, ox / 22 + 7, oy / 22, 1.6) + .065 * tex(N3, ox / 22, oy / 22 + 3, 1.2) - .20 * sm(tex(N4, ox / 22 + 2, oy / 22, 1.5), .9, 1.6)); s = np.roll(blur(solid, .9 * Q), (int(1.0 * Q), int(1.5 * Q)), (0, 1)); o[c] = o[c] * (1 - .55 * s * (oy < 123.4))[..., None]; lay(o, c, pc.kuwahara(toned(L, R).astype(f32), 1), mask)
def water(o, k=0., only=False):
    """the stream from the mouth into the basin; k: 0..1 round the loop. Returns where the water is"""
    c, x, y = win(76, 119, 106, 130); cy = COURSE[0] - SAG - .05; p = 2 * np.pi * k; m = 90.6; e = (1 - np.hypot((x - CX) / 12.7, (y - cy) / 1.95)) * 1.95; pool = sm(e, 0., .2); r = np.hypot((x - m) / 3.2, (y - 126.0) / .9)
    rip = np.sin(r * 5.2 - 2 * p + .5 * tex(N1, x / 40, y / 12, 1.)) * np.exp(-r / 2.3); z = np.sin(x * 1.1 + 2.6 * np.sin(y * 2.2) + p) * .5 + np.sin(x * .53 - y * 3.1 - p) * .5; L = .20 + .17 * rip + .055 * z + .10 * np.exp(-r * r); far = np.interp(np.abs(x - CX), [0, 8, 12.7], [1, .85, .6]); a = pool
    w = 1.45 - .35 * sm(y, 122.4, 124.2) + .5 * sm(y, 125.4, 126.4); mx = 90.6 - 1.5 * np.clip((126 - y) / 3.6, 0, 1) ** 2; s = np.abs(x - mx) / w; fall = sm(s, 1.05, .8) * sm(y, 122.3, 122.9) * sm(126.5 - y, -.1, .6); u = (x - mx) / w; F = .33 + .085 * np.sin(u * 7 + .8 * np.sin(y * 1.3 - 2 * p)) + .07 * np.sin(y * 3.4 - 3 * p + 2.2 * u) - .10 * s * s; F = F * sm(y, 122.1, 124.2) * .75 + F * .25
    L = L * far * (1 - fall) + F * fall; a = np.maximum(a, fall); col = np.clip(L, 0, 1)[..., None] * V(.94, 1.03, 1.02); lay(o, c, col, a); full = np.zeros((H, W), f32); full[c] = a; return full
def frames(o, n=20):
    """the game's animation: only the water, everything round it left open"""
    x0, y0, x1, y1 = BOX; c = (slice(y0 * Q, y1 * Q), slice(x0 * Q, x1 * Q)); out = []; q = Q // 4; sh = lambda z: z.reshape((y1 - y0) * 4, q, (x1 - x0) * 4, q, -1).mean((1, 3))
    base = o[116 * Q:132 * Q].copy()
    for i in range(n): t = o; t[116 * Q:132 * Q] = base; a = water(t, i / n)[c]; al = sh(sm(a, .02, .10)); out.append(np.dstack([sh(t[c]), al]))
    o[116 * Q:132 * Q] = base; return np.concatenate(out, 1).astype(f32)
def perched(o, R):
    """the gargoyle on the ledge: wings raised in a V, long face, body crouched between its forelegs, claws over the edge; every part where the original has it"""
    m = 245.8; c, x, y = win(230, 17, 262, 42); u = x - m; g1, g3, pit = tex(N1, x / 22 + 9, y / 22, 1.6), tex(N3, x / 22, y / 22 + 5, 1.2), sm(tex(N4, x / 22 + 6, y / 22, 1.5), .9, 1.6)
    def line(pts, w0, w1):
        best, at = np.full(x.shape, -9., f32), np.zeros(x.shape, f32)
        for i, (a, b) in enumerate(zip(pts, pts[1:])): a, b = V(*a), V(*b); v = b - a; t = np.clip(((x - a[0]) * v[0] + (y - a[1]) * v[1]) / (v @ v), 0, 1); k = (i + t) / (len(pts) - 1); q = w0 + (w1 - w0) * k - np.hypot(x - a[0] - t * v[0], y - a[1] - t * v[1]); at = np.where(q > best, k, at); best = np.maximum(best, q)
        return best, at
    rod = lambda q, w: np.sqrt(np.clip(np.clip(q, 0, w) * (2 * w - np.clip(q, 0, w)), 0, 99))
    def put(d, h, lum, dark=1., drop=1.):
        hh = blur((h + .15 * g1 + .08 * g3 - .34 * pit).astype(f32), 1.2); gy, gx = np.gradient(hh, 1. / Q); n = 1 / np.sqrt(1 + gx * gx + gy * gy); sh = np.clip((-gx * KEY[0] - gy * KEY[1] + KEY[2]) * n / KEY[2], 0, 1.7); a = sm(d, -.10, .16); s = np.roll(blur(a, .7 * Q), (int(.8 * Q * drop), int(.9 * Q * drop)), (0, 1)); o[c] = o[c] * (1 - .52 * s * (y < 39.8))[..., None]
        L = lum * (.34 + .66 * sh) * dark * (1 + .07 * g1 + .06 * g3 - .18 * pit) * (1 - .30 * np.exp(-np.maximum(d, 0) / .35)) * np.interp(x, [235, 241, 250, 257], [.88, 1, 1.02, .96]); lay(o, c, pc.kuwahara(toned(L, R).astype(f32), 1), a)
    for P, bones in (([(243.4, 28.6), (240.8, 24.6), (238.4, 23.6), (235.2, 26.6), (235.9, 30.4), (238.0, 32.6), (239.2, 35.6), (242.4, 38.6), (244.6, 36)], [[(242.8, 28.4), (240.4, 25.0), (238.4, 24.2), (235.6, 27.0)], [(235.9, 27.2), (239.0, 32.2), (242.6, 37.6)], [(238.9, 25.2), (241.2, 30.6), (243.0, 36.0)]]), ([(248.2, 28.6), (250.4, 25.2), (253.0, 23.9), (256.4, 26.2), (255.6, 30.0), (253.6, 32.2), (252.6, 35.4), (249.8, 38.6), (247.2, 36)], [[(248.8, 28.4), (250.8, 25.6), (253.0, 24.5), (256.0, 26.6)], [(255.8, 26.8), (252.9, 32.0), (249.6, 37.6)], [(252.5, 25.6), (250.4, 30.6), (248.8, 36.0)]])):
        b = Brush(); b.poly(P, V(1, 1, 1)); a = np.asarray(b.im.filter(ImageFilter.GaussianBlur(Q * .16)), f32)[c][..., 3] / 255; d = (a - .5) * 1.2; in_ = blur(a, .8 * Q); h = .9 * in_
        for k, q in enumerate(bones): z = line(q, .95 - .2 * k, .55)[0]; d = np.maximum(d, z); h = np.maximum(h, .7 * in_ + 1.15 * rod(z, .95))
        put(d, h, .31, .66 + .34 * sm(np.maximum.reduce([line(q, .95, .6)[0] for q in bones]), -.9, .3))
    el = lambda cx, cy, a, b: 1 - np.hypot((x - cx) / a, (y - cy) / b)
    d = el(m + .1, 34.6, 3.1, 4.6); put(d * 3.1, 3.0 * np.sqrt(np.clip(1 - (1 - d) ** 2, 0, 1)) - .35 * np.exp(-((u - .1) / .3) ** 2), .25)                              # body
    for sx in (-1, 1): d = el(m + sx * 3.4, 36.9, 1.9, 2.3); put(d * 1.9, 1.9 * np.sqrt(np.clip(1 - (1 - d) ** 2, 0, 1)), .30)                                          # bent hind legs
    for pts in ([(243.7, 32.4), (243.9, 35.2), (243.4, 38.3)], [(247.7, 32.4), (247.6, 35.2), (248.2, 38.3)]): q, t = line(pts, 1.15, .75); put(q, 1.5 * rod(q, 1.1), .345)      # forelegs
    for fx in (241.9, 243.4, 248.2, 249.8):
        q = np.maximum.reduce([line([(fx + e * .35, 38.2), (fx + e, 39.7)], .5, .22)[0] for e in (-.85, 0, .85)]); put(q, 1.3 * rod(q, .5), .35, drop=.5)                          # claws
    for sx in (-1, 1): q = line([(m + sx * 2.2, 24.2), (m + sx * 3.7, 23.4), (m + sx * 4.3, 22.2)], .95, .40)[0]; put(q, 1.3 * rod(q, .9), .31)                                   # horns
    X = np.abs(u); dm = lambda x0, y0, a, b, z: z * np.exp(-((X - x0) / a) ** 2 - ((y - y0) / b) ** 2); w = np.interp(y, [21.8, 24.5, 26.8, 29.2, 31.0, 32.4], [3.1, 3.45, 3.45, 3.15, 2.75, 2.2]); d = (1 - np.sqrt((u / w) ** 2 + np.where(y < 26, (y - 26) / 4.4, (y - 26) / 6.4) ** 2)) * 2.8
    eye = np.hypot((X - 1.55) / .85, (y - 26.35 + .30 * (X - 1.5)) / .40); brow = line([(m - 3.0, 24.7), (m, 26.0), (m + 3.0, 24.7)], .6, .6)[0]; mo = np.hypot(u / 1.75, (y - 30.9 - .10 * u * u) / .30)
    h = 3.4 * np.sqrt(np.clip(1 - (1 - d / 2.8) ** 2, 0, 1)) + 1.1 * sm(brow, -.4, .6) - .7 * sm(eye, 1.3, .5) + dm(0, 28.4, 1.0, 1.5, 1.3) + dm(2.1, 28.7, 1.0, 1.1, .8) + dm(0, 32.0, 1.3, .6, .6) - dm(.6, 29.5, .28, .3, .5) - 1.0 * sm(mo, 1.2, .7); put(d, h, .36, (1 - .46 * sm(eye, 1.2, .5)) * (1 - .46 * sm(mo, 1.15, .6)) * (1 - .4 * np.exp(-((X - .5) / .3) ** 2 - ((y - 29.6) / .3) ** 2)))
def corner(o, left, right, x0, paint):
    """an outer corner: the stones of each face run up to the edge x0 and meet there without a joint. left, right: their outlines, drawn past the edge; paint: how a list of stones is laid"""
    A, B = o.copy(), o.copy(); paint(A, left); paint(B, right); e = GX - x0 + .30 * tex(N1, GX / 22, GY / 22, 1.0) + .14 * tex(N3, GX / 22, GY / 22, 1.0); k = sm(e, -.10, .10)[..., None]; return (A * (1 - k) + B * k).astype(f32)
def arris(o, x0, y0, y1):
    """the light on that corner: the left face turned away, the edge worn here and there"""
    c, x, y = win(x0 - 20, y0, x0 + 12, y1); e = x - x0 + .30 * tex(N1, x / 22, y / 22, 1.0) + .14 * tex(N3, x / 22, y / 22, 1.0); w = sm(tex(N2, x / 60, y / 22, .9), -.6, .8); k = np.where(e < 0, .82 + .16 * sm(-e, 0, 9), 1.) + .22 * w * np.exp(-((e - .30) / .32) ** 2); o[c] = o[c] * k[..., None]
