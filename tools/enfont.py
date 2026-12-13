"""English VWF font for the dialogue dispatcher (codes 0x20-0x9f, 12x16 cells of font page 832).

Glyphs come from tools/font_en.py (the SNES project's font, drawn at 1x here). Letters keep the cells the
Japanese font already gives them (A = 0x32 .. z = 0x65); space, digits and punctuation go in the cells after.
The cells' texels are rewritten whole (text bit 3 + the kanji in bits 0-2): kanji 0x310-0x35f, which share
those texels, are lost; the English script uses none.  Advance = glyph width + 1, read by asm/vwf.asm from
the table `widths()` (one byte per code 0x20-0x9f).

CLI: python -X utf8 tools/enfont.py  -> self-test + work/p5/enfont.png preview
"""
from functools import cache
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import font_en  # noqa: E402

TOP = 4                    # cell row of the glyph's first body row (JP capitals start at row 4)
FIRST, LAST = 0x20, 0x9f
KEEP = range(0x7f, 0x89)   # ▲▼▶◀ arrows the UI draws by code, ー, the page-wait arrow frames 0x87/0x88
SPACE, SPACE_W = 0x08, 3   # control "advance": no sprite; asm/vwf.asm sets its advance to SPACE_W
SPARE = [c for c in list(range(0x66, 0x7f)) + list(range(0x89, 0x9e))]

# extra glyphs beyond font_en: ellipsis, fullwidth name-tag brackets as the heavy brackets
EXTRA = {
    # A visible sprite slot with empty ink for side-view attack announcements.
    '…': (['.....', '.....', '.....', '.....', '.....', '.....', '.....', '.....', '#.#.#'], None),
    '$': (['..#..', '.####', '#.#..', '#.#..', '.###.', '..#.#', '..#.#', '####.', '..#..'], None),
    '@': (['.###.', '#...#', '#.###', '#.#.#', '#.#.#', '#.##.', '#....', '#...#', '.###.'], None),
    '\\': (['#...', '#...', '.#..', '.#..', '..#.', '..#.', '...#', '...#', '...#'], None),
    '^': (['.#.', '#.#', '...', '...', '...', '...', '...', '...', '...'], None),
    '`': (['#.', '.#', '..', '..', '..', '..', '..', '..', '..'], None),
    '|': (['#', '#', '#', '#', '#', '#', '#', '#', '#'], ['#', '#', '.']),
    '［': font_en.G['{'],
    '］': font_en.G['}'],
    '\u00a0': font_en.G[' '],
}


def _chars():
    out = {}
    for i, ch in enumerate('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'):
        out[ch] = 0x32 + i
    out[' '] = SPACE
    rest = [chr(c) for c in range(0x21, 0x7f) if not chr(c).isalpha() and chr(c) not in '[]{}']
    rest += [c for c in EXTRA if c not in rest]
    assert len(rest) <= len(SPARE), (len(rest), len(SPARE))
    for ch, code in zip(rest, SPARE):
        out[ch] = code
    return out


CHARS = _chars()            # char -> code


def shape(ch):
    """12 rows of strings for ch (9 body + 3 descender)."""
    body, desc = EXTRA.get(ch) or font_en.G[ch]
    w = len(body[0])
    return body + (desc or ['.' * w] * 3)


@cache
def widths():
    """bytes, one per code 0x20..0x9f: the pen advance in px (12 for codes this font leaves alone)."""
    w = bytearray([12] * (LAST - FIRST + 1))
    for ch, code in CHARS.items():
        if code >= FIRST:
            w[code - FIRST] = len(shape(ch)[0]) + 1
    return bytes(w)


def advance(ch):
    """Pen advance of one character in px."""
    code = CHARS[ch]
    return SPACE_W if code == SPACE else widths()[code - FIRST]


def cell(code):
    n = code - FIRST
    return (n % 21) * 12, (n // 21) * 16


def draw(px):
    """Write every English glyph into px, a (256, 256) array of 4-bit texels of page 832 (modified in place)."""
    for ch, code in CHARS.items():
        if code == SPACE:
            continue
        u, v = cell(code)
        px[v:v + 16, u:u + 12] = 0
        for y, row in enumerate(shape(ch)):
            for x, c in enumerate(row):
                if c == '#':
                    px[v + TOP + y, u + x] = 8
    return px


def selftest():
    codes = list(CHARS.values())
    assert len(set(codes)) == len(codes), 'two chars share a cell'
    assert SPACE_W == len(font_en.G[' '][0][0]) + 1
    for ch, code in CHARS.items():
        if ch == ' ':
            continue
        assert 0x2b <= code <= 0x9d and code not in KEEP, (ch, hex(code))   # 0x20-0x2a share texels with 0x10-0x1f
        rows = shape(ch)
        assert len(rows) == 12 and len(set(map(len, rows))) == 1 and len(rows[0]) <= 11, ch
        assert TOP + 12 <= 16
    for c in range(0x20, 0x7f):
        if chr(c) not in '[]{}':
            assert chr(c) in CHARS, chr(c)


if __name__ == '__main__':
    selftest()
    import numpy as np
    from PIL import Image
    px = np.zeros((256, 256), 'u1')
    draw(px)
    os.makedirs(os.path.join(ROOT, 'work', 'p5'), exist_ok=True)
    Image.fromarray((px[:112] >= 8).astype('u1') * 255).resize((768, 336), Image.NEAREST).save(
        os.path.join(ROOT, 'work', 'p5', 'enfont.png'))
    print(len(CHARS), 'glyphs ok')
