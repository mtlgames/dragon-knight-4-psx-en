"""Dragon Knight 4 (PS1) font atlas: cell geometry and code -> character table.

The four font pages are 4bpp TIMs whose texels carry two fonts: shades 1-7 are the kanji and shades
8-15 the text font (digits, Latin, kana).  Cell geometry is that of the glyph dispatcher at
0x800138d4 (u/v verified against an exec hook on 0x80013f2c, see docs/re/text.md).

This module holds the atlas loader (page -> shade mask) and the candidate matcher used to build
tbl/codes.tsv; tools/mktbl.py writes the table and the checks in tools/check_text.py guard it.
"""
import os
import pickle
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import pac  # noqa: E402

MWSET = 'DATA/ETC/MWSET.PAC'
CACHE = os.path.join(ROOT, 'work', 'extract', 'cache', 'font.pkl')

# (code lo, code hi, page, shade, kind)
RANGES = [
    (0x20, 0x9f, '832', 'text', 'small'),
    (0xa0, 0x17f, '832', 'text', 'kana16'),
    (0x180, 0x1ff, '832', 'text', 'half'),
    (0x200, 0x2ff, '896', 'text', 'kanji'),
    (0x300, 0x3ff, '832', 'kanji', 'kanji'),
    (0x400, 0x4ff, '896', 'kanji', 'kanji'),
    (0x500, 0x5ff, '960', 'text', 'kanji'),
]


def load_pages(files_root):
    """{'832': px, ...} where px is a (256, 256) array of 4-bit texel values."""
    if os.path.exists(CACHE):
        with open(CACHE, 'rb') as f:
            return pickle.load(f)
    path = os.path.join(files_root, MWSET.replace('/', os.sep))
    d = open(path, 'rb').read()
    outer = pac.entries(d)
    e0 = d[outer[0][1]:outer[0][1] + outer[0][2]]
    inner = pac.entries(e0)
    pages = {}
    for slot, (kind, off, size) in zip(('832', '896', '960'), inner):
        pages[slot] = _tim_px(pac.lzss_decode(e0[off:off + size])[0])
    e1 = d[outer[1][1]:outer[1][1] + outer[1][2]]
    i1 = pac.entries(e1)
    sub = e1[i1[0][1]:i1[0][1] + i1[0][2]]
    i2 = pac.entries(sub)
    pages['768'] = _tim_px(pac.lzss_decode(sub[i2[0][1]:i2[0][1] + i2[0][2]])[0])
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    with open(CACHE, 'wb') as f:
        pickle.dump(pages, f)
    return pages


def _tim_px(body):
    magic = struct.unpack_from('<I', body, 0)[0]
    if magic not in (0x10, 0x11):
        raise ValueError('not a TIM: %r' % body[:4])
    flags = struct.unpack_from('<I', body, 4)[0]
    q = 8
    if flags & 8:
        q += struct.unpack_from('<I', body, q)[0]
    n, x, y, w, h = struct.unpack_from('<IHHHH', body, q)
    data = np.frombuffer(body, 'u1', w * h * 2, q + 12)
    return np.stack([data & 15, data >> 4], -1).reshape(h, w * 4)


# Ink texel values per font, read off the page-832 CLUT: row 0 (text font) draws 6/8/9/10 white,
# row 1 (kanji font) draws 4/7/9/14 white; the other values are the two fonts' drop shadows.
INK = {'text': (6, 8, 9, 10), 'kanji': (4, 7, 9, 14)}


def mask(px, shade):
    return np.isin(px, INK[shade])


def cell_of(code):
    """(page, shade, x, y, w, h) for a glyph code, or None."""
    for lo, hi, page, shade, kind in RANGES:
        if lo <= code <= hi:
            n = code - lo
            if kind == 'small':
                return page, shade, (n % 21) * 12, (n // 21) * 16, 12, 12
            if kind == 'kana16':
                return page, shade, (n & 15) * 16, (n & 0xf0) + 0x60, 16, 16
            if kind == 'half':
                return page, shade, (n % 32) * 8, 0xf0, 8, 12
            return page, shade, (n & 15) * 16, ((n >> 4) & 15) * 16, 16, 16
    return None


def glyph(pages, code):
    c = cell_of(code)
    if not c:
        return None
    page, shade, x, y, w, h = c
    px = pages[page]
    m = mask(px, shade)
    if y + h > m.shape[0]:
        y = m.shape[0] - h
    return m[y:y + h, x:x + w]
