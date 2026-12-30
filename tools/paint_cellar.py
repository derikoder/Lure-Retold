#!/usr/bin/env python3
"""Usage: paint_cellar.py <web_dir>    Paints Room 42 (the wine cellar) for the hand-drawn set as a stage set (paint_stage.py). Notes: notes/art_direction_rooms.md. The Skorl (sprite_0438) belongs to
sprite_finish.py; the wine and the rats are left as they are."""
import sys
from paint_stage import *
from paint_sewer import Yard, finish_plain, calm

class Cellar(Yard):
    light = Stage.light
RED = ((0, (.012, .001, .001)), (.18, (.105, .006, .005)), (.38, (.235, .014, .010)), (.55, (.370, .062, .024)), (.70, (.500, .200, .085)), (.85, (.700, .430, .210)), (1, (.930, .740, .460)))
TAN = ((0, (.020, .014, .010)), (.20, (.095, .068, .046)), (.42, (.215, .158, .108)), (.62, (.345, .262, .185)), (.82, (.490, .390, .285)), (1, (.640, .530, .400)))
IRON = ((0, (.015, .013, .012)), (.35, (.130, .112, .092)), (.65, (.300, .262, .215)), (1, (.560, .500, .415)))
def ramp(L, R): L = np.clip(L, 0, 1); return np.stack([np.interp(L, [k for k, _ in R], [c[j] for _, c in R]) for j in range(3)], -1).astype(f32)
def win(x0, y0, x1, y1): c = (slice(int(max(y0, 0) * Q), int(min(y1, 192) * Q)), slice(int(max(x0, 0) * Q), int(min(x1, 320) * Q))); return c, GX[c], GY[c]
def lay(o, c, col, a): o[c] = o[c] * (1 - a[..., None]) + np.clip(col, 0, 1) * a[..., None]
def under(o, pts, a=.7, soft=.8, dx=0, dy=0): b = Brush(); b.poly([(x + dx, y + dy) for x, y in pts], V(0, 0, 0)); k = np.asarray(b.im.filter(ImageFilter.GaussianBlur(Q * soft)), f32)[..., 3] / 255; o *= (1 - a * k)[..., None]

def timber(o, top, bot, y0, y1, R, seed, lit=1, lamp=None, lum=1.0, rough=.35, facets=None):
    """an upright: top and bot = its left and right edge there; hewn faces, long grain, splits, knots; `lamp` = height of the light that falls on its `lit` side"""
    c, x, y = win(min(top[0], bot[0]) - 2, y0 - 1, max(top[1], bot[1]) + 2, y1 + 1); t = np.clip((y - y0) / (y1 - y0), 0, 1); wl = rough * (tex(N1, 0 * y + seed * .37, y / 22, 1.4) + .10 * tex(N3, 0 * y + seed * .2, y / 22, 1.8)); wr = rough * (tex(N2, 0 * y + seed * .53, y / 22, 1.4) + .10 * tex(N3, 0 * y + seed * .7, y / 22, 1.8))
    xl, xr = mix(top[0], bot[0], t) + wl, mix(top[1], bot[1], t) + wr; q = (x - xl) / np.maximum(xr - xl, .3); w = xr - xl; bend = .35 * tex(N1, y / 22 + seed, x / 60, 1.7); g = tex(N3, (x + bend) / 7 + seed * .31, y / 150, 1.0); g1 = tex(N1, (x + bend) / 9 + seed * .31, y / 90, 1.0); split = np.exp(-(tex(N2, (x + bend) / 11 + seed, y / 120, 1.0) / .07) ** 2)
    side = q if lit > 0 else 1 - q
    if facets: f = sm(side, facets[0] - .03, facets[0] + .03) * (1 - .55 * sm(side, facets[1], 1)); L = .10 + .13 * sm(side, .02, .10) * (1 - sm(side, facets[0] - .16, facets[0] - .06)) + .56 * f
    else: L = .16 + .52 * sm(side, .42, .92) - .16 * sm(side, .93, 1.0) + .05 * sm(1 - side, .8, 1)
    if lamp is not None: L = L * (.58 + .75 * np.exp(-((y - lamp) / 34) ** 2)) + .22 * np.exp(-((y - lamp) / 16) ** 2) * sm(side, .55, .9)
    L = (L * (1 + .16 * g + .16 * g1) - .20 * split * (.3 + L)) * lum * (1 - .45 * np.exp(-(y1 - y) / 3.5)); a = sm(q * w, -.06, .10) * sm((1 - q) * w, -.06, .10) * sm(y, y0 - .1, y0 + .1) * sm(y1 - y, -.1, .1); lay(o, c, ramp(L, R) * (.35 + .65 * sm(np.minimum(q, 1 - q) * w, 0, .32))[..., None], a)
def pillar(o, x0, x1, y0, y1, cap, lum, seed, lamp):
    """a squared pale pillar under a red plate, its head braced on both sides"""
    m = (x0 + x1) / 2; h = cap[2]; k = (x1 - x0) / 9.5; under(o, [(x0 + 1, y0 + h), (x1 + 2, y0 + h), (x1 + 2, y1), (x0 + 1, y1)], .45, .9)
    timber(o, (x0 + .4 * k, x1 - .4 * k), (x0, x1), y0 + 2, y1, TAN, seed, 1, lamp, lum, .10, (.46, .80))
    for sg, l in ((-1, .62), (1, 1.0)):                                     # the braces: bowed out, from the plate down to the shaft
        e = cap[0] if sg < 0 else cap[1]; p = [(e + sg * -.9, y0 + 2.2), (e + sg * -.7, y0 + h * .42), (mix(e, m + sg * (x1 - x0) / 2, .55), y0 + h * .78), (m + sg * (x1 - x0) * .42, y0 + h * 1.08)]; t = np.linspace(0, 3, 26); p = np.stack([np.interp(t, range(4), [a[j] for a in p]) for j in (0, 1)], -1); p = np.stack([np.convolve(np.pad(p[:, j], 3, 'edge'), np.ones(7) / 7, 'valid') for j in (0, 1)], -1); b = Brush(); L = lum * l
        b.line([tuple(a) for a in p], 3.3 * k, ramp(np.array(.10 * L), TAN)); b.line([(a - .1, c) for a, c in p], 2.6 * k, ramp(np.array(.42 * L), TAN)); b.line([(a + .45 * k, c - .1) for a, c in p], 1.0 * k, ramp(np.array(.80 * L), TAN)); b.line([(a - .5 * k, c + .1) for a, c in p], .2, ramp(np.array(.16 * L), TAN)); o[:] = b.onto(o, .5)
    b = Brush(); b.poly([(cap[0] - .6, y0 - .4), (cap[1] + .6, y0 - .4), (cap[1] + .2, y0 + 2.2), (cap[0] - .2, y0 + 2.2)], ramp(np.array(.26 * lum), RED)); b.line([(cap[0] - .5, y0 - .1), (cap[1] + .5, y0 - .1)], .35, ramp(np.array(.60 * lum), RED)); b.line([(cap[0], y0 + 2.2), (cap[1], y0 + 2.2)], .4, V(.012, .006, .005)); b.line([(cap[0] + 1, y0 + 1.1), (cap[1] - 2, y0 + 1.2)], .15, V(.03, .004, .003)); o[:] = b.onto(o, .5)
def cask(o, hx, hy, rx, ry, xe, lum, seed, lampy=-.8, body=1.0):
    """a cask on its side: its head an upright ellipse at (hx, hy), its body running to xe"""
    s = 1 if xe > hx else -1; c, x, y = win(min(hx, xe) - rx - 2, hy - ry * 1.12 - 1, max(hx, xe) + rx + 2, hy + ry * 1.12 + 1.5); r = np.random.default_rng(seed); p = np.clip((x - hx) / (xe - hx), 0, 1); hh = ry * (1 + .075 * np.maximum(np.sin(np.pi * np.clip(p, 0, 1)), 0) ** .8); v = (y - hy) / hh; cv = np.sqrt(np.clip(1 - v * v, 0, 1)); pp = ((x - hx) * s - rx * cv) / abs(xe - hx)
    if body:
        th = np.arcsin(np.clip(v, -.999, .999)); f = th / .285 + .37 * seed; k = np.floor(f); fr = np.minimum(f - k, 1 - f + k); tone = r.uniform(.72, 1.18, 60)[(k.astype(int) + 30) % 60]; g = tex(N3, x / 95 + seed + k * .13, th * 1.3, .9) * .6 + tex(N1, x / 60 + seed, th * 1.2 + k, 1.0) * .5
        L = (.10 + .78 * np.exp(-((th - lampy) / .62) ** 2) + .10 * np.exp(-((th - .55) / .35) ** 2)) * tone * (1 + .20 * g) * (.16 + .84 * sm(fr, .02, .20)) * (.62 + .50 * np.maximum(np.sin(np.pi * np.clip(pp, 0, 1)), 0) ** .7); col = ramp(L * lum * body, RED)
        for h in (.20, .80): e = (pp - h) * abs(xe - hx) / .62; on = sm(1 - np.abs(e), 0, .25); L2 = (.13 + .62 * np.exp(-((th - lampy) / .50) ** 2)) * (1 - .30 * e) * (1 + .15 * g); col = col * (1 - .6 * np.exp(-np.maximum(np.abs(e) - 1, 0) / .6) * (1 - on))[..., None]; col = mix(col, ramp(L2 * lum * body, IRON) * V(1, .92, .84), on[..., None])
        lay(o, c, col * (.3 + .7 * sm(1 - np.abs(v), 0, .06))[..., None], sm((1 - np.abs(v)) * hh, -.05, .12) * sm(1.0 - pp, 0, .015) * (((x - hx) * s) > 0))
    e = np.sqrt(((x - hx) / rx) ** 2 + ((y - hy) / ry) ** 2); an = np.arctan2((y - hy) / ry, (x - hx) / rx); g = tex(N3, an * .6 + seed, e * .4, 1.0)
    sl = (x - hx) / rx * (.92 if s < 0 else -.92) + (y - hy) / ry * 1.35 + .02 * tex(N1, x / 22, y / 22, .6); f = sl * 1.75 + .2 * seed; k = np.floor(f); fr = np.minimum(f - k, 1 - f + k); tone = r.uniform(.65, 1.2, 40)[(k.astype(int) + 20) % 40]; gr = tex(N3, sl * .9 + seed, ((x - hx) * -s - (y - hy) * .35) / 60, 1.0); L = (.44 - .10 * (y - hy) / ry) * tone * (1 + .22 * gr) * (.18 + .82 * sm(fr, .03, .20)) * (.35 + .65 * sm(.86 - e, 0, .22)) * (1 - .35 * sm((hy - y) / ry, .2, .8) * sm(e, .4, .8)); lay(o, c, ramp(L * lum, RED), sm(.90 - e, 0, .04))
    rim = sm(e, .80, .83) * sm(1.0 - e, -.01, .03); L = (.30 + .34 * np.clip(np.cos(an - (-2.2 if s < 0 else -.9)), 0, 1) + .12 * np.cos(an + .3)) * (1 + .22 * g) * (.35 + .65 * sm(np.minimum(e - .80, 1.0 - e), 0, .05)); lay(o, c, ramp(L * (.45 + .55 * lum), IRON), rim)
def stack(o, back, low, top, xe):
    """three casks as the original piles them: the one furthest back first (only its head and a glimpse of its side show), then the lower one in front of it, then the upper one lying on both"""
    s = 1 if xe > low[0] else -1; ring = lambda k, g: [(k[0] + (k[2] + g) * np.cos(t), k[1] + (k[3] + g) * np.sin(t)) for t in np.linspace(0, 6.283, 40, endpoint=False)]
    span = lambda k, g: [(k[0], k[1] - k[3] - g), (xe, k[1] - k[3] - g), (xe, k[1] + k[3] + g), (k[0], k[1] + k[3] + g)]
    cask(o, *back[:4], xe + s * -1.5, back[4], back[5], body=.55)
    for k in (low, top): under(o, ring(k, 1.0), .85, .7, .0, .5); under(o, span(k, .6), .7, .7); cask(o, *k[:4], xe, k[4], k[5])
def crate(o, x0, y0, x1, y1, lum, seed, boards=3, top=1.6):
    c, x, y = win(x0 - 1, y0 - 3, x1 + 1, y1 + 1); u, v = (x - x0) / (x1 - x0), (y - y0) / (y1 - y0); f = v * boards; k = np.floor(f); fr = np.minimum(f - k, 1 - f + k); g = tex(N3, x / 80 + seed, y / 14 + k, 1.0); L = (.40 + .15 * hash1((k + seed * 7).astype(int), 81)) * (.2 + .8 * sm(fr, .03, .16)) * (1 + .22 * g) * (.7 + .5 * u); fm = np.maximum(sm(.16 - u, 0, .02), sm(u, .84, .86)); L = mix(L, (.56 + .12 * g) * (.4 + .6 * sm(np.minimum(np.abs(u - .16), np.abs(u - .84)), 0, .04)), fm); L = np.maximum(L, .85 * np.exp(-((y - y0 - .3) / .3) ** 2)); lay(o, c, ramp(L * lum, RED), sm(np.minimum(np.minimum(u, 1 - u) * (x1 - x0), np.minimum(v, 1 - v) * (y1 - y0)), -.05, .1))
    b = Brush(); b.poly([(x0, y0), (x1, y0), (x1 + .9, y0 - top), (x0 + 1.1, y0 - top)], ramp(np.array(.62 * lum), RED)); b.line([(x0 + .6, y0 - top * .5), (x1 + .4, y0 - top * .5)], .18, ramp(np.array(.15), RED)); o[:] = b.onto(o, .6)
def lantern(o, x, y, w, h, arm):
    """hanging from its bracket: iron cage, horn panes, the flame behind them"""
    b = Brush(); (ax, ay), (bx, by), (px, py) = arm; b.line([(ax, ay), (bx, by)], 1.5, V(.20, .06, .025)); b.line([(ax, ay - .45), (bx, by - .45)], .5, V(.86, .56, .28)); b.line([(px, py), ((px + bx) / 2, (py + by) / 2 - .8), (bx + (ax - bx) * .25, by + .6)], 1.0, V(.42, .19, .08)); b.line([(px, py - .4), ((px + bx) / 2, (py + by) / 2 - 1.2), (bx + (ax - bx) * .25, by + .2)], .35, V(.92, .66, .36)); b.line([(x, by), (x, y - h / 2 - 1.2)], .3, V(.30, .24, .18)); o[:] = b.onto(o, .5)
    c, gx, gy = win(x - w, y - h, x + w, y + h); u, v = (gx - x) / (w / 2), (gy - y) / (h / 2); ins = sm(1 - np.abs(u), 0, .06) * sm(1 - np.abs(v), 0, .04); fl = np.exp(-(u / .55) ** 2 - ((v - .15) / .75) ** 2); lay(o, c, mix(V(.55, .20, .05), V(1.0, .93, .70), np.clip(fl * 1.15, 0, 1)[..., None]), ins)
    b = Brush(); dk, hi = V(.050, .030, .020), V(.40, .24, .12)
    for u in (-1, -.36, .36, 1): b.line([(x + u * w / 2, y - h / 2), (x + u * w / 2, y + h / 2)], .42 if abs(u) < 1 else .62, dk)
    for v in (-1, 1): b.line([(x - w / 2 - .4, y + v * h / 2), (x + w / 2 + .4, y + v * h / 2)], .85, dk); b.line([(x - w / 2, y + v * h / 2 - .2), (x + w / 2, y + v * h / 2 - .2)], .22, hi)
    b.poly([(x - w / 2 - .3, y - h / 2 - .2), (x + w / 2 + .3, y - h / 2 - .2), (x + .5, y - h / 2 - 1.8), (x - .5, y - h / 2 - 1.8)], dk); b.line([(x - w / 2, y - h / 2 - .4), (x - .4, y - h / 2 - 1.6)], .22, hi); o[:] = b.onto(o)
def splinter(o, pts, lum, seed):
    """a piece of broken stave: thickness below, grain along it, a lit upper edge"""
    p = np.array(pts, f32); under(o, pts, .8, .6, .5, .9); b = Brush(); b.poly([(x + .1, y + .85) for x, y in p], ramp(np.array(.14 * lum), RED)); b.poly(pts, V(1, 1, 1)); m = np.asarray(b.im, f32) / 255; c, x, y = win(p[:, 0].min() - 1, p[:, 1].min() - 1, p[:, 0].max() + 2, p[:, 1].max() + 3); m = m[c]; ax = p[len(p) // 2] - p[0]; ax = ax / (np.hypot(*ax) + 1e-6); n = (x - p[0, 0]) * -ax[1] + (y - p[0, 1]) * ax[0]; l = (x - p[0, 0]) * ax[0] + (y - p[0, 1]) * ax[1]
    g = tex(N3, n / 4.5 + seed, l / 60, 1.0); L = (.44 + .10 * tex(N1, n / 9 + seed, l / 30, 1.0)) * (1 + .30 * g) * lum; white = m[..., :3].min(-1) > .9; col = np.where(white[..., None], ramp(L, RED), m[..., :3]); lay(o, c, col, m[..., 3]); b = Brush(); top = sorted(range(len(p)), key=lambda i: p[i, 1])[:2]; i, j = sorted(top, key=lambda i: p[i, 0]); b.line([tuple(p[i]), tuple(p[j])], .30, ramp(np.array(.78 * lum), RED)); o[:] = b.onto(o)

def green(rgb): return (rgb[..., 1] > rgb[..., 0] * 1.18 + 4) & (rgb[..., 1] > rgb[..., 2] * 1.6 + 6)
KEEP = sys.argv[sys.argv.index('--keep') + 1] if '--keep' in sys.argv else None                    # --keep file.npy: the bare stonework is made once and used again while the furniture is worked on
def stonework(s, rgb, F_):
    def ground(P):
        x, z = P[:, 0], P[:, 2]; d, i, lu, lv = s.floorM(x, z); F_.append((d, i, lu, lv)); e = .01; hf = lambda x, z: .04 * (1 - np.exp(-np.maximum(s.floorM(x, z)[0], 0) / .04)) + .010 * tex(N1, x, z, 1.4) + .005 * tex(N3, x, z, 1.2); h0 = hf(x, z); N = norm(st(-(hf(x + e, z) - h0) / e, 1 + 0 * x, -(hf(x, z + e) - h0) / e)); al, _, _ = s.stone(x, z, i, 0 * x, 0); al = pc.bed(al, 1.5 * pc.mortar(x, z, 0 * x), d, .06, x, z, i); return al * s.light(P, N.astype(f32), mix(.55, 1.0, sm(d, -.015, .04)).astype(f32)) * 1.2
    def ceiling(P): x, z = P[:, 0], P[:, 2]; q = z / .5; f = q - np.floor(q); a, g = wood(x, f * .5, (np.floor(q) + 40).astype(np.int32), (.24, .11, .06)); return a * sm(np.minimum(f, 1 - f), .02, .08)[:, None] * .05
    s.build(ground, ceiling); print('built', flush=True); fm = s.sid == 0; d, i, lu, lv = F_[0]
    # tones: cushions on the walls and on the flags; warm grey stone, moss in the joints where the original has its greens
    rel = s.relief(); e = np.clip(1 - ((lu + .22 * (hash1(i, 71) - .5)) / .62) ** 2 - ((lv - .06) / .64) ** 2, 0, 1); streak = tex(N1, s.P[fm][:, 0] * 1.4 + hash1(i, 74) * 9, s.P[fm][:, 2] * .35 + hash1(i, 75) * 9, 1.0); rel[fm] = mix(.70, (.46 + .74 * e ** .75) * (.72 + .56 * hash1(i, 73)) * (1 + .13 * streak), sm(d, -.006, .035)); g_ = grade(s.lin) * rel[..., None]; y = (g_ * V(.3, .59, .11)).sum(-1, keepdims=True); y2 = np.where(y > .42, .42 + .20 * (1 - np.exp(-(y - .42) / .20)), y); g_ = mix(y2 * V(1.22, .96, .75), g_ * y2 / np.maximum(y, .01), .22)
    gr = green(rgb); mo = blur(gr.astype(f32), 1.5); mo = np.asarray(Image.fromarray(mo).resize((W, H), Image.BICUBIC)); jt = np.zeros((H, W), f32); jt[fm] = np.exp(-np.maximum(d - .004, 0) / .040); dw = np.full((H, W), 1.0, f32)
    for k in (1, 2, 3): m = s.sid == k; A, tu, n = s.walls[k]; dw[m] = s.co[k]((s.P[m] - A) @ tu, s.P[m][:, 1])[0]
    jt = np.maximum(jt, np.where(fm, 0, np.exp(-np.maximum(dw - .004, 0) / .035))); tuft = np.clip(jt + .22 * tex(N3, GX / 22, GY / 22, .8), 0, 1) * sm(mo, .06, .30); g_ = mix(g_, V(.170, .235, .045) * (1 + .30 * tex(N3, GX / 22, GY / 22, .5) + .2 * tex(N1, GX / 22, GY / 22, .9))[..., None] * .95, (tuft * .85)[..., None])
    o = paintwork(g_); o = np.clip(o * (1 + .08 * tex(N3, GX / 22 + GY / 60, GY / 22, 1.6) + .05 * tex(N3, GX / 22, GY / 22, .7))[..., None], 0, 1); o = np.clip(o + .55 * (o - blur(o, 2.6)) + .35 * (o - blur(o, 14)), 0, 1).astype(f32); print('painted', flush=True)
    return np.dstack([o, tuft, blur((fm & ~s.open).astype(f32), 1.0)]).astype(f32), 1
MORTAR = (.072, .052, .038)
STONE = ((0, (.014, .010, .008)), (.20, (.100, .075, .058)), (.42, (.225, .178, .145)), (.62, (.360, .300, .255)), (.82, (.500, .430, .375)), (1, (.660, .590, .530)))
def walls(o, fm):
    """the back wall is flat; both side walls run to one point (155, 34), well above the casks: seen from high up, nearly all their courses fall towards us. Returns the walls and where their joints are"""
    from wall_kit import rows, wall, bed, keep_floor, more
    from castle_kit import lum_
    VP = (155, 34); w = o.copy(); bed(w, [(-2, -2), (322, -2), (322, 194), (-2, 194)], MORTAR); m = lambda js, k, a=250, lo=10.5, hi=14.5: list(js) + more(js[-1], a, lo, hi, k)[1:-1] + [a]
    wall(w, rows((14, 24, 33.6, 43.4, 53, 62, 71.8, 81.7, 92, 102, 115), [m((68, 84, 97), 1), m((68, 74, 87, 100), 2), m((68, 80, 93, 106, 118), 3), m((68, 76, 88, 100.5, 109.5, 123), 4), m((68, 78.5, 92, 99, 108, 115, 123), 5), m((68, 76, 86.7, 98.6, 109, 114.5, 123), 6), m((69, 81, 92, 99, 104.7, 115, 122), 7), m((68, 74.5, 86.6, 100, 108.5, 113, 122), 8), m((68, 79, 87.5, 100, 106.5, 118, 127), 9), m((68, 82, 94, 107, 120), 10)]), STONE, 421, MORTAR, gap=.70)
    wall(w, rows((14, 25, 35, 46, 56.5, 66.4, 78, 90.6, 99.6, 108, 115), [(60, 68)] * 10), STONE, 422, MORTAR, gap=.70)
    far = lambda js: list(js)
    wall(w, rows((8, 20, 31, 43, 54.5, 65.5, 78.3, 91.5, 102, 114, 126, 139, 152, 166, 181), [(-8, 10, 26, 38, 49, 60), (2, 20, 33, 44, 53, 60), (-6, 12, 28, 40, 50, 60), (6, 22, 35, 46, 55, 60), (-3, 14, 28, 41, 51.4, 60), (8, 24, 35.5, 45, 52.4, 60), (0, 14.5, 29, 41.6, 51.8, 60), (8, 22, 36, 45.6, 52.2, 60), (-4, 14, 30, 42, 51, 60), (6, 22, 36, 47, 60), (-4, 14, 29, 42, 52), (6, 22, 36, 48), (-4, 14, 30, 42), (6, 22, 36)], VP, 45), STONE, 423, MORTAR, gap=.70)
    wall(w, rows((4, 16, 28.4, 41, 52, 65.7, 79, 95.5, 108, 122, 136, 150, 165), [(250, 262, 276, 292, 310, 330), (250, 256, 269, 284, 301, 320, 340), (250, 262, 276, 292, 310, 330), (250, 262.3, 272, 285, 301, 320), (250, 259.6, 266.6, 278, 293, 310, 330), (250, 257, 262.6, 272, 285, 301, 320), (250, 259.6, 267, 278, 292, 309, 328), (250, 262, 272, 285, 300, 318), (250, 258, 267, 279, 294, 312, 330), (250, 262, 274, 288, 304, 322), (250, 267, 280, 296, 314), (270, 286, 303, 322)], VP, 265), STONE, 424, MORTAR, gap=.70)
    jt = (1 - sm(lum_(w), .07, .16)).astype(f32); w *= (1 - .55 * np.exp(-((GX - 60) / 1.8) ** 2) - .55 * np.exp(-((GX - 250) / 1.8) ** 2))[..., None]; return keep_floor(o, w, fm), jt
def main():
    from paint_rooms import original
    web = sys.argv[1]; rgb = original(web, 42)[1]; s = Cellar(160, 76, 1.6, 114, 33, (60, (31, 142)), (251, (291, 158)), [(67, 79, 1.0, 2.6), (262, 90, 2.4, 3.6)], 420, (.34, .44, .38, .80)); F_ = []; s.floorM = Courses(1, 14, .34, .58, .42, .92, -8, 8, 429, gap=.009, rad=.055, warp=.055)
    o, d_ = stonework(s, rgb, F_) if not KEEP or not os.path.exists(KEEP) else (np.load(KEEP), 0); gr = green(rgb)
    if KEEP and d_: np.save(KEEP, o)
    tuft = o[..., 3].copy(); fm = o[..., 4]; o, jw = walls(o[..., :3].copy(), fm); mw = np.asarray(Image.fromarray(blur(gr.astype(f32), 1.2)).resize((W, H), Image.BICUBIC)); tuft = np.where(fm > .5, tuft, np.clip(jw + .22 * tex(N3, GX / 22, GY / 22, .8), 0, 1) * sm(mw, .06, .30)).astype(f32); o = mix(o, V(.150, .205, .045) * (1 + .30 * tex(N3, GX / 22, GY / 22, .5))[..., None], (tuft * (1 - np.clip(fm, 0, 1)) * .8)[..., None]).astype(f32); import floor_kit; a_ = rgb.astype(int); hide = gr | (a_[..., 0] > a_[..., 1] * 1.9 + 12); hide[100:158, 89:102] = True; hide[100:161, 208:221] = True; hide[100:128, 192:202] = True; hide[100:128, 107:117] = True
    o = floor_kit.pave(o, web, 42, hide, fm=fm, rough=1.7, low=180); mo = np.asarray(Image.fromarray(blur(gr.astype(f32), 1.0)).resize((W, H), Image.BICUBIC)); t_ = np.clip(np.exp(-np.maximum(floor_kit.slabs.d - .35, 0) / .5) * (1 + .25 * tex(N3, GX / 22, GY / 22, .8)), 0, 1) * sm(mo, .05, .26); tuft = mix(tuft, t_, fm).astype(f32); o = mix(o, V(.185, .215, .040) * (1 + .30 * tex(N3, GX / 22, GY / 22, .5) + .2 * tex(N1, GX / 22, GY / 22, .9))[..., None], (t_ * fm * .9)[..., None]).astype(f32)
    # the doorway on the right: a jamb and the springing of a rough arch, black beyond, a worn sill
    c, x, y = win(280, 44, 320, 184); b = Brush(); b.poly([(292.4, 157), (292.4, 66), (298, 65), (309, 68.5), (320, 74), (320, 142), (310, 142), (300, 150), (297, 158)], V(.006, .004, .003)); o = b.onto(o, 3); wob = lambda k: (.45 * tex(N1, x / 22 + k, y / 22, .7), .40 * tex(N2, x / 22 + k, y / 22, .7)); dd = np.full(x.shape, -9., f32); ii = np.zeros(x.shape, int)
    blk = [((285.0, 63.0), (293.0, 64.5), (293.2, 78), (285.4, 77)), ((286.0, 77.6), (293.8, 78.4), (293.0, 92.6), (285.6, 92)), ((285.2, 92.6), (292.6, 93.2), (292.2, 107), (285.0, 106.4)), ((285.6, 107), (293.4, 107.6), (294.0, 121), (285.4, 120.6)), ((284.8, 121.2), (293.4, 121.6), (292.8, 137), (285.0, 136.6)), ((284.0, 137.2), (292.6, 137.6), (293.6, 157.6), (287.6, 158)), ((284.6, 50.0), (290.4, 48.8), (296.4, 54.6), (296.2, 63.8), (285.0, 62.4)), ((297.0, 54.8), (303.8, 57.4), (303.4, 65.4), (296.8, 64)), ((304.4, 57.6), (311.6, 60.4), (311.0, 69.2), (304.0, 65.8)), ((312.2, 60.8), (320.6, 65.4), (320.2, 75), (311.6, 69.8))]
    for k, p in enumerate(blk):
        p = np.array(p, f32); mid = p.mean(0); wx, wy = wob(k); q = np.full(x.shape, 9., f32)
        for a, e_ in zip(p, np.roll(p, -1, 0)): v = e_ - a; n = V(-v[1], v[0]) / np.hypot(*v); n = n if n @ (mid - a) > 0 else -n; q = np.minimum(q, (x + wx - a[0]) * n[0] + (y + wy - a[1]) * n[1])
        n = q > dd; dd = np.where(n, q, dd); ii = np.where(n, 7000 + k * 3, ii)
    st_ = grade(s.masonry(c, dd / 22, ii, 1.4, .4, .09)); yy = (st_ * V(.3, .59, .11)).sum(-1, keepdims=True); st_ = mix(yy * V(1.22, .96, .75), st_, .3) * (.38 + .95 * np.clip(dd / 3.4, 0, 1) ** .6)[..., None]; st_ = pc.kuwahara(np.clip(st_, 0, 1), 3); lay(o, c, st_ * 1.3, sm(dd, -.35, .15))
    # far crates, posts, near crates
    crate(o, 145, 96, 151, 101.4, .50, 3, 2, .9); crate(o, 139, 102.6, 148.6, 108.2, .60, 4, 2, 1.0); crate(o, 133.2, 109.6, 143.4, 117.0, .66, 5, 2, 1.1); crate(o, 143.6, 109.8, 150.4, 114.6, .52, 6, 2, .8); crate(o, 157, 111, 164, 115, .30, 7, 2, .6)
    timber(o, (123, 127.6), (122.8, 128), 29, 113.6, RED, 21, -1, 72, 1.0, .40); timber(o, (181, 184.4), (180.8, 185.6), 33, 110, RED, 22, -1, 80, .74, .55); timber(o, (247, 250.6), (246.8, 252.2), 37, 101, RED, 23, -1, 66, .95, .55)
    timber(o, (56.6, 62), (55.4, 62.2), 30, 104, RED, 24, 1, 78, 1.05, .60); timber(o, (31.6, 34.8), (28.4, 35), 32, 144, RED, 25, 1, 92, .98, .75)
    lantern(o, 67.6, 79.6, 4.2, 6.6, ((60, 71.2), (70, 70.4), (61.6, 78)))
    crate(o, 64.6, 100.6, 75.6, 107.4, 1.0, 1, 2, 1.5); crate(o, 66.4, 109.2, 78, 117.2, 1.0, 2, 2, 1.4)
    # broken staves on the flags
    for j, p in enumerate((((77.6, 121.4), (85.6, 117.2), (87.2, 118.4), (80, 123.4)), ((79, 140.4), (81, 137.4), (86.4, 136.2), (87, 138.4), (82, 141.6)), ((74.8, 148.6), (77, 145.4), (81.8, 144), (83.2, 147), (79, 150.4)), ((100.4, 143.6), (102.6, 141.4), (104.4, 144.6), (101.4, 146.2)), ((105.4, 145.6), (107, 143.6), (115.8, 147.6), (116.6, 150.2), (112, 149.4)), ((106.4, 131.6), (109.6, 128.4), (115, 127.6), (114, 131), (108.4, 133)), ((101, 137.2), (108, 135.4), (115.4, 136), (109, 138.2)), ((116.4, 141.8), (122, 138), (125, 136), (127, 139.6), (130.4, 140.6), (124, 143.2)), ((127, 124.4), (128.4, 123.6), (138.8, 133.4), (137.4, 134)), ((135.6, 138), (138, 134.6), (143.2, 134), (144.2, 137), (139, 139.6)), ((139.4, 147.4), (143, 144.2), (146.6, 143.8), (147.4, 146.6), (142, 148.6)), ((152, 143), (155, 140.8), (156.4, 141.6), (153.4, 143.8)), ((170, 124.4), (173, 124), (178.4, 128.4), (175, 130.4), (172, 128)))): splinter(o, p, .78 if j < 11 else .62, 30 + j)
    # the beam overhead
    c, x, y = win(0, 20, 320, 31); L = (.20 + .55 * np.exp(-((y - 27.5) / .55) ** 2)) * (.62 + .5 * np.exp(-((x - 100) / 45) ** 2) + .5 * np.exp(-((x - 215) / 40) ** 2) + 1.1 * np.exp(-((x - 262) / 16) ** 2)) * (1 + .2 * tex(N3, x / 120, y / 9, 1.0)); lay(o, c, ramp(L, RED), sm(y + .2 * tex(N1, x / 22, 0 * y, 1.5), 22, 24) * sm(28.4 - y, -.1, .2) * sm(x, 60, 80) * sm(300, 0, 1) * sm(292 - x, 0, 14))
    pillar(o, 194, 200, 29, 127.4, (190.8, 203.6, 14.5), .78, 41, 60); pillar(o, 108.8, 115, 30, 127.4, (104.8, 117.8, 13.5), .86, 42, 60)
    # casks: the left stack at the back, the right stack under the lantern
    under(o, [(38, 146), (72, 136), (74, 140), (40, 151)], .8, 1.4); stack(o, (66.6, 126.4, 4.7, 11.2, .80, 3), (57.8, 137.0, 4.9, 11.4, .78, 2), (57.8, 112.4, 4.9, 11.4, .95, 1), 39.5)
    under(o, [(236, 135), (272, 147), (272, 151), (246, 150)], .8, 1.3); stack(o, (240.2, 123.8, 4.9, 11.2, .84, 6), (250.2, 134.8, 5.2, 12.0, 1.12, 4), (250.2, 111.8, 5.2, 12.0, 1.25, 5), 275)
    timber(o, (272.2, 279.4), (271.6, 280), 27.6, 160, RED, 26, -1, 96, 1.12, .45); lantern(o, 263.6, 91.8, 5.6, 8.0, ((273.4, 80.2), (262, 79.4), (271.8, 88)))
    for x0, x1, yb in ((271, 281, 160.2), (90, 101, 157), (209, 220, 160.4), (108, 116, 127.4), (193, 201, 127.4)): under(o, [(x0 - 1.5, yb - 1.2), (x1 + 1.5, yb - 1.2), (x1 + 1.8, yb + 1.6), (x0 - 1.8, yb + 1.6)], .85, .8)
    under(o, [(208, 158), (222, 158), (216, 170), (196, 172)], .45, 1.8); under(o, [(90, 156), (101, 156), (92, 172), (72, 174)], .4, 1.8); timber(o, (272.2, 279.4), (271.4, 280.2), 27.6, 160.4, RED, 26, -1, 96, 1.12, .45); pillar(o, 91, 100, 30, 157, (87.6, 104, 16), .92, 43, 70); pillar(o, 210, 219.2, 29, 160.4, (206.8, 223, 16.5), 1.08, 44, 84)
    # the near stack, bottom left
    under(o, [(2, 176), (44, 164), (46, 170), (30, 184), (2, 184)], .8, 1.4); stack(o, (37.6, 155.6, 5.2, 12.6, .78, 9), (25.8, 167.4, 5.4, 12.8, .72, 7), (25.8, 140.6, 5.4, 12.8, .84, 8), 1)
    # moss at the feet of the pillars
    R = np.random.default_rng(42); b = Brush(); tj = tuft[::4, ::4] * (GY[::4, ::4] > 112); ys_, xs_ = np.where(tj > .30); feet = [(91 + 1.1 * k, 157.2) for k in range(9)] + [(210 + 1.1 * k, 160.4) for k in range(9)] + [(194 + k, 127.6) for k in range(6)]
    for px, py, n_ in [((xs_[k] + .5) / 2, (ys_[k] + .5) / 2, 1) for k in R.permutation(len(xs_))[:900]] + [(x_, y_, 4) for x_, y_ in feet]:
        for _ in range(n_): h = R.uniform(.35, 1.15) * (1 + .5 * (n_ > 1)); l = R.normal(0, .4); x_ = px + R.uniform(-.5, .5); b.line([(x_, py + .2), (x_ + l, py - h)], .15, V(.19, .26, .055) * R.uniform(.45, 1.25))
    o = b.onto(o)
    def deep(z):
        """wine red, not signal red: the original's strongest is (97, 12, 4)"""
        q = z[..., 0]; red = sm(q - 2.2 * z[..., 1], 0, .15); k = np.where(q > .26, (.26 + .24 * (1 - np.exp(-(q - .26) / .24))) / np.maximum(q, .01), 1); return z * mix(1, k, red)[..., None]
    def lamps(z):
        """the lanterns burn in the finished picture, with a little light in the air round them"""
        for (lx, ly), R_, k in (((67.6, 79.6), 9, .16), ((263.6, 91.8), 12, .20)): z = 1 - (1 - z) * (1 - k * np.exp(-((GX - lx) ** 2 + (GY - ly) ** 2) / R_ ** 2)[..., None] * V(1, .62, .26))
        z = z.astype(f32); lantern(z, 67.6, 79.6, 4.6, 6.8, ((61, 71.2), (70, 70.4), (61.6, 78))); lantern(z, 263.6, 91.8, 6.0, 8.2, ((272.6, 80.2), (262, 79.4), (272, 88))); return z
    one = lambda G: (G * V(.3, .59, .11)).sum(-1, keepdims=True); G = one(pc.plan(rgb, o)); mid = np.clip(o * G, 0, 1); G = G * mix(1, one(pc.plan(rgb, mid, s=3.0)), .75); halo = 1 + .16 * np.exp(-((GX - 67) ** 2 + (GY - 80) ** 2) / 260) + .16 * np.exp(-((GX - 263) ** 2 + (GY - 92) ** 2) / 300)
    finish_plain(s, web, 42, deep(calm(o * G * halo[..., None])) * (sm(GY, 17, 27) * sm(GY, 189, 180))[..., None], {}, lamps, dict(ambient=.42, lights=[[263, 100, 80, .62], [67, 90, 60, .40], [215, 150, 70, .25]]))
def small_things(web):
    """rats and wine: the original's pixels with smooth edges, like the people (sprite_finish.py); the rats in the cellar's half light"""
    from sprite_finish import sheet
    # the drunken Skorl comes with pieces of the original's black background: whatever reaches the edge of his frame and is black, or is the room itself, goes; his own dark places stay
    a = np.asarray(Image.open(f'{web}/assets/room42/sprites/0438.png').convert('RGBA')).copy(); bg = np.asarray(Image.open(f'{web}/assets/room42/bg.png').convert('RGB')).astype(int)[142:182, 25:89]
    for f in range(17):
        q = a[:, f * 64:f * 64 + 64]; al = q[..., 3] > 127; dark = al & ((q[..., :3].max(-1) < 14) | (np.abs(q[..., :3].astype(int) - bg).sum(-1) < 6)); free = ~al; out = free.copy(); out[[0, -1]] |= dark[[0, -1]]; out[:, [0, -1]] |= dark[:, [0, -1]]
        for _ in range(120):
            n = out.copy(); n[1:] |= out[:-1]; n[:-1] |= out[1:]; n[:, 1:] |= out[:, :-1]; n[:, :-1] |= out[:, 1:]; n &= dark | free
            if (n == out).all(): break
            out = n
        q[out] = 0
    png(f'{web}/handdrawn/room42/sprite_0438.png', sheet(Image.fromarray(a), 17))
    for k, n, l in (('0457', 9, .62), ('045c', 9, .62), ('045d', 9, .62), ('0439', 14, 1.0)): a = sheet(f'{web}/assets/room42/sprites/{k}.png', n); a[..., :3] *= l; png(f'{web}/handdrawn/room42/sprite_{k}.png', a)
if __name__ == '__main__': small_things(sys.argv[1]) if '--small' in sys.argv else (main(), small_things(sys.argv[1]))
