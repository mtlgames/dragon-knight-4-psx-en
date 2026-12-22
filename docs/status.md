# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **v1.2 (2026-12-23):** hotfix for GitHub #2 (stuck in Poe; the reporter confirmed the cause): `insert.poe_patch`, one
  instruction in M20.BIN. `release/DragonKnight4_PSX_EN_v1.2.zip`, patched .bin SHA-1
  `56bd6e60c698a6fbd033f0e690a7870b42454d5d`, published as GitHub release v1.2. `release.py --version 1.2` exit 0,
  patchaudit ok (fixed in the skill). Screenshot tour waived: one disc sector differs from v1.1. A stuck Poe memory
  card (tables copied from a live town) sticks on v1.1 and leaves on v1.2 (`docs/re/debug.md`).
- **v1.1 (2026-12-19):** hotfix for GitHub #1 (choice options), `release/DragonKnight4_PSX_EN_v1.1.zip`, patched
  .bin SHA-1 `02dfeb0d03e31d1de45408174cae057db2e42a26`; published on the private repo. `release.py` passes every gate
  but patchaudit (zip made with its `make_zip` by hand; D14). The patchaudit FAIL (1.3 MB "verbatim", v1.0 too) is a
  false positive: the skill's `carried_xdelta()` reads 16 MiB chunks, not a whole number of 2352-byte sectors, so its
  per-sector counts drift (23 extra entries). With `CHUNK = (1<<24) // 2352 * 2352` the published v1.1 patch audits
  `ok: no original data found in the patch`. Fix belongs in the skill's scripts/patchaudit.py (not done here).
  In-game check: all 29 changed choice pages drawn with `tools/debug/view.lua` show A/B/C on 3 lines
  (`work/qa/view_choice/sheet_*.png`); the old v1.0 text reproduces the bug (C missing).
- **Phase:** 9. Release - done 2026-12-14: `release/DragonKnight4_PSX_EN_v1.0.zip` (xdelta + README), built and
  verified by `python -X utf8 tools/release.py --version 1.0 --force` (exit 0; patch re-applied to a clean dump,
  patchaudit ok). Patched .bin SHA-1 `7c68bc0a2540a908b85cdfe414a713398e576a9c`. Published 2026-12-15 as GitHub release v1.0 on the private repo (collaborators only; D13).
  Agent playtest of all 77 scenes ran on the previous candidate; its findings are fixed or ruled in `docs/bugs.md`,
  then the full tour re-ran clean (189 sheets). Not covered by playtest: most town NPC talk, attack-command
  messages, later-turn battle events. Phase 8 passed 2026-12-14 (`python -X utf8 tools/check_phase8.py` exit 0: smoke,
  textcover, `qa_gate.py check` 189 sheets ok on build f6ae9d4b (waived: TITLE.PAC + LOGO.STR delta), inkboxes).
- **Waiting on the user (not blocking):** playtest the zip; going public later is the user's call. The claude CLI sign-in ends
  2026-12-19..22 (renew with `claude auth login`).
- **Session 2026-12-14 (4), phase 8 closed:** prologue FMV captions in English (D11, `tools/fmv.py`, built by
  `insert.apply`; needs Java + `tools/jpsxdec/jpsxdec_v2.1-beta/jpsxdec.jar`, copied from ../growlanser-en;
  cached in `work/fmv/en/LOGO.STR`, rebuilt when fmv.py changes); tour extras `prologue` and `hex_select` (VRAM
  read-back of the prompt, `tools/vramshot.py`, `tools/debug/vram.lua`), both reviewed ok. Max-numbers stress case
  waived: no money/shop; plate numbers (AT/DF/RA/MV/EXP, troops, turns) are the original digit cells at original
  positions (translation changed only names, and the longest names fit: stress_unit152/56). Phase 9 needs
  `patchaudit` to accept ~5 MB of re-encoded LOGO.STR frames (under the 16 MB default).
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
- **Phase 8 notes (closed):** (1) `hex_select` "Choose a unit." never seen in-game (proof: VRAM read-back, above): the h09 placement grid shows "LAST 0"
  (New Game party, nothing to place); need a scene or RAM poke with reserve units (find the LAST counter / party
  roster: not plain AT/DF bytes). Tried: Kakeru onto the castle (h09: circle on him, left x3, up, circle; "+40%"),
  next turn circle on him there just ends the turn, no call menu (empty roster). Routes in `work/qa/yn/walk*.txt`. (2) max
  numbers: waived (above). (3) FMV captions: D11.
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
- **Open bugs:** none known (credits バンプレ企画 fixed 2026-12-14; GitHub #1 choice options fixed 2026-12-19, not in v1.0:
  needs a v1.1 release with the user).
- **Waiting on the user:** Credits cast pages are the original's own Latin art ("Sail", "Burn", "Lucifon",
  "Lloydon", "SUPERVISER"...), spelled unlike the glossary. Default: keep as the game's own official English (D2;
  verdicts recheck_1/2). Redrawable now via `gfx_make.py` jobs on `BTLEND*.DAT` pages if you want glossary spellings.
  GUI keyboard input in `tools/pcsx/` not checked by hand (unattended run).
  Prologue FMV captions: done by default as D11 (a), re-encoding only the caption frames, so the patch carries
  ~5 MB of the game's re-encoded footage. Say if you'd rather keep them Japanese (b): one call in `insert.apply`.
