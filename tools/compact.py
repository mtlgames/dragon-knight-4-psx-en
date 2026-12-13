"""On-demand text expansion, paired with asm/compact.asm. All addresses below omit 0x80100000."""
import struct

import scripts


def layout(bid):
    if 'MWSET.PAC' in bid:
        return 0xec000, 0xef800, 0xf0000
    if bid.startswith(('DATA/HEX1/', 'DATA/HEX2/')):
        return 0xdc000, 0xe6000, 0xe8000
    return 0xdc000, 0xea100, 0xec000


def pack(bid, block):
    base, scratch, end = layout(bid)
    if len(block) <= end - base:
        return block
    regs = scripts.read_header(block)
    out = bytearray(len(regs) * 2)
    for i, (a, b) in enumerate(regs):
        # The battle mini-font reads names directly through index 222.
        plain = 'MWSET.PAC' in bid and i < 223
        offset = len(out) // 2
        assert offset < 0x8000
        struct.pack_into('<H', out, i * 2, offset if plain else offset | 0x8000)
        if plain:
            out.extend(block[a:b])
            continue
        assert b - a <= end - scratch, (bid, i, b - a)
        out.append((scratch >> 8) & 255)
        for t in scripts.tokens(block, a, b):
            if t < 255:
                out.append(t)
            else:
                out.extend(struct.pack('<BH', 255, t))
        if len(out) % 2:
            out.append(0)
    assert len(out) <= scratch - base, (bid, len(out), scratch - base)
    assert unpack(bid, out) == block
    return bytes(out)


def unpack(bid, data):
    """Follow each emitted offset independently, just like the game's two lookup paths."""
    n = struct.unpack_from('<H', data)[0] & 0x7fff
    result = bytearray(2 * n)
    base, scratch, end = layout(bid)
    table = struct.unpack_from(f'<{n}H', data)
    assert len(data) <= (scratch if max(table) >= 32768 else end) - base
    for i, word in enumerate(table):
        struct.pack_into('<H', result, 2 * i, len(result) // 2)
        pos = (word & 32767) * 2
        limit = (table[i + 1] & 32767) * 2 if i + 1 < n else len(data)
        if word < 32768:
            result.extend(data[pos:limit])
            continue
        assert 0xe0000 + data[pos] * 256 == scratch
        pos += 1
        start = len(result)
        while True:
            t = data[pos]
            pos += 1
            if t == 255:
                t, = struct.unpack_from('<H', data, pos)
                pos += 2
            result.extend(struct.pack('<H', t))
            if not t:
                break
        assert pos + pos % 2 == limit and len(result) - start <= end - scratch
    return bytes(result)
