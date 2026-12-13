"""PAC containers and their LZSS. Format: docs/re/pac.md.

CLI: python -X utf8 tools/pac.py FILE.. -> lists entries."""
import struct
import sys


def entries(data):
    """[(type, offset, size)] or None when data is not a PAC."""
    out, pos, first = [], 0, None
    while first is None or pos < first:
        if pos + 12 > len(data):
            return None
        kind, off, size, pad = struct.unpack_from('<HIIH', data, pos)
        if pad or off + size > len(data) or off < pos + 12:
            return None
        if first is None:
            first = off
        out.append((kind, off, size))
        pos += 12
    return out if pos == first else None


def lzss_decode(src):
    """src = [u32 size][flag byte + 8 tokens]..; Okumura LZSS (4096 ring, start 0xFEE, zeros)."""
    size = struct.unpack_from('<I', src)[0]
    ring, r, out, i, flags = bytearray(4096), 0xFEE, bytearray(), 4, 0
    while len(out) < size:
        flags >>= 1
        if not flags & 0x100:
            flags = src[i] | 0xFF00
            i += 1
        if flags & 1:
            run = src[i:i + 1]
            i += 1
        else:
            p = src[i] | (src[i + 1] & 0xF0) << 4
            n = (src[i + 1] & 0x0F) + 3
            i += 2
            run = None
        if run is not None:
            out.append(run[0])
            ring[r] = run[0]
            r = (r + 1) & 0xFFF
        else:
            for k in range(n):
                c = ring[(p + k) & 0xFFF]
                out.append(c)
                ring[r] = c
                r = (r + 1) & 0xFFF
    return bytes(out[:size]), i


def walk(data, path=''):
    """Yield (index path, type, unpacked bytes) for every leaf entry, through nested PACs."""
    for i, (kind, off, size) in enumerate(entries(data) or []):
        body = data[off:off + size]
        if kind == 0x1001:
            body = lzss_decode(body)[0]
        name = f'{path}.{i:02d}'
        if size and entries(body):
            yield from walk(body, name)
        else:
            yield name, kind, body


if __name__ == '__main__':
    for path in sys.argv[1:]:
        d = open(path, 'rb').read()
        print(path, len(d))
        for kind, off, size in entries(d) or []:
            print(f'  {kind:04x} off={off:#x} size={size:#x} {d[off:off + 8].hex()}')
