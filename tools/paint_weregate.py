#!/usr/bin/env python3
"""Usage: paint_weregate.py <web_dir>    Paints Room 15 (Weregate): the overgrown gateway between two stone gargoyles, the dead tree, the ruined wall."""
from town_kit import *
from gate_things import gates, curve
from statue_things import old_guardians
# the hanging vines: points and thickness; every one starts inside the leaves above and ends in a free tip or in another vine (last number 1)
VINES = (([(111.6, 35.4), (113.6, 36.4), (114.5, 39), (114.6, 43), (114.4, 51)], .9, 0), ([(112.6, 34.6), (115.4, 35.2), (117.2, 38), (118.2, 43), (120.4, 47.6), (122.4, 46.8), (123.4, 42.6)], .8, 1), ([(123.6, 26), (123.2, 42), (123.5, 56)], 1.1, 0), ([(131.4, 25), (131.6, 44.4)], .9, 0), ([(135.8, 23), (136.4, 40), (136.8, 54), (138.6, 64), (141.2, 70), (144.4, 74.6)], 1.45, 1), ([(138.6, 29), (140.8, 33.4), (141.2, 42), (140.0, 54), (139.6, 62), (141.4, 70)], 1.0, 1),
    ([(146, 29.6), (143.4, 32), (142.9, 38), (142.8, 46), (142.3, 56), (142.2, 66), (144.0, 73.6), (147.4, 77.4), (151, 78.2), (155.2, 76.4), (158.8, 71.4), (161.2, 64), (162.8, 56), (164.0, 47), (165.4, 40)], 1.55, 1), ([(150.8, 25.6), (150.6, 38), (150.4, 53)], 1.05, 0), ([(145.3, 75.4), (145.5, 84)], .85, 0), ([(160.3, 67), (160.5, 86)], .95, 0))
def main():
    from paint_rooms import original
    web = sys.argv[1]; rgb = original(web, 15)[1]; a = rgb.astype(int); r, g, bl = a[..., 0], a[..., 1], a[..., 2]; yy, xx = np.mgrid[0:192, 0:320]; box = lambda x0, y0, x1, y1: (xx >= x0) & (xx < x1) & (yy >= y0) & (yy < y1); sat = a.max(-1) - a.min(-1); y0 = lum_(rgb.astype(f32) / 255); gr = (g > r * 1.08) & (g > bl + 14); grey = (sat < 10) & (y0 > .08); brown = (r > g * 1.1) & (r > bl + 20)
    o = np.zeros((H, W, 3), f32) + V(.004, .004, .004); line = np.interp(np.arange(320), (0, 16, 62, 106.4, 107, 112, 120, 136, 150, 165, 200, 300, 306), (141, 137, 137, 141, 123, 119.6, 117.8, 117.8, 121.6, 126, 130, 130, 124)); ground = (yy > line[None]) & (y0 > .03); ground = (blur(ground.astype(f32), .9) > .4) & (yy > line[None] - 1)
    # ---- the dead tree
    tr = brown & (xx < 62) & (yy < 138); tr = blur(tr.astype(f32), .5) > .4; tinted(o, rgb, tr, 'v', .20, .50, 1.1, 1, gain=1.05, relief=1.5)
    # ---- the ruined wall: stones with moss in the joints
    W_ = hulls(segments(rgb, grey & (xx > 220) & (yy < 122), 26, 7, 5), -.02); mossy = gr & box(228, 64, 282, 120); b = Brush(); m = up(blur((mossy | grey & box(228, 64, 282, 120)).astype(f32), 1.0)); gw = V(.045, .135, .035) * (1 + .35 * grain(3, 1.2, 2.6))[..., None]; k = sm(m, .4, .7)[..., None] * .7; o = (o * (1 - k) + gw * k).astype(f32); carved(o, W_, field(rgb, gr, 1.0), GREY, seed=1, gap=.02, round_=2.3, wob=.34, relief=1.1, bed=.07, gain=1.35)
    # ---- ground
    clean = rgb.copy(); w = (ground & ~grey & (y0 > .03)).astype(f32); fc = np.stack([blur(rgb[..., j].astype(f32) * w, 1.6) / (blur(w, 1.6) + 1e-3) for j in range(3)], -1); clean = np.where((ground & (w == 0))[..., None], fc, rgb).astype(f32); clean = .55 * clean + .45 * np.stack([blur(np.where(ground, clean[..., j], 0).astype(f32), 5) / (blur(ground.astype(f32), 5) + 1e-3) for j in range(3)], -1); o = earth(o, clean, ground, 10, lambda x, y: .10 * sm(y, 135, 175), 1.0, 1.12); grass = gr & ground; o = turf(o, rgb, grass, 3, (.6, 1.8), 3, 1.15)
    # ---- ivy: first the shade behind it, then leaf by leaf
    G1 = box(70, 54, 108, 141); G2 = box(187, 43, 224, 128); st = grey & (G1 | G2); st = opened(st, 1) | st & (blur(st.astype(f32), 1.0) > .55); leaf = gr & ~ground; vine = leaf & box(113, 32, 165, 88) & ~((yy < 33) | box(116, 14, 136, 32) | box(150, 21, 165, 52) & (yy < 48) & (xx > 152)); mm = up(blur(leaf.astype(f32), 1.2)); hues = ((.045, .300, .055), (.260, .385, .035)); under(o, [(72, 60), (108, 60), (108, 138), (72, 138)], .3, 3)
    lv, vl = ivy(rgb, leaf & ~vine, 15, (.80, 1.40), 1.0, hues, .62, 1.05, 82), ivy(rgb, vine, 16, (.40, .75), 5.0, hues, .5, 1.0, 82)
    def green(o):
        """everything that hangs before the gate: vines in one piece from the leaves above to their tips, then the leaves"""
        b = Brush()
        for v, th, joined in VINES:
            P = np.array(curve(v)); t = np.linspace(0, 1, len(P)); w_ = th * (1 - .12 * t) if joined else th * (1 - .55 * t ** 3)
            for k, col, dx in ((1.0, V(.018, .046, .010), 0), (.74, V(.085, .165, .030), 0), (.30, V(.215, .320, .070), -.2)):
                for p, q, z in zip(P, P[1:], w_): b.line([(p[0] + dx * th, p[1]), (q[0] + dx * th, q[1])], z * k + (.22 if k == 1 else 0), col); b.oval(q[0] + dx * th, q[1], z * k * .5, z * k * .5, col)
        return lv(vl(b.onto(o), .12), .55)
    veil = green(np.zeros((H, W, 3), f32)); gain = np.clip(green(np.ones((H, W, 3), f32)) - veil, 0, 1); o = green((o + V(.006, .022, .006) * (sm(mm, .15, .6) * (1 - up(blur(vine.astype(f32), 2.0))))[..., None]).astype(f32))
    # ---- the gargoyles and their plinths
    o, body = old_guardians(o, rgb, st, gr); body = body[::Q, ::Q] > .5; over = leaf & grow(st | body, 1) & ~shrink(st | body, 1) & ~box(84, 70, 100, 84) & ~box(200, 60, 215, 74); o = ivy(rgb, over, 18, (.6, 1.0), 1.6, hues, .62, 1.0, 82)(o, .4)
    red = (r > 120) & (g < 70) & (yy > 120); flowers(o, rgb, red, 5, (.7, 1.1))
    finish(None, web, 15, o, {'sprite_271e': (gates(rgb, web, veil, gain), None), 'sprite_0469': (small(web, 15, '0469', 28, .0), None)}, light=dict(ambient=.84, lights=[[160, 140, 120, .16]]))
if __name__ == '__main__': main()
