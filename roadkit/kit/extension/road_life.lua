-- Smoke from the chimneys, cow bells by the meadows, church bells. All sounds are synthetic.
-- To switch this off, delete the [SCRIPT_1] block in ext_config.ini.
local chimneys = { }  -- x, y, z
local herds = { }  -- x, z
local churches = { }  -- x, z
local enabled = true
local failed, wait, puff = false, 0, 0
local active, bells, stroke, strokes, nextStroke, lastQuarter = {}, nil, nil, 0, 0, nil
local bellVolume, cowLevel, cowTarget = 0, 0, 0
local smoke

local function sound(file, loop)
  local event = ac.AudioEvent.fromFile({ filename = 'sounds/' .. file, use3D = false, loop = loop }, false)
  event.cameraInteriorMultiplier = 0.4
  event.cameraExteriorMultiplier = 1
  event.cameraTrackMultiplier = 1
  event.volume = 0
  return event
end

local function nearest(list, c)
  local best = 1e9
  for i = 1, #list, 2 do
    local dx, dz = c.x - list[i], c.z - list[i + 1]
    best = math.min(best, dx * dx + dz * dz)
  end
  return math.sqrt(best)
end

local function look(sim)
  local c, found = sim.cameraPosition, {}
  local share = sim.ambientTemperature < 8 and 0.8 or sim.ambientTemperature < 16 and 0.45 or 0.15
  for i = 1, #chimneys, 3 do
    local dx, dz = c.x - chimneys[i], c.z - chimneys[i + 2]
    local d = dx * dx + dz * dz
    if d < 122500 and (i * 0.6180339) % 1 < share then found[#found + 1] = { d, i } end
  end
  table.sort(found, function (a, b) return a[1] < b[1] end)
  active = {}
  for i = 1, math.min(9, #found) do active[i] = found[i][2] end
  local hour = sim.timeTotalSeconds / 3600
  local out = hour > 6.5 and hour < 19.5 and sim.rainIntensity < 0.05
  cowTarget = out and 0.35 * math.max(0, 1 - nearest(herds, c) / 260) ^ 1.6 or 0
  bellVolume = 0.6 * math.max(0, 1 - nearest(churches, c) / 900) ^ 1.4
  local quarter = math.floor(sim.timeTotalSeconds / 900)
  if lastQuarter and quarter == lastQuarter + 1 and hour >= 6 and hour < 22.5 then
    strokes = quarter % 4 == 0 and (math.floor(quarter / 4) - 1) % 12 + 1 or quarter % 4
    nextStroke = 0
  end
  lastQuarter = quarter
end

local function run(dt)
  local sim = ac.getSim()
  local quiet = sim.isPaused or sim.isInMainMenu
  wait, puff = wait - dt, puff - dt
  if wait <= 0 then
    wait = 0.5
    look(sim)
  end
  if puff <= 0 and not quiet then
    puff = 0.12
    for _, i in ipairs(active) do
      smoke:emit(vec3(chimneys[i], chimneys[i + 1], chimneys[i + 2]), vec3(0.15, 0.9, 0.1), 0.35)
    end
  end
  cowLevel = cowLevel + (cowTarget - cowLevel) * math.min(1, dt * 1.5)
  bells.volume = quiet and 0 or cowLevel
  if strokes > 0 and not quiet then
    nextStroke = nextStroke - dt
    if nextStroke <= 0 then
      strokes, nextStroke = strokes - 1, 2.3
      if bellVolume > 0.01 then
        stroke.volume = bellVolume
        stroke:start()
      end
    end
  end
end

if enabled then
  local ok, err = pcall(function ()
    smoke = ac.Particles.Smoke({ color = rgbm(0.72, 0.73, 0.75, 0.22), colorConsistency = 0.6, thickness = 0.35, life = 7, size = 0.25, spreadK = 0.35, growK = 1.1, targetYVelocity = 0.9 })
    bells, stroke = sound('cowbells.wav', true), sound('bell.wav', false)
    bells:start()
  end)
  enabled = ok
  ac.log(ok and 'road life: loaded' or 'Idrija life: not loaded: ' .. tostring(err))
end

function script.update(dt)
  if not enabled or failed then return end
  local ok, e = pcall(run, dt)
  if not ok then
    failed = true
    if bells then bells.volume = 0 end
    ac.log('road life: stopped: ' .. tostring(e))
  end
end
