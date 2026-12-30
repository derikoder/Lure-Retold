"""Shared by paint_kitchen.py, paint_passage.py and paint_hall.py (rooms 43-46): masonry on any surface, single dressed stones, cloth, small metal things, glow frames cut from the finished picture."""
import sys
from paint_stage import *
from paint_sewer import Yard, finish_plain, calm
from paint_cellar import RED, TAN, IRON, ramp, win, lay, under, timber
from paint_gate import OAK, OCHRE, beam, lum_
class Hall(Yard): light = Stage.light
KEEP = sys.argv[sys.argv.index('--keep') + 1] if '--keep' in sys.argv else None
STEEL = ((0, (.020, .020, .026)), (.30, (.150, .150, .185)), (.62, (.350, .350, .400)), (1, (.720, .720, .730)))

def stones2d(o, c, u, v, C, lum, R, a=None, key=(-.7, -.7), joint=.10):
    """coursed masonry on any surface: u, v (metres, v up) for the pixels `c`; the same cushions, tones and joints as the stage's walls"""
    d, i, lu, lv = C(u, v); p = lu - .24 * (hash1(i, 71) - .5); q = lv - .13 - .18 * (hash1(i, 72) - .5); e = np.clip(1 - (p / .60) ** 2 - (q / .66) ** 2, 0, 1); face = (.36 + .86 * e ** .75 + .22 * lv) * (.70 + .60 * hash1(i, 73))
    h = blur((.055 * (1 - np.exp(-np.maximum(d, 0) / .035)) + .016 * tex(N1, u + i * .37, v, 1.5) + .007 * tex(N3, u, v + i * .11, 3.0)).astype(f32), 1.4); gy, gx = np.gradient(h); S = np.clip(1 + 55 * (-gx * key[0] - gy * key[1]) * -1, .45, 1.6); g1, g3 = tex(N1, u, v, 2.3), tex(N3, u, v, 1.1)
    L = .62 * lum * face * S * (1 + .11 * g1 + .09 * g3); L = mix(joint * (1 + .35 * g3) * np.clip(lum, .3, 1.2), L, sm(d, -.006, .030)); lay(o, c, ramp(L, R), np.ones(L.shape, f32) if a is None else a)
def inside(c, pts, soft=.3):
    """how far the pixels `c` lie inside the polygon, 0..1"""
    b = Brush(); b.poly(pts, V(1, 1, 1)); return np.asarray(b.im.filter(ImageFilter.GaussianBlur(Q * soft)) if soft else b.im, f32)[..., 3][c] / 255
def blocks(o, quads, lum, seed, R, gap=.40, wob=.40, bed=None):
    """single dressed stones, each a convex outline in screen points; `lum` a number or one for each"""
    if bed is not None:
        for p in quads: b = Brush(); m = np.mean(p, 0); b.poly([tuple(m + (np.array(q) - m) * 1.10) for q in p], ramp(np.array(bed), R)); o[:] = b.onto(o, 2)
    for k, p in enumerate(quads):
        p = np.array(p, f32); m = p.mean(0)
        if p[:, 0].max() < .5 or p[:, 0].min() > 319.5: continue
        c, x, y = win(p[:, 0].min() - 1.5, p[:, 1].min() - 1.5, p[:, 0].max() + 1.5, p[:, 1].max() + 1.5); wx, wy = x + wob * tex(N1, x / 22 + k + seed, y / 22, .8), y + wob * tex(N2, x / 22 + k + seed, y / 22, .8); d = np.full(x.shape, 9., f32); l = lum[k] if hasattr(lum, '__len__') else lum
        for a, b in zip(p, np.roll(p, -1, 0)): v = b - a; n = V(-v[1], v[0]) / (np.hypot(*v) + 1e-6); n = n if n @ (m - a) > 0 else -n; d = np.minimum(d, (wx - a[0]) * n[0] + (wy - a[1]) * n[1])
        d -= gap; e = np.clip(d / (min(np.ptp(p[:, 0]), np.ptp(p[:, 1])) * .42), 0, 1); g1, g3 = tex(N1, x / 22 + k, y / 22, 1.2), tex(N3, x / 22, y / 22 + k, 1.0); L = (.24 + .36 * e ** .7 - .07 * (y - m[1]) / np.ptp(p[:, 1]) - .05 * (x - m[0]) / np.ptp(p[:, 0])) * (.80 + .4 * hash1(np.array(k + seed * 31), 77)) * (1 + .15 * g1 + .13 * g3) * l; lay(o, c, pc.kuwahara(ramp(L, R).astype(f32), 2), sm(d, -.12, .28))
def rod(b, pts, w, R=STEEL, lum=1.0, off=(-.22, -.22)):
    """a drawn bar: dark edge, body, light along the lit side"""
    c = lambda L: ramp(np.array(L * lum), R); b.line(pts, w + .5, c(.10)); b.line(pts, w, c(.46)); b.line([(x + off[0] * w, y + off[1] * w) for x, y in pts], w * .34, c(.92))
def ball(o, x0, y0, rx, ry, R, lum=1.0, seed=0, key=(-.45, -.55), rough=.12):
    """a rounded solid"""
    c, x, y = win(x0 - rx - 1, y0 - ry - 1, x0 + rx + 1, y0 + ry + 1); u, v = (x - x0) / rx, (y - y0) / ry; r2 = u * u + v * v; z = np.sqrt(np.clip(1 - r2, 0, 1)); L = np.clip(.18 + .72 * np.maximum(u * key[0] + v * key[1] + z * .70, 0), 0, 1) * (1 + rough * tex(N3, x / 22 + seed, y / 22, 1.0) + rough * tex(N1, x / 22 + seed, y / 22, .7)); lay(o, c, ramp(L * lum, R), sm(1 - np.sqrt(r2), 0, .10))
def hanging(o, x0, x1, top, bot, folds, seed, lum=1.0, dark=0, fringe=2.6, P=15.5, amp=5.0, nz=3.2, ph=0.):
    """a woven hanging: red wool in hanging folds, zigzag bands of silver and gold thread, a fringe. top, bot: height at a given x"""
    c, x, y = win(x0 - 2, min(top(x0), top(x1)) - 2, x1 + 2, max(bot(x0), bot(x1)) + fringe + 2); xx = x + .35 * tex(N1, y / 60 + seed, 0 * y, 1.0) * sm(y, 40, 100); u = (xx - x0) / (x1 - x0); f = u * folds + .22 * np.sin(u * 9 + seed) + .10 * tex(N2, u * 2 + seed, y / 160, 1.0); fr = f - np.floor(f); k = np.floor(f).astype(int)
    fold = .16 + .84 * np.maximum(np.sin(np.pi * np.clip(fr * 1.04, 0, 1)), 0) ** .8 * (.80 + .4 * hash1(k + seed * 7, 91)) + .20 * np.exp(-((fr - .36) / .10) ** 2); T, B = top(x) + .4 * np.abs(np.sin(np.pi * fr)), bot(x) + .7 * np.sin(np.pi * fr); side = 1 - dark * (u if dark > 0 else u - 1) if dark else 1
    weave = 1 + .055 * np.sin(y * 9) + .05 * np.sin(x * 9) + .10 * tex(N3, x / 22, y / 22, .8) + .07 * tex(N2, x / 22, y / 60, 1.0); L = np.clip(.60 * fold * side * lum * weave, 0, 1); col = ramp(L, ((0, (.03, .0, .0)), (.25, (.200, .004, .003)), (.55, (.430, .030, .016)), (.80, (.620, .115, .070)), (1, (.780, .240, .150))))
    z = np.abs(((u * nz + ph) % 1) * 2 - 1); w = (y - top(x) + z * amp * 2 + .9 * (fr - .5)) % P; on = np.exp(-((w - 3.5) / .95) ** 4) * sm(tex(N1, u * 5 + seed, y / 30, 1.2), -1.0, -.2); thr = .5 + .5 * np.sin((x * 1.0 + y * .7) * 6); L2 = np.clip(fold * side * lum * (.62 + .22 * thr) * weave, 0, 1); pal = mix(ramp(L2, ((0, (.05, .02, .01)), (.5, (.40, .37, .32)), (1, (.78, .74, .66)))), ramp(L2, ((0, (.05, .02, 0)), (.5, (.42, .27, .07)), (1, (.78, .58, .26)))), sm(w - 3.5, .1, .6)[..., None]); col = mix(col, pal, (on * .85)[..., None])
    ins = sm(xx - x0, -.1, .2) * sm(x1 - xx, -.1, .2) * sm(y - T, -.1, .2); lay(o, c, col, ins * sm(B - y, -.1, .2)); tas = np.abs(((x * .72) % 1) - .5) * 2; lay(o, c, ramp(np.clip((.75 - .5 * tas) * fold * side * lum, 0, 1), ((0, (.06, .02, 0)), (.5, (.42, .26, .08)), (1, (.86, .68, .46)))), ins * sm(y - B, -.1, .1) * sm(B + fringe * (1 + .25 * hash1((x * .72).astype(int), 92)) - y, 0, .3) * sm(.80 - tas, 0, .25))
def masonry_room(s, R, FL, wall=1.75, floor=1.75, tint=.14, floor_tint=None, hook=None):
    """the stage's own walls and flags, lit, toned with the room's ramps and gone over with the brush; `hook(o)` adds masonry of its own before the brush"""
    F_ = []
    def ground(P):
        x, z = P[:, 0], P[:, 2]; d, i, lu, lv = s.floorM(x, z); F_.append((d, i, lu, lv)); e = .01; hf = lambda x, z: .04 * (1 - np.exp(-np.maximum(s.floorM(x, z)[0], 0) / .04)) + .010 * tex(N1, x, z, 1.4) + .005 * tex(N3, x, z, 1.2); h0 = hf(x, z); N = norm(st(-(hf(x + e, z) - h0) / e, 1 + 0 * x, -(hf(x, z + e) - h0) / e)); al, _, _ = s.stone(x, z, i, 0 * x, 0); return al * s.light(P, N.astype(f32), mix(.55, 1.0, sm(d, -.015, .04)).astype(f32)) * 1.2
    s.build(ground, lambda P: np.zeros((len(P), 3), f32)); fm = s.sid == 0; d, i, lu, lv = F_[0]; rel = s.relief(); e = np.clip(1 - ((lu + .22 * (hash1(i, 71) - .5)) / .62) ** 2 - ((lv - .06) / .64) ** 2, 0, 1); rel[fm] = mix(.55, (.46 + .74 * e ** .75) * (.72 + .56 * hash1(i, 73)), sm(d, -.006, .035))
    g_ = grade(s.lin) * rel[..., None]; y = lum_(g_); y = y / (1 + .35 * y); o = ramp(y * wall, R); o[fm] = ramp(y[fm] * floor, FL); o = mix(o, g_, tint); jt = np.zeros((H, W), f32); jt[fm] = np.exp(-np.maximum(d - .002, 0) / .022)
    if floor_tint is not None: o = mix(o, V(*floor_tint) * (.7 + .5 * tex(N3, GX / 22, GY / 22, .7))[..., None], (.75 * jt)[..., None])
    o[s.open] *= .3; o = o.astype(f32); o0 = o.copy(); o = hook(o) if hook else o; fl = blur((fm & ~s.open & (np.abs(o - o0).max(-1) < 1e-4)).astype(f32), 1.0); o = paintwork(np.clip(o, 0, 1)); o = np.clip(o * (1 + .08 * tex(N3, GX / 22 + GY / 60, GY / 22, 1.6) + .05 * tex(N3, GX / 22, GY / 22, .7))[..., None], 0, 1); return np.dstack([np.clip(o + .55 * (o - blur(o, 2.6)) + .35 * (o - blur(o, 14)), 0, 1), fl]).astype(f32)
FLOOR = None
def base(make):
    """the bare masonry, kept in a file while the rest is being worked on"""
    global FLOOR
    if KEEP and os.path.exists(KEEP): o = np.load(KEEP)
    else:
        o = make(); print('masonry done', flush=True)
        if KEEP: np.save(KEEP, o)
    FLOOR = o[..., 3].copy(); return o[..., :3].copy()
def relight(rgb, o, second=.75, cool=1.06):
    """light and dark where the original has them, the colours our own"""
    G = lum_(pc.plan(rgb, o))[..., None]; mid = np.clip(o * G, 0, 1); G = G * mix(1, lum_(pc.plan(rgb, mid, s=3.0))[..., None], second); o = calm(o * G); y = lum_(o); o[..., 2] = np.minimum(o[..., 2], y * cool + .006); return o.astype(f32)
def crop(o, x, y, w, h): return down_(o[int(y * Q):int((y + h) * Q), int(x * Q):int((x + w) * Q)])
def down_(a): h, w = a.shape[:2]; return a.reshape(h // SS, SS, w // SS, SS, -1).mean((1, 3))
def pulse(o, x, y, w, h, k, tint=(1.12, 1.0, .82)):
    """the finished picture of a patch, lighter or darker by k in its middle and unchanged at its rim: a frame of flickering firelight"""
    a = crop(o, x, y, w, h); yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]].astype(f32); r = np.minimum(np.minimum(xx, a.shape[1] - 1 - xx), np.minimum(yy, a.shape[0] - 1 - yy)) / K; m = sm(r, 0, 4.5)[..., None]; return np.clip(a * (1 + (k - 1) * m * (V(*tint) if k > 1 else 1)), 0, 1)
def flicker(web, n, name, frames, used):
    """how bright each frame of an original sprite is, against their mean"""
    a = np.asarray(Image.open(f'{web}/assets/room{n}/sprites/{name}.png').convert('RGB'), f32) / 255; w = a.shape[1] // frames; m = np.array([lum_(a[:, i * w:i * w + used]).mean() for i in range(frames)]); return m / m.mean()
def glow(web, n, o, x, y, r, a, lamps, tint=(1.1, .95, .8)):
    g = np.exp(-(((GX - x) / r) ** 2 + ((GY - y) / r) ** 2) * 2.2); dst = f'{web}/handdrawn/room{n}'; png(f'{dst}/glow.png', down(np.clip(o * g[..., None] * a * V(*tint), 0, 1))); m = json.load(open(f'{dst}/manifest.json')); m.update(glow='glow.png', lamps=lamps); json.dump(m, open(f'{dst}/manifest.json', 'w'), indent=1)
