#!/usr/bin/env python3
"""Usage: build_game.py [--original-alleys] [--jobs N] [--list] [--again step ...]
Makes the game's pictures, texts and sounds in web/ out of the player's own disks (game/dos and game/amiga). ./build.sh calls this; it can also be run by itself.
Every finished step is remembered in build/done, so a run that was stopped goes on where it was. --again paint_market repeats one step (or several; "--again all" for everything).
--original-alleys: rooms 21-25 show the original's alleys instead of the new ones. Say it at every build; without it the new ones come back.
What a step prints is kept in build/logs/<step>.log."""
import hashlib, os, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor, FIRST_COMPLETED, wait
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B = f'{ROOT}/build'; DONE, LOGS = f'{B}/done', f'{B}/logs'; PY = sys.executable; T = f'{ROOT}/tools'
DOS, AMIGA = f'{B}/dos', f'{B}/amiga'                                                   # clean copies of the disks under fixed names
MD5 = {'Lure.exe': '315d6d7f8ace4433684ea8d72bbb0af9', 'Disk1.vga': 'e45ea5d279a268c7d3c6524c2f63a2d2', 'Disk2.vga': 'ff4ba260451e403c10ed5f5b62035657', 'Disk3.vga': '5e12d3bc0c0f96ec78a1db5f7da17eef', 'Disk4.vga': 'f4bf6832c0da3b674751c2cd4100425a',
       'Lure-0.adf': 'cc18c48c6579fb3dcb57c6a64895a053', 'Lure-a.adf': '0cd7a87dfa03c11e505c310f9cd3f5d6', 'Lure-b.adf': 'd95d7edc3e134e06f627d46285a084b6', 'Lure-c.adf': '4c3ac4d326f1cb26e987fccaf5302377'}
ROOMS = [n for n in range(1, 50) if n not in (16, 26, 33, 37)]
FIRST = (3, 4, 7, 42, 43, 44, 45, 46, 48)                                                # rooms that share small things painted by paint_rooms.py

def stop(text): sys.exit('\n' + text.strip() + '\n')
def files(folder): return [os.path.join(d, f) for d, _, fs in os.walk(folder) for f in fs]
def disks():
    """finds the disk files, checks them, and copies them under the names the tools expect"""
    os.makedirs(DOS, exist_ok=True); os.makedirs(AMIGA, exist_ok=True); byname = {os.path.basename(f).lower(): f for f in files(f'{ROOT}/game/dos')}
    names = ['Lure.exe'] + [f'Disk{i}.vga' for i in range(1, 5)]; missing = [n for n in names if n.lower() not in byname]
    if missing: stop(f'These files of the DOS game are missing in game/dos: {", ".join(missing)}\nSee "Step 2" in README.md.')
    odd = []
    def take(src, dst, name):
        data = open(src, 'rb').read()
        if hashlib.md5(data).hexdigest() != MD5[name]: odd.append((src, name))
        open(f'{dst}/{name}', 'wb').write(data)
    for n in names: take(byname[n.lower()], DOS, n)
    if any(n == 'Lure.exe' for _, n in odd): stop('game/dos/Lure.exe is not the English DOS version this project knows (VGA, MD5 315d6d7f8ace4433684ea8d72bbb0af9).\nOther languages and releases keep their data in other places and cannot be used.')
    if 'license.txt' in byname: shutil.copyfile(byname['license.txt'], f'{DOS}/LICENSE.txt')
    found = {}                                                                          # the Amiga disks are told apart by what is in them, not by their names
    for f in files(f'{ROOT}/game/amiga'):
        if not f.lower().endswith('.adf'): continue
        d = open(f, 'rb').read()
        if d[0x1800:0x1806] == b'heywow': found[int.from_bytes(d[0x1806:0x1808], 'big')] = f
    want = {1: 'Lure-0.adf', 2: 'Lure-a.adf', 3: 'Lure-b.adf', 4: 'Lure-c.adf'}; missing = [i for i in want if i not in found]
    if missing: stop(f'Amiga disk {", ".join(map(str, missing))} of 4 was not found in game/amiga (plain, unpacked .adf images are needed).\nSee "Step 2" in README.md.')
    for i, n in want.items(): take(found[i], AMIGA, n)
    for src, name in odd: print(f'  note: {os.path.relpath(src, ROOT)} differs from the copy this project was made with; going on, but the result may have faults')
    print('  all nine disk files found' + ('' if odd else ' and known'))

S = {}                                                                                  # name -> (commands, names of the steps that must come first)
def step(name, cmds, after=()): S[name] = (cmds, tuple(after))
def tool(name, *args): return [PY, f'{T}/{name}.py', *map(str, args)]
def ff(*args): return ['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', *args]
def plan(old_alleys=False):
    C = f'{ROOT}/third_party/create_lure'; A = 'web/assets'; M = f'{A}/amiga'; W = f'{B}/wav'
    step('tables', [['g++', '-std=gnu++14', '-O1', '-w', '-DHAVE_CONFIG_H', f'-I{C}', f'{C}/create_lure_dat.cpp', f'{C}/process_actions.cpp', '-o', f'{B}/create_lure'], [f'{B}/create_lure', f'{B}/lure.dat', f'{DOS}/Lure.exe']])
    # --- pictures and texts
    for n in ROOMS: step(f'room{n}', [tool('export_web', DOS, n, 'web')], ['tables'])
    rooms = [f'room{n}' for n in ROOMS]
    step('people', [tool('make_chars', DOS, 'web')], rooms); step('cursors', [tool('export_cursors', DOS, 'web')], ['tables']); step('talk', [tool('export_talk', DOS, 'web')], ['people'])
    step('tell', [tool('export_tell', DOS, f'{A}/tell.json')], ['people']); step('goewin', [tool('export_goewin', DOS, 'web')], ['people']); step('selena', [tool('export_selena', DOS, 'web')], ['people'])
    for d, s, p, *fps in (('catch', '0x4061', '0x4060', 10), ('chute1', '0x404d', '0x404c', 7.14), ('chute2', '0x404f', '0x404c', 10), ('chute3', '0x4051', '0x404c', 7.14), ('barrel', '0xe9f1', '0xe9f0'), ('endgame1', '0xff01', '0xff00'), ('endgame2', '0xff03', '0xff00'), ('endgame3', '0xff05', '0xff00')):
        step(f'film_{d}', [tool('anim_seq', DOS, s, p, f'{A}/{d}', *fps)])
    step('intro', [tool('export_intro', DOS, f'{A}/intro')])
    # --- sounds
    step('samples', [tool('amiga_to_web', AMIGA, M), tool('amiga_all', AMIGA, f'{M}/all')])
    step('effects', [tool('amiga_effects', AMIGA, M, W)], ['samples'])
    step('music', [tool('amiga_music', W, 6), ff('-i', f'{W}/sound06.wav', '-c:a', 'libvorbis', '-q:a', '4', f'{M}/music/sound06.ogg')]); step('music_end', [tool('amiga_music', W, 5, '--ticks', 10000), ff('-i', f'{W}/sound05.wav', '-c:a', 'libvorbis', '-q:a', '4', f'{M}/music/sound05.ogg')])
    step('music_intro', [tool('render_intro_soundtrack', f'{A}/intro')], ['intro'])
    D = f'{ROOT}/third_party/adlib'                                                       # the two noises that only the DOS version has
    step('adlib', [['g++', '-std=gnu++14', '-O1', '-w', f'-I{D}', f'{D}/lure_adlib.cpp', f'{D}/mame.cpp', '-o', f'{B}/lure_adlib'], tool('adlib_sounds', DOS, f'{A}/audio', f'{B}/lure_adlib')])
    # --- the repainted set
    painted = [*rooms, 'people', 'goewin', 'selena']
    step('paint_cell', [tool('paint_cell', 'web')], painted)
    for n in FIRST: step(f'things{n}', [tool('paint_rooms', 'web', n, '--things')], ['paint_cell'])
    step('figures', [tool('sprite_finish', 'web', '--write')], [f'things{n}' for n in FIRST])
    step('paint_small', [tool('small_things', 'web')], ['figures', 'paint_guard'])
    for p in 'guard torture sewer cellar kitchen passage gate castle_gate lane ivy_tower courtyard castle_wall middle_street weregate west_street smithy_street market blackfriars dark_alley forge severed_arms alchemist town_hall magpie_tavern herb_shop village_shop monk_room'.split(): step(f'paint_{p}', [tool(f'paint_{p}', 'web')], ['figures'])
    for n in (45, 46): step(f'paint_hall{n}', [tool('paint_hall', 'web', n)], ['figures'])
    for n in (5, 6, 38, 39, 40, 41): step(f'paint_cave{n}', [tool('paint_caves', 'web', n)], ['figures'])
    for n in (47, 49): step(f'paint_drawbridge{n}', [tool('paint_drawbridge', 'web', n)], ['figures'])
    alleys = ['figures', 'paint_market', 'paint_dark_alley', 'paint_ivy_tower']             # rooms 21-25: the new scenes, or the original's
    if old_alleys: step('paint_original_alleys', [tool('original_alleys', 'web')], alleys)
    else: step('paint_lanes', [tool('original_alleys', 'web', '--clear'), tool('paint_lanes', 'web')], alleys)
    step('paint_outer', [tool('paint_outer', 'web')], ['figures'])
    step('title', [tool('paint_title', 'web')], ['intro']); step('icon', [tool('make_icon', 'web', 'android/app/src/main/res')], ['intro']); step('map', [tool('make_map', 'web')], ['film_barrel', 'figures'])
    step('index', [tool('paint_rooms', 'web', '--index')], [k for k in S if k.startswith('paint_')])

def run(name):
    t = time.time(); log = f'{LOGS}/{name}.log'
    with open(log, 'w') as out:
        for c in S[name][0]:
            out.write('$ ' + ' '.join(c) + '\n'); out.flush()
            if subprocess.run(c, cwd=ROOT, stdout=out, stderr=subprocess.STDOUT, env={**os.environ, 'OMP_NUM_THREADS': '1', 'OPENBLAS_NUM_THREADS': '1', 'PYTHONDONTWRITEBYTECODE': '1'}).returncode: return False, time.time() - t
    open(f'{DONE}/{name}', 'w').close(); return True, time.time() - t
def memory():
    try: return next(int(l.split()[1]) for l in open('/proc/meminfo') if l.startswith('MemAvailable')) / 1e6
    except Exception: return 4
def main():
    a = sys.argv[1:]; old = '--original-alleys' in a; again = [k for k in a[a.index('--again') + 1:] if k != '--original-alleys'] if '--again' in a else []; plan(old)
    if '--list' in a: print('\n'.join(S)); return
    for d in (DONE, LOGS, f'{B}/wav', f'{ROOT}/web/assets/amiga/music', f'{ROOT}/web/handdrawn'): os.makedirs(d, exist_ok=True)
    unknown = [n for n in again if n not in S and n != 'all']
    if unknown: stop(f'No such step: {", ".join(unknown)}. "build_game.py --list" shows them all.')
    other = f"{DONE}/{'paint_lanes' if old else 'paint_original_alleys'}"                   # the other choice was built last time: rooms 21-25 have to be made again
    if os.path.exists(other): os.remove(other)
    print(f"  alleys round West Street and Smithy Street: {'the original scenes' if old else 'the new scenes'}"); disks(); n = int(a[a.index('--jobs') + 1]) if '--jobs' in a else max(1, min(os.cpu_count() or 2, int(memory() // 2.2)))
    ok = {k for k in S if os.path.exists(f'{DONE}/{k}') and k not in again and 'all' not in again}; todo = [k for k in S if k not in ok]; going = {}; bad = []; t0 = time.time(); total = len(todo)
    if todo: print(f'  {total} steps to do, {n} at a time')
    with ThreadPoolExecutor(n) as pool:
        while todo or going:
            for k in [k for k in todo if not bad and len(going) < n and all(d in ok for d in S[k][1])]:
                if len(going) < n: todo.remove(k); going[pool.submit(run, k)] = k
            if not going: break
            for f in wait(going, return_when=FIRST_COMPLETED)[0]:
                k = going.pop(f); good, sec = f.result(); (ok.add if good else bad.append)(k); print(f'  [{total - len(todo) - len(going)}/{total}] {k} {"%.0f s" % sec if good else "FAILED"}', flush=True)
    if bad:
        for k in bad: print(f'\n--- end of build/logs/{k}.log ---\n' + ''.join(open(f'{LOGS}/{k}.log', errors='replace').readlines()[-15:]))
        stop(f'Stopped: {", ".join(bad)} failed. After fixing the cause run the same command again; finished steps are not repeated.')
    print('  the game data is ready' + (f' ({time.time() - t0:.0f} s)' if total else ' (nothing to do)'))
if __name__ == '__main__': main()
