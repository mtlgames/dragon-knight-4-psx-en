"""One-command check (pre-commit hook): unit tests in tests/ (+ text lint once batches exist). Exit code gates the commit."""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
r = subprocess.run([sys.executable, '-X', 'utf8', '-m', 'unittest', 'discover', '-s', 'tests', '-t', '.'], cwd=ROOT)
if r.returncode == 0 and os.path.isfile(os.path.join(ROOT, 'tools', 'check_text.py')):
    r = subprocess.run([sys.executable, '-X', 'utf8', 'tools/check_text.py'], cwd=ROOT)
if r.returncode == 0 and os.path.isfile(os.path.join(ROOT, 'tools', 'batches.py')):
    r = subprocess.run([sys.executable, '-X', 'utf8', 'tools/batches.py', 'check'], cwd=ROOT)
sys.exit(r.returncode)
