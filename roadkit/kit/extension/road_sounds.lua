-- quiet stream, forest, night, village and gallery sounds. All sound files are synthetic.
-- To switch this off, delete the [SCRIPT_0] block in ext_config.ini.
local stream = { }  -- x, z, height of the stream beside the road
local forest = { }  -- x, z, amount of forest around the road
local village = { }  -- x, z, amount: houses near the road
local gallery = { }  -- x, z, height along the gallery
local sounds = {}
local level = { stream = 0, day = 0, night = 0, birds = 0, village = 0, gallery = 0 }
local target = { stream = 0, day = 0, night = 0, birds = 0, village = 0, gallery = 0 }
local wait = 0
local failed = false

local function load(name, file)
  local event = ac.AudioEvent.fromFile({ filename = 'sounds/' .. file, use3D = false, loop = true }, false)
  event.cameraInteriorMultiplier = 0.4
  event.cameraExteriorMultiplier = 1
  event.cameraTrackMultiplier = 1
  event.volume = 0
  event:start()
  sounds[name] = event
end

local function measure(sim)
  local c = sim.cameraPosition
  local best = 1e9
  for i = 1, #stream, 3 do
    local dx, dz, dy = c.x - stream[i], c.z - stream[i + 1], c.y - stream[i + 2]
    local d = dx * dx + dz * dz + dy * dy
    if d < best then best = d end
  end
  local near = math.max(0, math.min(1, 1 - (math.sqrt(best) - 12) / 150))
  target.stream = 0.55 * near * near

  local bestRoad, amount = 1e9, 0
  for i = 1, #forest, 3 do
    local dx, dz = c.x - forest[i], c.z - forest[i + 1]
    local d = dx * dx + dz * dz
    if d < bestRoad then bestRoad, amount = d, forest[i + 2] end
  end
  local hour = sim.timeTotalSeconds / 3600
  local day = math.max(0, math.min(1, (hour - 5) / 1.5)) * math.max(0, math.min(1, (20.5 - hour) / 1.5))
  local dry = 1 - 0.85 * math.max(0, math.min(1, sim.rainIntensity * 4))
  local houses = 0
  for i = 1, #village, 3 do
    local dx, dz = c.x - village[i], c.z - village[i + 1]
    houses = math.max(houses, village[i + 2] * math.max(0, 1 - (dx * dx + dz * dz) ^ 0.5 / 420))
  end
  local inside = 1e9
  for i = 1, #gallery, 3 do
    local dx, dz, dy = c.x - gallery[i], c.z - gallery[i + 1], c.y - gallery[i + 2]
    inside = math.min(inside, dx * dx + dz * dz + dy * dy)
  end
  local under = math.max(0, math.min(1, 1 - (math.sqrt(inside) - 7) / 8))
  target.gallery = 0.45 * under
  target.birds = 0.42 * math.min(1, 0.35 + 0.65 * amount) * day * dry * (1 - 0.8 * under)
  target.village = 0.50 * houses * (0.15 + 0.85 * day)
  target.day = 0.40 * amount * day * dry
  target.night = 0.35 * amount * (1 - day) * dry
end

local function run(dt)
  local sim = ac.getSim()
  wait = wait - dt
  if wait <= 0 then
    wait = 0.25
    measure(sim)
  end
  local quiet = sim.isPaused or sim.isInMainMenu
  local k = math.min(1, dt * 1.5)
  for name, event in pairs(sounds) do
    level[name] = level[name] + (target[name] - level[name]) * k
    event.volume = quiet and 0 or level[name]
  end
end

local ready, err = pcall(function ()
  load('stream', 'stream.wav')
  load('day', 'forest_day.wav')
  load('night', 'forest_night.wav')
  load('birds', 'birds.wav')
  load('village', 'village.wav')
  load('gallery', 'gallery.wav')
end)
if ready then
  ac.log('road sounds: loaded')
else
  failed = true
  ac.log('road sounds: not loaded: ' .. tostring(err))
end

function script.update(dt)
  if failed then return end
  local ok, e = pcall(run, dt)
  if not ok then
    failed = true
    for _, event in pairs(sounds) do event.volume = 0 end
    ac.log('road sounds: stopped: ' .. tostring(e))
  end
end
