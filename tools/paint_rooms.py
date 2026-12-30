#!/usr/bin/env python3
"""Usage: paint_rooms.py <web_dir> <room ...> [--sprites | --bg]   (only the moving things / only the picture and its layers)
       paint_rooms.py <web_dir> --people
       paint_rooms.py <web_dir> <room> --things       (the small things of a room whose picture its own script paints afterwards; until then the original stands in)
Paints the castle rooms with brickwork (3 4 7 42 43 44 45 46 48) for the hand-drawn set, web/handdrawn/room<N>/. Rooms 1 and 2 are stage sets built from nothing (paint_cell.py, paint_outer.py); these rooms are full of
drawn things, so here every stone and object of the original is repainted where it stands: the dither is mixed into the tones it stands for, shapes get smooth contours in their own palette colours, stones get
faces, relief and mortar with the brushes of room 1, and the colour of every area is finally held to the original's. Notes: notes/art_direction_rooms.md."""
import sys, os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import paint_cell as pc
from paint_cell import K, SS, Q, f32, V, sm, mix, tex, N1, N2, N3, N4, blur, kuwahara
W0, H0 = 320, 192
LUM = V(.3, .59, .11)
lum = lambda a: (a * LUM).sum(-1)

# ---------------- from pixels to shapes ----------------
def shift(a, dy, dx): return np.roll(np.roll(a, dy, 0), dx, 1)
def dedither(rgb, alpha):
    """A pixel unlike all (or all but one) of its neighbours belongs to a dither, not to a shape: mix it with them, in linear light. Returns the tones and where the dither was."""
    g = rgb.astype(f32); a = (g / 255) ** 2.2; was = np.zeros(g.shape[:2], f32); NB = ((1, 0), (-1, 0), (0, 1), (0, -1))
    for tol, near in ((40., None), (40., None), (20., 70.), (20., 70.)):
        nbg = [shift(g, *d) for d in NB]; nb = [shift(a, *d) for d in NB]; dist = [np.abs(n - g).sum(-1) for n in nbg]; like = sum((q < tol).astype(f32) for q in dist)
        w = [(np.ones_like(was) if near is None else (q < near).astype(f32)) * shift(alpha, *d) for q, d in zip(dist, NB)]; ws = sum(w); mean = sum(n * v[..., None] for n, v in zip(nb, w)) / np.maximum(ws, 1e-6)[..., None]
        m = (like <= 1) & (ws > 0) & (alpha > 0); a = np.where(m[..., None], .5 * a + .5 * mean, a); g = 255 * np.clip(a, 0, 1) ** (1 / 2.2); was = np.maximum(was, m)
    return g / 255, was
def checker(rgb):
    """for things: only a true checkerboard is mixed (unlike the four beside it, like at least three of the four at its corners), so blades, bars, strings and faces keep every pixel"""
    g = rgb.astype(f32) / 255; far = lambda a, b: np.abs(a - b).sum(-1)
    side = [shift(g, *d) for d in ((1, 0), (-1, 0), (0, 1), (0, -1))]; corner = [shift(g, *d) for d in ((1, 1), (-1, -1), (1, -1), (-1, 1))]
    two = lambda *d: far(g, shift(g, *d)) < .10; every2 = (two(0, 2) & two(0, -2)) | (two(2, 0) & two(-2, 0))
    m = (sum((far(g, q) > .07).astype(int) for q in side) == 4) & (sum((far(g, q) < .10).astype(int) for q in corner) >= 3) | ((sum((far(g, q) > .05).astype(int) for q in side) == 4) & every2); m = m | (sum(shift(m, *d).astype(int) for d in ((1, 0), (-1, 0), (0, 1), (0, -1))) >= 3)
    lin = g ** 2.2; av = (.5 * lin + .125 * sum(q ** 2.2 for q in side)) ** (1 / 2.2); return np.where(m[..., None], av, g)
def epx(a, tol=.09):
    """double the size, following the edges (Scale2x with a tolerance): a slanting line stays a line"""
    B, H, D, F = shift(a, 1, 0), shift(a, -1, 0), shift(a, 0, 1), shift(a, 0, -1); eq = lambda p, q: np.abs(p - q).sum(-1) < tol
    BH, DF = ~eq(B, H), ~eq(D, F); ok = BH & DF; o = np.repeat(np.repeat(a, 2, 0), 2, 1)
    for (i, j), p, q in (((0, 0), D, B), ((0, 1), B, F), ((1, 0), D, H), ((1, 1), H, F)): m = ok & eq(p, q); o[i::2, j::2] = np.where(m[..., None], .5 * (p + q), a)
    return o
def drawn(rgb):
    """an object's pixels as clean drawing at painting size"""
    a = checker(rgb); k = 1
    while k < Q: a = epx(a); k *= 2
    return gauss(a, 1.5)
def enlarge(a, s=.5):
    """to painting size through a gaussian of `s` original pixels"""
    return blur(np.repeat(np.repeat(a.astype(f32), Q, 0), Q, 1), s * Q) if s < 1.2 else np.dstack([np.asarray(Image.fromarray(c).resize((a.shape[1] * Q, a.shape[0] * Q), Image.BICUBIC)) for c in np.moveaxis(np.atleast_3d(gauss(a, s)), -1, 0)]).reshape((a.shape[0] * Q, a.shape[1] * Q) + a.shape[2:])
# ---------------- what is what ----------------
def poly(P, soft=.5):
    im = Image.new('L', (W0 * 4, H0 * 4)); d = ImageDraw.Draw(im)
    for p in P: d.polygon([(x * 4, y * 4) for x, y in ([(p[0], p[1]), (p[2], p[1]), (p[2], p[3]), (p[0], p[3])] if len(p) == 4 and not hasattr(p[0], '__len__') else p)], fill=255)
    return np.clip(enlarge(np.asarray(im.resize((W0, H0), Image.BOX), f32) / 255, soft), 0, 1)
# obj = things (drawn clean), earth = trodden floor (brushed), straw = loose litter, hue = colour above which something is not stone, close = bridges the grey armour between a figure's skin
ROOMS = {
 3: dict(obj=[[(30, 22), (300, 22), (252, 62), (50, 62)], [(24, 60), (27, 60), (45, 82), (42, 86)], [(43, 62), (46, 66), (30, 86), (26, 83)], (59, 113, 80, 145), [(146, 128), (206, 128), (218, 135), (218, 139), (143, 139), (143, 135)], (148, 136, 155, 161), (160, 136, 165, 155), (198, 136, 204, 155), (208, 136, 215, 161), [(154, 143), (168, 138), (172, 139), (154, 149)], [(180, 138), (184, 137), (200, 144), (200, 149)], (143, 100, 205, 104), (143, 118, 205, 122), (151, 86, 154, 130), (159, 86, 162, 130), (190, 86, 193, 130), (149, 84, 169, 100), (184, 86, 199, 100), (258, 71, 286, 87), (228, 117, 257, 140), (227, 94, 238, 112)], straw=[[(60, 134), (250, 134), (286, 176), (20, 176)]], hue=.30),
 4: dict(obj=[(30, 20, 290, 60), (33, 40, 74, 78), (236, 40, 282, 78), (60, 56, 70, 132), (124, 52, 136, 134), (172, 52, 184, 134), (236, 56, 248, 120), (34, 129, 130, 161), (172, 120, 197, 138), (204, 86, 228, 128), [(182, 176), (182, 158), (193, 158), (193, 118), (204, 102), (218, 98), (234, 106), (243, 122), (243, 176), (235, 176), (235, 120), (224, 106), (212, 106), (203, 118), (203, 176)], (258, 102, 281, 120), (246, 130, 281, 176)], earth=[[(124, 134), (240, 134), (240, 174), (48, 174), (48, 148)]]),
 7: dict(obj=[[(136, 120), (180, 119), (188, 133), (210, 145), (209, 147), (150, 147), (148, 134), (136, 133)], [(156, 56), (171, 56), (179, 64), (179, 76), (171, 84), (156, 84), (148, 76), (148, 64)], (160, 80, 168, 116)], straw=[[(108, 121), (136, 121), (148, 147), (218, 147), (218, 156), (76, 156)]], leaf=True, hue=.45),
 42: dict(obj=[(88, 28, 104, 160), (104, 28, 119, 128), (190, 28, 206, 126), (205, 28, 224, 160), (0, 126, 44, 181), (38, 98, 73, 151), (233, 98, 274, 149), (60, 67, 74, 85), (258, 78, 276, 98)], pave=[(60, 116, 320, 184)], leaf=True, hue=.45),
 43: dict(obj=[(124, 44, 302, 56), (151, 56, 159, 142), (48, 88, 132, 130), (190, 60, 199, 90), (218, 60, 227, 86), (280, 56, 296, 98), (246, 72, 274, 101), (256, 60, 288, 74), (221, 86, 238, 102), (184, 92, 210, 104), (209, 98, 236, 126), (208, 112, 254, 132), (256, 114, 284, 133)], pave=[(0, 128, 320, 168)], earth=[(150, 20, 270, 43)]),
 44: dict(obj=[(26, 30, 72, 104), (68, 44, 126, 134), (178, 4, 228, 52), (226, 12, 254, 48), [(119, 192), (119, 110), (131, 94), (150, 88), (170, 92), (183, 107), (184, 192), (166, 192), (166, 118), (158, 104), (148, 102), (138, 106), (133, 118), (132, 192)]], pave=[(70, 122, 260, 192)], hue=.60),
 45: dict(obj=[(40, 42, 320, 78), (24, 56, 48, 80), [(4, 180), (4, 110), (20, 84), (48, 78), (48, 112), (30, 84), (20, 110), (20, 180)], (150, 2, 183, 42), (226, 2, 266, 38), (60, 76, 65, 160), (140, 74, 153, 134), (238, 74, 250, 150), (94, 78, 140, 142), (62, 117, 104, 168), (116, 126, 160, 166), (166, 117, 200, 156), (217, 126, 266, 151), (238, 148, 264, 180), (264, 140, 320, 192)], pave=[(50, 138, 320, 192)], hue=.36),
 46: dict(obj=[(0, 42, 250, 78), (0, 2, 23, 42), (15, 76, 26, 160), (110, 76, 122, 158), (222, 76, 234, 160), (56, 78, 110, 140), (22, 132, 118, 192), (0, 172, 60, 192), (138, 113, 208, 166), (125, 132, 142, 182), (248, 60, 268, 82), [(240, 184), (240, 112), (258, 80), (270, 80), (290, 112), (290, 184), (276, 184), (276, 112), (264, 90), (253, 112), (253, 184)], (144, 176, 174, 192)], pave=[(20, 142, 240, 192)], hue=.36),
 48: dict(obj=[(30, 6, 282, 22), [(23, 48), (64, 5), (72, 10), (30, 54)], [(65, 42), (88, 18), (95, 22), (70, 46)], [(197, 20), (206, 20), (225, 42), (219, 45)], [(237, 6), (247, 8), (283, 46), (276, 49)], (95, 67, 139, 121), [(162, 118), (180, 78), (202, 38), (208, 42), (186, 92), (168, 118)], (24, 140, 73, 178), (228, 28, 250, 62), (52, 72, 70, 84)], earth=[[(66, 122), (196, 120), (262, 178), (30, 184), (56, 140)]]),
}
def gauss(a, s):
    """true gaussian (also below a pixel, where the box passes of blur() are too wide); wide ones at reduced size"""
    a = a.astype(f32); r = int(np.ceil(s * 2.6)); k = np.exp(-.5 * (np.arange(-r, r + 1) / s) ** 2).astype(f32); k /= k.sum()
    for ax in (0, 1):
        p = np.pad(a, [(r, r) if i == ax else (0, 0) for i in range(a.ndim)], 'edge'); n = a.shape[ax]; a = sum(w * (p[i:i + n] if ax == 0 else p[:, i:i + n]) for i, w in enumerate(k))
    return a
def dabs(o, src, m, seed, n, kind):
    """loose strokes in the colours underneath: straw and litter, or leaves"""
    r = np.random.default_rng(40 + seed); b = pc.Brush(); x = r.uniform(0, W0, n); y = r.uniform(0, H0, n); q = (np.clip(y * Q, 0, H0 * Q - 1).astype(int), np.clip(x * Q, 0, W0 * Q - 1).astype(int)); keep = r.random(n) < m[q] * .9; x, y = x[keep], y[keep]; c = src[q][keep]; z = np.clip((y - 95) / 70, 0, 1)
    for i in np.argsort(y):
        if kind == 'leaf':
            a = r.uniform(.6, 2.5); ln = r.uniform(.7, 1.7); w = r.uniform(.45, .8); g = c[i] * r.choice([.45, .8, 1.2, 1.6], p=[.3, .3, .25, .15]); dx, dy = np.cos(a) * ln / 2, np.sin(a) * ln / 2
        else:
            a = r.normal(0, .6) + (x[i] - 160) / 260; ln = r.uniform(2, 6) * (.5 + .6 * z[i]); w = .14 + .10 * z[i]; g = c[i] * r.choice([.45, .7, 1.0, 1.25, 1.7], p=[.2, .25, .25, .2, .1]); dx, dy = np.cos(a) * ln / 2, np.sin(a) * ln / 2 * .45
        b.line([(x[i] - dx, y[i] - dy), (x[i], y[i] - .12), (x[i] + dx, y[i] + dy)], w, g, .85)
    return b.onto(o)

def paint(rgb, cfg, seed=0):
    """rgb: the original, 0..255 -> the repainted picture (painting size)"""
    ys, xs = np.mgrid[0:H0 * Q, 0:W0 * Q].astype(f32); x, y = (xs + .5) / Q, (ys + .5) / Q; u, v = x / 22 + seed, y / 22                    # 22 pixels to the metre, as in room 2
    tone, dith = dedither(rgb, np.ones(rgb.shape[:2], f32)); form = drawn(rgb); soft = enlarge(tone, .62)
    base = form
    obj = poly(cfg.get('obj', []))
    green = ((rgb[..., 1] > rgb[..., 0] * 1.35 + 6) & (rgb[..., 1] > rgb[..., 2] * 1.35 + 6)).astype(f32) if cfg.get('leaf') else None
    if cfg.get('hue'):                                                         # grey stone: anything with a colour of its own is an object
        mx, mn = tone.max(-1), tone.min(-1); sat = (mx - mn) / np.maximum(mx, .12); obj = np.maximum(obj, sm(enlarge(sat * (mx > .10), .8), cfg['hue'] + .08, cfg['hue'] + .22) * (1 - poly(cfg.get('straw', []), .8)))
    if cfg.get('leaf'): obj = obj * (1 - np.clip(enlarge(green, .6) * 1.5, 0, 1))
    earth = poly(cfg.get('earth', []) + cfg.get('straw', []), .8) * (1 - obj); stone = (1 - obj) * (1 - earth)
    # stone: the light on the wall (envelope), the face of each stone (tone against envelope), then relief, wear and mortar
    L = lum(tone); big = L.copy()
    for _ in range(3): big = np.max([big] + [shift(big, *d) for d in ((1, 0), (-1, 0), (0, 1), (0, -1))], 0)
    E = enlarge(big, 3.0) + .004; hue = enlarge(tone * L[..., None], 1.6) / np.maximum(lum(enlarge(tone * L[..., None], 1.6)), 1e-4)[..., None]; l = lum(soft)
    if cfg.get('pave'): l = mix(l, lum(enlarge(checker(rgb), .42)), .85 * poly(cfg['pave'], 1.0))                                           # flagstones: the thin joints between them are kept
    l0 = lum(enlarge(tone, 1.7)); n = .055 * tex(N1, u, v, 1.3) + .040 * tex(N3, u, v, 1.6); f = l / E + n; k = sm(f, .17, .50)
    hgt = .9 * np.minimum(f, .8) + .11 * tex(N1, u, v, .9) + .060 * tex(N3, u, v, 1.0); hs = blur(hgt, 1.2); gx = np.gradient(hs, axis=1) * Q; gy = np.gradient(hs, axis=0) * Q; rel = np.clip(1 - .55 * gx - .75 * gy, .45, 1.6)          # light from above, a little from the right
    face = hue * (E * (.34 + .78 * np.clip(f, 0, 1.05)))[..., None] * (rel * (1 + .07 * tex(N3, u, v, .8) + .06 * tex(N2, u, v, 2.0)))[..., None]
    joint = pc.mortar(u, v, sm(y, 90, 150)); joint = joint * (E * 4.6 * sm(l0, .012, .07))[..., None] * (.55 + .8 * np.clip(f, 0, .6))[..., None]; joint = mix(joint, hue * lum(joint)[..., None], .45)
    st = mix(joint, face, k[..., None]); st = mix(st, kuwahara(st, 5), .8)
    # things: the clean shapes, with a grain that follows their own lines
    obj_p = base * (1 + .055 * tex(N3, u, v, .7) + .05 * tex(N1, u, v, .5))[..., None]; obj_p = mix(obj_p, kuwahara(obj_p, 3), .5); obj_p = np.clip(obj_p + .5 * (base - gauss(base, 3.5)), 0, 1)
    # earth: brushed tones
    er = mix(soft, base, 0 if cfg.get('straw') else .4) * (1 + .16 * tex(N1, u * .6, v * 1.7, .8) + .12 * tex(N3, u * .5, v * 1.5, 1.0))[..., None]; er = mix(er, kuwahara(er, 4), .7)
    out = st * stone[..., None] + obj_p * obj[..., None] + er * earth[..., None]
    if cfg.get('straw'): out = dabs(out, soft, poly(cfg['straw'], .8) * (1 - obj), seed, 60000, 'straw')
    if cfg.get('leaf'): out = dabs(out, enlarge(np.where(green[..., None] > 0, rgb / 255, 0), .5) / np.maximum(enlarge(green, .5), .25)[..., None], np.clip(enlarge(green, .5) * 1.6, 0, 1), seed + 7, 160000, 'leaf')
    y_ = lum(out); out = out * (1 - np.clip((blur(y_, 5) - blur(y_, 1.4)) * 2.2, 0, .4))[..., None]
    return hold(out, rgb)
def hold(o, rgb, s=2.6):
    """hold every area to the original's light and colour: the two pictures, out of focus, must agree"""
    a = blur((rgb / 255.).astype(f32), s); p = blur(o.reshape(H0, Q, W0, Q, 3).mean((1, 3)), s); g = np.clip((a + .003) / (p + .006), .12, 2.2); return np.clip(o * np.stack([np.asarray(Image.fromarray(g[..., k]).resize((W0 * Q, H0 * Q), Image.BICUBIC)) for k in range(3)], -1), 0, 1)
def bleed(rgb, al):
    """carry an object's colours outwards, so that its soft edge has no dark rim"""
    c = rgb * al[..., None]; w = al.astype(f32)
    for _ in range(4): cs = sum(shift(c, *d) for d in ((1, 0), (-1, 0), (0, 1), (0, -1))); ws = sum(shift(w, *d) for d in ((1, 0), (-1, 0), (0, 1), (0, -1))); n = (w == 0) & (ws > 0); c = np.where(n[..., None], cs / np.maximum(ws, 1)[..., None], c); w = np.maximum(w, n)
    return c
def edge(al):
    a = al.astype(f32)[..., None]; k = 1
    while k < Q: a = epx(a, .5); k *= 2
    return sm(gauss(a[..., 0], 2.2), .28, .72)
def sheet(im, n):
    """the frames of a moving thing, each painted by itself"""
    a = np.asarray(im.convert('RGBA'), f32); w = a.shape[1] // n; out = []; P = 6
    for i in range(n):
        f = np.pad(a[:, i * w:(i + 1) * w], ((P, P), (P, P), (0, 0))); al = (f[..., 3] > 127).astype(f32); c = np.zeros((f.shape[0] * Q, f.shape[1] * Q, 3), f32) if not al.any() else drawn(bleed(f[..., :3], al))
        ys, xs = np.mgrid[0:c.shape[0], 0:c.shape[1]].astype(f32); c = c * (1 + .05 * tex(N3, xs / Q / 22, ys / Q / 22, .7) + .04 * tex(N1, xs / Q / 22, ys / Q / 22, .5))[..., None]; c = np.clip(mix(c, kuwahara(c, 3), .5), 0, 1); e = edge(al)
        h2, w2 = e.shape; F = lambda z: z.reshape(h2 // SS, SS, w2 // SS, SS, -1).mean((1, 3)); A = F(e); C = F(c * e[..., None]) / np.maximum(A, 1e-4); q = np.dstack([C, A])[P * K:-P * K, P * K:-P * K]
        # the frame's edge cuts straight through things that reach it (so that parts still meet the picture)
        out.append(q)
    return np.concatenate(out, 1)
LAMPS = {3: ([1033], [(232, 92, 95)]), 4: ([1049, 1034], [(154, 122, 90), (100, 90, 60)]), 43: ([1095], [(268, 124, 100)]), 44: ([1102], [(202, 38, 95)]), 45: ([1098], [(189, 97, 90)]), 46: ([1099], [(8, 97, 90)]), 48: ([1100], [(41, 98, 90)])}
def down(a): h, w = a.shape[:2]; return a.reshape(h // SS, SS, w // SS, SS, -1).mean((1, 3))

def original(web, n):
    """the room as the game shows it: background with all its layers"""
    r = json.load(open(f'{web}/assets/room{n}/room.json')); names = r['layer_files'][:r['num_layers']]; im = Image.open(f'{web}/assets/room{n}/bg.png').convert('RGBA'); L = {}
    for k in names[1:]: q = Image.open(f'{web}/assets/room{n}/{k}.png').convert('RGBA'); L[k] = q; im.alpha_composite(q)
    return r, np.asarray(im.convert('RGB'), f32), L
def people(web):
    """the townsfolk, the castle's people and Goewin: people/<id>.png"""
    dst = f'{web}/handdrawn/people'; os.makedirs(dst, exist_ok=True); C = json.load(open(f'{web}/assets/chars.json')); g = json.load(open(f'{web}/assets/goewin/goewin.json')); jobs = [(int(i), f"{web}/assets/room{c['room']}/{c['sprite']}", c['frames']) for i, c in C.items() if int(i) not in (1001, 1002) and (c.get('walk') or {}).get('down') is not None] + [(1007, f'{web}/assets/goewin/goewin.png', g['frames'])]
    for i, src, n in jobs:
        if int(i) % 3 == int(os.environ.get('PART', int(i) % 3)): pc.png(f'{dst}/{i}.png', sheet(Image.open(src), n))
def main():
    if '--index' in sys.argv: index(sys.argv[1]); return
    if '--people' in sys.argv: people(sys.argv[1]); index(sys.argv[1]); return
    web = sys.argv[1]; sprites_only = '--sprites' in sys.argv
    for n in [int(a) for a in sys.argv[2:] if a.isdigit()]:
        if n in (3, 4, 7, 42, 43, 44, 45, 46, 48) and '--first' not in sys.argv and '--things' not in sys.argv: print(f'room {n} is a stage set now (paint_guard.py / paint_torture.py / paint_sewer.py / paint_cellar.py / paint_gate.py / paint_kitchen.py / paint_passage.py / paint_hall.py): skipped; --first repaints its people and small things, then run that script again'); continue
        r, rgb, L = original(web, n); src = f'{web}/assets/room{n}'; dst = f'{web}/handdrawn/room{n}'; os.makedirs(dst, exist_ok=True); files = {}
        bg = np.asarray(Image.open(f'{dst}/bg.png').convert('RGB'), f32) / 255 if sprites_only else np.repeat(np.repeat(rgb / 255, K, 0), K, 1) if '--things' in sys.argv else down(paint(rgb, ROOMS[n], n))
        if not sprites_only: pc.png(f'{dst}/bg.png', bg)
        files['bg'] = 'bg.png'
        for k, im in L.items(): pc.png(f'{dst}/{k}.png', np.dstack([bg, down(edge(np.asarray(im)[..., 3] > 127))])); files[k] = f'{k}.png'
        for h in r['hotspots']:
            if not h.get('sprite'): continue
            k = 'sprite_%04x' % h['id']; files[k] = f'{k}.png'; im = Image.open(f"{src}/{h['sprite']}"); one = f'{web}/handdrawn/room1/{k}.png'
            if h['id'] == 0x3ea and os.path.exists(one): Image.open(one).save(f'{dst}/{k}.png')                                     # the guard is the one painted for room 1
            elif '--bg' not in sys.argv: pc.png(f'{dst}/{k}.png', sheet(im, h['frames']))
        man = {'scale': K, 'files': files, 'shadows': True}
        if n in LAMPS:                                                         # firelight on the picture itself, breathing a little: its own colours, never a new one
            ids, at = LAMPS[n]; ys, xs = np.mgrid[0:H0 * K, 0:W0 * K].astype(f32) / K; g = np.max([np.exp(-(((xs - x) / R) ** 2 + ((ys - y) / R) ** 2) * 2.2) for x, y, R in at], 0); pc.png(f'{dst}/glow.png', bg * g[..., None] * .24); man.update(glow='glow.png', lamps=ids)
        json.dump(man, open(f'{dst}/manifest.json', 'w'), indent=1)
    index(web)
def index(web):
    H = f'{web}/handdrawn'; json.dump({'people': sorted((int(f[:-4]) if f[:-4].isdigit() else f[:-4] for f in os.listdir(f'{H}/people')), key=lambda i: (isinstance(i, str), i)) if os.path.isdir(f'{H}/people') else [], 'rooms': sorted(int(d[4:]) for d in os.listdir(f'{web}/handdrawn') if d.startswith('room') and os.path.exists(f'{web}/handdrawn/{d}/manifest.json'))}, open(f'{H}/index.json', 'w'))
if __name__ == '__main__': main()
