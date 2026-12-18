# Dragon Knight 4 (PlayStation) English translation

Unofficial English fan translation of **Dragon Knight 4** (PlayStation; elf / Banpre Kikaku): the source text and tools
that build the patch.

**Just want to play?** Download the patch from [Releases](../../releases) and follow its README. This repository holds
no game data you can play; you need your own dump of the Japanese game.

**Found a bug?** [Report it](../../issues/new/choose): untranslated text, typos, overflow, crashes.

## Screenshots

<p>
  <img src="docs/screenshots/01-prologue.png" alt="Prologue" width="49%">
  <img src="docs/screenshots/02-system-menu.png" alt="System menu" width="49%">
  <img src="docs/screenshots/03-battle.png" alt="Battle" width="49%">
  <img src="docs/screenshots/04-unit-status.png" alt="Unit status" width="49%">
</p>

## Translation status

| Part | Status |
|---|---|
| Story, adventure and battle text | Translated |
| Menus, unit and item names, system messages | Translated (variable-width English font) |
| Title screen and graphics with Japanese lettering | Translated |
| Prologue movie captions | Translated |
| Voices | Japanese |

Tested in PCSX-Redux; not tested on real hardware. Known issues: see [Issues](../../issues).

## What's here

| Path | What it is |
|---|---|
| `script/` | Every text block: original Japanese and English. Translation fixes go here. |
| `glossary.md` | Binding names, terms and style rules. |
| `tools/` | Python build chain: extract, insert, lint, release. |
| `tests/` | Unit tests (ROM-dependent tests skip when the ROM is absent). |
| `docs/re/` | Reverse-engineering notes. |
| `docs/decisions.md`, `docs/status.md`, `docs/status.json` | Rulings with their reasons; progress; each phase's check. |
| `docs/fonts.md` | Fonts used and their licences. |
| `AGENTS.md` | Instructions for coding agents (`CLAUDE.md` points to it). |

## Build your own patched image

Needs Python 3.12+ and your own dump of the Japanese disc. The tools it uses (mkpsxiso, armips, xdelta3) are fetched
into `tools/` (see `AGENTS.md`).

```sh
git clone https://github.com/mtlgames/dragon-knight-4-psx-en
cd dragon-knight-4-psx-en
# copy your dump to: rom/Dragon Knight 4 (Japan).bin and .cue
#   (449944656 bytes, SHA-1 b9ccc80840bb804b3659371017a7427089a83959; the build refuses any other dump)
python -X utf8 tools/build.py      # -> build/dk4_en.bin + .cue
python -X utf8 tools/check.py      # tests + text lint
```

## Support

If you enjoy this translation, you can support my work on Ko-fi:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/minhnhattonthat)

## Licence

Tools and English translation: MIT. The original Japanese text in `script/` belongs to elf / Banpre Kikaku and is
included only so the translation can be checked against it. This project is not affiliated with them.
Do not share patched images.

The translation was made with extensive AI assistance (Claude by Anthropic). Corrections are very welcome.
