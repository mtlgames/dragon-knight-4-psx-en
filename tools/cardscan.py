"""Check the rebuilt disc's Shift-JIS text and decoded, NUL-delimited string candidates."""
import re
import sys
from pathlib import Path

import isols
import pac
import insert
from skill import SCRIPTS

sys.path.append(SCRIPTS)
import jp_left

# The EXE and overlays mix instructions, sprites, sound and data. For unknown strings
# look for whole double-byte C strings, not accidental pairs inside other binary words.
STRING = re.compile(rb'(?:^|(?<=\0))(?:[\x81-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]){2,}(?=\0)')


def candidates(image):
    for rel, loc in isols.files(image).items():
        if rel.endswith(('.XA', '.STR')):
            continue
        raw = isols.read(image, *loc)
        if rel == insert.EXE:
            for n, title in enumerate(insert.card_titles()):
                pos = insert.CARD + 64 * n
                assert raw[pos:pos + 64] == title
                assert not jp_left.scan_dbcs(raw, jp_left.sjis_char, [(pos, pos + 64, None)],
                                             pos, pos + 64, 1)
        for path, _, body in (pac.walk(raw) if pac.entries(raw) else [('', 0, raw)]):
            if body.startswith(b'\x10\0\0\0'):  # TIM
                continue
            for m in STRING.finditer(body):
                reach = [(m.start(), m.end(), None)]
                for lo, hi in jp_left.scan_dbcs(body, jp_left.sjis_char, reach, m.start(), m.end(), 2):
                    yield rel + path, lo, body[lo:hi]


def check(image):
    reviewed = set()
    for ln in (Path(insert.ROOT) / 'tbl/sjis-reviewed.tsv').read_text(encoding='utf8').splitlines():
        if not ln.startswith('#'):
            leaf, pos, raw, reason = ln.split('\t')
            assert reason
            reviewed.add((leaf, int(pos, 16), bytes.fromhex(raw)))
    found = set(candidates(image))
    for name, off, data in sorted(found - reviewed):
        print('unreviewed SJIS candidate', name, hex(off), data.decode('cp932', 'replace'))
    assert found == reviewed, (len(found - reviewed), 'new runs,', len(reviewed - found), 'stale reviews')
    print('jp_left: six card slots clean,', len(found), 'reviewed runs in decoded resources')


if __name__ == '__main__':
    for name, off, data in candidates(Path(sys.argv[1])):
        print(name, hex(off), data.hex(), data.decode('cp932', 'replace'))
