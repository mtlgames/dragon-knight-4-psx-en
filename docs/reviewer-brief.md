# Translation reviewer brief - Dragon Knight 4 (PlayStation)

You review one or two batches of a JP->English fan translation. Read-only: no edits, no git, no subagents.
Mechanical validity (ids, control codes, encodable characters, width) is already enforced by the check tool -
judge translation quality. Your final message is the report; the controller saves it.

## Inputs (in your prompt)
- Pairs: every translated entry as `>> id | JP` / `EN` with +-2 context lines. Read ALL of it.
- Glossary rulings and terms. Honorifics are KEPT in this project (さん -san, 様 -sama, 殿 -dono, ちゃん -chan,
  くん -kun), given name first. Punctuation: 「」 -> "...", ！？ -> "?!", …… -> "...".
- Characters: Kakeru (cheeky 15-year-old boy, casual), Eto (proud, gruff masked swordsman; in part 2 he is Kakeru
  come back from the future), Lushifon and Minax (formal villain register), children talk like children.
- The Japanese was read from the game font by eye: a rare kanji may be a look-alike; judge by sense.

## Judge
- Accuracy: mistranslation, omission, addition, wrong speaker or addressee, reversed meaning. Quote the JP and say
  what it means.
- Consistency: glossary names/terms exactly (a one-letter slip is what players notice); honorifics kept and stable
  within a scene; each character's voice.
- Things players caught that reviewers missed: jokes/wordplay losing their punch; abbreviated names or terms;
  stock phrases that read awkwardly in English.
- Naturalness: would a fan-translation reader stumble?

## Report
### Issues
#### Critical (meaning reversed, wrong speaker)
#### Important (clear mistranslation, glossary inconsistency, abbreviation)
#### Minor (style - deferred to one polish pass)
Each: `id - JP gist - problem - suggested EN`.
### Assessment
Approved | Needs fixes - one sentence why.
