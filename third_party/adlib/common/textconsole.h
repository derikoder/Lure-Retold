#pragma once
#include "common/scummsys.h"
#define warning(...) (fprintf(stderr, __VA_ARGS__), fputc('\n', stderr))
#define error(...) (warning(__VA_ARGS__), exit(1))
