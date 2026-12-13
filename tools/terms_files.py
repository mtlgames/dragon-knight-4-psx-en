"""Rewrite build/terms_bNNN.txt for every batch from the current glossary.md (after glossary edits).

    python -X utf8 tools/terms_files.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import batches as B  # noqa: E402

terms = B.glossary()
n = 0
for p in B.existing():
    jps = " ".join(B.TOKEN.sub("", r[4]) for r in B.read_tsv(p))
    used = [(j, ens[0] if len(ens) != len(jpl) else ens[jpl.index(j)]) for jpl, ens, _ in terms for j in jpl
            if B.has_term(jps, j)]
    (B.ROOT / f"build/terms_{p.stem}.txt").write_text("".join(f"{j}\t{e}\n" for j, e in used)
                                                      or "(no glossary terms in this batch)\n", encoding="utf-8",
                                                      newline="\n")
    n += 1
print(n, 'terms files')
