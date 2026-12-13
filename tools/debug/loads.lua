-- Append to warp.lua with --debugger to see file table index, destination and caller.
L.on_exec(0x8007bf58, function()
  local r = PCSX.getRegisters().GPR.n
  L.log(string.format("LOAD %d %08x %08x f%d", r.a0 % 65536, r.a1, r.ra, L.frame))
end)
