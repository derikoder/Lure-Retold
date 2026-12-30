#!/usr/bin/env python3
"""Usage: make_icon.py <web_dir> <android res dir>   The Android app's icon: the emblem of the original title picture (assets/intro/still_1c.png) of the player's own disks."""
import os, sys
from PIL import Image
web, res = sys.argv[1:3]; t = Image.open(f'{web}/assets/intro/still_1c.png').convert('RGB').crop((0, 12, 320, 154))
def save(im, p): os.makedirs(os.path.dirname(p), exist_ok=True); im.save(p)
sq = Image.new('RGB', (320, 320)); sq.paste(t, (0, 89)); big = sq.resize((1280, 1280), Image.NEAREST)
for d, n in (('mdpi', 48), ('hdpi', 72), ('xhdpi', 96), ('xxhdpi', 144), ('xxxhdpi', 192)): save(big.resize((n, n), Image.LANCZOS), f'{res}/mipmap-{d}/ic_launcher.png')
f = Image.new('RGB', (432, 432)); f.paste(big.resize((324, 324), Image.LANCZOS), (54, 54)); save(f, f'{res}/drawable-nodpi/ic_launcher_foreground.png')          # launchers cut the outer part away
