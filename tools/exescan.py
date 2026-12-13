"""Find glyph-code strings (u16 tokens in tbl/codes.tsv) in the EXE and overlays: candidates for extraction.

    python -X utf8 tools/exescan.py [--min 4] > work/analyze/exestrings.tsv

Prints file, offset, length in tokens, decoded text (\\n = 0x0001, {p} = 0x0002, [XXXX] other tokens <0x20).
A run is consecutive u16 at even offsets that are glyphs (with at least one kana/kanji), 0x0001/0x0002 or 0x0008.
"""
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import dk4tbl  # noqa: E402

FILES = os.path.join(ROOT, 'work', 'extract', 'files')
TARGETS = ['SLPS_006.64'] + ['DATA/HEXBIN/' + f for f in os.listdir(os.path.join(FILES, 'DATA', 'HEXBIN'))]
JP = re.compile(r'[぀-ヿ㐀-鿿]')


def scan(data, codes, mn):
    n = len(data) // 2
    toks = struct.unpack('<%dH' % n, data[:n * 2])
    i = 0
    while i < n:
        j = i
        while j < n and (toks[j] in codes or toks[j] in (1, 2, 8)):
            j += 1
        if j - i >= mn:
            text = dk4tbl.decode(toks[i:j], codes)
            if len(JP.findall(text)) >= mn // 2 + 1:
                yield i * 2, j - i, text
        i = j + 1


def main():
    mn = int(sys.argv[sys.argv.index('--min') + 1]) if '--min' in sys.argv else 4
    codes = dk4tbl.load_codes()
    for rel in TARGETS:
        data = open(os.path.join(FILES, rel), 'rb').read()
        for off, ln, text in scan(data, codes, mn):
            print('%s\t%x\t%d\t%s' % (rel, off, ln, text.replace('\n', '\\n')))


if __name__ == '__main__':
    main()
