"""English text -> glyph tokens for the VWF font (tools/enfont.py), and pixel widths.

    python -X utf8 tools/entext.py --hex "Line one\\nLine two"   -> token hex for tools/debug/view.lua VIEW=hex:..
    python -X utf8 tools/entext.py --width "some line"            -> px
\\n = line break (0x0001), {p} = wait (0x0002).
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import enfont  # noqa: E402

TORTURE = ''.join(c for c in map(chr, range(0x21, 0x7f)) if c in enfont.CHARS)


def tokens(text):
    out, i = [], 0
    while i < len(text):
        if text.startswith('{p}', i):
            out.append(2)
            i += 3
        elif text[i] == '\n':
            out.append(1)
            i += 1
        else:
            out.append(enfont.CHARS[text[i]])
            i += 1
    return out


def width(line):
    return sum(enfont.advance(c) for c in line)


if __name__ == '__main__':
    mode, text = sys.argv[1], sys.argv[2].replace('\\n', '\n')
    if mode == '--hex':
        t = tokens(text)
        print(struct.pack('<%dH' % len(t), *t).hex())
    else:
        print(width(text))
