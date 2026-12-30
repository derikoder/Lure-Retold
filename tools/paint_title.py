#!/usr/bin/env python3
"""Usage: paint_title.py <web_dir>   The launch screen's picture: the original title (assets/intro/still_1c.png) moved up, with "Retold" and "(unofficial)" lettered under it in the
same golds and at the same pixel size, a free strip for the two buttons, the original copyright lines, and at the foot the notice that this is an unofficial, modified version. Writes assets/intro/title_retold.png (400x250)."""
import glob, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
def fonts():
    """the folder of the URW base fonts (package fonts-urw-base35); LURE_FONTS names another one"""
    for d in [os.environ.get('LURE_FONTS', ''), '/usr/share/fonts/opentype/urw-base35', '/usr/share/fonts/urw-base35', '/usr/share/fonts/gsfonts', *sorted(glob.glob('/usr/share/fonts/**/', recursive=True))]:
        if all(os.path.exists(os.path.join(d, f)) for f in ('URWGothic-Book.otf', 'P052-Roman.otf', 'P052-BoldItalic.otf')): return d.rstrip('/') + '/'
    sys.exit('The URW base fonts were not found (Debian, Ubuntu, Mint: package fonts-urw-base35)')
F = fonts()
def lettering(text, font, size, gap=0):
    k = 8; f = ImageFont.truetype(F + font, size * k); w = int(sum(f.getlength(c) + gap * k for c in text)) + 8 * k; im = Image.new('L', (w, size * 2 * k)); d = ImageDraw.Draw(im); x = 4 * k
    for c in text: d.text((x, size * k * .3), c, 255, f); x += f.getlength(c) + gap * k
    im = im.crop(im.getbbox()); w, h = im.size; w, h = -(-w // k), -(-h // k); q = Image.new('L', (w * k, h * k)); q.paste(im, (0, 0)); return np.asarray(q.resize((w, h), Image.BOX), float) / 255
def put(a, m, cx, y, top, low, edge):
    h, w = m.shape; x = int(cx - w / 2); t = np.linspace(0, 1, h)[:, None, None]; body = np.array(top) * (1 - t) + np.array(low) * t
    p = np.pad(m, 1); lit = np.clip(m - p[2:, 2:][:h, :w] * 0 - p[:-2, :-2], 0, 1)[..., None]                       # a pale edge up and to the left, as on the big letters
    c = body * (1 - lit * .75) + np.array(edge) * lit * .75; r = a[y:y + h, x:x + w]; r[:] = r * (1 - m[..., None]) + c * m[..., None]
def small(a, text, y, size=9.6, gold=(236, 170, 40), low=(196, 138, 32)):
    """a line in round thin letters like those of the original's copyright lines; y = the line the letters stand on"""
    k = 8; f = ImageFont.truetype(F + 'URWGothic-Book.otf', size * k); gap = .55 * k; w = int(sum(f.getlength(c) + gap for c in text) - gap); im = Image.new('L', (400 * k, 16 * k)); d = ImageDraw.Draw(im); x = (400 * k - w) // 2
    for c in text: d.text((x, 12 * k), c, 255, f, anchor='ls', stroke_width=1); x += f.getlength(c) + gap
    m = np.clip(np.asarray(im.resize((400, 16), Image.BOX), float) / 255 * 1.25, 0, 1)[..., None]; t = np.linspace(0, 1, 16)[:, None, None]; c = np.array(gold) * (1 - t) + np.array(low) * t
    r = a[y - 12:y + 4]; r[:] = r * (1 - m)[:len(r)] + (c * m)[:len(r)]; return w // k
def phone_notice(web):
    """title_notice.png: the foot of the title screen (rows 206-250) for phones, all four lines smaller and drawn at 4 times the size so that they stay sharp; laid over the picture by intro.js"""
    k = 16; im = Image.new('L', (400 * k, 44 * k)); d = ImageDraw.Draw(im); f = ImageFont.truetype(F + 'URWGothic-Book.otf', int(7.4 * k)); gap = .4 * k
    for text, y in (('Copyright \u00a91991/1992  Revolution Software Ltd.', 10), ('Copyright \u00a9 Virgin Games', 19), ('Unofficial modified version of the original game.', 31), ('Not made or endorsed by Revolution Software or Virgin Games.', 40)):
        x = (400 * k - sum(f.getlength(c) + gap for c in text) + gap) / 2
        for c in text: d.text((x, y * k), c, 255, f, anchor='ls', stroke_width=1); x += f.getlength(c) + gap
    m = np.asarray(im.resize((1600, 176), Image.BOX), float)[..., None] / 255
    Image.fromarray((m * np.array((226, 164, 48))).astype(np.uint8)).save(f'{web}/assets/intro/title_notice.png')
def main():
    web = sys.argv[1]; o = np.asarray(Image.open(f'{web}/assets/intro/still_1c.png').convert('RGB'), float); a = np.zeros((250, 400, 3))
    a[3:3 + 142, 40:360] = o[12:154]; a[206:227, 40:360] = o[179:200]          # the original copyright lines, untouched; then our notice, which the game's licence asks of a modified version (game/orig/lure/LICENSE.txt, 4)
    print([small(a, t, y) for t, y in (('Unofficial modified version of the original game.', 237), ('Not made or endorsed by Revolution Software or Virgin Games.', 247))])
    put(a, lettering('Retold', 'P052-BoldItalic.otf', 26, 1), 200, 146, (252, 190, 62), (178, 116, 20), (255, 246, 214))
    put(a, lettering('(unofficial)', 'P052-Roman.otf', 12, .8), 200, 167, (222, 164, 56), (190, 130, 34), (222, 164, 56))
    phone_notice(web)
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(f'{web}/assets/intro/title_retold.png')
if __name__ == '__main__': main()
