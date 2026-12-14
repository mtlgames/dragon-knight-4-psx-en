"""vramshot.py: render a 4 bpp texture rect from a PCSX-Redux VRAM dump (1024x512 halfwords) to a PNG.

    python -X utf8 tools/vramshot.py VRAM.bin OUT.png TPX TPY U V W H CLUTX CLUTY
Used for graphics text the game loads but a warp can't make it draw (hex_select "Choose a unit.": the h09 battle
loads HEX09A's texture page at 832,256 with its CLUT at 288,480; docs/re/graphics.md).
"""
import struct
import sys

from PIL import Image


def render(vram, tpx, tpy, u, v, w, h, cx, cy):
    def hw(x, y):
        return struct.unpack_from('<H', vram, (y * 1024 + x) * 2)[0]

    def rgb(c):
        return tuple(((c >> s) & 31) * 255 // 31 for s in (0, 5, 10))
    clut = [rgb(hw(cx + i, cy)) for i in range(16)]
    img = Image.new('RGB', (w, h))
    for y in range(h):
        for x in range(w):
            px = u + x
            word = hw(tpx + px // 4, tpy + v + y)
            img.putpixel((x, y), clut[(word >> (4 * (px % 4))) & 15])
    return img


if __name__ == '__main__':
    src, out, *nums = sys.argv[1:]
    tpx, tpy, u, v, w, h, cx, cy = map(int, nums)
    img = render(open(src, 'rb').read(), tpx, tpy, u, v, w, h, cx, cy)
    img.resize((w * 2, h * 2), Image.NEAREST).save(out)
