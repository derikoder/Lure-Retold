#!/bin/sh
# Usage: tools/get_android_tools.sh        Downloads what the Android build needs into build/android (about 330 MB to download, 1 GB on disk): Google's Android command line tools with
# platform 34 and build-tools 34.0.0, and Gradle 8.7. Google's licence is shown and has to be accepted. Needs Java 17 (package openjdk-17-jdk, or set JAVA_HOME), curl and unzip; 64-bit PC only.
# Already have an Android SDK? Set ANDROID_HOME to it and this script only fetches what is missing there.
set -e
cd "$(dirname "$0")/.."; B="$PWD/build/android"; mkdir -p "$B/dl"; SDK="${ANDROID_HOME:-$B/sdk}"
for c in curl unzip sha256sum; do command -v $c >/dev/null 2>&1 || { echo "$c is not installed"; exit 1; }; done
[ -n "$JAVA_HOME" ] && PATH="$JAVA_HOME/bin:$PATH"; command -v javac >/dev/null 2>&1 || { echo "Java 17 is needed: sudo apt install openjdk-17-jdk"; exit 1; }
if [ ! -x "$B/gradle-8.7/bin/gradle" ]; then
  echo "Gradle 8.7 ..."; curl -fL -o "$B/dl/gradle.zip" https://services.gradle.org/distributions/gradle-8.7-bin.zip
  echo "544c35d6bd849ae8a5ed0bcea39ba677dc40f49df7d1835561582da2009b961d  $B/dl/gradle.zip" | sha256sum -c - ; unzip -q -o "$B/dl/gradle.zip" -d "$B"; rm "$B/dl/gradle.zip"
fi
if [ ! -d "$SDK/platforms/android-34" ] || [ ! -d "$SDK/build-tools/34.0.0" ]; then
  M="$SDK/cmdline-tools/latest/bin/sdkmanager"
  if [ ! -x "$M" ]; then
    echo "Android command line tools ..."; curl -fL -o "$B/dl/cmdline.zip" https://dl.google.com/android/repository/commandlinetools-linux-16111833_latest.zip
    echo "e025545c62a8e64c7559119566a569fb1dec5f60  $B/dl/cmdline.zip" | sha1sum -c -; mkdir -p "$SDK/cmdline-tools"; unzip -q -o "$B/dl/cmdline.zip" -d "$SDK/cmdline-tools"; mv "$SDK/cmdline-tools/cmdline-tools" "$SDK/cmdline-tools/latest"; rm "$B/dl/cmdline.zip"
  fi
  "$M" --sdk_root="$SDK" "platforms;android-34" "build-tools;34.0.0"
fi
echo "The Android tools are ready. Now: ./build.sh android"
