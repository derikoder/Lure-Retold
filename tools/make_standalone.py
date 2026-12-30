#!/usr/bin/env python3
"""Usage: make_standalone.py [out_dir]   (default dist/lure-retold-<version>-linux)
Packs the finished game: the web/ files, a tiny local web server (serve.py, standard library only), a launcher (play.sh) and a README, as a folder and a .tar.gz next to it.
It needs only python3 and a web browser on the computer it is played on."""
import os, re, shutil, sys, tarfile
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = os.path.join(root, 'web'); args = [a for a in sys.argv[1:] if not a.startswith('--')]; out = args[0] if args else None
VERSION = re.search(r"GAME_VERSION = '([\d.]+)'", open(os.path.join(src, 'version.js')).read()).group(1)
LICENCE = os.path.join(root, 'build/dos/LICENSE.txt')
SKIP = {'__pycache__'}
out = out or os.path.join(root, 'dist', f'lure-retold-{VERSION}-linux'); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
if os.path.exists(out): shutil.rmtree(out)
shutil.copytree(src, out, ignore=lambda d, names: [n for n in names if n in SKIP or n.endswith('.pyc')])
p = os.path.join(out, 'index.html'); s = open(p).read(); assert s.count('<html') == 1 and '</head>' in s; s = s.replace('</head>', "<script>document.documentElement.classList.add('final')</script></head>", 1); open(p, 'w').write(s)
SERVE = '''#!/usr/bin/env python3
"""Local server for the game: serves this folder on 127.0.0.1 and opens it in your browser. Stop it with Ctrl+C.
Usage: python3 serve.py [port] [--no-browser]"""
import http.server, os, socketserver, sys, threading, webbrowser
here = os.path.dirname(os.path.abspath(__file__)); os.chdir(here)
args = [a for a in sys.argv[1:] if not a.startswith('--')]; port = int(args[0]) if args else 8765
class H(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, '.js': 'text/javascript', '.json': 'application/json', '.ogg': 'audio/ogg', '.png': 'image/png', '.mjs': 'text/javascript'}
    def end_headers(self): self.send_header('Cache-Control', 'no-cache'); super().end_headers()
    def log_message(self, *a): pass
class S(socketserver.ThreadingMixIn, http.server.HTTPServer): daemon_threads = True; allow_reuse_address = True
for p in range(port, port + 50):
    try: srv = S(('127.0.0.1', p), H); break
    except OSError: continue
else: sys.exit('no free port near %d' % port)
url = 'http://127.0.0.1:%d/index.html' % p
print('Lure of the Temptress Retold (unofficial) is running at ' + url + '\\nPress Ctrl+C here to stop.')
if '--no-browser' not in sys.argv: threading.Timer(0.6, lambda: webbrowser.open(url)).start()
try: srv.serve_forever()
except KeyboardInterrupt: print('\\nstopped')
'''
open(os.path.join(out, 'serve.py'), 'w').write(SERVE)
open(os.path.join(out, 'play.sh'), 'w').write('#!/bin/sh\ncd "$(dirname "$0")" && exec python3 serve.py "$@"\n')
os.chmod(os.path.join(out, 'play.sh'), 0o755); os.chmod(os.path.join(out, 'serve.py'), 0o755)
open(os.path.join(out, 'README.txt'), 'w').write('''Lure of the Temptress Retold (unofficial) - browser version
Version ''' + VERSION + '''

THIS IS A MODIFIED VERSION. Lure of the Temptress is Copyright (C) 1991/1992 Revolution Software Ltd. and Copyright (C) Virgin Games. All original game content remains theirs.
This is an unofficial, non-commercial fan version with a new game engine, repainted pictures and other changes. It is not made or endorsed by Revolution Software or Virgin Games.
The original game's licence is in LICENSE.txt. The new program is free software under the GNU GPL version 3 or later (source: the project this was built with).

Run (Linux): ./play.sh        (or: python3 serve.py)
It starts a small local server and opens http://127.0.0.1:8765/index.html in your default browser. Press Ctrl+C in the terminal to stop it.
A server is needed because browsers will not load the game's files from file:// pages. Nothing is sent anywhere: it only listens on 127.0.0.1.

Browser: current Firefox or Chrome/Chromium. Click once on the title screen to enable sound.
Saves live in the browser's local storage for http://127.0.0.1:<port>, so keep using the same port (default 8765) to see your saves. If 8765 is busy the server takes the next free port
and the saves of that port are separate.

Controls: click an object or person to get a menu of what you can do; click the floor to walk; the cog (top left) and satchel (top right) open the settings and what you carry.
Settings: Hint, Save (every save adds a new slot), Load, Restart game, Speed.
URL options: ?nointro  skip the introduction;  ?speed=4  run 4x faster.
''')
if os.path.exists(LICENCE): shutil.copy(LICENCE, os.path.join(out, 'LICENSE.txt'))          # the original game's licence must travel with it
else: print("note: your DOS disks came without the game's LICENSE.txt; this copy is for yourself only and must not be passed on")
tgz = out.rstrip('/') + '.tar.gz'
def nobody(ti): ti.uid = ti.gid = 0; ti.uname = ti.gname = ''; return ti          # the archive must not name the user account it was built on
with tarfile.open(tgz, 'w:gz') as t: t.add(out, arcname=os.path.basename(out), filter=nobody)
print('built', out, '(%.1f MB)' % (sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(out) for f in fs) / 1e6)); print('archive', tgz, '(%.1f MB)' % (os.path.getsize(tgz) / 1e6))
