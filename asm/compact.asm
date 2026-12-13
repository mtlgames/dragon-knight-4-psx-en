; Five copies of the stream lookup share one implementation. Entry addresses
; in the original jump table stay fixed. k0/k1 are volatile on the PSX.
.org 0x80011e34
    j direct_text
    move k1, ra
.org 0x800193b8
    j menu_text
    move k1, ra

.org 0x80012dfc
.area 0x44, 0
    lui a0, 0x801e
    j lookup
    ori v1, zero, 0x80
lookup:
    lui v0, 0x8006
    lw v0, -0x12c0(v0)
    ori a0, a0, 0xc000
    addu v0, v0, a0
    lui at, 0x8007
    sw v0, -0x1ff4(at)
    sb v1, -0x1b4(at)
    lhu v0, 0(v0)
    move k1, ra
    jal expand
    move k0, a0
    j store_text
    move ra, k1
.endarea
.org 0x80012e40
.area 0x44, 0
    lui a0, 0x801d
    j lookup
    ori v1, zero, 0x80
store_text:
    lui at, 0x8007
    jr ra
    sw v0, -0x5ac(at)
direct_text:
    jal expand
    move k0, a0
    move s0, v0
    j 0x80011e3c
    move ra, k1
menu_text:
    jal expand
    move k0, v1
    j 0x800193c0
    move ra, k1
.endarea
.org 0x80012e84
.area 0x44, 0
    lui a0, 0x801e
    j lookup
    ori v1, zero, 0x30
ending_text:                        ; ENDING.BIN + 0x5568 jumps to 80012e90
    jal expand
    move k0, a2
    j 0x800ccfe8
    move ra, k1
expand:
    srl at, v0, 15
    andi v0, v0, 0x7fff
    sll v0, v0, 1
    bnez at, packed
    addu v0, v0, k0
    jr ra
    nop
packed:
    j unpack_start
    addiu sp, sp, -8
.endarea
.org 0x80012ec8
.area 0x44, 0
    lui a0, 0x801d
    j lookup
    ori v1, zero, 0x30
unpack_start:
    sw t0, 0(sp)
    sw t1, 4(sp)
    lbu t0, 0(v0)
    addiu k0, v0, 1
    sll t0, t0, 8
    lui v0, 0x801e
    or v0, v0, t0
    move t0, v0
next_byte:
    lbu at, 0(k0)
    nop
    sltiu t1, at, 0xff
    bnez t1, emit
    addiu k0, k0, 1
    j escaped
.endarea
.org 0x80012f0c
.area 0x44, 0
    nop                             ; delay slot of j escaped
    lui a0, 0x801d
    j lookup
    ori v1, zero, 0xfe
escaped:
    lbu t1, 1(k0)
    lbu at, 0(k0)
    sll t1, t1, 8
    or at, at, t1
    addiu k0, k0, 2
emit:
    sh at, 0(t0)
    bnez at, next_byte
    addiu t0, t0, 2
    lw t0, 0(sp)
    lw t1, 4(sp)
    jr ra
    addiu sp, sp, 8
.endarea
