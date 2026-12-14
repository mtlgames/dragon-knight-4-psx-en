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


# Runs that are not plain warps: name -> (emu args, {sheet name: zoom crop or None}).
# stress_*: RAM-poke stand-ins for stress saves (no save editor). Unit plate: longest unit names (unit.lua,
# docs/re/debug.md). Save book: save titles across the story. title/credits: graphics rows (docs/re/graphics.md).
H09 = ('--script', 'tools/debug/warp.lua', '--var', "SCENE='h09'", '--var', 'SETTLE=3600',
       '--script', 'tools/debug/unit.lua', '--frames', '6400', '--shots', '6390', '--var')
EXTRA = {f'stress_unit{u}': ((*H09, f'UNIT={u}'), {'sheet': '8,38,112,96'}) for u in (152, 56)}
EXTRA.update({f'stress_save{s}': (('--script', 'tools/debug/book.lua', '--var', f'STEP={s}', '--frames', '4900',
                                    '--shots', '3600,4000,4400,4800'), {'sheet': '0,20,320,220'})
              for s in (1, 15, 30, 42)})
EXTRA['title'] = (('--route', 'tools/routes/title.txt', '--frames', '3000', '--shots', '2990'),
                  {'sheet': '0,180,320,56'})
# prologue movie captions (tools/fmv.py), cold boot: caption 1 ~2520-2800, 2 ~2880-3240, 3 typed from ~3300
EXTRA['prologue'] = (('--frames', '3700', '--shots', '2560,2640,2720,2800,2900,2980,3060,3140,3220,3320,3380,3440,'
                      '3500,3560,3600,3630,3660,3690'), {'sheet': '0,95,320,115'})
# hex_select "Choose a unit." (castle call list): no warp reaches it (New Game roster is empty), so the proof is the
# texture the h09 battle loads, read back from VRAM (tools/vramshot.py) beside a battle shot
EXTRA['hex_select'] = (('--script', 'tools/debug/warp.lua', '--var', "SCENE='h09'", '--var', 'SETTLE=3600',
                        '--script', 'tools/debug/vram.lua', '--var', 'VRAM_AT=6000', '--frames', '6010',
                        '--shots', '6000'), {'vram': None})
EXTRA['credits'] = (('--script', 'tools/debug/warp.lua', '--var', "SCENE='ending'", '--var', 'SETTLE=20000',
                     '--script', 'tools/debug/credits.lua', '--var', 'STAFF=true', '--frames', '23500',
                     '--shots', ','.join(str(f) for f in range(300, 23401, 300))),
                    {'sheet': None, 'banpre_sheet': None})


def extra(name, digest):
    args, sheets = EXTRA[name]
    out = QA / 'extra' / name
    run('emu.py', IMAGE.with_suffix('.cue'), '--out', out, *args)
    (out / 'final.png').unlink(missing_ok=True)
    for stem, rect in sheets.items():
        if stem == 'banpre_sheet':  # the redrawn credit page (credits_page_banpre), zoomed on its own
            src = out / 'banpre'
            src.mkdir(exist_ok=True)
            (src / 'f021900.png').write_bytes((out / 'f021900.png').read_bytes())
            sheet(src, SHEETS / name / f'{stem}.png', '150,90,150,40')
        elif stem == 'vram':  # HEX09A's texture page and CLUT (docs/re/graphics.md): the prompt and its OK button
            (SHEETS / name).mkdir(parents=True, exist_ok=True)
            subprocess.run([sys.executable, '-X', 'utf8', str(ROOT / 'tools/vramshot.py'), out / 'vram.vram.bin',
                            SHEETS / name / 'vram_sheet.png', *map(str, (832, 256, 0, 70, 176, 20, 288, 480))],
                           check=True)
            sheet(out, SHEETS / name / 'sheet.png', None)
        else:
            sheet(out, SHEETS / name / f'{stem}.png', rect)
    (out / 'verified.sha1').write_text(digest)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--jobs', type=int, default=3)
    ap.add_argument('--resume', action='store_true')
    ap.add_argument('--banks', action='store_true', help='make sheets from completed sweep.py runs')
    ap.add_argument('--jp', action='store_true', help='reference tour of the original disc into work/qa/tour_jp')
    ap.add_argument('--extra', action='store_true', help='stress cases, title and credits (EXTRA)')
    args = ap.parse_args()
    digest = build.sha1(JP_IMAGE if args.jp else IMAGE)
    if args.extra:
        with ThreadPoolExecutor(args.jobs) as pool:
            list(pool.map(lambda name: extra(name, digest), EXTRA))
        return
    if args.banks:
        for proof in sorted((QA / 'cover').glob('bank*/verified.sha1')):
            assert proof.read_text() == digest
            sheet(proof.parent, SHEETS / proof.parent.name / 'sheet.png', '70,140,250,80')
        return
    with ThreadPoolExecutor(args.jobs) as pool:
        list(pool.map(lambda name: scene(name, digest, args.resume, args.jp), scenes()))


if __name__ == '__main__':
    main()
