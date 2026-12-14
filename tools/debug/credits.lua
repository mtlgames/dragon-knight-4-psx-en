-- With warp.lua, SCENE='ending', SETTLE=20000. Skip END_LYM's event and go straight
-- to ENDING.PAC. STAFF=true skips the party epilogue code as well.
local ffi = require('ffi')
local patched
L.on_frame(function(n)
  local code = ffi.cast('uint32_t*', PCSX.getMemPtr())
  if not patched and n > 3200 and code[0xcec28/4] == 0x0c031feb and code[0xcec30/4] == 0x0c032654 then
    code[0xcec28/4] = 0
    code[0xcec30/4] = 0
    if STAFF then
      code[0xced5c/4] = 0
      code[0xced64/4] = 0
      code[0xced6c/4] = 0
    end
    L.log('ENDING.PAC warp f' .. n)
    patched = true
  end
  if patched and n > 4250 and n%38 == 0 then L.press('circle',5) end
end)
