"""Redraw the graphics-text rows of docs/re/graphics.md: writes gfx/<name>.png (indexed patches) and gfx/index.tsv
(every place each patch goes, found by scanning the disc for the identical TIM). tools/gfx.py pastes them at build.

    python -X utf8 tools/gfx_make.py            # regenerate every patch + index
    python -X utf8 tools/gfx_make.py --preview  # also work/gfx/preview/<name>.png (original | English, 4x)

Lettering: the dialogue font's glyphs (tools/enfont.py shape(), 9-px caps), one ink index per glyph row
(the originals use a vertical gradient) and a 1-px shadow down-right.
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import enfont  # noqa: E402
import gfx  # noqa: E402
import pac  # noqa: E402
from skill import SKILL  # noqa: E402


def text(s, grad, shadow=None, gap=1):
    """(rows, cols) index array of s, -1 = transparent. grad: ink index per glyph row (12 rows incl. descender)."""
    glyphs = [enfont.shape(c) if c != ' ' else ['.' * (enfont.SPACE_W - gap)] * 12 for c in s]
    w = sum(len(g[0]) + gap for g in glyphs) + 1
    out = np.full((13, w), -1, int)
    x = 0
    for g in glyphs:
        for y, row in enumerate(g):
            for i, c in enumerate(row):
                if c == '#':
                    if shadow is not None and out[y + 1, x + i + 1] == -1:
                        out[y + 1, x + i + 1] = shadow
                    out[y, x + i] = grad[min(y, len(grad) - 1)]
        x += len(g[0]) + gap
    return out


# One entry per redraw: name, source (file, pac path), clear rect (x, y, w, h) filled with `paper`,
# lines [(text, x, y)] drawn at those pixel positions, ink gradient, shadow index.
JOBS = [
    dict(name='hex_select', src=('DATA/HEX1/HEX00A.PAC', '.03.04'), rect=(17, 74, 118, 11), paper=0xe,
         lines=[('Choose a unit.', None, 0)], grad=[8, 8, 8, 8, 8, 7, 6, 5, 4, 4, 4, 4], shadow=2),
    # ending credits: the バンプレ企画 line between the elf logo and the BANPRESTO plate (white, index 1)
    dict(name='credits_banpre', src=('DATA/MAT2/ENDING.PAC', '.01.06'), rect=(0, 92, 84, 12), paper=0,
         lines=[('Banpre Kikaku', None, 0)], grad=[1] * 12, shadow=None),
    # title copyright line: the elf and Banpre Kikaku parts (BANPRESTO 1996 is already Latin)
    dict(name='title_copyright', src=('DATA/ETC/TITLE.PAC', '.00'), rect=(8, 204, 180, 26), rgb=True,
         white_min=150, lines=[('©elf 1994   ©Banpre Kikaku 1996', 3, 9)], ink=(248, 248, 248), shadow=(32, 32, 40)),
]


COPYRIGHT = ['..###..', '.#...#.', '#..##.#', '#.#...#', '#.#...#', '#..##.#', '.#...#.', '..###..', '.......']


def make_rgb(job, tim, px):
    """16bpp art: the old lettering is inpainted (skill typeset.inpaint), then the English drawn in 15-bit colours."""
    sys.path.insert(0, os.path.join(SKILL, 'scripts'))
    import typeset
    x0, y0, w, h = job['rect']
    rgb = np.stack([(px & 31) << 3, (px >> 5 & 31) << 3, (px >> 10 & 31) << 3], -1).astype('u1')
    img = typeset.inpaint(Image.fromarray(rgb[y0:y0 + h, x0:x0 + w]), (0, 0, w, h), white_min=job['white_min'])
    a = np.array(img.convert('RGB')).astype(int)
    for s, dx, dy in job['lines']:
        x = dx
        for c in s:
            g = COPYRIGHT if c == '©' else enfont.shape(c) if c != ' ' else ['.' * (enfont.SPACE_W - 1)] * 9
            for yy, row in enumerate(g):  # 1-px dark outline all round, as the original lettering has
                for i, ch in enumerate(row):
                    if ch == '#':
                        a[dy + yy - 1:dy + yy + 2, x + i - 1:x + i + 2] = job['shadow']
            for yy, row in enumerate(g):
                for i, ch in enumerate(row):
                    if ch == '#':
                        a[dy + yy, x + i] = job['ink']
            x += len(g[0]) + 1
        assert x <= w, '%s: "%s" is %d px, room %d' % (job['name'], s, x, w)
    patch = Image.fromarray(a.astype('u1'))
    patch.save(os.path.join(ROOT, 'gfx', job['name'] + '.png'))
    return tim, px, gfx.rgb15(a)


def make(job):
    data = open(os.path.join(gfx.PRISTINE, job['src'][0]), 'rb').read()
    tim = gfx.pac_get(data, job['src'][1])
    px = gfx.get_px(tim)
    if job.get('rgb'):
        return make_rgb(job, tim, px)
    x0, y0, w, h = job['rect']
    patch = np.full((h, w), job['paper'], int)
    for s, dx, dy in job['lines']:
        t = text(s, job['grad'], job['shadow'])
        dx = (w - t.shape[1]) // 2 if dx is None else dx  # None = centred
        th, tw = min(t.shape[0], h - dy), min(t.shape[1], w - dx)
        assert t.shape[1] <= w - dx, '%s: "%s" is %d px, room %d' % (job['name'], s, t.shape[1], w - dx)
        sub = t[:th, :tw]
        region = patch[dy:dy + th, dx:dx + tw]
        region[sub >= 0] = sub[sub >= 0]
    img = Image.frombytes('P', (w, h), patch.astype('u1').tobytes())
    img.putpalette(gfx.palette(tim))
    img.save(os.path.join(ROOT, 'gfx', job['name'] + '.png'))
    return tim, px, patch


def places(tims):
    """{leaf bytes: [(rel, path)]} for every leaf equal to one of tims, across the whole extracted disc."""
    want = {t: [] for t in tims}
    for root, _, fs in os.walk(gfx.PRISTINE):
        for f in fs:
            if f.endswith(('.XA', '.STR', '.DA')) or not f.upper().endswith(('.PAC',)):
                continue
            p = os.path.join(root, f)
            data = open(p, 'rb').read()
            rel = os.path.relpath(p, gfx.PRISTINE).replace('\\', '/')
            for name, _, body in pac.walk(data):
                if body in want:
                    want[body].append((rel, name))
    return want


def main(preview):
    os.makedirs(os.path.join(ROOT, 'gfx'), exist_ok=True)
    made = [(job, make(job)) for job in JOBS]
    where = places([tim for _, (tim, _, _) in made])
    rows = ['# png\tfile\tpac path\tx\ty  (tools/gfx_make.py writes this file)']
    for job, (tim, px, patch) in made:
        assert where[tim], job['name'] + ': source TIM not found'
        for rel, path in sorted(where[tim]):
            rows.append('%s.png\t%s\t%s\t%d\t%d' % (job['name'], rel, path, job['rect'][0], job['rect'][1]))
        print('%s: %d places' % (job['name'], len(where[tim])))
        if preview:
            new = px.copy()
            x, y, w, h = job['rect']
            new[y:y + h, x:x + w] = patch
            if job.get('rgb'):
                def look(v):
                    return np.stack([(v & 31) << 3, (v >> 5 & 31) << 3, (v >> 10 & 31) << 3], -1).astype('u1')
            else:
                pal = np.array(gfx.palette(tim), 'u1').reshape(-1, 3)

                def look(v):
                    return pal[v]
            pad = 8
            x0, y0, x1, y1 = max(0, x - pad), max(0, y - pad), x + w + pad, y + h + pad
            pair = np.concatenate([look(px[y0:y1, x0:x1]), look(new[y0:y1, x0:x1])], 0)
            d = os.path.join(ROOT, 'work', 'gfx', 'preview')
            os.makedirs(d, exist_ok=True)
            im = Image.fromarray(pair)
            im.resize((im.width * 4, im.height * 4), 0).save(os.path.join(d, job['name'] + '.png'))
    open(gfx.INDEX, 'w', encoding='utf-8', newline='\n').write('\n'.join(rows) + '\n')


if __name__ == '__main__':
    main('--preview' in sys.argv)
