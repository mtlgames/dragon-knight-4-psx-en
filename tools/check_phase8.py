"""Phase 8 check: smoke on the current build, text coverage, and the visual-QA gate on the tour manifest.

python -X utf8 tools/check_phase8.py
Exits non-zero on the first failing gate. The tour (tools/tour.py), sweep (tools/sweep.py) and
verdicts (tools/review_tour.py) must already have run on build/dk4_en.bin.
"""
from pathlib import Path
import subprocess
import sys

from skill import SCRIPTS

ROOT = Path(__file__).resolve().parents[1]


def gate(tool, *args):
    print('==', tool, *args, flush=True)
    return subprocess.run([sys.executable, '-X', 'utf8', str(Path(SCRIPTS) / tool), *args], cwd=ROOT).returncode


def main():
    steps = [
        ('emu.py', 'build/dk4_en.cue', '--out', 'work/qa/smoke', '--frames', '2600', '--smoke'),
        ('textcover.py', 'work/qa/cover', 'build/strings.tsv'),
        ('qa_gate.py', 'check', 'work/qa/manifest.tsv', 'work/qa/verdicts'),
    ]
    for step in steps:
        if gate(*step):
            sys.exit(f'phase 8 check failed at {step[0]}')
    print('phase 8 check ok')


if __name__ == '__main__':
    main()
