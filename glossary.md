# Glossary - Dragon Knight 4 (PlayStation, Banpresto/elf 1997)

Binding for every translator and reviewer. Agents propose additions in reports; only the controller edits this file.
Speaker name tags come from `tbl/names.tsv` (also binding: use the same spellings in dialogue). Started from the
SNES translation's glossary (`../dragon-knight-4`), whose names and terms carry over (decision D2).

## Rulings (options and reasons in docs/decisions.md)
- Honorifics (D1, differs from the SNES project): **kept**, hyphenated after the name: さん -san, ちゃん -chan,
  くん/君 after a name -kun, 様 -sama, 殿 -dono (ミナクス様 -> Minax-sama). A title stays a title: 王 -> King,
  王子 -> Prince. `batches.py check` flags a JP honorific missing after a glossary name. Name order: given name first.
- Romanisation: no official English localisation of DK4 exists; Western spellings for obviously Western names,
  modified Hepburn otherwise. Lushifon follows the English Wikipedia spelling.
- Credits: English. Graphics text: in scope.
- Abbreviations: none. Full names and terms everywhere; the engine has extra pages, so never cut meaning to fit.
- Register: light fantasy adventure with comedy; Kakeru is a cheeky boy (~15), Eto a gruff, proud swordsman.

## Style rules
- Punctuation: 「」 -> "...", 『』 -> '...', …… / ・・・ -> "...", ！！ -> "!!" (keep doubled ! for shouting),
  ！？ -> "?!" (also alone; never "!?"), ～ -> "~" only for sing-song speech, （ ） (thoughts) -> ( ).
- ASCII only (plus … if you like; it costs one cell). Never use { } | or a tab. Use straight quotes.
- Keep every [XXXX] engine command; [000A] (a 14 px gap) may move. Line breaks: write one paragraph, the
  insert wraps it (39 characters x 3 lines per box page) and opens more pages; \n forces a break (lists, verse).
- Stutters keep the hyphen form: "W-wait!". Laughs and sound effects in English: "Ahahaha!", "Munch munch".
  うふふ / ふふふ -> "Hee hee" / "Heh heh" (never "Ufufu", "Fufufu"); おほほ -> "Oh ho ho".
  ククク (villain chuckle) -> "Heh heh heh" (not "Ku ku ku").
- Speech tics: render in English voice; baby talk -> English baby talk. **Exceptions, kept on purpose (SNES
  precedent, binding):** Rabbit's にょ -> ", nyo"; Tanyan's にゃん -> ", nya"; Chinese-style ある (Fu, Chifon,
  Chan Ja) -> ", aru" with pidgin grammar. Reviewers: these are not untranslated tics.

## Characters (see tbl/names_en.tsv for every speaker tag)
| JP | EN | notes | Avoid |
|---|---|---|---|
| カケル | Kakeru | hero, son of Takeru and Luna | |
| エト | Eto | mysterious swordsman, party leader | Etto |
| セイル | Seil | | Sail |
| ナターシャ | Natasha | | |
| マルレーネ | Marlene | elf | |
| ルシフォン | Lushifon | villain | Lucifon, Rushifon |
| タケル | Takeru | Kakeru's father, legendary Dragon Knight | |
| ルナ | Luna | Kakeru's mother, sorceress | |
| バーン | Bahn | Takeru's friend | Burn, Baan |
| ミナクス | Minax | | |
| マノ | Mano | | |
| ロイドン | Roydon | adventure-novel writer (save notebooks) | |
| トルへス | Torhes | mercenary broker | |
| ハーディス | Hardis | | Hades |
| ネクラマンサー | Necromancer | a person's name | |
| ベイリット | Bayrit | villain, later an ally (PS1) | Bailit |
| トルヘス | Torhes | katakana ヘ spelling in the PS1 script | |

## Places
| JP | EN | notes |
|---|---|---|
| ソニアの街 | the town of Sonia | |
| レイモンド王国 | the Kingdom of Raymond | レイモンド王 = the King of Raymond |
| レイモンド大陸 | the Raymond continent | |
| ロンボニ王国 | the Kingdom of Romboni | |
| ロンボニ大陸 | the Romboni continent | |
| ライムリン(王国/大陸) | Limerin | |
| ドラゴニア大陸 | the Dragonia continent | |
| ユリシーズ(の街) | Ulysses | |
| ラビニア(の街) | Lavinia | |
| トリアノン(の村) | Trianon | |
| シーボーズ(の港街) | Seaboze | port town |
| カラープ(の港街) | Karap | port town |
| ミシエル(の街) | Michiel | |
| ホビットの村 | the Hobbit village | |
| ブレイズ | Blaze | |
| タスタ(の港) | Tasta | |
| デス・バレー | Death Valley | |
| ドラゴンの砦 | the Dragon Fortress | |
| ドワラルの村 | Dwaral | |
| ポーの港街 | Poe | |
| ディノ(の港街) | Dino | |
| マルクスの村 | Marcus | |
| リーゼンの街 | Riesen | |

## Terms
| JP | EN | notes |
|---|---|---|
| ドラゴンナイト | Dragon Knight | |
| ルシフォン軍 | Lushifon's army | |
| 黒い霧 | the Black Mist | |
| 四天王 | the Four Heavenly Kings | |
| 〜隊 | the X Squad | e.g. カルタス隊 = Cartas's Squad |
| 力の種 | Seed of Power | |
| 守りの種 | Seed of Defense | |
| 三魔将 | Three Demon Generals | "the"/"my" as the sentence needs |
| ドニゴール | Donegal | |
| サンチュウ | Sanchu | merchant |
| 魔空間 | demon space | |
| デスバレー | Death Valley | also written デス・バレー |
| ストーンゴーレム | Stone Golem | |
| 大砲隊 | Cannon Squad | not 砲術隊 (Gunnery Squad) |
| 騎士隊 | Knight Squad | |
| 魔法隊 | Magic Squad | |
| 戦斧隊 | Axe Squad | |
| 格闘隊 | Brawler Squad | |
| 弓矢隊 | Archery Squad | |
| 僧侶隊 | Priest Squad | |
| 光の種 | Seed of Light | |
| 特殊攻撃 | Special Attack | |
| 隠れ身のお札 | Hiding Charm | |
| ヴェルトー | Verto | Hardis's dragon/servant |
| ミネルバ大陸 | the Minerva continent | |
| ストロベリーフィールズ | Strawberry Fields | |
| ハラ・ショー | Harasho | = ハラーシヨ |
| ドテチン村 | Dotechin village | |
| すばやさの種 | Seed of Speed | raises Move Range (battle text) |
| 攻撃力 | Attack | stat names as in the unit info box |
| 防御力 | Defense | |
| 移動力 | Move Range | |
| 攻撃範囲 | Range | |
| 訓練所 | the training ground | |
| ホワイトドラゴン | White Dragon | a clan and its dragons: "a White Dragon", "the White Dragons" |
| ホワイトドラゴン一族 | the White Dragon clan | |
| 聖光爆烈 | Holy Light | Sara's spell: "Holy Light Burst" |
| 次元の結界 | dimensional barrier | |
| ライムリン | Limerin | 大陸 continent, 王国 the Kingdom of Limerin |
| 気弾 | ki blast | |
| 格闘士 | martial artist | |
| ドラゴン酔い | dragon | "dragonsick" / "dragon-sick" |
| エルフ(一族) | elf / the elves | |

## Decisions from earlier batches
| JP | EN | notes |
|---|---|---|
| 闇界 | the Dark Realm | 闇界の王ディード = Deed, King of the Dark Realm |
| 魔界 | the Demon World | |
| ディード | Deed | |
| ヤマト・タケル | Yamato Takeru | Takeru's full name |
| マリアンの家 | Marian's House | orphanage |
| テレスの村 | the village of Teres | |
| 復活の種 | Seed of Revival | |
| 復活の泉 | Spring of Revival | |
| 先鋒隊 | the vanguard | |
| ドラゴンナイト一族 | the Dragon Knight clan | |
| バーンおじさん | Uncle Bahn | Kakeru/Seil to Bahn |
| 次元の狭間 | the rift between dimensions | |
| 天界 | the Heavens | |
| ゲアドレイク | Geadrake | shadow dragon |
| 魔族 | demon | race/blood, e.g. "half demon" |
| 神の子 | child of the gods | |
| ロンボニカレー | Romboni curry | |
| ドラゴニアシチュー | Dragonia stew | |
| 闇ナベ | dark hotpot | |
