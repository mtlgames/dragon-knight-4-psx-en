"""PAC containers and their LZSS. Format: docs/re/pac.md.

CLI: python -X utf8 tools/pac.py FILE.. -> lists entries."""
import hashlib
import os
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


CACHE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'work', 'lzss')


def lzss_encode(data):
    """Inverse of lzss_decode, cached in work/lzss by content hash (a full build spends minutes here).
    A cached stream is used only if it decodes back to data."""
    path = os.path.join(CACHE, hashlib.sha1(data).hexdigest())
    if os.path.exists(path):
        with open(path, 'rb') as f:
            out = f.read()
        if lzss_decode(out)[0] == data:
            return out
    out = _lzss_encode(data)
    os.makedirs(CACHE, exist_ok=True)
    with open(path, 'wb') as f:
        f.write(out)
    return out


def _lzss_encode(data):
    """Greedy longest match (3..18) over the last 4096 bytes, ring start 0xFEE.
    Positions before the first byte are the ring's zero fill, so leading zero runs can match there too."""
    out = bytearray(struct.pack('<I', len(data)))
    buf = bytes(0xFEE) + data            # window index k = ring pos (k & 0xFFF) for k >= 0
    heads = {}                           # 3-byte prefix -> recent window indices
    i, n = 0xFEE, len(buf)
    for k in range(0xFEE - 2, 0xFEE):    # zero-fill positions reachable as match sources
        heads.setdefault(buf[k:k + 3], []).append(k)
    while i < n:
        flag_at, flags = len(out), 0
        out.append(0)
        for bit in range(8):
            if i >= n:
                break
            best, best_k = 0, 0
            for k in reversed(heads.get(buf[i:i + 3], [])[-64:]):
                if i - k > 4096 - 18:
                    break
                m = 0
                while m < 18 and i + m < n and buf[k + m] == buf[i + m]:
                    m += 1
                if m > best:
                    best, best_k = m, k
                    if m == 18:
                        break
            if best >= 3:
                p = best_k & 0xFFF
                out += bytes((p & 0xFF, (p >> 4) & 0xF0 | (best - 3)))
                step = best
            else:
                flags |= 1 << bit
                out.append(buf[i])
                step = 1
            for k in range(i, i + step):
                heads.setdefault(buf[k:k + 3], []).append(k)
            i += step
        out[flag_at] = flags
    return bytes(out)


def pack(items, align=1):
    """Inverse of entries(): [(type, body)] -> PAC bytes, each body after the 12-byte table starting on a
    multiple of align (zero padding; HEX*.PAC use 4, MWSET.PAC 1). No padding after the last body."""
    pos = 12 * len(items)
    head, body = bytearray(), bytearray()
    for kind, data in items:
        body += bytes(-(pos + len(body)) % align)
        head += struct.pack('<HIIH', kind, pos + len(body), len(data), 0)
        body += data
    return bytes(head + body)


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
