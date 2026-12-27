# Dragon Knight 4 (PlayStation) English translation

Skill: translate-retro-game (Claude Code: plugin, enabled in .claude/settings.json; other agents: its SKILL.md); `python tools/skill.py` prints its folder. Read its SKILL.md before ROM, text or QA work. `"$(python tools/skill.py)"` works in bash and PowerShell; never paste a `plugins/cache/<hash>` path.
Reference: the finished SNES translation in `../dragon-knight-4` (glossary, script, decisions): reuse its names and wording where the PS1 text matches.

## Commands (run from repo root)
- Hooks:    `git config core.hooksPath tools/hooks` (once per clone)
- Build:    `python -X utf8 tools/build.py` -> build/dk4_en.bin + .cue (checks the dump against `rom.sha1` first)
- Identity: `python -X utf8 tools/build.py --identity` (unpack + repack, must equal the dump byte for byte; also in `tools/check.py`)
- Check:    `python -X utf8 tools/check.py`  (tests + lint; the pre-commit hook runs this)
- Smoke:    `python -X utf8 "$(python tools/skill.py)/scripts/emu.py" build/dk4_en.cue --out work/qa/smoke --frames 2600 --smoke` (route `tools/routes/boot.txt` once it exists)
- Warp:     `python -X utf8 "$(python tools/skill.py)/scripts/emu.py" build/dk4_en.cue --out work/qa/warp --script tools/debug/warp.lua --var "SCENE='<name>'" --frames 9000 --sheet` (scenes: `tools/debug/scenes.tsv`; all states: `tools/check_scenes.py`; `docs/re/debug.md`; never ask the user to play to a scene)
- Release:  `python -X utf8 tools/release.py --version X.Y` (xdelta vs the .bin; never publish without the user)
- Clean:    `python -X utf8 "$(python tools/skill.py)/scripts/clean.py"`

## Paths
- Original disc: `rom/Dragon Knight 4 (Japan).bin/.cue` (gitignored; SHA-1 in `rom.sha1`, checked by `tools/check_rom.py`). Emulator: PCSX-Redux nightly in `tools/pcsx/` (gitignored; version and URL in `SOURCE.txt`), BIOS `tools/bios/scph5500.bin`; also `tools/mkpsxiso/` (2.30), `tools/armips/` (0.11.0), `tools/xdelta3/` (3.1.0), all via `fetch_emu.py`; `tools/jpsxdec/jpsxdec_v2.1-beta/` (copied from ../growlanser-en; Java; `tools/fmv.py`, prologue captions). Savestates: `work/states/`.
- Text: `script/`. Tables: `tbl/`. Glossary: `glossary.md`. RE notes index: `docs/re/README.md`. Fonts and their licences: `docs/fonts.md`.

## Rulings
- Edit source files (.py .lua .asm .tbl .json) only with the file-edit tool; scripts here read and analyse, never `.replace()` and write back.
- Subagents: the plugin's agent types (`translate-retro-game:<type>`), never general-purpose. Review agent for independent reviews: codex.
- The user's decisions, with the options and reasons: `docs/decisions.md`. Read it before asking the user anything; add each new ruling there the same session.
- Boot: intro (Banpresto, elf, prologue) runs ~2400 frames; Start is taken from about frame 2600.

## Status
`docs/status.md`: done, next, open bugs. `docs/status.json`: each phase's check and whether it passed (rules inside); flip `passes` only after its check exits 0. Update both at the end of every session.
