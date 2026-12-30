"""The Skorl of the dining hall (rooms 45 and 46) lifted out of the original pictures: nothing redrawn, finish 2 (edges smoothed). They are found by their colours, which the original keeps apart from stone, wood and
wool. The sleepers that move are sprites whose frames carry a rectangle of background with them: those frames are cut out the same way, so that the painted hall shows round them."""
import json
import numpy as np
from PIL import Image
from sprite_finish import smooth, tidy
f32 = np.float32
FLESH = {(89, 28, 0), (130, 65, 32), (162, 97, 65), (195, 130, 97)}
NOT = {(0, 0, 0), (56, 28, 0), (16, 24, 8), (28, 40, 16), (65, 44, 44), (73, 60, 52), (81, 73, 65), (113, 101, 85), (125, 117, 105), (134, 130, 113), (146, 142, 130), (158, 158, 146), (178, 178, 170), (32, 16, 0), (48, 32, 0), (65, 40, 0), (77, 44, 0), (93, 56, 4), (113, 69, 12), (130, 81, 20), (150, 97, 32), (170, 109, 48), (190, 130, 65), (211, 146, 81), (227, 162, 97)}
# where people are (x0, y0, x1, y1), what else is to be kept whole there (food, cups), and what is not people although it has their colours
ROOM = {45: dict(boxes=[(62, 114, 161, 167), (162, 116, 201, 157), (216, 126, 266, 145), (239, 145, 266, 178), (280, 139, 320, 167), (270, 178, 320, 192)], whole=[(304, 153, 320, 165)], cups=[(279, 152, 290, 166), (294, 148, 302, 162)], table=[], skip=[(95, 80, 119, 142), (119, 80, 138, 128), (143, 76, 154, 131)], sprites=('044f', '0450', '0451', '0452')),
        46: dict(boxes=[(20, 126, 134, 192), (0, 128, 32, 192), (138, 112, 209, 166)], whole=[], cups=[(23, 162, 31, 174), (110, 154, 118, 166)], table=[(0, 161, 24, 176)], skip=[(64, 80, 108, 134)], sprites=('0453', '0454', '0455', '0456', '0458', '0459', '045a', '045b'))}
def grow(m, k=1):
    for _ in range(k): p = np.pad(m, 1); m = p[1:-1, 1:-1] | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
    return m
def big(m, least=9):
    """without the specks"""
    left = set(zip(*(t.tolist() for t in np.nonzero(m)))); out = np.zeros_like(m)
    while left:
        q = [left.pop()]; g = []
        while q:
            y, x = q.pop(); g.append((y, x))
            for t in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1), (y + 1, x + 1), (y - 1, x - 1), (y + 1, x - 1), (y - 1, x + 1)):
                if t in left: left.remove(t); q.append(t)
        if len(g) >= least: a = np.array(g); out[a[:, 0], a[:, 1]] = True
    return out
def mask(rgb, n):
    """people, with what they hold: their own colours, and the black that lies between those"""
    a = rgb.astype(int); code = a[..., 0] << 16 | a[..., 1] << 8 | a[..., 2]; no = np.isin(code, [r << 16 | g << 8 | b for r, g, b in NOT]); wool = (a[..., 0] > 30) & (a[..., 1] < a[..., 0] * .24) & (a[..., 2] < a[..., 0] * .24); inb = np.zeros(code.shape, bool); R = ROOM[n]
    for x0, y0, x1, y1 in R['boxes']: inb[y0:y1, x0:x1] = True
    for x0, y0, x1, y1 in R['skip']: s = inb[y0:y1, x0:x1]; f = np.isin(code[y0:y1, x0:x1], [r << 16 | g << 8 | b for r, g, b in FLESH]); s &= f & (np.arange(y0, y1)[:, None] > 112)
    red = (a[..., 0] > a[..., 1] * 1.25) & (a[..., 1] >= a[..., 2]); food = np.zeros(code.shape, bool)
    for x0, y0, x1, y1 in R['table']: inb[y0:y1, x0:x1] &= ~red[y0:y1, x0:x1]; food[165:172, 1:8] = (n == 46)
    m = ~no & inb & ~(wool & ~grow(np.isin(code, [r << 16 | g << 8 | b for r, g, b in FLESH]))); dark = np.isin(code, [0, 56 << 16 | 28 << 8, 48 << 16 | 32 << 8, 32 << 16 | 16 << 8])
    nb = sum(np.roll(np.roll(m, dy, 0), dx, 1).astype(int) for dy in (-1, 0, 1) for dx in (-1, 0, 1)); m &= nb >= 3; c = grow(m, 2); c = ~grow(~c, 2); m |= c & dark & inb; m |= grow(m) & (code == (56 << 16 | 28 << 8)) & inb
    WOOD = np.isin(code, [r << 16 | g << 8 | b for r, g, b in NOT if r > g * 1.3 and (b == 0 or r > b * 1.9)] + [16 << 16 | 24 << 8 | 8, 28 << 16 | 40 << 8 | 16])
    for x0, y0, x1, y1 in R['cups']: m[y0:y1, x0:x1] |= ~WOOD[y0:y1, x0:x1] & (code[y0:y1, x0:x1] > 0)
    m |= food & (code > 0); m = big(m)
    for x0, y0, x1, y1 in R['whole']: m[y0:y1, x0:x1] |= code[y0:y1, x0:x1] > 0
    return m
def cut(rgb, m, box, pad=6):
    x0, y0, x1, y1 = box; H, W = m.shape; X0, Y0, X1, Y1 = max(x0 - pad, 0), max(y0 - pad, 0), min(x1 + pad, W), min(y1 + pad, H); a = np.dstack([rgb[Y0:Y1, X0:X1].astype(f32) / 255, m[Y0:Y1, X0:X1].astype(f32)]); a[a[..., 3] < .5] = 0; b = tidy(smooth(np.pad(a, ((1, 1), (1, 1), (0, 0)), 'edge')))[4:-4, 4:-4]; return b[(y0 - Y0) * 4:(y1 - Y0) * 4, (x0 - X0) * 4:(x1 - X0) * 4]
def cast(web, n):
    """(the still people as 1280 x 768 RGBA without those the sprites bring, {sprite: frames side by side}, mask of everybody)"""
    from paint_rooms import original
    rgb = original(web, n)[1].astype(np.uint8); hs = {h['sprite'][8:12]: h for h in json.load(open(f'{web}/assets/room{n}/room.json'))['hotspots'] if h.get('sprite')}; full = rgb.copy(); S = {}
    for k in ROOM[n]['sprites']: im = np.asarray(Image.open(f'{web}/assets/room{n}/sprites/{k}.png').convert('RGBA')); S[k] = (hs[k]['x'], hs[k]['y'], im.shape[1] // hs[k]['frames'], im.shape[0], hs[k]['frames'], im)
    def put(pic, k, f): x, y, w, h, _, im = S[k]; q = im[:, f * w:f * w + w]; w_ = min(w, 320 - x); al = q[:, :w_, 3] > 127; pic[y:y + h, x:x + w_][al] = q[:, :w_][al][:, :3]; return al
    cover = np.zeros(rgb.shape[:2], bool)
    for k in S: x, y, w, h, _, _ = S[k]; al = put(full, k, 0); cover[y:y + h, x:x + al.shape[1]] |= al
    everybody = mask(full, n); still = cut(full, everybody, (0, 0, 320, 192)); still[..., 3] *= np.repeat(np.repeat(grow(big(everybody & ~cover)) & ~cover, 4, 0), 4, 1); out = {}
    for k in S:
        x, y, w, h, N, _ = S[k]; fr = []
        for f in range(N): pic = full.copy(); al = put(pic, k, f); w_ = al.shape[1]; z = cut(pic, mask(pic, n), (x, y, x + w_, y + h)); z = z.copy(); z[..., 3] *= np.repeat(np.repeat(al, 4, 0), 4, 1); fr.append(np.pad(z, ((0, 0), (0, (w - w_) * 4), (0, 0))))
        out[k] = np.concatenate(fr, 1)
    return still, out, everybody, full
if __name__ == '__main__':
    import sys
    im = Image.new('RGB', (1280, 2400), (60, 90, 120)); y = 0
    for n in (45, 46):
        still, sp, _, _ = cast(sys.argv[1], n); a = Image.fromarray((still * 255).astype(np.uint8)); im.paste(a.crop((0, 440, 1280, 768)), (0, y), a.crop((0, 440, 1280, 768))); y += 340; x = 0
        for k, v in sp.items():
            q = Image.fromarray((v * 255).astype(np.uint8))
            if x + min(q.width, 1280) > 1280: x = 0; y += 190
            im.paste(q, (x, y), q); x += q.width + 20
        y += 200
    im.save(sys.argv[2])
