"""fmv.py: English captions in the prologue movie DATA/ETC/LOGO.STR (D5; ruling D11 in docs/decisions.md).

Three Japanese captions are burned into the MDEC frames (docs/re/graphics.md). Per frame of each caption block: mask
the Japanese text (the fully shown frame's ink, dilated, plus this frame's own), fill it from the pixels around (black
bars; the closing flash is a smooth glow), draw the English with the same reveal (fade = this frame's ink count over
the full count; type = how far right each Japanese line has been typed), and re-encode only that rect with jPSXdec
`partial-replace`. Only these frames change, so the patch carries little of the movie.

    python -X utf8 tools/fmv.py edit     decode the caption frames, write work/fmv/en/ (png + replace.xml)
    python -X utf8 tools/fmv.py build    -> work/fmv/en/LOGO.STR (needs Java; tools/jpsxdec from fetch, see below)
patched(src) (used by insert.apply) returns the edited movie's bytes; src is the original LOGO.STR.
jPSXdec 2.1 beta: tools/jpsxdec/jpsxdec_v2.1-beta/jpsxdec.jar (github.com/m35/jpsxdec releases; gitignored).
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "work/fmv/en"
JAR = ROOT / "tools/jpsxdec/jpsxdec_v2.1-beta/jpsxdec.jar"
SRC = ROOT / "work/extract/files/DATA/ETC/LOGO.STR"
FONT = os.path.join(os.path.dirname(__import__('matplotlib').__file__), 'mpl-data', 'fonts', 'ttf', 'DejaVuSans.ttf')
SIZE = 13
# frames (first, last, fully shown), mode, rect x0,y0,x1,y1 (holds the Japanese, measured with capscan), and per
# line: (English, Japanese ink rows y0..y1, left x or None = centred). Text: the SNES script (b00_2F8000.json).
CAPTIONS = [
    ((59, 123, 80), "fade", (40, 156, 290, 186), [("A world in the far, far distant future...", (159, 172), None)]),
    ((151, 229, 190), "fade", (40, 164, 300, 203), [("Humanity had discovered a new way", (167, 180), 54),
                                                    ("for civilization to exist.", (184, 200), 54)]),
    ((253, 355, 340), "type", (40, 99, 300, 140), [("In such an age...", (103, 116), 57),
                                                   ("our story begins in the Demon World—", (120, 136), 56)]),
]


def jpsxdec(*args, cwd):
    r = subprocess.run(["java", "-jar", str(JAR), *map(str, args)], cwd=cwd, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"jpsxdec {args}: {r.stdout[-2000:]} {r.stderr[-2000:]}")
    return r.stdout


def lum(a):
    return a.astype(int).mean(2)


def dilate(m, n):
    for _ in range(n):
        o = m.copy()
        o[1:] |= m[:-1]
        o[:-1] |= m[1:]
        o[:, 1:] |= m[:, :-1]
        o[:, :-1] |= m[:, 1:]
        m = o
    return m


def inpaint(a, mask, iters=60):
    import numpy as np
    out = a.astype(float)
    out[mask] = 0
    w = (~mask).astype(float)
    for _ in range(iters):
        p = np.pad(out * w[:, :, None], ((1, 1), (1, 1), (0, 0)), mode="edge")
        q = np.pad(w, 1, mode="edge")
        n = q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:]
        s = p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]
        avg = s / np.maximum(n, 1)[:, :, None]
        out[mask] = avg[mask]
        w = np.maximum(w, (n > 0).astype(float) * mask)  # filled pixels feed the next ring
    return out


def ink(a, rect, margin=60):
    """Japanese text pixels inside rect: brighter than the rect's own background by margin."""
    import numpy as np
    x0, y0, x1, y1 = rect
    m = np.zeros(a.shape[:2], bool)
    sub = lum(a)[y0:y1 + 1, x0:x1 + 1]
    m[y0:y1 + 1, x0:x1 + 1] = sub > np.median(sub) + margin
    return m


def render(text):
    """Greyscale glyph image (0..255) of one line."""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype(FONT, SIZE)
    w = int(font.getlength(text)) + 2
    img = Image.new("L", (w, SIZE + 6), 0)
    ImageDraw.Draw(img).text((0, 0), text, font=font, fill=255)
    return np.asarray(img).astype(float)


def place(lines):
    """[(glyph image, x, y top, Japanese rows)] for a caption's lines."""
    out = []
    for text, rows, x in lines:
        g = render(text)
        if x is None:
            x = (320 - g.shape[1]) // 2
        assert x + g.shape[1] <= 316, f"caption too wide: {text}"
        out.append((text, g, x, rows[0] - 1, rows))
    return out


def edit():
    import numpy as np
    from PIL import Image
    orig = OUT / "orig"
    if OUT.exists():
        shutil.rmtree(OUT)
    orig.mkdir(parents=True)
    jpsxdec("-f", SRC, "-x", OUT / "src.idx", cwd=OUT)
    xml = ['<?xml version="1.0"?>', '<str-replace version="0.3">']
    for (a, b, full), mode, rect, lines in CAPTIONS:
        jpsxdec("-x", OUT / "src.idx", "-i", 0, "-vf", "png", "-start", a, "-end", b, "-noaud", "-dir", orig, cwd=OUT)
        load = lambda f: np.asarray(Image.open(orig / f"LOGO.STR[0][{f:04d}].png").convert("RGB"))
        ref = load(full)
        tmask = dilate(ink(ref, rect, 12), 1)
        laid = place(lines)
        # per line: full ink count and the full line's right edge, from the fully shown frame
        refs = []
        for _, _, _, _, (r0, r1) in laid:
            lm = ink(ref, rect)[r0:r1 + 1]
            xs = np.nonzero(lm.any(0))[0]
            refs.append((lm.sum(), xs.min(), xs.max()))
        for f in range(a, b + 1):
            img = load(f)
            own = ink(img, rect)
            x0, y0, x1, y1 = rect
            # the faint MDEC halo too: near the text, anything off the background either way (ringing undershoots)
            mask = dilate(tmask | ink(img, rect, 12), 2)
            sub = lum(img)[y0:y1 + 1, x0:x1 + 1]
            off = np.zeros_like(mask)
            off[y0:y1 + 1, x0:x1 + 1] = np.abs(sub - np.median(sub)) > 1
            mask |= off & dilate(tmask, 6)
            box = np.zeros_like(mask)
            box[y0:y1 + 1, x0:x1 + 1] = True
            mask &= box
            out = inpaint(img, mask)
            for (text, g, gx, gy, (r0, r1)), (n_full, jx0, jx1) in zip(laid, refs):
                lm = own[r0:r1 + 1]
                if mode == "fade":
                    alpha, shown = min(1.0, lm.sum() / n_full), g.shape[1]
                else:
                    # typed text; after the full frame the closing flash washes it out (the light blend does too)
                    xs = np.nonzero(lm.any(0))[0]
                    frac = 1.0 if f >= full else 0.0 if xs.size == 0 else (xs.max() - jx0 + 1) / (jx1 - jx0 + 1)
                    n = round(min(1.0, frac) * len(text))
                    alpha, shown = (1.0, int(render(text[:n]).shape[1]) - 2) if n else (0.0, 0)
                if alpha <= 0 or shown <= 0:
                    continue
                gl = g[:, :shown] * alpha / 255.0
                h, w = gl.shape
                reg = out[gy:gy + h, gx:gx + w]
                reg += (255 - reg) * gl[:, :, None]  # light over the background, black bar or glow alike
            out = out.clip(0, 255).astype("uint8")
            name = f"f{f:04d}.png"
            Image.fromarray(out).save(OUT / name)
            xml.append(f'  <partial-replace frame="{f}" tolerance="0" rect="{x0},{y0},{x1 - x0 + 1},{y1 - y0 + 1}">'
                       f'{name}</partial-replace>')
    xml.append("</str-replace>")
    (OUT / "replace.xml").write_text("\n".join(xml) + "\n", encoding="utf-8")
    print("fmv:", len(xml) - 3, "frames ->", OUT.relative_to(ROOT))


def build():
    edit()
    dst = OUT / "LOGO.STR"
    shutil.copyfile(SRC, dst)
    jpsxdec("-f", dst, "-x", OUT / "dst.idx", cwd=OUT)
    jpsxdec("-x", OUT / "dst.idx", "-i", 0, "-replaceframes", OUT / "replace.xml", cwd=OUT)
    assert dst.stat().st_size == SRC.stat().st_size
    print("fmv:", dst.relative_to(ROOT))


def patched(src):
    """The edited LOGO.STR bytes; rebuilt when missing or older than this script. src: the original movie."""
    global SRC
    SRC = Path(src)
    dst = OUT / "LOGO.STR"
    if not dst.exists() or dst.stat().st_mtime < Path(__file__).stat().st_mtime:
        build()
    return dst.read_bytes()


if __name__ == "__main__":
    {"edit": edit, "build": build}[sys.argv[1]]()
