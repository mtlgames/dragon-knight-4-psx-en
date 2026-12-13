"""Compact block boundaries, plus a MIPS execution test on hosts with Unicorn."""
import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))

import compact
import insert


def block(length):
    a = [0xa821, 0x35, 0x08, 0x44, 0x45, 0x01, 0x00]
    words = [length, *(length + i * len(a) for i in range(1, length))] + a * length
    return struct.pack(f'<{len(words)}H', *words)


class Limits(unittest.TestCase):
    def test_menu(self):
        source = block(1050)
        packed = compact.pack('MWSET.PAC', source)
        self.assertEqual(compact.unpack('MWSET.PAC', packed), source)
        self.assertLessEqual(len(packed), 0x3800)
        self.assertEqual(packed[447] & 128, 128)

    def test_oversize(self):
        with self.assertRaises(AssertionError):
            compact.pack('MWSET.PAC', block(1800))
        with self.assertRaises(AssertionError):
            insert.check_load('DATA/MAT2/MAT23_A2.PAC', bytes(0x5a001))
        with self.assertRaises(AssertionError):
            insert.check_load('DATA/HEX2/HEX24A.PAC', bytes(322 * 2048 + 1))

    def test_mips(self):
        try:
            import unicorn as u
            from unicorn import mips_const as reg
        except ImportError:
            self.skipTest('optional Unicorn emulator unavailable')
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder) / 'exe'
            p.write_bytes(bytes(0xb8800))
            insert.armips(str(p))
            cpu = u.Uc(u.UC_ARCH_MIPS, u.UC_MODE_MIPS32)
            cpu.mem_map(0, 0x200000)
            cpu.mem_write(0x10000, p.read_bytes()[0x800:])
        cpu.reg_write(reg.UC_MIPS_REG_SP, 0x801fff00)
        cpu.reg_write(reg.UC_MIPS_REG_RA, 0x80010000)
        data = compact.pack('MWSET.PAC', block(1050))
        cpu.mem_write(0x1ec000, data)
        cpu.mem_write(0x5ed40, struct.pack('<I', 446))
        cpu.emu_start(0x80012dfc, 0x80010000, count=500)
        self.assertEqual(cpu.mem_read(0x6fa54, 4), struct.pack('<I', 0x801ef800))
        self.assertEqual(cpu.mem_read(0x1ef800, 14), block(1050)[-14:])
        cpu.mem_write(0x1ec000, bytes([0x32, 0x99, 0x33, 0]))
        cpu.reg_write(reg.UC_MIPS_REG_A0, 0x801ec000)
        cpu.reg_write(reg.UC_MIPS_REG_A1, 0x800b7024)
        cpu.emu_start(0x800ac1b0, 0x80010000, count=500)
        self.assertEqual(cpu.reg_read(reg.UC_MIPS_REG_V0), 3)
        self.assertEqual(cpu.mem_read(0xb7024, 12), bytes([0, 216, 0, 8, 0, 192, 80, 8, 0, 228, 0, 8]))
