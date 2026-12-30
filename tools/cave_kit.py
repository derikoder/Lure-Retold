"""For the caves (5, 6, 38-41): streaks of light on black, nothing else. The rule: only sharpen the lines that are there and redraw the skulls; no texture and no added detail, because the original does not say what it would be."""
from room_kit import *
from paint_rooms import checker, epx, edge
def calm(a, thr=.07, r=2, n=1):
    """take the speckle out of flat places and leave every edge where it is"""
    for _ in range(n):
        s = np.zeros_like(a); w = np.zeros(a.shape[:2] + (1,), f32); p = np.pad(a, ((r, r), (r, r), (0, 0)), 'edge')
        for i in range(2 * r + 1):
            for j in range(2 * r + 1): b = p[i:i + a.shape[0], j:j + a.shape[1]]; d = np.exp(-(np.abs(b - a).max(-1, keepdims=True) / thr) ** 2) * np.exp(-((i - r) ** 2 + (j - r) ** 2) / (r * r + .5)); s += b * d; w += d
        a = (s / w).astype(f32)
    return a
def big(a, s=.40, crisp=.7):
    """the drawing at painting size: smooth outlines, no steps"""
    a = np.asarray(checker((np.clip(a, 0, 1) * 255).astype(np.uint8)), f32); a = a / 255 if a.max() > 1.5 else a; k = 1
    while k < Q: a = epx(a); k *= 2
    a = np.dstack([blur(a[..., j].astype(f32), s * Q) for j in range(3)]); l = lum_(a); return np.clip(a * np.clip(1 + crisp * (l - blur(l, 1.5 * Q)) / (l + .04), .4, 1.7)[..., None], 0, 1).astype(f32)
def flow(A, reach=2.4, steps=9):
    """draw every stroke out along its own direction, so that no pixel steps are left in it"""
    l = lum_(A); g = blur(l, .35 * Q); gy, gx = np.gradient(g); a, b, c = (blur((z).astype(f32), .85 * Q) for z in (gx * gx, gy * gy, gx * gy)); t = .5 * np.arctan2(2 * c, a - b) + np.pi / 2; co = np.sqrt((a - b) ** 2 + 4 * c * c) / (a + b + 1e-9); ux, uy = np.cos(t).astype(f32), np.sin(t).astype(f32); yy, xx = np.where(blur(l, .6 * Q) > .004); hh, ww = l.shape; O = A[yy, xx] * 1.; Wt = np.ones((len(yy), 1), f32); k = (sm(co, .35, .8)[yy, xx])[:, None]; st = reach * Q / steps
    def at(Y, X): Y = np.clip(Y, 0, hh - 1.01); X = np.clip(X, 0, ww - 1.01); i = Y.astype(np.int32); j = X.astype(np.int32); f = (Y - i)[:, None]; g_ = (X - j)[:, None]; return (A[i, j] * (1 - f) + A[i + 1, j] * f) * (1 - g_) + (A[i, j + 1] * (1 - f) + A[i + 1, j + 1] * f) * g_
    for sg in (1, -1):
        Y, X = yy.astype(f32), xx.astype(f32); vx, vy = ux[yy, xx] * sg, uy[yy, xx] * sg
        for n in range(1, steps + 1):
            Y = Y + vy * st; X = X + vx * st; i = np.clip(Y, 0, hh - 1).astype(np.int32); j = np.clip(X, 0, ww - 1).astype(np.int32); nx, ny = ux[i, j], uy[i, j]; d = np.where(nx * vx + ny * vy < 0, -1, 1); vx, vy = nx * d, ny * d; w = np.exp(-(n / steps * 1.5) ** 2) * k; O += at(Y, X) * w; Wt += w
    o = A.copy(); o[yy, xx] = O / Wt; return o.astype(f32)
def cave(rgb, hide=None, win=None, s=.30):
    """the original's lines, drawn out smooth and sharp. hide: pixels painted otherwise; win: only this part, in game pixels"""
    x0, y0, x1, y1 = win or (0, 0, 320, 192); M = 0 if win is None else 14; X0, Y0, X1, Y1 = max(x0 - M, 0), max(y0 - M, 0), min(x1 + M, 320), min(y1 + M, 192); a = rgb.astype(f32) / 255; a = a * (~hide)[..., None] if hide is not None else a; a = a[Y0:Y1, X0:X1]
    A = flow(big(a, s, .5), 2.6); A = np.clip(A + 1.1 * (A - np.dstack([blur(A[..., j], .32 * Q) for j in range(3)])), 0, 1); l = lum_(A); A = A * sm(l, .012, .05)[..., None]; return A[(y0 - Y0) * Q:(y1 - Y0) * Q, (x0 - X0) * Q:(x1 - X0) * Q].astype(f32)
def slab(web, n, spr, frames, seed=1):
    """a door hewn from the rock, sliding or turning: its faces even, its edges clean, as the original has it"""
    a = np.asarray(Image.open(f'{web}/assets/room{n}/sprites/{spr}.png').convert('RGBA'), f32) / 255; w = a.shape[1] // frames; h = a.shape[0]; out = []; P = 6
    for f in range(frames):
        q = np.pad(a[:, f * w:(f + 1) * w], ((P, P), (P, P), (0, 0)), 'edge'); m = q[..., 3] > .5
        if not m.any(): out.append(np.zeros((h * K, w * K, 4), f32)); continue
        fat = grow(shrink(m, 2), 2) & m; mf = fat.astype(f32); c = q[..., :3] * m[..., None]; wd = m.astype(f32)
        for _ in range(3): b = np.stack([blur(c[..., j] * wd, .8) for j in range(3)] + [blur(wd, .8)], -1); c = np.where(wd[..., None] > 0, c, b[..., :3] / (b[..., 3:] + 1e-3)); wd = ((wd > 0) | (b[..., 3] > .02)).astype(f32)
        rep = lambda z: np.repeat(np.repeat(z.astype(f32), Q, 0), Q, 1); C1 = big(c, .34, .3); cb = calm(c, .10, 2, 2); C2 = np.dstack([blur(rep(cb[..., j]), 1.1 * Q) for j in range(3)]); e = blur(rep(mf), .5 * Q); e = sm(e, .45, .75)[..., None]; body = C1 * (1 - e) + C2 * e; k = 1; al = np.repeat(m.astype(f32)[..., None], 3, 2)
        while k < Q: al = epx(al); k *= 2
        al = sm(blur(al[..., 0].astype(f32), .32 * Q), .34, .62); out.append(down_(np.dstack([np.clip(body, 0, 1), al]))[P * K:-P * K, P * K:-P * K])
    return np.concatenate(out, 1)
def skull(o, sx, y, flip, R, stake, top=56.3, bot=73.6):
    """an old skull hung on its stake, three-quarters turned; sx: the stake, y: the brow"""
    d = -1 if flip else 1; X = lambda u: sx + d * (1.2 + u); c = lambda l: ramp(np.array(l), R); b = Brush(); st = V(*stake); n = 12
    for i in range(n): t0, t1 = top + (bot - top) * i / n, top + (bot - top) * (i + 1) / n + .1; l = .45 + .75 * i / n if t1 < y else .8; b.line([(sx, t0), (sx, t1)], .95, st * .45 * l); b.line([(sx - .15, t0), (sx - .15, t1)], .5, st * l)
    o[:] = b.onto(o, .7); w = 7.; ball(o, X(-.2), y - .5, w * .52, w * .42, R, .84, 3, key=(.45 * d, -.55), rough=.08); b = Brush(); b.poly([(X(-.6), y + .9), (X(2.9), y + .6), (X(2.7), y + 2.6), (X(2.1), y + 3.7), (X(.5), y + 3.7), (X(-.2), y + 2.4)], c(.56)); b.poly([(X(-2.9), y + .8), (X(-.4), y + 1.2), (X(-.5), y + 2.2), (X(-2.0), y + 1.8)], c(.28)); o[:] = b.onto(o, 2.2)
    b = Brush(); b.oval(X(.5), y + .5, .85, .8, c(.05)); b.oval(X(2.5), y + .45, .56, .74, c(.05)); b.poly([(X(1.6), y + 1.2), (X(2.05), y + 1.95), (X(1.3), y + 1.95)], c(.08)); b.line([(X(.5), y + 2.75), (X(2.5), y + 2.7)], .22, c(.12)); [b.line([(X(u), y + 2.4), (X(u), y + 3.3)], .16, c(.18)) for u in (.8, 1.2, 1.6, 2.0)]; b.line([(X(-.4), y - .5), (X(.6), y - .8), (X(1.4), y - .3)], .3, c(.92), .7); b.line([(X(-1.6), y - 1.9), (X(-.8), y - 1.2), (X(-1.0), y - .4)], .14, c(.22), .7); o[:] = b.onto(o, 1.5)
def skull_sheet(R, stake):
    """both positions of a skull that can be turned; the stake stays where it is, 5.5 px into the picture"""
    out = []
    for f in (0, 1): o = np.zeros((H, W, 3), f32); skull(o, 45.5, 66.4, f == 1, R, stake); q = o[62 * Q:72 * Q, 40 * Q:56 * Q]; out.append(down_(np.dstack([q, np.ones(q.shape[:2], f32)])))
    return np.concatenate(out, 1)
def gleam(web, n, spr, frames):
    """light lying on the ground: the original's speckle as one even patch, bright at the door and fading out"""
    a = np.asarray(Image.open(f'{web}/assets/room{n}/sprites/{spr}.png').convert('RGBA'), f32) / 255; w = a.shape[1] // frames; h = a.shape[0]; out = []; P = 6
    for f in range(frames): q = np.pad(a[:, f * w:(f + 1) * w], ((P, P), (P, P), (0, 0))); m = (q[..., 3] > .5).astype(f32); C = np.dstack([enlarge_(blur(q[..., j] * m, 1.6) / (blur(m, 1.6) + 1e-3)) for j in range(3)]); out.append(down_(np.dstack([np.clip(C, 0, 1), sm(enlarge_(blur(m, 1.0)), .10, .95)]))[P * K:-P * K, P * K:-P * K])
    return np.concatenate(out, 1)
def enlarge_(z): return blur(np.repeat(np.repeat(z.astype(f32), Q, 0), Q, 1), .5 * Q)
