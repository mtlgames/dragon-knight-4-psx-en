"""The EXE file table: index -> (lba, size, name). 8-byte (lba, size) pairs at file 0x764ec.

CLI: python -X utf8 tools/filetable.py ["rom/Dragon Knight 4 (Japan).bin"]"""
import struct
import sys
from pathlib import Path

import isols

ROOT = Path(__file__).resolve().parents[1]
TABLE, END = 0x764ec, 0x764ec + 729 * 8


def table(exe, disc_files):
    """[(index, lba, size, name)]; name is '' for an entry that matches no file start."""
    names = {lba: n for n, (lba, _) in disc_files.items()}
    return [(i, lba, size, names.get(lba, ''))
            for i, (lba, size) in enumerate(struct.iter_unpack('<II', exe[TABLE:END]))]


if __name__ == '__main__':
    bin_path = sys.argv[1] if len(sys.argv) > 1 else str(ROOT / 'rom/Dragon Knight 4 (Japan).bin')
    disc = isols.files(bin_path)
    exe = isols.read(bin_path, *disc['SLPS_006.64'])
    for row in table(exe, disc):
        print(*row, sep='\t')
