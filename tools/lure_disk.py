"""Reader for Lure of the Temptress DiskN.vga archives + VGA screen decoder.
Ported from ScummVM engines/lure/{disk,decode}.cpp."""
import struct, os

NUM_ENTRIES = 0xBF

class Disk:
    def __init__(self, path):
        self.path = path
        self.data = open(path, 'rb').read()
        assert self.data[:6] == b'heywow', 'bad ident'
        self.file_num = struct.unpack('>H', self.data[6:8])[0]
        self.entries = {}
        for i in range(NUM_ENTRIES):
            rid, _unused, ext, size, off = struct.unpack_from('<HBBHH', self.data, 8 + i * 8)
            if rid == 0xFFFF:
                break
            self.entries[rid] = (size + (0x10000 if ext else 0), off * 0x20)

    def get(self, rid):
        size, off = self.entries[rid]
        return self.data[off:off + size]

def vga_decode(src, max_out=320 * 200 + 1):
    """Port of PictureDecoder::vgaDecode."""
    out = bytearray()
    n = len(src)
    pos = struct.unpack_from('<I', src, 0x400)[0]   # data pointer 1
    pos2 = 0x404                                    # bit-stream pointer
    def dssi():
        nonlocal pos
        v = src[pos] if pos < n else 0
        pos += 1
        return v
    def esbx():
        nonlocal pos2
        v = src[pos2]; pos2 += 1
        return v
    st = {'ch': esbx(), 'cl': 9}
    def bit():
        st['cl'] -= 1
        if st['cl'] == 0:
            st['ch'] = esbx(); st['cl'] = 8
        r = (st['ch'] & 0x80) != 0
        st['ch'] = (st['ch'] << 1) & 0xFF
        return r
    while True:
        al = dssi(); out.append(al); bp = al << 2
        while True:
            if bit():
                if bit():
                    if bit(): break
                    al = src[bp + 3]
                else:
                    al = src[bp + 2] if bit() else src[bp + 1]
            else:
                if bit():
                    al = bp >> 2
                    ah = dssi()
                    if ah == 0:
                        if dssi() == 0:
                            return bytes(out)
                        continue
                    out.extend(bytes([al]) * ah)
                    continue
                al = src[bp]
            out.append(al); bp = al << 2
            if len(out) > max_out: raise ValueError('overflow')

def palette_rgb(raw):
    """6-bit VGA palette -> list of 8-bit (r,g,b)."""
    pal = []
    for i in range(len(raw) // 3):
        r, g, b = raw[i*3:i*3+3]
        pal.append(tuple((c << 2) + (c >> 4) & 0xFF for c in (r, g, b)))
    return pal
