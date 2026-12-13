"""Dragon Knight 4 (PS1) text codec: the u16 token stream <-> repo text format.

A script is a u16 stream.  Tokens below 0x600 are glyph codes (see docs/re/text.md); 0x0001 is a
line break, 0x0002 waits for a button, 0x0000 ends the script.  Everything above is a script command
and stays opaque here: it is written as [XXXX] so that decode/encode round-trips byte for byte.

Codes with no entry in tbl/codes.tsv are written as [XXXX] too, which is why an incomplete table is
safe: the text still round-trips and the missing glyphs are visible as escapes, never as guesses.
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CODES = os.path.join(ROOT, 'tbl', 'codes.tsv')

END = 0x0000
LINE = 0x0001
WAIT = 0x0002

SPECIAL = {LINE: '\n', WAIT: '{p}'}
SPECIAL_REV = {v: k for k, v in SPECIAL.items()}

ESC_RE = re.compile(r'\[([0-9A-Fa-f]{4})\]')


def load_codes(path=CODES):
    """{code: char}. Raises on a duplicate character so the inverse stays unambiguous."""
    m, rev = {}, {}
    if not os.path.exists(path):
        return m
    with open(path, encoding='utf-8') as f:
        for ln in f:
            ln = ln.rstrip('\n')
            if not ln or ln.startswith('#'):
                continue
            parts = ln.split('\t')
            code = int(parts[0], 16)
            ch = parts[1]
            if ch in rev:
                raise ValueError('character %r used for %03x and %03x (tbl/codes.tsv)' % (ch, rev[ch], code))
            m[code] = ch
            rev[ch] = code
    return m


def decode(tokens, codes):
    """[u16] -> str.  Every token maps to exactly one thing, so encode() inverts this."""
    out = []
    for t in tokens:
        if t in SPECIAL:
            out.append(SPECIAL[t])
        elif t in codes:
            out.append(codes[t])
        else:
            out.append('[%04X]' % t)
    return ''.join(out)


def encode(text, codes):
    """str -> [u16].  Inverse of decode()."""
    rev = {v: k for k, v in codes.items()}
    toks = []
    i = 0
    while i < len(text):
        if text[i] == '[':
            m = ESC_RE.match(text, i)
            if m:
                toks.append(int(m.group(1), 16))
                i = m.end()
                continue
        for seq, tok in (('{p}', WAIT), ('\n', LINE)):
            if text.startswith(seq, i):
                toks.append(tok)
                i += len(seq)
                break
        else:
            ch = text[i]
            if ch in SPECIAL_REV:
                toks.append(SPECIAL_REV[ch])
            elif ch in rev:
                toks.append(rev[ch])
            else:
                raise ValueError('no code for character %r at %d' % (ch, i))
            i += 1
    return toks
