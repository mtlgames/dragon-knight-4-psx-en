# Skill gotchas

- platform-ps1.md: text may be neither Shift-JIS nor findable by relative search (DK4: custom u16 cell codes). Fast route: find the glyph sprite packets (GP0 0x64) in a RAM dump -> write watchpoint on the GsSPRITE u/v -> exec hook on the draw dispatcher logs the codes.
- emulator-qa.md: PCSX-Redux sometimes crashes on quit (exit 0xC0000374) after the state is saved when `scene_states.py regen` runs 6 jobs; scene_states counts it as a miss, rerun with `--resume`.
- emulator-qa.md: `scene_states.py regen` can't pass `--debugger`, so a PCSX-Redux warp.lua must not use breakpoints (poll in `L.on_frame`, patch RAM code to skip calls).
- emulator-qa.md: PCSX-Redux `L.shot(name)` takes the full file name: without `.png` the file has no extension.
- emulator-qa.md: PCSX-Redux `L.on_exec` must be registered at script load, not inside `L.on_frame` (exit 2).
- platform-ps1.md: armips names are case-blind: a label `widths:` collides with `-strequ WIDTHS ...` and the error reads "Parse error" on the `.incbin` line. Also pass paths to `-strequ` with forward slashes (backslashes are escapes).
- platform-ps1.md: overlays carry their own copies of the text control-code switch: patching the EXE's 4 copies of "advance 8 px" changed nothing in map battles (HEX.BIN) until the overlays were scanned for the same `lhu pen; addiu 8` pattern (dk4: HEX.BIN, OPENING.BIN, ENDING.BIN).
- pipeline.md (§Marker): PAC-style containers differ in entry alignment within one game (MWSET.PAC packed, HEX*.PAC 4-byte aligned): pick the alignment that repacks the original byte for byte before writing edits.
- emulator-qa.md: `emu.py --mash` with a warp.lua that presses Start/circle itself kept the warp from ever being reached (game went on from New Game); warp runs take no `--mash`.
- platform-ps1.md: `mkpsxiso -o build/x.bin -c build/x.cue` exits 1 with just "Unable to create cue sheet" when `build/` does not exist; create the output folder first. `dumpsxiso -l` writes each file's LBA as `offs=` and a trailing `<dummy sectors=N>`, which is what makes the repack byte-identical (dk4: 449,944,656 bytes in ~4 s).
- emulator-qa.md (§Text coverage, string viewer): PCSX-Redux draw latency from the pointer read to the visible page drifts from 3 to 5 frames over a long viewer run, and the page shows ~2 frames; a fixed "read + 2" proof shot came back blank after ~200 pages. Hold proof pages and shoot n+2..n+6, keep the inkiest (dk4 `tools/sweep.py keep_inkiest`).
- pipeline.md (§Checks): a page break the wrapper adds must be followed by whatever the original scripts put after their own (dk4: a line break); without it the engine swallowed the next letter, and neither the width gate nor the image read-back saw it (only an agent playtest did).
- graphics.md: take sprite-strip offsets and widths from the table in the executable, not from the Japanese lettering (dk4 unit-type labels were drawn 8 px off and clipped).
