import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools'))
import check_rom


class RomTest(unittest.TestCase):
    def test_dump_matches_sha1(self):
        check_rom.check()  # sys.exit on mismatch fails the test


if __name__ == '__main__':
    unittest.main()
