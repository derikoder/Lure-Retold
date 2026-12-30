#!/usr/bin/env python3
"""Usage: bump_version.py   Moves web/version.js to the next release: the same month -> minor + 1, a new month -> YY.MM.0"""
import datetime, os, re
p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'web', 'version.js'); s = open(p).read()
y, m, n = map(int, re.search(r"GAME_VERSION = '(\d\d)\.(\d\d)\.(\d+)'", s).groups()); d = datetime.date.today(); now = (d.year % 100, d.month)
if now < (y, m): raise SystemExit(f'this computer\'s date ({now[0]:02}.{now[1]:02}) is before the current version {y:02}.{m:02}.{n}: not changed')
new = f'{now[0]:02}.{now[1]:02}.{n + 1 if now == (y, m) else 0}'
open(p, 'w').write(re.sub(r"(GAME_VERSION = ')[^']+", r'\g<1>' + new, s)); print(f'{y:02}.{m:02}.{n} -> {new}')
