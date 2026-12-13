# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 4. Extract (phase 3 passed 2026-12-13: `tools/build.py --identity`, byte-identical repack, also in `tools/check.py`).
- **Done:** RE notes in `docs/re/` (text codes, script blocks, PAC/LZSS, EXE file table, story-step table, graphics
  survey); tools `pac.py`, `isols.py`, `timsheets.py`, `filetable.py`, `steps.py`; debug tool `tools/debug/`
  (warp to every story step, map battle and the ending; string viewer): `docs/re/debug.md`; `tools/build.py`
  (check_rom -> dumpsxiso -> mkpsxiso; `--identity` proves the round trip, `build/dk4_en.bin/.cue` boots).
- **Next (phase 4):** extract the script to the repo's text format (`script/`, `tbl/`) with a roundtrip test and full
  range coverage: text codes and block layout are in `docs/re/text.md`, `tools/pac.py` unpacks the PACs.
- **Later (noted in docs/re):** code -> character table (MWSET font TIM + VRAM pages); script command set and argument
  counts; HEXBIN overlay strings; map-battle box renderer (not the 0x800138d4 dispatcher); RAM load limits;
  relocation of grown files. `tools/check_scenes.py <build cue>` compares overlays with the files in `work/extract`:
  once overlays are edited, extract the build for it. Edits go in `work/build/files` and are repacked by `build.py`;
  the `build.py` identity mode still needs a fresh extract, so keep it separate from the edited tree.
- **Not covered by the debug tool:** `END_LYM` ending, game over, save/load menus. No save editor (no user saves).
- **Open bugs:** none.
- **Waiting on the user:** GUI keyboard input in `tools/pcsx/` not checked by hand (unattended run); PCSX-Redux default keyboard map assumed.
