# usage: storypass.py [N parallel]  - codex story review of every chapter without a current verdict
import os, subprocess, sys, glob
from concurrent.futures import ThreadPoolExecutor
os.chdir('H:/translation/dragon-knight-4-psx-en')
SK = subprocess.run([sys.executable, 'tools/skill.py'], capture_output=True, text=True).stdout.strip()
QG = os.path.join(SK, 'scripts', 'qa_gate.py')
RA = os.path.join(SK, 'scripts', 'review_agent.py')
todo = subprocess.run([sys.executable, '-X', 'utf8', QG, 'todo', 'work/qa/story/manifest.tsv',
                       'work/qa/story/verdicts', '--size', '1'], capture_output=True, text=True, encoding='utf-8').stdout
ids = [l.split('\t')[0] for l in todo.splitlines() if '\t' in l]
print(len(ids), 'chapters to review', flush=True)
head = ''.join(open(p, encoding='utf-8').read() + '\n\n' for p in
               ['docs/story-reviewer-brief.md', 'docs/synopsis.md', 'glossary.md'])
os.makedirs('work/qa/story/reports', exist_ok=True)
os.makedirs('work/qa/story/verdicts', exist_ok=True)

def one(cid):
    ch = open(f'work/qa/story/chapters/{cid}.txt', encoding='utf-8').read()
    prompt = (head + f'# Chapter file: {cid}\n(The brief, synopsis and glossary are above; the files are '
              'inlined here, so do not open them.)\n\n' + ch +
              '\n\nWrite the report now, in the Report format of the brief, ending with ### Assessment.\n')
    rep = f'work/qa/story/reports/{cid}.md'
    r = subprocess.run([sys.executable, '-X', 'utf8', RA, 'codex', '--out', rep], input=prompt,
                       capture_output=True, text=True, encoding='utf-8')
    if r.returncode:
        return f'{cid}: review failed {r.stderr[-300:]}'
    v = subprocess.run([sys.executable, '-X', 'utf8', QG, 'verdict', rep, f'work/qa/story/verdicts/{cid}.tsv',
                        '--polish', 'docs/polish.md'], capture_output=True, text=True, encoding='utf-8')
    return f'{cid}: {(v.stdout + v.stderr).strip()[-200:]}'

with ThreadPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 4) as ex:
    for line in ex.map(one, ids):
        print(line, flush=True)
