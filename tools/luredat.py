"""Reader for lure.dat (built locally by ref/scummvm/devtools/create_lure from Lure.exe; see build/)."""
import struct
class LureDat:
    def __init__(self, path, lang=3):
        d = open(path, 'rb').read(); self.d = d
        assert d[:4] == b'lure', d[:6]
        p = 6; base = None
        while d[p] != 0xff:
            if d[p] == lang: base = struct.unpack_from('<I', d, p + 1)[0]; break
            p += 5
        assert base is not None
        assert d[base:base + 6] == b'heywow'
        self.base = base; self.entries = {}
        for i in range(0xBF):
            rid, _u, ext, size, off = struct.unpack_from('<HBBHH', d, base + 8 + i * 8)
            if rid == 0xFFFF: break
            self.entries[rid] = (size + (0x10000 if ext else 0), off * 0x20 + base)
    def get(self, rid):
        s, o = self.entries[rid]; return self.d[o:o + s]
