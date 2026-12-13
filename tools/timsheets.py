"""Render every TIM on the disc (inside PACs too), deduplicated, to contact sheets for the graphics-text survey.

CLI: python -X utf8 tools/timsheets.py work/extract/files work/gfx/sweep
Writes sheet_NNN.png and index.tsv (sheet, cell label, size, bpp, every place the image occurs)."""
import hashlib
import os
import struct
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pac


def tims(data):
    """Yield (offset, bpp, width, height, image) for each well-formed TIM in data."""
    pos = data.find(b'\x10\0\0\0')
    while pos >= 0:
        t = parse(data, pos)
        if t:
            yield (pos,) + t
        pos = data.find(b'\x10\0\0\0', pos + 4)


def parse(d, o):
    if o + 20 > len(d):
        return None
    flags = struct.unpack_from('<I', d, o + 4)[0]
    if flags & ~0xB or flags & 7 > 3:
        return None
    p, clut = o + 8, None
    if flags & 8:
        n, _, _, w, h = struct.unpack_from('<IHHHH', d, p)
        if n != 12 + w * h * 2 or not 0 < w * h <= 0x8000 or p + n > len(d):
            return None
        clut = np.frombuffer(d, '<u2', w * h, p + 12)[:min(w * h, 256)]
        p += n
    if p + 12 > len(d):
        return None
    n, _, _, w, h = struct.unpack_from('<IHHHH', d, p)
    if n != 12 + w * h * 2 or not (0 < w <= 1024 and 0 < h <= 512) or p + n > len(d):
        return None
    raw = np.frombuffer(d, 'u1', w * h * 2, p + 12).reshape(h, w * 2)
    mode = flags & 3
    if mode == 2:
        rgb = color(np.frombuffer(raw.tobytes(), '<u2').reshape(h, w))
        return 16, w, h, Image.fromarray(rgb)
    if mode == 3:
        return None
    if mode == 0:
        px = np.stack([raw & 15, raw >> 4], -1).reshape(h, w * 4)
        bpp, colors = 4, 16
    else:
        px, bpp, colors = raw, 8, 256
    if clut is None or len(clut) < colors:
        pal = np.stack([np.arange(colors) * (255 // (colors - 1))] * 3, -1).astype('u1')
    else:
        pal = color(clut[:colors])
    return bpp, px.shape[1], h, Image.fromarray(pal[px])


def color(v):
    return np.stack([(v & 31) << 3, (v >> 5 & 31) << 3, (v >> 10 & 31) << 3], -1).astype('u1')


def main(src, out):
    os.makedirs(out, exist_ok=True)
    seen = {}
    for root, _, fs in sorted(os.walk(src)):
        for f in sorted(fs):
            if f.endswith(('.XA', '.STR')):
                continue
            data = open(os.path.join(root, f), 'rb').read()
            blobs = list(pac.walk(data)) if pac.entries(data) else [('', 0, data)]
            for name, _, body in blobs:
                for off, bpp, w, h, img in tims(body):
                    key = hashlib.sha1(img.tobytes() + struct.pack('<HH', w, h)).digest()
                    where = f'{f}{name}@{off:x}'
                    if key in seen:
                        seen[key][3].append(where)
                    else:
                        seen[key] = [bpp, w, h, [where], img]
    sheet, x, y, row, n, lines = None, 0, 0, 0, 0, []
    W = H = 1600
    for i, (bpp, w, h, where, img) in enumerate(seen.values()):
        if w < 16 or h < 8:
            continue
        k = min(1, 800 / w)
        img = img.resize((max(1, int(w * k)), max(1, int(h * k)))) if k < 1 else img
        cw, ch = max(img.width, 40) + 6, img.height + 16
        if x + cw > W:
            x, y, row = 0, y + row, 0
        if sheet is None or y + ch > H:
            if sheet:
                sheet.save(f'{out}/sheet_{n:03d}.png')
                n += 1
            sheet, x, y, row = Image.new('RGB', (W, H), (96, 0, 96)), 0, 0, 0
        ImageDraw.Draw(sheet).text((x + 2, y + 2), str(i), fill=(255, 255, 0))
        sheet.paste(img, (x + 2, y + 14))
        lines.append(f'{n:03d}\t{i}\t{w}x{h}\t{bpp}\t{" ".join(where[:6])}\t{len(where)}')
        x, row = x + cw, max(row, ch)
    if sheet:
        sheet.save(f'{out}/sheet_{n:03d}.png')
    open(f'{out}/index.tsv', 'w', encoding='utf-8').write('sheet\tid\tsize\tbpp\tplaces\tcount\n' + '\n'.join(lines) + '\n')
    print(len(seen), 'unique TIMs,', len(lines), 'drawn,', n + 1, 'sheets')


if __name__ == '__main__':
    main(*sys.argv[1:3])
