"""One-command check (pre-commit hook). Exit code gates the commit; stops at the first failure:
unit tests, text extraction round trip, batches.py check, then the Phase 7 gate (strict lint, box gate,
graphics, and a fresh build whose ISO is read back and audited: tools/check_phase7.py)."""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STEPS = (['-m', 'unittest', 'discover', '-s', 'tests', '-t', '.'], ['tools/check_text.py'],
         ['tools/batches.py', 'check'], ['tools/check_phase7.py'])
for step in STEPS:
    if step == ['tools/check_text.py']:
        # The identity test just verified this extraction against the original dump.
        os.environ['DK4_SOURCE'] = os.path.join(ROOT, 'work', 'id', 'files')
    r = subprocess.run([sys.executable, '-X', 'utf8', *step], cwd=ROOT)
    if r.returncode:
        sys.exit(r.returncode)
