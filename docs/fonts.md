# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| `tools/font_en.py` + extras in `tools/enfont.py` | drawn for the SNES project (`../dragon-knight-4`) | MIT, same as repo | yes | dialogue VWF, font page 832 cells 0x32-0x9d | drawn at 1x (SNES: 2x hi-res); added $ @ backslash ^ backtick pipe, `…` and the heavy name-tag brackets for ［ ］ |
| DejaVu Serif Bold (`matplotlib/mpl-data/fonts/ttf/DejaVuSerif-Bold.ttf`) | dejavu-fonts.github.io, as shipped with matplotlib | Bitstream Vera / DejaVu (free, redistributable) | yes (only rasterised pixels go into the patch) | credit book page "Banpre Kikaku" (`gfx_make.py` credits_page_banpre) | rendered at 11 px, anti-aliased, snapped to the page TIM's palette |
| DejaVu Sans (`matplotlib/mpl-data/fonts/ttf/DejaVuSans.ttf`) | dejavu-fonts.github.io, as shipped with matplotlib | Bitstream Vera / DejaVu (free, redistributable) | yes (only rasterised pixels go into the patch) | prologue movie captions (`tools/fmv.py`) | rendered at 13 px, anti-aliased, white over the frame |
| Game font pages (`DATA/ETC/MWSET.PAC`) | original game | elf / Banpresto; not in this repo | not redistributed (patch carries only the redrawn cells' diff) | kanji, kana, UI arrows | - |
