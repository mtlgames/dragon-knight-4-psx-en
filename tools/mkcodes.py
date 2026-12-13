"""Build tbl/codes.tsv from the font layout (kana/symbols by rule) + kanji read by eye.

    python -X utf8 tools/mkcodes.py [--out tbl/codes.tsv]

Kanji: tbl/kanji_read.txt holds the characters read off tools/glyphsheet.py --min 200 --per 128 sheets,
in the code order of tbl/kanji_order.tsv (frequency order). 658 of them were confirmed against the SNES
script by skeleton-matched lines (5 misreads fixed); the rest are single reads.
"""
import argparse
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TBL = os.path.join(ROOT, 'tbl')

SMALL = {  # 0x28.. 12 px cells, page 832 text font
    0x28: '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz',
}
SYMS = {0x66: '、', 0x67: '。', 0x69: '．', 0x6a: '・', 0x6b: '：', 0x6c: '？', 0x6d: '！', 0x6e: '‼',
        0x6f: '⁉', 0x70: '々', 0x71: '―', 0x72: '／', 0x73: '～', 0x74: '…', 0x75: '“', 0x76: '”', 0x77: '（',
        0x78: '）', 0x79: '［', 0x7a: '］', 0x7b: '「', 0x7c: '」', 0x7d: '『', 0x7e: '』', 0x83: 'ー',
        0x84: 'ヶ', 0x88: '▼'}
# Kanji only the menu table (MWSET.PAC#2, special-attack names) uses, read by eye 2026-12-14.
EXTRA = dict(zip([0x55e, 0x562, 0x564, 0x566, 0x568, 0x569, 0x56d, 0x570, 0x572, 0x574, 0x576, 0x577, 0x578, 0x57c],
                 '侶塵鋼覇猛虎龍霞晃嵐簾昇桜狼'))
SMALLKANA =(0x89, 'ぁぃぅぇぉっゃゅょァィゥェォッャュョ')
HIRA = 'あいうえおかがきぎくぐけげこごさざしじすずせぜそぞただちぢつづてでとどなにぬねのはばぱひびぴふぶぷへべぺほぼぽまみむめもやゆよらりるれろわをん'
KATA = 'アイウエオカガキギクグケゲコゴサザシジスズセゼソゾタダチヂツヅテデトドナニヌネノハバパヒビピフブプヘベペホボポマミムメモヤユヨラリルレロワヲンヴ'


def table():
    m = {}
    for base, s in SMALL.items():
        for i, ch in enumerate(s):
            m[base + i] = ch
    m.update(SYMS)
    for i, ch in enumerate(SMALLKANA[1]):
        m[SMALLKANA[0] + i] = ch
    for i, ch in enumerate(HIRA + KATA):
        m[0xa0 + i] = ch
    order = [int(l.split('\t')[0], 16) for l in open(os.path.join(TBL, 'kanji_order.tsv'))]
    chars = []
    for ln in open(os.path.join(TBL, 'kanji_read.txt'), encoding='utf-8'):
        ln = ln.rstrip('\n')
        if ln.startswith('#') or not ln:
            continue
        chars.extend(ln)
    for code, ch in zip(order, chars):
        if ch != '?':
            m[code] = ch
    m.update(EXTRA)
    return m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=os.path.join(ROOT, 'tbl', 'codes.tsv'))
    a = ap.parse_args()
    m = table()
    seen = {}
    for c, ch in sorted(m.items()):
        if ch in seen:
            raise SystemExit('duplicate %r: %03x %03x' % (ch, seen[ch], c))
        seen[ch] = c
    with open(a.out, 'w', encoding='utf-8', newline='\n') as f:
        f.write('# Dragon Knight 4 (PS1) glyph code -> character.\n'
                '# Built by tools/mkcodes.py: kana and symbols from the font layout, kanji read by eye\n'
                '# from glyph sheets (tbl/kanji_read.txt). See docs/re/text.md.\n')
        for c, ch in sorted(m.items()):
            if ch not in seen or seen[ch] == c:
                f.write('%03x\t%s\tread\n' % (c, ch))
    print(len(m), 'codes')


if __name__ == '__main__':
    main()
