-- Dump VRAM to <out>/vram.vram.bin at frame VRAM_AT (tools/tour.py EXTRA 'hex_select'; render: tools/vramshot.py).
L.on_frame(function(n) if n == VRAM_AT then L.dump_ppu("vram") end end)
