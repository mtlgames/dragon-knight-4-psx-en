import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools'))

import wrap  # noqa: E402


class WrapTest(unittest.TestCase):
    def test_lines_fit_and_pages(self):
        en = ' '.join(['word'] * 60)
        pages = wrap.paginate(en, 'town')
        for pg in pages:
            self.assertLessEqual(len(pg), wrap.LINES)
            for ln in pg:
                self.assertLessEqual(wrap.tokens(ln), wrap.LINE_TOKENS)
        self.assertEqual(' '.join(ln for pg in pages for ln in pg), en)

    def test_battle_glyph_cap(self):
        en = ' '.join(['abcdefghij'] * 12)
        for pg in wrap.paginate(en, 'battle'):
            self.assertLessEqual(sum(map(wrap.glyphs, pg)), 90)

    def test_newline_follows_every_added_wait(self):
        out = wrap.layout(' '.join(['word'] * 60), 'town')
        self.assertIn('{p}', out)
        self.assertEqual(out.count('{p}'), out.count('{p}\n'))

    def test_forced_break_and_commands(self):
        self.assertEqual(wrap.wrap_lines('[000A]One\\nTwo'), ['[000A]One', 'Two'])
        self.assertEqual(wrap.tokens('[000A]ab'), 3)
        with self.assertRaises(ValueError):
            wrap.wrap_lines('x' * 40)


if __name__ == '__main__':
    unittest.main()
