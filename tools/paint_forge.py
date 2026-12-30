#!/usr/bin/env python3
"""Usage: paint_forge.py <web_dir>    Paints Room 28 (the forge): pools of furnace light on clay walls and heavy timbers, the stone furnace, tools, anvil, trodden floor. Everything is traced from the original."""
from fan_kit import *
from forge_things import furnace, anvil, rack, sword as hang_sword, chair, lock, notice
WOOD = ramp_of([(48, 16, 0), (60, 20, 0), (69, 24, 0), (85, 32, 4), (97, 44, 12), (109, 48, 12), (121, 60, 16), (138, 77, 24), (154, 89, 36), (190, 130, 56)])
IRON = ramp_of([(40, 28, 28), (56, 40, 40), (69, 52, 52), (81, 65, 65), (105, 85, 85), (130, 109, 109), (146, 130, 130), (195, 162, 162)])
def main():
    from paint_rooms import original
    web = sys.argv[1]; rgb = original(web, 28)[1]; a = rgb.astype(int); lit = a.sum(-1) > 40; grey = lit & (a[..., 0] - a[..., 2] < 30); o = np.zeros((H, W, 3), f32) + V(.004, .003, .002); S_ = lambda *k, **z: band(o, rgb, *k, **z)
    # ---- the walls
    toolsL = area([(82, 59), (107, 59), (107, 71), (82, 71)]) & (grey | (YY > 200)); sword = grow(area([(81, 58), (90, 58), (107, 64), (107, 71), (98, 71), (81, 63)]), 0); shoes = area([(142, 65), (181, 65), (181, 75), (142, 75)]); hang = area([(77, 80), (98, 80), (98, 118), (77, 118)])
    full = area([(72, 48), (117, 62), (117, 134), (109, 142), (99, 158), (72, 158)]) | area([(118, 62), (212, 62), (212, 80), (118, 80)]) | area([(212, 62), (258, 44), (258, 80), (212, 80)]) | area([(160, 82), (211, 82), (211, 136), (160, 136)])
    beams = area([(72, 77), (117, 78), (212, 78), (257, 77), (257, 84), (72, 84)]) | area([(114, 60), (121, 60), (121, 136), (114, 136)]) | area([(211, 60), (217, 60), (217, 136), (211, 136)]); daub(o, rgb, full, WOOD, hide=sword | shoes | hang & ~area([(90, 97), (97, 97), (97, 118), (90, 118)]) | beams | grey, seed=2, gain=1.0)
    # ---- posts and beams
    hid = hang | grey
    for k, (y0, y1, l, r) in enumerate(((62, 80, 115, 120), (83, 135, 115, 122.6), (83, 135, 124, 129), (62, 80, 211, 215.6), (83, 135, 211, 216), (83, 135, 160, 165), (83, 131, 165, 171), (83, 137, 172, 176), (83, 135, 191, 196.4))): S_(y0, y1, [(0, l)], [(0, r)], WOOD, seed=10 + k, vert=True, r=2.6, hide=hid)
    S_(119, 213, [(119, 57), (124, 55), (208, 55), (213, 57)], [(0, 64)], WOOD, seed=1, r=3.); S_(73, 257, [(73, 81), (79, 77), (117, 78.4), (212, 78.4), (251, 77), (257, 81)], [(0, 84)], WOOD, seed=3, r=2.6, hide=grow(grey, 1))
    S_(73, 117.4, [(73, 31.4), (86, 31.6), (96, 38.6), (117.4, 54.6)], [(73, 44.6), (80, 46), (100, 54.6), (117.4, 62.4)], WOOD, seed=4, r=2.6); S_(213, 258, [(213, 54.6), (234, 39), (245, 31.6), (258, 31.4)], [(213, 62.4), (231, 54.6), (250, 46), (258, 44.6)], WOOD, seed=5, r=2.6)
    # ---- the shelves with their hammers, the notice, the skin hung to dry
    notice(o, WOOD, IRON)
    fur = area([(217, 84), (260, 84), (260, 169), (246, 169), (240, 160), (228, 158), (224, 146), (217, 138)]); up_ = ~fur & (YY < 139)
    M = area([(198, 83), (207, 83), (207, 98), (198, 98)]) & (a[..., 0] > 140); und = up(grow(M, 0).astype(f32)); o *= (1 - .55 * np.roll(blur(und, 5), (4, 4), (0, 1)))[..., None]; tinted(o, rgb, M, None, .06, .34, .9, 4)
    # ---- the sword, the horseshoes, the chains: too fine for the original's pixels, drawn along them
    hang_sword(o, WOOD, IRON); lock(o, IRON); b = Brush()
    for cx, cy in ((147, 70.8), (155, 69.8)):
        t = np.linspace(-.62 * np.pi, .62 * np.pi, 40); p = [(cx + (2.45 - .5 * max(0, abs(v) - 1.4)) * np.sin(v), cy - 2.35 * np.cos(v) + .5 * max(0, abs(v) - 1.4)) for v in t]; b.line([(x - .6, y - .5) for x, y in p], 1.0, V(.17, .065, .005), .75); b.line(p, 1.15, ramp(np.array(.06), IRON)); b.line([(x + .1, y + .12) for x, y in p[4:-4]], .34, ramp(np.array(.24), IRON)); [b.oval(*p[i], .15, .15, V(.01, .01, .01)) for i in (5, 11, 28, 34)]
    b.line([(201.3, 83.4), (201.2, 90)], .35, ramp(np.array(.42), WOOD)); b.oval(201.3, 83.2, .5, .5, ramp(np.array(.5), IRON))
    b.line([(161.4, 66.8), (164.4, 70.2)], .35, V(.17, .065, .005), .8); b.oval(164.6, 70.5, .5, .5, ramp(np.array(.55), IRON)); o[:] = b.onto(o, .8); b = Brush()
    for x, y1 in ((85.5, 111.4), (95.5, 109.4)):
        b.line([(x - 1.5, 81.4), (x + 1.2, 81.2)], .8, ramp(np.array(.36), IRON)); b.line([(x + .1, 79.8), (x + .1, 83)], .7, ramp(np.array(.60), IRON)); n = int((y1 - 83) / 1.5)
        for i in range(n):
            y = 83.6 + i * 1.5; g = (.55 if y < 88 else .34 if y < 93 else .10 if y < 98.5 else .30 + .03 * (y - 98)) * 1.1
            if i % 2: b.oval(x, y, .48, .95, ramp(np.array(g), IRON), w=.30)
            else: b.line([(x, y - .8), (x, y + .8)], .42, ramp(np.array(min(g * 1.25, 1)), IRON))
    b.line([(94, 107.6), (97, 107.6)], .7, ramp(np.array(.42), IRON)); b.line([(95.5, 107), (95.5, 110.6), (94.9, 111.4)], .6, ramp(np.array(.66), IRON)); b.line([(90.6, 88), (90.4, 110)], .8, V(.13, .05, .004), .8)
    for cx, cy, l in ((80.6, 113.2, .06), (85.9, 113.4, .50)):
        for j in range(26):
            t = j / 25 * 2 * np.pi; b.oval(cx + 2.35 * np.cos(t), cy + 3.0 * np.sin(t), .48, .48, ramp(np.array(l * (1 - .45 * np.cos(t + .9))), IRON))
    o[:] = b.onto(o, .8)
    # ---- the furnace: every stone, warm on the side of the fire
    fire = furnace(o, rgb, IRON)
    # ---- the floor
    fl = area([(103, 163), (110, 146), (140, 134.6), (196, 135), (216, 144), (231, 162), (232, 176), (214, 184), (110, 185), (94, 170)]); av = area([(180, 138), (206, 138), (201, 150), (200, 159), (184, 159), (181, 150)]) | grow(grey, 1); wv = (fl & ~av).astype(f32); rgb0 = rgb; rgb = np.where((av & fl)[..., None], np.dstack([blur(rgb0[..., j] * wv, 2.5) / (blur(wv, 2.5) + .02) for j in range(3)]), rgb0).astype(rgb0.dtype); lit = lit | av & fl; e = o.copy(); e = earth(e, np.where(fl[..., None], rgb, 0), fl, 9, streak=.32, gain=1.0); w = sm(up(blur((fl & lit).astype(f32), 3.)), .10, .85)[..., None]; e = e * .55 + .45 * np.dstack([up(blur(np.where(fl, rgb[..., j], 0) / 255., 1.8) / (blur(fl.astype(f32), 1.8) + .02)) for j in range(3)]) * (1 + .10 * tex(N3, GX / 20, GY / 12, 1.) + .08 * tex(N1, GX / 30, GY / 14, 1.))[..., None]; e = np.where(up(fl.astype(f32))[..., None] > .0, e, o); o[:] = o * (1 - w) + e * w
    rgb = rgb0
    rack(o, rgb, WOOD, IRON)
    # ---- buckets, anvil, tub, stool
    under(o, [(163, 136), (174, 136), (174, 138), (163, 138)], .6, .8); under(o, [(199, 137), (206, 137), (206, 139), (199, 139)], .6, .8)
    lathe(o, [(130, 167.6, 4.6), (137, 167.8, 4.0)], IRON, .46, 3, key=.5, bands=((131.4, .5), (135.4, .5))); lathe(o, [(130, 202, 4.0), (138, 202, 2.7)], IRON, .46, 4, key=.1, bands=((131.6, .5),)); b = Brush(); [(b.oval(x, 130.2, w_, .75, ramp(np.array(.62), IRON)), b.oval(x, 130.35, w_ - .6, .45, ramp(np.array(.07), IRON))) for x, w_ in ((167.6, 4.6), (202, 4.0))]; o[:] = b.onto(o, .7)
    anvil(o, IRON)
    # the tub the smith cools hot iron in: staves, two forged hoops, black water with a little of the fire in it
    from shop_things import barrel; barrel(o[:, ::-1], 320 - 215.8, 161.8, 176.8, 11.4, 11.3, 9.7, tuple((t_, tuple(np.array(q_) * .70)) for t_, q_ in WOOD), tuple((t_, tuple(np.array(q_) * .75)) for t_, q_ in IRON), ((166.0, 1.3, .55), (173.4, 1.3, .45)), seed=6, ke=.25)
    c, x, y = win(204, 158, 228, 166); d = np.hypot((x - 215.8) / 9.9, (y - 162.3) / 2.1); lay(o, c, (V(.020, .010, .006) + V(.42, .20, .05) * (np.exp(-((x - 219.6) / 2.4) ** 2 - ((y - 162.6 + .10 * np.sin(x * 3)) / .42) ** 2) * .55)[..., None]).astype(f32), sm(1 - d, 0, .10))
    for k, (p, q, w0) in enumerate((((234.6, 166.6), (233.4, 175.4), 1.2), ((238.6, 167), (238.4, 178.8), 1.2), ((242.4, 166.6), (243.6, 177), 1.3))): plank(o, bar(p, q, w0, w0 * .85), WOOD, (.22, .42, .40)[k], 95 + k, chamfer=.3)
    b = Brush(); b.poly([(233, 163.6), (243.8, 163.6), (243.6, 166.8), (241, 167.6), (236, 167.6), (233.2, 166.8)], ramp(np.array(.20), WOOD)); o[:] = b.onto(o, .7); c, x, y = win(232, 161, 245, 168); d = 1 - np.hypot((x - 238.4) / 5.5, (y - 164.4) / 1.7); g = tex(N3, y / 4, x / 120, 1.); lay(o, c, ramp(np.clip((.30 + .22 * sm(x, 235, 242)) * (1 + .15 * g), 0, 1), WOOD), sm(d * 1.7, 0, .16))
    b = Brush(); b.poly([(186, 178.4), (189, 178), (190, 179.4), (188.4, 180.6), (186, 180.4)], ramp(np.array(.5), IRON)); keep = o.copy()
    sha = door_light(web, 28, '0461', 3, (113, 150), o, rgb, soft=.9); o = keep
    close(web, 28, o, {'sprite_0461': (sha, None), 'sprite_0462': (fire, None), 'sprite_041f': (chair(web), None), 'sprite_271c': (small(web, 28, '271c', 1, .08, 3), None)}, light=dict(ambient=.62, lights=[[236, 125, 90, .55], [185, 150, 80, .25]]))
if __name__ == '__main__': main()
