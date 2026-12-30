"""Lure animation (sprite sheet) decoder. Port of ScummVM AnimationDecoder::decode_data
(engines/lure/decode.cpp) + Hotspot::setAnimation frame extraction (hotspots.cpp)."""
import struct

DS = 0xAC50
PIXELFLAG_HAS_TABLE = 4

def anim_record(exe, off):
    aid, flags, _u, up, dn, lf, rt, uf, df, lff, rf = struct.unpack_from('<HB6sHHHHBBBB', exe, DS + off)
    return dict(off=off, anim_id=aid, flags=flags, up=up, down=dn, left=lf, right=rt,
                up_frame=uf, down_frame=df, left_frame=lff, right_frame=rf)

def decode_data(src, src_start, out_size):
    dest = bytearray(out_size + 0x100)
    n = len(src)
    st = dict(p=src_start, cd=0, bc=0, dx=0, carry=False)
    def byte():  # next source byte (0 past the end)
        v = src[st['p']] if st['p'] < n else 0
        st['p'] += 1
        return v
    def get_byte(): st['cd'] = (st['cd'] & 0xff00) | byte()
    def rcl():
        c = st['cd']; res = (c & 0x8000) != 0
        st['cd'] = ((c << 1) + (1 if st['carry'] else 0)) & 0xffff
        st['carry'] = res
    def step():   # rcl + bit-counter refill (the repeated idiom in the C code)
        rcl(); st['bc'] = (st['bc'] - 1) & 0xffff
        if st['bc'] == 0: get_byte(); st['bc'] = 8
    def hi(k, v): st[k] = (st[k] & 0xff) | ((v << 8) & 0xffff)
    def lo(k, v): st[k] = (st[k] & 0xff00) | (v & 0xff)
    def decode_data_2():
        hi('dx', st['cd'] >> 8)
        for _ in range(8):
            rcl(); st['bc'] = (st['bc'] - 1) & 0xffff
            if st['bc'] == 0:
                if st['p'] >= n: st['cd'] &= 0xff00
                else: get_byte()
                st['bc'] = 8

    pd = 0
    for _ in range(16):
        c = byte(); dest[pd + 0x10] = c & 0xf; dest[pd] = c >> 4
        c = byte(); dest[pd + 0x30] = c & 0xf; dest[pd + 0x20] = c >> 4
        pd += 1
    pd = 0x40
    st['cd'] = (byte() << 8) | byte()
    st['bc'] = 4
    dest[pd] = (st['cd'] >> 8) & 0xf0
    t = st['cd'] >> 12
    st['cd'] = (st['cd'] << 4) & 0xffff
    st['dx'] = 1
    BX = lambda x: dest[(t + x) & 0xffff]
    loop = True
    while loop:
        while True:
            st['carry'] = False
            step()
            if not st['carry']: t = BX(0); break
            step()
            if not st['carry']:
                step()
                t = BX(0x10) if not st['carry'] else BX(0x20)
                break
            step()
            if not st['carry']: t = BX(0x30); break
            hi('dx', st['cd'] >> 12)
            st['carry'] = False
            for _ in range(4): step()
            dxh = st['dx'] >> 8
            if dxh == BX(0):
                tmp1 = st['bc']; tmp2 = st['dx']
                decode_data_2()
                lo('dx', st['dx'] >> 8)
                decode_data_2()
                hi('bc', st['dx'] & 0xff); lo('bc', st['dx'] >> 8)
                st['dx'] = tmp2
                if st['bc'] == 0: loop = False; break
            elif dxh == BX(0x10):
                tmp1 = st['bc']
                decode_data_2()
                st['bc'] = st['dx'] >> 8
            elif dxh == BX(0x20):
                hi('dx', st['cd'] >> 10)
                for _ in range(6): step()
                tmp1 = st['bc']; st['bc'] = st['dx'] >> 8
            elif dxh == BX(0x30):
                hi('dx', st['cd'] >> 11)
                for _ in range(5): step()
                tmp1 = st['bc']; st['bc'] = st['dx'] >> 8
            else:
                t = st['dx'] >> 8
                break
            if st['dx'] & 1:
                dest[pd] |= t; pd += 1
                st['bc'] -= 1; st['dx'] &= 0xfffe
            hi('dx', (t << 4) & 0xff)
            t = (t | (st['dx'] >> 8)) & 0xff
            for _ in range(st['bc'] >> 1):
                dest[pd] = t; pd += 1
            st['bc'] &= 1
            if st['bc']:
                dest[pd] = t & 0xf0; st['dx'] |= 1
            st['bc'] = tmp1
            t &= 0x0f
        if loop:
            st['dx'] ^= 1
            if st['dx'] & 1:
                hi('dx', (t << 4) & 0xff)
                dest[pd] = st['dx'] >> 8
            else:
                dest[pd] |= t; pd += 1
    return bytes(dest)

def frames(src, flags, width, height, color_offset=0):
    """Return list of frames, each a bytes of width*height palette indices."""
    num, = struct.unpack_from('<H', src, 0)
    hdr = struct.unpack_from(f'<{num}H', src, 2)
    total = sum((h + 31) // 32 for h in hdr)
    out_size = (total + 0x81) << 4
    dest = decode_data(src, (num + 1) * 2 + 6, out_size)
    pos = 0x40; frame_off = 0x40; out = []
    for k in range(num):
        if flags & PIXELFLAG_HAS_TABLE: pos = frame_off
        rows = bytearray()
        for _ in range(height):
            for _ in range(width // 2):
                b = dest[pos]; pos += 1
                rows += bytes([color_offset + (b >> 4), color_offset + (b & 0xf)])
        out.append(bytes(rows))
        if flags & PIXELFLAG_HAS_TABLE:
            frame_off += hdr[k] >> 1
    return out
