-- String viewer: draw any script string in the game's own dialogue box, by writing it over the opening's first line.
--   emu.py ROM --out work/qa/view --script tools/debug/warp.lua --script tools/debug/view.lua
--     --var "SCENE='opening'" --var "VIEW='DATA/ETC/OPEN.DAT:1ee'" --var "SETTLE=300" --frames 9000 ; see final.png
--   VIEW = file under work/extract/files : hex byte offset of the string's first u16 code; copied up to its wait
--   (0002). String id = file:offset until phase 4 names them. Lua 5.1.
-- shortcut: the box is 3 lines and only the first box is shown; page long strings by giving each page's offset.
local FIRST = 0x18  -- OPEN.DAT offset of the first line drawn
local function read(path)
  local f = assert(io.open(ROOT .. "work/extract/files/" .. path, "rb"), "view.lua: no file " .. path)
  local data = f:read("*a")
  f:close()
  return data
end

local path, off = VIEW:match("^(.+):(%x+)$")
local src = read(path)
off = tonumber(off, 16)
local out = {}
for i = off + 1, off + 400, 2 do
  local two = src:sub(i, i + 1)
  if #two < 2 or two == "\2\0" then break end
  out[#out + 1] = two
end
out = table.concat(out) .. "\2\0\1\0"  -- wait for a button, as the original line ends

local anchor = read("DATA/ETC/OPEN.DAT"):sub(FIRST + 1, FIRST + 32)
local done
L.on_frame(function(n)
  -- the overlay has loaded OPEN.DAT but not drawn it yet (first glyph ~3400)
  if done or n < 3250 or n % 10 ~= 0 then return end
  local ffi = require("ffi")
  local at = ffi.string(PCSX.getMemPtr(), 0x200000):find(anchor, 1, true)
  if at then
    ffi.copy(PCSX.getMemPtr() + at - 1, out, #out)
    done = true
    L.log(string.format("VIEW %s at RAM %x, frame %d", VIEW, at - 1, n))
  end
end)
