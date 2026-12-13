"""Phase 7 (insert, fit, check) done-when, one command (docs/status.json):

  1. batches.py lint (text, control codes, widths: every page fits its box);
  2. gfx.py check (redrawn graphics: patches load and paste);
  3. the last build (work/build/files, build/dk4_en.bin) is newer than every input, and differs from the
     original disc only where insert.py means to write (the romdiff rule, per file):
       - PAC files: only top-level entries that hold a script block, a gfx/index.tsv patch or the font;
       - HEX.BIN / OPENING.BIN / ENDING.BIN: only the space sites and the mini-font patch (romdiff.py);
       - the EXE: only bytes the asm writes (armips run on an all-00 and an all-FF copy) and the file table.

    python -X utf8 tools/check_phase7.py
"""
import glob
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import filetable  # noqa: E402
import gfx  # noqa: E402
import insert  # noqa: E402
import pac  # noqa: E402
import scripts  # noqa: E402
from skill import SKILL  # noqa: E402

TREE = os.path.join(ROOT, 'work', 'build', 'files')
IMAGE = os.path.join(ROOT, 'build', 'dk4_en.bin')
INPUTS = ['script/tl/*.tsv', 'gfx/*', 'tbl/*', 'tools/*.py', 'asm/*']


def run(*cmd):
    return subprocess.run([sys.executable, '-X', 'utf8', *cmd], cwd=ROOT).returncode == 0


def fresh():
    newest = max(os.path.getmtime(p) for g in INPUTS for p in glob.glob(os.path.join(ROOT, g)))
    if not os.path.exists(IMAGE) or os.path.getmtime(IMAGE) < newest:
        print('stale build: run python -X utf8 tools/build.py')
        return False
    return True


def exe_ranges():
    """Bytes armips writes: run it on an all-00 and an all-FF EXE; every byte either run changed."""
    size = os.path.getsize(os.path.join(insert.PRISTINE, insert.EXE))
    tmp = tempfile.mkdtemp()
    out = []
    try:
        imgs = []
        for fill in (b'\0', b'\xff'):
            p = os.path.join(tmp, 'exe_%d' % fill[0])
            open(p, 'wb').write(fill * size)
            insert.armips(p)
            imgs.append(open(p, 'rb').read())
        diff = [i for i in range(size) if imgs[0][i] != 0 or imgs[1][i] != 0xff]
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    for i in diff:
        if out and out[-1][1] == i:
            out[-1][1] = i + 1
        else:
            out.append([i, i + 1])
    return out + [[filetable.TABLE, filetable.END]]


def allowed_entries():
    """{rel: top-level PAC entries insert.py may change}."""
    ok = {}
    for bid, _, _ in scripts.blocks():
        rel, _, entry = bid.partition('#')
        ok.setdefault(rel, set()).add(entry)
    for row in gfx.rows():
        rel, path = row[1], row[2]
        ok.setdefault(rel, set()).add(str(int(path.split('.')[1])))
    ok.setdefault(insert.MWSET, set()).add('0')
    return ok


def check_tree():
    bad = []
    entries = allowed_entries()
    patched = {rel: [(o, o + 4) for o in sites] for rel, sites in insert.SPACE_SITES.items()}
    patched['DATA/HEXBIN/HEX.BIN'] += [(0x122c, 0x1230), (0x1240, 0x12ec)]
    romdiff = os.path.join(SKILL, 'scripts', 'romdiff.py')
    for root, _, fs in os.walk(insert.PRISTINE):
        for f in fs:
            orig_p = os.path.join(root, f)
            rel = os.path.relpath(orig_p, insert.PRISTINE).replace('\\', '/')
            new_p = os.path.join(TREE, rel)
            orig, new = open(orig_p, 'rb').read(), open(new_p, 'rb').read()
            if orig == new:
                continue
            if rel == insert.EXE or rel in patched:
                ranges = exe_ranges() if rel == insert.EXE else patched[rel]
                r = subprocess.run([sys.executable, '-X', 'utf8', romdiff, orig_p, new_p] +
                                   ['%x-%x' % (lo, hi - 1) for lo, hi in ranges], cwd=ROOT,
                                   capture_output=True, text=True)
                if r.returncode:
                    bad.append('%s: writes outside its allowed ranges: %s' % (rel, (r.stdout + r.stderr)[-300:]))
            elif rel in entries and f.upper().endswith('.PAC'):
                a, b = pac.entries(orig), pac.entries(new)
                if [k for k, _, _ in a] != [k for k, _, _ in b]:
                    bad.append(rel + ': entry list changed')
                    continue
                for i, ((_, oa, sa), (_, ob, sb)) in enumerate(zip(a, b)):
                    if orig[oa:oa + sa] != new[ob:ob + sb] and str(i) not in entries[rel]:
                        bad.append('%s: entry %d changed (no script block or gfx patch there)' % (rel, i))
            elif rel in entries:  # a whole-file script block (no PAC)
                continue
            else:
                bad.append(rel + ': changed, but insert.py has no reason to write it')
    for b in bad:
        print(b)
    print('build tree: %d problems' % len(bad))
    return not bad


def main():
    ok = run('tools/batches.py', 'lint')
    ok = run('tools/gfx.py', 'check') and ok
    ok = fresh() and check_tree() and ok
    print('phase 7:', 'ok' if ok else 'NOT done')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
