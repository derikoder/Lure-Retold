lure_adlib plays one sound of the DOS version on an emulated AdLib card and writes it out as plain samples. tools/adlib_sounds.py uses it for the two noises of the first room that only the DOS version has.
mame.cpp and mame.h are unchanged copies of audio/softsynth/opl from ScummVM (https://www.scummvm.org), version 2026.1.0, commit f8d66eae4e6f7454196ded0ebb113c6a74842f5c: MAME's emulator of the AdLib chip by
Tatsuyuki Satoh (licences: see the top of mame.cpp). lure_adlib.cpp was written for this project after ScummVM's own player for this game, whose frequency table it contains; GNU GPL version 3 or later.
common/ and audio/ hold only the few lines that mame.cpp needs in order to be compiled without the rest of ScummVM.
