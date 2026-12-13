-- Append to warp.lua with SCENE='h09', SETTLE=3600. Stress the real unit plate.
local ffi = require('ffi')
L.on_frame(function(n)
  if n == 2500 then
    local offsets = ffi.cast('uint16_t*', PCSX.getMemPtr() + 0x1ec000)
    assert(offsets[0] == 551)
    offsets[0] = offsets[UNIT or 152]
  end
  if n >= 5040 and n < 6200 and (n-5040)%68 == 0 then L.press('circle',8) end
end)
