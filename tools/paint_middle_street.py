#!/usr/bin/env python3
"""Usage: paint_middle_street.py <web_dir> [--trace out.png]    Paints Room 14 (Middle Street): the great doors between fluted columns, the ruined wall behind black leaves. The stones are traced from the original's own pixels."""
from yard_kit import *
from paint_castle_gate import OCH
QW = [(14, 35, 32, 49), (32.6, 35, 50.2, 49), (51, 36, 64.6, 41.4), (51, 41.6, 64.6, 48.6), (14, 50.4, 37.3, 64), (37.9, 50, 62.4, 63.8), (0, 64.6, 20.6, 80), (21.2, 64.8, 50.1, 80), (50.9, 65, 57.4, 76.4), (57.6, 65, 65, 76.4), (8.2, 80.8, 33.2, 94.4), (33.8, 80.6, 54.4, 94.4), (54.8, 80, 65, 94.4), (0, 95.6, 20.2, 109), (23.4, 95.6, 46.4, 107), (47, 95.6, 65, 108), (14, 112.4, 27, 123),
    (209.6, 41.6, 216.6, 53.2), (208.4, 53.8, 216.6, 65), (195, 66, 205.2, 77.2), (205.8, 66, 216.6, 77.2), (196.6, 77.8, 213.4, 88.2), (213.8, 77.8, 216.6, 88.2), (243, 36.8, 251, 43.2), (243, 43.8, 244.6, 54.2), (244.8, 43.8, 260.2, 54.2), (260.6, 43.8, 279.4, 54.6), (279.8, 46, 295.2, 55), (295.6, 50, 306, 55.4), (243, 54.8, 252.4, 66.2), (252.8, 54.8, 270.4, 66.2), (270.8, 55.4, 287.4, 66.2), (288.6, 55.4, 303.4, 66.2), (304.6, 56.6, 317, 66.2), (243, 66.6, 246.4, 77.4), (279.8, 66.6, 295.2, 76.4), (295.6, 66.6, 308.4, 75.6), (309.8, 66.6, 319, 75.4), (243, 77.8, 246.4, 88), (279.8, 76.8, 288.4, 87.4), (290.2, 76.8, 304.4, 86.4), (305.6, 76.8, 319, 86.4), (247.6, 88.6, 263.2, 98.8), (263.6, 88, 281.2, 97.6), (282.6, 87.8, 296.4, 97.4), (297.8, 86.8, 310.4, 96.6), (311.4, 86.8, 319, 95), (258.6, 99.2, 274.4, 107.6), (277, 98.4, 289, 107.4), (290.8, 97.8, 304.4, 107.4), (304.8, 97.6, 312, 106)]
def main():
    from paint_rooms import original
    from sprite_finish import sheet
    web = sys.argv[1]; rgb = original(web, 14)[1]; a = rgb.astype(int); yy, xx = np.mgrid[0:192, 0:320]; grey = (a.max(-1) - a.min(-1) < 14); lit = a.max(-1) > 18; gr = (a[..., 1] > a[..., 0] * 1.12 + 4) & (a[..., 1] > a[..., 2] * 1.5 + 6); brown = lit & ~gr & (a[..., 0] > a[..., 2] + 18)
    sign = (xx >= 247) & (xx < 279) & (yy >= 67) & (yy < 88); B1 = (xx >= 64) & (xx < 105) & (yy > 100) & (yy < 132); B2 = (xx >= 210) & (xx < 251) & (yy > 93) & (yy < 121)
    ar = grey & ((xx < 65) | (xx > 242) | (xx > 193) & (xx < 217)) & (yy < 125) & ~sign & ~B1 & ~B2; W_ = hulls(segments(rgb, ar, 30, 12, 8), .02); mid = lambda p: np.mean(p, 0); W_ = [p for p in W_ if mid(p)[1] < 34 or mid(p)[0] < 8 and mid(p)[1] < 80 or mid(p)[0] > 304 and mid(p)[1] < 45 or 193 < mid(p)[0] < 217 and (mid(p)[1] > 88 or mid(p)[1] < 41.6)] + [[(u, v), (w, v), (w, z), (u, z)] for u, v, w, z in QW]; peb = grey & (yy > 150) & (xx < 100); P = hulls(segments(rgb, peb, 40, 6, 4), .0)
    QB = [[(92.6, u), (102.4, u), (102.4, v), (92.6, v)] for u, v in ((22, 36), (36, 50.4), (50.4, 65), (65, 79.4), (79.4, 93.4), (93.4, 108))]
    if '--trace' in sys.argv: return show(rgb, W_ + P + QB, sys.argv[sys.argv.index('--trace') + 1], (0, 0, 320, 176), 6)
    li = field(rgb, gr | brown | sign, 1.4); o = np.zeros((H, W, 3), f32) + V(.006, .006, .006); carved(o, W_, li, GREY, seed=1, gap=.30, round_=2.4, wob=.26); carved(o, QB, li, GREY, seed=2, gap=.45)
    # the tablet with its red writing
    carved(o, [[(247, 66.6), (279.4, 66.6), (279.4, 88.4), (247, 88.4)]], li * 0 + .40, GREY, seed=5, gap=.30, rough=.45); import hand_letters as hl
    def cut_(t, w, sd):      # letters cut into the stone long ago: dark in the cut, the lower edge catching the light
        a = hl.ink(t, w, sd, .16); up_ = np.roll(a, (2, 2), (0, 1)); wear = .82 + .18 * sm(tex(N2, GX / 18, GY / 14, 1.), -.8, .4); o[:] = o * (1 - .80 * a * wear)[..., None]; e = np.clip(up_ - a, 0, 1); o[:] = np.clip(o + (.16 * e * wear)[..., None], 0, 1)
    cut_(hl.strokes('THE', 250.4, 73.0, 2.7, 5.6, .30, seed=3), .42, 1); cut_(hl.strokes('TOWN', 250.2, 84.2, 5.6, 12.4, .34, seed=4), .62, 2); cut_(hl.strokes('HALL', 265.6, 84.2, 5.6, 10.4, .34, seed=5), .62, 3)
    daub = hl.strokes('Selena', 250.2, 79.6, 6.4, 14.8, .26, -.10, 6, .05) + hl.strokes('out', 267.2, 78.8, 6.2, 8.4, .26, -.12, 7, .05); a_ = hl.ink(daub, .62, 8, .38); run = Brush()      # painted across it in haste, with a run or two
    for x_, y0_, y1_ in ((251.4, 79.2, 81.6), (270.9, 78.4, 81.8)): run.line([(x_, y0_), (x_ + .1, y1_)], .26, V(1, 1, 1))
    a_ = np.maximum(a_, np.asarray(run.im, f32)[..., 3] / 255 * .8); dry = .60 + .36 * sm(tex(N3, GX / 9, GY / 6, 1.), -.9, .3); a_ = (a_ * dry)[..., None]; o = (o * (1 - a_) + V(.50, .045, .040) * (.55 + 1.1 * lum_(o))[..., None] * a_).astype(f32)
    # shafts
    for x0, x1, y1, s in ((65, 68, 101, 1), (69, 93, 104, 2), (102, 115, 122, 3), (217, 220, 92, 4), (221, 243, 96, 5), (179, 187, 114, 6), (188, 193, 114, 7)): fluted(o, rgb, x0, x1, 0 if x0 not in (102, 179, 188) else {102: 30, 179: 76, 188: 70}[x0], y1, GREY, s, 1.0, 3.0)
    o *= (1 - .5 * np.exp(-((GX - 116) / 1.0) ** 2) * (GY < 118))[..., None]
    # the gates: boards run on into the dark; the left one has the wicket cut into it
    boards(o, rgb, [(115.2, 24), (148.4, 24), (148.4, 68), (115.2, 68)], (118.5, 124.5, 130.5, 136.5, 142.5), OCH, .05, 1, 1.25); boards(o, rgb, [(115.2, 67.9), (118.2, 67.9), (118.2, 118), (115.2, 118)], (110, 130), OCH, .03, 2); boards(o, rgb, [(142.4, 67.9), (148.4, 67.9), (148.4, 116), (142.4, 116)], (130, 160), OCH, .045, 3, 1.25)
    boards(o, rgb, [(148.8, 53.2), (166.2, 51.8), (166.2, 116), (148.8, 116)], (154.4, 160.4), OCH, .045, 4, 1.25); boards(o, rgb, [(166.2, 51.6), (173.0, 50.6), (173.0, 116), (166.2, 116)], (160, 172.4), OCH, .045, 5, 1.25); boards(o, rgb, [(173.0, 50.2), (177.8, 42), (177.8, 116), (173.0, 116)], (172.4, 180), OCH, .03, 6, 1.25); o *= (1 - .9 * np.exp(-((GX - 148.6) / .30) ** 2) * (GY > 24) * (GY < 116))[..., None]
    b = Brush(); b.poly([(118.2, 68), (142.4, 68), (142.4, 117), (118.2, 117)], V(.004, .004, .003)); o = b.onto(o, 1); under(o, [(115.2, 24), (148, 24), (148, 26.4), (115.2, 30)], .9, .4)
    # pieces of the broken cornice, caught by the light
    cor = grey & lit & (yy < 40 + 5 * (xx > 285)) & ((xx > 93) & (xx < 217) | (xx > 243)) & ~((xx >= 102) & (xx < 115) & (yy > 29)); tinted(o, rgb, cor, None, .12, .40, 1.0, 9)
    k_ = o.copy(); o = hold(o, rgb, gr | brown | (~lit & (yy > 25) & (xx > 115) & (xx < 180)), 1.6, .8, 1.8); m = (sm(GX, 114.9, 115.2) * sm(-GX, -178.4, -178.1) * sm(GY, 24, 27))[..., None]; o = o * 1.10 * (1 - m) + k_ * m
    # black leaves over the wall: only where the original is wide black
    wall_ = ((xx < 115) | (xx > 178)) & (yy < 126); dark = up(blur((~lit & wall_).astype(f32), .6)); solid = black(rgb, 1) * up(blur(wall_.astype(f32), .8)); o *= (1 - .97 * np.maximum(solid, 0))[..., None]
    o = dark_leaves(o, rgb, [[(0, 0), (64, 0), (92, 9), (118, 8), (180, 0), (320, 0), (320, 56), (300, 50), (262, 40), (243, 33), (232, 30), (216, 34), (206, 66), (196, 70), (180, 46), (148, 24), (112, 29), (92, 31), (72, 24), (64, 34), (50, 34), (30, 40), (18, 52), (20, 80), (0, 92)]], 6, (1.4, 2.8))
    # the two fallen blocks
    for m, s in ((B1 & grey & lit, 1), (B2 & grey & lit, 2)): m = blur(m.astype(f32), .9) > .42; tinted(o, rgb, m & ~gr | m & gr, None, .12, .50, 1.2, s, relief=1.6)
    # road, verge, the row of small stones
    grass = gr & (((yy >= 128) & (yy < 141) & (xx < 90)) | ((yy > 104) & (yy < 119) & (xx > 256)) | (yy >= 141)); ground = (brown & (yy > 112) & ~((xx > 114) & (xx < 178) & (yy < 115)) | peb | gr & (yy > 143)); from hall_cast import grow
    ground = ~grow(~grow(ground, 1), 1) & (yy > 112); ground[:135, :56] = False; clean = rgb.copy(); m = grey | gr; w = (~m & ground).astype(f32); fc = np.stack([blur(rgb[..., j].astype(f32) * w, 2.5) / (blur(w, 2.5) + 1e-3) for j in range(3)], -1); clean = np.where((m & ground)[..., None], fc, rgb); cut = up(blur(lit.astype(f32), .5)); keep = o; o = earth(o, clean, ground, 10, lambda x, y: .22 * sm(y, 135, 175), 1.0, 1.14)
    b = Brush()
    for p in P: q = np.array(p); b.poly([tuple(z) for z in q + V(.5, .9)], V(.045, .025, .005), a=.8)
    o = b.onto(o, 3); carved(o, P, li * 1.7 + .05, GREY, seed=8, gap=.02, round_=1.4, bed=0, key=V(-.35, -.75, .56)); o = turf(o, rgb, grass, 3, (.7, 1.9), 3)
    leaf = (gr & ~grass) | (lit & ~grey & ~gr & (yy < 134) & ((xx < 82) | (xx > 196) & (yy > 88) & (yy < 113))); leaf &= (xx < 112) | (xx > 188); o = ivy(rgb, leaf, 14, (.75, 1.35), 1.0, ((.050, .330, .012), (.285, .420, .015)), .55, 1.0, 105)(o, .6)
    fr = black(rgb, 1) * sm(GY, 119, 123) * sm(GX, 164, 168); o = o * (1 - .98 * fr)[..., None]
    fi = lambda q, k: (sheet(f'{web}/assets/room14/sprites/{q}.png', k), None); finish(None, web, 14, o, {'sprite_0427': fi('0427', 2), 'sprite_2719': (hung([None, [(1, 2), (9, 4), (9, 46), (1, 48.9)], [(1, 1), (16, 2.6), (16, 45), (1, 48.9)], [(1, 1), (22, 1.6), (22, 45.4), (1, 48.9)], [(1, 1), (25, 1), (25, 46), (1, 48.9)]], 32, 49, OCH, lambda t, u: .13 + .30 * sm(-t, -.55, 0) + .16 * sm(u, .72, .86) * sm(-t, -1, -.3), 5, 4.6), None), 'sprite_2733': (small(web, 14, '2733', 1, .08, 2, False), None)}, light=dict(ambient=.84, lights=[[160, 130, 110, .18]]))
if __name__ == '__main__': main()
