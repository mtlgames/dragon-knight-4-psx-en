"""Phase 5 gate: the English font self-test, then the width gate (boxes.py) over every script page.

Writes work/text/english.tsv (id, group, jp, en) from the complete emitted streams, then runs the
skill's boxes.py against docs/boxes.tsv. Exit code = boxes.py's.

    python -X utf8 tools/check_boxes.py
"""
import os
from pathlib import Path
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import enfont  # noqa: E402
import insert  # noqa: E402
import dk4tbl
import scripts
import wrap
from skill import SKILL  # noqa: E402

enfont.selftest()
dest = Path(ROOT) / 'work/text/english.tsv'
dest.parent.mkdir(exist_ok=True, parents=True)
english = {v: k for k, v in enfont.CHARS.items()}
codes = dk4tbl.load_codes()
tl, names = insert.load_english()
stats = {'english': 0}
errors = []
with dest.open('w', encoding='utf8') as f:
    for bid, data, regs in scripts.blocks():
        for i, (start, end) in enumerate(regs):
            box = insert.group_of(bid, i)
            jp = scripts.tokens(data, start, end)
            tokens = insert.english_script(jp, box, tl, names, codes, stats)
            en = dk4tbl.decode(tokens, english)
            if box == 'menu_name' and i < 209:
                label = wrap.CMD.sub('', en).strip()
                if 6 * len(label) > 78 or set(label) - set(insert.gfx_make.mini_map()) - {' '}:
                    errors.append(f'{bid}:{i}: unit name outside mini-font or 78px: {label!r}')
            for line in en.replace('{p}', '\n').split('\n'):
                width = wrap.px(line) + 8 * sum(0x180 <= int(c[1:5], 16) < 0x200 for c in wrap.CMD.findall(line))
                if width > wrap.LINE_PX[box]:
                    errors.append(f'{bid}:{i} {box}: {width}px {line!r}')
            if any(insert.is_glyph(t) for t in tokens):
                f.write('\t'.join([f'{bid}:{i}', box, dk4tbl.decode(jp, codes).replace('\n', '\\n'),
                                   en.replace('\n', '\\n')]) + '\n')
assert stats['english']
if errors:
    sys.exit('\n'.join(errors[:30]) + f'\n{len(errors)} overflows')
r = subprocess.run([sys.executable, '-X', 'utf8', os.path.join(SKILL, 'scripts', 'boxes.py'), str(dest),
                    os.path.join(ROOT, 'docs', 'boxes.tsv'), '--root', ROOT])
sys.exit(r.returncode)
