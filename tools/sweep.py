"""Read back the English image and tour every drawable page via tools/debug/sweep.lua.

python -X utf8 tools/sweep.py [--jobs 3] [--resume]
The viewer's bank addresses are per run. textcover.py resolves those through
each log's strings.tsv. The global table records the source ISO user-data address.
"""
import argparse
import concurrent.futures
import hashlib
import itertools
from pathlib import Path
import struct
import subprocess
import sys

import numpy
from PIL import Image

import attacks
import compact
import dk4tbl
import enfont
import insert
import isols
import pac
import scripts
from skill import SCRIPTS

ROOT = Path(insert.ROOT)
IMAGE = ROOT / 'build/dk4_en.bin'
STRINGS = IMAGE.with_name('strings.tsv')
COVER = ROOT / 'work/qa/cover'
BANK = 10000


def pages(tokens):
    # Show only ink, positioning controls and line breaks. Do not execute event commands.
    lines, line = [], []
    for t in tokens:
        if t in (dk4tbl.LINE, dk4tbl.WAIT, dk4tbl.END):
            if line or lines:
                lines.append(line)
                line = []
            if len(lines) == 4 or t != dk4tbl.LINE:
                if any(any(map(insert.is_glyph, row)) for row in lines):
                    yield [t for row in lines for t in row + [dk4tbl.LINE]][:-1] + [0]
                lines = []
        elif t in insert.ENGLISH_GLYPHS or t in (9, 10):
            line.append(t)


def readback():
    disc = isols.files(IMAGE)
    index = (ROOT / 'script/index.tsv').read_text(encoding='utf8').splitlines()
    blocks = dict.fromkeys(ln.split('\t')[0] for ln in index if ln and not ln.startswith('#'))
    for bid in blocks:
        rel, _, leaf = bid.partition('#')
        lba, size = disc[rel]
        raw = isols.read(IMAGE, lba, size)
        off = 0
        if leaf:
            kind, off, size = pac.entries(raw)[int(leaf)]
            assert kind != 0x1001
        data = raw[off:off+size]
        block = compact.unpack(bid, data)
        rows = []
        for i, (a, b) in enumerate(scripts.read_header(block)):
            addr = lba * 2048 + off + (struct.unpack_from('<H', data, 2*i)[0] & 32767) * 2
            for j, pg in enumerate(pages(scripts.tokens(block, a, b))):
                rows.append((f'{bid}:{i}.{j}', addr, pg))
        # Include the first and the most sprite-heavy page from each source in visual QA.
        if rows:
            longest = max(range(len(rows)), key=lambda n: sum(map(insert.is_glyph, rows[n][2])))
            for n, row in enumerate(rows):
                yield *row, n in (0, longest)
    original = isols.files(insert.DISC)
    tl = insert.load_english()[0]
    for rel, (lba, size) in sorted(disc.items()):
        if not rel.startswith('DATA/BTLP') or '/BTLP' not in rel.split('/', 1)[1]:
            continue
        raw = isols.read(IMAGE, lba, size)
        entries = pac.entries(raw)
        if not entries or entries[-1][0] != 0xaa00:
            continue
        _, start, size = entries[-1]
        base = start + 8
        old = isols.read(insert.DISC, *original[rel])
        _, labels = attacks.patch(old, tl)
        for i, (pc, _, _) in enumerate(labels):
            pos = base + (struct.unpack_from('<H', raw, pc)[0] & 32767)
            label = raw[pos:].partition(b'\0')[0]
            assert set(label) <= set(enfont.CHARS.values())
            yield f'{rel}:attack{i}', lba * 2048 + pos, list(label) + [0], i == 0


def ink(png):
    # White text pixels in the viewer's text area (x 70-320, y 140-220).
    px = numpy.asarray(Image.open(png).convert('L').crop((70, 140, 320, 220)))
    return int((px > 200).sum())


def keep_inkiest(out):
    """sweep.lua shoots each proof page five times (s<index>_<k>.png); keep the inkiest as f<index>.png."""
    shots = {}
    for png in out.glob('s*_*.png'):
        shots.setdefault(png.stem[1:].split('_')[0], []).append(png)
    for index, group in shots.items():
        best = max(group, key=ink)
        assert ink(best) > 0, f'{out}: page {index} drew nothing in any shot'
        best.replace(out / f'f{index}.png')
        for png in group:
            png.unlink(missing_ok=True)


def tour(task):
    bank, rows, digest, resume = task
    out = COVER / f'bank{bank:02d}'
    out.mkdir(exist_ok=True, parents=True)
    marker = out / 'verified.sha1'
    if resume and marker.exists() and marker.read_text() == digest and (out / 'log.txt').is_file():
        return
    marker.unlink(missing_ok=True)
    feed = COVER / (out.name + '.tsv')
    table = []
    with feed.open('w', encoding='ascii', newline='\n') as f:
        for i, (sid, _, page, shot) in enumerate(rows):
            # Each page lives here only for its draw. Do not reuse its pointer in this boot.
            addr = 0x801f0000 + i * 2
            table.append(f'{sid}\t{addr:X}\n')
            payload = struct.pack(f'<{len(page)}H', *page)
            f.write(f'{addr:X}\t{i+1}\t{int(shot)}\t{payload.hex()}\n')
    cmd = [sys.executable, '-X', 'utf8', str(Path(SCRIPTS) / 'emu.py'), 'build/dk4_en.cue',
           '--script', 'tools/debug/sweep.lua', '--var', f"SWEEP='{feed.relative_to(ROOT).as_posix()}'",
           '--out', str(out), '--frames', str(4100 + 3 * len(rows) + 8 * sum(r[3] for r in rows))]
    subprocess.run(cmd, cwd=ROOT, check=True)
    log = (out / 'log.txt').read_text(encoding='utf8')
    assert 'SWEEP END' in log and log.count('TEXT ') == len(rows), out
    keep_inkiest(out)
    (out / 'strings.tsv').write_text(''.join(table), encoding='utf8')
    marker.write_text(digest)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--jobs', type=int, default=3)
    ap.add_argument('--resume', action='store_true')
    args = ap.parse_args()
    with IMAGE.open('rb') as f:
        digest = hashlib.file_digest(f, 'sha1').hexdigest()
    rows = list(readback())
    assert len({r[0] for r in rows}) == len(rows) > 46000
    STRINGS.write_text(''.join(f'{sid}\t{addr:X}\n' for sid, addr, _, _ in rows), encoding='utf8')
    print(len(rows), 'pages,', sum(row[3] for row in rows), 'proof frames', flush=True)
    with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
        list(pool.map(tour, ((i, batch, digest, args.resume)
                             for i, batch in enumerate(itertools.batched(rows, BANK)))))
    subprocess.run([sys.executable, '-X', 'utf8', str(Path(SCRIPTS) / 'textcover.py'),
                    str(COVER), str(STRINGS)], cwd=ROOT, check=True)


if __name__ == '__main__':
    main()
