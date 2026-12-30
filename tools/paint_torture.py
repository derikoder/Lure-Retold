#!/usr/bin/env python3
"""Usage: paint_torture.py <web_dir>    Paints Room 4 (the torture room) for the hand-drawn set as a stage set (paint_stage.py). Notes: notes/art_direction_rooms.md. Run paint_rooms.py for the people and small things first."""
import sys
from paint_stage import *
WOOD, DARK = (.40, .235, .155), (.27, .155, .075)
# the chimney breast is built of field stones, each where the original has it: x, y, half width, half height
COB = [(143, 68.6, 8, 6), (155.5, 66.5, 4, 3.6), (165.5, 68.6, 5, 5.2), (141, 78, 5, 2.6), (153.4, 76, 6, 4.6), (163.8, 82, 7, 7), (138.2, 85.6, 2.6, 4), (148.8, 83.8, 7, 2.2), (145.8, 91, 4, 4), (155, 90, 4, 3), (161, 92.4, 1.6, 2.6), (167.4, 95, 3.4, 6.6), (139, 94.8, 3.6, 4), (145.4, 98.6, 1.6, 3.2), (151.6, 97.4, 4.2, 3.6), (138.8, 102, 3.4, 3), (146.6, 104, 3.6, 2.4), (156.4, 100.4, 5.8, 4.6), (163.2, 104, 2.8, 2.6), (138.6, 107.8, 3, 2.8), (138.2, 116.6, 2.6, 4.6), (138.2, 127, 2.6, 4.6), (168, 108.6, 2.6, 4.8), (168, 117, 2.4, 2.4), (168, 125.6, 2.6, 5.6)]
FLAG = [(150, 134.2, 5, 1), (143, 138, 8, 1.6), (158, 137, 6, 1.2), (185, 143, 5, 1.3), (157, 146, 5, 1.3), (170, 148.5, 7, 2), (153, 150.2, 3, .9), (140, 153, 9, 2.2), (133, 158.5, 6, 1.4), (150, 157.5, 7, 1.9), (62, 159.5, 7, 1.5), (55, 164, 7, 1.5), (67, 165.5, 5, 1), (215, 138, 6, 1.4), (229, 138.7, 8, 1.6), (222, 135.3, 8, .9), (220, 166, 10, 2.4), (235, 163, 5, 1.6)]
PLANKS = [(202.2, 207.4), (207.8, 213.3), (213.7, 219.3), (219.7, 225.4)]                 # the door's boards; the joints at 213.5 and 219.5 are the original's
def main():
    web = sys.argv[1]; s = Stage(154, 100, 1.55, 134, 50, (61, (20, 165)), (247, (290, 165)), [(100, 89, .40, 3.4), (153, 126, -.0, 2.6)], 400, course=(.36, .44, .40, .80)); s.T[1] = (V(-.05, -1.15, s.zb - .75), 2.2)
    def ground(P):
        x, z = P[:, 0], P[:, 2]; r = lambda x, z: .030 * tex(N1, x * .55, z * 1.3, 1.9) + .012 * tex(N2, x * .5, z * 1.7, .9) + .004 * tex(N3, x, z, 1.4); e = .01; h = r(x, z); N = norm(st(-(r(x + e, z) - h) / e, 1 + 0 * x, -(r(x, z + e) - h) / e)); a = mix(V(.24, .115, .050), V(.46, .27, .135), sm(tex(N1, x * .55, z * 1.3, 1.9) + .5 * tex(N3, x * .6, z, 1.0), -1.0, 1.4)[:, None]) * (1 + .12 * tex(N2, x, z, 1.1))[:, None]; return a * s.light(P, N, np.ones(len(x), f32))
    s.build(ground, lambda P: np.zeros((len(P), 3), f32) + V(.004, .003, .003)); s.lin[(s.sid == 1) & (GY < 55)] *= .3; print('built', flush=True)
    # flagstones showing through the earth
    for j, (x0, y0, rx, ry) in enumerate(FLAG):
        c = (slice(int((y0 - ry * 2) * Q), int((y0 + ry * 2) * Q)), slice(int((x0 - rx * 1.4) * Q), int((x0 + rx * 1.4) * Q))); x, y = GX[c], GY[c]; d = 1 - ((np.abs(x - x0) / rx) ** 2.6 + (np.abs(y - y0) / ry) ** 2.4) + .20 * tex(N1, x / 16 + j, y / 5, 1.0); m = d > 0; t = tex(N1, x / 20 + j, y / 7, 1.0); a = V(.37, .36, .34) * (1 + .14 * t + .10 * tex(N3, x / 20, y / 7, .8))[..., None]; k = sm(d, 0, .35)
        s.lin[c] = np.where(m[..., None], mix(s.lin[c] * .35, a * (.30 + .12 * np.clip((y0 - y) / ry, -1, 1))[..., None] * V(1, .93, .84), k[..., None]), s.lin[c])
    # the chimney breast
    # every stone is the original's own shape (`stones` in trace_kit.py). No arch: a square mouth between piled stones, black inside
    from paint_rooms import original
    from trace_kit import stones, settle
    rgb = original(web, 4)[1]; BX = (134, 61, 174, 134); gy_, gx_ = np.mgrid[0:192, 0:320]; not_stone = (gx_ < 136) | (gx_ > 170) | (gy_ < 63) | (gy_ > 131) | ((gx_ > 141) & (gx_ < 165) & (gy_ > 106)); c = (slice(61 * Q, 134 * Q), slice(134 * Q, 174 * Q)); x, y = GX[c], GY[c]; e, i = stones(rgb, BX, Q, skip=not_stone, at=COB); e = e + .25 + .16 * tex(N2, x / 22, y / 22, .7); d = e / 22; t = np.clip(e / 3.4, 0, 1)
    h = .17 * np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1)) + .012 * tex(N1, x / 22 + i, y / 22, 1.2) + .005 * tex(N3, x / 22, y / 22, 1.6); hs = blur(h.astype(f32), 2.2); N = norm(st(-np.gradient(hs, axis=1) * Q * 22 * 1.1, np.gradient(hs, axis=0) * Q * 22 * 1.1, -np.ones_like(hs))); X = st((x - s.cx) * s.zb / F, (s.cy - y) * s.zb / F, np.full_like(hs, s.zb - .15)); num = (i * 31 + 500).astype(np.int32)
    al, _, _ = s.stone(X[..., 0], X[..., 1], num, 0 * hs, 0); al = pc.bed(al, pc.mortar(X[..., 0], X[..., 1], 0 * hs), d.astype(f32), .05, X[..., 0], X[..., 1], num); L = s.light(X, N, sm(d, -.02, .06) * .6 + .4); under = np.maximum(N @ norm(V(0, -.75, -.6)[None])[0], 0) * np.exp(-((y - 112) / 30) ** 2 - ((x - 153) / 24) ** 2); br = al * (L + (under * .5)[..., None] * V(1.0, .66, .36)); m = (x > 134.5) & (x < 172.6); s.lin[c] = np.where(m[..., None], br, s.lin[c])
    mouth = sm(x, 140.9, 141.5) * sm(166.0 - x, 0, .6) * sm(y, 104.2, 105.6) * (1 - sm(e, -.35, .05)); s.lin[c] = mix(s.lin[c], .16 * backfire(x.ravel(), y.ravel()).reshape(x.shape + (3,)) + V(.0014, .001, .001), mouth[..., None]); STONE_A = np.zeros((H, W), f32); STONE_A[c] = sm(e, -.05, .25) * m; MOUTH = np.zeros((H, W), f32); MOUTH[c] = mouth
    # timber: posts, lintel, the curved boards of the two bays, then the frames nearer to us
    def post(x0, x1, y0, y1, seed, lit):                                      # lit: the side that catches the fire
        a, b = (x1, x0) if lit > 0 else (x0, x1); s.shade([(b, y0), (b - 2.5 * lit, y0), (b - 2.5 * lit, y1), (b, y1)], .5, .8); s.quad([(a, y0), (a, y1), (b, y1), (b, y0)], (y1 - y0) / 22, abs(x1 - x0) / 22, seed, DARK, .42, 1, .2, .45); w = 1.7 * lit; s.quad([(a, y0), (a, y1), (a - w, y1), (a - w, y0)], (y1 - y0) / 22, .08, seed + 1, WOOD, .80)
    s.quad([(69, 55), (125, 55), (125, 60), (69, 60)], 2.5, .22, 50, DARK, .32); s.quad([(181, 55), (239, 55), (239, 60), (181, 60)], 2.6, .22, 51, DARK, .32)
    for j, p in enumerate(([(69.5, 70), (75, 65.5), (84, 61.5), (97, 59.3), (110, 60.6), (125, 65)], [(181.5, 65.5), (194, 61), (208, 59.3), (221, 61.4), (231, 65.5), (238.5, 71.5)])): s.shade([(a, b + 1.5) for a, b in p] + [(a, b + 4.5) for a, b in p[::-1]], .55, .9); s.strip(p, 3.4, 52 + j, WOOD, .50, .6, 1)
    post(62, 69.8, 57, 131, 60, 1); post(124.8, 134.6, 53, 133.5, 62, 1); post(172.6, 181.8, 53, 133.5, 64, -1); post(238, 246, 57, 118, 66, -1); s.quad([(134, 61.8), (173, 61.8), (173, 54.4), (134, 54.4)], 1.8, .33, 68, DARK, .55, 1, .9)
    # the plain wooden door in the right-hand bay: upright planks, all one length, down to the floor, two iron straps across
    s.shade([(200, 86), (228, 86), (228, 134), (200, 134)], .80, 1.0)
    for j, (a, b) in enumerate(PLANKS): s.quad([(a, 88), (a, 133.4), (b, 133.4), (b, 88)], 2.05, .25, 70 + j, (.40, .205, .080), .40, 1, .25)
    b_ = Brush()
    for y0 in (97.9, 119.8): b_.poly([(202.6, y0 - 1.5), (225.0, y0 - 1.5), (225.0, y0 + 1.5), (202.6, y0 + 1.5)], V(.150, .125, .100)); b_.line([(202.7, y0 - 1.25), (224.9, y0 - 1.25)], .3, V(.24, .205, .165)); [b_.oval(x, y0, .5, .5, V(.23, .20, .165)) for x in (204.8, 210.5, 216.5, 222.5)]
    # the frames
    ed = [37, 46.5, 58.5, 72.5, 88, 104.5, 120, 133.5, 147, 162, 176, 190, 204, 220.5, 236.5, 250, 262.5, 272]
    for j, (a, b) in enumerate(zip(ed[:-1], ed[1:])): sh = lambda x: x + (154 - x) * .055; s.quad([(a + .6, 24), (b - .6, 24), (sh(b) - .6, 28.7), (sh(a) + .6, 28.7)], .6, .2, 80 + j, WOOD, .50)
    for p in ([(31, 41), (46.5, 41), (43, 44.4), (39, 42.6)], [(263, 41), (278.5, 41), (270, 42.4), (267, 44.4)], [(47, 50), (59, 48.6), (60, 53.5), (53, 53)], [(247, 50.5), (259, 49), (254, 53), (249, 54)]): s.quad(p, .7, .15, 98, WOOD, .42)
    n = 17; k = np.linspace(73, 236, n + 1)
    for j in range(n): a, b = k[j], k[j + 1]; sh = (154 - (a + b) / 2) * .045; s.quad([(a + .4, 51.6), (b - .4, 51.6), (b + sh - .5, 55.6), (a + sh + .5, 55.6)], .43, .18, 100 + j, WOOD, .60)
    s.quad([(71, 49), (237, 49), (237, 52), (71, 52)], 7.5, .14, 120, (.50, .31, .215), .95, 1, .7); s.quad([(58, 40.4), (250, 40.4), (250, 45), (58, 45)], 7.5, .2, 121, (.50, .31, .215), .95, 1, .7)
    for j, (p, w) in enumerate((([(74, 50.6), (66.5, 55), (60.5, 61), (56.6, 69), (54.6, 81.5)], (3.2, 2.6)), ([(234, 50.6), (243, 56), (248.6, 62), (252.4, 70), (254.2, 83)], (3.2, 2.6)), ([(61, 42), (52, 47.4), (45, 53), (40.4, 60), (37.4, 68), (36.4, 79)], (4.0, 3.2)), ([(247, 42), (256, 47), (262.6, 51.6), (268.2, 58), (271.6, 66), (272.8, 79)], (4.0, 3.2)))): s.strip(p, w, 125 + j, (.50, .31, .215), .95, 1.0, 1 if j % 2 == 0 else -1)
    # corbels that carry the braces
    for x, y in ((36.6, 81), (54.6, 83.4), (254.4, 85), (273, 81)): s.quad([(x - 2.6, y - 1.5), (x + 2.6, y - 1.5), (x + 1.8, y + 3), (x - 1.8, y + 3)], .3, .25, int(x), (.25, .225, .20), .36)
    # the rack: a shallow trough on legs
    s.shade([(36, 156), (120, 156), (128, 150), (128, 160), (40, 163)], .6, 2.0); s.quad([(120, 132), (120, 152), (126.4, 151), (126.4, 131.6)], .9, .28, 130, DARK, .6); s.quad([(52, 133), (122, 133), (115, 142), (44, 142)], 3.4, .75, 131, (.25, .145, .072), .48, 4)
    s.quad([(53, 131), (126, 131), (126, 134.4), (53, 134.4)], 3.4, .15, 132, WOOD, .62); s.quad([(53.5, 130.6), (38, 141.4), (42, 143.2), (56, 133.4)], .9, .15, 133, WOOD, .80); s.quad([(125.6, 131.4), (119, 142.6), (115.2, 142.6), (121.6, 132.6)], .8, .15, 134, WOOD, .90)
    s.quad([(38, 141.4), (120, 141.4), (120, 150), (38, 150)], 3.8, .36, 135, (.30, .17, .085), .50, 1, 1.1)
    for j, x in enumerate((36.2, 111.8)): s.quad([(x, 141), (x, 158.4), (x + 8.2, 158.4), (x + 8.2, 141)], .8, .36, 136 + j, (.36, .205, .11), .55, 1, .5, .15)
    # the plank with the neck holes
    s.shade([(261, 104), (281, 106), (283, 122), (263, 118)], .6, 1); s.quad([(262.0, 115.0), (280.2, 120.0), (281.2, 121.0), (263.0, 116.2)], .8, .07, 143, (.20, .11, .065), .40); s.quad([(280, 105), (280.2, 120), (281.3, 121), (281.1, 106.2)], .6, .07, 144, (.20, .11, .065), .45); s.quad([(262.4, 103.2), (280, 105), (280.05, 111.9), (262.2, 108.9)], .8, .30, 140, (.33, .180, .105), .60, 1, .7, .25); s.quad([(262.2, 109.2), (280.05, 112.2), (280.2, 120), (262, 115)], .8, .32, 142, (.30, .160, .092), .55, 1, .6, .35)
    o = paintwork(grade(s.lin)); o = b_.onto(o); print('painted', flush=True)
    b = Brush()
    for x, y, r in ((271.2, 110.55, 2.25), (266.2, 109.7, 1.05), (276.4, 111.45, 1.05)): b.oval(x, y, r * 1.16, r * 1.2, V(.085, .045, .026)); b.oval(x, y, r, r * 1.04, V(.30, .165, .095)); b.oval(x - .30 * r ** .5, y - .34 * r ** .5, r * .93, r * .95, V(.020, .012, .010))                    # the thickness of the plank shows on the lower right of each hole
    for x, y0, y1 in ((263.9, 103.7, 115.3), (278.6, 105.1, 119.4)): b.line([(x, y0), (x, y1)], 1.15, V(.075, .070, .068)); b.line([(x - .38, y0 + .2), (x - .38, y1 - .4)], .22, V(.36, .31, .26)); [b.oval(x, y0 + (y1 - y0) * t, .36, .36, V(.33, .29, .25)) for t in (.14, .40, .62, .88)]
    for p, a in (([(265, 105.0), (268, 105.2), (272, 105.9)], .8), ([(272.4, 107.4), (275, 107.5), (277.6, 108.0)], .8), ([(265.2, 113.3), (268.4, 114.5), (271.4, 115.0)], .8), ([(271, 116.6), (274, 117.0), (277.4, 118.2)], .8), ([(269.4, 103.95), (269.7, 105.8)], 1)): b.line(p, .24, V(.045, .024, .015))
    o = b.onto(o)
    m = np.zeros((H, W), bool); q = np.asarray(Image.fromarray((((s.sid == 0) & (GY > 134)) * 255).astype(np.uint8))) > 0; rb = Brush(); rb.poly([(36, 131), (128, 131), (128, 152), (120, 159), (36, 159)], V(1, 1, 1)); q &= np.asarray(rb.im)[..., 3] == 0
    o = straw(s, o, 30000, lambda x, z: .16 + .12 * np.tanh(tex(N1, x, z, 3.2)), [(.56, .33, .15), (.42, .23, .10), (.68, .45, .22), (.30, .15, .07)], seed=44, mask=q)
    # the sack by the hearth
    hemp = [(.13, .058, .024), (.28, .13, .055), (.46, .24, .105), (.66, .38, .18), (.85, .56, .30)]; o = shadow(o, lambda b: b.oval(185, 137, 12, 2.2, V(0, 0, 0)), 0, 0, 1.2, .75)
    o = blobs(o, [(178.4, 133.6, 3.6, 186, 131, 6.2), (186, 131, 6.2, 191, 126.6, 5.2), (191, 126, 4.2, 194, 122.4, 1.7)], hemp, key=(-.55, .65, .5), rough=.06, detail=lambda x, y: -.24 * np.exp(-((x - 184.4 - .4 * (y - 130)) / .55) ** 2) - .18 * np.exp(-((y - 128.4 - .5 * (x - 190)) / .45) ** 2) * (x > 186) + .035 * np.sin(x * 9) * np.sin(y * 9), cut=lambda x, y: 137.8 - y)
    # torch bracket on the left bay's wall; irons on a chain; logs in the hearth
    def tb(b, c=None): z = lambda *v: V(*v) if c is None else c; b.line([(100.6, 107.6), (99.2, 95.4)], 1.9, z(.20, .11, .065)); b.line([(100.0, 107.2), (98.7, 95.6)], .5, z(.62, .38, .24)); b.poly([(97.4, 96.6), (101.2, 96.2), (101.2, 93.6), (97.4, 93.9)], z(.15, .075, .05)); b.line([(97.5, 94.6), (101.1, 94.3)], .5, z(.88, .46, .15)); [b.line([(98.0, y), (102.2, y - .3)], 1.0, z(.24, .22, .215)) or b.line([(98.0, y - .3), (101.8, y - .55)], .28, z(.68, .56, .44)) for y in (99.4, 104.0)]
    o = shadow(o, lambda b: tb(b, V(0, 0, 0)), .5, 2.0, .6, .6); b = Brush(); tb(b)
    for x0, y0, x1, y1 in ((146.5, 131.6, 161, 130.6), (147.5, 130.0, 159.6, 132.2), (149.5, 129.2, 158, 129.0)): b.line([(x0, y0), (x1, y1)], 2.0, V(.075, .040, .025)); b.line([(x0 + .4, y0 - .6), (x1 - .4, y1 - .6)], .4, V(.62, .20, .05))
    b.line([(145.6, 132.8), (162, 132.8)], .8, V(.13, .11, .11)); [b.line([(x, 133.6), (x, 128)], .8, V(.13, .11, .11)) for x in (146, 161.6)]; o = b.onto(o)
    def after(o):
        """the archway close to the eye: black, with cold light on the edges of its stones"""
        from paint_rooms import original, edge
        o = settle(o, STONE_A, rgb, .92, .85, reach=1.3); o = mix(o, o * .5, MOUTH[..., None]); w = Brush(); [w.poly([(a, 88), (a, 133.4), (b, 133.4), (b, 88)], V(1, 1, 1)) for a, b in PLANKS]; q = (np.asarray(w.im, f32)[..., 3] / 255)[..., None]; o = o * (1 - q * .55 * sm(GY, 122, 134)[..., None])
        A = edge(np.asarray(original(web, 4)[2]['layer2'])[..., 3] > 127)[..., None]; n = 1 + .5 * tex(N1, GX / 22, GY / 22, 1.3) + .3 * tex(N3, GX / 22, GY / 22, .8); body = V(.0105, .0108, .0125) * np.clip(n, .2, 2)[..., None]; o = o * (1 - A) + body * A; r = np.random.default_rng(4); b = Brush()
        def rim(p, w, lum, step=5.6):
            """the row of stones along an edge, each worn a little differently"""
            p = np.array(p, float); L = np.concatenate([[0], np.cumsum(np.sqrt((np.diff(p, axis=0) ** 2).sum(1)))]); at = lambda t: (np.interp(t, L, p[:, 0]), np.interp(t, L, p[:, 1])); t = 0
            while t < L[-1] - 1:
                l = min(step * r.uniform(.7, 1.25), L[-1] - t); g = lum * r.uniform(.55, 1.15); q = [at(t + .45 + (l - .9) * k / 5) for k in range(6)]; q = [(x + r.normal(0, .10), y + r.normal(0, .10)) for x, y in q]; b.line(q, w * r.uniform(.85, 1.2), V(.115, .122, .130) * g); b.line([(x - .15, y - .15) for x, y in q[:5]], w * .42, V(.31, .325, .32) * g); t += l
        rim([(195.4, 159.5), (195.2, 135), (196, 120), (199.5, 112), (205.5, 105.6), (213, 102), (222, 100.8), (231, 102), (238.5, 106.4), (243.6, 112.4), (245.8, 120), (246.4, 133.4)], 1.5, .75); rim([(226.5, 108.4), (232, 110.4), (236, 115), (238.2, 122), (238.4, 140), (237.8, 158), (238.2, 174)], 2.6, 1.35, 6.4)
        rim([(195, 160.4), (184.4, 161.2)], 1.2, 1.1); rim([(183.9, 162), (183.8, 174)], 1.0, .9); rim([(248, 133.8), (276.5, 133.8)], 1.3, 1.0, 7); rim([(277.2, 134.5), (277.4, 148)], 1.0, .7); rim([(269, 149.4), (276.6, 149.2)], .9, .45); rim([(268.4, 150), (268.6, 174)], 1.0, .7)
        return b.onto(o, .8)
    tbx = (-5, -14, 26, 26); fbx = (-3, -7, 24, 36); tf = flames(92, 85, tbx, [(99.4, 94.6, 3.4, 13, 1), (98.8, 94.8, 2.5, 8, 2.3)]); ff = flames(146, 108, fbx, [(154, 131, 6.5, 23, 1), (149.5, 131.4, 4.2, 14, 2), (158.6, 131.4, 4.2, 15, 3), (152, 131.6, 4.6, 18, 5)])
    finish(s, web, 4, o, {'sprite_040a': (tf, tbx), 'sprite_0419': (ff, fbx)}, [1049, 1034], [(154, 126, 60, .22), (100, 90, 42, .16), (99, 90, 14, .2)], after, dict(ambient=0.34, lights=[[153, 126, 80, 0.75], [100, 90, 75, 0.45]]))
def backfire(x, y):
    """sooty brick inside the hearth, lit from below by the fire"""
    r = np.floor(y / 3.4); f = np.minimum(np.abs(y / 3.4 - r - .5), 9); q = x / 7 + .5 * (r % 2); e = np.minimum(.5 - f, .5 - np.abs(q - np.floor(q) - .5)); g = np.exp(-((x - 153.5) / 9) ** 2 - ((y - 130) / 12) ** 2); return V(.085, .026, .007) * (g * (.35 + .9 * sm(e, .02, .16)) * (1 + .3 * tex(N1, x / 20, y / 20, 1.0)))[:, None] + V(.0016, .0012, .0012)
if __name__ == '__main__': main()
