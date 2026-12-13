"""Render every glyph code used by the script as labelled sheets (frequency order) for reading by eye.

    python -X utf8 tools/glyphsheet.py [--min 200] [--per 128]   (writes work/analyze/gsheet/)
"""
import argparse
import collections
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import fontps1  # noqa
import scripts  # noqa

OUT = os.path.join(ROOT, 'work', 'analyze', 'gsheet')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--per', type=int, default=160)
    ap.add_argument('--sort', default='freq', choices=['freq', 'code'])
    ap.add_argument('--min', type=lambda s: int(s, 16), default=0)
    ap.add_argument('--zoom', type=int, default=3)
    a = ap.parse_args()
    cnt = collections.Counter()
    for bid, data, regs in scripts.blocks():
        for s, e in regs:
            for t in scripts.tokens(data, s, e):
                if 0x10 <= t < 0x600:
                    cnt[t] += 1
    pages = fontps1.load_pages(os.path.join(ROOT, 'work', 'extract', 'files'))
    codes = [c for c, _ in cnt.most_common()] if a.sort == 'freq' else sorted(cnt)
    codes = [c for c in codes if c >= a.min]
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, 'order_%03x.tsv' % a.min), 'w', encoding='utf-8') as f:
        for c in codes:
            f.write('%03x\t%d\n' % (c, cnt[c]))
    Z, COLS = a.zoom, 16
    cw, ch = 16 * Z + 8, 16 * Z + 16
    for k in range(0, len(codes), a.per):
        chunk = codes[k:k + a.per]
        rows = (len(chunk) + COLS - 1) // COLS
        img = Image.new('RGB', (COLS * cw, rows * ch), 'white')
        d = ImageDraw.Draw(img)
        for i, c in enumerate(chunk):
            x0, y0 = (i % COLS) * cw, (i // COLS) * ch
            g = fontps1.glyph(pages, c)
            if g is not None:
                gi = Image.fromarray(np.where(g, 0, 255).astype('uint8')).resize(
                    (g.shape[1] * Z, g.shape[0] * Z), Image.NEAREST)
                img.paste(gi, (x0 + 4, y0 + 2))
            d.rectangle([x0 + 3, y0 + 1, x0 + 4 + 16 * Z, y0 + 2 + 16 * Z], outline=(200, 200, 255))
            d.text((x0 + 6, y0 + 16 * Z + 3), '%03x' % c, fill=(200, 0, 0))
        img.save(os.path.join(OUT, '%s_%02d.png' % (a.sort, k // a.per)))
    print(len(codes), 'codes;', sum(cnt.values()), 'tokens')


if __name__ == '__main__':
    main()
