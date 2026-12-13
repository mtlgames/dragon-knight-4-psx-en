# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 1. Research and recon (phase 0 setup passed 2026-12-13). No build yet.
- **Done:** repo wired (setup_repo.py, hooks, check.py, rom.sha1); tools fetched: PCSX-Redux nightly 34300, SCPH-5500 BIOS, mkpsxiso 2.30, armips 0.11.0, xdelta3 3.1.0; emu.py selfcheck ok on the original (`--frames 2600`; intro runs ~2400 frames); doctor passes (check runs it via `tools/run_doctor.py`, since the harness runs checks through cmd.exe, which does not expand `$(...)`); guard canary blocked.
- **Next:** phase 1 recon: `dumpsxiso` the disc, map files, text encoding (Shift-JIS?), pointer formats, compression, graphics-text survey. Compare with the SNES project `../dragon-knight-4` (docs/re, script) for reusable knowledge.
- **Open bugs:** none.
- **Waiting on the user:** GUI keyboard input in `tools/pcsx/` not checked by hand (unattended run); PCSX-Redux default keyboard map assumed.
