# Dragon Knight 4 visual QA

Review each supplied sheet independently. Return one verdict for every ID.

## Judge

Check for Japanese, garbage tiles, blanks where text belongs, clipping, disappearing letters, collisions with
portraits or cursors, cramped names, broken line wraps, missing glyphs and incorrect names against glossary.md.
Identify the tile and quote enough of the defective text to find it. Flag a repeated defect on each affected sheet.
If a crop cannot be read, mark it as an issue.

The bank sheets show independent pages in the game's notebook viewer at 2x. They have no portrait, border or
wait cursor. Story commands are suppressed. A page may continue off the sheet or start mid-sentence. Check the
legibility, layout and spelling of the visible text. A partial word at the right edge, stray pixels, an empty
tile or text running beyond four rows is a defect. A line of ellipses or punctuation alone can be intentional.
Menu labels in the viewer are isolated from their native windows. Numeric placeholders there have no value.

The scene sheets show native windows. Watch for a line mid-animation. Report a truncated line if the text
stays incomplete when the wait arrow appears. The small unit labels use small capitals. The emblem of the
selected notebook is marked by a quill. Compare translated art with the corresponding original where available.
