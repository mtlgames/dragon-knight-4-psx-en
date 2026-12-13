"""Phase 1 check: re-prove the facts in docs/re/ against the original disc. Exit 0 = all hold."""
import os
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import isols
import pac

BIN = os.path.join(ROOT, 'rom', 'Dragon Knight 4 (Japan).bin')


def main():
    for name in ('text.md', 'files.md', 'graphics.md'):
        assert os.path.getsize(os.path.join(ROOT, 'docs', 're', name)) > 1000, name

    files = isols.files(BIN)
    assert len(files) == 854, len(files)

    def get(name):
        return isols.read(BIN, *files[name])

    # script block: word-offset table, then tokens; the Mano line in glyph codes
    d = get('DATA/ETC/OPEN.DAT')
    n = struct.unpack_from('<H', d)[0]
    table = struct.unpack_from('<%dH' % n, d)
    assert n == 9 and list(table) == sorted(table) and table[-1] * 2 < len(d), table
    assert struct.pack('<5H', 0xBA, 0xDA, 0x74, 0x74, 0x250) in d

    # EXE file table: (lba, size) pairs
    exe = get('SLPS_006.64')
    known = set(files.values())
    listed = sum(struct.unpack_from('<II', exe, o) in known for o in range(0x764EC, 0x77BC0, 8))
    assert listed == 729, listed

    # PAC + LZSS: every entry unpacks to its declared size
    entries = 0
    for name in files:
        if not name.endswith('.PAC'):
            continue
        data = get(name)
        for kind, off, size in pac.entries(data) or []:
            if kind == 0x1001:
                out, used = pac.lzss_decode(data[off:off + size])
                assert used == size and len(out) == struct.unpack_from('<I', data, off)[0], name
                entries += 1
    assert entries > 1000, entries
    print(f'recon ok: {len(files)} files, {listed} in EXE table, {entries} LZSS entries')


if __name__ == '__main__':
    main()
