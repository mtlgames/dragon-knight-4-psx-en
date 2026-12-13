"""Build tbl/auto.tsv: glyph code -> character by matching each font cell against MS Gothic.

    python -X utf8 tools/mktbl.py

The comparison is native-resolution Dice overlap with a small shift search (no rescaling), so sparse
glyphs like 。and 、 match as well as kanji.  Cells that no candidate reaches SCORE_FLOOR on are left
out of the table and the codec escapes them as [XXXX]; work/analyze/tbl_review.tsv lists them.
"""
import argparse
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import fontps1  # noqa: E402

TTC = r'C:\Windows\Fonts\msgothic.ttc'
PAD = 3
SCORE_FLOOR = 0.66
SHIFTS = [(dy, dx) for dy in range(-PAD, PAD + 1) for dx in range(-PAD, PAD + 1)]


def render(ch, size, canvas):
    img = Image.new('L', (canvas, canvas), 0)
    ImageDraw.Draw(img).text(((canvas - size) // 2, (canvas - size) // 2), ch, fill=255,
                             font=ImageFont.truetype(TTC, size=size, index=0))
    return np.array(img) > 96


def canonical(m, canvas, size):
    """Place the cell mask centred in a square canvas."""
    out = np.zeros((canvas, canvas), np.float32)
    off = (canvas - size) // 2
    h, w = m.shape
    out[off:off + h, off:off + w] = m.astype(np.float32)
    return out


KANA = [chr(c) for c in range(0x3041, 0x3097)] + [chr(c) for c in range(0x30A1, 0x30FB)]
SYMBOLS = list('、。・「」『』（）［］｛｝【】…‥ー～〜！？♪★☆　,.!?:;~-–—/()[]{}#%&*+=<>@\'"^_|\\`'
               '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz')


def candidates():
    chars = set(SYMBOLS) | set(KANA)
    snes = os.path.join(os.path.dirname(ROOT), 'dragon-knight-4', 'tbl', 'jp.tbl')
    if os.path.exists(snes):
        for ln in open(snes, encoding='utf-8'):
            for ch in ln.split(' ', 1)[-1]:
                if ord(ch) > 0x2000:
                    chars.add(ch)
    for c in range(0x4E00, 0x9FB0):
        chars.add(chr(c))
    return sorted(chars)


class Table:
    def __init__(self, size):
        self.size = size
        self.canvas = size + 2 * PAD + 2
        keep, mats = [], []
        for ch in candidates():
            try:
                m = render(ch, size, self.canvas)
            except Exception:
                continue
            if not m.any():
                continue
            keep.append(ch)
            mats.append(m.ravel().astype(np.float32))
        self.keep = keep
        self.C = np.stack(mats)
        self.sums = self.C.sum(1)

    def variants(self, cell):
        v = canonical(cell, self.canvas, self.size)
        grid = self.canvas
        cols = []
        for dy, dx in SHIFTS:
            c = np.zeros((grid + 2 * PAD, grid + 2 * PAD), np.float32)
            c[PAD:PAD + grid, PAD:PAD + grid] = v
            cols.append(c[PAD + dy:PAD + dy + grid, PAD + dx:PAD + dx + grid].ravel())
        return np.stack(cols, 1)

    def best(self, cell):
        if cell is None or not cell.any():
            return []
        V = self.variants(cell)
        inter = self.C @ V
        scores = 2.0 * inter / (self.sums[:, None] + V.sum(0)[None, :])
        best = scores.max(1)
        order = np.argsort(-best)[:3]
        return [(self.keep[i], float(best[i])) for i in order]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=os.path.join('tbl', 'auto.tsv'))
    a = ap.parse_args()
    files = os.path.join(ROOT, 'work', 'extract', 'files')
    if not os.path.isdir(files):
        sys.exit('extract the disc first: python -X utf8 tools/build.py')
    pages = fontps1.load_pages(files)
    t12 = Table(12)
    t16 = Table(16)
    rows, review = [], []
    for code in range(0x20, 0x600):
        if fontps1.cell_of(code) is None:
            continue
        m = fontps1.glyph(pages, code)
        if m is None or not m.any():
            continue
        r = (t12 if m.shape[0] <= 12 else t16).best(m)
        if not r:
            continue
        ch, sc = r[0]
        rows.append('%03x\t%s\t%.3f\n' % (code, ch, sc))
        if sc < SCORE_FLOOR:
            review.append('%03x\t%s\t%.3f\t%s\t%.3f\n' % (code, ch, sc, r[1][0], r[1][1]))
    out = os.path.join(ROOT, a.out)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        f.writelines(rows)
    rv = os.path.join(ROOT, 'work', 'analyze', 'tbl_review.tsv')
    with open(rv, 'w', encoding='utf-8', newline='\n') as f:
        f.writelines(review)
    print('wrote %s (%d codes), %d below %.2f -> %s' % (a.out, len(rows), len(review), SCORE_FLOOR, rv))


if __name__ == '__main__':
    main()
