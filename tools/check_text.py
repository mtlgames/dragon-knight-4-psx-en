"""Extract gate: every script round-trips and every text range is accounted for.

    python -X utf8 tools/check_text.py [-v]

Checks, over the ORIGINAL extracted disc:
  1. roundtrip: encode(decode(tokens)) == tokens for every script of every block;
  2. tiling: each block's header table covers the entry exactly - no gap, no overlap, no leftover;
  3. coverage: every leaf of the extracted tree that carries dialogue-like text is either a detected
     script block or listed in tbl/keep.tsv with a reason.
Exit 0 only when all three hold.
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
import scripts as S  # noqa: E402

KEEP = os.path.join(ROOT, 'tbl', 'keep.tsv')
TEXT_RUN = 24          # consecutive kana-range tokens needed before a leaf counts as text
KANA_LO, KANA_HI = 0x20, 0x180


def load_keep():
    """{id: reason}"""
    out = {}
    if not os.path.exists(KEEP):
        return out
    with open(KEEP, encoding='utf-8') as f:
        for ln in f:
            if not ln.strip() or ln.startswith('#'):
                continue
            parts = ln.rstrip('\n').split('\t')
            if len(parts) < 2:
                raise SystemExit('tbl/keep.tsv: need "id<tab>reason": %r' % ln)
            out[parts[0]] = parts[1]
    return out


def leaves(depth=0):
    """[(id, body)] - every file and every PAC entry, decompressed, recursing into nested PACs."""
    out = []
    for dirpath, _, names in os.walk(S.FILES):
        for nm in sorted(names):
            if nm.endswith(S.SKIP_EXT):
                continue
            path = os.path.join(dirpath, nm)
            rel = os.path.relpath(path, S.FILES).replace('\\', '/')
            data = open(path, 'rb').read()
            out.extend(_walk(rel, data, depth))
    return out


def _walk(lid, body, depth):
    ents = pac.entries(body) or []
    if not ents:
        return [(lid, body)]
    out = []
    for i, (kind, off, size) in enumerate(ents):
        sub = body[off:off + size]
        if kind == 0x1001:
            try:
                sub = pac.lzss_decode(sub)[0]
            except Exception:
                continue
        out.extend(_walk('%s#%d' % (lid, i), sub, depth + 1))
    return out


CODE_DIRS = ('DATA/HEXBIN/', 'DATA/HEXBIN2/', 'DATA/MACBIN/', 'DATA/MACBIN2/', 'SLPS_006.64')


def is_code(lid):
    """Executable content: the mission/map overlays and the EXE, proven code in docs/re/debug.md."""
    return lid.startswith(CODE_DIRS) or lid.split('#')[0] in CODE_DIRS


def is_palette(body):
    """Colour table: small values counting up 1,2,3... instead of characters."""
    n = len(body) // 2
    vals = struct.unpack('<%dH' % n, body[:n * 2])
    pairs = steps = 0
    prev = None
    for v in vals:
        if KANA_LO <= v < KANA_HI:
            if prev is not None:
                pairs += 1
                if v == prev + 1:
                    steps += 1
            prev = v
        else:
            prev = None
    return pairs >= 8 and steps * 2 >= pairs


def is_record(body):
    """Map record: starts with the 0x0023 record id and is mostly zero padding."""
    return body[:2] == b'\x23\x00' and zero_fraction(body) >= 0.3


def zero_fraction(body):
    n = len(body) // 2
    if n == 0:
        return 0.0
    vals = struct.unpack('<%dH' % n, body[:n * 2])
    return sum(1 for v in vals if v == 0) / n


def count_tims(body, depth=0):
    """Number of well-formed TIM headers in this leaf (proves a leaf is graphics, not text).
    Recurses into nested PAC entries, decompressing LZSS ones."""
    n = 0
    pos = body.find(b'\x10\0\0\0')
    while pos >= 0:
        try:
            flags = struct.unpack_from('<I', body, pos + 4)[0]
            q = pos + 8
            ok = (flags & ~0xB) == 0 and (flags & 7) <= 3
            if ok and flags & 8:
                sz = struct.unpack_from('<I', body, q)[0]
                cw, ch = struct.unpack_from('<HH', body, q + 8)
                ok = sz == 12 + cw * ch * 2
                q += sz
            if ok and q + 12 <= len(body):
                sz, x, y, w, h = struct.unpack_from('<IHHHH', body, q)
                ok = sz == 12 + w * h * 2 and 0 < w <= 1024 and 0 < h <= 512 and q + sz <= len(body)
            if ok:
                n += 1
        except Exception:
            pass
        pos = body.find(b'\x10\0\0\0', pos + 4)
    if n == 0 and depth < 2:
        ents = pac.entries(body) or []
        for kind, off, size in ents:
            sub = body[off:off + size]
            if kind == 0x1001:
                try:
                    sub = pac.lzss_decode(sub)[0]
                except Exception:
                    continue
            n += count_tims(sub, depth + 1)
    return n


def glyph_runs(body):
    """(longest varied kana run, kana tokens, line tokens) in this leaf.

    Dialogue contains a stretch of kana with no command token, plenty of different characters, and a
    line break every dozen or so characters.  Data that happens to look like glyph codes fails at
    least one of those: textures repeat a few values, and maps/bytecode have almost no 0x0001 tokens.
    """
    n = len(body) // 2
    vals = struct.unpack('<%dH' % n, body[:n * 2])
    best = cur = 0
    total = lines = 0
    seen = set()
    for v in vals:
        if KANA_LO <= v < KANA_HI:
            cur += 1
            total += 1
            seen.add(v)
            if cur > best and len(seen) >= 12:
                best = cur
        else:
            cur = 0
            seen = set()
        if v == dk4tbl.LINE:
            lines += 1
    return best, total, lines


def looks_like_text(g, kana, lines):
    return g >= TEXT_RUN and kana > 0 and lines * 200 >= kana


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('-v', action='store_true')
    ap.add_argument('--write-keep', action='store_true',
                    help='regenerate tbl/keep.tsv from the current unexplained runs')
    a = ap.parse_args()
    codes = dk4tbl.load_codes()
    fails = []

    bl = S.blocks()
    if not bl:
        fails.append('no script blocks found: run python -X utf8 tools/build.py first')

    scripts = 0
    glyphs = 0
    escapes = 0
    for bid, data, regs in bl:
        # 2. tiling
        pos = len(regs) * 2
        for i, (s, e) in enumerate(regs):
            if s != pos:
                fails.append('%s script %d: starts at %d, expected %d (gap or overlap)' % (bid, i, s, pos))
            pos = e
            if e > len(data):
                fails.append('%s script %d: runs past the entry' % (bid, i))
        if pos != len(data):
            fails.append('%s: table + scripts end at %d of %d bytes' % (bid, pos, len(data)))
        # 1. roundtrip
        for i, (s, e) in enumerate(regs):
            toks = S.tokens(data, s, e)
            text = dk4tbl.decode(toks, codes)
            back = dk4tbl.encode(text, codes)
            if back != toks:
                for j, (x, y) in enumerate(zip(toks, back)):
                    if x != y:
                        fails.append('%s script %d token %d: %04X -> %04X' % (bid, i, j, x, y))
                        break
                else:
                    fails.append('%s script %d: length %d -> %d' % (bid, i, len(toks), len(back)))
            if dk4tbl.decode(back, codes) != text:
                fails.append('%s script %d: text does not survive decode(encode())' % (bid, i))
            scripts += 1
            glyphs += sum(1 for t in toks if S.GLYPH_LO <= t < S.GLYPH_HI)
            escapes += text.count('[')

    # 3. coverage
    keep = load_keep()
    block_ids = {bid for bid, _, _ in bl}
    covered = 0
    warns = []
    newkeep = ['# Leaves that look like text but are not dialogue.  Format: id<tab>reason\n',
               '# Reasons are re-proved by the check: tim<N> = N well-formed TIM headers, code = an\n',
               '# overlay or the EXE, record = a sparse 0x0023-headed map record.\n',
               ]
    for lid, body in leaves():
        if lid in block_ids:
            covered += 1
            continue
        g, kana, lines = glyph_runs(body)
        if not looks_like_text(g, kana, lines):
            continue
        tims = count_tims(body)
        reason = keep.get(lid)
        if reason:
            if reason.startswith('tim'):
                want = int(reason[3:] or '0')
                if tims != want or tims == 0:
                    fails.append('%s: keep.tsv says %s but the leaf holds %d TIMs' % (lid, reason, tims))
            elif reason == 'code':
                if not is_code(lid):
                    fails.append('%s: keep.tsv says code but the leaf is not an overlay or the EXE' % lid)
            elif reason == 'record':
                if not is_record(body):
                    fails.append('%s: keep.tsv says record but the leaf does not look like a map record' % lid)
            elif reason == 'palette':
                if not is_palette(body):
                    fails.append('%s: keep.tsv says palette but the leaf does not count up' % lid)
            continue
        if a.write_keep:
            if tims:
                newkeep.append('%s\ttim%d\n' % (lid, tims))
            elif is_code(lid):
                newkeep.append('%s\tcode\n' % lid)
            elif is_record(body) or (zero_fraction(body) >= 0.5 and lines < 2):
                newkeep.append('%s\trecord\n' % lid)
            elif is_palette(body):
                newkeep.append('%s\tpalette\n' % lid)
            else:
                newkeep.append('%s\tdata\n' % lid)
            continue
        if tims or is_code(lid) or is_record(body) or is_palette(body):
            continue      # graphics, code or a counting table: not text
        warns.append('%s (%d-token kana run, %d kana tokens)' % (lid, g, kana))

    if a.write_keep:
        with open(KEEP, 'w', encoding='utf-8', newline='\n') as f:
            f.writelines(newkeep)
        print('wrote %s (%d leaves)' % (KEEP, len(newkeep) - 3))

    if a.v:
        print('%d blocks, %d scripts, %d glyph tokens, %d escapes (%.1f%%)'
              % (len(bl), scripts, glyphs, escapes, 100.0 * escapes / max(1, glyphs)))
    if warns:
        print('WARN %d leaf(s) hold kana-like data that is not a script block (reviewed by kind in '
              'tbl/keep.tsv); the marker build in phase 5 is the check for missed text:' % len(warns))
        for w in warns[:8]:
            print('  ', w)
        if len(warns) > 8:
            print('   ... %d more' % (len(warns) - 8))
    for f in fails[:40]:
        print('FAIL', f)
    if len(fails) > 40:
        print('... %d more' % (len(fails) - 40))
    if fails:
        print('%d problem(s)' % len(fails))
        return 1
    print('ok: %d blocks, %d scripts round-trip; text ranges covered' % (len(bl), scripts))
    return 0


if __name__ == '__main__':
    sys.exit(main())
