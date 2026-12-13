"""Per-batch review by the review agent (docs/decisions.md D8: codex), no subagents needed.

    python -X utf8 tools/review.py b001 b002 [--agent codex]   -> work/review/b001-b002.md

Builds the pairs file (batches.py pairs), puts docs/reviewer-brief.md, the glossary and the batches' terms in the
prompt (the reviewer can't read files), runs the skill's review_agent.py, and prints the Assessment line.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from skill import SKILL  # noqa: E402


def main(argv):
    agent = 'codex'
    if '--agent' in argv:
        i = argv.index('--agent')
        agent = argv[i + 1]
        del argv[i:i + 2]
    names = argv
    tag = names[0] if len(names) == 1 else '%s-%s' % (names[0], names[-1])
    os.makedirs(os.path.join(ROOT, 'work', 'review'), exist_ok=True)
    pairs = os.path.join(ROOT, 'work', 'review', tag + '.pairs.txt')
    subprocess.run([sys.executable, '-X', 'utf8', 'tools/batches.py', 'pairs', *names, '--out', pairs],
                   cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
    read = lambda p: open(os.path.join(ROOT, p), encoding='utf-8').read()  # noqa: E731
    terms = ''.join(read('build/terms_%s.txt' % n) for n in names
                    if os.path.exists(os.path.join(ROOT, 'build', 'terms_%s.txt' % n)))
    prompt = '\n\n'.join([read('docs/reviewer-brief.md'), '# glossary.md\n' + read('glossary.md'),
                          '# Terms used by these batches\n' + terms, '# Pairs\n' + open(pairs, encoding='utf-8').read()])
    out = os.path.join(ROOT, 'work', 'review', tag + '.md')
    r = subprocess.run([sys.executable, '-X', 'utf8', os.path.join(SKILL, 'scripts', 'review_agent.py'), agent,
                        '--out', out], input=prompt.encode('utf-8'), cwd=ROOT)
    if r.returncode:
        return r.returncode
    text = open(out, encoding='utf-8').read()
    tail = text[text.rfind('Assessment'):] if 'Assessment' in text else text[-300:]
    print(tag, '|', ' '.join(tail.split())[:200])
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
