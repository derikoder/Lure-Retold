"""Reader for the Amiga 'heywow' disk indexes (Lure-0/a/b/c.adf, custom format, big-endian).
Index at byte 0x1800: 'heywow', u16 BE disk number, then 8-byte entries: u16 id, u8 unused(0xff), u8 sizeExt, u16 size, u16 sectorOffset (x512 = absolute ADF offset).
Sample resources are 'BB' + IFF 8SVX FORM."""
import struct
INDEX = 0x1800

class AmigaDisk:
    def __init__(self, path):
        self.data = open(path, 'rb').read()
        d = self.data
        assert d[INDEX:INDEX + 6] == b'heywow'
        self.disk_no, = struct.unpack_from('>H', d, INDEX + 6)
        self.entries = {}; self.order = []
        p = INDEX + 8
        while True:
            rid, unused, ext, size, off = struct.unpack_from('>HBBHH', d, p); p += 8
            if rid == 0xFFFF or rid == 0 and size == 0 and off == 0: break
            self.entries[rid] = (size + (0x10000 if ext else 0), off * 512); self.order.append(rid)
            if len(self.order) > 400: break
    def get(self, rid):
        size, off = self.entries[rid]; return self.data[off:off + size]

def parse_8svx(b):
    """returns dict(name, rate, octaves, oneshot, repeat, volume, body bytes (signed 8-bit), compression) from 'BB'+FORM or bare FORM."""
    if b[:2] == b'BB': b = b[2:]
    assert b[:4] == b'FORM' and b[8:12] == b'8SVX', b[:12]
    p = 12; out = {}
    while p + 8 <= len(b):
        tag = b[p:p+4]; ln, = struct.unpack_from('>I', b, p + 4); body = b[p+8:p+8+ln]
        if tag == b'VHDR':
            one, rep, spc, rate, octv, comp, vol = struct.unpack('>IIIHBBI', body[:20]); out.update(oneshot=one, repeat=rep, samples_per_cycle=spc, rate=rate, octaves=octv, compression=comp, volume=vol)
        elif tag == b'NAME': out['name'] = body.split(b'\0')[0].decode('latin-1')
        elif tag == b'ANNO': out['anno'] = body.split(b'\0')[0].decode('latin-1')
        elif tag == b'BODY': out['body'] = body
        p += 8 + ln + (ln & 1)
    return out
