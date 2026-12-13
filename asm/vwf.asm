; VWF for the dialogue dispatcher's small-font codes 0x20-0x9f (docs/re/text.md, docs/re/vwf.md).
; Replaces the glyph routine at 0x80013cd8 and the unreferenced routine after it (0x80013de4, no jal or
; pointer to it in the EXE or any file): same sprite setup and cell maths as the original, then the pen
; advance becomes WIDTHS[code-0x20] instead of the cell width 12.  Assemble: armips asm/main.asm
; (main.asm opens the EXE); WIDTHS comes from tools/enfont.py via build.py (work/build/widths.bin).

; Space = control 0x0008 ("advance 8 px", unused by English otherwise) narrowed to the font's space width,
; so spaces cost no glyph sprite (a page draws at most 90 glyphs, docs/re/vwf.md).
; Four copies of the control-code switch (town, map battle, ...) each have the 0x08 case.
.org 0x80011f24
    addiu   v0, v0, SPACE_W
.org 0x80012254
    addiu   v0, v0, SPACE_W
.org 0x800135a4
    addiu   v0, v0, SPACE_W
.org 0x800137dc
    addiu   v0, v0, SPACE_W

.org 0x80013cd8
.area 0x80013e8c-0x80013cd8, 0
vwf_small:                                 ; a0 = code 0x20..0x9f
    addiu   sp, sp, -0x18
    sw      ra, 0x10(sp)
    sw      s0, 0x14(sp)
    addiu   s0, a0, -0x20                  ; n
    ori     t0, zero, 21
    divu    s0, t0                         ; lo = row, hi = column
    ; sprite slot = 0xbe - (b73158 + b5ec88 + b5d290), 36 bytes each at 0x80090bf4 (+0x0c / +0x12 here)
    lui     t1, hi(0x80073158)
    lbu     v1, lo(0x80073158)(t1)
    lui     t2, hi(0x8005ec88)
    lbu     v0, lo(0x8005ec88)(t2)
    lui     t3, hi(0x8005d290)
    lbu     t4, lo(0x8005d290)(t3)
    addu    v1, v1, v0
    addu    v1, v1, t4
    ori     v0, zero, 0xbe
    subu    v0, v0, v1
    sll     v1, v0, 3
    addu    v1, v1, v0
    sll     v1, v1, 2                      ; slot * 36
    lui     at, hi(0x80090c00)
    addu    at, at, v1
    ori     v0, zero, 0xd
    sh      v0, lo(0x80090c00)(at)
    lw      v0, lo(0x8005d294)(t3)         ; clut base
    nop
    addiu   v0, v0, 0x1e0
    sh      v0, lo(0x80090c06)(at)
    mflo    t0                             ; row
    mfhi    t1                             ; column
    sll     a2, t1, 2
    sll     t1, t1, 3
    addu    a2, a2, t1                     ; u = column * 12
    sll     a3, t0, 4                      ; v = row * 16
    lui     at, hi(0x80072884)
    sh      a2, lo(0x80072884)(at)
    lui     at, hi(0x8006fa44)
    sh      a3, lo(0x8006fa44)(at)
    ori     a0, zero, 12
    jal     0x80013f2c                     ; sprite (w, h, u, v); pen += 12
    ori     a1, zero, 16
    la      t0, vwf_widths
    addu    t0, t0, s0
    lbu     t1, 0(t0)
    lui     t2, hi(0x8006cde0)
    lhu     v0, lo(0x8006cde0)(t2)
    nop
    addiu   v0, v0, -12
    addu    v0, v0, t1
    sh      v0, lo(0x8006cde0)(t2)
    lw      ra, 0x10(sp)
    lw      s0, 0x14(sp)
    jr      ra
    addiu   sp, sp, 0x18
vwf_widths:                                ; (armips names are case-blind: not "widths", that is the WIDTHS equ)
    .incbin WIDTHS
.endarea
