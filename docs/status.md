# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 8. QA in the emulator - in progress. Check: `python -X utf8 tools/check_phase8.py` (smoke, textcover,
  `qa_gate.py check work/qa/manifest.tsv work/qa/verdicts`).
- **Phase 8 loop (2026-12-14):** `tools/tour.py --resume` (77 warp scenes -> `work/qa/tour/<scene>/`),
  `tools/tour.py --jp --resume` (same on the original -> `work/qa/tour_jp/`), `tools/sweep.py` (string viewer, 5 banks,
  textcover 49022/49022), `tools/tour.py --banks`, then `tools/review_tour.py claude` (qa_gate init + vqa.py with
  EN|JP pairs + check). Extra sheets made by hand: `tour/credits/` (from `work/qa/credits`, warp ending +
  `tools/debug/credits.lua` STAFF=true, 24000 frames), `tour/title/` (title copyright crop: English, verified).
  sweep.lua fix: proof pages shot n+2..n+6, sweep.py keeps the inkiest (draw latency drifts 3-5 frames; the
  bank01/bank02 "blank tile 1" issues were this).
- **Gate now (build b1a80506):** smoke ok, textcover 49022/49022, qa_gate 177/178 ok; the one issue is
  credits/sheet_6 (bug below). Fixed this round: ふふふ -> "Heh heh heh"/"Hee hee hee" (6 rows, glossary rule).
  Triaged non-defects in `work/qa/verdicts/recheck_1.tsv`. check_phase8.py does not yet gate inkbox or stress
  saves: add both before flipping `passes`.
- **Next:** fix the credits bug, re-tour credits, review. Then the rest of the
  done-when: inkbox on choice/centred boxes, stress saves (no save editor yet), every graphics row in a zoomed shot
  (hex_select / unit strips: h-scene sheets; credits: see bug below), the open FMV ruling.
- **Phase 8 must see:** menu fields never reached, limits taken from the widest Japanese line only
  (`docs/boxes.tsv` notes "FIELD NOT SEEN"): unit names, attack names, stat labels, item/placement prompts, save titles.
  `docs/polish.md` has ~1000 unticked Minor items from the story pass (release gate, phase 9).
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
- **Translation (2026-12-14):** all 193 batches translated and merged (b191-b193 = MWSET menu table); every
  batch codex-reviewed (`tools/review.py`, `work/review/bNNN-bMMM.md`) and fixes merged (`work/review/fix_*.tsv`,
  `docs/reviews.tsv`). Graphics: `tools/gfx.py` + `tools/gfx_make.py` (`gfx/index.tsv`), redrawn: hex-select
  prompt (33 HEX*A copies), title copyright (16 bpp), credits "Banpre Kikaku".
- **Battle mini-font (2026-12-14):** HEX.BIN's unit-box name drawer now maps English codes through a byte table to
  redrawn Latin cells (`insert.MINIFONT_PATCH`, `gfx_make.py` `hex_minifont`, unit-type strips `hex_units_*`).
  Verified in h05: "Kakeru / Sword", "Huey / Dragon:A", stats and turn counter intact.
- **Story pass:** `batches.py chapters` -> `qa_gate.py init work/qa/story/manifest.tsv work/qa/story/chapters
  --glob "*.txt"` (01/02 excluded in MANIFEST.exclude); codex per chapter (prompt = brief + synopsis + glossary +
  chapter) -> `work/qa/story/reports/`, `qa_gate.py verdict`; translator agents apply Critical/Important
  (`work/review/fix_story*.tsv`). Rounds: 1 (39 issue), 2 (32), 3-5, 6 (17 issue of 25). Capped at round 6
  (decisions D10): r6 findings applied (`fix_story_r6.tsv`, 19 fixed / 3 rejected, `work/review/r6/notes.md`),
  chapters closed "fixed" (`verdicts/r6_fixed.tsv`). All 47 chapters ok/fixed.
- **Phase 7 check:** `tools/check_phase7.py` (lint, box gate, gfx check, its own build into `work/check7`, ISO read
  back: decoded leaves, glyph/command scan, romdiff writes). Part of `tools/check.py`. LZSS cached in `work/lzss`
  (cold run >10 min).
- **Phase 6 check:** `python -X utf8 tools/check_phase6.py` (lint + story manifest + reviews.tsv + graphics rows).
- **Limits:** EXE-path boxes max 39 tokens per line (incl. spaces); battle box 90 glyphs/page (cause not found,
  wrap.py pages around it). RAM load limits of grown PACs not measured (m00 works with SNES text).
- **Not extracted yet:** EXE/overlay strings (menus, name entry, save/load, battle UI labels), graphics text.
- **Not covered by the debug tool:** game over. No save editor. Credits: warp `ending` + `tools/debug/credits.lua`
  (STAFF=true). Save menu: `tools/debug/book.lua` (header has the command).
- **Open bugs:**
  - Credits page "バンプレ企画" still Japanese (`work/qa/credits/f021900.png`). The `credits_banpre` redraw in
    `ENDING.PAC.01.06` is in the build and in VRAM at f4300 (English), but the credit pages are 8bpp 128x168 images
    composed in VRAM (x 320-900, `work/qa/credits_v/v21900.vram.bin`) whose source is not 01.06 and not raw in any
    decompressed PAC leaf: find what builds/loads those pages (CD read log or a write watch on the page VRAM upload),
    then redraw there.
- **Waiting on the user:** Credits cast pages are the original's own Latin art ("Sail", "Burn", "Lucifon",
  "Lloydon", "SUPERVISER"...), spelled unlike the glossary. Default: keep as the game's own (verdicts recheck_1).
  Redrawing them needs the same page-image source as the バンプレ企画 bug.
  GUI keyboard input in `tools/pcsx/` not checked by hand (unattended run).
  Prologue FMV (`DATA/ETC/LOGO.STR`): two Japanese captions are burned into the video. Subtitling them means
  re-encoding frames, so the patch would carry the game's own footage (the skill asks for your ruling first).
  Options: (a) re-encode only the caption frames (jPSXdec `-replaceframes`), (b) leave them Japanese, (c) draw an
  English caption at runtime over the movie (needs RE of the STR player). Kept Japanese until you decide.
