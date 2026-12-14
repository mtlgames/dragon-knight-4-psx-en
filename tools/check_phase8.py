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
        # centred boxes: h09 battle system menu (asm/sysmenu.asm), one rect per item inside the window
        ('emu.py', 'build/dk4_en.cue', '--out', 'work/qa/inkbox_sysmenu', '--script', 'tools/debug/warp.lua',
         '--var', "SCENE='h09'", '--var', 'SETTLE=6000', '--route', 'tools/routes/sysmenu_h09.txt',
         '--frames', '6700', '--shots', '6600'),
        ('inkbox.py', 'work/qa/inkbox_sysmenu/f006600.png', '38,44,84,11', '34,61,92,14', '34,81,92,14',
         '34,101,92,14', '34,119,92,10', '--diff', '30'),
        # YES/NO question line (insert.QUESTION_SITES): system menu -> Retreat -> "Retreat?"; the window is
        # see-through, so match the white text instead of the background
        ('emu.py', 'build/dk4_en.cue', '--out', 'work/qa/inkbox_retreat', '--script', 'tools/debug/warp.lua',
         '--var', "SCENE='h09'", '--var', 'SETTLE=6000', '--route', 'tools/routes/retreat_h09.txt',
         '--frames', '6870', '--shots', '6860'),
        ('inkbox.py', 'work/qa/inkbox_retreat/f006860.png', '99,80,122,16', '--ink', '239,239,239', '--diff', '30'),
    ]
    for step in steps:
        if gate(*step):
            sys.exit(f'phase 8 check failed at {step[0]}')
    print('phase 8 check ok')


if __name__ == '__main__':
    main()
