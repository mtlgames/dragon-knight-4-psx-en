-- Log the glyph sprite pool counters every 100 frames from AFTER (docs/re/vwf.md): slot = 0xbe - (a + b + c).
--   emu.py CUE --script tools/debug/warp.lua --script tools/debug/pool.lua --var "SCENE='h00'" --var "AFTER=3500"
local ffi = require("ffi")
L.on_frame(function(n)
  if n < (AFTER or 3000) or n % 100 ~= 0 then return end
  local m = ffi.cast("uint8_t*", PCSX.getMemPtr())
  local a, b, c = m[0x73158], m[0x5ec88], m[0x5d290]
  L.log(string.format("POOL frame %d other %d + %d, glyphs %d, free %d", n, a, b, c, 0xbe - a - b - c))
end)
