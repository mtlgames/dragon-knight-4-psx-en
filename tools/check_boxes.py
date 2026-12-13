"""Phase 5 gate: the English font self-test, then the width gate (boxes.py) over every script page.

Writes work/text/marker.tsv (id, group, jp, en) as tools/insert.py does for the marker build, then runs the
skill's boxes.py against docs/boxes.tsv. Exit code = boxes.py's.

    python -X utf8 tools/check_boxes.py
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import enfont  # noqa: E402
import insert  # noqa: E402
from skill import SKILL  # noqa: E402

enfont.selftest()
insert.write_marker(insert.script_files()[1])
r = subprocess.run([sys.executable, '-X', 'utf8', os.path.join(SKILL, 'scripts', 'boxes.py'), insert.MARKER_TSV,
                    os.path.join(ROOT, 'docs', 'boxes.tsv'), '--root', ROOT])
sys.exit(r.returncode)
