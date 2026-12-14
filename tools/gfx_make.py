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


# Serif lettering for the credit book pages (DejaVu, Bitstream Vera licence; matplotlib ships it): docs/fonts.md
DEJAVU_SERIF_BOLD = os.path.join(os.path.dirname(__import__('matplotlib').__file__), 'mpl-data', 'fonts', 'ttf',
                                 'DejaVuSerif-Bold.ttf')


# One entry per redraw: name, source (file, pac path), clear rect (x, y, w, h) filled with `paper`,
# lines [(text, x, y)] drawn at those pixel positions, ink gradient, shadow index.
JOBS = [
    dict(name='hex_select', src=('DATA/HEX1/HEX00A.PAC', '.03.04'), rect=(17, 74, 118, 11), paper=0xe,
         lines=[('Choose a unit.', None, 0)], grad=[8, 8, 8, 8, 8, 7, 6, 5, 4, 4, 4, 4], shadow=2),
    # ending credits: the バンプレ企画 line between the elf logo and the BANPRESTO plate (white, index 1)
    dict(name='credits_banpre', src=('DATA/MAT2/ENDING.PAC', '.01.06'), rect=(0, 92, 84, 12), paper=0,
         lines=[('Banpre Kikaku', None, 0)], grad=[1] * 12, shadow=None),
    # credit book page バンプレ企画 (both endings' page streams); paper copied from the plain rows 16 px above
    dict(name='credits_page_banpre', src=('DATA/BTLE7A/BTLEND.DAT', '@60.00'), rect=(16, 70, 96, 15), paper_dy=-16,
         lines=[('Banpre Kikaku', None, -1)], ttf=(DEJAVU_SERIF_BOLD, 11), ink=45,
         places=[('DATA/BTLE7A/BTLEND.DAT', '@60.00'), ('DATA/BTLE7A/BTLEND_A.DAT', '@58.00')]),
    # title copyright line: the elf and Banpre Kikaku parts (BANPRESTO 1996 is already Latin). The second part
    # ends where the old 1996 did (x 172), so its ink covers the dense 企画 strokes instead of a smeared fill
    dict(name='title_copyright', src=('DATA/ETC/TITLE.PAC', '.00'), rect=(8, 204, 180, 26), rgb=True,
         white_min=230, dark_max=80, lines=[('©elf 1994', 3, 9), ('©Banpre Kikaku 1996', 85, 9)], ink=(248, 248, 248), shadow=(32, 32, 40)),
    # map-battle unit box: the name mini-font (HEX.BIN draws names from these cells) and the unit-type strips
    dict(name='hex_minifont', src=('DATA/HEX1/HEX00A.PAC', '.03.04'), rect=(104, 200, 128, 48), cells=True),
    dict(name='hex_units_a', src=('DATA/HEX1/HEX00A.PAC', '.03.04'), rect=(104, 168, 152, 8),
         strips=[('Sword', 0, 32), ('Dragon:A', 32, 72), ('Ninja', 104, 48)]),
    dict(name='hex_units_b', src=('DATA/HEX1/HEX00A.PAC', '.03.04'), rect=(104, 176, 152, 8),
         strips=[('Magic', 0, 32), ('Dragon:G', 32, 72), ('Golem', 104, 48)]),
    dict(name='hex_units_c', src=('DATA/HEX1/HEX00A.PAC', '.03.04'), rect=(104, 184, 128, 8),
         strips=[('Rider', 0, 32), ('Sapper', 32, 40), ('M.Sword', 72, 56)]),
    dict(name='hex_units_d', src=('DATA/HEX1/HEX00A.PAC', '.03.04'), rect=(104, 192, 120, 8),
         strips=[('Axe', 0, 32), ('Cannon', 32, 40), ('Priest', 72, 40)]),  # u,w from the table in HEX.BIN
    dict(name='hex_units_e', src=('DATA/HEX1/HEX00A.PAC', '.03.04'), rect=(0, 144, 168, 8),
         strips=[('Bow', 0, 32), ('Brawl', 32, 40), ('Ninja', 72, 48), ('Golem', 120, 48)]),
]


COPYRIGHT = ['..###..', '.#...#.', '#..##.#', '#.#...#', '#.#...#', '#..##.#', '.#...#.', '..###..', '.......']

# Battle mini-font (8x8 cells, HEX.BIN's name drawer): 5x7 capitals; lowercase are small caps (rows 0,2,3,5,6 of the
# capital, drawn 2 rows lower), so names read without descenders. Ink 8, shadow 2 right/below, as the kana cells.
MINI = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', (s.split() for s in '''
.###. #...# #...# ##### #...# #...# #...#|####. #...# #...# ####. #...# #...# ####.|.###. #...# #.... #.... #.... #...# .###.
####. #...# #...# #...# #...# #...# ####.|##### #.... #.... ####. #.... #.... #####|##### #.... #.... ####. #.... #.... #....
.###. #...# #.... #.### #...# #...# .####|#...# #...# #...# ##### #...# #...# #...#|.###. ..#.. ..#.. ..#.. ..#.. ..#.. .###.
..### ...#. ...#. ...#. ...#. #..#. .##..|#...# #..#. #.#.. ##... #.#.. #..#. #...#|#.... #.... #.... #.... #.... #.... #####
#...# ##.## #.#.# #.#.# #...# #...# #...#|#...# ##..# ##..# #.#.# #..## #..## #...#|.###. #...# #...# #...# #...# #...# .###.
####. #...# #...# ####. #.... #.... #....|.###. #...# #...# #...# #.#.# #..#. .##.#|####. #...# #...# ####. #.#.. #..#. #...#
.#### #.... #.... .###. ....# ....# ####.|##### ..#.. ..#.. ..#.. ..#.. ..#.. ..#..|#...# #...# #...# #...# #...# #...# .###.
#...# #...# #...# #...# #...# .#.#. ..#..|#...# #...# #...# #.#.# #.#.# #.#.# .#.#.|#...# #...# .#.#. ..#.. .#.#. #...# #...#
#...# #...# .#.#. ..#.. ..#.. ..#.. ..#..|##### ....# ...#. ..#.. .#... #.... #####|.###. #...# #..## #.#.# ##..# #...# .###.
..#.. .##.. ..#.. ..#.. ..#.. ..#.. .###.|.###. #...# ....# ...#. ..#.. .#... #####|####. ....# ....# .###. ....# ....# ####.
...#. ..##. .#.#. #..#. ##### ...#. ...#.|##### #.... ####. ....# ....# #...# .###.|.###. #.... #.... ####. #...# #...# .###.
##### ....# ...#. ..#.. .#... .#... .#...|.###. #...# #...# .###. #...# #...# .###.|.###. #...# #...# .#### ....# ....# .###.
'''.strip().replace('\n', '|').split('|'))))
MINI.update({c: [r.replace('x', '#') for r in s.split()] for c, s in {
    '!': '..x.. ..x.. ..x.. ..x.. ..x.. ..... ..x..', "'": '..x.. ..x.. .x... ..... ..... ..... .....',
    '-': '..... ..... ..... .xxx. ..... ..... .....', '.': '..... ..... ..... ..... ..... ..... ..x..',
    ',': '..... ..... ..... ..... ..... ..x.. .x...', ':': '..... ..x.. ..... ..... ..... ..x.. .....',
    '?': '.xxx. x...x ....x ...x. ..x.. ..... ..x..', '/': '....x ....x ...x. ..x.. .x... x.... x....',
    '(': '...x. ..x.. .x... .x... .x... ..x.. ...x.', ')': '.x... ..x.. ...x. ...x. ...x. ..x.. .x...',
    '&': '.xx.. x..x. x.x.. .x... x.x.x x..x. .xx.x', '+': '..... ..x.. ..x.. xxxxx ..x.. ..x.. .....',
}.items()})
# Cells: 16 a row from (104, 200), index = row * 16 + col. The unit box's number drawer uses cells 0-9 (digits) and
# 19-22 (+, signs) directly, and cell 95 is the I of IPT: those keep their art. HEX.BIN maps each code through
# mini_table() (insert.MINIFONT_PATCH): letters and punctuation to free cells, English digits to the game's digits.
MINI_KEEP = set(range(10)) | set(range(19, 23)) | {95}
MINI_FREE = [c for c in range(96) if c not in MINI_KEEP]
MINI_LO, MINI_HI = 0x32, 0x99  # table covers codes MINI_LO..MINI_HI-1; others draw MINI_FREE[-1], left blank


def mini_map():
    """{char: cell} for every English char the mini-font draws."""
    chars = [chr(c) for c in range(65, 91)] + [chr(c) for c in range(97, 123)] + [c for c in MINI if not c.isalnum()]
    out = dict(zip(chars, MINI_FREE))
    assert len(chars) < len(MINI_FREE)
    out.update({str(d): d for d in range(10)})
    return out


def mini_table():
    """bytes: cell for each code MINI_LO..MINI_HI-1 (enfont codes)."""
    cell = mini_map()
    by_code = {code: cell[ch] for ch, code in enfont.CHARS.items() if ch in cell}
    return bytes(by_code.get(c, MINI_FREE[-1]) for c in range(MINI_LO, MINI_HI))


def mini_glyph(c):
    if c.islower():
        g = MINI[c.upper()]
        return ['.....'] * 2 + [g[i] for i in (0, 2, 3, 5, 6)]
    return MINI[c]


def mini_put(out, c, x, y):
    """Draw one mini glyph into out (index array) at x, y: ink 8, shadow 2 right, below and diagonal."""
    g = mini_glyph(c)
    for yy, row in enumerate(g):
        for i, ch in enumerate(row):
            if ch == '#':
                for dy, dx in ((0, 1), (1, 0), (1, 1)):
                    if out[y + yy + dy, x + i + dx] == 0:
                        out[y + yy + dy, x + i + dx] = 2
    for yy, row in enumerate(g):
        for i, ch in enumerate(row):
            if ch == '#':
                out[y + yy, x + i] = 8


def mini_cells(px, x0, y0, w, h):
    """The HEX mini-font area redrawn per mini_map(); MINI_KEEP cells keep the original art."""
    out = px[y0:y0 + h, x0:x0 + w].astype(int).copy()
    for k in MINI_FREE:
        out[k // 16 * 8:k // 16 * 8 + 8, k % 16 * 8:k % 16 * 8 + 8] = 0
    for ch, k in mini_map().items():
        if k not in MINI_KEEP:
            mini_put(out, ch, k % 16 * 8, k // 16 * 8)
    return out


def mini_strips(strips, w):
    """One row of unit-type strips: [(text, x, width)] each drawn left-aligned (6 px a letter) in its own width."""
    out = np.zeros((8, w), int)
    for s, x, sw in strips:
        assert len(s) * 6 - 1 <= sw, '%s: %d px, room %d' % (s, len(s) * 6 - 1, sw)
        for i, c in enumerate(s):
            if c != ' ':
                mini_put(out, c, x + i * 6, 0)
    return out


def erase_lettering(rgb, rect, white_min, dark_max):
    """Fill white glyphs and their dark outline inside rect by diffusing the art around them in. The mask is tight
    (pure white + adjacent dark) and the whole image is context: typeset.inpaint's white_min mask took the light sky
    too and wrapped at the crop edge, leaving blocky streaks (visual QA, title/sheet)."""
    def grow(m):
        g = m.copy()
        g[1:] |= m[:-1]
        g[:-1] |= m[1:]
        g[:, 1:] |= m[:, :-1]
        g[:, :-1] |= m[:, 1:]
        return g
    x0, y0, w, h = rect
    a = rgb.astype(float)
    reg = a[y0:y0 + h, x0:x0 + w]
    white = reg.min(axis=2) >= white_min
    mask = white | (grow(white) & (reg.max(axis=2) <= dark_max))
    mask |= grow(mask) & ~(reg.min(axis=2) > 120)  # the outline's anti-aliased corners
    known = np.ones(a.shape[:2], bool)
    known[y0:y0 + h, x0:x0 + w] = ~mask
    while not known.all():
        acc, ws = np.zeros(a.shape), np.zeros(a.shape[:2])
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            acc += np.roll(a * known[..., None], d, (0, 1))
            ws += np.roll(known, d, (0, 1))
        fill = ~known & (ws > 0)
        a[fill] = acc[fill] / ws[fill][:, None]
        known |= fill
    return a[y0:y0 + h, x0:x0 + w].round().astype(int)


def make_rgb(job, tim, px):
    """16bpp art: the old lettering is erased (erase_lettering), then the English drawn in 15-bit colours."""
    rgb = np.stack([(px & 31) << 3, (px >> 5 & 31) << 3, (px >> 10 & 31) << 3], -1)
    a = erase_lettering(rgb, job['rect'], job['white_min'], job['dark_max'])
    w = job['rect'][2]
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


def ttf_patch(job, tim, px, patch):
    from PIL import ImageDraw, ImageFont
    font = ImageFont.truetype(job['ttf'][0], job['ttf'][1])
    h, w = patch.shape
    pal = np.array(gfx.palette(tim), float).reshape(-1, 3)
    ink = pal[job['ink']]
    for s, dx, dy in job['lines']:
        tw = int(font.getlength(s))
        assert tw <= w, '%s: "%s" is %d px, room %d' % (job['name'], s, tw, w)
        mask = Image.new('L', (w, h))
        ImageDraw.Draw(mask).text(((w - tw) // 2 if dx is None else dx, dy), s, 255, font)
        a = np.array(mask, float)[..., None] / 255
        want = pal[patch] * (1 - a) + ink * a
        near = ((want[:, :, None, :] - pal[None, None]) ** 2).sum(-1).argmin(-1)
        patch = np.where(a[..., 0] > 0.08, near, patch)
    img = Image.frombytes('P', (w, h), patch.astype('u1').tobytes())
    img.putpalette(gfx.palette(tim))
    img.save(os.path.join(ROOT, 'gfx', job['name'] + '.png'))
    return tim, px, patch


def make(job):
    data = open(os.path.join(gfx.PRISTINE, job['src'][0]), 'rb').read()
    tim = gfx.pac_get(data, job['src'][1])
    px = gfx.get_px(tim)
    if job.get('rgb'):
        return make_rgb(job, tim, px)
    x0, y0, w, h = job['rect']
    if job.get('cells'):
        patch = mini_cells(px, x0, y0, w, h)
    elif job.get('strips'):
        patch = mini_strips(job['strips'], w)
    elif job.get('paper_dy'):  # textured paper: copy a plain band of the same image
        patch = px[y0 + job['paper_dy']:y0 + job['paper_dy'] + h, x0:x0 + w].astype(int)
    else:
        patch = np.full((h, w), job['paper'], int)
    if job.get('ttf'):  # anti-aliased TTF lettering blended over the paper, each pixel snapped to the TIM's palette
        return ttf_patch(job, tim, px, patch)
    for s, dx, dy in job.get('lines', []):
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
        assert job.get('places') or where[tim], job['name'] + ': source TIM not found'
        for rel, path in job.get('places') or sorted(where[tim]):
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
