"""Lure string table decoder (port of ScummVM engines/lure/strings.cpp). English v1.1."""
import json, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lure_disk import Disk

STRING_ID_RANGE = 0x7d0

class Strings:
    def __init__(self, game):
        d = Disk(f'{game}/Disk1.vga')
        self.names = d.get(9)
        self.tables = [d.get(0x10), d.get(0x11), d.get(0x12)]
        self.dec = {}
        for seq, ch in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'decoder_en.json'))):
            v = 0
            for i, c in enumerate(seq):
                if c == '1': v |= 1 << i
            self.dec[(len(seq), v)] = ch

    def name(self, i):
        start, = struct.unpack_from('<H', self.names, i * 2)
        return self.names[start:self.names.index(0, start)].decode('latin-1')

    def _init(self, sid):
        if sid < STRING_ID_RANGE: t = self.tables[0]
        elif sid < STRING_ID_RANGE * 2: t = self.tables[1]; sid -= STRING_ID_RANGE
        else: t = self.tables[2]; sid -= STRING_ID_RANGE * 2
        pos = 4; total = 0
        for _ in range(sid >> 5):
            total += struct.unpack_from('<H', t, pos)[0]; pos += 2
        n = sid & 0x1f
        if n:
            p = (sid & 0xffe0) + struct.unpack_from('<H', t, 0)[0]
            for _ in range(n):
                v = t[p]; p += 1
                total += v if not v & 0x80 else (v & 0x7f) << 3
        mask = 0x80 >> ((total & 3) * 2) if total & 3 else 0x80
        pos = (total >> 2) + struct.unpack_from('<H', t, 2)[0]
        st = [t, pos, mask]
        def bit():
            r = 1 if st[0][st[1]] & st[2] else 0
            st[2] >>= 1
            if st[2] == 0: st[2] = 0x80; st[1] += 1
            return r
        while bit() != 0: st[1] += 2
        articles = bit() != 0
        return bit, articles

    def get(self, sid):
        sid &= 0x1fff
        if sid == 0: return ''
        bit, _ = self._init(sid)
        def ch():
            v = 0
            for nb in range(1, 19):
                v |= bit() << (nb - 1)
                if (nb, v) in self.dec: return self.dec[(nb, v)]
            raise ValueError('bad bitstream')
        out = []
        c = ch()
        while c != 0:
            if c == ord('%'): out.append('%' + chr(ch()))
            elif c >= 0xa0: out.append(self.name(c - 0xa0))
            else: out.append(chr(c))
            c = ch()
        return ''.join(out)
