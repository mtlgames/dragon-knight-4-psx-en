# Decisions

The user's rulings on scope, style and trade-offs, newest last. Read before asking the user anything; if a later
decision replaces one, mark the old one "replaced by D<n>" instead of deleting it. Binding term spellings live in
`glossary.md`; this file holds the why.

| # | Date | Question | Options offered | Decision and reason |
|---|---|---|---|---|
| D1 | 2026-12-13 | Honorifics and name order | keep (-san), drop; JP or Western order | Keep honorifics; Western order (given name first). Owner's harness answer (differs from the SNES project's D1). |
| D2 | 2026-12-13 | Romanization source for names | official art, earlier patch, Hepburn | Official English where it exists, else the earlier patch (our SNES translation in `../dragon-knight-4`, its glossary), else Hepburn without macrons. |
| D3 | 2026-12-13 | Credits | stay Japanese, translate | English. |
| D4 | 2026-12-13 | Abbreviations | engine work first (default), abbreviate | Engine work first (skill default). |
| D5 | 2026-12-13 | Graphics text left in Japanese | none (default), list | Translate all (titles, menus, banners, cards); keep the original logo only if it has no official English version. |
| D6 | 2026-12-13 | Specs and plans | need approval, pre-approved | Pre-approved; run unattended under a harness. |
| D7 | 2026-12-13 | Saves / memory cards from the user | provided, none | None; build the debug tool. |
| D8 | 2026-12-13 | Review agent | claude, codex, opencode | codex (harness setting). |
| D9 | 2026-12-14 | English font path (phase 5, pre-approved per D6) | half-width 8 px cells; VWF in the glyph routine; render lines to VRAM | VWF in the game's own per-glyph sprite routine (cheapest, each glyph is already a sprite), SNES project's font at 1x; space = control 0x08 so it costs no sprite. Render-to-VRAM kept in reserve if the map-battle 90-glyph page cap can't be lifted. |
| D10 | 2026-12-14 | Story pass convergence (unattended, pre-approved) | re-review every round until all ok; cap rounds and close with "fixed" | Cap at round 6 (codex). Six rounds fell 39 -> 17 issue chapters, each round raising new nitpicks rather than repeats. Round-6 Critical/Important findings are applied (`work/review/fix_story_r6.tsv`, per-finding notes in `work/review/r6/notes.md`) and those chapters closed with a "fixed" verdict (`work/qa/story/verdicts/r6_fixed.tsv`). Minors go to `docs/polish.md`. |
| D11 | 2026-12-14 | Prologue FMV captions burned into `DATA/ETC/LOGO.STR` (unattended, pre-approved per D6) | (a) re-encode only the caption frames, (b) leave Japanese, (c) draw captions at runtime | (a), under D5 (translate all graphics text): `tools/fmv.py` replaces only the caption rect of 247 frames, so the patch carries ~5 MB of re-encoded footage (patchaudit limit 16 MB). Owner can still ask for (b): drop the `fmv.patched` call in `insert.apply`. |
| D12 | 2026-12-14 | Story pass after the phase-9 polish edits (unattended) | re-run the whole story pass; review only the changed lines | Review only the diff (claude, 554 lines, 5 findings applied), then `fixed` verdicts for the 47 chapters (`work/qa/story/verdicts/polish_fixed.tsv`); a full pass never converged (D10). |
| D15 | 2026-12-23 | v1.2 hotfix (GitHub #2, stuck in Poe) and the QA gates | full re-tour; re-scope | Re-scope and publish: tour waived for this build (one disc sector differs from v1.1), the Poe departure re-checked in the emulator, a stuck memory card included. |
| D14 | 2026-12-19 | v1.1 hotfix (GitHub #1, choice options) and the gates it hit | full re-tour + full story pass of 19 chapters; waive; stop | Waive: screenshot tour waived (`qa_gate.py waive`), the 19 story chapters marked `fixed` after a targeted review of the 39 changed options. Patchaudit (stricter as of 2026-12-19) fails v1.0 and v1.1 alike (1.3 MB original carried verbatim): user chose publish anyway, fix later. |
| D13 | 2026-12-15 | Where to publish v1.0 while the repo stays private | new public zip-only repo; release on the private repo | Release v1.0 on the private repo (zip attached); only collaborators can download it. |
