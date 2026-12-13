-- String viewer: draw any script string in the game's own dialogue box, by writing it over the opening's first line.
--   emu.py ROM --out work/qa/view --script tools/debug/warp.lua --script tools/debug/view.lua
--     --var "SCENE='opening'" --var "VIEW='DATA/ETC/OPEN.DAT:1ee'" --var "SETTLE=300" --frames 9000 ; see final.png
--   VIEW = hex:<u16 LE tokens> (tools/entext.py --hex), or file under FILES : hex byte offset of the string's first u16 code; copied up to its wait
--   (0002). String id = file:offset until phase 4 names them. Lua 5.1.
-- shortcut: the box is 3 lines and only the first box is shown; page long strings by giving each page's offset.
local FIRST = 0x18  -- OPEN.DAT offset of the first line drawn
local function read(path)
  -- FILES: the tree the booted image was built from (work/build/files for build/dk4_en.cue)
  local f = assert(io.open(ROOT .. (FILES or "work/extract/files") .. "/" .. path, "rb"), "view.lua: no file " .. path)
  local data = f:read("*a")
  f:close()
  return data
end

local out = {}
local hex = VIEW:match("^hex:(%x+)$")  -- raw u16 LE tokens, e.g. from tools/entext.py --hex
if hex then
  for i = 1, #hex, 2 do out[#out + 1] = string.char(tonumber(hex:sub(i, i + 1), 16)) end
else
  local path, off = VIEW:match("^(.+):(%x+)$")
  local src = read(path)
  off = tonumber(off, 16)
  for i = off + 1, off + 400, 2 do
    local two = src:sub(i, i + 1)
    if #two < 2 or two == "\2\0" then break end
    out[#out + 1] = two
  end
end
out = table.concat(out) .. "\2\0\1\0"  -- wait for a button, as the original line ends

-- TARGET = "file:hex offset" of the line to draw over (default the opening's first line); AFTER = first frame to
-- look for it in RAM. Any other box: warp to its scene and give the offset of a line it shows first
-- (e.g. TARGET='DATA/HEX1/HEX00A.PAC:<off>' for h00's opening box). Bytes after the line are overwritten too.
local tpath, toff = (TARGET or ("DATA/ETC/OPEN.DAT:" .. string.format("%x", FIRST))):match("^(.+):(%x+)$")
toff = tonumber(toff, 16)
local anchor = read(tpath):sub(toff + 1, toff + 32)
local done
L.on_frame(function(n)
  -- the overlay has loaded OPEN.DAT but not drawn it yet (first glyph ~3400)
  if done or n < (AFTER or 3250) or n % 10 ~= 0 then return end
  local ffi = require("ffi")
  local at = ffi.string(PCSX.getMemPtr(), 0x200000):find(anchor, 1, true)
  if at then
    ffi.copy(PCSX.getMemPtr() + at - 1, out, #out)
    done = true
    L.log(string.format("VIEW %s at RAM %x, frame %d", VIEW, at - 1, n))
  end
end)
