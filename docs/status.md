# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 3. Identity build (phase 2 passed 2026-12-13: `tools/check_scenes.py`). No build yet.
- **Done:** RE notes in `docs/re/` (text codes, script blocks, PAC/LZSS, EXE file table, story-step table, graphics
  survey); tools `pac.py`, `isols.py`, `timsheets.py`, `filetable.py`, `steps.py`; debug tool `tools/debug/`
  (warp to every story step, map battle and the ending; string viewer): `docs/re/debug.md`.
- **Next (phase 3):** `build.py`: unpack disc (mkpsxiso dumpsxiso), repack with no edits, byte-identical as a test
  (`check_rom.py` first). Note XA streams must keep their LBAs (`docs/re/files.md`).
- **Later (noted in docs/re):** code -> character table (MWSET font TIM + VRAM pages); script command set and argument
  counts; HEXBIN overlay strings; map-battle box renderer (not the 0x800138d4 dispatcher); RAM load limits;
  relocation of grown files. `tools/check_scenes.py <build cue>` compares overlays with the files in `work/extract`:
  once overlays are edited, extract the build for it.
- **Not covered by the debug tool:** `END_LYM` ending, game over, save/load menus. No save editor (no user saves).
- **Open bugs:** none.
- **Waiting on the user:** GUI keyboard input in `tools/pcsx/` not checked by hand (unattended run); PCSX-Redux default keyboard map assumed.
