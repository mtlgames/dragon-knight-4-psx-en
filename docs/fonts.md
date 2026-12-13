# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| `tools/font_en.py` + extras in `tools/enfont.py` | drawn for the SNES project (`../dragon-knight-4`) | MIT, same as repo | yes | dialogue VWF, font page 832 cells 0x32-0x9d | drawn at 1x (SNES: 2x hi-res); added $ @ backslash ^ backtick pipe, `…` and the heavy name-tag brackets for ［ ］ |
| Game font pages (`DATA/ETC/MWSET.PAC`) | original game | elf / Banpresto; not in this repo | not redistributed (patch carries only the redrawn cells' diff) | kanji, kana, UI arrows | - |
