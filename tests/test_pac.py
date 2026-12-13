import struct
import unittest

from tools import pac


class Pac(unittest.TestCase):
    def test_lzss_literals_and_window_match(self):
        # 3 literals, then a match of the 3 just written at ring position 0xFEE
        src = struct.pack('<I', 6) + bytes([0b0111]) + b'abc' + bytes([0xEE, 0xF0])
        self.assertEqual(pac.lzss_decode(src), (b'abcabc', len(src)))

    def test_walk_nested(self):
        def build(*items):
            off, head, body = 12 * len(items), b'', b''
            for kind, data in items:
                head += struct.pack('<HIIH', kind, off + len(body), len(data), 0)
                body += data
            return head + body

        data = build((0x100, build((0x2100, b'hi'))), (0, b'xyz'))
        self.assertEqual(list(pac.walk(data)), [('.00.00', 0x2100, b'hi'), ('.01', 0, b'xyz')])

    def test_lzss_encode_roundtrip(self):
        import random
        rnd = random.Random(4)
        for data in (b'', b'\0' * 40, b'abc' * 2000, bytes(rnd.randrange(4) for _ in range(9000))):
            enc = pac.lzss_encode(data)
            self.assertEqual(pac.lzss_decode(enc), (data, len(enc)))

    def test_pack_inverts_entries(self):
        data = pac.pack([(0x1001, b'abcd'), (0, b''), (0x2200, b'xy')])
        self.assertEqual([(k, data[o:o + s]) for k, o, s in pac.entries(data)],
                         [(0x1001, b'abcd'), (0, b''), (0x2200, b'xy')])


if __name__ == '__main__':
    unittest.main()
