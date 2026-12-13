"""Side-view battle announcements in the AA00 MIPS overlays (not the menu lists)."""
import struct
import re

import enfont
import pac

# Variants and names not present in the MWSET dialogue table.
EXTRA = {
    'ファイナルスピン': 'Final Spin', '星烈剣': 'Starblade', 'ラブリーローズ': 'Lovely Rose',
    '水乱剣': 'Turbulent Water Sword', '光の矢': 'Light Arrow', '雷の矢': 'Thunder Arrow',
    'ウイングソード': 'Wing Sword', 'ムーンサルト': 'Moonsault', 'ヒートレイソード': 'Heat Ray Sword',
    'すーぱーでらっくすたいほうＸ': 'Super Deluxe Cannon X', 'グランドファイヤー': 'Grand Fire',
    'ファイヤードラゴン': 'Fire Dragon', 'サンダーブレード': 'Thunder Blade',
    'つうじょうこうげき': 'Normal Attack', '地の書': 'Book of Earth', '雷の書': 'Book of Thunder',
    '滅の書': 'Book of Destruction', '七星降臨': 'Seven Stars Descend', '聖光爆裂': 'Burst of Holy Light',
    '魔神滅殺': 'Demon God Slayer', 'ヴィバーショット': 'Wyver Shot',
}


def patch(data, translations):
    entries = pac.entries(data)
    if not entries or entries[-1][0] != 0xaa00:
        return data, []
    _, start, size = entries[-1]
    assert start + size == len(data)
    base = start + 8  # runtime 801e8000
    out = bytearray(data)
    rows = []
    for pc in range(base + 4, len(data) - 3, 4):
        lui, add = struct.unpack_from('<II', data, pc - 4)
        if add == 0xa4225538 and lui == 0x3c01800b:
            # Drop Japanese line splits. Even the longest English name fits one line.
            struct.pack_into('<I', out, pc, 0xa4205538)
        if lui != 0x3c05801f or add >> 16 != 0x24a5 or not 0x8000 <= add & 0xffff < 0x8400:
            continue
        addr = base + (add & 0x7fff)
        raw = data[addr:addr + 80].partition(b'\0')[0]
        if not re.fullmatch(rb'(?:[\x81-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc])+', raw):
            continue
        jp = raw.decode('cp932')
        en = EXTRA.get(jp) or translations[jp]
        assert len(en) <= 39 and en.isascii(), (jp, en)
        # Copy by the original strcpy. Zero is the terminator, spaces need a blank sprite.
        encoded = bytes(enfont.CHARS[c if c != ' ' else '\u00a0'] for c in en)
        assert 0 not in encoded
        out[addr:addr + len(raw)] = bytes(len(raw))
        struct.pack_into('<H', out, pc, 0x8000 + len(out) - base)
        out.extend(encoded + b'\0')
        rows.append((pc, jp, en))
    out.extend(bytes((base - len(out)) % 4))
    assert len(out) - base <= 0x4000 and (len(out) + 2047) // 2048 == (len(data) + 2047) // 2048
    struct.pack_into('<I', out, 12 * (len(entries) - 1) + 6, len(out) - start)
    return bytes(out), rows


def files(source, tl):
    from pathlib import Path
    count = 0
    for p in sorted(Path(source).glob('DATA/BTLP*/BTLP*.PAC')):
        rel = p.relative_to(source).as_posix()
        data, rows = patch(p.read_bytes(), tl)
        if rows:
            count += len(rows)
            yield rel, data, rows
    assert count == 98, count
