"""The story-step table: the game's main loop calls EXE table 0x800103d0[step] until step == 100; step is the byte
at 0x8009F4AC (loop at 0x800239a8). Prints what each step loads and calls.

CLI: python -X utf8 tools/steps.py   (needs work/extract/files and work/files.tsv: see docs/re/files.md)"""
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TABLE, LOAD = 0x800103d0, 0x8007bf58


def steps(exe):
    """[(step, addr, [file indices loaded], [overlay functions called])]"""
    word = lambda a: struct.unpack_from('<I', exe, a - 0x8000f800)[0]
    out = []
    for n in range(100):
        start = a = word(TABLE + n * 4)
        if not 0x80020000 <= start < 0x80028000:
            break
        a0, files, calls = None, [], []
        while True:
            w, nxt = word(a), word(a + 4)
            if w >> 16 == 0x3404:                       # ori $a0, $zero, imm
                a0 = w & 0xffff
            if w >> 26 == 3:                            # jal: the delay slot can still set a0
                if nxt >> 16 == 0x3404:
                    a0 = nxt & 0xffff
                t = 0x80000000 | (w & 0x3ffffff) << 2
                if t == LOAD and a0 is not None:
                    files.append(a0)
                elif t >= 0x800c8000:
                    calls.append(t)
            if w == 0x03e00008:                         # jr $ra
                break
            a += 4
        out.append((n, start, files, calls))
    return out


if __name__ == '__main__':
    exe = (ROOT / 'work/extract/files/SLPS_006.64').read_bytes()
    names = dict(line.split('\t')[::3] for line in (ROOT / 'work/files.tsv').read_text().splitlines())
    for n, addr, files, calls in steps(exe):
        print(n, f'{addr:08x}', ' '.join(names[str(i)].rsplit('/', 1)[-1] for i in files),
              ' '.join(f'{c:x}' for c in calls), sep='\t')
