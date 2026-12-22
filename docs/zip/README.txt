Dragon Knight 4 (PlayStation) - English translation v{VERSION}
===============================================================

Unofficial fan translation. Patch only: you need your own dump of the Japanese disc.
No pre-patched images are provided or endorsed.

What is translated
------------------
Story and adventure text, battle text, menus, unit and item names, the graphics that had
Japanese lettering (title copyright, menus, cards, credits page) and the prologue movie captions.
Voices are left in Japanese. The game's original English art stays as it was.

Base disc (one data track, MODE2/2352)
--------------------------------------
Dragon Knight 4 (Japan).bin
{BASE}

Patched image
-------------
{PATCHED}

How to patch
------------
1. Get xdelta3 (or a front end such as xdelta UI or Delta Patcher).
2. Apply the patch to your .bin:
   xdelta3 -d -B 536870912 -s "Dragon Knight 4 (Japan).bin" DragonKnight4_PSX_EN_v{VERSION}.xdelta dk4_en.bin
3. Make a text file dk4_en.cue next to it with these three lines:
   FILE "dk4_en.bin" BINARY
     TRACK 01 MODE2/2352
       INDEX 01 00:00:00
4. Load dk4_en.cue in your emulator.

Start from a cold boot (and your memory card save). Do not load emulator savestates made on the
Japanese disc: they hold the old text and graphics.

Tested in PCSX-Redux. Not tested on real hardware.

Known issues
------------
Credit cast names and some save-screen labels are the original game's own English art.

Changes
-------
1.2  The party could never leave Poe if Seil had told Rosalind he doesn't like her and she was
     then lost in battle. This bug is in the original Japanese game too.
1.1  Choice menus (love point events) showed only two of their three options when an option
     ran past one line: 39 long options shortened so every option shows.
1.0  First release.

Credits
-------
Translation and hacking: minhnhattonthat, with extensive AI assistance (Claude by Anthropic).
Bug reports: JangoFatt (choice menu options, 1.1), Irgendeina (stuck in Poe, 1.2).
Dragon Knight 4 is (c) elf / Banpre Kikaku. Not affiliated with them.
