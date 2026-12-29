-- stream.lua : creates the shapes of the track near the camera and removes them again far behind it (made by stream.py)
-- The shapes come from extension/stream/*.bin, their materials and pictures from one normal model (STREAMMAT_..), which is always loaded.
-- {file, x0, z0, x1, z1, metres from which it can be seen}
local P = {
--PIECES--
}
local M = {--MATERIALS--}
local AHEAD, BEHIND = 250, 420      -- create this much earlier than it can be seen, remove this much later
local MS = 0.0025                   -- seconds per frame for new shapes at most
local NV, NI = 1024, 8192            -- corners and indices handed over at once
local struct = ac.StructItem.build or ac.StructItem.combine      -- older graphics patches (seen: build 3334) know it as combine
local VB = struct({ f = ac.StructItem.array(ac.StructItem.float(), NV * 11) })
local IB = struct({ i = ac.StructItem.array(ac.StructItem.uint16(), NI) })
local dir = ac.getFolder(ac.FolderID.CurrentTrack) .. '/extension/stream/'
local root = ac.findNodes('trackRoot:yes'):createNode('STREAM', false)
local mats = {}
for i = 1, #M do mats[i] = ac.findMeshes('STREAMMAT_' .. (i - 1)) end
local have, trash = {}, {}          -- piece -> {state, data, next mesh, meshes ..}; meshes waiting to be removed
local slow, gc = 0, 0
local reading, shown, failed, total, frame = 0, 0, 0, 0, 0

local function dist(p, c)
  local dx = math.max(p[2] - c.x, 0, c.x - p[4])
  local dz = math.max(p[3] - c.z, 0, c.z - p[5])
  return math.sqrt(dx * dx + dz * dz)
end

local function fail(i, why)
  failed = failed + 1
  if failed < 6 then ac.warn('stream: ' .. P[i][1] .. ' ' .. tostring(why)) end
  local h = have[i]
  if h and h.list then for _, m in ipairs(h.list) do trash[#trash + 1] = m[1] end end
  have[i] = { state = 'failed' }
end

local function start(i)
  reading = reading + 1
  local h = { state = 'reading' }
  have[i] = h
  io.loadAsync(dir .. P[i][1], function (err, data)
    reading = reading - 1
    if have[i] ~= h then return end
    if err or not data or #data < 8 then return fail(i, err or 'empty') end
    local n, len = data:match('^STRM,(%d+),(%d+)\n')
    if not n then return fail(i, 'not a piece') end
    local first = data:find('\n', 1, true)
    h.data, h.n, h.k, h.list, h.head = data, tonumber(n), 0, {}, {}
    h.base = first + tonumber(len)
    for l in data:sub(first + 1, h.base):gmatch('[^\n]+') do
      local e = {}
      for x in l:gmatch('[^,]+') do e[#e + 1] = tonumber(x) end
      h.head[#h.head + 1] = e      -- material, corners, indices, flags, x, y, z, radius, seen from, seen to, place
    end
    h.state = 'making'
  end)
end

local tangents = true
local function corners(raw, at, n, f)
  for j = 0, n - 1 do
    local r, k = raw[at + j], j * 11
    r.pos.x, r.pos.y, r.pos.z = f[k], f[k + 1], f[k + 2]
    r.normal.x, r.normal.y, r.normal.z = f[k + 3], f[k + 4], f[k + 5]
    r.uv.x, r.uv.y = f[k + 6], f[k + 7]
  end
end
local function tang(raw, at, n, f)
  for j = 0, n - 1 do local r, k = raw[at + j], j * 11 r.tangent.x, r.tangent.y, r.tangent.z = f[k + 8], f[k + 9], f[k + 10] end
end
local function indices(raw, at, n, s) for j = 0, n - 1 do raw[at + j] = s[j] end end
local function block(data, from, len, full)      -- bytes from.. of the file, filled up with zeros
  local s = data:sub(from + 1, from + len)
  return len < full and s .. string.rep('\0', full - len) or s
end

local count = 0
local function make(i, h, budget)      -- creates meshes until the time is used
  local till = os.preciseClock() + budget
  while h.k < h.n and os.preciseClock() < till do
    local e = h.head[h.k + 1]
    local mat, nv, ni, flags = e[1], e[2], e[3], e[4]
    local v, x = ac.VertexBuffer(nv), ac.IndicesBuffer(ni)
    v:set(1, ac.MeshVertex(vec3(), vec3(), vec2())) x:set(1, 0)
    local src = h.base + e[11]
    for q = 0, nv - 1, NV do
      local n = math.min(NV, nv - q)
      ac.fillStructWithBytes(VB, block(h.data, src + q * 44, n * 44, NV * 44))
      corners(v.raw, q, n, VB.f)
      if tangents then
        local ok, er = pcall(tang, v.raw, q, n, VB.f)
        if not ok then tangents = false ac.log('stream: no tangents, ' .. tostring(er)) end
      end
    end
    src = src + nv * 44
    for q = 0, ni - 1, NI do
      local n = math.min(NI, ni - q)
      ac.fillStructWithBytes(IB, block(h.data, src + q * 2, n * 2, NI * 2))
      indices(x.raw, q, n, IB.i)
    end
    count = count + 1
    local m = root:createMesh('S' .. count, M[mat], v, x, false, false)      -- a copy: data that is moved into the game is never let go by dispose()
    v:clear() v:shrinkToFit() x:clear() x:shrinkToFit()
    if m then
      m:setMaterialsFrom(mats[mat])
      m:setShadows(flags % 2 == 1)
      m:setTransparent(flags >= 2)
      m:setVisible(false)
      h.list[#h.list + 1] = { m, e[5], e[6], e[7], e[9], e[10], false }
      total = total + 1
    end
    h.k = h.k + 1
  end
  if h.k >= h.n then h.state, h.data, h.head = 'ready', nil, nil shown = shown + 1 end
end

local function drop(i, h)
  if h.state == 'ready' then shown = shown - 1 end
  if h.list then for _, m in ipairs(h.list) do if m[7] then m[1]:setVisible(false) end trash[#trash + 1] = m[1] end end
  have[i] = nil
end

function script.update(dt)
  frame = frame + 1
  local sim = ac.getSim()
  local c = sim.cameraPosition
  -- pieces
  local best, bd, mk, md = nil, 1e9, nil, 1e9
  for i = 1, #P do
    local d = dist(P[i], c) - P[i][6]
    local h = have[i]
    if not h then
      if d < AHEAD and d < bd then best, bd = i, d end
    elseif h.state == 'making' and d < md then mk, md = i, d
    end
    if h and d > BEHIND and h.state ~= 'reading' and h.state ~= 'failed' then drop(i, h) if mk == i then mk, md = nil, 1e9 end end
  end
  if best and reading < 2 then start(best) end
  local t0 = os.preciseClock()
  if mk then local ok, e = pcall(make, mk, have[mk], md < -100 and MS * 4 or MS) if not ok then fail(mk, e) end end
  slow = math.max(slow, os.preciseClock() - t0)
  -- remove a few old meshes per frame
  for _ = 1, math.min(#trash, 12) do trash[#trash]:dispose() trash[#trash] = nil total = total - 1 end
  if frame % 120 == 0 then local g = os.preciseClock() collectgarbage('collect') gc = math.max(gc, os.preciseClock() - g) end      -- the big buffers behind small Lua objects are only let go here
  -- what can be seen from here
  if frame % 2 == 0 then
    local f = math.min(1, sim.cameraFOV / 40)      -- far zoom of the trackside cameras
    local X, Y, Z = c.x, c.y, c.z
    for _, h in pairs(have) do
      local L = h.list
      if L then for j = 1, #L do
        local m = L[j]
        local dx, dy, dz = m[2] - X, m[3] - Y, m[4] - Z
        local d = math.sqrt(dx * dx + dy * dy + dz * dz) * f
        local on = d >= m[5] and d < m[6]
        if on ~= m[7] then m[7] = on m[1]:setVisible(on) end
      end end
    end
  end
  if frame % 10 == 0 then
    ac.store('stream_shown', shown .. ' meshes ' .. total .. ' waiting ' .. #trash .. ' longest making ms ' .. math.floor(slow * 1000) .. ' collect ms ' .. math.floor(gc * 10000) / 10 .. ' lua MB ' .. math.floor(collectgarbage('count') / 1024))
    ac.store('stream_failed', failed)
  end
end
