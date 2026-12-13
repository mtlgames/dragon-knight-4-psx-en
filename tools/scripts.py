"""Find every script block on the disc and read its scripts.

A script block (docs/re/text.md) is a u16 table of **word** offsets followed by that many u16
streams.  table[0] is both the count and script 0's offset, so the streams start at byte 2*count:
that one detail is what makes the header self-describing, and it is checked for every block.

    python -X utf8 tools/scripts.py list           # every block, with script and glyph counts
    python -X utf8 tools/scripts.py extract DIR    # write DIR/<id>.txt + DIR/index.tsv
"""
import argparse
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import dk4tbl  # noqa: E402
import pac  # noqa: E402

FILES = os.environ.get('DK4_SOURCE', os.path.join(ROOT, 'work', 'extract', 'files'))
SKIP_EXT = ('.XA', '.STR')

GLYPH_LO = 0x10
GLYPH_HI = 0x600
CMD_LO = 0xA000
CMD_HI = 0xC000


def read_header(data):
    """[(start, end)] byte ranges of the scripts, or None if data is not a script block."""
    if len(data) < 8:
        return None
    n = struct.unpack_from('<H', data, 0)[0]
    if not (2 <= n <= 4000) or 2 * n >= len(data):
        return None
    offs = list(struct.unpack_from('<%dH' % n, data, 0))
    if offs[0] != n:
        return None
    if any(b < a for a, b in zip(offs, offs[1:])):
        return None
    if offs[-1] * 2 >= len(data):
        return None
    out = []
    for i in range(n):
        s = offs[i] * 2
        e = offs[i + 1] * 2 if i + 1 < n else len(data)
        if e - s < 2 or (e - s) % 2:
            return None
        toks = struct.unpack('<%dH' % ((e - s) // 2), data[s:e])
        if toks[-1] != dk4tbl.END:
            return None
        for t in toks:
            if t < GLYPH_HI:
                continue
            if CMD_LO <= t < CMD_HI or t == 0x602:  # 0x602: once, in MWSET.PAC#2's debug town selector
                continue
            return None
        out.append((s, e))
    return out


def tokens(data, start, end):
    return list(struct.unpack('<%dH' % ((end - start) // 2), data[start:end]))


def blocks():
    """[(id, data, [(start, end)])] for every script block under the extracted tree."""
    out = []
    for dirpath, _, names in os.walk(FILES):
        for nm in sorted(names):
            if nm.endswith(SKIP_EXT):
                continue
            path = os.path.join(dirpath, nm)
            rel = os.path.relpath(path, FILES).replace('\\', '/')
            data = open(path, 'rb').read()
            ents = pac.entries(data) or []
            if not ents:
                regs = read_header(data)
                if regs:
                    out.append((rel, data, regs))
                continue
            for i, (kind, off, size) in enumerate(ents):
                body = data[off:off + size]
                if kind == 0x1001:
                    try:
                        body = pac.lzss_decode(body)[0]
                    except Exception:
                        continue
                regs = read_header(body)
                if regs:
                    out.append(('%s#%d' % (rel, i), body, regs))
    return out


def cmd_list(_a):
    total_s = total_g = 0
    for bid, data, regs in blocks():
        glyphs = sum(1 for s, e in regs for t in tokens(data, s, e) if GLYPH_LO <= t < GLYPH_HI)
        print('%-40s %3d scripts %7d bytes %6d glyphs' % (bid, len(regs), len(data), glyphs))
        total_s += len(regs)
        total_g += glyphs
    print('--- %d blocks, %d scripts, %d glyph tokens' % (len(blocks()), total_s, total_g))


def cmd_extract(a):
    codes = dk4tbl.load_codes()
    os.makedirs(a.dir, exist_ok=True)
    index = ['# id\tscript\tbyte_start\tbyte_end\tglyphs\tescapes\n']
    for bid, data, regs in blocks():
        lines = ['# %s: %d scripts, header table %d words\n' % (bid, len(regs), len(regs))]
        for i, (s, e) in enumerate(regs):
            toks = tokens(data, s, e)
            text = dk4tbl.decode(toks, codes)
            esc = text.count('[')
            glyphs = sum(1 for t in toks if GLYPH_LO <= t < GLYPH_HI)
            lines.append('=== %s:%d (%d glyphs, %d escapes, bytes %d..%d)\n' % (bid, i, glyphs, esc, s, e))
            lines.append(text.rstrip('\n') + '\n')
            index.append('%s\t%d\t%d\t%d\t%d\t%d\n' % (bid, i, s, e, glyphs, esc))
        name = bid.replace('/', '_').replace('#', '_') + '.txt'
        with open(os.path.join(a.dir, name), 'w', encoding='utf-8', newline='\n') as f:
            f.writelines(lines)
    with open(os.path.join(a.dir, 'index.tsv'), 'w', encoding='utf-8', newline='\n') as f:
        f.writelines(index)
    print('extracted %d lines of index into %s' % (len(index) - 1, a.dir))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    sub.add_parser('list').set_defaults(fn=cmd_list)
    p = sub.add_parser('extract')
    p.add_argument('dir', nargs='?', default=os.path.join(ROOT, 'script'))
    p.set_defaults(fn=cmd_extract)
    a = ap.parse_args()
    a.fn(a)


if __name__ == '__main__':
    main()
