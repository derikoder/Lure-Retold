#!/usr/bin/env python3
"""Usage: paint_kitchen.py <web_dir> [--keep file.npy]    Paints Room 43 (the kitchen) for the hand-drawn set. Notes: notes/art_direction_rooms.md. The fat, the tongs and the rats are left as they are."""
from castle_kit import *
from floor_kit import pave
STONE = ((0, (.010, .005, .001)), (.15, (.130, .058, .008)), (.34, (.262, .152, .042)), (.54, (.380, .265, .140)), (.76, (.490, .370, .245)), (1, (.625, .525, .405)))
HOOD = ((0, (.012, .008, .002)), (.3, (.175, .102, .030)), (.6, (.390, .262, .115)), (1, (.830, .650, .400)))
HOT = ((0, (.03, .005, .002)), (.25, (.230, .020, .008)), (.5, (.480, .190, .060)), (.75, (.780, .490, .280)), (1, (1.0, .90, .74)))
FLESH = ((0, (.05, .008, .004)), (.3, (.280, .070, .020)), (.6, (.560, .260, .120)), (1, (.860, .580, .390)))
MORTAR = (.080, .044, .014)
# The range is a block of its own standing in the room: a thick top course that juts out, a body set back under it, its foot well in front of the foot of the wall (y 113)
COPE, BODY, FOOT = (183.6, 293.4, 103.6, 113.4), (186.6, 284.0), 132.0
def masonry(o):
    """flat walls in the original's own bond: the back wall on the left, the chimney breast, the wall behind the range and the small stones of the range itself; only the two ends of the room stand at an angle"""
    from wall_kit import rows, wall, bed, keep_floor, more
    import castle_kit; fm = castle_kit.FLOOR = (castle_kit.FLOOR * (1 - inside((slice(None), slice(None)), [(COPE[0], 95), (COPE[1], 95), (COPE[1], COPE[3]), (BODY[1], COPE[3]), (BODY[1], FOOT), (BODY[0], FOOT), (BODY[0], COPE[3]), (COPE[0], COPE[3])], .1))).astype(f32); w = o.copy(); bed(w, [(-2, -2), (322, -2), (322, 194), (-2, 194)], MORTAR)
    wall(w, rows((-13, 2, 17.3, 33, 47.6, 64, 81.2, 96.4, 112, 127), [(44, 66, 89.5, 111, 133, 155, 170), (54, 76.5, 100, 122, 144, 166), (44, 66, 89.5, 111, 133, 155, 166), (46, 54, 76.5, 102, 122.5, 143, 165), (46, 66, 89.5, 112, 134, 141), (46, 54, 76.5, 101, 124, 141), (46, 66, 89.5, 113, 135, 141), (46, 54, 76.5, 100, 122, 130.5, 141), (46, 66, 89.5, 113, 135, 141)]), STONE, 431, MORTAR)
    wall(w, rows((-15, 1, 17, 33, 49, 65, 81, 97, 113, 129, 145), [(-12, 6, 22, 35, 46) if k % 2 else (-4, 14, 29, 41, 46) for k in range(10)], (205, 45), 46), STONE, 432, MORTAR)
    wall(w, rows((-9, 4, 17, 30, 43, 56, 69), [(298, 312, 330) if k % 2 else (298, 304, 321) for k in range(6)], (240, 58), 300) + rows((-13, 2, 17.3, 33, 48), [(262, 276, 298), (262, 287, 298), (262, 276, 298), (262, 287, 298)]), STONE, 433, MORTAR)
    for p, s_ in (([(164, -2), (262, -2), (262, 24), (164, 24)], 0), ([(141, 48), (298, 48), (298, 113.6), (141, 113.6)], 1)): bed(w, p, MORTAR)
    wall(w, rows((-8, 5.4, 20.4), [(166, 180, 198.4, 220, 237, 254, 262), (166, 181, 190.6, 210, 232.6, 251.6, 262)]), STONE, 434, MORTAR)
    wall(w, rows((41, 53, 63.2, 80.2, 95.8, 113.4), [(141, 160, 180, 200, 220, 240, 260, 280, 298), (141, 157.4, 178.6, 200, 222, 243.6, 267.4, 277.2, 298), (141, 159, 170.4, 189.3, 209.8, 221.3, 232.6, 255.3, 280, 298), (141, 158.4, 177.8, 199.6, 221, 243.4, 260, 278.3, 298), (141, 156, 168.6, 182, 200, 220, 240, 262, 284, 298)]), STONE, 435, MORTAR)
    plinth(w); return keep_floor(o, w, fm)
def plinth(w):
    """the body first, then the jutting course over it with its shadow"""
    from wall_kit import rows, wall, bed
    x0, x1, y0, y1 = COPE; u0, u1 = BODY; bed(w, [(u0, y1 - 1), (u1, y1 - 1), (u1, FOOT), (u0, FOOT)], MORTAR); k = dict(gap=.45, wob=.35, round_=3.0)
    wall(w, rows((y1, 120.3, 125.8, FOOT), [(u0, 195, 204, 212.6, 219.6, 228.4, 239.4, 250.4), (u0, 192, 201, 211.6, 216.4, 224, 234, 241.4, 250.4), (u0, 199, 208.6, 219.2, 228.6, 235, 240.6, 250.4)]) + rows((y1, 122.6, FOOT), [(250.4, 260, 277), (250.4, 260, 277)]) + rows((y1 + 1.4, FOOT), [(276.6, u1)]), STONE, 436, MORTAR, **k)
    under(w, [(u0, y1 - 1), (u1, y1 - 1), (u1, y1 + 2.0), (u0, y1 + 2.0)], .85, 1.0)
    bed(w, [(x0, y0), (x1, y0), (x1 - .6, y1), (x0 + .6, y1)], MORTAR); wall(w, rows((y0, y1), [(x0, 199.8, 210.4, 221.6, 234.2, 244, 252.5, 265.3, 275, x1)]), STONE, 437, MORTAR, lum=.92, **k)
def top(o):
    """the flat top seen from above: worn slabs whose joints run back towards the eye point, a dark line where it meets the wall, a bright worn edge in front"""
    x0, x1, y0, _ = COPE; back = 96.6; q = [(x0 + 4.4, back), (284.2, back), (x1, y0 + .5), (x0, y0 + .5)]; c, x, y = win(x0 - 1, back - 1, x1 + 1, y0 + 2); t = np.clip((y - back) / (y0 - back), 0, 1); n1, n3 = tex(N1, x / 22, y / 7, 1.0), tex(N3, x / 22, y / 14, 1.0)
    under(o, [(x0 + 3, 94.2), (x1 - 5, 94.2), (x1 - 5, 97.4), (x0 + 3, 97.4)], .92, .55); L = (.50 + .20 * t + .07 * n1 + .07 * n3) * (.72 + .55 * sm(x, 196, 256)) * (1 - .80 * np.exp(-((y - back) / 1.1) ** 2)); b = Brush()
    for xb, xf in ((206, 204), (219, 218.4), (237, 238.4), (272, 277.4)): b.line([(xb, back), (xf, y0)], .5, V(1, 1, 1))
    j = np.asarray(b.im, f32)[..., 3][c] / 255; e = Brush(); e.line([(284.2, back), (x1 + .4, y0 + .5)], 1.5, V(.02, .011, .004)); o = e.onto(o, 1.4).astype(f32); lay(o, c, ramp(L, STONE) * (1 - .62 * j)[..., None], inside(c, q, .15)); b = Brush(); b.line([(x0 + .6, y0 + .3), (x1 - .4, y0 + .3)], .75, ramp(np.array(.88), STONE)); return b.onto(o, 1.2).astype(f32)
def stand_out(o):
    """what makes the range a block in front of the wall, as the original has it: black beside it and under it, its own light strongest at the fire and dying away down to the left"""
    x0, x1, y0, y1 = COPE; u0, u1 = BODY; X, Y = GX, GY; body = inside((slice(None), slice(None)), [(x0, 96), (x1, 96), (x1, y1), (u1, y1), (u1, FOOT), (u0, FOOT), (u0, y1), (x0, y1)], .1)
    post = sm(X, 153.2, 153.6) * (1 - sm(X, 157.6, 158.0)); beside = sm(X, 138, 158) * (1 - body) * (1 - post) * np.where(Y < FOOT, X < 240, 1 - sm(X, u0 - 4, u0 + 26)) * sm(Y, 95.6, 104) * (1 - sm(Y, 137, 146)); right = (1 - body) * (X >= 240) * sm(X, u1 - .2, u1 + .2) * (1 - sm(X, 296.6, 297.6)) * sm(Y, 111, 114) * (1 - sm(Y, 132.4, 139))
    lit_from = np.interp(X, (184, 200, 230, 252, 268, 290), (146, 144.5, 141, 136.6, 135.4, 137)); foot = (1 - body) * (Y >= FOOT - .2) * sm(X, u0 - 14, u0 + 2) * (1 - sm(X, u1 + 2, 298)) * (1 - sm(Y, lit_from - 4.5, lit_from + 1.5))
    fade = body * (Y > y0) * (1 - sm(X - (x0 - 4 + (Y - y0) * .85), 0, 27)) * .80; low = body * sm(Y, 125, FOOT) * .30
    k = (1 - .93 * np.maximum(beside, foot)) * (1 - .90 * right) * (1 - fade) * (1 - low); return (o * k[..., None]).astype(f32)
    return keep_floor(o, w, fm)
def grate(o, ph):
    """the fire behind its bars"""
    c, x, y = win(259, 113, 279, 133); a = inside(c, [(261.0, 116.2), (276.2, 116.2), (276.2, 131.6), (261.0, 131.6)], .1); h = np.clip((131.6 - y) / 15, 0, 1); em = mix(V(1.0, .93, .74), V(.40, .06, .015), sm(h + .10 * tex(N1, x / 10, y / 10 - ph * 3, 1.0), .05, .75)[..., None]); lay(o, c, em, a); t = np.full(x.shape, -1., f32)
    for fx, w, hh, sd in ((263.4, 4.2, 13, 1), (268.6, 4.8, 15, 2.3), (273.8, 4.2, 12, 3.1), (266, 3.6, 9, 4.2), (271.4, 3.6, 10, 5.4)): t = np.maximum(t, tongue(x, y, fx, 131.8, w, hh, (ph + sd * .31) % 1, sd))
    f, fa = fire_colour(t); lay(o, c, f, fa * a); b = Brush()
    for xx in (266.0, 271.3): b.line([(xx, 115.4), (xx, 132)], 1.5, V(.030, .016, .010)); b.line([(xx - .35, 116), (xx - .35, 131.6)], .35, V(.52, .23, .09))
    b.line([(260.0, 115.4), (277.0, 115.4)], 1.3, V(.10, .085, .07)); b.line([(260, 115), (277, 115)], .35, V(.45, .40, .33)); b.line([(260.4, 115.4), (260.4, 132)], 1.1, V(.08, .06, .045)); b.line([(276.7, 115.4), (276.7, 132)], .9, V(.08, .06, .045)); b.line([(260, 131.9), (277, 131.9)], .7, V(.06, .035, .02)); return b.onto(o).astype(f32)
def brew(o, ph):
    """the green stew in the pot, bubbling"""
    c, x, y = win(248, 77, 273, 88); e = ((x - 260.3) / 8.6) ** 2 + ((y - 82) / 2.35) ** 2; w = tex(N1, x / 30 + np.cos(ph * 6.283) * .1, y / 9 + np.sin(ph * 6.283) * .1, 1.2); lay(o, c, ramp(.52 + .16 * w - .22 * (y - 82) / 2.4, ((0, (.02, .06, .02)), (.4, (.110, .330, .085)), (.7, (.250, .560, .210)), (1, (.60, .84, .48)))), sm(1.0 - e, 0, .15)); b = Brush()
    for k, (bx, by) in enumerate(((255.2, 82.2), (258.6, 81.2), (262.4, 82.8), (265.4, 81.6), (260.2, 83.2))):
        t = (ph + k * .37) % 1; r = .35 + 1.0 * t
        if t < .8: b.oval(bx, by - .3 * t, r, r * .72, V(.055, .20, .045)); b.oval(bx, by - .3 * t, r * .8, r * .55, V(.24, .55, .19)); b.oval(bx - r * .25, by - .3 * t - r * .2, r * .28, r * .2, V(.80, .95, .70))
        else: b.oval(bx, by, r * 1.1, r * .55, V(.45, .74, .36), w=.2)
    return b.onto(o).astype(f32)
from kitchen_things import *
INNER = [(297.5, 90.4), (297.6, 79.4), (298.7, 73.6), (300.8, 70.4), (303.4, 69.2), (306, 69.4), (309.4, 72.2), (312.8, 77), (315.2, 83), (316, 90.4)]
OUTER = [(294.2, 90.4), (294.2, 78.6), (294.9, 71), (297.2, 65), (301.6, 62.2), (306.4, 62.4), (311.2, 65.2), (316, 70.6), (319.6, 78), (320.6, 90)]
DOOR = INNER + [(316, 153.4), (308.6, 148.6), (302.4, 146.6), (297.5, 138.4)]                 # the flags of the kitchen run on over the sill
def door_side(o):
    from wall_kit import reveal
    return reveal(o, DOOR, [INNER[3], INNER[2], INNER[1], INNER[0], (297.5, 138.4)], 13.0, (69.2, 75.4, 89.4, 110.4, 128.4, 138.0), STONE, 438, MORTAR, light=.95, foot=138.0, tint=(1.0, .80, .52))
def things(o, rgb):
    # the way through on the right: a round-headed opening, the dark behind it, a plank door standing open inside
    # the far side of the doorway is the thickness of the wall (door_side); no door leaf: the original has none
    b = Brush(); b.poly([(284.6, 95.8), (298, 95.8), (298, 113.4), (293.6, 113.4), (293.6, 104)], V(*MORTAR) * .6); b.poly([(305.6, 60.4), (311, 57), (316.4, 55.2), (321, 55.2), (321, 91), (312, 66)], V(*MORTAR) * .8); mid = V(306, 80); b.poly([tuple(mid + (V(*p) - mid) * 1.05) for p in OUTER], V(*MORTAR) * .8); b.poly(DOOR, V(.010, .006, .003)); o = b.onto(o, 1).astype(f32)
    blocks(o, [[OUTER[k], OUTER[k + 1], INNER[k + 1], INNER[k]] for k in range(len(INNER) - 1)], (.80, .85, .95, 1.05, 1.15, 1.15, 1.1, 1.05, 1.0), 21, STONE, gap=.30, bed=.07)
    blocks(o, [[(306.6, 60.6), (311.6, 57.8), (316.4, 56.2), (320, 56.4), (320, 68.6), (316.8, 69.2), (311.6, 63.6)]], 1.05, 23, STONE); blocks(o, [[(286.2, 90.8), (297.4, 90.2), (297.4, 109.8), (294.6, 107.8), (285.2, 97.6)], [(277.4, 116.4), (283.6, 116.4), (283.6, 131.8), (277.4, 131.8)]], (1.1, 1.25), 25, STONE)
    ys_ = np.array([90.4, 111, 125, 140, 152, 163]); blocks(o, [[(316, a), (321, a - 1), (321, b_ - 1), (316, b_)] for a, b_ in zip(ys_, ys_[1:])], (1.0, 1.05, 1.0, 1.0, .9), 26, STONE, bed=.05)
    # the jamb of the cellar door on the left
    blocks(o, [[(7.2, 68), (12.0, 68), (12.0, 85.6), (7.2, 85.6)], [(12.2, 73.6), (26.6, 73.6), (26.6, 94), (12.2, 94)], [(7.2, 86), (12, 86), (12, 95), (7.2, 95)], [(7, 95.6), (18.2, 95.6), (18.2, 105), (7, 105)], [(18.6, 95.6), (28, 95.6), (28, 116), (18.6, 116)], [(9.4, 105.6), (18.2, 105.6), (18.2, 116), (9.4, 116)], [(7.2, 116.6), (12, 116.6), (12, 137.4), (7.2, 137.4)], [(12.4, 116.6), (27, 116.6), (27, 137.4), (12.4, 137.4)], [(12.6, 60), (25.8, 60), (25.8, 73), (12.6, 73)]], (.7, 1, .8, .9, .9, .85, .8, 1, .5), 27, STONE, bed=.05)
    # the hood: smoked plaster over the fire, its shelf a great beam, and the post that carries it
    c, x, y = win(126, 18, 302, 56); a = inside(c, [(129, 50), (152, 21), (268, 21), (297.4, 50)]); sm_ = tex(N1, x / 60, y / 12, 1.0) * .5 + tex(N3, x / 26, y / 9, 1.0) * .5; L = (.42 + .14 * tex(N1, x / 40, y / 26, 1.0) + .17 * sm_ + .10 * tex(N2, x / 8, y / 40, 1.0)) * (1 - .55 * sm(y, 32, 48)); lay(o, c, pc.kuwahara(ramp(L, HOOD).astype(f32), 2), a); under(o, [(128, 54), (299, 54), (299, 58), (128, 58)], .75, .8); beam(o, (126.6, 51.0), (299.2, 51.0), 6.4, 6.2, HOOD, 31, 1.25, -1, .20); b = Brush()
    for x0 in (177.4, 209, 239.8, 281): b.line([(x0, 49.6), (x0 + .3, 53.6)], .45, V(.10, .065, .02))
    b.oval(239.9, 51.6, .8, .8, V(.05, .03, .01)); o = b.onto(o).astype(f32); under(o, [(155, 54), (161, 54), (161, 138), (155, 138)], .6, 1.0); beam(o, (130, 57.0), (154, 57.4), 2.2, 2.4, HOOD, 32, .8, -1, .1); beam(o, (133, 60.4), (154, 60.4), 1.6, 1.8, HOOD, 33, .6, -1, .1); timber(o, (153.6, 157.8), (153.6, 157.4), 54, 138.6, TAN, 34, 1, None, 1.7, .14, (.10, .45))
    p = [(156.8, 77), (158, 70), (160.6, 64), (164.4, 58.8), (170.4, 54.4)]; b = Brush(); b.line(p, 2.0, V(.05, .03, .012)); b.line(p, 1.4, V(.30, .20, .09)); b.line([(x - .35, y - .2) for x, y in p], .45, V(.56, .43, .24)); o = b.onto(o).astype(f32)
    # the top of the range
    o = top(o)
    # what hangs on the wall and stands on the range
    sh = lambda o, d, dx=.9, dy=.9: shadow(o, d, dx, dy, .7, .55)
    def draw(z): z.line([(195.4, 63), (195.4, 86)], 2.6, V(0, 0, 0)); z.line([(222, 62), (222, 84)], 2.4, V(0, 0, 0)); z.oval(222, 82, 3, 3, V(0, 0, 0)); z.oval(230, 97, 6.4, 7, V(0, 0, 0)); z.line([(287, 58), (287, 80)], 1.6, V(0, 0, 0)); z.poly([(283, 77), (293, 77), (293, 96), (283, 96)], V(0, 0, 0))
    o = sh(o, draw).astype(f32); o = hung_tools(o)
    # the crane with its pot
    o = hob(o)
    under(o, [(256, 70), (286, 70), (286, 73), (256, 73)], .5, .8); beam(o, (285.6, 57.4), (268.6, 68.4), 2.2, 2.0, HOT, 41, .95, 1, .06); beam(o, (277, 71), (285.6, 80), 1.6, 1.6, HOT, 42, .5, 1, .06); beam(o, (256.6, 69.0), (286.4, 69.0), 3.2, 3.2, HOT, 43, .95, -1, .08); timber(o, (284.4, 287.4), (284.4, 287.4), 56, 84, HOT, 44, -1, None, .75, .08)
    o = grid_on_chain(o)
    b = Brush(); rod(b, [(260.3, 69.6), (260.3, 74.2)], 1.0, STEEL, .95); t = np.linspace(np.pi, 0, 30); rod(b, [(260.3 + 9.9 * np.cos(a), 82 - 9.0 * np.sin(a)) for a in t], .95, TAN, 1.25); o = b.onto(o).astype(f32); under(o, [(247, 86), (274, 86), (276, 102), (246, 102)], .5, 1.6)
    c, x, y = win(246, 80, 276, 104); hw = np.interp(y, (81.6, 84.2, 86, 89, 92.4, 96, 99, 101.2), (10.0, 9.4, 10.0, 11.3, 11.9, 10.7, 8.0, 3.4)); u = (x - 260.4) / hw; g = tex(N1, x / 22, y / 22, 1.0), tex(N3, x / 22, y / 22, 1.0); L = (.18 + .46 * np.exp(-((u + .30) / .42) ** 2) + .16 * np.exp(-((u - .55) / .2) ** 2)) * (1 + .12 * g[0] + .12 * g[1]) * (.55 + .45 * sm(y, 84.4, 87)); col = ramp(L, ((0, (.02, .014, .010)), (.3, (.160, .130, .100)), (.6, (.390, .340, .280)), (1, (.70, .64, .55)))); hot = sm(np.maximum(np.abs(u) * .82, (y - 87) / 14), .62, 1.02) * sm(y, 87, 95); col = mix(col, ramp(.42 + .62 * hot * (1 - .35 * np.abs(u)) + .05 * g[1], HOT), np.clip(hot * 1.3, 0, 1)[..., None]); lay(o, c, col, sm((1 - np.abs(u)) * hw, 0, .3) * sm(y - 81.6, 0, .3) * sm(101.4 - y, 0, .3))
    b = Brush(); b.oval(260.3, 82.0, 10.3, 3.0, V(.42, .37, .30)); b.oval(260.3, 82.2, 9.2, 2.5, V(.045, .06, .03)); t = np.linspace(3.5, 5.9, 20); b.line([(260.3 + 10 * np.cos(a), 82 + 2.8 * np.sin(a)) for a in t], .4, V(.76, .70, .60)); [b.oval(260.3 + s_ * 9.9, 82.2, .9, .9, V(.30, .26, .21)) for s_ in (-1, 1)]; o = b.onto(o).astype(f32); o = brew(o, .1)
    # bottle, covered dish, spilt bowl, plates
    keep_ = o.copy(); o = sh(o, lambda z: (z.oval(188.4, 103.8, 3.6, 1.6, V(0, 0, 0)), z.oval(199.6, 103.4, 8, 1.8, V(0, 0, 0)), z.oval(215, 104.6, 6, 1.6, V(0, 0, 0)), z.oval(230, 103, 6.8, 1.8, V(0, 0, 0))), .6, .4).astype(f32); o = stones_top(o)
    PEW = ((0, (.03, .022, .016)), (.35, (.200, .160, .115)), (.65, (.400, .350, .285)), (1, (.72, .66, .57))); 
    SL = lambda k: ramp(np.array(k), ((0, (.02, .06, .02)), (.4, (.110, .330, .085)), (.7, (.250, .560, .210)), (1, (.62, .86, .50)))); ball(o, 214.8, 100.0, 6.6, 5.0, PEW, 1.25, 7); c, x, y = win(206, 94, 224, 100.2); o[c] = keep_[c]; b = Brush(); b.oval(214.8, 100.0, 6.4, 1.65, V(.50, .44, .36)); b.oval(214.8, 100.2, 5.7, 1.3, SL(.30)); b.oval(214.8, 100.15, 5.4, 1.1, SL(.62)); b.line([(211, 99.8), (214, 99.5), (217, 99.7)], .3, SL(.80))
    run = [(219.2, 99.9), (221.0, 100.7), (221.2, 103.0), (222.0, 104.4), (225, 104.9), (229.8, 105.0), (230.6, 105.8), (228.6, 106.5), (226.4, 106.6), (226.3, 122.4), (225.6, 124.6), (224.9, 122.4), (224.8, 106.7), (221, 106.4), (219.4, 105.0), (218.9, 102.4)]; m_ = np.mean(run, 0); b.poly(run, SL(.44)); inn = [(219.6, 100.3), (220.6, 101.0), (220.8, 103.2), (221.7, 104.8), (225, 105.3), (229.6, 105.4), (229.8, 105.8), (226.1, 106.2), (225.95, 122.2), (225.55, 123.6), (225.2, 122.2), (225.1, 106.3), (221.2, 106.0), (219.8, 104.8), (219.3, 102.4)]; b.poly(inn, SL(.60)); b.line([(220.1, 101.2), (220.3, 103.4), (221.4, 105.2)], .35, SL(.78)); b.line([(222.4, 105.4), (228.4, 105.6)], .3, SL(.76)); b.line([(225.4, 107.4), (225.4, 121.4)], .28, SL(.76)); b.oval(225.6, 123.3, .8, 1.15, SL(.62)); b.oval(225.4, 123.0, .25, .35, SL(.80)); o = b.onto(o).astype(f32)
    o = plates(o)
    # tools hanging along the front of the range
    o = sh(o, lambda z: (z.line([(214.4, 116), (214.4, 122)], 1.4, V(0, 0, 0)), z.oval(231, 124.6, 4.6, 4.4, V(0, 0, 0)), z.poly([(242, 122), (251.6, 122), (251.6, 129), (242, 129)], V(0, 0, 0))), .8, .7).astype(f32); o = front_tools(o)
    # the butcher's table and what lies on it
    under(o, [(50, 111), (126, 111), (122, 128), (52, 129)], .72, 2.4)
    for (x0, x1, y1, l) in ((66.4, 70.8, 117, .55), (120.6, 125, 117, .95)): timber(o, (x0, x1), (x0, x1), 109, y1, RED, int(x0), -1, None, l, .12)
    TAB = ((0, (.020, .002, .001)), (.22, (.200, .010, .006)), (.45, (.330, .090, .020)), (.70, (.540, .270, .130)), (1, (.800, .540, .350)))
    c, x, y = win(46, 97, 134, 112); a = inside(c, [(57.4, 99.4), (130.2, 99.4), (125.0, 107.6), (49.4, 107.6)], .1); t = (y - 99.4) / 8.2; f = t * 4; k = np.floor(f); fr = np.minimum(f - k, 1 - f + k); L = (.24 + .30 * sm(x, 60, 128)) * (.8 + .4 * hash1(k.astype(int) + 5, 93)) * (1 + .20 * tex(N3, t * 3 + k, x / 90, 1.0) + .1 * tex(N1, x / 22, y / 22, 1.0)) * (.3 + .7 * sm(fr, .02, .14)); lay(o, c, ramp(L, TAB), a); beam(o, (49, 109.0), (125.2, 109.0), 3.6, 3.6, TAB, 52, 1.0, -1, .10)
    c, x, y = win(122, 98, 132, 112); lay(o, c, ramp(.62 * (1 + .15 * tex(N3, x / 22, y / 22, 1.0)), TAB), inside(c, [(125, 107.4), (130.2, 99.4), (130.2, 103), (125.2, 110.8)], .1))
    for (x0, x1, l) in ((53.6, 58.2, .75), (112.4, 117.2, 1.05)): timber(o, (x0, x1), (x0 + .1, x1 - .1), 110.6, 127.8, TAB, int(x0), -1, None, l, .14)
    b = Brush(); b.oval(77, 101.3, 6.3, 2.1, V(.22, .13, .055)); b.oval(77, 101.5, 5.0, 1.5, V(.06, .025, .012)); o = b.onto(o).astype(f32); return meat(o, rgb)
def main():
    from paint_rooms import original
    web = sys.argv[1]; rgb = original(web, 43)[1]
    def make():
        s = Hall(205, 45, 2.3, 113, -70, (46, (8, 150)), (312, (346, 137)), [(262, 112, 3.0, 5.2), (120, 60, 3.2, 3.0)], 430, (.50, .60, .55, .95)); s.floorM = Courses(1, 14, .42, .62, .50, .95, -9, 9, 439, gap=.012, rad=.06, warp=.05); return masonry_room(s, STONE, STONE)
    o = pave(masonry(base(make)), web, 43, np.zeros((192, 320), bool), tone=(1.0, .66, .30), wide=7, low=163); o = things(o, rgb); G0 = o.copy(); o = relight(rgb, o); import castle_kit; pool = np.exp(-((GX - 266) / 58) ** 2 - (np.maximum(GY - 130, 0) / 30) ** 2) * castle_kit.FLOOR; o = np.clip(o * (1 + pool[..., None] * V(.62, .42, .16)), 0, 1).astype(f32); o = o * (sm(GY, 0, 5) * .5 + .5)[..., None] * sm(GY, 166, 161)[..., None]
    c, x, y = win(182, 58, 293, 130); o[c] = mix(o[c], np.clip(G0[c] * np.clip(lum_(blur(o[c], 40)) / (lum_(blur(G0[c], 40)) + 1e-3), .5, 1.3)[..., None], 0, 1), .35); o = door_side(stand_out(o)); o = grate(o, 0.); n = 'sprite_'
    fire = np.concatenate([pulse(grate(o.copy(), k / 8), 253, 113, 35, 41, q) for k, q in enumerate(1 + 1.0 * (flicker(web, 43, '0447', 8, 35) - 1))], 1); pot = np.concatenate([pulse(o, 240, 89, 41, 17, q) for q in 1 + .9 * (flicker(web, 43, '0448', 8, 41) - 1)], 1); stew = np.concatenate([crop(brew(o.copy(), k / 8), 250, 77, 21, 8) for k in range(8)], 1)
    al = lambda a: np.dstack([a, np.ones(a.shape[:2] + (1,), f32)]); finish_plain(None, web, 43, o, {n + '0447': (al(fire), (0, 0, 35, 41)), n + '0448': (al(pot), (0, 0, 41, 17)), n + '0449': (al(stew), (-3, -1, 21, 8))}, lambda z: z, dict(ambient=.44, lights=[[268, 124, 90, .60], [120, 90, 110, .22]])); glow(web, 43, o, 268, 122, 80, .30, [1095], (1.2, .92, .65)); from sprite_finish import sheet
    for k in ('045e', '045f'): a = sheet(f'{web}/assets/room43/sprites/{k}.png', 9); a[..., :3] *= .55; png(f'{web}/handdrawn/room43/{n}{k}.png', a)
if __name__ == '__main__': main()
