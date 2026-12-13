"""Merge machine matches into tbl/codes.tsv, keeping only the confident ones.

    python -X utf8 tools/mkcodes.py [--floor 0.80]

tbl/auto.tsv is what tools/mktbl.py guesses for every cell; tbl/codes.tsv is what the codec uses.
Only cells above the floor are promoted, because a wrong character is worse than an escape the
translator can see.  docs/re/text.md lists what is still escaping.
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# Characters confirmed against the running game (docs/re/text.md) - never dropped by the floor.
VERIFIED = {
    0x74: '…',
    0x66: '、',
    0x67: '。',
    0x79: '［',
    0x7a: '］',
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--floor', type=float, default=0.80)
    a = ap.parse_args()
    auto = os.path.join(ROOT, 'tbl', 'auto.tsv')
    if not os.path.exists(auto):
        sys.exit('run python -X utf8 tools/mktbl.py first')
    best = {}
    for ln in open(auto, encoding='utf-8'):
        code, ch, score = ln.rstrip('\n').split('\t')
        c = int(code, 16)
        s = float(score)
        if c in best and best[c][1] >= s:
            continue
        best[c] = (ch, s)
    rows, seen = [], {}
    for code in sorted(best):
        ch, s = best[code]
        if code not in VERIFIED and s < a.floor:
            continue
        if ch in seen:
            continue            # first code wins so the table stays one-to-one
        seen[ch] = code
        note = 'verified' if code in VERIFIED else '%.2f' % s
        rows.append('%03x\t%s\t%s\n' % (code, ch, note))
    out = os.path.join(ROOT, 'tbl', 'codes.tsv')
    head = ['# Dragon Knight 4 (PS1) glyph code -> character.\n',
            '# Built by tools/mktbl.py (match against MS Gothic) then tools/mkcodes.py;\n',
            '# the third column is the match score, or "verified" for a code confirmed in game.\n',
            '# Codes missing here are escaped as [XXXX] by tools/dk4tbl.py.  See docs/re/text.md.\n']
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        f.writelines(head + rows)
    print('wrote %s (%d codes)' % (out, len(rows)))


if __name__ == '__main__':
    main()
