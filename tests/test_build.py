"""The identity build must stay byte-identical: unpack -> repack -> compare with the dump."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools'))
import build


class BuildTest(unittest.TestCase):
    def test_identity_build(self):
        build.identity()  # sys.exit on a difference fails the test


if __name__ == '__main__':
    unittest.main()
