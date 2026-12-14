"""Cold-boot scene sheets and zoomed dialogue crops. python -X utf8 tools/tour.py [--resume]"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import sys

import build
from skill import SCRIPTS

ROOT = build.ROOT
QA = ROOT / 'work/qa'
SHEETS = QA / 'tour'
IMAGE = ROOT / 'build/dk4_en.bin'
JP_IMAGE = ROOT / 'rom/Dragon Knight 4 (Japan).bin'


def scenes():
    return [ln.split('\t')[0] for ln in (ROOT / 'tools/debug/scenes.tsv').read_text().splitlines()
            if ln.strip() and not ln.startswith('#')]


def run(tool, *args):
    cmd = [sys.executable, '-X', 'utf8', str(Path(SCRIPTS) / tool), *map(str, args)]
    subprocess.run(cmd, cwd=ROOT, check=True)


def sheet(source, dest, rect=None):
    dest.parent.mkdir(exist_ok=True, parents=True)
    crop = ['--crop', rect] if rect else []
    run('sheet.py', source, '--cols', 3, '--zoom', 2, '--max', 18, *crop, '--out', dest)


def scene(name, digest, resume, jp=False):
    image = JP_IMAGE if jp else IMAGE
    out = QA / ('native_jp' if jp else 'native') / name
    dest = (QA / 'tour_jp' if jp else SHEETS) / name
    verified = out / 'verified.sha1'
    if resume and verified.exists() and verified.read_text() == digest and (dest / 'dialogue_sheet.png').exists():
        return
    verified.unlink(missing_ok=True)
    for attempt in range(3):
        try:
            run('emu.py', image.with_suffix('.cue'), '--out', out, '--script', 'tools/debug/warp.lua',
                '--var', f"SCENE='{name}'", '--var', 'SETTLE=2250', '--frames', '8000',
                '--shots', '3920,4280,4640,5000,5360')
            if f'reached {name} frame' in (out / 'log.txt').read_text(encoding='utf8'):
                break
        except subprocess.CalledProcessError:
            if attempt == 2:
                raise
    else:
        raise RuntimeError('warp failed: ' + name)
    sheet(out, dest / 'scene_sheet.png')
    sheet(out, dest / 'dialogue_sheet.png', '0,136,320,104')
    verified.write_text(digest)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--jobs', type=int, default=3)
    ap.add_argument('--resume', action='store_true')
    ap.add_argument('--banks', action='store_true', help='make sheets from completed sweep.py runs')
    ap.add_argument('--jp', action='store_true', help='reference tour of the original disc into work/qa/tour_jp')
    args = ap.parse_args()
    digest = build.sha1(JP_IMAGE if args.jp else IMAGE)
    if args.banks:
        for proof in sorted((QA / 'cover').glob('bank*/verified.sha1')):
            assert proof.read_text() == digest
            sheet(proof.parent, SHEETS / proof.parent.name / 'sheet.png', '70,140,250,80')
        return
    with ThreadPoolExecutor(args.jobs) as pool:
        list(pool.map(lambda name: scene(name, digest, args.resume, args.jp), scenes()))


if __name__ == '__main__':
    main()
