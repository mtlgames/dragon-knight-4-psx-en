"""build.py: unpack the supported dump, repack it as build/dk4_en.bin + .cue.

`--identity` extracts an untouched tree into work/id, repacks it and fails unless the image is
byte-identical to the dump: that proves dumpsxiso's layout (every file at its LBA), mkpsxiso's
image rebuild and the sector/EDC handling before any English exists. It stays green forever.

Run from the repo root: python -X utf8 tools/build.py [--identity] [--fresh]
"""
import hashlib
import os
import shutil
import subprocess
import sys
from pathlib import Path

import check_rom
import insert

ROOT = Path(__file__).resolve().parents[1]
CUE = ROOT / "rom" / "Dragon Knight 4 (Japan).cue"
DISC = ROOT / "rom" / "Dragon Knight 4 (Japan).bin"


def tool(name):
    """The fetched mkpsxiso build: tools/mkpsxiso/<version>/<name>.exe."""
    hits = sorted((ROOT / "tools" / "mkpsxiso").glob(f"*/{name}.exe"))
    if not hits:
        sys.exit(f"missing tools/mkpsxiso/*/{name}.exe: python -X utf8 \"$(python tools/skill.py)/scripts/fetch_emu.py\" mkpsxiso")
    return hits[-1]


def rel(path):
    """A path the mkpsxiso tools take from the repo root, relative so the XML never holds this checkout."""
    return path.relative_to(ROOT).as_posix()


def run(args):
    """Run a tool from the repo root; print its output only when it fails."""
    r = subprocess.run([str(a) for a in args], cwd=ROOT, capture_output=True, text=True, errors="replace")
    if r.returncode:
        sys.exit(f"{Path(args[0]).name} failed ({r.returncode}):\n{r.stdout[-4000:]}{r.stderr[-4000:]}")
    return r.stdout


def extract(out):
    """Fresh dumpsxiso tree in out/files + out/layout.xml. `-l` pins every file's LBA in the XML,
    and XA streams must keep theirs, so it is not optional."""
    if out.exists():
        shutil.rmtree(out)
    (out / "files").mkdir(parents=True)
    run([tool("dumpsxiso"), "-q", "-l", "-x", rel(out / "files"), "-s", rel(out / "layout.xml"), rel(CUE)])


def repack(xml, image, cue):
    """mkpsxiso the layout: a file that outgrows its sectors or moves gets its <file offs=...> updated."""
    image.parent.mkdir(parents=True, exist_ok=True)
    run([tool("mkpsxiso"), "-y", "-o", rel(image), "-c", rel(cue), rel(xml)])


def sha1(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha1").hexdigest()


def identity():
    """Unpack -> repack with no edits -> compare the whole image with the dump."""
    check_rom.check()
    work = ROOT / "work" / "id"
    extract(work)
    image, cue = ROOT / "build" / "id.bin", ROOT / "build" / "id.cue"
    repack(work / "layout.xml", image, cue)
    want, got = sha1(DISC), sha1(image)
    if want != got:
        size = (DISC.stat().st_size, image.stat().st_size)
        sys.exit(f"identity build differs: dump {want} ({size[0]} bytes), rebuilt {got} ({size[1]} bytes)")
    print(f"identity build: {image.stat().st_size} bytes identical to the dump ({got})")


def prepare(work):
    """Keep an immutable snapshot of the current dump for edits and the independent readback."""
    check_rom.check()
    extract(work)
    source = str(work / 'source')
    shutil.copytree(work / 'files', source, ignore=shutil.ignore_patterns('*.XA', '*.STR'))
    insert.PRISTINE = insert.scripts.FILES = insert.gfx.PRISTINE = source
    os.environ['DK4_SOURCE'] = source


def build(fresh, marker=False):
    """Always start fresh, including when called with the legacy --fresh option."""
    work = ROOT / "work" / "build"
    prepare(work)
    insert.apply(str(work / "files"), marker)
    image, cue = ROOT / "build" / "dk4_en.bin", ROOT / "build" / "dk4_en.cue"
    repack(work / "layout.xml", image, cue)
    print(f"built {rel(image)} + {rel(cue)}: {image.stat().st_size} bytes")


if __name__ == "__main__":
    args = sys.argv[1:]
    if any(a not in ("--identity", "--fresh", "--marker") for a in args):
        sys.exit(__doc__)
    if "--identity" in args:
        identity()
    else:
        build("--fresh" in args, "--marker" in args)
