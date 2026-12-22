"""Apply the English (or marker) edits to an extracted disc tree before build.py repacks it.

Every edited file is rebuilt from the verified extraction, so a build never stacks edits.
Steps: font page 832 (tools/enfont.py) into DATA/ETC/MWSET.PAC, script blocks (marker text for now),
asm/main.asm into the EXE (armips), then the EXE file table's size for every file whose size changed.
Grown files are relocated on disc. RAM limits are checked independently.

Marker text (phase 5): every glyph token 0x20-0x5ff of a script is replaced in place, page by page
(a page = the glyphs between two {p} waits), by "<id> " + filler, where id = <block>.<script>.<page>
(block = row order of the block in script/index.tsv's file order).  Commands, line breaks and waits stay
where they are, so every script keeps its byte length.  work/text/marker.tsv lists id, group, jp page.
"""
import glob
import os
import re
import shutil
import struct
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import attacks
import compact
import dk4tbl  # noqa: E402
import enfont  # noqa: E402
import entext  # noqa: E402
import filetable  # noqa: E402
import fmv  # noqa: E402
import gfx  # noqa: E402
import gfx_make  # noqa: E402
import isols  # noqa: E402
import pac  # noqa: E402
import pages  # noqa: E402
import scripts  # noqa: E402
import wrap  # noqa: E402

PRISTINE = scripts.FILES
DISC = os.path.join(ROOT, 'rom', 'Dragon Knight 4 (Japan).bin')
EXE = 'SLPS_006.64'
MWSET = 'DATA/ETC/MWSET.PAC'
FILLER = 'The quick brown fox jumps over the lazy dog. '
SECTOR = 2048


def group_of(bid, i=0):
    """The box script i of a block is drawn in (docs/boxes.tsv)."""
    if bid.startswith('DATA/ETC/OPEN.DAT'):
        return 'opening'
    if bid.startswith('DATA/ETC/MWSET.PAC'):
        return pages.menu_group(i)
    if bid.startswith(('DATA/HEX1/', 'DATA/HEX2/')):
        return 'battle'
    if 'ENDING' in bid or 'END_LYM' in bid:
        return 'ending'
    return 'town'


# ---- font -------------------------------------------------------------------------------------------

def tim_replace_px(body, px):
    """TIM bytes with its 4bpp pixel data replaced by px (same shape as fontps1._tim_px returns)."""
    flags = struct.unpack_from('<I', body, 4)[0]
    q = 8 + (struct.unpack_from('<I', body, 8)[0] if flags & 8 else 0)
    _, _, _, w, h = struct.unpack_from('<IHHHH', body, q)
    assert px.shape == (h, w * 4)
    pairs = px.reshape(h, w * 2, 2).astype('u1')
    data = (pairs[..., 0] | (pairs[..., 1] << 4)).tobytes()
    return body[:q + 12] + data + body[q + 12 + len(data):]


def font_pac(data):
    """MWSET.PAC with page 832 (outer 0, inner 0, LZSS TIM) carrying the English glyphs."""
    import fontps1
    outer = pac.entries(data)
    e0 = data[outer[0][1]:outer[0][1] + outer[0][2]]
    inner = pac.entries(e0)
    kind, off, size = inner[0]
    assert kind == 0x1001
    tim = pac.lzss_decode(e0[off:off + size])[0]
    px = fontps1._tim_px(tim).copy()
    enfont.draw(px)
    new_tim = tim_replace_px(tim, px)
    assert fontps1._tim_px(new_tim).tolist() == px.tolist()
    items0 = [(k, e0[o:o + s]) for k, o, s in inner]
    items0[0] = (kind, pac.lzss_encode(new_tim))
    items = [(k, data[o:o + s]) for k, o, s in outer]
    items[0] = (outer[0][0], pac.pack(items0))
    return pac.pack(items)


# ---- scripts ----------------------------------------------------------------------------------------

def is_glyph(t):
    return 0x20 <= t < scripts.GLYPH_HI


def marker_tokens(toks, sid):
    """Replace a script's glyph tokens page by page with '<sid>.<page> ' + filler; [(page id, jp tokens)]."""
    out, pages, page, k, jp = list(toks), [], 0, 0, []
    text = ''
    for i, t in enumerate(toks):
        if t == dk4tbl.WAIT:
            if jp:
                pages.append(('%s.%d' % (sid, page), jp))
            page, k, jp, text = page + 1, 0, [], ''
            continue
        if not is_glyph(t):
            if t == dk4tbl.LINE and jp:
                jp.append(t)
            continue
        if not text:
            text = '%s.%d ' % (sid, page) + FILLER * 8
        out[i] = enfont.CHARS[text[k]]
        jp.append(t)
        k += 1
    if jp:
        pages.append(('%s.%d' % (sid, page), jp))
    return out, pages


def block_bytes(data, regs, sid_prefix, rows, bid):
    out = bytearray(data)
    for i, (s, e) in enumerate(regs):
        toks = scripts.tokens(data, s, e)
        new, found = marker_tokens(toks, '%s.%d' % (sid_prefix, i))
        out[s:e] = struct.pack('<%dH' % len(new), *new)
        for pid, jp in found:
            rows.append((pid, group_of(bid, i), jp))
    assert len(out) == len(data)
    return bytes(out)


# ---- English text -------------------------------------------------------------------------------------

def load_english():
    """({jp page as in script/tl: en}, {jp name: en name})"""
    tl = {}
    for p in glob.glob(os.path.join(ROOT, 'script', 'tl', '*.tsv')):
        for r in pages.read_tsv(p):
            if r['en']:
                tl[r['jp']] = r['en']
    names = {}
    for ln in open(os.path.join(ROOT, 'tbl', 'names.tsv'), encoding='utf-8'):
        if '\t' in ln and not ln.startswith('#'):
            jp, en = ln.rstrip('\n').split('\t')[:2]
            names[jp] = en
    return tl, names


def en_tokens(text):
    """English (wrap.py output joined with \\n and {p}) -> tokens; [XXXX] commands pass through."""
    out = []
    for piece in re.findall(r'\[[0-9A-F]{4}\]|\{p\}|.', text, flags=re.S):
        if piece == '{p}':
            out.append(dk4tbl.WAIT)
        elif piece == '\n':
            out.append(dk4tbl.LINE)
        elif len(piece) == 6:
            out.append(int(piece[1:5], 16))
        else:
            out.append(enfont.CHARS[piece])
    return out


# Pages with no kana/kanji have no translation row: their Japanese punctuation becomes English here (the English
# font reuses the original punctuation cells, so a copied code would draw another glyph).
PUNCT = str.maketrans({'。': '.', '？': '?', '！': '!', '‼': '!!', '⁉': '?!', '（': '(', '）': ')'})


# Every glyph code an English build may draw: the English font, and the 8 px Latin stat labels (AT DF .. EXP).
ENGLISH_GLYPHS = set(enfont.CHARS.values()) | set(range(0x180, 0x200))


def english_script(toks, box, tl, names, codes, stats):
    """One script's tokens: every page's ［name］ header and text in English."""
    text = dk4tbl.decode(toks, codes)
    out = []
    for i, pg in enumerate(text.split('{p}')):
        if i:
            out.append(dk4tbl.WAIT)
        lead, name, body, rest = pages.parts(pg)
        if pages.JP.search(body):
            en = tl.get(body.replace('\n', '\\n'))
            if en is None:
                sys.exit('no translation for page %r' % body)
            stats['english'] += 1
        else:
            en = body.translate(PUNCT)
        if box == 'menu_name' and re.fullmatch(r'(?:\[000A\])+', lead):
            # Right-aligned squad labels. Keep only as much of the Japanese indent as fits.
            while lead and wrap.px(lead + en) > wrap.LINE_PX[box]:
                lead = lead[6:]
        if lead:
            out += dk4tbl.encode(lead, codes)
        if name is not None:
            if name not in names:
                sys.exit('speaker %r is not in tbl/names.tsv' % name)
            en = '［%s］\n' % names[name] + en
        out += en_tokens(wrap.layout(en, box))
        if rest:
            out += dk4tbl.encode(rest, codes)
    stray = sorted({t for t in out if is_glyph(t)} - ENGLISH_GLYPHS)
    if stray:
        sys.exit('glyph codes with no English glyph %s in %r' % ([hex(t) for t in stray], text))
    return out


def english_block(data, regs, bid, tl, names, codes, stats):
    """The block rebuilt: new scripts, header table of word offsets recomputed."""
    streams = [english_script(scripts.tokens(data, s, e), group_of(bid, i), tl, names, codes, stats)
               for i, (s, e) in enumerate(regs)]
    offs, at = [], len(regs)
    for st in streams:
        offs.append(at)
        at += len(st)
    if at > 0xffff:
        sys.exit('%s: %d words, over the u16 offset table' % (bid, at))
    return struct.pack('<%dH' % len(offs), *offs) + b''.join(struct.pack('<%dH' % len(s), *s) for s in streams)


def script_files(marker=True, base=None):
    """{rel path: new bytes} for every file holding script blocks, plus the marker rows. base: {rel: bytes}
    already edited (the font in MWSET.PAC), used instead of the pristine file."""
    blocks = scripts.blocks()
    order = sorted({b[0] for b in blocks})
    by_file, rows = {}, []
    if not marker:
        tl, names = load_english()
        codes = dk4tbl.load_codes()
        stats = {'english': 0}
    for bid, data, regs in blocks:
        rel, _, entry = bid.partition('#')
        if marker:
            new = block_bytes(data, regs, order.index(bid), rows, bid)
        else:
            new = compact.pack(bid, english_block(data, regs, bid, tl, names, codes, stats))
        by_file.setdefault(rel, []).append((entry, new))
    out = {}
    for rel, parts in by_file.items():
        orig = (base or {}).get(rel) or open(os.path.join(PRISTINE, rel), 'rb').read()
        if parts[0][0] == '':
            out[rel] = parts[0][1]
            continue
        ents = pac.entries(orig)
        items = [(k, orig[o:o + s]) for k, o, s in ents]
        align = next((a for a in (1, 2, 4, 8) if pac.pack(items, a) == orig), None)
        assert align, rel + ': PAC does not repack byte for byte'
        for entry, new in parts:
            k = ents[int(entry)][0]
            items[int(entry)] = (k, pac.lzss_encode(new) if k == 0x1001 else new)
        out[rel] = pac.pack(items, align)
    if not marker:
        print('english: %d Japanese pages translated' % stats['english'])
    return out, rows


# ---- overlays ---------------------------------------------------------------------------------------

# The control-code switch's "advance 8 px" case (0x08 = the English space) in the overlays' own copies:
# `lhu r, -0x3220(..)` (pen x 0x8006cde0) then `addiu r, r, 8`, beside the 0x0c case. Found by scanning every
# file (the EXE's four are in asm/vwf.asm); each word is checked before it is patched.
SPACE_SITES = {'DATA/HEXBIN/HEX.BIN': [0x10fa4], 'DATA/HEXBIN/OPENING.BIN': [0x4b8],
               'DATA/MACBIN2/ENDING.BIN': [0x47d0, 0x5638, 0x5df0]}


def space_patch(data, sites):
    out = bytearray(data)
    for off in sites:
        w = struct.unpack_from('<I', out, off)[0]
        assert w >> 26 == 9 and (w >> 21) & 31 == (w >> 16) & 31 and w & 0xffff == 8, hex(off)
        struct.pack_into('<I', out, off, (w & 0xffff0000) | enfont.SPACE_W)
    return bytes(out)


# Original-game softlock (GitHub #2): in Poe, if Seil turned Rosalind down in M17, Marlene offers to leave only when
# Rosalind's talk state (0x8006cc31) is 1. Lost in battle, she loads as 0xff and the party can never leave. Block only
# on 0, present but not spoken to: `bne v1, v0(=1)` -> `beq v1, zero` at 0x800d01c0 (docs/re/debug.md).
POE = 'DATA/MACBIN/M20.BIN'
POE_PATCH = (0x8748, 0x14620085, 0x10600085)


def poe_patch(data):
    off, old, new = POE_PATCH
    out = bytearray(data)
    assert struct.unpack_from('<I', out, off)[0] == old, hex(off)
    struct.pack_into('<I', out, off, new)
    return bytes(out)


# HEX.BIN's battle-name drawer (file 0x11cc, loaded at 0x800c7a78; docs/re/graphics.md mini-font row) maps game
# kana codes to 8x8 cells. English: a byte table (gfx_make.mini_table(), written at file 0x1284 = 0x800c8cfc, in
# the replaced mapping code) gives the cell of each code 0x32..0x98; other codes (the 0x08 space) draw a blank cell.
# Cells are 16 a row from (104, 200), redrawn by gfx_make.py hex_minifont. The end test < 0x28 becomes < 0x08 so
# the space draws.
MINIFONT_PATCH = (
    (0x13d8, 0x26d60008, [0x26d60006]),  # five columns plus one shadow
    (0x20f8, 0x24c60008, [0x24c60006]),  # left inset, both name paths
    (0x211c, 0x24c60008, [0x24c60006]),
    (0x1464, 0x2c820028, [0x2c820008]),  # loop test must allow spaces as well
    (0x122c, 0x2c820028, [0x2c820008]),  # sltiu v0, a0, 0x28 -> 0x08
    (0x1240, 0x3402006a, [
        0x2483ffce,  # addiu v1, a0, -0x32
        0x2c620067,  # sltiu v0, v1, 0x67
        0x10400005,  # beqz  v0, blank
        0x3c01800d,  # lui   at, 0x800d
        0x00230821,  # addu  at, at, v1
        0x90238cfc,  # lbu   v1, -0x7304(at)  (table 0x800c8cfc)
        0x10000002,  # b     cell
        0x00000000,  # nop
        0x34030000 | gfx_make.MINI_FREE[-1],  # blank: ori v1, zero, BLANK
        0x3062000f,  # cell: andi v0, v1, 0xf
        0x000210c0,  # sll   v0, v0, 3
        0x24520068,  # addiu s2, v0, 0x68     (u)
        0x00031103,  # sra   v0, v1, 4
        0x000210c0,  # sll   v0, v0, 3
        0x245100c8,  # addiu s1, v0, 0xc8     (v)
        0x08032359,  # j     0x800c8d64       (file 0x12ec: draw)
        0x00000000,  # nop
    ]),
)
MINIFONT_TABLE = 0x1284


def minifont_patch(data):
    out = bytearray(data)
    for off, old, words in MINIFONT_PATCH:
        assert struct.unpack_from('<I', out, off)[0] == old, hex(off)
        struct.pack_into('<%dI' % len(words), out, off, *words)
    assert struct.unpack_from('<I', data, 0x1250)[0] == 0x08032359  # the original's own jump to the draw code
    table = gfx_make.mini_table()
    assert len(table) == 0x67 and MINIFONT_TABLE + len(table) <= 0x12ec
    out[MINIFONT_TABLE:MINIFONT_TABLE + len(table)] = table
    return bytes(out)


# ---- EXE --------------------------------------------------------------------------------------------

CARD = 0xb8048


def card_titles():
    for hero in ('Kakeru', 'Eto'):
        for color in ('Red', 'Yellow', 'Green'):
            title = f'Dragon Knight 4 {hero} {color}'
            full = ''.join('　' if c == ' ' else chr(ord(c) + 0xfee0) for c in title)
            raw = full.encode('shift_jis')
            assert len(raw) <= 62
            yield raw.ljust(64, b'\0')


# Map-battle system menu items (MWSET 429 428 449 447 450), top to bottom; asm/sysmenu.asm centres them on x -78.
SYSMENU_ITEMS = [('STATUS', 'ステータス'), ('SOUND', 'サウンド'), ('RETREAT', '撤[000A]退'), ('ANIM', 'バトルアニメ'),
                 ('END', 'ターン終了')]
SYSMENU_WORDS = {0x8001d104: 0x2410ff8f, 0x8001d138: 0x2402ff96, 0x8001d168: 0x2402ff9d, 0x8001d198: 0x2402ff88,
                 0x8001d1c8: 0x340201c2, 0x8001d1d0: 0xa430f290, 0x8001d1d4: 0x3c018006}


# YES/NO question lines (MWSET 466 467 470 469): `addiu v0, zero, x` with x = centre - 7 * (JP glyphs, 14 px each).
# armips() keeps each JP centre and subtracts half the English VWF width (and the 2 px trailing-gap nudge).
QUESTION_SITES = {0x80017680: ('撤退しますか？', -48), 0x800176ec: ('出撃しますか？', -48),
                  0x80017758: ('よろしいですか？', -55), 0x800177d4: ('誰を呼びますか？', -44)}


def armips(exe_path):
    widths = os.path.join(os.path.dirname(exe_path), 'widths.bin')
    with open(widths, 'wb') as f:
        f.write(enfont.widths())
    exe = [p for p in (os.path.join(ROOT, 'tools', 'armips', 'armips.exe'),) if os.path.exists(p)]
    if not exe:
        sys.exit('missing tools/armips/armips.exe (fetch_emu.py armips)')
    fwd = lambda p: os.path.abspath(p).replace('\\', '/')  # noqa: E731  armips parses \ as an escape
    tl = load_english()[0]
    sysx = []
    for name, jp in SYSMENU_ITEMS:
        en = re.sub(r'\[[0-9A-F]{4}\]', '', tl[jp])
        # 80, not the original 78: the VWF advance counts a trailing gap and the left bearing (inkbox-measured)
        sysx += ['-equ', 'SYSX_' + name, str(80 + entext.width(en) // 2)]
    r = subprocess.run([exe[0], 'main.asm', '-strequ', 'EXE', fwd(exe_path), '-strequ', 'WIDTHS',
                        fwd(widths), '-equ', 'SPACE_W', str(enfont.SPACE_W), *sysx, '-erroronwarning'], cwd=os.path.join(ROOT, 'asm'),
                       capture_output=True, text=True)
    if r.returncode:
        sys.exit('armips failed:\n' + r.stdout + r.stderr)


def centre_patch(exe_path):
    """Before armips: the words asm/sysmenu.asm overwrites are the original ones. Then the YES/NO lines' x."""
    with open(exe_path, 'rb') as f:
        code = f.read()
    for addr, word in SYSMENU_WORDS.items():
        assert struct.unpack_from('<I', code, addr - 0x8000f800)[0] == word, hex(addr)
    tl = load_english()[0]
    with open(exe_path, 'r+b') as f:
        for addr, (jp, old) in QUESTION_SITES.items():
            f.seek(addr - 0x8000f800)
            assert struct.unpack('<I', f.read(4))[0] == 0x24020000 | old & 0xffff, hex(addr)
            new = old + 7 * len(jp) - 2 - entext.width(re.sub(r'\[[0-9A-F]{4}\]', '', tl[jp])) // 2
            f.seek(addr - 0x8000f800)
            f.write(struct.pack('<I', 0x24020000 | new & 0xffff))


def relocate(layout, sizes):
    """{rel: new lba} for each file that needs more sectors than it had: moved past the last sector of the
    disc, its <file offs> in the dumpsxiso layout rewritten (mkpsxiso honours offs)."""
    disc = isols.files(DISC)
    # past the last file and the layout's closing <dummy sectors="150"> (docs/re/files.md)
    end = max(lba + -(-size // SECTOR) for lba, size in disc.values()) + 150
    want = {rel: lba for rel, (lba, _) in disc.items()}  # a reused layout holds the last build's moves: reset all
    moved = {}
    for rel, (old, new) in sorted(sizes.items()):
        if -(-new // SECTOR) > -(-old // SECTOR):
            moved[rel] = want[rel] = end
            end += -(-new // SECTOR)

    def offs(m):
        rel = m.group(2)
        return m.group(1) + str(want.get(rel, m.group(3))) + '"'
    xml = re.sub(r'(<file [^>]*source="files/([^"]+)"[^>]*offs=")(\d+)"', offs, open(layout, encoding='utf-8').read())
    open(layout, 'w', encoding='utf-8', newline='\n').write(xml)
    return moved


def fix_table(exe_path, sizes, moved=None):
    """Point the EXE file table at each changed file's new size ({rel: (old, new)}) and new lba ({rel: lba})."""
    disc = isols.files(DISC)
    exe = bytearray(open(exe_path, 'rb').read())
    moved = moved or {}
    for rel, (old, new) in sizes.items():
        lba = disc[rel][0]
        if -(-new // SECTOR) > -(-old // SECTOR) and rel not in moved:
            sys.exit('%s grew from %d to %d bytes: more sectors, needs relocation' % (rel, old, new))
        hit = 0
        for i in range(filetable.TABLE, filetable.END, 8):
            if struct.unpack_from('<II', exe, i) == (lba, old):
                struct.pack_into('<II', exe, i, moved.get(rel, lba), new)
                hit += 1
        if not hit:
            sys.exit('%s (lba %d, %d bytes) is not in the EXE file table' % (rel, lba, old))
    open(exe_path, 'wb').write(exe)


MARKER_TSV = os.path.join(ROOT, 'work', 'text', 'marker.tsv')


def write_marker(rows):
    """work/text/marker.tsv: id, group, jp (\\n for breaks), en (empty) - boxes.py's TEXT.tsv."""
    os.makedirs(os.path.dirname(MARKER_TSV), exist_ok=True)
    codes = dk4tbl.load_codes()
    with open(MARKER_TSV, 'w', encoding='utf-8', newline='\n') as f:
        for pid, grp, jp in rows:
            f.write('%s\t%s\t%s\t\n' % (pid, grp, dk4tbl.decode(jp, codes).replace('\n', '\\n')))


def check_load(rel, data):
    """Sector-rounded CD destinations and first live neighbouring buffers, docs/re/files.md."""
    if rel.endswith('.BIN'):
        return  # same-length overlay writes
    if rel.startswith('DATA/BTLE7A/BTLEND'):
        assert len(data) == len(open(os.path.join(PRISTINE, rel), 'rb').read()), rel
        return  # credit pages: fixed 24-sector chunks, gfx.pac_edit keeps each one in place
    if rel.startswith('DATA/BTLP'):
        assert pac.entries(data)[-1][2] - 8 <= 0x4000
        return  # attacks.patch also verifies no additional sectors are read
    if rel.startswith(('DATA/HEX1/', 'DATA/HEX2/')):
        limit = 322 * SECTOR  # largest stock load (HEX24A), same destination and loader
    elif '/SHIN' in rel:
        limit = 0x148000 - 0x110000
        assert all(s <= 0x1000 for _, _, s in pac.entries(data)), rel
    elif rel.startswith(('DATA/MAT1/', 'DATA/MAT2/')):
        limit = 0x16a000 - 0x110000
    elif rel == 'DATA/ETC/OPEN.DAT':
        limit = 0xec000 - 0xdc000
    else:
        limit = {'DATA/ETC/TITLE.PAC': 54, MWSET: 42}[rel] * SECTOR
    assert (len(data) + SECTOR - 1) // SECTOR * SECTOR <= limit, (rel, len(data), limit)


def apply(tree, marker=True):
    """Write every edited file into tree (a dumpsxiso files/ dir). Returns the marker rows."""
    def orig(rel):
        return open(os.path.join(PRISTINE, rel), 'rb').read()

    edits = {MWSET: font_pac(orig(MWSET))}
    for rel, sites in SPACE_SITES.items():
        edits[rel] = space_patch(orig(rel), sites)
    edits['DATA/HEXBIN/HEX.BIN'] = minifont_patch(edits['DATA/HEXBIN/HEX.BIN'])
    if not marker:
        ending = 'DATA/MACBIN2/ENDING.BIN'
        patch = bytearray(edits[ending])
        assert patch[0x5568:0x5570] == bytes.fromhex('4010020021104600')
        struct.pack_into('<II', patch, 0x5568, 0x08004ba4, 0x03e0d821)
        edits[ending] = bytes(patch)
        edits[POE] = poe_patch(orig(POE))
        for rel, patched, _ in attacks.files(PRISTINE, load_english()[0]):
            edits[rel] = patched
        edits = gfx.files(edits)  # redrawn graphics text (gfx/index.tsv)
    files, rows = script_files(marker, edits)
    edits.update(files)
    sizes = {}
    for rel, data in edits.items():
        check_load(rel, data)
        old = len(orig(rel))
        if len(data) != old:
            sizes[rel] = (old, len(data))
        with open(os.path.join(tree, rel), 'wb') as f:
            f.write(data)
    if not marker:  # prologue movie captions (tools/fmv.py): same size, over the freshly extracted original
        movie = os.path.join(tree, 'DATA', 'ETC', 'LOGO.STR')
        data = fmv.patched(movie)
        with open(movie, 'wb') as f:
            f.write(data)
    exe_path = os.path.join(tree, EXE)
    shutil.copyfile(os.path.join(PRISTINE, EXE), exe_path)
    centre_patch(exe_path)
    armips(exe_path)
    if not marker:
        with open(exe_path, 'r+b') as f:
            f.seek(CARD)
            f.write(b''.join(card_titles()))
    moved = relocate(os.path.join(os.path.dirname(tree.rstrip('/\\')), 'layout.xml'), sizes)
    fix_table(exe_path, sizes, moved)
    if moved:
        print('relocated past the end of the disc: %s' % ', '.join('%s@%d' % kv for kv in sorted(moved.items())))
    write_marker(rows)
    print('insert: %d files edited, %d grew or shrank, %d marker pages' % (len(edits) + 1, len(sizes), len(rows)))
    return rows
