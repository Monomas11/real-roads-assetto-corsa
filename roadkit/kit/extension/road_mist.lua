-- Thin mist lying in the valleys and over low meadows: early morning, a little in the evening and at night, none by day.
-- To switch this off, delete the [SCRIPT_2] block in ext_config.ini.
local banks = { }  -- x, y, z, strength, half width, height
local MAX, FAR = 36, 1700
local GAIN, told = 1.6, false
local near, wait, power, failed = {}, 0, 0, false

local function ramp(v, a, b) return math.max(0, math.min(1, (v - a) / (b - a))) end

local function strength(sim)
  local h = sim.timeTotalSeconds / 3600
  local v = math.max(ramp(h, 3.5, 5.5) * (1 - ramp(h, 8, 10.5)), 0.5 * ramp(h, 18.5, 20.5), 0.5 * (1 - ramp(h, 3.5, 5.5)))
  return v * (1 - ramp(sim.windSpeedKmh, 14, 30)) * (1 - ramp(sim.rainIntensity, 0.02, 0.2))
end

local function choose(c)
  local f = {}
  for i = 1, #banks, 6 do
    local dx, dz = banks[i] - c.x, banks[i + 2] - c.z
    local d = math.sqrt(dx * dx + dz * dz)
    if d < FAR and d > 40 then f[#f + 1] = { d, i } end
  end
  table.sort(f, function (a, b) return a[1] < b[1] end)
  near = {}
  for i = math.min(MAX, #f), 1, -1 do near[#near + 1] = f[i][2] end
end

local quad = {
  p1 = vec3(), p2 = vec3(), p3 = vec3(), p4 = vec3(), textures = {}, async = true, cacheKey = 33,
  values = { gMid = vec3(), gRight = vec3(), gSize = vec2(), gColor = rgb(), gAlpha = 0, gSeed = 0 },
  shader = [[
    float h2(float2 p) { return frac(sin(dot(p, float2(127.1, 311.7))) * 43758.5453); }
    float vn(float2 p) {
      float2 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f);
      return lerp(lerp(h2(i), h2(i + float2(1, 0)), f.x), lerp(h2(i + float2(0, 1)), h2(i + 1), f.x), f.y);
    }
    float4 main(PS_IN pin) {
      float3 d = pin.PosC + gCameraPosition - gMid;
      float x = dot(d, gRight) / gSize.x, y = saturate(d.y / gSize.y);
      float n = vn(float2(x * 2.2 + gSeed, y * 1.4 + gSeed)) * 0.65 + vn(float2(x * 6 + gSeed, y * 4)) * 0.35;
      float edge = smoothstep(0, 1, saturate((1 - abs(x)) * 1.6));
      float a = edge * smoothstep(0, 0.22, y) * smoothstep(1, 0.25, y + (n - 0.5) * 0.5) * (0.45 + 0.75 * n);
      return pin.ApplyFog(float4(gColor, saturate(a * gAlpha)));
    }
  ]]
}

local function draw()
  if failed or power < 0.01 or #near == 0 then return end
  local sim = ac.getSim()
  local c, v = sim.cameraPosition, quad.values
  render.setBlendMode(render.BlendMode.AlphaBlend)
  render.setDepthMode(render.DepthMode.ReadOnlyLessEqual)
  render.setCullMode(render.CullMode.None)
  -- pale grey with a touch of the sky, as bright as the air around it
  local f, k = sim.fogColor, sim.skyColor
  local l = GAIN * math.max(f.r, f.g, f.b, 0.3 * math.max(k.r, k.g, k.b))
  local m = math.max(f.r, f.g, f.b, 0.0001)
  v.gColor.r, v.gColor.g, v.gColor.b = l * (0.86 + 0.10 * f.r / m), l * (0.88 + 0.10 * f.g / m), l * (0.90 + 0.10 * f.b / m)
  if not told then
    told = true
    local s = sim.lightColor
    ac.log(string.format('road mist: fog %.3f %.3f %.3f sky %.3f %.3f %.3f light %.3f %.3f %.3f', f.r, f.g, f.b, k.r, k.g, k.b, s and s.r or -1, s and s.g or -1, s and s.b or -1))
  end
  for _, i in ipairs(near) do
    local x, y, z, w, h = banks[i], banks[i + 1], banks[i + 2], banks[i + 4], banks[i + 5]
    local dx, dz = x - c.x, z - c.z
    local d = math.sqrt(dx * dx + dz * dz)
    local a = 0.42 * power * banks[i + 3] * ramp(d, 60, 260) * (1 - ramp(d, 1200, FAR))
    if a > 0.004 then
      local rx, rz = -dz / d, dx / d
      quad.p1:set(x - rx * w, y + h, z - rz * w)
      quad.p2:set(x + rx * w, y + h, z + rz * w)
      quad.p3:set(x + rx * w, y, z + rz * w)
      quad.p4:set(x - rx * w, y, z - rz * w)
      v.gMid:set(x, y, z)
      v.gRight:set(rx, 0, rz)
      v.gSize:set(w, h)
      v.gAlpha, v.gSeed = a, i % 97
      render.shaderedQuad(quad)
    end
  end
end

render.on('main.track.transparent', function ()
  local ok, e = pcall(draw)
  if not ok and not failed then failed = true; ac.log('road mist: stopped: ' .. tostring(e)) end
end)
ac.log('road mist: loaded')

function script.update(dt)
  wait = wait - dt
  if wait > 0 then return end
  wait = 0.4
  local sim = ac.getSim()
  power = strength(sim)
  if power >= 0.01 then choose(sim.cameraPosition) end
end
