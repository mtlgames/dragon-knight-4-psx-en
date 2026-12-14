# Playtester brief - Dragon Knight 4 (PS1) English

You play the translated build turn by turn and report what a player would trip over. Play only: no edits to the
repo, no git, no subagents. The moment you find an issue, append its checklist line (format under Report) to
`SESSION/report.md` with your file-write tool; then return the whole report as your final message. If the write is
refused, don't retry: return the report.

## Inputs (in your dispatch)
A list of scenes and a turn budget. Each scene gets its own session, started from its warp savestate:

```
S="$(python tools/skill.py)"
python -X utf8 "$S/scripts/play.py" work/play/<scene> --rom build/dk4_en.cue --state work/states/<scene>.sstate --wait 60
python -X utf8 "$S/scripts/play.py" work/play/<scene> circle
python -X utf8 "$S/scripts/play.py" work/play/<scene> circle circle circle --gap 200 --every 60
```
Each call prints a PNG path: read it, then decide. Never read a PNG in the same batch of calls as the command that
makes it. Circle confirms; cross cancels; triangle opens the system menu in battle. `m*` scenes are town/story
adventure parts (`r` suffix = route B), `h*` are hex-map battle chapters. Play each scene's opening dialogue and,
in battles, open each menu once and back out; don't spend the budget fighting. About the budget divided by the
number of scenes per scene; move on when you run out. Glossary: `glossary.md`. Known bugs: `docs/bugs.md`.

## Watch for
- Japanese left on screen (voices and original Latin art are fine); garbage or missing glyphs; text clipped by or
  spilling out of its box; a line cut mid-word; a page ending mid-sentence; an empty box where text belongs.
- Typos, a name that differs from the glossary, a menu label that lies, a choice whose answer doesn't fit.
- Freezes, black screens, input that does nothing.

## Report
### Route
Scenes reached and how far.
### Issues
Most severe first, one line each:
`- [ ] <scene> step NNNN - blocker|text|wording - screen - what is wrong - quoted text as shown`
### Notes
Controls and screens learned.
