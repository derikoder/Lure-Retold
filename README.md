# Lure of the Temptress Retold (unofficial)

A fan project that builds a new version of Revolution Software's 1992 adventure *Lure of the Temptress* **from your own disks**. The result runs on Linux (in a web browser) and on Android phones and tablets (with touch controls).

- a new game engine written for the web, following the original's own scripts
- **the Amiga version's music and sound**: recordings of doors, fire, water and laughter, where the DOS version has only the tones of an AdLib card ([where each sound comes from](docs/sounds.md))
- updated graphics: every room at four times the size, traced from the original pictures
- a map of the town, and five new alley scenes to go with it ([you can keep the original ones](#new-or-original-alleys))
- the original story, conversations, puzzles and characters

> **There is no game in this repository.** It holds only scripts and program code. The pictures, texts, music and program of the original belong to Revolution Software Ltd. and Virgin Games. You have to get the DOS **and** the Amiga version yourself (the DOS version is [available free of charge online](#step-2-put-your-disks-in-place)). The scripts read them on your computer and make the game from them; nothing is uploaded anywhere.
>
> This project is not made or endorsed by Revolution Software or Virgin Games.

## What you need

- A 64-bit PC with Linux. So far it has been built on **one computer only**, with Ubuntu 26.04. Other computers and other kinds of Linux should work but have not been tested ([please tell us how it went](#tested-so-far)).
- About 4 GB of free memory and 1 GB of free disk space (3 GB with the Android version).
- The game, twice. **Neither version is included here; you have to get both yourself:**
  - the **English DOS version** (VGA): `Lure.exe`, `Disk1.vga`, `Disk2.vga`, `Disk3.vga`, `Disk4.vga`. It has been made available free of charge, and you can download it from the [ScummVM website](https://www.scummvm.org/games/)
  - the **English Amiga version**: images of its four disks (`.adf` files). I know of no free release of this one, so you need your own copy

Why both? The pictures, texts and story are read from the DOS version. The music and sound come from the Amiga version, which has recordings instead of an AdLib card's tones. [Where the sounds come from](docs/sounds.md) explains it sound by sound.

## Step 1: install the tools

On Ubuntu, Debian or Linux Mint:

```sh
sudo apt install git python3 python3-numpy python3-pil ffmpeg g++ fonts-urw-base35
```

Then get this project:

```sh
git clone https://github.com/derikoder/Lure-Retold.git
cd Lure-Retold
```

## Step 2: put your disks in place

```
Lure-Retold/
  game/
    dos/      Lure.exe  Disk1.vga  Disk2.vga  Disk3.vga  Disk4.vga  LICENSE.txt
    amiga/    four .adf files
```

**DOS.** This project does not include or download the game, so you have to get it yourself. Revolution has allowed the DOS version to be passed on free of charge, and the [ScummVM project](https://www.scummvm.org/games/) offers it for download. Take "Lure of the Temptress - Freeware Version (English)" and unpack it into `game/dos` (or copy the files from your own disks). Sub-folders and capital or small letters do not matter. Copy its `LICENSE.txt` too: that licence has to stay with every copy of the game.

**Amiga.** Copy the images of your four disks into `game/amiga`. They must be plain `.adf` files, so unpack `.zip` or `.adz` files first. The names do not matter; the script recognises each disk by its contents.

The project was made with exactly these files. Others may work, but have not been tried (`Lure.exe` has to be this one):

| File | MD5 |
|---|---|
| Lure.exe | `315d6d7f8ace4433684ea8d72bbb0af9` |
| Disk1.vga | `e45ea5d279a268c7d3c6524c2f63a2d2` |
| Disk2.vga | `ff4ba260451e403c10ed5f5b62035657` |
| Disk3.vga | `5e12d3bc0c0f96ec78a1db5f7da17eef` |
| Disk4.vga | `f4bf6832c0da3b674751c2cd4100425a` |
| Amiga disk 1 | `cc18c48c6579fb3dcb57c6a64895a053` |
| Amiga disk 2 | `0cd7a87dfa03c11e505c310f9cd3f5d6` |
| Amiga disk 3 | `d95d7edc3e134e06f627d46285a084b6` |
| Amiga disk 4 | `4c3ac4d326f1cb26e987fccaf5302377` |

`md5sum game/dos/* game/amiga/*` shows yours.

## Step 3: build the Linux version

```sh
./build.sh
```

The script checks your tools and disks, takes the game's data out of them, and repaints the rooms. This took 21 minutes on an 8-core PC with 16 GB of memory; with fewer cores or less memory it takes longer. You can stop it with Ctrl+C and start it again later; it goes on where it was.

### New or original alleys?

I know that changing scenes of a much-loved game may be controversial, so this one is your choice.

When I tried to relate the places in the game to a map of the town, some things did not fit, above all on the way from the Weregate to West Street, on to Smithy Street and then to the Market Place. The original shows the same two alley pictures again and again. Nothing in them shows that the Weregate and the caves are near, or the buildings of West Street and Smithy Street, and they did not match their surroundings on the map. So I made new scenes for the five alleys between West Street, Smithy Street and the Market Place, which lead from one street into the next. The other alleys keep their original scenes, and the ways through the town, the puzzles and the story are the same.

The new scenes are what you get by default. If you would rather have the original ones, build with:

```sh
./build.sh --original-alleys
```

They are repainted like all the other rooms, and come with their original descriptions. The option works for Android too (`./build.sh android --original-alleys`). You can change your mind later: run the script again with or without the option, and only these five rooms are made again. Give the option at every build, because without it you get the new scenes.

## Step 4: play

```sh
cd dist/lure-retold-*-linux
./play.sh
```

Your web browser opens with the game (a current Firefox or Chrome). Click once on the title screen to switch the sound on. Ctrl+C in the terminal stops it. Your saved games are kept by the browser.

`dist` also holds the same folder as a `.tar.gz`, to take to another Linux computer. That one needs only Python 3 and a browser.

## Step 5 (optional): build the Android version

1. Install Java 17 and two small tools:

   ```sh
   sudo apt install openjdk-17-jdk curl unzip
   ```

2. Fetch Google's Android tools and Gradle. This is needed only once and downloads several hundred megabytes. Google's licence is shown; you have to accept it.

   ```sh
   ./tools/get_android_tools.sh
   ```

3. Build the app:

   ```sh
   ./build.sh android
   ```

   The first time, Gradle downloads some more parts it needs.

4. Copy `dist/lure-retold-<version>-android.apk` to your phone or tablet (Android 5 or newer) and open it there. Android will ask you to allow installing apps from this source.

`./build.sh all` builds both versions. For the original alleys add `--original-alleys` here too.

The app is signed with a key that is made on your computer the first time (`~/.android/debug.keystore`). Keep that file if you want to install a later build over this one without losing your saved games.

## How to play

- Click or tap a person or thing to see what you can do with it. Click or tap the floor to walk.
- The cog (top left) opens the settings: hint, save, load, restart. The satchel (top right) shows what you carry.
- The map is in the menu once you are out of the dungeon.

## If something goes wrong

| Message | What to do |
|---|---|
| `Not installed: ...` | Repeat step 1. |
| `These files of the DOS game are missing` | Look at step 2. The `.ega` files are not used. |
| `Lure.exe is not the English DOS version` | Other languages keep their data in other places and cannot be used. |
| `Amiga disk ... was not found` | All four are needed, unpacked, as `.adf`. |
| `... failed` | The end of the step's log is shown; the whole log is in `build/logs`. Run the same command again to go on. |
| The computer runs out of memory | `./build.sh linux --jobs 1` does one step at a time. |

To start over, delete the folders `build`, `web/assets` and `web/updated`.

## What is not the same as the DOS game

- The sound is the Amiga version's, because it is much better; the DOS game's AdLib music is not made. [Where the sounds come from](docs/sounds.md) lists every one. Two noises in the first room that the Amiga version does not have (the jangling keys and a very short random noise) are made from the DOS version.
- Saved games of the original cannot be loaded.

## How it works

| Folder | Contents |
|---|---|
| `tools/export_*.py`, `make_chars.py`, `scripts.py` | read rooms, figures, conversations and scripts from the DOS files |
| `tools/amiga_*.py` | read the Amiga samples and play its music and effects into `.ogg` files |
| `tools/paint_*.py`, `*_kit.py`, `*_things.py` | repaint the rooms, tracing the extracted originals |
| `tools/build_game.py` | runs all of these in the right order |
| `tools/check_pictures.py`, `pictures.json` | compare your new pictures with the author's |
| `web/` | the game itself (JavaScript) |
| `docs/sounds.md` | where each sound in the game comes from |
| `android/` | the small Android app round it |
| `tools/adlib_sounds.py`, `third_party/adlib` | play two DOS sounds on an emulated AdLib card (the emulator comes from MAME, by way of ScummVM) |
| `third_party/create_lure` | ScummVM's reader for the tables inside `Lure.exe` |

`python3 tools/build_game.py --list` shows the steps; `--again paint_market` repeats one after you changed a script.

### Where are the new pictures?

Not in this repository, because they are traced from the original's and so contain Revolution's artwork. The `paint_*.py` scripts draw them on your computer during the build. No artificial intelligence or online service takes part in that: each script finds the stones, boards and tiles in the original picture and draws them again by fixed rules. Anything that looks random starts from fixed numbers, so the same disks give the same pictures. That has been checked on one computer only; see below.

### Tested so far

At the end, the build compares its 242 new pictures with the ones made on my computer and tells you how many are the same. This is what it found so far:

| System | Python | numpy | Pillow | Exactly the same | Too small to see | Real differences |
|---|---|---|---|---|---|---|
| Ubuntu 26.04 (the computer the list was made on) | 3.14 | 2.3.5 | 12.1.1 | 242 | 0 | 0 |
| the same computer, newer libraries | 3.14 | 2.5.4 | 12.3.0 | 241 | 1 | 0 |

**Nobody has confirmed the repainting on another computer yet.** The scripts should run with Python 3.9 or newer, but older versions of Python, numpy and Pillow, other processors and other kinds of Linux are untested. Differences too small to see would be no surprise and do no harm. A build that stops, or a real difference, would be a fault.

If you try it, please open an issue on GitHub, whether it worked or not, and paste the text of `build/picture-check.txt`. It holds the result and the versions of your system, and nothing personal. If a step failed, add the end of its log from `build/logs`, but look through it first: it can contain the name of your folder. Please describe a faulty picture in words and do not attach a screenshot: pictures of the game should stay out of this project's pages.

`python3 tools/check_pictures.py` repeats the comparison (with `--original-alleys` if you built those). The list it uses, `tools/pictures.json`, contains only sizes, checksums and sums of the values, no pictures.

## Licences and thanks

- **The code in this repository** is free software under the [GNU General Public License, version 3 or later](LICENSE). Much of the reading of the game's files follows the Lure engine of [ScummVM](https://www.scummvm.org), and `third_party/create_lure` is a copy of ScummVM's own tool, and `third_party/adlib` contains MAME's AdLib emulator as ScummVM uses it. Many thanks to its authors.
- **The game** made with it is a modified version of *Lure of the Temptress*, Copyright © 1991/1992 Revolution Software Ltd., Copyright © Virgin Games. The GPL does not cover it. The licence that comes with the free DOS version applies to that version; it says nothing about the Amiga version's music and sounds. **So please do not pass on the finished game; share this repository instead.**
- **The fonts** in `web/fonts` are P052 by URW++; see `web/fonts/LICENSE-P052.txt`.

Please never add game files, disk images or anything made from them to this repository, screenshots and videos included. `.gitignore` leaves them out.
