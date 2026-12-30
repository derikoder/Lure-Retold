#!/bin/sh
# Usage: tools/build_android.sh [--check]        Packs web/ into the Android app -> dist/lure-retold-<version>-android.apk. ./build.sh android calls this. --check: only looks whether the tools are there.
# The app is signed with the debug key that Gradle makes for you in ~/.android the first time. Keep that file: a later version only installs over this one if it is signed with the same key.
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; B="$ROOT/build/android"; G="$B/gradle-8.7/bin/gradle"
export ANDROID_HOME="${ANDROID_HOME:-$B/sdk}" GRADLE_USER_HOME="${GRADLE_USER_HOME:-$B/gradle-home}"; export ANDROID_SDK_ROOT="$ANDROID_HOME"
[ -n "$JAVA_HOME" ] && export PATH="$JAVA_HOME/bin:$PATH"
command -v javac >/dev/null 2>&1 || { echo "Java 17 is needed for the Android version: sudo apt install openjdk-17-jdk (or set JAVA_HOME)"; exit 1; }
JV="$(javac -version 2>&1 | sed 's/[^0-9]*\([0-9]*\).*/\1/')"; if [ "$JV" -lt 17 ] || [ "$JV" -gt 22 ]; then echo "Java $JV was found; Gradle 8.7 needs Java 17 to 22 (set JAVA_HOME to one of those)"; exit 1; fi
[ -x "$G" ] && [ -d "$ANDROID_HOME/platforms/android-34" ] && [ -d "$ANDROID_HOME/build-tools/34.0.0" ] || { echo "The Android tools are missing. Run once: ./tools/get_android_tools.sh"; exit 1; }
[ "$1" = "--check" ] && exit 0
A="$ROOT/android/app/src/main/assets/web"; rm -rf "$A"; mkdir -p "$A"
(cd "$ROOT/web" && tar cf - .) | (cd "$A" && tar xf -)
if [ -f "$ROOT/build/dos/LICENSE.txt" ]; then cp "$ROOT/build/dos/LICENSE.txt" "$A/LICENSE.txt"; fi          # the original game's licence travels with it
grep -q '</head>' "$A/index.html"; sed -i "s#</head>#<script>document.documentElement.classList.add('final')</script></head>#" "$A/index.html"          # no developer bar
echo "sdk.dir=$ANDROID_HOME" > "$ROOT/android/local.properties"
cd "$ROOT/android"; "$G" --no-daemon --console=plain -q :app:assembleRelease
V="$(sed -n "s/.*GAME_VERSION = '\([0-9.]*\)'.*/\1/p" "$ROOT/web/version.js")"; mkdir -p "$ROOT/dist"; O="$ROOT/dist/lure-retold-$V-android.apk"
cp app/build/outputs/apk/release/app-release.apk "$O"; ls -la "$O"
