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
import dk4tbl  # noqa: E402
import enfont  # noqa: E402
import filetable  # noqa: E402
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


def run(*cmd):
    return subprocess.run([sys.executable, '-X', 'utf8', *cmd], cwd=ROOT).returncode == 0


def pristine(rel):
    with open(os.path.join(insert.PRISTINE, rel), 'rb') as f:
        return f.read()


def build_image():
    build.check_rom.check()
    build.extract(WORK)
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
    return out


def exe_writes(disc_o, disc_n):
    """armips on a pristine copy, then the file table entry of every file whose lba or size the new ISO changed."""
    orig = pristine(insert.EXE)
    with tempfile.TemporaryDirectory() as tmp:
        p = os.path.join(tmp, 'exe')
        open(p, 'wb').write(orig)
        insert.armips(p)
        new = open(p, 'rb').read()
    changed = {i for i in range(len(orig)) if orig[i] != new[i]}
    writes, i = [], 0
    for i in sorted(changed):
        if writes and writes[-1][1] == i:
            writes[-1][1] = i + 1
        else:
            writes.append([i, i + 1])
    writes = [(lo, orig[lo:hi], new[lo:hi]) for lo, hi in writes]
    for rel, old in disc_o.items():
        if disc_n[rel] == old:
            continue
        hits = [i for i in range(filetable.TABLE, filetable.END, 8) if struct.unpack_from('<II', orig, i) == old]
        assert hits, rel + ': changed on the disc but has no EXE file table entry'
        writes += [(i, orig[i:i + 8], struct.pack('<II', *disc_n[rel])) for i in hits]
    return writes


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
    for bid, data, regs in scripts.blocks():
        rel, _, entry = bid.partition('#')
        new = insert.english_block(data, regs, bid, tl, names, codes, stats)
        count['scripts'] += check_block(bid, data, new)
        count['blocks'] += 1
        exp.setdefault(rel, {})['.%02d' % int(entry) if entry else ''] = new
    jp_pages = sum(bool(pages.JP.search(pages.parts(pg)[2])) for _, data, regs in scripts.blocks()
                   for s, e in regs for pg in dk4tbl.decode(scripts.tokens(data, s, e), codes).split('{p}'))
    assert stats['english'] == jp_pages > 0, 'translated %d of %d Japanese pages' % (stats['english'], jp_pages)
    count['pages'] = jp_pages
    old = leaves(pristine(insert.MWSET))
    exp.setdefault(insert.MWSET, {})['.00.00'] = font_leaf(old['.00.00'][1])
    by_leaf = {}
    for row in gfx.rows():
        by_leaf.setdefault((row[1], row[2]), []).append(row)
    for (rel, path), rows in by_leaf.items():
        key = ''.join('.%02d' % int(n) for n in path.strip('.').split('.'))
        tim = exp.get(rel, {}).get(key) or leaves(pristine(rel))[key][1]
        exp.setdefault(rel, {})[key] = gfx_leaf(tim, rows)
        count['gfx'] += len(rows)
    assert count['gfx'] == len(gfx.rows()) > 0
    return exp, count


def check_leaves(rel, new, want):
    if '' in want:  # a whole-file script block
        return [] if new == want[''] else [rel + ': script block differs from the expected one']
    old, got = leaves(pristine(rel)), leaves(new)
    if list(old) != list(got):
        return [rel + ': PAC entry list changed']
    bad = []
    for path, (kind, body) in old.items():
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
            elif (lba, size) != (lba_n, size_n) or raw(fo, lba, size) != raw(fn, lba, size):
                bad.append(rel + ': changed, but the build has no reason to write it')
    for b in bad:
        print(b)
    count['moved'] = sum(disc_o[r][0] != disc_n[r][0] for r in disc_o)
    print('image: %d problems; verified %d blocks (%d scripts, %d Japanese pages), %d graphics rows, %d direct-write '
          'files, %d relocated files' % (len(bad), count['blocks'], count['scripts'], count['pages'], count['gfx'],
                                         len(direct), count['moved']))
    return not bad


def main():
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
