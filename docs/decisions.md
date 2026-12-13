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
