#pragma once
#include "common/scummsys.h"
namespace Common { class RandomSource { uint32 s = 1; public: RandomSource(const char *) {} uint getRandomBit() { s = s * 1103515245u + 12345u; return s >> 31; } }; }      // only the drums use it, and the game has none
