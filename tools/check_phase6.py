"""Phase 6 (translate) done-when, one command (docs/status.json):

  1. batches.py lint: every JP page has English that passes every check;
  2. every batch work/tl/bNNN.tsv is in a reviewed group of docs/reviews.tsv with status approved or fixed;
  3. the story pass: qa_gate.py check work/qa/story/manifest.tsv work/qa/story/verdicts;
  4. every row of the docs/re/graphics.md table has a Plan starting "done" or "keep".

    python -X utf8 tools/check_phase6.py
"""
import glob
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from skill import SKILL  # noqa: E402


def run(*cmd):
    return subprocess.run([sys.executable, '-X', 'utf8', *cmd], cwd=ROOT).returncode == 0


def reviews_ok():
    done = set()
    path = os.path.join(ROOT, 'docs', 'reviews.tsv')
    for ln in open(path, encoding='utf-8') if os.path.exists(path) else []:
        if ln.startswith('#') or not ln.strip():
            continue
        group, status = ln.rstrip('\n').split('\t')[:2]
        if status in ('approved', 'fixed'):
            a, _, b = group.partition('-')
            lo, hi = int(a[1:]), int((b or a)[1:])
            done.update(range(lo, hi + 1))
    want = {int(os.path.basename(p)[1:4]) for p in glob.glob(os.path.join(ROOT, 'work', 'tl', 'b[0-9][0-9][0-9].tsv'))}
    missing = sorted(want - done)
    if missing or not want:
        print('reviews: %d batches not approved/fixed in docs/reviews.tsv: %s' % (len(missing), missing[:20]))
        return False
    return True


def graphics_ok():
    bad = []
    for ln in open(os.path.join(ROOT, 'docs', 're', 'graphics.md'), encoding='utf-8'):
        cells = [c.strip() for c in ln.strip().strip('|').split('|')]
        if ln.startswith('|') and len(cells) >= 4 and not re.match(r'(Ids|-+)$', cells[0]):
            if not re.match(r'(done|keep)', cells[-1], re.I):
                bad.append(cells[0])
    if bad:
        print('graphics rows not done/keep:', bad)
    return not bad


def main():
    ok = run('tools/batches.py', 'lint')
    ok = reviews_ok() and ok
    ok = run(os.path.join(SKILL, 'scripts', 'qa_gate.py'), 'check', 'work/qa/story/manifest.tsv',
             'work/qa/story/verdicts') and ok
    ok = graphics_ok() and ok
    print('phase 6:', 'ok' if ok else 'NOT done')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
