"""Graphics text: export a TIM from a (nested) PAC as an indexed PNG, and paste redrawn indexed PNGs back.

    python -X utf8 tools/gfx.py export DATA/HEX1/HEX00A.PAC .03.04 out.png [--clut N]
    python -X utf8 tools/gfx.py check            # every gfx/index.tsv row applies; prints files touched

gfx/index.tsv rows: png <TAB> file <TAB> pac path (as tools/timsheets.py places, e.g. .03.04) <TAB> x <TAB> y.
The PNG holds palette indices (mode P, the TIM's own index numbers); it is pasted at (x, y) in pixel units.
One PNG may be pasted into many places (the same strip in every BTLBG*.PAC). The build calls files().
"""
import os
import struct
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import pac  # noqa: E402

PRISTINE = os.environ.get('DK4_SOURCE', os.path.join(ROOT, 'work', 'extract', 'files'))
INDEX = os.path.join(ROOT, 'gfx', 'index.tsv')


def _image(tim):
    """(bpp, pixel offset, h, w in 16-bit units, clut array or None) of a 4/8/16bpp TIM."""
    flags = struct.unpack_from('<I', tim, 4)[0]
    assert flags & 3 in (0, 1, 2), 'only 4/8/16bpp TIMs'
    clut, q = None, 8
    if flags & 8:
        n, _, _, cw, ch = struct.unpack_from('<IHHHH', tim, 8)
        clut = np.frombuffer(tim, '<u2', cw * ch, 20).reshape(ch, cw)
        q += n
    _, _, _, w, h = struct.unpack_from('<IHHHH', tim, q)
    return (4, 8, 16)[flags & 3], q + 12, h, w, clut


def get_px(tim):
    """Palette indices (4/8bpp) or raw 15-bit colours (16bpp) as an (h, width in pixels) array."""
    bpp, p, h, w, _ = _image(tim)
    if bpp == 16:
        return np.frombuffer(tim, '<u2', h * w, p).reshape(h, w).copy()
    raw = np.frombuffer(tim, 'u1', h * w * 2, p).reshape(h, w * 2)
    return np.stack([raw & 15, raw >> 4], -1).reshape(h, w * 4) if bpp == 4 else raw.copy()


def rgb15(rgb):
    """(..., 3) 8-bit RGB -> PS1 15-bit colour (STP clear)."""
    rgb = np.asarray(rgb).astype(int) >> 3
    return (rgb[..., 0] | rgb[..., 1] << 5 | rgb[..., 2] << 10).astype('<u2')


def set_px(tim, px):
    bpp, p, h, w, _ = _image(tim)
    if bpp == 16:
        assert px.shape == (h, w)
        data = px.astype('<u2').tobytes()
    elif bpp == 4:
        assert px.shape == (h, w * 4) and px.max() < 16
        pr = px.reshape(h, w * 2, 2).astype('u1')
        data = (pr[..., 0] | (pr[..., 1] << 4)).tobytes()
    else:
        assert px.shape == (h, w * 2)
        data = px.astype('u1').tobytes()
    return tim[:p] + data + tim[p + len(data):]


def palette(tim, row=0):
    """Flat RGB list for PIL from CLUT row `row` (grey ramp when the TIM has none)."""
    bpp, _, _, _, clut = _image(tim)
    n = 1 << bpp
    v = clut.reshape(-1)[row * n:(row + 1) * n] if clut is not None else None
    if v is None or len(v) < n:
        return [c for i in range(n) for c in (i * 255 // (n - 1),) * 3]
    v = v.astype(int)
    return [c for x in v for c in ((x & 31) << 3, (x >> 5 & 31) << 3, (x >> 10 & 31) << 3)]


# BTLE7A/BTLEND*.DAT (credit pages): fixed 24-sector chunks, each a PAC padded with zeros; path '@60.00'.
CHUNK = 24 * 2048


def _chunk(data, path):
    n, _, rest = path[1:].partition('.')
    n = int(n)
    c = data[n * CHUNK:(n + 1) * CHUNK]
    return n, c[:max(o + s for _, o, s in pac.entries(c))], '.' + rest


def pac_get(data, path):
    if path.startswith('@'):
        _, data, path = _chunk(data, path)
    for part in path.strip('.').split('.'):
        kind, off, size = pac.entries(data)[int(part)]
        data = data[off:off + size]
        if kind == 0x1001:
            data = pac.lzss_decode(data)[0]
    return data


def pac_edit(data, path, fn):
    """data with the entry at path ('.03.04') replaced by fn(entry bytes), LZSS and alignment kept."""
    if path.startswith('@'):  # the game reads the whole chunk: the new PAC must fit it
        n, c, rest = _chunk(data, path)
        new = pac_edit(c, rest, fn)
        assert len(new) <= CHUNK, '%s: chunk grew to %d bytes' % (path, len(new))
        return data[:n * CHUNK] + new + bytes(CHUNK - len(new)) + data[(n + 1) * CHUNK:]
    parts = path.strip('.').split('.')
    ents = pac.entries(data)
    items = [(k, data[o:o + s]) for k, o, s in ents]
    align = next((a for a in (1, 2, 4, 8) if pac.pack(items, a) == data), None)
    assert align, 'PAC does not repack byte for byte'
    i = int(parts[0])
    kind, body = items[i]
    if kind == 0x1001:
        body = pac.lzss_decode(body)[0]
    body = pac_edit(body, '.'.join(parts[1:]), fn) if len(parts) > 1 else fn(body)
    items[i] = (kind, pac.lzss_encode(body) if kind == 0x1001 else body)
    return pac.pack(items, align)


def rows():
    if not os.path.exists(INDEX):
        return []
    out = []
    for ln in open(INDEX, encoding='utf-8'):
        if ln.strip() and not ln.startswith('#'):
            png, rel, path, x, y = ln.rstrip('\n').split('\t')[:5]
            out.append((png, rel, path, int(x), int(y)))
    return out


def paste(tim, img, x, y):
    px = get_px(tim)
    if _image(tim)[0] == 16:  # 16bpp: an RGB PNG; pure black is transparent on PS1, so it keeps the old texel
        a = rgb15(np.array(img.convert('RGB')))
        a = np.where(a == 0, px[y:y + a.shape[0], x:x + a.shape[1]], a)
    else:
        a = np.array(img)
        assert img.mode == 'P', 'PNG must be indexed (mode P) with the TIM\'s index numbers'
    assert y + a.shape[0] <= px.shape[0] and x + a.shape[1] <= px.shape[1], 'PNG runs past the TIM'
    px[y:y + a.shape[0], x:x + a.shape[1]] = a
    new = set_px(tim, px)
    assert (get_px(new) == px).all()
    return new


def files(base=None):
    """base ({rel: bytes} already edited) plus every file a gfx/index.tsv row pastes into."""
    out = dict(base or {})
    for png, rel, path, x, y in rows():
        img = Image.open(os.path.join(ROOT, 'gfx', png))
        data = out.get(rel) or open(os.path.join(PRISTINE, rel), 'rb').read()
        out[rel] = pac_edit(data, path, lambda tim: paste(tim, img, x, y))
    return out


def export(rel, path, png, row=0):
    tim = pac_get(open(os.path.join(PRISTINE, rel), 'rb').read(), path)
    px = get_px(tim).astype('u1')
    img = Image.frombytes('P', (px.shape[1], px.shape[0]), px.tobytes())
    img.putpalette(palette(tim, row))
    img.save(png)
    return img.size


def _selftest():
    rel = 'DATA/HEX1/HEX00A.PAC'
    data = open(os.path.join(PRISTINE, rel), 'rb').read()
    tim = pac_get(data, '.03.04')
    again = pac_edit(data, '.03.04', lambda t: t)  # LZSS re-encodes differently; the unpacked tree must match
    assert [b for _, _, b in pac.walk(again)] == [b for _, _, b in pac.walk(data)]
    assert set_px(tim, get_px(tim)) == tim


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'export':
        row = int(a[a.index('--clut') + 1]) if '--clut' in a else 0
        print(export(a[1], a[2], a[3], row))
    elif a[0] == 'check':
        _selftest()
        print('gfx: %d rows, files: %s' % (len(rows()), ' '.join(sorted(files()))))
