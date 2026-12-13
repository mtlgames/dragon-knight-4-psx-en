# Reverse-engineering notes

One file per subsystem. Mark every finding with how far it is proven, so a later session doesn't build on a guess:

- **verified** - and how: a decoded known string, a corrupt-and-boot test, a breakpoint hit on the drawing path, a
  passing roundtrip test. Name the test or savestate.
- **guess** - and why it seems likely (byte pattern, another game, an earlier patch's notes). Promote it to verified
  before code depends on it.

Addresses are for the dump in `rom.sha1` unless a note says otherwise.

| File | Covers | State |
|---|---|---|
| [text.md](text.md) | character codes, font cells, draw path, script blocks, where the text is | codes and draw path verified; command set unmapped |
| [vwf.md](vwf.md) | English font, VWF hook, space code, measured box limits (39 tokens/line, 234 px, 90-glyph battle page cap) | verified in game; cap cause open |
| [files.md](files.md) | disc layout, EXE file table, PAC, LZSS, space | verified; identity repack byte-identical (`build.py --identity`); RAM limits not measured |
| [debug.md](debug.md) | story-step table, warp, string viewer, leftover developer menu | verified except where marked |
| [graphics.md](graphics.md) | graphics-text survey | static TIM sweep + intro tour |

Prior work: none found for PS1 (our SNES translation `../dragon-knight-4` is the text reference, not the format).
