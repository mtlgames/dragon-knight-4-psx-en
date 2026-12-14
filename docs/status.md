# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 8. QA in the emulator - in progress. Check: `python -X utf8 tools/check_phase8.py` (smoke, textcover,
  `qa_gate.py check work/qa/manifest.tsv work/qa/verdicts`).
- **Phase 8 loop (2026-12-14):** `tools/tour.py --resume` (77 warp scenes -> `work/qa/tour/<scene>/`),
  `tools/tour.py --jp --resume` (same on the original -> `work/qa/tour_jp/`), `tools/sweep.py` (string viewer, 5 banks,
  textcover 49022/49022), `tools/tour.py --banks`, `tools/tour.py --extra` (EXTRA in tour.py: stress cases,
  title copyright crop, credits + zoomed "Banpre Kikaku" page), then `tools/review_tour.py claude` (qa_gate init +
  vqa.py with EN|JP pairs + check). After any build change, re-run all four sheet makers before review_tour.
  sweep.lua fix: proof pages shot n+2..n+6, sweep.py keeps the inkiest (draw latency drifts 3-5 frames; the
  bank01/bank02 "blank tile 1" issues were this).
- **Session 2026-12-14 (late):** credits bug fixed (pages stream from `BTLE7A/BTLEND*.DAT`, redraw
  `credits_page_banpre`, docs/re/graphics.md); credits re-toured + reviewed ok (recheck_2: cast names = original art).
  Engine: h09 battle system menu items re-centred on their English VWF width (`asm/sysmenu.asm`, insert.SYSMENU_*;
  inkbox passes, now a check_phase8 step via `tools/routes/sysmenu_h09.txt`). YES/NO question lines (MWSET 466 467
  469 470) re-centred the same way at build (insert.QUESTION_SITES).
- **Session 2026-12-14 (3):** re-tour (77), sweep, extras on build 3851a4f5; claude review: 10 issues, all
  original Latin art (credits cast names, save-book labels: pixel-identical to the JP disc; `verdicts/recheck_3.tsv`)
  except the title copyright inpaint (blocky streaks): fixed (`gfx_make.erase_lettering`: tight mask, whole-image
  context; Banpre part right-aligned to the old 1996), title re-run + ok, rest waived (build diff = TITLE.PAC only,
  `manifest.tsv.waive`). **check_phase8 exits 0** (186 sheets ok), but the done-when gaps below keep phase 8 open. "Retreat?" box reached (h09: triangle
  opens the system menu, down x2, circle; `tools/routes/retreat_h09.txt`), inkbox 42/44 px, gated in check_phase8.
  The other 3 question lines share that code path; their boxes (sortie / placement / call) still not reached.
  Moving a unit ends its turn in h09 (no unit command menu seen). Stress cases in `tour.py --extra`: longest unit
  names on the plate (Northallerton, Eagle Feather: fit), save book at steps 1/15/30/42 (titles are original Latin
  art). Not covered: max numbers (stats/play time; addresses unknown: the roster is not plain AT/DF bytes in RAM).
- **Phase 8 left:** (1) `hex_select` "Choose a unit." never seen in-game: the h09 placement grid shows "LAST 0"
  (New Game party, nothing to place); need a scene or RAM poke with reserve units (find the LAST counter / party
  roster: not plain AT/DF bytes). Tried: Kakeru onto the castle (h09: circle on him, left x3, up, circle; "+40%"),
  next turn circle on him there just ends the turn, no call menu (empty roster). Routes in `work/qa/yn/walk*.txt`. (2) max
  numbers stress case. (3) FMV captions (owner ruling, below). Then flip phase 8.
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
- **Open bugs:** none known (credits バンプレ企画 fixed 2026-12-14).
- **Waiting on the user:** Credits cast pages are the original's own Latin art ("Sail", "Burn", "Lucifon",
  "Lloydon", "SUPERVISER"...), spelled unlike the glossary. Default: keep as the game's own official English (D2;
  verdicts recheck_1/2). Redrawable now via `gfx_make.py` jobs on `BTLEND*.DAT` pages if you want glossary spellings.
  GUI keyboard input in `tools/pcsx/` not checked by hand (unattended run).
  Prologue FMV (`DATA/ETC/LOGO.STR`): three Japanese captions (incl. `遠い遠い未来の世界……`, on screen at boot) are burned into the video. Subtitling them means
  re-encoding frames, so the patch would carry the game's own footage (the skill asks for your ruling first).
  Options: (a) re-encode only the caption frames (jPSXdec `-replaceframes`), (b) leave them Japanese, (c) draw an
  English caption at runtime over the movie (needs RE of the STR player). Kept Japanese until you decide.
