# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 2. Debug tool (phase 1 recon passed 2026-12-13: `tools/check_recon.py`). No build yet.
- **Done:** RE notes in `docs/re/` (text codes, script blocks, PAC/LZSS, EXE file table, graphics survey); tools
  `pac.py` (unpack), `isols.py` (disc listing), `timsheets.py` (TIM sweep).
- **Next (phase 2):** debug tool: find the scene/map loader (which MAT/HEX file, which script entry) and warp to it
  from a cold boot; string viewer. Start from the file table at EXE 0x764ec and its readers. Intro route: Start at
  frame 2650, then circle every 120 frames reaches the opening story by ~4500 (`--mash 120 --mash-key circle`).
- **Later (noted in docs/re):** code -> character table (MWSET font TIM + VRAM pages); script command set and argument
  counts; HEXBIN overlay strings; RAM load limits; relocation of grown files.
- **Open bugs:** none.
- **Waiting on the user:** GUI keyboard input in `tools/pcsx/` not checked by hand (unattended run); PCSX-Redux default keyboard map assumed.
