"""Register current tour sheets and send missing verdicts to the review agent via the skill's vqa.py.

python -X utf8 tools/review_tour.py [AGENT]   (AGENT: review_agent.py spec, default claude)"""
from pathlib import Path
import subprocess
import sys

from skill import SCRIPTS

MANIFEST = 'work/qa/manifest.tsv'
VERDICTS = 'work/qa/verdicts'


def task(tool, *args, **kw):
    return subprocess.run([sys.executable, '-X', 'utf8', str(Path(SCRIPTS) / tool), *args],
                          cwd=Path(__file__).resolve().parents[1], check=True, **kw)


def main():
    task('qa_gate.py', 'init', MANIFEST, 'work/qa/tour', '--build', 'build/dk4_en.bin')
    todo = task('qa_gate.py', 'todo', MANIFEST, VERDICTS, '--size', '8', '--out-dir', 'work/qa/chunks',
                stdout=subprocess.PIPE, text=True, encoding='utf8')
    chunks = todo.stdout.splitlines()
    if chunks:
        task('vqa.py', sys.argv[1] if len(sys.argv) > 1 else 'claude', *chunks, '--brief', 'docs/visual-qa-brief.md', '--glossary', 'glossary.md',
             '--verdicts', VERDICTS, '--jobs', '3', '--jp', 'work/qa/tour_jp')
    task('qa_gate.py', 'check', MANIFEST, VERDICTS)


if __name__ == '__main__':
    main()
