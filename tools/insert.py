"""Apply the English (or marker) edits to an extracted disc tree before build.py repacks it.

Every edited file is rebuilt from the pristine copy in work/extract/files, so a build never stacks edits.
Steps: font page 832 (tools/enfont.py) into DATA/ETC/MWSET.PAC, script blocks (marker text for now),
asm/main.asm into the EXE (armips), then the EXE file table's size for every file whose size changed.
Files keep their LBA: one that would need more sectors stops the build.

Marker text (phase 5): every glyph token 0x20-0x5ff of a script is replaced in place, page by page
(a page = the glyphs between two {p} waits), by "<id> " + filler, where id = <block>.<script>.<page>
(block = row order of the block in script/index.tsv's file order).  Commands, line breaks and waits stay
where they are, so every script keeps its byte length.  work/text/marker.tsv lists id, group, jp page.
"""
import os
import shutil
import struct
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import dk4tbl  # noqa: E402
import enfont  # noqa: E402
import filetable  # noqa: E402
import isols  # noqa: E402
import pac  # noqa: E402
import scripts  # noqa: E402

PRISTINE = os.path.join(ROOT, 'work', 'extract', 'files')
DISC = os.path.join(ROOT, 'rom', 'Dragon Knight 4 (Japan).bin')
EXE = 'SLPS_006.64'
MWSET = 'DATA/ETC/MWSET.PAC'
FILLER = 'The quick brown fox jumps over the lazy dog. '
SECTOR = 2048


def group_of(bid):
    """The box a block's text is drawn in (docs/boxes.tsv)."""
    if bid.startswith('DATA/ETC/OPEN.DAT'):
        return 'opening'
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
        new, pages = marker_tokens(toks, '%s.%d' % (sid_prefix, i))
        out[s:e] = struct.pack('<%dH' % len(new), *new)
        for pid, jp in pages:
            rows.append((pid, group_of(bid), jp))
    assert len(out) == len(data)
    return bytes(out)


def script_files():
    """{rel path: new bytes} for every file holding script blocks, plus the marker rows."""
    blocks = scripts.blocks()
    order = sorted({b[0] for b in blocks})
    by_file, rows = {}, []
    for bid, data, regs in blocks:
        rel, _, entry = bid.partition('#')
        new = block_bytes(data, regs, order.index(bid), rows, bid)
        by_file.setdefault(rel, []).append((entry, new))
    out = {}
    for rel, parts in by_file.items():
        orig = open(os.path.join(PRISTINE, rel), 'rb').read()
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


# ---- EXE --------------------------------------------------------------------------------------------

def armips(exe_path):
    widths = os.path.join(ROOT, 'work', 'build', 'widths.bin')
    with open(widths, 'wb') as f:
        f.write(enfont.widths())
    exe = [p for p in (os.path.join(ROOT, 'tools', 'armips', 'armips.exe'),) if os.path.exists(p)]
    if not exe:
        sys.exit('missing tools/armips/armips.exe (fetch_emu.py armips)')
    fwd = lambda p: os.path.abspath(p).replace('\\', '/')  # noqa: E731  armips parses \ as an escape
    r = subprocess.run([exe[0], 'main.asm', '-strequ', 'EXE', fwd(exe_path), '-strequ', 'WIDTHS',
                        fwd(widths), '-equ', 'SPACE_W', str(enfont.SPACE_W), '-erroronwarning'], cwd=os.path.join(ROOT, 'asm'),
                       capture_output=True, text=True)
    if r.returncode:
        sys.exit('armips failed:\n' + r.stdout + r.stderr)


def fix_table(exe_path, sizes):
    """Point the EXE file table's size at each changed file's new size ({rel: (old, new)})."""
    disc = isols.files(DISC)
    exe = bytearray(open(exe_path, 'rb').read())
    for rel, (old, new) in sizes.items():
        lba = disc[rel][0]
        if -(-new // SECTOR) > -(-old // SECTOR):
            sys.exit('%s grew from %d to %d bytes: more sectors, needs relocation' % (rel, old, new))
        hit = 0
        for i in range(filetable.TABLE, filetable.END, 8):
            if struct.unpack_from('<II', exe, i) == (lba, old):
                struct.pack_into('<I', exe, i + 4, new)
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


def apply(tree, marker=True):
    """Write every edited file into tree (a dumpsxiso files/ dir). Returns the marker rows."""
    def orig(rel):
        return open(os.path.join(PRISTINE, rel), 'rb').read()

    edits = {MWSET: font_pac(orig(MWSET))}
    for rel, sites in SPACE_SITES.items():
        edits[rel] = space_patch(orig(rel), sites)
    rows = []
    if marker:
        files, rows = script_files()
        edits.update(files)
    sizes = {}
    for rel, data in edits.items():
        old = len(orig(rel))
        if len(data) != old:
            sizes[rel] = (old, len(data))
        with open(os.path.join(tree, rel), 'wb') as f:
            f.write(data)
    exe_path = os.path.join(tree, EXE)
    shutil.copyfile(os.path.join(PRISTINE, EXE), exe_path)
    armips(exe_path)
    fix_table(exe_path, sizes)
    write_marker(rows)
    print('insert: %d files edited, %d grew or shrank, %d marker pages' % (len(edits) + 1, len(sizes), len(rows)))
    return rows
