#pragma once
#include "common/scummsys.h"
namespace Audio { class EmulatedChip { public: virtual ~EmulatedChip() {} void stop() {} void stopCallbacks() {} virtual bool isStereo() const = 0; protected: virtual void generateSamples(int16 *buffer, int length) = 0; }; }
namespace OPL { class OPL { public: virtual ~OPL() {} virtual bool init() = 0; virtual void reset() = 0; virtual void write(int a, int v) = 0; virtual void writeReg(int r, int v) = 0; }; }
