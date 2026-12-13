# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 6. Translate - in progress (phase 5 passed 2026-12-14: `python -X utf8 tools/check_boxes.py`).
- **Done:** phases 0-5 (RE notes `docs/re/`, debug tool `tools/debug/`, identity build, extraction, VWF + marker
  build + width gate). Phase 6 prep, 2026-12-14:
  - **Code table complete** (`tbl/codes.tsv`, `tools/mkcodes.py`, kanji read by eye in `tbl/kanji_read.txt`;
    fonts split by CLUT, `docs/re/text.md`). `script/*.txt` fully readable.
  - **Translation units:** `tools/pages.py` -> `script/tl/<block>.tsv` (27,107 unique pages; columns id box speaker
    jp en snes; snes = the SNES project's English for an identical line, 3,668 rows). Speaker tags: `tbl/names.tsv`.
  - **Wrap:** `tools/wrap.py` (39 tokens x 3 lines per box page, battle 90 glyphs/page; extra pages get a {p}).
  - **English insert:** `tools/build.py` (default English, `--marker` for ids) -> `insert.english_block` rebuilds
    each block; grown files are **relocated** past the disc end (`insert.relocate`, `docs/re/files.md`).
    Verified: SNES-filled build warps to m00 and shows English in the box.
  - `tools/batches.py` fitted (ADAPTER), `docs/translator-brief.md`, `glossary.md` (from SNES, honorifics kept),
    `docs/synopsis.md` (chapters + `scripts:` globs; part 2 = Eto, Kakeru from the future).
- **Now:** 190 batches `work/tl/b001..b190.tsv` (split 2026-12-14). Translator agents, 4 batches each, 5 at a
  time; after each: `batches.py check`, `merge`. Then per-batch review (codex via `review_agent.py`), story pass
  per chapter (`batches.py chapters` needs `story()` fitted to TSV), graphics redraws (`docs/re/graphics.md`).
- **Phase 6 check** to write: lint + story manifest + graphics rows (status.json `check` still says batches.py check).
- **Limits:** EXE-path boxes max 39 tokens per line (incl. spaces); battle box 90 glyphs/page (cause not found,
  wrap.py pages around it). RAM load limits of grown PACs not measured (m00 works with SNES text).
- **Not extracted yet:** EXE/overlay strings (menus, name entry, save/load, battle UI labels), graphics text.
- **Not covered by the debug tool:** `END_LYM` ending, game over, save/load menus. No save editor.
- **Open bugs:** names カルレーネ / ルシフオン (script typos) missing from tbl/names.tsv.
- **Waiting on the user:** GUI keyboard input in `tools/pcsx/` not checked by hand (unattended run).
