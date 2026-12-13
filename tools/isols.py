"""List every file on the raw 2352-byte disc image with its LBA and size.

CLI: python -X utf8 tools/isols.py "rom/Dragon Knight 4 (Japan).bin" """
import struct
import sys


def files(path):
    """{'DATA/MAT1/MAT00_A.PAC': (lba, size)} from the ISO9660 tree."""
    out = {}
    with open(path, 'rb') as f:
        def sector(n):
            f.seek(n * 2352 + 24)
            return f.read(2048)

        def walk(lba, size, prefix):
            data = b''.join(sector(lba + i) for i in range((size + 2047) // 2048))
            i = 0
            while i < len(data):
                n = data[i]
                if not n:
                    i = (i // 2048 + 1) * 2048
                    continue
                rec = data[i:i + n]
                i += n
                name = rec[33:33 + rec[32]]
                if name in (b'\0', b'\1'):
                    continue
                elba, esize = struct.unpack_from('<I', rec, 2)[0], struct.unpack_from('<I', rec, 10)[0]
                name = prefix + name.decode().split(';')[0]
                if rec[25] & 2:
                    walk(elba, esize, name + '/')
                else:
                    out[name] = (elba, esize)

        root = sector(16)[156:190]
        walk(struct.unpack_from('<I', root, 2)[0], struct.unpack_from('<I', root, 10)[0], '')
    return out


def read(path, lba, size):
    """Bytes of a Form 1 file (2048 user bytes per sector)."""
    with open(path, 'rb') as f:
        out = bytearray()
        for n in range((size + 2047) // 2048):
            f.seek((lba + n) * 2352 + 24)
            out += f.read(2048)
    return bytes(out[:size])


if __name__ == '__main__':
    for name, (lba, size) in sorted(files(sys.argv[1]).items(), key=lambda x: x[1]):
        print(f'{lba:7d} {size:10d} {name}')
