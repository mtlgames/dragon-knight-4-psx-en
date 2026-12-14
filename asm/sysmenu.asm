; Map-battle system menu (Status / Sound / Retreat / Battle Animation / End Turn). The original centres each item
; on pen x = -78 with a hard-coded x = -78 - 7 * (JP glyphs); insert.py passes SYSX_* = 78 + English VWF width / 2.
.org 0x8001d104
    addiu s0, zero, -SYSX_STATUS
.org 0x8001d138
    addiu v0, zero, -SYSX_SOUND
.org 0x8001d168
    addiu v0, zero, -SYSX_RETREAT
.org 0x8001d198
    addiu v0, zero, -SYSX_ANIM
; End Turn shared s0 with Status: give it its own x (the second and third lui at were redundant)
.org 0x8001d1c8
    addiu v0, zero, -SYSX_END
    lui at, 0x8006
    sh v0, -0xd70(at)
    ori v0, zero, 0x1c2
    sh zero, -0xd6c(at)
    nop
    sw v0, -0x12c0(at)
