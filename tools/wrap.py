"""Word-wrap and paginate one English page for its box (docs/boxes.tsv).

    python -X utf8 tools/wrap.py "English text" [--box town]

A box shows 3 lines under the name line. Every line must fit 234 px (tools/entext.py width) and 39
tokens incl. spaces (the EXE line buffer, 0x50 bytes); a battle-box page draws at most 90 glyph sprites
(spaces are free). Text longer than one page continues on a new page (a wait, {p}), which the engine
shows in the same box. \\n in the English forces a line break; [XXXX] engine commands cost one token
and no width.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import entext  # noqa: E402

LINE_TOKENS = 39
LINES = 3
PAGE_GLYPHS = {'battle': 90}
CMD = re.compile(r'\[[0-9A-F]{4}\]')
PIECE = re.compile(r'\[[0-9A-F]{4}\]|.', re.S)
# Commands that move the pen (docs/re/text.md); [0009] is also the slot a runtime digit is drawn into.
ADVANCE = {'[0008]': 8, '[0009]': 12, '[000A]': 14}


def _limits():
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'docs', 'boxes.tsv')
    with open(path, encoding='utf-8') as f:
        rows = [ln.split('\t') for ln in f if ln.strip() and not ln.startswith('#')]
    return {r[0]: int(r[2]) for r in rows}


LINE_PX = _limits()  # box -> px


def tokens(s):
    return len(PIECE.findall(s))


def px(s):
    return entext.width(CMD.sub('', s)) + sum(ADVANCE.get(c, 0) for c in CMD.findall(s))


def glyphs(s):
    return sum(1 for c in CMD.sub('', s) if c != ' ')


def fits(line, box='town'):
    return px(line) <= LINE_PX[box] and tokens(line) <= LINE_TOKENS


def wrap_lines(en, box='town'):
    """[line]; a word longer than a line is an error (ValueError)."""
    out = []
    for para in en.replace('\\n', '\n').split('\n'):
        cur = ''
        for word in para.split(' '):
            if not word:
                continue
            cand = word if not cur else cur + ' ' + word
            if fits(cand, box):
                cur = cand
                continue
            if not cur or not fits(word, box):
                raise ValueError('word does not fit a line: %r' % word)
            out.append(cur)
            cur = word
        out.append(cur)
    return out


def paginate(en, box='town', header=''):
    """[[line, ..], ..] pages of at most LINES lines (and the box's glyph cap)."""
    if box.startswith('menu'):  # menu/UI strings (MWSET.PAC#2): the English keeps its own lines, no wrap, no new pages
        lines = en.replace('\\n', '\n').split('\n')
        for ln in lines:
            if not fits(ln, box):
                raise ValueError('%s line too long (%d px): %r' % (box, px(ln), ln))
        return [lines]
    cap = PAGE_GLYPHS.get(box)
    if header and not fits(header, box):
        raise ValueError('speaker too long: ' + header)
    used = glyphs(header)
    pages, cur = [], []
    for ln in wrap_lines(en, box):
        if cur and (len(cur) == LINES or (cap and used + glyphs(ln) > cap)):
            pages.append(cur)
            cur = []
            used = 0
        cur.append(ln)
        used += glyphs(ln)
    pages.append(cur)
    return pages


# A speaker change inside a page: engine commands then ［name］ (e.g. [A8FF][A820]［女の声］) open a fresh box.
SEG = re.compile(r'((?:\[[0-9A-F]{4}\])*［[^］\n]*］)')


def segments(en):
    """[(header or '', text)]: the page split at each mid-page speaker change."""
    parts = SEG.split(en)
    out = [('', parts[0])]
    for i in range(1, len(parts), 2):
        out.append((parts[i], parts[i + 1]))
    return out


def layout(en, box='town'):
    """The page as the engine gets it: lines joined by \\n, box pages by {p}, each speaker segment boxed alone.
    A {p} is always followed by \\n, as in every Japanese script: the engine swallows the token after the wait."""
    out = []
    for hdr, txt in segments(en):
        txt = txt.replace('\\n', '\n').strip(' \n').replace('\n', '\\n')
        body = '{p}\n'.join('\n'.join(p) for p in paginate(txt, box, hdr)) if txt else ''
        out.append(hdr + ('\n' + body if hdr and body else body))
    return '\n'.join(s for s in out if s)


def box_pages(en, box='town'):
    """Most box pages any one speaker segment takes (the lint's length measure)."""
    return max(len(paginate(t.replace('\\n', '\n').strip(' \n').replace('\n', '\\n'), box))
               for _, t in segments(en))


if __name__ == '__main__':
    box = sys.argv[sys.argv.index('--box') + 1] if '--box' in sys.argv else 'town'
    for i, pg in enumerate(paginate(sys.argv[1], box)):
        print('-- page %d' % (i + 1))
        for ln in pg:
            print('%-39s |%3d px %2d tok' % (ln, px(ln), tokens(ln)))
