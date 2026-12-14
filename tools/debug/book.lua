-- Title boot -> native save mode. PCSX-Redux receives an isolated card via emu.py.
-- --script tools/debug/book.lua --var STEP=15 --shots 3200,3600,4000,4400,4800,5200 --frames 5600
local ffi = require('ffi')
L.on_frame(function(n)
  local mem = PCSX.getMemPtr()
  if n == 2000 and not LOAD then
    local mode = ffi.cast('uint32_t*', mem + 0xc7040)
    assert(mode[0] == 0x00808021)
    mode[0] = 0x00008021 -- s0=0 selects 800c6c8c, the save path
    mem[0x9f4ac] = STEP or 15
    L.log('SAVE step ' .. tostring(mem[0x9f4ac]))
  end
  if n == 2650 then L.press('start', 8) end
  if n == 3450 then L.press('circle',8) end
  if n == 3750 then L.press('left',8) end
  if n >= 4000 and n <= 5100 and (n-4000)%150 == 0 then L.press('circle',8) end
end)
