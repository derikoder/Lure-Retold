#pragma once
#include "audio/mixer.h"
struct OSystem { Audio::Mixer m; Audio::Mixer *getMixer() { return &m; } };
extern OSystem *g_system;
