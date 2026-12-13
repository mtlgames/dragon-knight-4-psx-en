; Battle name to sprite descriptors. Byte codes select our existing 12x16 Latin cells
; on texture page 832. Use the first 8 pixels, including a blank cell for spaces.
.org 0x800ac1b0
.area 0x28c, 0
    move v0, zero
    ori t2, zero, 21
    ori t3, zero, 8
attack_next:
    lbu t0, 0(a0)
    addiu a0, a0, 1
    beqz t0, attack_done
    addiu t0, t0, -0x20
    divu t0, t2
    mfhi t0
    mflo t1
    sll t0, t0, 2
    sll t4, t0, 1
    addu t0, t0, t4
    sll t1, t1, 4
    sb zero, 0(a1)
    sb t0, 1(a1)
    sb t1, 2(a1)
    sb t3, 3(a1)
    addiu v0, v0, 1
    j attack_next
    addiu a1, a1, 4
attack_done:
    jr ra
    nop
.endarea
; x = 160 + 8*i - 4*count, for one and two line announcements.
.org 0x800ae58c
    sll v0, v0, 3
.org 0x800ae5a0
    sll v1, v1, 2
.org 0x800ae5cc
    sll v0, v1, 3
.org 0x800ae5d4
    sll v1, a3, 2
.org 0x800ae5f8
    sll v1, v1, 3
.org 0x800ae614
    sll v0, v0, 2
