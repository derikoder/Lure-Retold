#!/usr/bin/env python3
"""Usage: paint_ivy_tower.py <web_dir>    Paints Rooms 8, 11, 22 and 25 (The Alley): the brick wall with its round-headed doorway between two buttresses, ivy all over, red earth."""
from roof_kit import *
from paint_dark_alley import red_earth
from old_stone import old_wall as carved
# the wall, course by course as in the original: (top, foot), joints
W_ = [((-1.6, 5.2), (113.6, 124.6, 141.4, 158.4)), ((5.9, 12.2), (108.6, 118, 134.5, 148.5, 159.6)), ((13, 19.4), (100.6, 109.5, 126, 142.4, 158.4)), ((20, 26.6), (104.6, 119.5, 134.5, 150.5, 158.4)), ((27.2, 34.2), (103.6, 111.4, 128.5, 143.5, 157)), ((34.9, 41.2), (101, 106.5, 120.5, 137, 150.5, 157)), ((41.8, 47.2), (101, 112.4, 128.5, 142, 157)), ((47.8, 54), (101, 106.6, 120.8, 136.5, 150.8, 159)), ((54.8, 61.9), (100, 113.4, 129.6, 145.6, 158.6)), ((62.8, 69.2), (100, 106.5, 121.4, 137, 151.4, 160)), ((69.9, 76.2), (100, 113.4, 129.6, 144.5, 160)),
    ((77, 84.2), (100, 106.5, 114)), ((77, 83.4), (143.6, 151, 162)), ((84.9, 91.9), (100, 106.4)), ((84.4, 91.2), (154.6, 164)), ((92.8, 100), (100, 108.6)), ((92, 99.2), (150.6, 162)), ((100.9, 107.2), (100, 108.6)), ((100, 106.4), (150.6, 162)), ((108, 114.8), (100, 108.6)), ((107, 113.4), (150.6, 161)), ((115.6, 122.6), (100, 108.6)), ((123.6, 130.4), (100, 108.6))]
JAMB = [[(108.9, t), (113.1, t), (113.1, e), (108.9, e)] for t, e in ((92.8, 100), (100.9, 107.2), (108, 115), (115.8, 123), (123.8, 130.4), (131.4, 136.6))] + [[(146, t), (150.2, t), (150.2, e), (146, e)] for t, e in ((92, 99.2), (100, 106.4), (107, 113), (114, 121), (121.8, 129), (130, 135.4))]
ARCH = [[(125, 72.8), (140, 72.8), (139.8, 76.4), (137.4, 82), (126.6, 82), (125, 77)], [(119, 77), (124.4, 75.8), (126.2, 81.8), (119.4, 84.4), (115, 80.6)], [(110.2, 84), (114.6, 80.6), (119.2, 84.4), (115.2, 87), (110.6, 85.6)], [(106, 85.6), (110.4, 85), (115.2, 87.2), (114.2, 91.4), (113.2, 92.2), (106, 92.2)], [(140.2, 76.2), (142.6, 77), (145.8, 80), (142.6, 84.8), (137.8, 82)], [(146, 80.2), (150.2, 83.4), (146.4, 88), (142.8, 84.9)], [(150.4, 83.6), (152.6, 84), (154.2, 90.8), (147.8, 91.2), (146.4, 88.2)]]
def buttress(xc, x0, x1, s, cuts):
    """the stones of a buttress seen at an angle: level at eye height, tilting more and more above and below"""
    ys_ = (3.5, 12, 20.6, 29.4, 37.4, 45.5, 54.2, 63, 71.5, 80, 89, 98, 107, 116, 125, 134, 143, 152, 161); f = lambda y, x: y + s * np.interp(y, (3, 20, 54, 90, 140, 165), (.70, .56, 0, -.42, -.66, -.75)) * (x - xc); out = []
    for k, (t, e) in enumerate(zip(ys_, ys_[1:])):
        c = cuts[k % len(cuts)]; js = (x0, x1) if c is None else (x0, c, x1)
        out += [[(u, f(t, u) + .35), (v, f(t, v) + .35), (v, f(e, v) - .35), (u, f(e, u) - .35)] for u, v in zip(js, js[1:])]
    return out
def main():
    from paint_rooms import original
    web = sys.argv[1]; rgb = original(web, 22)[1]; a = rgb.astype(int); r, g, bl = a[..., 0], a[..., 1], a[..., 2]; yy, xx = np.mgrid[0:192, 0:320]; box = lambda x0, y0, x1, y1: (xx >= x0) & (xx < x1) & (yy >= y0) & (yy < y1); sat = a.max(-1) - a.min(-1); y0 = lum_(rgb.astype(f32) / 255); gr = greens(rgb) | (g > r * 1.15) & (g > bl + 30); grey = (sat < 12) & (y0 > .08); red = ((r > g * 1.7) & (r > 40) | (r > g + 45) & (r > bl + 60)) & (yy > 132)
    o = np.zeros((H, W, 3), f32) + V(.004, .004, .004)
    # ---- masonry: each stone takes the light the original gives it and sinks into the dark where the original's speckle thins out
    F_ = field(rgb, gr, 1.5); far = lambda z, r_: sm(up(blur((grey & z).astype(f32), r_) / (blur((~gr & z).astype(f32), r_) + .05)), .16, .62)
    def lit(o, polys, zone, r_, **k): w = o.copy(); carved(w, polys, F_, GREY, bed=.07, own=.14, **k); m = far(zone, r_)[..., None]; return (o * (1 - m) + w * m).astype(f32)
    o = lit(o, [[(u, t), (v, t), (v, e), (u, e)] for (t, e), js in W_ for u, v in zip(js, js[1:])], box(100, 0, 166, 134), 2.4, seed=1, gap=.26, round_=2.0, wob=.20, gain=1.72, relief=1.05)
    for z, q, s in ((box(81, 8, 100, 160), buttress(91, 82.4, 99.4, 1, (90.4, None, 93.4, 87.6)), 3), (box(199, 20, 214, 165), buttress(206, 200, 212.6, -1, (None, 207.4, None)), 4)): o = lit(o, q, z, 2.6, seed=s, gap=.24, round_=1.9, wob=.20, gain=1.85, relief=1.1)
    b = Brush(); b.poly([(113.2, 140), (113.2, 92), (115, 87), (119.3, 84.3), (126.4, 81.8), (137.6, 81.8), (142.6, 84.7), (146.2, 88.2), (147.6, 91.4), (146, 92), (146, 140)], V(.004, .004, .004)); o = b.onto(o, 1).astype(f32); o = lit(o, ARCH + JAMB, box(105, 72, 156, 138), 1.3, seed=7, gap=.10, round_=1.5, wob=.16, gain=2.15, relief=1.1)
    # ---- earth, then the ivy: one leaf for every green stroke
    o = red_earth(o, rgb, red, np.zeros((192, 320), bool), 134)
    d_ = up(blur(gr.astype(f32), 1.1)); o = (o * (1 - .72 * sm(d_, .16, .55))[..., None]).astype(f32)
    creep = gr & (box(110, 26, 157, 43)); o = leafage(o, rgb, creep, 31, (.9, 1.4), .7, 1.15, .4, .6); o = leafage(o, rgb, gr & ~creep, 32, (1.5, 2.4), .75, 1.18)
    for n in (8, 11, 22, 25): finish(None, web, n, o, {}, light=dict(ambient=.84, lights=[[130, 155, 110, .16]]))       # the game uses this one picture for four alleys
if __name__ == '__main__': main()
