# Story reviewer brief - Dragon Knight 4 (PlayStation)

You read one chapter of a JP->English fan translation straight through, in story order, the way a player
meets it, judging what per-batch review (single lines, +-2 context) can't see.
Read-only: no edits, no git, no subagents. Return the report as your final message.

## Inputs (paths in your dispatch)
- Chapter file: every line of the chapter in story order, `>> id | speaker | JP` / `EN`. Read ALL of it before
  judging, in passes (Read with offset/limit) if over ~4 KB, until you reach its last line, `## END - N entries`.
  The order is the script's: a town's lines come in file order (talk-to-anyone NPC lines and the story thread are
  interleaved; choice menus are `A\nB\nC` lines followed by each answer's lines).
- `docs/synopsis.md` (plot, who is who, late reveals), `glossary.md` (rulings at the top: honorifics kept,
  Rabbit's ", nyo", Tanyan's ", nya", Chinese-style ", aru", Powell's archaic voice; laughs in English).
- Part 2 (Eto's route, `DATA_MAT2_*` / `DATA_HEX2_*`) retells many part-1 scenes: the same Japanese line should read
  the same in English (allowing the swapped name).

## Judge, across the whole chapter
- Continuity: each line follows from the one before; setups, callbacks and references back are kept; who knows what
  stays coherent; nothing gives a later reveal away early (Eto = Kakeru from the future; Marlene = Ino).
- Voice: each character sounds like the same person all chapter: speech quirks, register, how they address others.
  Name the line where a voice drifts or goes neutral.
- Emotion: anger, fear, grief and comedy beats are as strong as the Japanese; a running gag keeps its punchline.
- Consistency of terms and names inside the chapter.
- Accuracy only where a line breaks one of the above; single-line accuracy was reviewed already.
- Engine codes `[A8FF]`, `［Name］` mid-page speaker tags and `\n` are layout: not issues.
- The speaker column is carried from the last ［name］ tag, so a page without its own tag (a new scene, a voice
  off-screen) shows the previous speaker. The game shows no name there and the English names nobody: not an issue
  unless the English text itself names the wrong person.

## Report
### Issues
#### Critical (continuity break, reveal given away, wrong speaker)
#### Important (voice drift or flattened, emotional beat lost, setup or callback dropped, joke dead)
#### Minor (deferred to the polish pass)
Each: `id - JP gist - problem - suggested EN`.
### Assessment
`ok` (no Critical/Important) | `issue` - one sentence why.
