// The few things of ScummVM that mame.cpp and mame.h use, so that they can be compiled unchanged and without the rest of ScummVM. Written for this project; GPL version 3 or later.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#ifndef M_PI
#define M_PI 3.14159265358979323846
#endif
typedef uint8_t uint8; typedef int8_t int8; typedef uint16_t uint16; typedef int16_t int16; typedef uint32_t uint32; typedef int32_t int32; typedef unsigned int uint; typedef unsigned char byte;
#define ARRAYSIZE(x) ((int)(sizeof(x) / sizeof(x[0])))
#define ARRAYCLEAR(x) memset(x, 0, sizeof(x))
template<typename T> inline T CLIP(T v, T lo, T hi) { return v < lo ? lo : v > hi ? hi : v; }
template<typename T> inline T MIN(T a, T b) { return a < b ? a : b; }
template<typename T> inline T MAX(T a, T b) { return a > b ? a : b; }
