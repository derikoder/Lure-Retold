#!/usr/bin/env python3
"""Usage: paint_hall.py <web_dir> <45|46> [--keep file.npy]    Paints the dining hall for the hand-drawn set. Rooms 45 and 46 are two views of one long hall: room 46 begins where room 45 ends, so everything is placed in
hall coordinates (room 45's own; room 46 = +320) and drawn by the same code. The Skorl are the original's (hall_cast.py). 0437 belongs to sprite_finish.py. Notes: notes/art_direction_rooms.md."""
from castle_kit import *
from floor_kit import pave
from paint_gate import cut
import hall_cast
N_ = int(sys.argv[2]) if __name__ == '__main__' else 45; OFF = 320 * (N_ - 45)
STONE = ((0, (.010, .013, .006)), (.14, (.068, .080, .036)), (.28, (.158, .146, .092)), (.42, (.255, .205, .180)), (.58, (.335, .300, .265)), (.76, (.480, .445, .395)), (1, (.700, .690, .650)))
WOOD = ((0, (.012, .007, .000)), (.22, (.150, .085, .002)), (.42, (.300, .175, .012)), (.60, (.450, .275, .055)), (.78, (.640, .410, .170)), (1, (.860, .610, .350)))
GOLD = ((0, (.03, .012, .0)), (.25, (.250, .120, .005)), (.5, (.520, .270, .040)), (.75, (.800, .440, .130)), (1, (.960, .730, .420)))
X_ = lambda x: x - OFF
seen = lambda x0, x1: x1 - OFF > 0 and x0 - OFF < 320
def P(pts, dx=0): return [(x - OFF + dx, y) for x, y in pts]
def walls():
    s = Hall(X_(250), 40, 3.0, 141, 3, (X_(50), (X_(14), 177)), (X_(566), (X_(604), 177)), [(X_(189), 98, 1.0, 5.4), (X_(328), 98, 1.0, 5.4), (X_(168), 22, 1.4, 2.6), (X_(300), 24, 1.6, 2.4), (X_(400), 24, 1.6, 1.8), (X_(250), 100, 4.0, 4.0)], 450, (.40, .44, .52, .72)); a = (.40, .44, .52, .72); s.co = {k: Courses(-3.0, s.ceil + 2, *a, -13, 15, 450 + k, rad=.06) for k in (1, 2, 3)}
    C = Courses(-22, 22, .29, .37, .36, .56, -22, 22, 459, gap=.013, rad=.05, warp=.04); s.floorM = lambda x, z: C(x * .80 + z * .60, z * .80 - x * .60); return masonry_room(s, STONE, STONE, wall=1.9, floor=2.0, tint=.10)
MORTAR = (.122, .096, .073)                                            # brown joints instead of the original's black
def stairway(w):
    """the passage up to the drawbridge: a dark opening between the end of the lit wall (x 128) and the next corner (x 175); its inner wall catches light towards the right, stone steps climb away behind the railing"""
    x0, x1 = 128.4, 174.6; op = sm(GX, x0 - .1, x0 + .15) * (1 - sm(GX, x1 - .15, x1 + .1)) * (GY < 61); glow_ = np.interp(GX, (128, 133, 141, 150, 158, 163.4, 165.4, 167.2, 175), (.05, .12, .42, .85, 1.28, 1.45, 1.15, .14, .02)) * sm(GY, 1, 10); w *= (1 - op + op * glow_)[..., None]
    c, x, y = win(122, 0, 129, 61); w[c] *= (1 + .60 * np.exp(-((x - 126.9) / 1.2) ** 2) * (np.abs(((y - 4.5) % 13.7) - .2) > .8))[..., None]; c, x, y = win(174, 0, 184, 61); w[c] *= (1 + .35 * np.exp(-((x - 176.4) / 1.5) ** 2))[..., None]
    # the nose of each step as the original has it: left end and right end; the flight shrinks as it climbs away to the right, and every line runs to the same point as the end wall's courses
    F = [((136.6, 55.2), (153.6, 58.6)), ((146.4, 48.3), (160.4, 51.4)), ((152.4, 42.9), (163.0, 45.3)), ((156.6, 38.3), (165.0, 40.2)), ((160.0, 34.4), (166.6, 35.9))]; F += [((162.6, 31.2), (167.8, 32.3))]
    c, x, y = win(128, 26, 175, 62); g1, g2, g3 = tex(N1, x / 20, y / 20, 1.), tex(N3, x / 7, y / 7, 1.), tex(N2, x / 40, y / 40, 1.); end = 4.0
    ln = lambda k: (lambda x, a=F[k][0], b=F[k][1]: a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0])); under(w, [(136, 57), (146, 50), (152, 44.4), (156, 39.8), (160, 36), (163, 32), (175, 34), (175, 62), (134, 62)], .85, .8, 0, 0)
    for k in range(len(F) - 2, -1, -1):
        (xl, yl), (xr, yr) = F[k]; (ul, vl), _ = F[k + 1]; n0, n1 = ln(k)(x), ln(k + 1)(x); size = (F[k + 1][1][0] - ul) / 14; rise = (n0 - n1) * .60                                   # foot of the next riser
        back = n1 + rise; sag = .30 * size * np.exp(-((x - (xl + xr) / 2) / (3.2 * size)) ** 2); nose = n0 + sag + .10 * g3; left = xl + (ul - xl) * np.clip((nose - y) / np.maximum(nose - (vl + (yl - vl) * .60), .1), 0, 1); side_ = sm(x - left, -.1, .2)
        fade = 1 - sm(x, xr - 1.5, xr + end); lit_ = np.interp(x, (xl, xl + 3, (xl + xr) / 2 + 1, xr), (.62, .90, 1.05, .80)) * fade * (1.36, 1.55, 1.40, 1.12, .75)[k]
        tr_ = side_ * sm(y - back, -.12, .12) * (1 - sm(y - nose, -.1, .1)); foot = nose + ((yl - F[k - 1][0][1]) * -.60 if k else 5.6); rs_ = side_ * sm(y - nose, -.1, .1) * (1 - sm(y - foot, -.15, .15)) * (1 - sm(x, 174.3, 174.6))
        Lt = (.66 + .16 * np.exp(-((y - nose + .35) / .35) ** 2) - .26 * np.exp(-((y - back) / .55) ** 2)) * lit_ * (1 + .13 * g1 + .12 * g2 + .06 * g3); lay(w, c, ramp(np.clip(Lt, .012, 1), STONE), tr_ * (1 - sm(x, 174.3, 174.6)))
        Lr = (.25 - .10 * sm((y - nose) / np.maximum(foot - nose, .1), 0, 1)) * lit_ * (1 + .12 * g1 + .12 * g2) * (1 - .55 * np.exp(-((y - nose - .3) / .3) ** 2)); cr = ramp(np.clip(Lr, .012, 1), STONE); lay(w, c, (cr * .25 + .75 * lum_(cr)[..., None] * V(1.10, 1.0, .82)).astype(f32), rs_)
def masonry(o):
    """the long wall in the original's even bond, straight and flat; in room 46 its upper part ends at a corner and steps back; both end walls stand at an angle, their courses run to (216, 21) in room 45 and (15, 17) in room 46"""
    from wall_kit import rows, wall, bed, keep_floor
    import castle_kit; fm = castle_kit.FLOOR; w = o.copy(); bed(w, [(-2, -2), (322, -2), (322, 194), (-2, 194)], MORTAR); G = lambda beds, js: wall(w, [q for q in rows(beds, js, dx=-OFF) if q[1][0] > -1 and q[0][0] < 321], STONE, 450 + int(beds[0]) % 7, MORTAR, gap=.72)
    G((-9, 4.5, 18.6, 32, 45.5), [(50, 69, 89.3, 109.2, 129, 148.8, 169, 189, 208.5, 228.6, 249, 268.6, 289, 307, 328, 349.3, 369, 390, 409, 428.5, 448), (50, 66, 83, 98.5, 118, 139, 152, 168, 185, 199, 215, 232, 249, 266, 282, 299, 313, 328, 343, 359, 379, 399, 419, 438.5, 448), (50, 60, 79, 89.3, 109.2, 129, 148.8, 168, 189, 208.5, 215.5, 228.6, 240, 256, 268.6, 289, 307, 328, 349.3, 369, 390, 409, 428.5, 448), (50, 62, 79.5, 99, 119, 138, 153, 168, 189, 197.8, 218.5, 238.5, 250, 260, 279, 298.5, 313, 328, 348, 358, 378, 399, 418, 437, 448)])
    G((45.5, 57, 66, 79.8, 95.4, 109.4, 124.5, 138.4, 152), [(50, 62, 76, 90, 109, 130, 149, 170, 188, 208, 229, 249, 269, 288, 308, 328, 349, 369, 389, 409, 428.5, 448), (50, 80, 110, 140, 170, 200, 230, 260, 290, 320, 350, 380, 410, 448), (50, 62, 80, 98, 110, 130, 150, 170, 180.5, 199, 219, 239, 259, 278, 298, 318, 339, 359, 379, 399, 419, 439, 459, 478, 498, 517, 536, 552, 566),
        (50, 62, 73, 92, 111, 130.5, 150, 169.3, 188.3, 208.3, 227.3, 248, 269, 289, 309, 328.5, 348.5, 368.5, 389, 409, 430, 449.5, 468, 487, 505, 523, 541, 566), (50, 64, 84, 102, 121, 140, 159, 178.6, 198.6, 218.8, 238.6, 259, 279, 299, 319, 338.6, 358, 378, 399, 419, 440, 460, 479, 498, 517, 536, 553, 566), (50, 70, 88, 110, 130.5, 150, 168.8, 189.5, 208.8, 228.6, 248.5, 269, 288.8, 308.8, 328.3, 348.5, 368.5, 388, 409, 431, 451.5, 470, 488, 507, 526, 545, 566), (50, 64, 84, 103, 121, 140, 159, 179, 198.6, 218.6, 238.6, 261, 279.5, 299, 319, 338.6, 358.6, 378.6, 399, 419, 441, 460.5, 478, 497, 516, 535, 552, 566), (50, 73, 92, 111, 130.5, 150, 169.3, 188.3, 208.3, 227.3, 248, 269, 289, 309, 328.5, 348.5, 368.5, 389, 409, 430, 449.5, 468, 487, 505, 523, 541, 566)])
    if OFF:
        # the upper wall beyond its corner: a piece standing further back in smaller stones, then a second corner
        G((-3, 6.5, 14.2, 23.2, 33.2, 41.6, 50, 57.6, 66), [(449.5, 466, 480, 486.5), (449.5, 463, 473.5, 486.5), (449.5, 457, 465, 479, 486.5), (449.5, 461, 470.8, 486.5), (449.5, 462.6, 467.6, 478.8, 486.5), (449.5, 455, 471, 481, 486.5), (449.5, 457, 473, 486.5), (449.5, 464, 480, 486.5)])
        G((-10, 4.5, 18.6, 33, 45.5, 57, 66), [(488, 501.6, 519, 533)] + [(494, 501.6, 511, 533) if k % 2 else (488, 501.6, 520, 533) for k in range(5)]); G((-4, 10, 23.4, 38, 46, 56.4, 66), [(533, 549, 566), (533, 543, 556, 566), (533, 541.6, 556.6, 566), (533, 548.6, 566), (533, 549, 566), (533, 546.6, 558, 566)])
        stairway(w)
        bed(w, [(246, -2), (322, -2), (322, 194), (246, 194)], MORTAR); A, B = (246, 279, 295, 311, 328), (246, 272, 287, 302, 318, 334)
        wall(w, rows((-2, 12, 23.5, 40.5, 50.5, 63.5, 80, 93, 107, 121, 135, 149, 163, 177, 191), [A, (246, 252.5, 260.5, 277, 292, 308, 324), (246, 253.2, 270, 286, 302, 320), (246, 260.5, 277.5, 289.5, 304, 322), (246, 260, 271, 292, 310, 328), (246, 266, 273, 280, 288.6, 303, 321), (246, 262, 280, 293, 309, 327), (246, 280, 289, 302, 320), A, B, A, B, A, B], (15, 17), 260), STONE, 461, MORTAR, gap=.72); w *= (1 - .6 * np.exp(-((GX - 246) / 1.6) ** 2))[..., None]
    else:
        bed(w, [(-2, -2), (50, -2), (50, 194), (-2, 194)], MORTAR); A, B = (-5, 9, 24, 37, 50), (4, 19, 31, 44, 50)
        wall(w, rows((-6, 9, 22, 42, 48.8, 61, 76, 91, 106, 121, 136, 151, 166, 181, 196), [(0, 18, 34, 50), (-6, 10, 27.5, 43, 50), (-8, 7.5, 18.6, 36.3, 50), (2, 16, 28.5, 40, 50), (-6, 8.5, 18.8, 29, 43.5, 50), B, A, B, A, B, A, B, A, B], (216, 21), 26), STONE, 462, MORTAR, gap=.72); w *= (1 - .6 * np.exp(-((GX - 50) / 1.6) ** 2))[..., None]
    return keep_floor(o, w, fm)
def window(o, xc):
    """a slit in the thick wall, evening sky and the shoulder of a hill outside"""
    if not seen(xc - 18, xc + 18): return
    x = X_(xc); under(o, [(x - 15, 4), (x + 15, 4), (x + 15, 41), (x - 15, 41)], .62, 1.5); b = Brush(); b.poly([(x - 10.6, 7), (x + 10.6, 7), (x + 10.6, 37.4), (x - 10.6, 37.4)], ramp(np.array(.05), STONE)); o[:] = b.onto(o, 1)
    q = [[(x + s * a, y0), (x + s * b_, y0), (x + s * b_, y1), (x + s * a, y1)] for s in (-1, 1) for a, b_, y0, y1 in ((5.4, 9.8, 15.4, 20.4), (5.4, 9.4, 20.6, 25.8), (5.4, 9.9, 26.0, 31.4), (11.0, 15.4, 8.4, 16), (11.0, 14.6, 16.2, 24.4), (11.0, 15.6, 24.6, 30.8), (11.0, 14.8, 31, 37.4))]; lum = [1.35, 1.1, 1.3, .95, .80, .95, .75] * 2
    for k in range(5): a0, a1 = np.pi * (1 - k / 5), np.pi * (1 - (k + 1) / 5); q.append([(x + r * np.cos(a), 15.2 - .95 * r * np.sin(a)) for r, a in ((5.3, a0), (9.9, a0), (9.9, a1), (5.3, a1))]); lum.append(1.25)
    q += [[(x - 5.3, 31.0), (x + 5.3, 31.0), (x + 6.4, 36.8), (x - 6.4, 36.8)], [(x - 13.4, 38), (x - 4.6, 38), (x - 5, 43), (x - 13, 43)], [(x - 4.4, 38), (x + 4.4, 38), (x + 4.6, 43), (x - 4.8, 43)], [(x + 4.6, 38), (x + 13, 38), (x + 12.4, 43), (x + 4.8, 43)]]; lum += [1.45, 1.05, 1.2, 1.0]; blocks(o, q, lum, 452, STONE, gap=.22, wob=.3)
    arch = [(x - 5.4, 30.8), (x - 5.4, 15)] + [(x - 5.4 * np.cos(t), 15 - 5.0 * np.sin(t)) for t in np.linspace(0, np.pi, 12)] + [(x + 5.4, 15), (x + 5.4, 30.8)]; c, gx, gy = win(x - 7, 8, x + 7, 32); a = inside(c, arch, .12); g = tex(N3, gx / 40, gy / 14, 1.0); g1 = tex(N1, gx / 60, gy / 12, 1.0); col = mix(V(.95, .74, .47), V(.88, .60, .32), np.clip(sm(gy, 12, 31) + .14 * g + .10 * g1, 0, 1)[..., None])
    hill = np.interp(gx - x, (-6, -4.0, -2.8, -2.0, -.8, .6, 1.4, 3.0, 5.6), (16.2, 15.0, 17.6, 20.8, 23.0, 24.0, 26.6, 28.4, 30.2)) + .5 * g1; col = mix(col, V(.50, .185, .012) * (1 + .22 * g + .12 * g1)[..., None], sm(gy - hill, -.15, .25)[..., None]); far = np.interp(gx - x, (-6, 0, 2, 6), (24, 25.4, 25.0, 26.4)) + .3 * g1; col = mix(col, V(.76, .42, .14) * (1 + .15 * g)[..., None], (sm(gy - far, -.2, .5) * (1 - sm(gy - hill, -.15, .25)))[..., None]); col = col * (1 - .5 * np.exp(-np.maximum(gx - x + 5.4, 0) / .5) - .3 * np.exp(-np.maximum(x + 5.4 - gx, 0) / .3))[..., None]; lay(o, c, col, a)
def torch(o, xc, y, lum):
    """a gilt socket on the wall: the cup, two horns, a tapering tail"""
    if not seen(xc - 6, xc + 6): return
    x = X_(xc); under(o, [(x - 2, y + 1), (x + 4, y + 1), (x + 3.4, y + 12), (x, y + 14.5)], .75, .8, .8, .6); L = lambda v: ramp(np.array(v * lum), GOLD); b = Brush(); b.poly([(x - 2.9, y + 5.4), (x + 2.9, y + 5.4), (x + 2.5, y + 9), (x + 1.2, y + 13.2), (x, y + 14), (x - 1.2, y + 13.2), (x - 2.5, y + 9)], L(.08))
    for s, l in ((-1, 1.0), (1, .72)): p = [(x + s * 3.9, y + 2.4), (x + s * 3.5, y + 4.6), (x + s * 2.6, y + 6.6), (x + s * 2.2, y + 9), (x + s * 1.2, y + 12.4)]; b.line(p, 1.1, L(.12)); b.line(p, .7, L(.62 * l)); b.line([(q - .12, r) for q, r in p[:4]], .28, L(1.0 * l))
    o[:] = b.onto(o); c, gx, gy = win(x - 4, y - 1, x + 4, y + 15); u = (gx - x) / np.interp(gy, (y, y + 5.2, y + 5.4, y + 9, y + 13), (2.0, 2.2, 1.7, 1.7, .6)); g = tex(N3, gx / 14, gy / 14, 1.0); l = (.62 - .30 * (u + .35) ** 2) * (1 + .10 * g) * (1 - .45 * np.exp(-((gy - y - 5.3) / .35) ** 2) - .35 * np.exp(-((gy - y - 9.2) / .3) ** 2)) + .28 * np.exp(-((gy - y - 6.2) / .4) ** 2) + .25 * np.exp(-((gy - y - 10.2) / .4) ** 2); lay(o, c, ramp(l * lum, GOLD), sm((1 - np.abs(u)) * 2, 0, .3) * sm(gy - y, 0, .2) * sm(y + 13.6 - gy, 0, .5)); b = Brush(); b.oval(x, y + .3, 1.9, .55, L(.10)); b.oval(x, y + 13.4, .9, .8, L(.75)); o[:] = b.onto(o)
def stag(o):
    if not seen(226, 268): return
    D = X_(0); sh_ = P([(238.8, 15.4), (242.6, 11.6), (256, 11.6), (259.8, 15), (258.4, 23), (254.6, 30.4), (248.3, 37.4), (242.2, 30.2), (239, 22)]); o[:] = shadow(o, lambda z: z.poly(sh_, V(0, 0, 0)), 1.6, 1.2, .9, .8); b = Brush(); b.poly(sh_, V(.10, .055, .004)); m = V(248.6 + D, 22); b.poly([tuple(m + (V(*p) - m) * .90) for p in sh_], V(.17, .095, .008)); lit = P([(238.9, 17), (239.3, 22), (242.4, 29.8), (248.2, 36.8)]); b.line(lit, 1.0, V(.62, .27, .045)); b.line([(x + .15, y - .2) for x, y in lit], .4, V(.95, .68, .42)); b.line(P([(248.4, 36.8), (254.2, 30), (257.4, 24)]), .7, V(.56, .27, .05)); o[:] = b.onto(o); g = lambda x, y: .10 * tex(N3, x / 9, y / 22, 1.0) + .07 * tex(N1, x / 14, y / 14, 1.0); R = [V(.11, .062, .003), V(.235, .135, .010), V(.365, .220, .020), V(.50, .315, .070), V(.66, .44, .17)]; h = lambda *p: tuple(v + (D if k % 3 == 0 else 0) for k, v in enumerate(p))
    H_ = lambda *p: (p[0] + D, p[1], p[2], p[3] + D, p[4], p[5])
    for s in (-1, 1):
        f = lambda *p: (248.4 + s * p[0] + D, p[1], p[2], 248.4 + s * p[3] + D, p[4], p[5]); blobs(o, [f(3.0, 12.6, 1.1, 8.0, 10.6, 1.35), f(8, 10.6, 1.5, 13, 8.6, 1.5), f(13, 8.6, 1.3, 20.4, 7.2, .3), f(8.6, 10, 1.0, 7.8, 4.4, .3), f(11.4, 9, 1.0, 10.8, 5.4, .3), f(13.4, 8.4, 1.1, 14.4, 4.0, .3), f(14.8, 8.2, .9, 18.0, 4.8, .25), f(12.8, 9.2, .8, 18.2, 10.2, .25), f(10.6, 10.4, .9, 15.8, 12.6, .25), f(8.6, 11.2, .9, 13.0, 14.8, .25)], R, key=(-.45, .75, .5), detail=g, seed=4 + s, ink=.5); blobs(o, [f(4.0, 15.6, 1.3, 7.2, 16.4, 1.0), f(7.2, 16.4, 1.0, 10.0, 18.2, .3)], R, key=(-.45, .75, .5), detail=g, seed=9 + s)
    blobs(o, [H_(248.4, 14.4, 4.0, 248.4, 19, 3.8), H_(248.4, 19, 3.6, 248.4, 26, 2.3), H_(248.4, 26, 2.3, 248.4, 29.6, 2.2)], R, key=(-.45, .6, .6), detail=g, seed=2); b = Brush()
    for s in (-1, 1): b.oval(248.4 + D + s * 2.7, 18.6, .95, .6, V(.02, .01, 0)); b.oval(248.4 + D + s * 2.7 - .3, 18.4, .22, .2, V(.75, .52, .24)); b.line([(248.4 + D + s * 3.6, 17.5), (248.4 + D + s * 1.7, 17.4)], .35, V(.52, .33, .09)); b.oval(248.4 + D + s * 1.05, 29.6, .5, .4, V(.02, .01, 0)); b.line([(248.4 + D + s * 1.6, 21), (248.4 + D + s * 1.0, 27)], .3, V(.12, .066, .004))
    b.line([(247 + D, 31.2), (248.4 + D, 31.6), (249.8 + D, 31.2)], .4, V(.03, .015, 0)); b.line([(247.7 + D, 15), (247.6 + D, 26.5)], .45, V(.55, .35, .10)); o[:] = b.onto(o)
def gargoyle(o, f, dy):
    """a stone beast above the arch, jaws open; f places it (and turns it round for the other end of the hall)"""
    R = [ramp(np.array(v), STONE) for v in (.10, .30, .50, .72, .95)]; sgn = 1 if f(1) > f(0) else -1; h = lambda *p: (f(p[0]), p[1] + dy, p[2], f(p[3]), p[4] + dy, p[5]); g = lambda x, y: .11 * tex(N3, x / 22, y / 22, 1.0) + .09 * tex(N1, x / 14, y / 14, 1.0); key = (.45 * sgn, .7, .5); under(o, [(f(29), 58 + dy), (f(47), 56 + dy), (f(49), 78 + dy), (f(31), 79 + dy)], .8, 1.4)
    blobs(o, [h(32.4, 66, 3.0, 33.6, 73, 3.4), h(33.6, 73, 3.2, 38, 76.4, 2.0), h(34.4, 62.6, 2.4, 36, 68, 3.6)], R, key=key, detail=g, seed=1); blobs(o, [h(36.6, 73.4, 2.6, 41.4, 75.0, 1.9), h(41.4, 75, 1.9, 45.4, 74.4, 1.2)], R, key=key, detail=g, seed=2); b = Brush(); b.poly([(f(38.6), 71 + dy), (f(46.6), 69.4 + dy), (f(46.0), 73.8 + dy), (f(40), 74 + dy)], V(.012, .010, .008)); o[:] = b.onto(o)
    blobs(o, [h(38.0, 65.4, 4.2, 41.6, 67.2, 3.4), h(41.6, 67.4, 3.0, 45.6, 68.0, 1.9)], R, key=key, detail=g, seed=3); blobs(o, [h(37.2, 62.4, 1.5, 42.6, 63.0, 1.2)], R, key=key, detail=g, seed=5); blobs(o, [h(35.4, 61.6, 1.5, 33.0, 57.6, .4)], R, key=key, detail=g, seed=6); blobs(o, [h(39.4, 61.4, 1.3, 41.2, 56.6, .35)], R, key=key, detail=g, seed=7); b = Brush(); b.oval(f(41.2), 64.8 + dy, .95, .65, V(.012, .012, .008)); b.line([(f(39.4), 64.1 + dy), (f(43.0), 64.0 + dy)], .7, V(.05, .05, .035)); b.oval(f(46.4), 67.2 + dy, .4, .35, V(.012, .012, .008))
    for q, l in ((40.6, .8), (42.0, 1.3), (43.3, .8), (44.5, .9), (45.6, 1.5)): b.poly([(f(q - .42), 69.8 + dy), (f(q + .42), 69.7 + dy), (f(q), 69.9 + l + dy)], V(.42, .40, .35)); b.poly([(f(q - .8), 74.2 + dy), (f(q), 74.1 + dy), (f(q - .4), 74 - l * .8 + dy)], V(.34, .32, .28))
    for k in range(9): a_ = 2.1 + k * .42; b.line([(f(36.6 + 3.6 * np.cos(a_)), 67 + 4.6 * -np.sin(a_) + dy), (f(35.4 + 5.6 * np.cos(a_ + .12)), 67.6 + 6.6 * -np.sin(a_ + .12) + dy)], .55, V(.045, .045, .030)); b.line([(f(36.9 + 3.6 * np.cos(a_)), 67 + 4.6 * -np.sin(a_) + dy), (f(35.8 + 5.4 * np.cos(a_ + .12)), 67.4 + 6.4 * -np.sin(a_ + .12) + dy)], .28, V(.44, .42, .37))
    b.line([(f(42.0), 66.4 + dy), (f(43.6), 65.9 + dy), (f(45.2), 66.4 + dy)], .3, V(.07, .07, .05)); b.line([(f(39.6), 68.4 + dy), (f(42.6), 69.0 + dy), (f(45.8), 68.6 + dy)], .3, V(.07, .07, .05))
    [b.line([(f(30.6 + k * 1.3), 67 + 1.6 * k + dy), (f(33.4 + k * 1.2), 69.4 + 1.9 * k + dy)], .4, V(.05, .05, .03)) for k in range(4)]; o[:] = b.onto(o)
def gothic(o):
    """the pointed doorway in the end wall: rolls of stone one inside the other, a leaf of tracery on each side, the dark beyond"""
    if N_ == 45: limbs = [([(33.2, 77.6), (28.4, 84), (22, 94), (16.4, 105), (13.4, 117), (12.6, 138), (13.2, 158), (15.2, 177)], 1), ([(35.0, 77.6), (39.4, 85), (44.6, 95.6), (48.4, 106.6), (49.8, 118), (50.2, 134), (50.2, 150)], -1)]; inner = [(34, 80), (28, 90), (21, 104), (18.4, 118), (18.4, 180), (62, 180), (62, 142), (49, 142), (49, 108), (43, 94)]; leaf = [[(26.8, 95), (25.6, 102), (21.0, 109.6), (19.8, 112), (20.6, 106)], [(39.0, 95), (40.6, 100.4), (44.6, 106), (43.8, 101.4)]]; f, dy = (lambda x: x), 0
    else: limbs = [([(261.0, 84.6), (256.4, 91), (250.6, 100), (247.0, 109.6), (246.0, 121), (246.0, 142), (247, 164)], 1), ([(263.4, 84.6), (269.4, 92), (277, 102.4), (282.6, 113.6), (284.8, 124), (285.0, 146), (284.0, 166), (281.6, 186)], -1)]; inner = [(262.4, 87), (256, 97), (251.6, 110), (251.0, 122), (251.0, 170), (256, 186), (276, 188), (279, 166), (279.4, 124), (276, 112), (269, 98)]; leaf = [[(257.6, 100), (257.0, 105), (252.4, 110.6), (252.6, 106)], [(269.4, 99), (270.4, 105), (276.6, 111.6), (275.0, 106)]]; f, dy = (lambda x: 297 - x), 5
    b = Brush(); b.poly(limbs[0][0] + limbs[1][0][::-1], V(.006, .006, .003)); b.poly(inner, V(.006, .006, .003)); o[:] = b.onto(o); b = Brush(); L = lambda v: ramp(np.array(v), STONE)
    for pts, s in limbs:
        p = np.array(pts, f32); t = np.linspace(0, len(p) - 1, 60); p = np.stack([np.interp(t, np.arange(len(p)), p[:, j]) for j in (0, 1)], -1); k_ = np.ones(9) / 9; p = np.stack([np.convolve(np.pad(p[:, j], 4, 'edge'), k_, 'valid') for j in (0, 1)], -1); d = np.gradient(p, axis=0); n = np.stack([-d[:, 1], d[:, 0]], -1); n /= np.hypot(*n.T)[:, None] + 1e-6; n *= np.sign((n[:, :1].mean() or 1) * s)
        for k, (l, w) in enumerate(((.46, 1.3), (.60, 1.5), (.42, 1.2), (.30, 1.1))): q = [tuple(v) for v in p + n * (k * 1.75)]; b.line(q, w + .7, L(.04)); b.line(q, w, L(l * .52)); b.line([(x - .22 * s, y - .12) for x, y in q], w * .34, L(l * 1.25)); fade = N_ == 45 and s < 0; [b.line([q[j], q[j + 1]], w + .8, L(l * .52 * max(0, 1 - (q[j][1] - 98) / 22) + .01)) for j in range(len(q) - 1) if fade and q[j][1] > 98]
    for p in leaf: b.poly(p, L(.30)); b.line(p[:3], .5, L(.62)); b.line([p[0], p[-1], p[2]], .3, L(.10))
    ax, ay = (34.1, 76.6) if N_ == 45 else (262.2, 83.4)
    for k, (dx, dy_, r) in enumerate(((-2.2, -.4, 1.3), (2.2, -.4, 1.3), (0, -1.4, 1.6))): b.oval(ax + dx, ay + dy_, r + .3, r + .3, L(.05)); b.oval(ax + dx, ay + dy_, r, r, L(.42)); b.oval(ax + dx - .3, ay + dy_ - .35, r * .5, r * .45, L(.72))
    o[:] = b.onto(o); gargoyle(o, f, dy)
def gallery(o):
    """the balcony: hand rail on little arches, posts, boards fanning away from the eye, the mouldings along its edge"""
    c, x, y = win(0, 42, 320, 82); X = x + OFF; A0, A1 = 39.4, 566.6; al = sm(X - A0, 0, .5) * sm(A1 - X, 0, .5); u = (X - 57.3) / 35.95; i = np.clip(np.round(u), 0, 14); dx = (u - i) * 35.95; ad = np.abs(dx); g = tex(N3, x / 70 + OFF, y / 7, 1.0); g1 = tex(N1, x / 40 + OFF, y / 10, 1.0); wood_ = lambda L: ramp(np.clip(L, 0, 1), WOOD)
    # boards
    f = (X - 250) / (y + 10) * 83 / 4.7; f = f + 40; k = np.floor(f).astype(int); r = f - k; e = np.minimum(r, 1 - r) * 4.7; gr = tex(N3, f * .9, y / 60, 1.4) ; gr1 = tex(N1, f * .35, y / 30 + k * .7, 1.2); L = (.50 + .30 * hash1(k + 60, 61) - .22 * r) * (1 + .20 * gr + .14 * gr1) * mix(.40, 1.0, sm(y, 59, 65)) * (1 - .45 * np.exp(-np.maximum(73 - y, 0) / .8)); lay(o, c, wood_(L) * mix(.12, 1, sm(e, .06, .55))[..., None], sm(y - 59.4 - .5 * hash1(k + 9, 62), 0, .5) * sm(73 - y, 0, .3) * sm(X - 61, 0, 8) * sm(556 - X, 0, 12))
    # shadow the rail and posts throw on what is behind them
    o[c] *= (1 - .55 * np.exp(-((dx - 2.4) / 1.8) ** 2) * sm(y, 58, 62) * sm(73 - y, 0, 1) * al)[..., None]
    # arches
    v = ((17.97 - ad) / 15.5) ** 2 + (np.maximum(60.2 - y, 0) / 11.6) ** 2; d = (1 - np.sqrt(v)) * 11.6; d = np.where(y > 60.2, ad * -1 + 2.4, -d) ; d = np.where(y > 60.2, d, np.minimum(d, 99)); body = sm(d, -.12, .16) * sm(y - 47.3, -.1, .2) * sm(63 - y, 0, .3); L = (.20 + .10 * g + .06 * g1) + .52 * np.exp(-((d - .55) / .42) ** 2) * np.where(dx < 0, 1.0, .72) - .10 * np.exp(-((d - 1.7) / .5) ** 2) + .16 * np.exp(-((y - 50.0) / .4) ** 2) * sm(d, 2, 3); lay(o, c, wood_(L), body * al)
    # capital, shaft, foot
    t = y - 62; w = np.select([t < .7, t < 1.9, t < 3.4, t < 9.2, t < 10.4], [3.9 + 0 * t, 4.2 + 0 * t, 4.2 - 1.3 * (t - 1.9), 2.3 + .12 * np.maximum(t - 7, 0) ** 2, 4.6 + 1.2 * (t - 9.2)], 6.6 - .5 * np.abs(t - 12.4)); q = dx / w; L = (.44 - .26 * q - .26 * q * q) * (1 + .16 * g + .12 * g1) + .24 * np.exp(-((t - 1.2) / .4) ** 2) - .25 * np.exp(-((t - 2.2) / .25) ** 2) + .16 * np.exp(-((t - 11.0) / .4) ** 2) - .22 * np.exp(-((t - 12.2) / .22) ** 2) + .20 * np.exp(-((t - 13.2) / .4) ** 2) + .12 * np.exp(-((dx + 1.0) / .35) ** 2) * sm(t, 3.4, 4) * sm(9 - t, 0, 1)
    foot = sm(w - ad, -.1, .25) * sm(t, 0, .2) * sm(14.9 - t, 0, .3)
    # the edge of the floor: a dashed bead between two fillets, its underside in shadow
    m = y - 72.6; bead = np.abs(((X + 4) / 12.0) % 1 - .5) * 2; L2 = (.17 + .05 * g) + .30 * np.exp(-((m - 1.0) / .75) ** 2) * sm(.93 - bead, 0, .06) * (1 + .25 * g1) + .16 * np.exp(-((m - .1) / .2) ** 2); lay(o, c, wood_(L2), sm(m, 0, .2) * sm(3.4 - m, 0, .3) * al); lay(o, c, wood_(L), foot * al); lay(o, c, np.broadcast_to(V(.006, .005, .002), x.shape + (3,)), .85 * sm(m, 3.4, 3.7) * sm(82 - y, 0, 5) * al * (1 - foot))
    # hand rail
    m = y - 44; L = (.30 + .12 * g + .08 * g1) + .58 * np.exp(-((m - .65) / .55) ** 2) * (1 + .12 * g1) - .16 * sm(m, 1.7, 2.4); lay(o, c, wood_(L), sm(m, 0, .25) * sm(3.6 - m, 0, .2) * al)
POSTS = ((62.2, 1.9, 158, 1), (147.6, 9.6, 141, -1), (243.4, 8.8, 158.4, 1), (339.6, 9.4, 141, 1), (435.2, 8.2, 158, 1), (547.2, 7.6, 158, 1))
def posts(o):
    for k, (x, w, y1, lit) in enumerate(POSTS):
        if not seen(x - 6, x + 6): continue
        x = X_(x); under(o, [(x - w / 2, 77), (x + w / 2 + 1, 77), (x + w / 2 + 1, y1 + 1), (x - w / 2, y1 + 1)], .6, 1.4, 1.2 * lit, .4); beam(o, (x, 76.4), (x, y1), w, w, WOOD, 60 + k, .62, lit, .14); c, gx, gy = win(x - w / 2 - 1, 76, x + w / 2 + 1, y1 + 1); s = (gx - x) * lit + w / 2; g = tex(N3, gx / 8, gy / 60, 1.0); lay(o, c, ramp(.86 + .12 * g, WOOD), .95 * np.exp(-((s - .75) / .5) ** 2) * sm(gy, 76.6, 77.4) * sm(y1 - gy, 0, .6))
        if w > 5: lay(o, c, np.broadcast_to(V(.02, .01, .0), gx.shape + (3,)), .5 * sm(s - w + 2.0, 0, 2) * sm(w - s, 0, .1))
def cloths(o):
    for x0, x1, dk, sd in ((95.2, 138.2, -.72, 21), (384.2, 428.4, .62, 22)):
        if not seen(x0 - 8, x1 + 8): continue
        a, b_ = X_(x0), X_(x1); under(o, [(a, 82), (b_ + 2, 82), (b_ + 2, 140), (a, 140)], .75, 1.6, 1.0, 1.0); beam(o, (a - 5.6, 84.4), (b_ + 4.0, 84.4), 1.7, 1.7, GOLD, sd, .85, -1, .08); hanging(o, a, b_, lambda x: 81.2 + 0 * x, lambda x: 137.6 + 0 * x, 8.4 if sd == 21 else 6.6, sd, .92, dark=dk, fringe=4.4, P=15.0, amp=4.4, nz=3.0, ph=.2); b = Brush()
        for x in (a - 5.6, b_ + 4.0): b.oval(x, 84.4, 1.2, 2.8, V(.05, .025, 0)); b.oval(x, 84.4, .8, 2.4, ramp(np.array(.55), GOLD)); b.oval(x - .2, 83.6, .35, 1.0, ramp(np.array(.95), GOLD))
        o[:] = b.onto(o)
def spill(o):
    """what has been spilt on the flags"""
    if N_ == 45: c, x, y = win(210, 140, 236, 157); r = ((x - 223) / 8.6) ** 2 + ((y - 148.6) / 4.0) ** 2 + .30 * tex(N1, x / 14, y / 9, 1.0) + .16 * tex(N3, x / 14, y / 9, 1.0); y_ = lum_(o[c]); lay(o, c, ramp(np.clip(y_ * 1.7 + .30, 0, 1), GOLD), .90 * sm(1.0 - r, 0, .25))
def bottle(o, a, b_, w=3.2):
    """a squat bottle of thick green glass lying on the flags: a the foot, b_ the mouth; stout body, round shoulders, short neck with a lip"""
    G = ((0, (.0, .04, .0)), (.35, (.02, .16, .02)), (.62, (.05, .32, .03)), (.85, (.28, .46, .10)), (1, (.62, .72, .48))); a, b_ = V(*a), V(*b_); l = float(np.hypot(*(b_ - a))); e = (b_ - a) / l; n = V(-e[1], e[0]); n = n if n[1] < 0 else -n; h = w / 2
    under(o, [tuple(a + V(-.3, h * .5)), tuple(a + e * l * .66 + V(0, h * .6)), tuple(b_ + V(0, .5)), tuple(b_ + V(.8, 1.3)), tuple(a + e * l * .6 + V(1.2, h + .9)), tuple(a + V(.4, h + .8))], .75, .45)
    c, x, y = win(min(a[0], b_[0]) - w, min(a[1], b_[1]) - w, max(a[0], b_[0]) + w, max(a[1], b_[1]) + w); t = ((x - a[0]) * e[0] + (y - a[1]) * e[1]) / l; v = (x - a[0]) * n[0] + (y - a[1]) * n[1]
    r = h * np.interp(t, (0, .03, .08, .54, .62, .69, .75, .91, .915, .985, 1), (.80, .93, 1, 1, .90, .62, .42, .38, .52, .52, .44)); u = v / r; L = .34 + .30 * u + .42 * np.exp(-((u - .50) / .17) ** 2) * sm(t, .06, .14) * (1 - .55 * sm(t, .5, .62)) + .20 * np.exp(-((u + .62) / .20) ** 2) - .22 * np.exp(-(t / .05) ** 2) + .06 * tex(N1, x / 9, y / 9, 1.)
    lay(o, c, ramp(np.clip(L, .03, .95), G), sm(r - np.abs(v), -.06, .16) * sm(t * l, -.05, .12) * (1 - sm((t - 1) * l, -.12, .05)))
FRUIT = ((0, (.12, .02, .0)), (.4, (.48, .13, .01)), (.7, (.82, .38, .08)), (1, (.98, .72, .42))); APPLE = ((0, (.08, .01, .0)), (.4, (.36, .02, .01)), (.7, (.62, .12, .03)), (1, (.90, .55, .20)))
def scraps(o):
    dark = lambda x, y, r: under(o, [(x - r, y), (x + r + .8, y), (x + r + .8, y + r * .8), (x - r, y + r * .8)], .8, .6, .3, r * .5)
    if N_ == 45:
        dark(186, 166.2, 2.2); ball(o, 186, 166, 2.1, 2.0, APPLE, 1.1, 1); dark(206.6, 170.4, 2.6); ball(o, 206.6, 170.2, 2.5, 2.4, FRUIT, 1.05, 2); bottle(o, (108.6, 177.2), (102.8, 172.4), 3.0); bottle(o, (174.4, 188.0), (168.0, 185.8), 3.0); dark(146.6, 189, 3.2); ball(o, 146.4, 188.8, 3.6, 1.8, GOLD, .95, 3); dark(225.4, 189.4, 2); ball(o, 225.4, 189.2, 2.2, 1.3, GOLD, .75, 4)
    else:
        bottle(o, (147.6, 185.4), (155.4, 179.6), 3.6); dark(165.4, 188.4, 4); ball(o, 165.4, 188.0, 4.1, 3.7, GOLD, 1.05, 5); b = Brush(); b.oval(166.4, 187.0, 1.5, 1.2, V(.30, .15, .02)); b.oval(166.6, 187.3, 1.0, .75, V(.10, .04, .0)); p = [(122, 178.8), (126, 179.4), (129.6, 178.8), (132.4, 181), (134.2, 184)]; b.line([(x, y + .5) for x, y in p], 1.1, V(.04, .02, 0)); b.line(p, .8, V(.50, .28, .05)); b.line([(x, y - .2) for x, y in p], .28, V(.90, .62, .30)); o[:] = b.onto(o)
def table(o):
    """the long table: planks end on in both views, a lit front edge, the dark under it, the bench"""
    if N_ == 45: xl, xr = 0, 330; ends = (267.4, 264.4, 263.6, 270.4, 271.0, 271.4)
    else: xl, xr = -10, 129; ends = (126.6, 126.0, 128.0, 129.4, 130.0, 130.4)
    left = N_ == 45; x0, x1 = (266, 330) if left else (-10, 128); under(o, [(x0, 158), (x1, 158), (x1 + 2, 188), (x0 + 2, 188)], .86, 3.0)
    for lx, w, y1 in (((268.6, 3.0, 175), (282.4, 3.2, 193)) if left else ((3.4, 6.0, 193), (82, 4.0, 193), (124, 4.0, 180))): beam(o, (lx, 170), (lx, y1), w, w, WOOD, 71 + int(lx), .55, 1, .14)
    for k in range(6): y = 153.8 + 3.45 * k; L = (.74, .92, 1.0, .90, .98, .82)[k]; a, b_ = ((ends[k], y), (326, y)) if left else ((-6, y), (ends[k], y)); beam(o, a, b_, 3.5, 3.6, WOOD, 80 + k, L * 1.10, -1, .10)
    c, x, y = win(x0 - 3, 151, x1 + 4, 180); g = tex(N3, (x + OFF) / 60, y / 6, 1.0); a = sm(x - (271 if left else -9), 0, .4) * sm((330 if left else 129.6) - x, 0, .4); lay(o, c, ramp(.24 + .06 * g + .50 * np.exp(-((y - 174.1) / .35) ** 2), WOOD), a * sm(y - 173.6, 0, .2) * sm(177.2 - y, 0, .3))
    if not left: beam(o, (-6, 185.8), (107, 186.4), 3.6, 3.4, WOOD, 88, .85, -1, .14); [beam(o, (lx, 188), (lx, 193), 2.6, 2.6, WOOD, 90 + lx, .5, 1, .1) for lx in (20, 60, 98)]
def chair(o):
    if N_ != 46: return
    p = [(125, 142), (128.4, 138), (130.6, 133.4), (133.2, 138.4), (135.6, 143), (136.6, 152), (137.0, 176), (133, 177), (123, 176), (121, 160)]; under(o, p, .7, 1.4, 1.4, .6); c, x, y = win(119, 132, 139, 179); g = tex(N3, x / 7, y / 70, 1.0); lay(o, c, ramp(.20 + .06 * g, WOOD), inside(c, p, .15)); b = Brush(); q = [(130.6, 134.2), (133.0, 138.8), (135.2, 143.4), (136.1, 152), (136.4, 176.6)]; b.line(q, 1.7, V(.05, .025, .0)); b.line(q, 1.2, ramp(np.array(.48), WOOD)); b.line([(x_ - .25, y_) for x_, y_ in q], .42, ramp(np.array(.92), WOOD)); b.line([(130.4, 134), (128.4, 138.2), (125.4, 142)], .8, ramp(np.array(.45), WOOD)); b.oval(130.6, 133.6, 1.0, 1.3, ramp(np.array(.70), WOOD)); b.oval(134.4, 178, 1.2, .9, ramp(np.array(.35), WOOD)); o[:] = b.onto(o)
def fill(rgb, m):
    """the original without its people: their places take the light of what is round them"""
    w = (~hall_cast.grow(m, 1)).astype(f32); B = lambda a, r: np.asarray(Image.fromarray(a.astype(f32), 'F').filter(ImageFilter.GaussianBlur(r)), f32) if False else blur(a.astype(f32), r); W_ = B(w, 7) + 1e-3; return np.where(m[..., None], np.stack([B(rgb[..., j] * w, 7) / W_ for j in range(3)], -1), rgb).astype(f32)
def main():
    from paint_rooms import original
    web, n = sys.argv[1], N_; rgb = original(web, n)[1]; still, moving, everybody, full = hall_cast.cast(web, n); o = masonry(base(walls)); a_ = full.astype(int); brown = (a_[..., 0] > a_[..., 2] * 1.7 + 14); o = pave(o, web, n, hall_cast.grow(everybody | brown | (a_[..., 1] > a_[..., 0] * 1.5 + 30)), tone=(1.0, .86, .76), gain=1.05)
    for x, y, l in ((118.8, 17, .95), (211.6, 17, 1.0), (284.4, 17, 1.0), (387.4, 17, .95)): torch(o, x, y, l)
    window(o, 168.6); window(o, 328.8); stag(o); gothic(o); cloths(o)
    for x in (188.8, 327.8): torch(o, x, 102, 1.1)
    spill(o); posts(o); gallery(o); table(o); chair(o); G0 = o.copy(); o = relight(fill(full.astype(f32), everybody), o)
    wood_ = sm(G0[..., 0] - 1.9 * G0[..., 2], .03, .16)[..., None]; o = mix(o, mix(o, G0, .22 * sm(GX + OFF, 575, 500)[..., None]), wood_); k_ = sm(o[..., 0] - 2.2 * o[..., 1], .02, .16)[..., None] * (np.abs(GY - 110) < 32)[..., None]; o = np.clip(mix(o, o * V(.70, .74, .74), k_) * V(1.05, .985, .91), 0, 1); o *= (1 - .55 * np.exp(-((GY - 141.4) / 1.6) ** 2) * (1 - wood_[..., 0]) * sm(GX + OFF, 56, 66) * sm(562 - GX - OFF, 0, 10))[..., None]; o = o.astype(f32); scraps(o)
    m = Image.fromarray((everybody * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(Q * 1.1)); k = np.asarray(m, f32) / 255; o *= (1 - .62 * np.roll(np.roll(k, int(1.4 * Q), 0), int(.5 * Q), 1))[..., None]; o = o * sm(GY, 0, 4)[..., None]
    a = np.repeat(np.repeat(still, SS, 0), SS, 1); crowd = lambda z: (z * (1 - a[..., 3:]) + a[..., :3] * a[..., 3:]).astype(f32); nm = 'sprite_'; tx = X_(188.8 if n == 45 else 327.8); hx = 181 if n == 45 else 0; fl = flames(hx, 92, (0, -4, 16, 15), [(tx, 102.6, 4.4, 10.5, 1.3), (tx - .9, 102.6, 2.6, 7.4, 2.7), (tx + 1.0, 102.6, 2.6, 7.0, 4.2)])
    sp = {nm + ('044a' if n == 45 else '044b'): (fl, (0, -4, 16, 15))}
    for k, v in moving.items(): f = json_box(web, n, k); sp[nm + k] = (v, (0, 0, f[0], f[1]))
    finish_plain(None, web, n, o, sp, crowd, dict(ambient=.46, lights=[[X_(188.8), 104, 85, .5], [X_(327.8), 104, 85, .5]] if n == 45 else [[8, 104, 95, .55]]));  glow(web, n, crowd(o), tx, 104, 80, .24, [1098 if n == 45 else 1099])
    if n == 46: from lift_light import lift; lift(web, 46)
def json_box(web, n, k): h = next(h for h in json.load(open(f'{web}/assets/room{n}/room.json'))['hotspots'] if (h.get('sprite') or '')[8:12] == k); im = Image.open(f'{web}/assets/room{n}/sprites/{k}.png'); return im.width // h['frames'], im.height
if __name__ == '__main__': main()
