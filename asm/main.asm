; EXE patches. build.py runs: armips asm/main.asm -strequ EXE <exe path> -strequ WIDTHS <widths.bin> -erroronwarning
.psx
.open EXE, 0x8000f800          ; PS-X EXE: file offset 0x800 = 0x80010000
.include "vwf.asm"
.include "compact.asm"
.include "attacks.asm"
.include "sysmenu.asm"
.close
