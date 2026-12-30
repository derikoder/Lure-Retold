#!/usr/bin/env python3
"""Usage: sprite_finish.py <web_dir> --write      writes every character of the hand-drawn set (finish 2)
       sprite_finish.py <web_dir> <out.png>   comparison sheet. The original walking figures with nothing redrawn: 1 untouched, 2 edges smoothed (no colour added), 3 edges smoothed and neighbouring tones blended a little."""
import sys, os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
f32 = np.float32
def gauss(a, s):
    r = int(3 * s) + 1; k = np.exp(-.5 * (np.arange(-r, r + 1) / s) ** 2); k = (k / k.sum()).astype(f32)
    for ax in (0, 1): a = np.apply_along_axis(lambda v: np.convolve(np.pad(v, r, 'edge'), k, 'valid'), ax, a)
    return a.astype(f32)
def epx(a):
    """classic edge smoothing (Scale2x) of the original pixels"""
    p = np.pad(a, ((1, 1), (1, 1), (0, 0)), 'edge'); C, U, D_, L, R = p[1:-1, 1:-1], p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]; eq = lambda x, y: (x == y).all(-1)[..., None]; o = np.repeat(np.repeat(a, 2, 0), 2, 1)
    for oy, ox, v, h, v2, h2 in ((0, 0, U, L, D_, R), (0, 1, U, R, D_, L), (1, 0, D_, L, U, R), (1, 1, D_, R, U, L)): o[oy::2, ox::2] = np.where(eq(v, h) & ~eq(v, h2) & ~eq(h, v2), v, C)
    return o
SRC = {'Diermot': 'room1/sprites/03e8.png', 'Ratpouch': 'room4/sprites/03e9.png', 'Skorl': 'room1/sprites/03ea.png'}
def frame(web, who, f):
    a = np.asarray(Image.open(f'{web}/assets/{SRC[who]}').convert('RGBA'), f32)[:, f * 32:f * 32 + 32] / 255; a = a.copy(); a[a[..., 3] < .5] = 0; return np.pad(a, ((1, 1), (1, 1), (0, 0)))
def crop(a): k = a.shape[0] // 50; return a[k:-k, k:-k]
def plain(a): return np.repeat(np.repeat(a, 4, 0), 4, 1)
def smooth(a): return epx(epx(a))
def tidy(b):
    """takes away the specks the smoothing leaves where the original is chequered: a pixel with hardly any of its own colour round it takes the colour most common there"""
    v = (b * 255 + .5).astype(np.uint32); v = v[..., 0] << 24 | v[..., 1] << 16 | v[..., 2] << 8 | v[..., 3]
    for _ in range(2):
        p = np.pad(v, 1, 'edge'); n = np.stack([p[1 + y:p.shape[0] - 1 + y, 1 + x:p.shape[1] - 1 + x] for y in (-1, 0, 1) for x in (-1, 0, 1)]); c = (n[:, None] == n[None]).sum(1); solid = (n & 255) > 0; c = np.where(solid, c, 0); best = np.take_along_axis(n, c.argmax(0)[None], 0)[0]; v = np.where((c[4] <= 3) & (c[4] > 0) & solid.all(0), best, v)
    return np.stack([v >> 24 & 255, v >> 16 & 255, v >> 8 & 255, v & 255], -1).astype(f32) / 255
def sheet(src, n):
    a = np.asarray((src if hasattr(src, 'convert') else Image.open(src)).convert('RGBA'), f32) / 255; a = a.copy(); a[a[..., 3] < .5] = 0; w = a.shape[1] // n; return np.concatenate([tidy(smooth(np.pad(a[:, i * w:i * w + w], ((1, 1), (1, 1), (0, 0)), 'edge')))[4:-4, 4:-4] for i in range(n)], 1)
# (room 42's Skorl, 0438, is written by paint_cellar.py: he has to be cut out of the black round him)
FIXED = {1: ('03e8', '03ea'), 3: ('03ea',), 4: ('03e9', '0411'), 7: ('0416',), 12: ('0422',), 14: ('0427',), 28: ('041f',), 29: ('0420', '042b', '0442'), 31: ('03ef', '0426', '0428'), 32: ('0421', '0429'), 35: ('0436',), 44: ('03f2',), 45: ('0437',), 49: ('0444',)}
def write(web):
    save = lambda p, a: (os.makedirs(os.path.dirname(p), exist_ok=True), Image.fromarray((a * 255 + .5).astype(np.uint8)).save(p, optimize=True)); H = f'{web}/handdrawn'; ix = json.load(open(f'{H}/index.json')); n_ = 0
    for r, ids in FIXED.items():
        hs = {h['sprite'][8:12]: h for h in json.load(open(f'{web}/assets/room{r}/room.json'))['hotspots'] if h.get('sprite')}; m = f'{H}/room{r}/manifest.json'; man = json.load(open(m)) if os.path.exists(m) else dict(scale=4, files={}); todo = [(i, f'{i}.png', hs[i]['frames']) for i in ids]
        for i in ids:
            if hs[i].get('alt_sprite'): todo.append((i + '_alt', hs[i]['alt_sprite'][8:], hs[i]['alt_frames']))
        if r == 4: todo.append(('0411_freed', '0411_freed.png', 5))
        for key, f, n in todo: save(f'{H}/room{r}/sprite_{key}.png', sheet(f'{web}/assets/room{r}/sprites/{f}', n)); man['files']['sprite_' + key] = f'sprite_{key}.png'; man.get('boxes', {}).pop('sprite_' + key, None); n_ += 1
        json.dump(man, open(m, 'w'), indent=1); ix['rooms'] = sorted(set(ix['rooms']) | {r})
    for k, c in json.load(open(f'{web}/assets/chars.json')).items():
        if k in ('1001', '1002'): continue
        p = f'{web}/assets/goewin/goewin.png' if k == '1007' else f"{web}/assets/room{c['room']}/{c['sprite']}"; save(f'{H}/people/{k}.png', sheet(p, Image.open(p).width // 32)); n_ += 1
    save(f'{H}/people/selena.png', sheet(f'{web}/assets/selena/selena.png', 36)); ix['people'] = [i for i in ix['people'] if i != 'selena'] + ['selena']; json.dump(ix, open(f'{H}/index.json', 'w')); print(n_ + 1, 'sheets written')
def blend(a, s=1.15):
    """tones run into each other inside the figure; its outline stays that of `smooth`"""
    b = smooth(a); m = b[..., 3]; w = gauss(m, s) + 1e-4; c = np.stack([gauss(b[..., k] * m, s) / w for k in range(3)], -1); edge = np.clip(gauss(m, .7), 0, 1); return np.dstack([c, edge * (gauss(m, .7) > .12)])
FIN = (('1  Untouched', "the original's pixels, exactly", plain), ('2  Edges smoothed', 'same pixels and colours, no steps', smooth), ('3  Smoothed and blended', 'as 2, with softer shading', blend))
def main():
    if '--write' in sys.argv: write(sys.argv[1]); return
    web, out = sys.argv[1:3]; fr = (34, 0, 35); Z = 2; w, h = 128 * Z, 192 * Z; CW = len(fr) * 256 + 16; fnt = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', s); im = Image.new('RGB', (CW * 3, 70 + 3 * 400 + 500), (26, 22, 20)); d = ImageDraw.Draw(im); room = Image.open(f'{web}/handdrawn/room3/bg.png').convert('RGB')
    for j, (name, sub, fn) in enumerate(FIN):
        x = j * CW; d.text((x + 12, 8), name, font=fnt(24), fill=(240, 220, 180)); d.text((x + 12, 42), sub, font=fnt(16), fill=(175, 160, 140)); c = room.crop((330, 330, 640, 570)).copy()
        for i, who in enumerate(SRC):
            y = 70 + i * 400; d.rectangle([x + 6, y, x + CW - 8, y + 392], fill=(58, 50, 45))
            for q, f in enumerate(fr):
                a = Image.fromarray((np.clip(crop(fn(frame(web, who, f))), 0, 1) * 255 + .5).astype(np.uint8)); im.paste(a.resize((w, h), Image.NEAREST), (x + q * 256 + 2, y + 4), a.resize((w, h), Image.NEAREST))
                if q == 0: b = np.asarray(a, f32).copy(); b[..., :3] *= .78; b = Image.fromarray(b.astype(np.uint8)); c.paste(b, (i * 92, 26), b)
        im.paste(c.resize((CW - 14, int(240 * (CW - 14) / 310)), Image.BICUBIC), (x + 6, 1300))
    d.text((12, 1274), 'In Room 3, at game size (shown x2)', font=fnt(17), fill=(200, 185, 160)); im.crop((0, 0, im.width, 1300 + int(240 * (CW - 14) / 310))).save(out)
if __name__ == '__main__': main()
