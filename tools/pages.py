"""Translation units: every distinct text page of script/*.txt, once, in script/tl/<block>.tsv.

    python -X utf8 tools/pages.py            (re)build script/tl/, keeping English already there (keyed by jp)

A page is the text between waits ({p}) of one script, minus its leading commands, its ［name］ tag line
and trailing commands. A page that appears in several blocks is listed once, under the first block in
file order; tools/insert.py looks pages up by jp. Columns:
  id       <block>.<script>.<page> of the first occurrence (block = script/ file stem)
  box      text group (docs/boxes.tsv): town, battle, opening, ending
  speaker  the ［name］ in force (this page's or the script's last), JP; English from tbl/names.tsv
  jp       page text, line breaks as \\n; [XXXX] are engine commands kept in place
  en       English (one paragraph: the insert word-wraps and paginates to the box)
  snes     the SNES translation's English for the identical JP line, a reference only
"""
import glob
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SCRIPT = os.path.join(ROOT, 'script')
OUT = os.path.join(SCRIPT, 'tl')
SNES = os.path.join(os.path.dirname(ROOT), 'dragon-knight-4', 'script')
FIELDS = ['id', 'box', 'speaker', 'jp', 'en', 'snes']

HEAD = re.compile(r'^((?:\[[0-9A-F]{4}\])*)(?:［([^］\n]*)］\n)?')
TAIL = re.compile(r'(?:\[[0-9A-F]{4}\])+$')
JP = re.compile(r'[぀-ヿ㐀-鿿]')


def menu_group(n):
    """The menu field MWSET.PAC#2 string n is drawn in (docs/boxes.tsv)."""
    if n < 224:
        return 'menu_name'
    if n == 423 or 426 <= n <= 430 or 447 <= n <= 450:
        return 'menu_system'
    if n < 423:
        return 'menu_attack'
    if n < 426:
        return 'menu_stats'
    if n < 466:
        return 'menu_prompt'
    if n < 471:
        return 'menu_confirm'
    if n < 506:
        return 'menu_message'
    return 'menu_savetitle' if n < 550 else 'menu_debug'


def group_of(stem, n=0):
    if stem.startswith('DATA_ETC_OPEN'):
        return 'opening'
    if stem.startswith('DATA_ETC_MWSET'):
        return menu_group(n)
    if stem.startswith(('DATA_HEX1_', 'DATA_HEX2_')):
        return 'battle'
    if 'ENDING' in stem or 'END_LYM' in stem:
        return 'ending'
    return 'town'


def split_page(pg):
    """page text -> (lead commands, name or None, body, tail commands)"""
    body = pg.strip('\n')
    m = HEAD.match(body)
    rest = body[m.end():].rstrip('\n')
    t = TAIL.search(rest)
    tail = t.group(0) if t else ''
    return m.group(1), m.group(2), rest[:len(rest) - len(tail)].rstrip('\n'), tail


LEAD = re.compile(r'^(\n*(?:\[[0-9A-F]{4}\])*)(?:［([^］\n]*)］\n)?')


def parts(pg):
    """(lead, name or None, body, rest) with lead + name line + body + rest == pg; body as split_page gives it."""
    m = LEAD.match(pg)
    body = split_page(pg)[2]
    start = m.end()
    assert pg[start:start + len(body)] == body, pg
    return m.group(1), m.group(2), body, pg[start + len(body):]


def scripts_of(path):
    """[(script index, text)] of one script/*.txt file."""
    txt = open(path, encoding='utf-8').read()
    heads = re.findall(r'^=== .*:(\d+) \(.*\n', txt, flags=re.M)
    bodies = re.split(r'^=== .*\n', txt, flags=re.M)[1:]
    return [(int(h), b[:-1] if b.endswith('\n') else b) for h, b in zip(heads, bodies)]


def units():
    """[(stem, id, box, speaker, jp)] in file order, every page (duplicates included)."""
    out = []
    for path in sorted(glob.glob(os.path.join(SCRIPT, '*.txt'))):
        stem = os.path.basename(path)[:-4]
        for si, text in scripts_of(path):
            speaker = ''
            for pi, pg in enumerate(text.split('{p}')):
                _, name, body, _ = split_page(pg)
                if name is not None:
                    speaker = name
                if JP.search(body):
                    out.append((stem, '%s.%d.%d' % (stem, si, pi), group_of(stem, si), speaker, body))
    return out


def snes_map():
    m = {}
    for p in glob.glob(os.path.join(SNES, '*.json')):
        for e in json.load(open(p, encoding='utf-8')):
            jp = (e.get('jp') or '').replace(' / ', '').replace('/', '')
            if jp and e.get('en'):
                m.setdefault(jp, e['en'])
    return m


def esc(s):
    return s.replace('\n', '\\n')


def read_tsv(path):
    rows = []
    with open(path, encoding='utf-8') as f:
        head = f.readline().rstrip('\n').split('\t')
        for ln in f:
            cells = ln.rstrip('\n').split('\t')
            assert len(cells) == len(head), (path, ln)
            rows.append(dict(zip(head, cells)))
    return rows


def existing():
    """{jp: en} already translated."""
    out = {}
    for p in glob.glob(os.path.join(OUT, '*.tsv')):
        for r in read_tsv(p):
            if r.get('en'):
                out[r['jp']] = r['en']
    return out


def main():
    done = existing()
    snes = snes_map()
    seen = set()
    per = {}
    for stem, uid, box, spk, jp in units():
        key = esc(jp)
        if key in seen:
            continue
        seen.add(key)
        flat = re.sub(r'\[[0-9A-F]{4}\]', '', jp).replace('\n', '')
        per.setdefault(stem, []).append([uid, box, spk, key, done.get(key, ''), snes.get(flat, '')])
    os.makedirs(OUT, exist_ok=True)
    for p in glob.glob(os.path.join(OUT, '*.tsv')):
        if os.path.basename(p)[:-4] not in per:
            os.remove(p)
    for stem, rows in per.items():
        with open(os.path.join(OUT, stem + '.tsv'), 'w', encoding='utf-8', newline='\n') as f:
            f.write('\t'.join(FIELDS) + '\n')
            for r in rows:
                assert all('\t' not in c for c in r)
                f.write('\t'.join(r) + '\n')
    print('%d unique pages in %d files, %d with English, %d with a SNES reference' % (
        len(seen), len(per), sum(1 for rs in per.values() for r in rs if r[4]),
        sum(1 for rs in per.values() for r in rs if r[5])))


if __name__ == '__main__':
    main()
