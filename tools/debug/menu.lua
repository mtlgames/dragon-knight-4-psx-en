-- Point the notebook menu's instruction at any MWSET row, including compact entries.
-- emu.py ... --script tools/debug/menu.lua --var MENU=520 --frames 3800
local ffi = require('ffi')
L.on_frame(function(n)
  if n == 2500 then
    local offsets = ffi.cast('uint16_t*', PCSX.getMemPtr() + 0x1ec000)
    assert(offsets[0] == 551 and MENU >= 0 and MENU < 551)
    if MENU == 550 then
      -- The developer selector has its own full-height window and initial pen position.
      local call = ffi.cast('uint32_t*', PCSX.getMemPtr() + 0xc5ea8)
      assert(call[0] == 0x0c004731)
      call[0] = 0x0c00817c -- jal 800205f0
    else
      offsets[500] = offsets[MENU]
    end
    L.log(string.format('MWSET %d offset %04x', MENU, offsets[500]))
  end
  if n == 2900 or n == 3108 then L.press('start', 8) end
  if n == 3316 then L.press('down', 8) end
  if n == 3384 then L.press('circle', 8) end
end)
