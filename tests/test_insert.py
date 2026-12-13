import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools'))

import dk4tbl  # noqa: E402
import insert  # noqa: E402
import wrap  # noqa: E402


class HeaderTest(unittest.TestCase):
    """Pages with no kana/kanji in the body still get an English header and English punctuation."""

    def script(self, jp, names):
        codes = dk4tbl.load_codes()
        return insert.english_script(dk4tbl.encode(jp, codes), 'town', {}, names, codes, {'english': 0})

    def test_header_and_punctuation(self):
        got = self.script('［全員］\n……‼', {'全員': 'Everyone'})
        self.assertEqual(got, insert.en_tokens('［Everyone］\n……!!'))

    def test_unmapped_header_fails(self):
        with self.assertRaises(SystemExit):
            self.script('［全員］\n……。', {})

    def test_interrobang(self):
        self.assertEqual(self.script('⁉', {}), insert.en_tokens('?!'))
        self.assertEqual(self.script('［全員］\n⁉', {'全員': 'Everyone'}),
                         insert.en_tokens('［Everyone］\n?!'))

    def test_header_cost(self):
        body = '\n'.join(['a' * 29] * 3)
        self.assertEqual(wrap.layout('［Everyone］\n' + body, 'battle').count('{p}'), 1)
        self.assertEqual(wrap.layout(body, 'battle'), body)


class MenuWidthTest(unittest.TestCase):
    def test_advances_count(self):
        self.assertEqual(wrap.px('[000A][0009]'), 26)
        with self.assertRaises(ValueError):
            wrap.paginate('End' + '[000A]' * 6, 'menu_system')


if __name__ == '__main__':
    unittest.main()
