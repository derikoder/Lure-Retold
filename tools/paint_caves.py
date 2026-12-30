#!/usr/bin/env python3
"""Usage: paint_caves.py <web_dir> <room>    Paints one of the caves: 5, 6, 38, 39, 40 or 41 (the dragon's cave)."""
from cave_kit import *
from paint_blackfriars import curve
def paint_curve(p): return curve(p, 60)
def exchanged(c, X, Y):
    """the sheet with the dragon awake was drawn with its orange and its red exchanged; put back to match the cave, except on the woman"""
    y, x = np.mgrid[Y:Y + c.shape[0], X:X + c.shape[1]]; her = (x > 148) & (x < 164) & (y > 96) & (y < 152); red, ora = (c == (178, 16, 0)).all(-1) & ~her, (c == (211, 113, 0)).all(-1) & ~her; c = c.copy(); c[red] = (211, 113, 0); c[ora] = (178, 16, 0); return c
def over(web, name, k, f, at, rgb):
    """one frame of something in the dragon's cave, painted as part of the whole picture"""
    s = np.asarray(Image.open(f'{web}/assets/room41/sprites/{name}.png').convert('RGBA')); w, h = s.shape[1] // k, s.shape[0]; X, Y = at; q = s[:, f * w:(f + 1) * w]; p = rgb.copy(); m = q[..., 3] > 127; c = q[..., :3].copy(); was = rgb[Y:Y + h, X:X + w]; c = exchanged(c, X, Y) if name == '0435' else c; c = np.where(((c[..., 0] > 150) & (c[..., 1] < 40) & (was[..., 0] > 180) & (was[..., 1] > 100) & (was[..., 2] < 30))[..., None], was, c); p[Y:Y + h, X:X + w][m] = c[m]; z = cave(p, None, win=(X, Y, X + w, Y + h))
    if name == '0435':                                  # the woman standing before the dragon is a person: her own colours and shape, only the edges smoothed
        dif = (np.abs(p.astype(int) - rgb).sum(-1) > 40) & (XX > 149) & (XX < 163) & (YY > 97) & (YY < 151); dif = closed(dif, 2); a_ = np.where(dif[..., None], p, 0).astype(f32) / 255; wt = blur(dif.astype(f32), .7)[..., None]; fl = np.where(dif[..., None], a_, np.dstack([blur(a_[..., j], .7) for j in range(3)]) / (wt + 1e-3)); fl = np.clip(fl, 0, 1); hi = big(fl, .30, .3)[Y * Q:(Y + h) * Q, X * Q:(X + w) * Q]; ma = big(np.repeat(dif.astype(f32)[..., None], 3, 2), .30, 0)[Y * Q:(Y + h) * Q, X * Q:(X + w) * Q, :1]; ma = sm(ma, .35, .65); z = z * (1 - ma) + hi * ma
    e = np.repeat(np.repeat(np.pad(m, 1, 'edge').astype(f32), Q, 0), Q, 1); e = sm(blur(e, .35 * Q), .3, .7)[Q:-Q, Q:-Q] if not m.all() else np.ones(z.shape[:2], f32); return down_(np.dstack([z, e]))
def main():
    from paint_rooms import original
    web, n = sys.argv[1], int(sys.argv[2]); r_, rgb, L = original(web, n); a = rgb.astype(int); r, g, b_ = a[..., 0], a[..., 1], a[..., 2]; hide = np.zeros((192, 320), bool); spr = {}; doors = {5: [('272f', 257, 0)], 6: [], 38: [('272a', 17, 1)], 39: [('272b', 257, 2), ('272c', 17, 3)], 40: [('272d', 257, 4), ('272e', 17, 5)], 41: []}[n]
    lone = (rgb.sum(-1) > 0) & (blur((rgb.sum(-1) > 0).astype(f32), .4) < .42) & ((n in (39, 40)) & (YY < 32)); rgb = rgb.copy(); rgb[lone] = 0            # stray dots in the original
    if n == 38: st_ = ((g > 90) & (b_ < 40)) | ((r > 60) & (b_ < 30) & (XX > 220)); med = np.dstack([blur(rgb[..., j] * ~st_, .7) / (blur((~st_).astype(f32), .7) + 1e-3) for j in range(3)]); rgb[st_] = med[st_].astype(np.uint8)
    if n == 5:                                          # chequered shade on the hanging rock, dotted light on the far arch: even tones
        z = area([(172, 49), (190, 45), (186, 56), (171, 90), (170, 82)]); f = rgb.astype(f32); q = np.dstack([blur(f[..., j] * z, .9) / (blur(z.astype(f32), .9) + 1e-2) for j in range(3)]); rgb[area([(174, 60), (196, 44), (192, 70), (176, 92)]) & ~z & (rgb.sum(-1) < 130) & (XX < 184) & (YY > 50)] = 0; dot = ((XX > 184) & (XX < 196) & (YY > 55) & (YY < 90)) | ((XX > 206) & (XX < 223) & (YY > XX - 163) & (YY < 75) & ~area([(203, 58), (212, 62), (216, 75), (206, 75)])); rgb[dot & (rgb.sum(-1) < 100)] = 0; dk = z & (rgb.sum(-1) < 90); rgb[dk] = np.clip(q[dk], 0, 255).astype(np.uint8)
        z = area([(167, 46), (187, 46), (180, 57), (171, 57)]) & (rgb.sum(-1) > 60); f = rgb.astype(f32); q = np.dstack([blur(f[..., j] * z, 1.3) / (blur(z.astype(f32), 1.3) + 1e-2) for j in range(3)]); mid = z & (XX > 172); rgb[mid] = np.clip(q[mid], 0, 255).astype(np.uint8); rgb[(YY > 50) & (YY < 92) & (XX > 171) & (XX < 192) & ~area([(168, 40), (192, 40), (188, 56), (172, 92), (168, 92)]) & (XX < 184)] = 0
        b = [(185, 88), (185, 72), (188, 65), (194, 60), (200, 58.4), (206, 59), (212, 64), (215.6, 72), (216.3, 82)]; e = [(214.6, 74), (214.6, 90)]; e2 = [(216, 62), (219, 67), (222, 75)]; e3 = [(188, 74), (190, 67), (197, 63.6)]; from PIL import ImageDraw; im = Image.new('L', (1280, 768)); dr = ImageDraw.Draw(im); [dr.line([(x * 4 + 2, y * 4) for x, y in (paint_curve(p) if len(p) > 2 else p)], fill=255, width=4) for p in (b, e, e2, e3)]; k = np.asarray(im.resize((320, 192), Image.BOX), f32) / 255 * (YY < 92) * (XX > 183); rgb = np.maximum(rgb, (k[..., None] * np.array([50, 14, 0])).astype(np.uint8))
    stakes = {38: (104.5, 209.5), 39: (104.5, 209.5), 40: (110.5, 215.5)}.get(n); src = rgb
    if stakes:
        for x in stakes: hide |= (YY >= 55) & (YY < 72) & (abs(XX + .5 - x) < 6); hide |= (YY >= 55) & (YY < 74) & (abs(XX + .5 - x) < .6)
    if n == 39:
        zone = (YY > 112) & (YY < 167) & (XX > 68) & (XX < 246); keep = area([(76, 146), (92, 138), (100, 134), (117, 133), (117, 140), (112, 150), (115, 154), (104, 162), (106, 172), (60, 172), (60, 160), (92, 152), (104, 150), (106, 145), (84, 150)]) | area([(214, 104), (248, 104), (248, 124), (214, 124)]) | area([(186, 149), (205, 149), (205, 157), (196, 162), (188, 158)]) | area([(163, 164), (172, 164), (178, 170), (163, 170)]) | area([(206, 164), (250, 164), (250, 170), (206, 170)]); zone &= ~((XX < 87) & (YY < 134)); speck = zone & ~keep & (rgb.sum(-1) > 0); lb = parts((rgb.sum(-1) > 0) & ~speck, 1); cn = np.bincount(lb.ravel()); speck |= (lb > 0) & (cn[lb] < 12) & (YY > 125) & (YY < 169) & (XX > 60) & (XX < 246); hide |= speck
    o = cave(rgb, hide)
    if n == 39:                                         # the lit ground: the original's scatter of dots read as one soft pool of light
        w = speck.astype(f32); thick = up(blur(w, 2.6)); near = up(blur(w, 1.15)); col = np.stack([up(blur(rgb[..., j] / 255. * w, 2.6)) / (thick + .012) for j in range(3)], -1); px, py = GX, GY * 1.35; g1, g2, g3, g4 = tex(N1, px / 46, py / 46, 1.), tex(N2, px / 17, py / 17, 1.), tex(N3, px / 8, py / 8, 1.), grain(39, .9, 1.7)
        d_ = np.clip(1.15 * thick + .35 * (near - thick), 0, 1); patch = sm(d_ * 2.0 + .13 * g1 + .13 * g2 + .11 * g3 + .09 * g4, .16, 1.15); h = blur((.30 * g2 + .26 * g3 + .16 * g4).astype(f32), 1.1); lit_ = 1 + .10 * h; L_ = (.12 + .88 * patch) * sm(thick, .025, .30) * lit_ * (.62 + .5 * d_); o = np.maximum(o, np.clip(col * L_[..., None] * .92, 0, 1)).astype(f32)          # soft trodden ground, fine grit catching the green light; the brightness is the original's
    if stakes:
        x = int(stakes[0]); cs = src[63:71, x - 4:x + 6].reshape(-1, 3).astype(int); cs = cs[(cs[:, 2] >= cs[:, 0]) if n != 39 else (cs[:, 1] > cs[:, 0] * 1.7)]; cs = np.unique(cs[cs.sum(1) > 20], axis=0); cs = cs[np.argsort(cs.sum(1))]; R = ramp_of([tuple(q) for q in cs]); st = src[57:62, x].astype(int); st = st[np.argmax(st.sum(1))] / 255.; ids = {38: ('042e', '042f'), 39: ('0430', '0431'), 40: ('0432', '0433')}[n]
        for k, x in enumerate(stakes): skull(o, x, 66.4, k == 1, R, st)
        for s in ids: spr['sprite_' + s] = (skull_sheet(R, st), None)
    for s, x, k in doors: spr['sprite_' + s] = (slab(web, n, s, 6, 11 + k), None)
    if n == 38: spr['sprite_2729'] = (gleam(web, 38, '2729', 5), None)
    if n == 41:                                         # the dragon's eye and the fire are painted over the same cave, frame by frame
        with ProcessPoolExecutor(5) as ex:
            J = {nm: [ex.submit(over, web, nm, k, f, at, rgb) for f in range(k)] for nm, k, at in (('0434', 6, (71, 95)), ('0435', 4, (35, 65)), ('046a', 4, (42, 127)))}
            for nm, js in J.items(): spr['sprite_' + nm] = (np.concatenate([q.result() for q in js], 1), None)
    finish(None, web, n, o, spr, light=dict(ambient=.86, lights=[]))
if __name__ == '__main__': main()
