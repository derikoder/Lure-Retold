#!/bin/sh
# Usage: ./build.sh [linux|android|all|data] [--original-alleys] [--jobs N]        (default: linux)
# Builds "Lure of the Temptress Retold (unofficial)" from your own DOS and Amiga disks. Read README.md first: the disks go into game/dos and game/amiga.
#   linux    dist/lure-retold-<version>-linux.tar.gz (and the same as a folder), played in a web browser
#   android  dist/lure-retold-<version>-android.apk  (needs Java 17 and, the first time, ./tools/get_android_tools.sh)
#   all      both            data   only the pictures, texts and sounds in web/
#   --original-alleys   keeps the original's alley scenes round West Street and Smithy Street instead of the new ones
set -e
cd "$(dirname "$0")"; WHAT=linux
N=""; OLD=""
while [ $# -gt 0 ]; do case "$1" in
  linux|android|all|data) WHAT="$1";; --original-alleys) OLD="$1";;
  --jobs) case "$2" in ""|*[!0-9]*|0) echo "--jobs needs a number, for example --jobs 2"; exit 2;; esac; N="$2"; shift;;
  -h|--help|help) sed -n '2,7p' "$0"; exit 0;; *) echo "Unknown: $1   (./build.sh --help shows what can be given)"; exit 2;; esac; shift; done
echo "1. Checking the tools"
MISSING=""; for c in python3 ffmpeg g++; do command -v $c >/dev/null 2>&1 || MISSING="$MISSING $c"; done
if [ -n "$MISSING" ]; then echo "Not installed:$MISSING. See \"Step 1\" in README.md."; exit 1; fi
ffmpeg -hide_banner -encoders 2>/dev/null | grep -q libvorbis || { echo "This ffmpeg cannot write Ogg Vorbis (libvorbis)."; exit 1; }
PY=python3; [ -x .venv/bin/python ] && PY=.venv/bin/python
$PY -c 'import sys; assert sys.version_info >= (3, 9); import numpy, PIL; from PIL import features; assert features.check("freetype2")' 2>/dev/null || { echo "Python 3.9 or newer with numpy and Pillow is needed. See \"Step 1\" in README.md."; exit 1; }
$PY -c 'import sys; sys.path.insert(0, "tools"); import paint_title'
if [ "$WHAT" = android ] || [ "$WHAT" = all ]; then sh tools/build_android.sh --check; fi
echo "2. Making the game data from your disks"
$PY tools/build_game.py $OLD ${N:+--jobs $N}
echo "   Comparing the new pictures with the author's"
$PY tools/check_pictures.py $OLD || echo "  The pictures could not be compared. The build goes on."
if [ "$WHAT" = linux ] || [ "$WHAT" = all ]; then echo "3. Packing the Linux version"; $PY tools/make_standalone.py; fi
if [ "$WHAT" = android ] || [ "$WHAT" = all ]; then echo "3. Building the Android version"; sh tools/build_android.sh; fi
echo "Done."
