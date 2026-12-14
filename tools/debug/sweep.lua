-- Debug-only viewer. Feed the game's instantaneous string renderer page by page
-- in the notebook menu. Record the pointer the engine actually dereferenced.
local ffi = require('ffi')
local data = assert(io.open(ROOT .. SWEEP, 'rb'))
local ram = PCSX.getMemPtr()
local code = ffi.cast('uint32_t*', ram)
local marker = 0xc5ee8
local slot = ffi.cast('uint16_t*', ram + 0x1ec000) + 500
local expected, index, snap, previous, finished
local function load_page()
  local line = data:read('*l')
  if not line then
    finished = true
    return
  end
  local addr, num, proof, hex = line:match('^(%x+)%s+(%d+)%s+(%d)%s+(%x+)')
  expected, index, snap = tonumber(addr,16), tonumber(num), tonumber(proof)
  local bytes = hex:gsub('%x%x',function(pair) return string.char(tonumber(pair,16)) end)
  local pos = expected - 0x80000000
  assert(pos >= 0x1f0000 and pos+#bytes <= 0x1fc000)
  ffi.copy(ram + pos, bytes, #bytes)
  slot[0] = (pos - 0x1ec000)/2
end
L.on_frame(function(n)
  if n == 2500 then
    assert(code[0x11e3c/4] == 0x96020000)
    -- Redirect the first lhu through a pointer logger in the unused tail of the
    -- notebook wait loop. Keep the load delay and resume at the original branch.
    code[0x11e3c/4] = 0x080317b4  -- j 800c5ed0
    code[0x11e40/4] = 0x96020000
    code[0xc5ed0/4] = 0x3c01800c
    code[0xc5ed4/4] = 0xac305ee8
    code[0xc5ed8/4] = 0x08004791  -- j 80011e44
    code[0xc5edc/4] = 0
    -- Refresh the notebook instead of returning to the slot picker.
    code[0xc5eb0/4] = 0x0c008321  -- jal 80020c84
    code[0xc5eb4/4] = 0x34040001
    code[0xc5eb8/4] = 0x0803179c  -- j 800c5e70
    code[0xc5ebc/4] = 0
    code[0x11cdc/4] = 0x2404ffae  -- x=78
    code[0x11e94/4] = 0x2403ffae  -- same x after a newline
    code[0x11ce4/4] = 0x24050018  -- y=144
    code[marker/4] = 0
    load_page()
  end
  if n == 2900 or n == 3108 then L.press('start',8) end
  if n == 3316 then L.press('down',8) end
  if n == 3384 then L.press('circle',8) end
  -- Draw latency drifts from 3 to 5 frames and the page shows for ~2, so a proof page is held
  -- and shot five times; sweep.py keeps the inkiest as f<index>.png.
  if previous and previous.snap == 1 and n >= previous.frame - 4 then
    L.shot(string.format('s%06d_%d.png',previous.index,n-previous.frame+4))
  end
  if previous and n == previous.frame then
    if previous.snap == 1 then load_page() end
    previous = nil
    if finished then L.log('SWEEP END'); L.stop(); return end
  end
  if n < 3384 or finished or previous or code[marker/4] ~= expected then return end
  L.log(string.format('TEXT %08X f%d page %d', code[marker/4], n, index))
  code[marker/4] = 0
  previous = {frame=n+(snap == 1 and 6 or 2),index=index,snap=snap}
  if snap ~= 1 then load_page() end
end)
