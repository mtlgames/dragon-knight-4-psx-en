"""Phase-2 check: cold-boot every scene in tools/debug/scenes.tsv (savestate + proof shot in work/states).

CLI: python -X utf8 tools/check_scenes.py [--jobs N] [CUE]    (CUE default: the original disc)"""
import argparse
import glob
import os
import subprocess
import sys
from pathlib import Path

from skill import SCRIPTS

ROOT = Path(__file__).resolve().parents[1]

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('cue', nargs='?', default='rom/Dragon Knight 4 (Japan).cue')
    ap.add_argument('--jobs', type=int, default=6)
    a = ap.parse_args()
    os.chdir(ROOT)
    # warp.lua proves a scene by comparing RAM with the overlay file, so the disc must be unpacked once
    if not Path('work/extract/files/DATA/MACBIN/M00.BIN').exists():
        dumps = glob.glob('tools/mkpsxiso/*/dumpsxiso*')
        if not dumps:
            sys.exit('tools/mkpsxiso missing: fetch_emu.py mkpsxiso')
        os.makedirs('work/extract', exist_ok=True)
        subprocess.run([dumps[0], 'rom/Dragon Knight 4 (Japan).bin', '-x', 'work/extract/files',
                        '-s', 'work/extract/layout.xml'], check=True)
    for old in glob.glob('work/states/*.sstate'):  # --resume below must only skip states this run made
        os.remove(old)
    cmd = [sys.executable, '-X', 'utf8', os.path.join(SCRIPTS, 'scene_states.py'), 'regen', 'tools/debug/scenes.tsv',
           '--rom', a.cue, '--warp', 'tools/debug/warp.lua', '--out', 'work/states', '--frames', '9000',
           '--resume', '--jobs']
    # PCSX-Redux sometimes dies with 0xC0000374 while quitting under parallel load: rerun only the misses
    for jobs in (a.jobs, a.jobs // 2 or 1, 1):
        code = subprocess.run([*cmd, str(jobs)]).returncode
        if not code:
            break
    sys.exit(code)
