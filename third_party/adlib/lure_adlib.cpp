// lure_adlib: plays one sound of the DOS version of Lure of the Temptress on an emulated AdLib card.
// Usage: lure_adlib <seconds> < sound.mid > sound.raw          (raw: 44100 Hz, one channel, signed 16 bit)
//
// This is ScummVM's way of playing it, cut down to what one sound effect needs. The rules follow MidiDriver_ADLIB_Lure (engines/lure/sound.cpp), MidiDriver_ADLIB_Multisource
// (audio/adlib_ms.cpp), MidiParser (audio/midiparser.cpp) and EmulatedChip (audio/chip.cpp); the frequency table is theirs. Copyright (C) the ScummVM team.
// This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public License as published by the Free Software Foundation, either version 3 of
// the License, or (at your option) any later version. It comes without any warranty. See the file LICENSE.
#include "mame.h"
#include "common/system.h"
#include <vector>
static OSystem sys; OSystem *g_system = &sys;
static const int RATE = 44100, CALLS = 250, CHANNELS = 9;                       // the player looks for new notes 250 times a second
static const int USER_VOLUME = 192;                                             // ScummVM's normal volume setting (of 256)

typedef OPL::MAME::OPL Emulator; struct Chip : Emulator { void samples(int16 *b, int n) { generateSamples(b, n); } };
static Chip chip; static int shadow[256];
static void reg(int r, int v, bool force = false) { v &= 0xff; if (force || shadow[r] != v) { shadow[r] = v; chip.writeReg(r, v); } }

// notes higher than 0xF000 are one octave higher; otherwise only the lower 10 bits count
static const uint16 FREQUENCY[192] = {
	0x02B2, 0x02B4, 0x02B7, 0x02B9, 0x02BC, 0x02BE, 0x02C1, 0x02C3, 0x02C6, 0x02C9, 0x02CB, 0x02CE, 0x02D0, 0x02D3, 0x02D6, 0x02D8,
	0x02DB, 0x02DD, 0x02E0, 0x02E3, 0x02E5, 0x02E8, 0x02EB, 0x02ED, 0x02F0, 0x02F3, 0x02F6, 0x02F8, 0x02FB, 0x02FE, 0x0301, 0x0303,
	0x0306, 0x0309, 0x030C, 0x030F, 0x0311, 0x0314, 0x0317, 0x031A, 0x031D, 0x0320, 0x0323, 0x0326, 0x0329, 0x032B, 0x032E, 0x0331,
	0x0334, 0x0337, 0x033A, 0x033D, 0x0340, 0x0343, 0x0346, 0x0349, 0x034C, 0x034F, 0x0352, 0x0356, 0x0359, 0x035C, 0x035F, 0x0362,
	0x0365, 0x0368, 0x036B, 0x036F, 0x0372, 0x0375, 0x0378, 0x037B, 0x037F, 0x0382, 0x0385, 0x0388, 0x038C, 0x038F, 0x0392, 0x0395,
	0x0399, 0x039C, 0x039F, 0x03A3, 0x03A6, 0x03A9, 0x03AD, 0x03B0, 0x03B4, 0x03B7, 0x03BB, 0x03BE, 0x03C1, 0x03C5, 0x03C8, 0x03CC,
	0x03CF, 0x03D3, 0x03D7, 0x03DA, 0x03DE, 0x03E1, 0x03E5, 0x03E8, 0x03EC, 0x03F0, 0x03F3, 0x03F7, 0x03FB, 0x03FE, 0xFE01, 0xFE03,
	0xFE05, 0xFE07, 0xFE08, 0xFE0A, 0xFE0C, 0xFE0E, 0xFE10, 0xFE12, 0xFE14, 0xFE16, 0xFE18, 0xFE1A, 0xFE1C, 0xFE1E, 0xFE20, 0xFE21,
	0xFE23, 0xFE25, 0xFE27, 0xFE29, 0xFE2B, 0xFE2D, 0xFE2F, 0xFE31, 0xFE34, 0xFE36, 0xFE38, 0xFE3A, 0xFE3C, 0xFE3E, 0xFE40, 0xFE42,
	0xFE44, 0xFE46, 0xFE48, 0xFE4A, 0xFE4C, 0xFE4F, 0xFE51, 0xFE53, 0xFE55, 0xFE57, 0xFE59, 0xFE5C, 0xFE5E, 0xFE60, 0xFE62, 0xFE64,
	0xFE67, 0xFE69, 0xFE6B, 0xFE6D, 0xFE6F, 0xFE72, 0xFE74, 0xFE76, 0xFE79, 0xFE7B, 0xFE7D, 0xFE7F, 0xFE82, 0xFE84, 0xFE86, 0xFE89,
	0xFE8B, 0xFE8D, 0xFE90, 0xFE92, 0xFE95, 0xFE97, 0xFE99, 0xFE9C, 0xFE9E, 0xFEA1, 0xFEA3, 0xFEA5, 0xFEA8, 0xFEAA, 0xFEAD, 0xFEAF
};
struct Operator { uint8 misc, level, attack, release, wave; };
struct Channel { Operator op[2]; uint8 feedback; int bend, note, velocity, chip, frequency; bool on, known; } ch[16];
static int used = 0, bendRange = 1;

static int opOffset(int c, int o) { return c / 3 * 8 + c % 3 + o * 3; }
static void instrument(Channel &c, const uint8 *d) {                             // an instrument of the AdLib BNK format without its first two fields
	for (int i = 0; i < 2; i++) {
		const uint8 *p = d + 13 * i;                                              // key scaling level, multiplier, feedback, attack, sustain, sustained?, decay, release, level, tremolo, vibrato, key scaling rate, connection
		c.op[i] = { uint8(p[1] | (p[11] ? 0x10 : 0) | (p[5] ? 0x20 : 0) | (p[10] ? 0x40 : 0) | (p[9] ? 0x80 : 0)), uint8(p[8] | p[0] << 6), uint8(p[6] | p[3] << 4), uint8(p[7] | p[4] << 4), d[26 + i] };
	}
	c.feedback = (d[12] ? 0 : 1) | d[2] << 1; c.known = true;
}
static void volume(Channel &c, int i) {
	int level = c.op[i].level & 0x3f;
	if (i == 1 || (c.feedback & 1)) { int v = ((0x3f - level) * c.velocity + 0x40) >> 7; level = 0x3f - (v * USER_VOLUME >> 8); }
	reg(0x40 + opOffset(c.chip, i), level | (c.op[i].level & 0xc0));
}
static void frequency(Channel &c) {
	int note = c.note >= 12 ? c.note - 12 : 0, bend = ((c.bend - 0x2000) >> 5) * (1 << (bendRange - 1));
	int v = CLIP((note << 4) + ((bend + 8) >> 4), 0, 0x5ff), block = (v >> 4) / 12, f = FREQUENCY[(v >> 4) % 12 << 4 | (v & 15)];
	if (f < 0xf000) { if (block > 0) block--; else f >>= 1; }
	c.frequency = (f & 0x3ff) | block << 10; reg(0xa0 + c.chip, c.frequency); reg(0xb0 + c.chip, c.frequency >> 8 | (c.on ? 0x20 : 0));
}
static void keyOff(Channel &c) { if (c.on) { reg(0xb0 + c.chip, c.frequency >> 8 & 0x1f); c.on = false; } }
static void noteOn(Channel &c, int note, int velocity) {
	if (!c.known) return;
	if (c.chip < 0) { if (used == CHANNELS) return; c.chip = used++; }
	keyOff(c); c.on = true; c.note = note; c.velocity = velocity;
	for (int i = 0; i < 2; i++) { int o = opOffset(c.chip, i); reg(0x20 + o, c.op[i].misc); volume(c, i); reg(0x60 + o, c.op[i].attack); reg(0x80 + o, c.op[i].release); reg(0xe0 + o, c.op[i].wave); }
	reg(0xc0 + c.chip, c.feedback); frequency(c);
}

static std::vector<uint8> mid; static size_t pos;
static int next() { if (pos >= mid.size()) { fputs("the sound ends too early\n", stderr); exit(1); } return mid[pos++]; }
static uint32 length() { uint32 v = 0; int b; do { b = next(); v = v << 7 | (b & 0x7f); } while (b & 0x80); return v; }

int main(int argc, char **argv) {
	double seconds = argc > 1 ? atof(argv[1]) : 5; int b;
	while ((b = getchar()) != EOF) mid.push_back(b);
	if (mid.size() < 22 || memcmp(&mid[0], "MThd\0\0\0\6\0\0", 10) || memcmp(&mid[14], "MTrk", 4)) { fputs("not a sound with a single track\n", stderr); return 1; }
	uint32 ppqn = mid[12] << 8 | mid[13]; pos = 22; if (!ppqn) return 1;
	for (Channel &c : ch) { c = Channel(); c.bend = 0x2000; c.chip = -1; }
	chip.init(); reg(1, 0x20, true); reg(2, 0, true); reg(3, 0, true); reg(4, 0x60, true); reg(4, 0x80, true); reg(8, 0, true);
	for (int r : { 0x20, 0x40, 0x60, 0x80, 0xe0 }) for (int c = 0; c < CHANNELS; c++) for (int i = 0; i < 2; i++) reg(r + opOffset(c, i), r == 0x40 ? 0x3f : 0, true);
	for (int r : { 0xa0, 0xb0, 0xc0 }) for (int c = 0; c < CHANNELS; c++) reg(r + c, 0, true);
	reg(0xbd, 0, true);

	uint32 perTick = (500000 + (ppqn >> 2)) / ppqn, now = 0, due = length() * perTick; int status = 0; bool playing = true;
	std::vector<int16> out; int64_t want = int64_t(seconds * RATE), step = (int64_t(RATE) << 16) / CALLS, clock = 0; int16 buf[512];
	while (int64_t(out.size()) < want) {
		now += 1000000 / CALLS;
		while (playing && due <= now) {
			if (mid[pos] & 0x80) status = next();
			Channel &c = ch[status & 15];
			if (status == 0xff) {
				int type = next(); uint32 n = length(); if (pos + n > mid.size()) return 1; const uint8 *d = &mid[0] + pos; pos += n;
				if (type == 0x2f) { playing = false; for (Channel &k : ch) keyOff(k); break; }
				if (type == 0x51 && n == 3) perTick = ((d[0] << 16 | d[1] << 8 | d[2]) + (ppqn >> 2)) / ppqn;
				if (type == 0x7f && n >= 6 && d[0] == 0 && d[1] == 0 && d[2] == 0x3f && d[3] == 0) {
					if (d[4] == 1 && n == 0x22 && d[5] < 16) instrument(ch[d[5]], d + 6);
					if (d[4] == 3) bendRange = CLIP<int>(d[5], 1, 8);
				}
			} else if (status == 0xf0) pos += length();
			else {
				int p = next(), q = (status & 0xe0) == 0xc0 ? 0 : next();
				switch (status & 0xf0) {
				case 0x90: if (q) { noteOn(c, p, q); break; }                       // a note with velocity 0 ends it
				case 0x80: if (c.on && c.note == p) keyOff(c); break;
				case 0xd0: if (c.on) { c.velocity = p; volume(c, 0); volume(c, 1); } break;
				case 0xe0: c.bend = q << 7 | p; if (c.on) frequency(c); break;
				}
			}
			due += length() * perTick;
		}
		int64_t n = ((clock + step) >> 16) - (clock >> 16); clock += step; chip.samples(buf, int(n)); out.insert(out.end(), buf, buf + n);
	}
	fwrite(&out[0], 2, size_t(want), stdout); return 0;
}
