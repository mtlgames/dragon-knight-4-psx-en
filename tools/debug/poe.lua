-- GitHub #2: can the party leave Poe? Append to warp.lua with SCENE='m20', SETTLE=9000, --frames 12000.
--   KISS=1  Seil turned Rosalind down in M17 (story flag 0x400 at 0x8005EC34)
--   DEAD=1  Rosalind's status is 0xFF (lost in battle) when the town loads
--   TALK    town talk ids to run in order: 31 Marlene, 13 Natasha, 21 Rosalind
--   TAIL=N  play on for N frames after the end (Poe is story step 18, the next chapter 19)
-- Logs every script the town shows, then "POE DEPART" once Marlene offered the choice and the party left, or
-- "POE STUCK" when the talks ran out; stops the run soon after either.
local START = 4500  -- the town is loaded by about frame 3240, then Eto's arrival speech
local ram = PCSX.getMemPtr()
local function u8(a) return ram[a % 0x200000] end
local function poke(a, v) ram[a % 0x200000] = v end
local FLAGS, SCRIPT, TALKING, ROSALIND = 0x8005EC34, 0x8005ED40, 0x8006E010, 0x8006C997
local STATE_ROSALIND, STATE_MARLENE, LEAVE = 0x8006CC31, 0x8006CCD1, 0x8006DE78
local queue, at, busy, shown, ended = TALK or { 31, 31, 31, 13, 31, 31 }, 0, false, nil, nil

L.on_frame(function(n)
  if n < 2700 then return end
  if ended then
    if n % 12 == 0 and TAIL then L.press("circle", 4) end
    if n == ended + (TAIL or 90) then L.log("POE END story step " .. u8(0x8009F4AC)); L.stop() end
    return
  end
  if at == 0 then  -- until the first talk the town may still be loading
    poke(FLAGS + 1, (u8(FLAGS + 1) - u8(FLAGS + 1) % 8) + (KISS and 4 or 0))
    if DEAD then poke(ROSALIND, 0xFF) end
  end
  if n < START then
    if n > 3000 and n % 12 == 0 then L.press("circle", 4) end
    return
  end
  local id = u8(SCRIPT)
  if busy and id ~= shown then
    shown = id
    L.log(string.format("POE frame %d talk %d script %d rosalind %d marlene %d", n, queue[at], id,
      u8(STATE_ROSALIND), u8(STATE_MARLENE)))
  end
  if at > 0 and u8(LEAVE) ~= 0 then
    ended = n
    L.log("POE DEPART frame " .. n)
  elseif busy and u8(TALKING) == 0 then
    busy = false
  elseif busy then
    if n % 12 == 0 then L.press("circle", 4) end
  elseif n % 30 == 0 then
    at = at + 1
    if not queue[at] then ended = n; L.log("POE STUCK frame " .. n); return end
    busy, shown = true, nil
    poke(SCRIPT, 0xFE)
    poke(TALKING, 0x80 + queue[at])
  end
end)
