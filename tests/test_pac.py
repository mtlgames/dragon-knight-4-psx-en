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


if __name__ == '__main__':
    unittest.main()
