#!/usr/bin/env python3
"""Usage: paint_passage.py <web_dir> [--keep file.npy]    Paints Room 44 (the passage) for the hand-drawn set. Notes: notes/art_direction_rooms.md. The prisoner's sheet (03f2) belongs to sprite_finish.py."""
from castle_kit import *
from floor_kit import pave
from paint_gate import cut
from yard_kit import carved
YY, XX = np.mgrid[0:192, 0:320]
STONE = ((0, (.012, .007, .003)), (.15, (.135, .062, .020)), (.32, (.255, .178, .085)), (.52, (.370, .305, .270)), (.74, (.500, .440, .425)), (1, (.700, .680, .650)))
FLAG = ((0, (.014, .005, .003)), (.15, (.150, .050, .022)), (.32, (.260, .165, .090)), (.52, (.375, .305, .275)), (.74, (.500, .435, .420)), (1, (.680, .640, .615)))
WAX = ((0, (.03, .004, .001)), (.3, (.300, .030, .006)), (.55, (.560, .210, .010)), (.8, (.860, .520, .030)), (1, (1.0, .84, .20)))
CLOTH = ((0, (.05, .006, .003)), (.25, (.235, .020, .010)), (.5, (.480, .230, .100)), (.75, (.740, .500, .330)), (1, (.900, .740, .580)))
OUT_ = [(120, 193), (120, 178), (120, 162), (120, 146), (120, 130), (120, 114), (125.0, 100), (133.6, 92.6), (145.4, 90), (157.4, 92), (168.4, 97.8), (178.0, 106.4), (183.2, 118.6), (184, 126), (184, 140), (184, 154), (184, 167), (184, 180), (184, 193)]
IN_ = [(131, 193), (131, 178), (131, 162), (131, 146), (131, 131), (131.6, 119), (134.4, 111.4), (139.4, 106.6), (146.6, 104.6), (153.2, 106), (159.6, 110.4), (164.2, 116.6), (166.2, 124), (166.6, 128), (166.6, 141), (166.6, 155), (166.6, 168), (166.6, 181), (166.6, 193)]
# The planes of the room, measured on the original: a flat piece of wall behind the curtain, a round pier, and two side walls set at an angle.
PIER = (162.0, 34.0, 60.0)                                             # middle, radius, eye level
PIER_BEDS = (12.6, 23.2, 38, 54, 68, 81.2, 94.6, 107, 121.5, 127)
LEFT_VP, RIGHT_VP = (360, 47), (-300, 45)                              # where the courses of the side walls meet
def to(vp, x0, y0): return lambda x: vp[1] + (y0 - vp[1]) * (x - vp[0]) / (x0 - vp[0])
def rows(beds, joints, vp=None, x0=0):
    """the stones of a flat wall: beds are heights at x0 and run to the vanishing point; the upright joints stand upright"""
    f = [to(vp, x0, y) if vp else (lambda x, y=y: y) for y in beds]; return [[(a, u(a)), (b, u(b)), (b, v(b)), (a, v(a))] for (u, v), js in zip(zip(f, f[1:]), joints) for a, b in js]
def spans(*js): return list(zip(js, js[1:]))
def pier():
    cx, r, ey = PIER; X = lambda t: cx + r * np.sin(np.radians(t)); Y = lambda y, t: ey + (y - ey) * (1 - .24 * (1 - np.cos(np.radians(t)))); out = []
    for k, (u, v) in enumerate(zip(PIER_BEDS, PIER_BEDS[1:])):
        js = (-90, -65, -32.5, 0, 32.5, 65, 90) if k % 2 == 0 else (-90, -81, -48.7, -16.2, 16.2, 48.7, 81, 90)
        for a, b in zip(js, js[1:]): out.append(([(X(a), Y(u, a)), (X(b), Y(u, b)), (X(b), Y(v, b)), (X(a), Y(v, a))], (a + b) / 2)) if X(b) - X(a) > 1.6 else None
    return out
def drum(o):
    """all the masonry, plane by plane, stone by stone as in the original"""
    L = np.full((192, 320), .80, f32); DARK = V(.012, .008, .005); b = Brush(); fl, fr = to(LEFT_VP, 52, 128), to(RIGHT_VP, 222, 122); b.poly([(-1, 12), (68, 12), (68, fl(68)), (-1, fl(-1))], DARK); b.poly([(66, 12), (130, 12), (130, 126), (66, 126)], DARK); b.poly([(194, 8), (321, 4), (321, fr(321)), (230, fr(230)), (230, 127), (194, 127)], DARK); o = b.onto(o, 1).astype(f32)
    kw = dict(gap=.50, round_=5.0, wob=.55, relief=.95, rough=.50, bed=.07, own=.30)
    carved(o, rows((8, 20.5, 31, 45, 58.5, 72, 85, 98, 109.5, 123, 128), [spans(-6, 9, 24, 40, 54, 67.4), spans(-2, 13, 29, 38.5, 47, 60, 67.4), spans(-8, 6, 21, 36, 51, 67.4), spans(-1, 14, 29, 44, 59, 67.4), spans(-8, 6, 22, 37, 52, 67.4), spans(-2, 13, 28, 44, 58, 67.4), spans(-9, 5, 20, 36, 50, 67.4), spans(-3, 14, 30, 45, 58.6, 67.4), spans(-8, 7, 22, 37.5, 47, 61, 67.4), spans(-2, 15, 32, 50, 67.4)], LEFT_VP, 52), L, STONE, seed=441, **kw)
    carved(o, rows((12.6, 22.6, 37.5, 46.2, 59.6, 73, 87.4, 101, 113.4, 125.6), [spans(67.4, 87, 104, 118, 131), spans(67.4, 76.6, 93.6, 109.6, 121, 131), spans(67.4, 84.6, 102.6, 120.4, 131), spans(67.4, 81), spans(67.4, 76, 81), spans(67.4, 81), spans(67.4, 75, 81), spans(67.4, 81), spans(67.4, 77, 81)]), L, STONE, seed=442, **kw)
    carved(o, rows((-4, 9, 22, 37.6, 51.3, 64.6, 78.6, 92.3, 106.3, 122), [spans(193, 214, 230, 246, 262, 278, 294, 310, 326), spans(194, 209, 223.4, 238, 254, 270, 286, 303, 322), spans(193, 203, 216, 230, 243, 257, 270.6, 277.6, 291, 307, 325), spans(193, 199, 211.6, 222.2, 239.6, 259.6, 278.4, 291, 306, 323), spans(193, 204, 211.6, 238) + spans(250, 271, 284, 299, 314, 330), spans(193, 200, 212.2, 225.4) + spans(261.2, 279.6, 290, 306, 324), spans(193, 201, 213.4, 225.4) + spans(261.2, 273, 287, 302, 318, 334), spans(193, 199, 211.6, 225.4) + spans(261.2, 280, 290, 305, 323), spans(193, 204, 216.6, 225.4) + spans(261.2, 271, 284, 300, 317, 333)], RIGHT_VP, 222), L, STONE, seed=443, **kw)
    # the doorway cut through the right wall: its far jamb shows its thickness, the stones of the arch are cut to the curve
    b = Brush(); A = [(225.4, fr(225.4)), (225.4, 67), (227.4, 61), (231.2, 56), (236.6, 52.4), (244, 50.9), (250.8, 52.2), (256, 56), (259.8, 61.2), (261.4, 67.6), (261.4, fr(261.4))]; b.poly(A, V(.007, .005, .003)); o = b.onto(o, 1).astype(f32); b = Brush()
    b.line(A[6:10], .9, ramp(np.array(.30), STONE)); b.line(A[6:10], .45, ramp(np.array(.62), STONE))
    o = b.onto(o, 1.6).astype(f32)
    # the pier, standing round into the room
    cx, r, ey = PIER; foot = lambda t: ey + (127 - ey) * (1 - .24 * (1 - np.cos(t))); b = Brush(); t_ = np.linspace(-np.pi / 2, np.pi / 2, 40); b.poly([(cx - r, 12.6)] + [(cx + r, 12.6)] + [(cx + r * np.sin(t), foot(t)) for t in t_[::-1]], DARK); o = b.onto(o, 1).astype(f32)
    q = np.clip((XX + .5 - cx) / r, -1, 1); LP = (.05 + .95 * np.clip(np.cos(np.arcsin(q) + .14), 0, 1) ** 1.5).astype(f32); P = pier(); carved(o, [p for p, _ in P], LP, STONE, seed=444, **{**kw, 'round_': 5.5})
    under(o, [(192, 14), (201, 14), (204, 124), (194, 124)], .75, 2.6); under(o, [(122, 14), (130, 14), (130, 124), (122, 124)], .5, 2.0); return o
def things(o):
    # the opening on the left with the stair going up behind the curtain
    c, x, y = win(76, 44, 128, 128); lay(o, c, np.broadcast_to(V(.010, .007, .004), x.shape + (3,)), inside(c, [(80.6, 48), (123.6, 50), (123.6, 125), (80.6, 125)], .3))
    for k, (x0, x1, y0, h) in enumerate(((88, 99, 89.4, 2.6), (87, 103.4, 95.8, 3.2), (85, 106, 102, 3.6), (83, 107.6, 108.8, 4.0), (81, 110.6, 116, 5.6))):
        c, x, y = win(x0 - 2, y0 - 1, x1 + 4, y0 + h + 6); L = (.20 + .07 * k) * (1 + .22 * tex(N3, x / 22, y / 9, 1.0) + .15 * tex(N1, x / 14, y / 14, 1.0)); r = x1 + (y - y0) * .55 + .5 * tex(N1, x / 9, y / 9, 1.); lay(o, c, ramp(L * mix(1.5, .75, sm(y - y0, .3, h)), STONE), sm(r - x, -.2, 1.6) * sm(x - x0, 0, .3) * sm(y - y0 + .3 * tex(N2, x / 12, y / 30, 1.), -.1, .3) * sm(y0 + h - y, 0, .5)); lay(o, c, np.broadcast_to(V(.075, .020, .012), x.shape + (3,)), .7 * sm(r - x, 0, 2) * sm(y - y0 - h, 0, .4) * sm(y0 + h + 2.6 - y, 0, 1.6) * sm(x - x0, 0, .3))
    # wall plate and corner post
    beam(o, (69, 14.4), (190, 18.4), 2.2, 2.0, TAN, 11, .75, 1, .10); beam(o, (66.8, 12), (66.8, 34), 2.2, 2.2, TAN, 12, .9, -1, .1)
    # the hanging on the left wall
    under(o, [(29, 36), (72, 36), (72, 101), (29, 106)], .6, 1.6, 1.2, 1); beam(o, (18.6, 36.2), (75.6, 38.2), 2.2, 2.4, CLOTH, 13, 1.0, -1, .06); hanging(o, 27.4, 69.6, lambda x: 32.6 + .7 * (x - 27) / 42, lambda x: 101.6 - 5.4 * sm(x, 40, 69), 6.5, 3, 1.0, fringe=3.0, P=13.6, amp=4.2, nz=3.4, ph=.1); b = Brush(); [b.oval(xx, 33.4 + (xx - 27) * .02, .8, 1.3, V(.36, .22, .08), w=.4) for xx in np.linspace(30, 67, 7)]; o = b.onto(o).astype(f32)
    # the round table's edge in the shadow below it
    b = Brush(); b.line([(66.4, 100), (63.4, 104), (62.4, 111), (62.6, 118), (64.6, 122.6), (68.6, 125)], .9, V(.10, .06, .035)); b.line([(66, 100.4), (63.2, 104.4), (62.2, 111), (62.4, 118), (64.4, 122.8)], .35, V(.33, .25, .18)); o = b.onto(o, 1).astype(f32)
    # curtain rail, rings, curtain
    under(o, [(80, 49), (124, 49), (124, 52), (80, 52)], .6, .6); beam(o, (80.6, 47.2), (123.6, 47.4), 2.5, 2.2, CLOTH, 14, .95, -1, .06); c, x, y = win(76, 47, 110, 91); yy = np.clip((y - 48) / 41, 0, 1); xl = 81.2 - .4 * yy - 1.6 * yy ** 6; xr = np.interp(y, (48, 56, 62, 68, 74, 80, 85, 90), (105.8, 105.0, 103.4, 100.8, 97, 92.4, 87.6, 83.6)); u = (x - xl) / np.maximum(xr - xl, .5); f = u * 6.6 + .25 * np.sin(u * 7) + .05 * tex(N1, u * 2, yy * .5, 1.0); fr = f - np.floor(f); k = np.floor(f).astype(int)
    L = (.16 + .74 * np.maximum(np.sin(np.pi * fr), 0) ** 1.3 * (.8 + .35 * hash1(k + 4, 95))) * (1 + .06 * tex(N3, x / 22, y / 22, .8) + .04 * np.sin(y * 8)) * (1 - .30 * yy ** 3); a = sm(u * (xr - xl), -.1, .25) * sm((1 - u) * (xr - xl), -.1, .25) * sm(y - 48.0 - .5 * np.abs(np.cos(np.pi * fr)), 0, .3) * sm(89.8 - y, 0, .5); under(o, [(82, 50), (107, 50), (102, 72), (88, 90), (82, 90)], .5, 1.4, 1.5, .5); lay(o, c, ramp(L, CLOTH), a)
    c, x, y = win(66, 90, 88, 134); t = np.clip((y - 92) / 38, 0, 1); xl, xr = 76.4 - 5.2 * t ** .7, 80.6 + .4 * t; u = (x - xl) / (xr - xl); f = u * 4.4 + .1 * tex(N1, u * 2, t, 1.0); fr = f - np.floor(f); k = np.floor(f).astype(int); L = (.14 + .72 * np.maximum(np.sin(np.pi * fr), 0) ** 1.3 * (.75 + .4 * hash1(k + 9, 95))) * (1 + .06 * tex(N3, x / 22, y / 22, .8)) * (1 - .55 * sm(t, .72, 1)); lay(o, c, ramp(L, CLOTH), sm(u * (xr - xl), -.1, .25) * sm((1 - u) * (xr - xl), -.1, .25) * sm(131.4 + .8 * np.sin(fr * 6) - y, 0, .5) * sm(y - 91, 0, .3))
    ball(o, 80.0, 91.4, 5.0, 3.0, CLOTH, 1.0, 5, (-.2, -.5)); b = Brush(); [b.line([(76.4 + 1.5 * k, 89.4 + .2 * k), (77.2 + 1.5 * k, 93.6)], .3, V(.26, .08, .04)) for k in range(5)]
    for k in range(7): xx = 83 + 3.5 * k; b.oval(xx, 47.6, .95, 1.9, V(.10, .11, .10), w=.75); b.oval(xx, 47.6, .85, 1.8, V(.50, .54, .50), w=.4)
    o = b.onto(o).astype(f32)
    # the shield
    sh_ = [(227.4, 12.6), (232.4, 15.0), (240, 16.6), (246.4, 15.2), (251.8, 12.4), (251.6, 27), (249.4, 36), (243.0, 45.8), (241.0, 46.2), (233.4, 38), (229.2, 28)]; o = shadow(o, lambda z: z.poly(sh_, V(0, 0, 0)), 1.4, 1.4, .9, .7).astype(f32); b = Brush(); b.poly(sh_, V(.05, .04, .035)); m_ = V(240, 28); b.poly([tuple(m_ + (V(*p) - m_) * .965) for p in sh_], V(.52, .48, .45)); inn = [tuple(m_ + (V(*p) - m_) * .88) for p in sh_]; b.poly(inn, V(.045, .020, .015)); o = b.onto(o).astype(f32); c, x, y = win(226, 11, 253, 47); a = inside(c, inn, .1); p_, q_ = (x - 240) / 3.7 + (y - 28) / 7.4, (x - 240) / 3.7 - (y - 28) / 7.4; i, j = np.floor(p_), np.floor(q_); d = np.minimum(np.minimum(p_ - i, 1 - p_ + i), np.minimum(q_ - j, 1 - q_ + j)); g = 1 + .16 * tex(N3, x / 22, y / 22, 1.) + .14 * tex(N1, x / 22, y / 22, .8) + .010 * (240 - x); red = (np.mod(i, 2) == 0)
    col = np.where(red[..., None], ramp(.66 * g, WAX) * V(.95, .55, .6), ramp(.74 * g, STONE)); lay(o, c, col, a * sm(d, .06, .14)); b = Brush(); b.line([(m_[0] + (p[0] - m_[0]) * .985, m_[1] + (p[1] - m_[1]) * .985) for p in [sh_[k] for k in (9, 10, 0, 1, 2, 3, 4)]], .4, V(.80, .77, .72)); o = b.onto(o).astype(f32)
    # the hanging hoop of candles
    b = Brush()
    for (xa, ya, xb, yb, l) in ((201.6, 1, 184.6, 38, 1.0), (202, 1, 190.6, 38, .7), (203.6, 1, 213.4, 38, 1.0), (203.8, 1, 219.6, 38, .8)):
        n_ = 9; P = [V(xa + (xb - xa) * t, ya + (yb - ya) * t) for t in np.linspace(0, 1, n_ + 1)]
        for k in range(n_): L = l * (.35 + .75 * (k + 1) / n_); b.line([tuple(P[k]), tuple(P[k + 1])], 1.25, V(.05, .015, .004)); b.line([tuple(P[k]), tuple(P[k + 1])], .8, ramp(np.array(.62 * L), WAX)); m = (P[k] + P[k + 1]) / 2; b.oval(*m, .75, 1.3, ramp(np.array(.40 * L), WAX)); b.line([tuple(P[k] + V(-.2, 0)), tuple(m + V(-.2, 0))], .32, ramp(np.array(1.0 * L), WAX))
    b.oval(202.7, 1.5, 1.4, 1.1, V(.20, .05, .01)); b.poly([(193.4, 42), (209.6, 42), (208.4, 46), (205.6, 49.4), (201.5, 51), (197.4, 49.4), (194.6, 46)], V(.05, .015, .004)); o = b.onto(o).astype(f32); c, x, y = win(190, 41, 213, 52); e = ((x - 201.5) / 7.6) ** 2 + ((y - 41.6) / 8.8) ** 2; g = tex(N3, x / 22, y / 22, 1.); L = (.80 - .5 * ((x - 198) / 8) ** 2 - .03 * (y - 42)) * (1 + .1 * g); col = ramp(L, WAX); col = mix(col, V(.09, .24, .12) * (1 + .3 * g)[..., None], (sm(198.0 - x + .4 * (y - 46), 0, 1.4) * .85)[..., None]); lay(o, c, col, sm(1 - e, 0, .08) * sm(y, 42.2, 42.6)); b = Brush(); b.line([(201.5, 42), (201.5, 50.6)], 1.7, V(.055, .018, .006)); b.line([(201.1, 42.4), (201.1, 50)], .35, V(.50, .22, .03)); o = b.onto(o).astype(f32)
    c, x, y = win(176, 36, 227, 44); u = (x - 201.6) / 23.6; g = tex(N3, x / 90, y / 9, 1.0); top_ = 38.0 + .6 * np.abs(u); L = np.where(y < top_ + 1.3, .72, .30) * (1 + .18 * g) * (1.05 - .4 * u ** 2) + .22 * np.exp(-((y - top_ - .3) / .35) ** 2); lay(o, c, ramp(L, WAX), sm((1 - np.abs(u)) * 23, 0, .4) * sm(y - top_, 0, .2) * sm(42.2 - y, 0, .3)); b = Brush(); [b.line([(x_, 38.6), (x_, 41.8)], .3, V(.07, .015, .004)) for x_ in (187, 197, 206, 216)]
    for xx in CANDLES: b.poly([(xx - 1.5, 38.4), (xx + 1.5, 38.4), (xx + 1.2, 35.4), (xx - 1.2, 35.4)], V(.46, .20, .02)); b.poly([(xx - 1.2, 38.2), (xx + .5, 38.2), (xx + .4, 35.4), (xx - 1.0, 35.4)], V(.98, .80, .36)); b.oval(xx, 38.5, 2.2, .6, V(.62, .30, .03))
    # the iron bracket of the fire basket on the tower
    b.line([(163.0, 76), (163.0, 84), (161.6, 86)], 1.2, V(.05, .04, .035)); b.line([(162.7, 76), (162.7, 84)], .4, V(.42, .37, .33)); o = b.onto(o).astype(f32); return o
CANDLES = (180.4, 193.6, 208.6, 221.2)
def frame(o):
    """the arch in the foreground: we stand behind it, its near side is in the dark, light only along the edges of its stones"""
    b = Brush(); b.poly(OUT_ + IN_[::-1], V(.013, .009, .006)); o = b.onto(o, 1).astype(f32); q = [[OUT_[k], OUT_[k + 1], IN_[k + 1], IN_[k]] for k in range(len(OUT_) - 1)]; blocks(o, q, .9, 45, ((0, (.008, .006, .005)), (.5, (.050, .037, .031)), (1, (.100, .076, .064))), gap=.25, wob=.5); b = Brush()
    ys_ = (123, 134, 146.4, 159, 172, 186); blocks(o, [[(131.2, a), (136.8, a + 1.2), (136.8, b_ + .8), (131.2, b_)] for a, b_ in zip(ys_, ys_[1:])], (.8, .95, .85, .75, .6), 46, STONE, bed=.05)
    def ln(p, l, w=.42): p = np.array(p, f32); t = np.linspace(0, len(p) - 1, 14 * (len(p) - 1) + 1); p = np.stack([np.interp(t, np.arange(len(p)), p[:, j]) for j in (0, 1)], -1); n = np.stack([tex(N1, p[:, 0] / 9, p[:, 1] / 9, 1.0), tex(N2, p[:, 0] / 9, p[:, 1] / 9, 1.0)], -1) * .28; p = p + n; [b.line([tuple(p[k]), tuple(p[k + 1])], w, ramp(np.array(l * (.75 + .35 * float(tex(N3, p[k:k+1, 0] / 14, p[k:k+1, 1] / 14, 1.0)[0]))), STONE)) for k in range(len(p) - 1)]
    ln(OUT_[4:14], .66, .8); ln(OUT_[13:], .30, .5); ln(OUT_[:5], .22, .5); ln(IN_[7:14], .52, .6); ln(IN_[13:], .46, .6); [ln([OUT_[k], IN_[k]], .40 if k > 7 else .22) for k in range(3, len(OUT_) - 1)]; ln([(172.6, 110), (175.6, 117), (177, 126), (177, 192)], .40); ln([(174.4, 108), (179.6, 111.6), (181.4, 118), (180.4, 124.4)], .36); return b.onto(o, 1).astype(f32)
def basket(o, ph):
    """the fire basket: flames standing up behind its hoops"""
    c, x, y = win(150, 46, 178, 82); t = np.full(x.shape, -1., f32)
    for fx, w, h, sd in ((163, 8, 19, 1), (160.4, 4.4, 14, 2.2), (165.8, 4.4, 14, 3.4), (161.6, 4.4, 17, 4.1), (164.6, 4.4, 16, 5.3)): t = np.maximum(t, tongue(x, y, fx, 71.6, w, h, (ph + sd * .31) % 1, sd))
    f, a = fire_colour(t); lay(o, c, f, a); e = np.exp(-(((x - 163) / 5) ** 2 + ((y - 73) / 3.4) ** 2)); lay(o, c, mix(V(.85, .22, .03), V(1, .86, .42), np.clip(e * 1.2, 0, 1)[..., None]), sm(1 - ((x - 163) / 6.4) ** 2 - ((y - 70) / 7) ** 2, 0, .2) * sm(y, 69.4, 70.6)); b = Brush(); dk, hi = V(.050, .030, .020), V(.55, .27, .10)
    for u in (-1, -.55, 0, .55, 1): p = [(163 + u * 6.9, 66.4), (163 + u * 6.6, 70.6), (163 + u * 4.8, 74.4), (163 + u * 1.6, 77)]; b.line(p, 1.1, dk); b.line([(a_ - .25, b_) for a_, b_ in p], .3, hi)
    t_ = np.linspace(0, np.pi, 18); b.line([(163 + 7 * np.cos(z), 66.4 + 1.2 * np.sin(z)) for z in t_], 1.2, dk); b.line([(163 + 6.2 * np.cos(z), 71.6 + 1.3 * np.sin(z)) for z in t_], 1.1, dk); b.line([(163 + 6.8 * np.cos(z), 66.2 + 1.1 * np.sin(z)) for z in t_], .35, hi); b.line([(163 + 6 * np.cos(z), 71.4 + 1.2 * np.sin(z)) for z in t_], .3, hi); b.oval(163, 77.2, 1.4, 1.0, dk); o[:] = b.onto(o)
def door_side(o):
    """inside the doorway on the right: the thickness of the wall, lit at its corner, gone after a few pixels"""
    from wall_kit import reveal
    fr = to(RIGHT_VP, 222, 122); f = fr(225.4); A = [(225.4, f), (225.4, 67), (227.4, 61), (231.2, 56), (236.6, 52.4), (244, 50.9), (250.8, 52.2), (256, 56), (259.8, 61.2), (261.4, 67.6), (261.4, fr(261.4))]
    return reveal(o, A, [(236.6, 52.4), (231.2, 56), (227.4, 61), (225.4, 67), (225.4, f)], 11.0, (52.4, 58.2, 64.4, 78.4, 92, 106.4, f), STONE, 448, V(.075, .048, .030), light=.80, foot=f, split=(.60, .82), tint=(1.0, .88, .78))
def main():
    from paint_rooms import original
    web = sys.argv[1]; rgb = original(web, 44)[1]
    def make():
        s = Hall(161, 70, 2.0, 126, 15, (67, (0, 144)), (232, (320, 137)), [(163, 66, 2.6, 7.0), (203, 34, 2.2, 3.4)], 440, (.42, .52, .46, .80)); C = Courses(-14, 14, .38, .47, .40, .60, -14, 14, 449, gap=.016, rad=.05, warp=.04); s.floorM = lambda x, z: C(x * .80 + z * .60, z * .80 - x * .60); return masonry_room(s, STONE, FLAG, floor=2.0, floor_tint=(.260, .022, .012))
    arch_ = np.zeros((192, 320), bool); arch_[86:, 118:140] = True; arch_[86:, 165:187] = True; b0 = base(make); import castle_kit; bare = b0.copy(); b0 = drum(b0); castle_kit.FLOOR = castle_kit.FLOOR * (1 - np.clip(blur((np.abs(b0 - bare).max(-1) > 1e-3).astype(f32), 1.0) * 2, 0, 1)); castle_kit.FLOOR = np.maximum(castle_kit.FLOOR, sm(GY, 126.2, 126.8) * (np.abs(GX - 161) < 74)); r_ = rgb.astype(int); o = pave(b0, web, 44, arch_ | (r_[..., 0] > r_[..., 1] * 2.2 + 12) & (r_[..., 0] < 90), tone=(1, .9, .85), gain=.92, joint=(.010, .006, .004), jointmap=lambda j_, g_: mix(V(*j_), V(.105, .008, .004), sm(np.asarray(Image.fromarray(blur(((r_[..., 0] > 30) & (r_[..., 1] < 12)).astype(f32), 3.0)).resize((W, H), Image.BICUBIC)), .05, .26)[..., None]) * (1 + .3 * g_)[..., None]); ly_ = lum_(o)[..., None]; o = mix(o, np.minimum(mix(o, ly_ * V(1.05, .98, .96), .55), 1), castle_kit.FLOOR[..., None] * (1 - np.exp(-np.maximum(__import__('floor_kit').slabs.d - .5, 0) / .5))[..., None]).astype(f32); under(o, [(134, 124), (190, 122), (203, 125), (198, 129), (170, 131), (136, 129)], .55, 1.6); o = things(o); G0 = o.copy(); o = relight(rgb, o, cool=.93); c, x, y = win(24, 28, 73, 110); k_ = sm(o[c][..., 0] - 2.2 * o[c][..., 1], .02, .16)[..., None]; o[c] = mix(o[c], o[c] * V(.60, .70, .70), k_); o = np.clip(o * mix(V(1.07, .955, .84), V(1.02, .985, .95), castle_kit.FLOOR[..., None]), 0, 1).astype(f32); o = door_side(o); o = frame(o); o = o * sm(GY, -4, 4)[..., None]
    c, x, y = win(176, 0, 228, 52); a = sm(np.maximum(G0[c][..., 0] - G0[c][..., 2] * 2.2, 0), .12, .3)[..., None] * sm(x, 176, 180)[..., None]; o[c] = mix(o[c], G0[c], a * .95); n = 'sprite_'
    fire = np.concatenate([cut(lambda o_: basket(o_, k / 11), 152, 48, 24, 32) for k in range(11)], 1); lights = flames(178, 32, (0, -5, 48, 10), [(x_, 35.8, 2.7, 6.8, k + 1.2) for k, x_ in enumerate(CANDLES)], frames=4)
    finish_plain(None, web, 44, o, {n + '044d': (fire, (-3, -12, 24, 32)), n + '044e': (lights, (0, -5, 48, 10))}, lambda z: z, dict(ambient=.44, lights=[[163, 80, 90, .52], [203, 60, 90, .30]])); glow(web, 44, o, 165, 66, 95, .26, [1101]); from sprite_finish import sheet
    a = sheet(f'{web}/assets/room44/sprites/0460.png', 9); a[..., :3] *= .6; png(f'{web}/handdrawn/room44/{n}0460.png', a); from lift_light import lift; lift(web, 44)
if __name__ == '__main__': main()
