-- Debug warp: cold boot to any story step. The game's main loop (0x800239a8) calls EXE table[step]() with the step
-- byte at 0x8009F4AC (tools/steps.py lists the table); writing it while the title waits makes New Game start there.
--   emu.py ROM --out work/qa/warp --script tools/debug/warp.lua --var "SCENE='m05'" --frames 9000 --sheet
--   SCENE: m00..m24 / m01r..m24r (story part of that mission), h00..h31 (its map battle), opening.
--   No breakpoints, so scene_states.py regen runs it as is. Lua 5.1.
local STEP, OVL_PTR, HEX_BASE = 0x8009F4AC, 0x80010484, 0x801F0000
-- step -> {MACBIN name, HEX map number or nil}; from tools/steps.py
local STEPS = {
  [0] = { "opening" }, { "m00" }, { "m01", 0 }, { "m02", 1 }, { "m03", 2 }, { "m04", 3 }, { "m05" }, { "m06", 4 },
  { "m07", 5 }, { "m08", 6 }, { "m09", 7 }, { "m10", 8 }, { "m12" }, { "m14" }, { "m15", 9 }, { "m16", 10 },
  { "m18", 11 }, { "m19", 12 }, { "m20" }, { "m21", 13 }, { "m22", 14 }, { "m23", 15 }, { "m24" },
  { "m01r", 16 }, { "m02r", 17 }, { "m03r", 18 }, { "m04r", 19 }, { "m05r" }, { "m06r", 20 }, { "m07r", 21 },
  { "m08r", 22 }, { "m09r", 23 }, { "m10r", 24 }, { "m12r" }, { "m14r" }, { "m15r", 25 }, { "m17r" },
  { "m18r", 26 }, { "m19r", 27 }, { "m20r" }, { "m21r", 28 }, { "m22r", 29 }, { "m23r", 30 }, { "m24r", 31 },
}
local FILES = ROOT .. "work/extract/files/DATA/"

local ENDING_CALL = 0x800CEBE8  -- the last step's closing call, after it loads ENDING.BIN
local step, file, want
if SCENE == "ending" then step, want, file = 43, "ending", "MACBIN2/ENDING.BIN" end
for n, s in pairs(STEPS) do
  if s[1] == SCENE then
    step, want = n, nil
    if n == 0 then file = "HEXBIN/OPENING.BIN"
    else
      local dir = (n >= 23) and "MACBIN2/" or "MACBIN/"
      file = dir .. s[1]:upper() .. ".BIN"
    end
  elseif s[2] and SCENE == string.format("h%02d", s[2]) then
    step, want = n, "hex"
    file = string.format("%s/H%02d.BIN", s[2] >= 16 and "HEXBIN2" or "HEXBIN", s[2])
  end
end
if not step then error("warp.lua: no scene " .. tostring(SCENE)) end

local f = assert(io.open(FILES .. file, "rb"), "missing " .. file .. " (docs/re/files.md: extract the disc)")
local head = f:read(256)
f:close()

local function ram() return PCSX.getMemPtr() end
local function peek(a) return ram()[a % 0x200000] end
local function loaded()
  local base = HEX_BASE
  if want ~= "hex" then
    base = 0
    for i = 3, 0, -1 do base = base * 256 + peek(OVL_PTR + i) end
  end
  for i = 1, #head do
    if peek(base + i - 1) ~= head:byte(i) then return false end
  end
  return true
end

local function word(a)
  local v = 0
  for i = 3, 0, -1 do v = v * 256 + peek(a + i) end
  return v
end

-- hNN: the mission's town is free-roam, so NOP its wrapper's calls into the town overlay (0x800c8000..) up to the
-- map's own `jal 0x801f....`. The wrapper has not run yet, so no recompiler cache to flush.
local function skip_calls()
  local a = word(0x800103D0 + step * 4)
  while word(a) ~= 0x03E00008 do  -- jr ra
    local w = word(a)
    if math.floor(w / 0x4000000) == 3 then
      local t = 0x80000000 + (w % 0x4000000) * 4
      if want == "hex" and t >= 0x801F0000 then return end
      if t >= 0x800C8000 and t ~= ENDING_CALL then
        for i = 0, 3 do ram()[(a + i) % 0x200000] = 0 end
        L.log(string.format("skip call %x at %x", t, a))
      end
    end
    a = a + 4
  end
end

local reached, last
L.on_frame(function(n)
  if n == 2000 then
    ram()[STEP % 0x200000] = step
    if want then skip_calls() end
    L.log("WARP " .. SCENE .. " step " .. step)
  end
  if not reached then
    if n == 2650 then L.press("start", 6)
    elseif n > 2800 and n % 40 == 0 then L.press("circle", 6) end
    if n > 3000 and n % 60 == 0 and loaded() then
      reached = n
      L.log("reached " .. SCENE .. " frame " .. n)
    end
  elseif n == reached + (SETTLE or 900) then
    L.stop()
  end
  if SCENE_FLAG then
    local ok = reached ~= nil and peek(SCENE_FLAG) == SCENE_VAL
    if ok ~= last then
      L.log((ok and "SCENE_OK " or "SCENE_FAIL ") .. SCENE .. " frame " .. n)
      last = ok
    end
  end
end)
