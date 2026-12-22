# Playtest findings (phase 9 release candidate, agent playtest of all 77 scenes)

## Fixed
- [x] A page the wrapper added dropped its first letter ("inning!", "nsettled."): `wrap.layout` now emits a line
      break after every added wait, as every Japanese script does.
- [x] Unit box "Cannon" indented and cut (and "Priest"): strips moved to the u/w pairs in the HEX.BIN table.
- [x] `Ohohoho` laughs to the glossary's "Oh ho ho"; MAT14 3.1.0, MAT17 3.2.3 / 3.5.4, MAT23 3.1.1 / 2.1,
      MAT03 3.0.0 wording.
- [x] GitHub #1 (v1.0): love-point choice showed only A/B: an option over 39 tokens wrapped and pushed C to a page the
      menu never shows. 39 options shortened; `batches.py` lint now fails any choice option that wraps.
- [x] GitHub #2 (v1.0): party can never leave Poe. A softlock in the original game too: Seil turned Rosalind down in M17
      and she was lost before Poe (reproduced on the Japanese disc with `tools/debug/poe.lua`). One instruction changed in M20.BIN (`insert.poe_patch`, `docs/re/debug.md`).
      The report doesn't say whether Rosalind was lost, so that this was the reporter's case is **not confirmed**.

## Ruled not bugs
- [x] (waived) "LLOYDON" on the save book, "Sail"/"Zan"/"Trull" and the like on the credit pages: the game's own
      English art (pixel-identical to the Japanese disc).
- [x] (waived) Sound / Battle Animation "O  N" toggle: original art.
- [x] (waived) Sentence carrying over to a second box (HEX11A, HEX31A 5.10.0): normal pagination / JP splits there too.
- [x] (waived) "I-Golem": the Japanese abbreviates (Iゴーレム).
- [x] (waived) m05 "stray leading space": it is the thin "..." glyphs.
- [x] (waived) Ending page "And so, peace came once more..." does not advance under the debug warp; same on the
      Japanese disc.
- [x] (waived) "if I lose you, then you will lose me as well": faithful to the Japanese.
