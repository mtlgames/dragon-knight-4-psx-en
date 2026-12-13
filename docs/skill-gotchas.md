# Skill gotchas

- platform-ps1.md: text may be neither Shift-JIS nor findable by relative search (DK4: custom u16 cell codes). Fast route: find the glyph sprite packets (GP0 0x64) in a RAM dump -> write watchpoint on the GsSPRITE u/v -> exec hook on the draw dispatcher logs the codes.
- emulator-qa.md: PCSX-Redux `L.on_exec` must be registered at script load, not inside `L.on_frame` (exit 2).
