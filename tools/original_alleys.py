#!/usr/bin/env python3
"""Usage: original_alleys.py <web_dir> [--clear]    Gives rooms 21-25 the alley scenes of the original game instead of the new ones of paint_lanes.py (./build.sh --original-alleys).
The original shows one picture in rooms 21, 23, 24 and 27, and another in 8, 11, 22 and 25. Rooms 27 and 8 are repainted from it in any case (paint_dark_alley.py, paint_ivy_tower.py), so theirs are
copied. They bring no description of their own: the game then uses the original's. --clear only empties the five rooms, before the new scenes are painted."""
import os, shutil, sys
SAME = {21: 27, 23: 27, 24: 27, 22: 8, 25: 8}
def main():
    H = f'{sys.argv[1]}/handdrawn'
    for n, src in SAME.items():
        shutil.rmtree(f'{H}/room{n}', ignore_errors=True)
        if '--clear' not in sys.argv: shutil.copytree(f'{H}/room{src}', f'{H}/room{n}'); print('room', n, 'as room', src)
if __name__ == '__main__': main()
