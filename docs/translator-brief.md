# Translator brief - Dragon Knight 4 (PlayStation, Banpresto/elf, 1997)

You translate part of the Japanese script of Dragon Knight 4 (PlayStation) into English for a fan patch. It is a
fantasy strategy RPG with lots of comedy: Kakeru (a cheeky, girl-crazy 15-year-old, son of the legendary hero
Takeru and the sorceress Luna) and Eto (a proud, gruff masked swordsman) fight the demon Lushifon's army with a
growing band of allies. The PS1 version is a remake of the SNES game with much more town and character talk.
Keep innuendo as innuendo.
Work only on the batches named in your dispatch. Do all translation yourself; do not dispatch subagents.
Repo root: H:\translation\dragon-knight-4-psx-en (run commands from there). Files over ~4 KB: Read them in parts
(offset/limit); a whole-file Read may come back as a stub.

## Read first
1. `glossary.md` - binding names, places, terms and style rules (honorifics are KEPT in this project).
2. `build/terms_<batch>.txt` - the glossary rows this batch uses; `tbl/names.tsv` - every speaker tag spelling
   (use the same spellings when a name appears inside dialogue).
3. `docs/synopsis.md` - who is who and the plot, so a line out of context still lands.

## Input: `work/tl/<batch>.tsv`
`id<TAB>speaker<TAB>box<TAB>limit<TAB>Japanese<TAB>SNES English`
- id `<file>.<script>.<page>`: consecutive ids with the same `<file>.<script>` are one conversation, in order.
- speaker: the Japanese name tag in force (do NOT write it in your English; English spellings in tbl/names.tsv).
  Empty = narration or a sign.
- Japanese: one box page. `\n` marks where the original broke lines: translate the page as ONE paragraph; the
  build wraps it (39 characters x 3 lines per box page) and opens a second page if needed. Keep it natural and
  about as long as the Japanese needs: more than 2 box pages (~230 characters) fails the check.
  Keep `\n` only where the line structure matters (a list, a verse, a sign).
- `[XXXX]` (4 hex digits) are engine commands: keep each one, same order; put them where they sit in the
  Japanese (start/end of the page or the same point in the sentence). `[000A]` is a small gap and may move.
- SNES English (6th column, often empty): our earlier translation of the SNES version for the same Japanese.
  Reuse its wording when it fits, but follow THIS glossary (honorifics kept: the SNES text dropped them).

## Output: `work/tl/<batch>.out.tsv`, written with your file-write tool (not a shell heredoc)
`id<TAB>English`, every input id exactly once, same order. Plain ASCII: straight quotes, `...`, no tabs inside
the English, no Japanese or fullwidth characters, no `\uXXXX`. Never use `{` `}` `|`.

## Validate
Run `python -X utf8 tools/batches.py check <batch>` and fix every reported id until it prints OK.
`python -X utf8 tools/wrap.py "English" --box town` shows how a line wraps.

## Style
- Faithful: keep the information and order of ideas; adapt idiom, not meaning. Don't add details the Japanese
  doesn't state; don't summarise or skip. Adapt jokes and wordplay so they still land (no translator notes).
- Names and terms exactly as in the glossary. Never abbreviate. Honorifics kept and hyphenated: さん -san,
  ちゃん -chan, くん/君 after a name -kun, 様 -sama, 殿 -dono (ミナクス様 -> "Minax-sama", カケル殿 -> "Kakeru-dono").
  Titles stay titles (王 -> King, 王子 -> Prince, 姫 -> Princess). Given name first.
- Punctuation: 「」 -> "...", 『』 -> '...', …… -> "...", ！！ -> "!!", ！？ -> "?!" (never "!?"), （ ） -> ( ) for
  thoughts. `……。` alone -> "......" (a silent beat); trailing dots in speech are "...".
- Stutters: "W-wait!". Sound effects and laughs in English ("Wahaha!", "Heh heh heh...", "Munch munch").
- Kakeru: casual, cheeky boy ("Dad", "Yay!", "c'mon"). Eto: commanding, curt, a bit pompous ("Hmph."). Lushifon
  and Minax: formal, archaic villain register. Children talk like children.
- Speech tics (from the SNES project): Rabbit's にょ -> ", nyo" at sentence end; Tanyan's にゃん -> ", nya";
  Powell's ござる -> stiff archaic speech ("good sir", "pray tell"); Galivan だぞい -> "I tell ye"; ぽっ -> "*blush*";
  乙乙乙 / ＺＺＺ snoring -> "Zzz...". Deliberate name mix-ups stay mix-ups.
- Squads: 〜隊 after a name = "Cartas's Squad"; 剣士隊 Swordsman Squad, 弓術隊 Archery Squad, 砲術隊 Gunnery Squad,
  騎馬隊 Cavalry Squad, 魔導師隊 Sorcerer Squad, 工作隊 Sapper Squad, 忍者隊 Ninja Squad; 守備隊 garrison.
- The Japanese was read from the game font by eye; a few rare kanji may be look-alikes. If a word makes no sense,
  read the look-alike that fits and report `UNSURE: id - kanji X read as Y`.

## Notes from earlier batches
- Chinese-style sentence-final ある (Fu, Chifon, Chan Ja): pidgin English ending ", aru" ("You people gonna die,
  aru"). Kansai dialect (Damon, Ed, Fiend, Beat): casual folksy English ("ya", "nothin'"), no fixed tic.
- 部隊 = squad / troops; 〜隊 = Squad. 大砲隊 Cannon Squad (not Gunnery). デスバレーの村 the village of Death Valley.
- Honorifics over SNES wording: Charon's ハーディス様 -> "Hardis-sama", 殿 -> "-dono" (the SNES "Master X" is out).
- A ［name］ tag inside a page (a speaker change mid-page): write it as ［English name］ with the same fullwidth
  brackets (the font has ［］ but no ASCII [ ]). That is the one allowed non-ASCII pair.
- Item counts: "Seed of Power x2" (the check wants the exact glossary form). Choice menus: one option per line,
  `\n` kept, "A: ..." for Ａ：. Passwords in kana stay romanized syllable by syllable.
- 閣下 -> "Your Excellency"; 闇の世界 -> the world of darkness; 闇のとびら -> the door of darkness.
- Enemy units in one battle often share lines: keep matching wording; party members saying the same thing in
  turn each keep their own voice.

## Consistency
Never edit `glossary.md`. For a recurring name or term not in it, pick a form, use it consistently, and report it.

## Report (reply with only this)
Files written and entry count; then any lines: `NEW TERM: jp -> en`, `UNSURE: id - note`.
