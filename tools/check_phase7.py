"""Phase 7 (insert, fit, check) done-when, one command (docs/status.json, also run by tools/check.py):

  1. batches.py lint (text, control codes, every page fits its box: limits from docs/boxes.tsv);
  2. check_boxes.py (every text group has a measured box row and shot);
  3. gfx.py check (redrawn graphics load and paste);
  4. build a fresh English image in work/check7 and read every file back from its ISO:
       - script / font / graphics files: every decoded PAC leaf equals the pristine leaf or the expected one;
         TIMs change only inside their paste rects / English font cells; every gfx/index.tsv row is there;
       - rebuilt script blocks: offset table and END words valid, engine commands kept, every glyph token English;
       - HEX.BIN, OPENING.BIN, ENDING.BIN, the EXE (with its file table pointing at the new ISO entries):
         romdiff.py against the expected (offset, original, new) writes, nothing else;
       - every other file: raw sectors identical to the dump.

    python -X utf8 tools/check_phase7.py
"""
import hashlib
import os
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

import build  # noqa: E402
import compact
import attacks
import cardscan
import dk4tbl  # noqa: E402
import enfont  # noqa: E402
import filetable  # noqa: E402
import fmv  # noqa: E402
import fontps1  # noqa: E402
import gfx  # noqa: E402
import gfx_make  # noqa: E402
import insert  # noqa: E402
import isols  # noqa: E402
import pac  # noqa: E402
import pages  # noqa: E402
import scripts  # noqa: E402
from skill import SKILL  # noqa: E402

WORK = Path(ROOT) / 'work' / 'check7'
ROMDIFF = os.path.join(SKILL, 'scripts', 'romdiff.py')
MOVIE = 'DATA/ETC/LOGO.STR'


def run(*cmd):
    return subprocess.run([sys.executable, '-X', 'utf8', *cmd], cwd=ROOT).returncode == 0


def pristine(rel):
    with open(os.path.join(insert.PRISTINE, rel), 'rb') as f:
        return f.read()


def build_image():
    insert.apply(str(WORK / 'files'), marker=False)
    image = WORK / 'dk4.bin'
    build.repack(WORK / 'layout.xml', image, WORK / 'dk4.cue')
    return str(image)


# ---- expected direct writes (not PAC files) -----------------------------------------------------------

def overlay_writes():
    """{rel: [(offset, original bytes, new bytes)]} for HEX.BIN / OPENING.BIN / ENDING.BIN."""
    out = {}
    for rel, sites in insert.SPACE_SITES.items():
        data = pristine(rel)
        for off in sites:
            word = struct.unpack_from('<I', data, off)[0]
            out.setdefault(rel, []).append((off, data[off:off + 4],
                                            struct.pack('<I', word & 0xffff0000 | enfont.SPACE_W)))
    rel = 'DATA/HEXBIN/HEX.BIN'
    data = pristine(rel)
    mini = [(off, struct.pack('<%dI' % len(words), *words)) for off, _, words in insert.MINIFONT_PATCH]
    mini.append((insert.MINIFONT_TABLE, bytes(gfx_make.mini_table())))
    out[rel] += [(off, data[off:off + len(new)], new) for off, new in mini]
    out['DATA/MACBIN2/ENDING.BIN'].append((0x5568, bytes.fromhex('4010020021104600'),
                                         struct.pack('<II', 0x08004ba4, 0x03e0d821)))
    off, old, new = insert.POE_PATCH
    out[insert.POE] = [(off, struct.pack('<I', old), struct.pack('<I', new))]
    return out


def exe_writes(disc_o, disc_n):
    """armips on a pristine copy, then the file table entry of every file whose lba or size the new ISO changed."""
    orig = pristine(insert.EXE)
    spans = [(i, i + 4) for i in (0x2724, 0x2a54, 0x3da4, 0x3fdc)]
    for lo, hi in spans:
        assert orig[lo:hi] == bytes.fromhex('08004224'), hex(lo)
    start, end = 0x44d8, 0x468c
    assert hashlib.sha256(orig[start:end]).hexdigest() == 'dd0c8d1a37eb528c4b4b5158348f30b794b60c9c43c3572fea965ca6d4eb8ffa'
    spans.append((start, end))
    assert hashlib.sha256(orig[0x35fc:0x3750]).hexdigest() == '8e5d2ef53fa30c023b9e9fb7f5883f6e2d55af9530d7b6bb96e04974c5efafa3'
    assert orig[0x2634:0x263c] == bytes.fromhex('4010020021804400')
    assert orig[0x9bb8:0x9bc0] == bytes.fromhex('4010020021104300')
    spans.extend([(0x2634, 0x263c), (0x9bb8, 0x9bc0)])
    spans.extend((lo, lo + 0x44) for lo in range(0x35fc, 0x3750, 0x44))
    assert hashlib.sha256(orig[0x9c9b0:0x9cc3c]).hexdigest() == '881fadfd1df90a0d4c3b557a616b8ba9f4ec6dbae9a2817065f246483214e181'
    spans.append((0x9c9b0, 0x9cc3c))
    for addr, inst in [(0xae58c, 0x21100), (0xae5a0, 0x318c0), (0xae5cc, 0x31100),
                       (0xae5d4, 0x718c0), (0xae5f8, 0x31900), (0xae614, 0x210c0)]:
        lo = addr - 0xf800
        assert struct.unpack_from('<I', orig, lo)[0] == inst
        spans.append((lo, lo + 4))
    # asm/sysmenu.asm: four item x words and the End Turn block (insert.centre_patch checks the original words)
    spans += [(a - 0x8000f800, a - 0x8000f7fc) for a in (0x8001d104, 0x8001d138, 0x8001d168, 0x8001d198)]
    spans.append((0x8001d1c8 - 0x8000f800, 0x8001d1e4 - 0x8000f800))
    for i in range(0x800, len(orig), 4):
        if start <= i < end or 0x35fc <= i < 0x3750 or 0x9c9b0 <= i < 0x9cc3c:
            continue
        w, = struct.unpack_from('<I', orig, i)
        op = w >> 26
        if op in (2, 3):
            target = ((w & 0x3ffffff) << 2) - 0xf800
        elif op in (1, 4, 5, 6, 7):
            target = i + 4 + 4 * ((w & 65535) - 65536 * bool(w & 32768))
        else:
            continue
        assert not any(lo < target < hi for lo, hi in spans), f'branch {i:x} into overwritten code at {target:x}'
    p = WORK / 'probe'
    def assemble(fill):
        p.write_bytes(bytes([fill]) * len(orig))
        insert.armips(str(p))
        assert p.stat().st_size == len(orig)
        return p.read_bytes()
    new, ff = assemble(0), assemble(255)
    mask = {i for lo, hi in spans for i in range(lo, hi)}
    assert {i for i in range(len(orig)) if new[i] == ff[i]} == mask, 'unexpected armips write spans'
    writes = [(lo, orig[lo:hi], new[lo:hi]) for lo, hi in spans]
    p.write_bytes(orig)
    insert.centre_patch(str(p))  # YES/NO line x words, written outside armips
    q = p.read_bytes()
    for addr in insert.QUESTION_SITES:
        lo = addr - 0x8000f800
        assert q[lo:lo + 4] != orig[lo:lo + 4]
        writes.append((lo, orig[lo:lo + 4], q[lo:lo + 4]))
    for j, title in enumerate(insert.card_titles()):
        i = insert.CARD + 64 * j
        writes.append((i, orig[i:i + 64], title))
    for rel, old in disc_o.items():
        if disc_n[rel] == old:
            continue
        hits = [i for i in range(filetable.TABLE, filetable.END, 8) if struct.unpack_from('<II', orig, i) == old]
        assert hits, rel + ': changed on the disc but has no EXE file table entry'
        writes += [(i, orig[i:i + 8], struct.pack('<II', *disc_n[rel])) for i in hits]
    ordered = sorted(writes)
    for (off, old, _), (following, _, _) in zip(ordered, ordered[1:]):
        assert off + len(old) <= following, f'overlapping EXE writes at {following:x}'
    return ordered


def romdiff(rel, orig, new, writes):
    with tempfile.TemporaryDirectory() as tmp:
        a, b, w = (os.path.join(tmp, n) for n in ('orig', 'new', 'writes'))
        open(a, 'wb').write(orig)
        open(b, 'wb').write(new)
        open(w, 'w').write(''.join('%x %s %s %s\n' % (off, o.hex(), n.hex(), rel) for off, o, n in writes))
        r = subprocess.run([sys.executable, '-X', 'utf8', ROMDIFF, a, b, '--writes', w],
                           capture_output=True, text=True)
    assert len(orig) == len(new), rel + ': size changed'
    return [] if r.returncode == 0 else ['%s: %s' % (rel, (r.stdout + r.stderr)[-400:])]


# ---- expected PAC leaves ------------------------------------------------------------------------------

def check_block(bid, old, new):
    """A rebuilt script block as the engine reads it: offsets, ENDs, engine commands, glyphs."""
    a, b = scripts.read_header(old), scripts.read_header(new)
    assert b is not None and len(a) == len(b), bid + ': bad script header table'
    for i, ((s, e), (s2, e2)) in enumerate(zip(a, b)):
        was, now = scripts.tokens(old, s, e), scripts.tokens(new, s2, e2)
        sid = '%s:%d' % (bid, i)
        if insert.group_of(bid, i) == 'battle':
            used = 0
            for token in now:
                if token == dk4tbl.WAIT:
                    used = 0
                used += insert.is_glyph(token)
                assert used <= 90, sid + ': battle sprite overflow'
        assert [t for t in was if t >= scripts.GLYPH_HI] == [t for t in now if t >= scripts.GLYPH_HI], \
            sid + ': engine commands changed'
        assert now.count(dk4tbl.WAIT) >= was.count(dk4tbl.WAIT), sid + ': lost a wait'
        stray = {t for t in now if insert.is_glyph(t)} - insert.ENGLISH_GLYPHS
        assert not stray, '%s: non-English glyphs %s' % (sid, [hex(t) for t in stray])
    return len(a)


def font_leaf(tim):
    old = fontps1._tim_px(tim)
    px = old.copy()
    enfont.draw(px)
    cells = np.zeros(px.shape, bool)
    for code in enfont.CHARS.values():
        if code != enfont.SPACE:
            u, v = enfont.cell(code)
            cells[v:v + 16, u:u + 12] = True
    assert not ((px != old) & ~cells).any(), 'font: pixels changed outside the English cells'
    assert (px != old).any(), 'font: no English glyph drawn'
    return insert.tim_replace_px(tim, px)


def gfx_leaf(tim, rows):
    new, rects = tim, np.zeros(gfx.get_px(tim).shape, bool)
    for png, rel, path, x, y in rows:
        img = Image.open(os.path.join(ROOT, 'gfx', png))
        pasted = gfx.paste(new, img, x, y)
        assert pasted != new, '%s %s %s: pasting %s changes nothing' % (rel, path, (x, y), png)
        new = pasted
        rects[y:y + img.height, x:x + img.width] = True
    was, now = gfx.get_px(tim), gfx.get_px(new)
    assert not ((was != now) & ~rects).any(), '%s %s: pixels changed outside the paste rects' % rows[0][1:3]
    assert gfx.set_px(new, was) == tim, '%s %s: TIM header or CLUT changed' % rows[0][1:3]
    return new


def leaves(data):
    return {path: (kind, body) for path, kind, body in pac.walk(data)}


def expected_files():
    """{rel: {leaf path or '' (whole file): body}} of every leaf the build must change, plus counts."""
    tl, names = insert.load_english()
    codes = dk4tbl.load_codes()
    stats = {'english': 0}
    exp, count = {}, {'blocks': 0, 'scripts': 0, 'gfx': 0}
    blocks = scripts.blocks()
    for bid, data, regs in blocks:
        rel, _, entry = bid.partition('#')
        new = insert.english_block(data, regs, bid, tl, names, codes, stats)
        new = compact.pack(bid, new)
        count['scripts'] += check_block(bid, data, compact.unpack(bid, new))
        count['blocks'] += 1
        exp.setdefault(rel, {})['.%02d' % int(entry) if entry else ''] = new
    jp_pages = sum(bool(pages.JP.search(pages.parts(pg)[2])) for _, data, regs in blocks
                   for s, e in regs for pg in dk4tbl.decode(scripts.tokens(data, s, e), codes).split('{p}'))
    assert stats['english'] == jp_pages > 0, 'translated %d of %d Japanese pages' % (stats['english'], jp_pages)
    count['pages'] = jp_pages
    old = leaves(pristine(insert.MWSET))
    exp.setdefault(insert.MWSET, {})['.00.00'] = font_leaf(old['.00.00'][1])
    by_leaf = {}
    for row in gfx.rows():
        by_leaf.setdefault((row[1], row[2]), []).append(row)
    for (rel, path), rows in by_leaf.items():
        if path.startswith('@'):  # BTLEND*.DAT page chunk: the whole file, its chunk decoding to the pasted TIM
            old = exp.get(rel, {}).get('') or pristine(rel)
            tim = gfx_leaf(gfx.pac_get(old, path), rows)
            new = gfx.pac_edit(old, path, lambda _: tim)
            assert gfx.pac_get(new, path) == tim and len(new) == len(old), (rel, path)
            exp.setdefault(rel, {})[''] = new
            count['gfx'] += len(rows)
            continue
        key = ''.join('.%02d' % int(n) for n in path.strip('.').split('.'))
        tim = exp.get(rel, {}).get(key) or leaves(pristine(rel))[key][1]
        exp.setdefault(rel, {})[key] = gfx_leaf(tim, rows)
        count['gfx'] += len(rows)
    assert count['gfx'] == len(gfx.rows()) > 0
    for rel, patched, rows in attacks.files(insert.PRISTINE, tl):
        exp[rel] = {'': patched}
        base = pac.entries(patched)[-1][1] + 8
        for pc, jp, en in rows:
            pos = base + (struct.unpack_from('<H', patched, pc)[0] & 32767)
            name = patched[pos:].partition(b'\0')[0]
            assert name == bytes(enfont.CHARS[c] for c in en.replace(' ', '\u00a0')), (rel, jp)
            assert len(name) * 8 <= 312
    return exp, count


def check_leaves(rel, new, want):
    insert.check_load(rel, new)
    if '' in want:  # a whole-file script block
        return [] if new == want[''] else [rel + ': script block differs from the expected one']
    old, got = leaves(pristine(rel)), leaves(new)
    if list(old) != list(got):
        return [rel + ': PAC entry list changed']
    bad = []
    for path, (kind, body) in old.items():
        if kind == 0x1001:
            assert len(got[path][1]) <= len(body), (rel, path, 'LZSS exceeds original output buffer')
        if got[path] != (kind, want.get(path, body)):
            bad.append('%s %s: leaf differs from the expected one' % (rel, path))
    missing = set(want) - set(old)
    return bad + ['%s %s: no such leaf' % (rel, p) for p in sorted(missing)]


# ---- the image ----------------------------------------------------------------------------------------

def raw(f, lba, size):
    f.seek(lba * 2352 + 24)  # past sync + header (the header holds the sector's own address)
    return f.read(-(-size // 2048) * 2352 - 24)


def check_image(image):
    disc_o, disc_n = isols.files(insert.DISC), isols.files(image)
    assert set(disc_o) == set(disc_n), 'the new ISO has other files'
    want, count = expected_files()
    direct = overlay_writes()
    direct[insert.EXE] = exe_writes(disc_o, disc_n)
    assert not set(want) & set(direct)
    bad = []
    with open(insert.DISC, 'rb') as fo, open(image, 'rb') as fn:
        for rel, (lba, size) in sorted(disc_o.items()):
            lba_n, size_n = disc_n[rel]
            if rel in want:
                bad += check_leaves(rel, isols.read(image, lba_n, size_n), want[rel])
            elif rel in direct:
                bad += romdiff(rel, isols.read(insert.DISC, lba, size), isols.read(image, lba_n, size_n), direct[rel])
            elif rel == MOVIE:  # tools/fmv.py captions: same place, each sector's subheader + data as fmv built it
                fn.seek(lba_n * 2352)  # (mkpsxiso rewrites EDC/ECC, which jPSXdec leaves stale)
                disc = fn.read(-(-size // 2048) * 2352)
                built = (fmv.OUT / 'LOGO.STR').read_bytes()
                got = b''.join(disc[i + 16:i + 16 + 2056] for i in range(0, len(disc), 2352))
                built = b''.join(built[i:i + 2056] for i in range(0, len(built), 2336))
                if (lba, size) != (lba_n, size_n) or got != built:
                    bad.append(rel + ': differs from tools/fmv.py output')
            elif (lba, size) != (lba_n, size_n) or raw(fo, lba, size) != raw(fn, lba, size):
                bad.append(rel + ': changed, but the build has no reason to write it')
    for b in bad:
        print(b)
    cardscan.check(image)
    count['moved'] = sum(disc_o[r][0] != disc_n[r][0] for r in disc_o)
    print('image: %d problems; verified %d blocks (%d scripts, %d Japanese pages), %d graphics rows, %d direct-write '
          'files, %d relocated files' % (len(bad), count['blocks'], count['scripts'], count['pages'], count['gfx'],
                                         len(direct), count['moved']))
    return not bad


def main():
    build.prepare(WORK)
    ok = run('tools/batches.py', 'lint')
    ok = run('tools/check_boxes.py') and ok
    ok = run('tools/gfx.py', 'check') and ok
    if ok:
        try:
            ok = check_image(build_image())
        finally:
            shutil.rmtree(WORK, ignore_errors=True)
    print('phase 7:', 'ok' if ok else 'NOT done')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
