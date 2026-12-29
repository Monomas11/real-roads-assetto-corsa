-- temporary: flies the camera along path.csv (points 10 m apart), photographs, jumps back to the first point, closes the game
local dir = ac.getFolder(ac.FolderID.ACAppsLua)..'/StreamRun/'
local pts, log, t0, g, t, busy, phase, n, slow, worst = {}, {}, 0, 1, 0, false, 0, 0, 0, 0
for line in (io.load(dir..'path.csv') or ''):gmatch('[^\r\n]+') do local p = line:split(','); pts[#pts+1] = vec3(tonumber(p[1]), tonumber(p[2]), tonumber(p[3])) end
local speed = tonumber(io.load(dir..'speed.txt') or '') or 70
local JUMP, JP, place = tonumber(io.load(dir..'jumps.txt') or '') or 0, false, 1
local hold = tonumber(io.load(dir..'hold.txt') or '') or 14
local function note(s) log[#log+1] = string.format('%.0f ', t0)..s; io.save(dir..'log.txt', table.concat(log, '\n')) end
function script.windowMain(dt) end
local function cam(i, f)
  local q = pts[i] * (1 - f) + pts[math.min(i + 1, #pts)] * f
  local d = (pts[math.min(i + 4, #pts)] - pts[math.max(1, math.min(i, #pts - 4))]):normalize()
  if ac.getSim().cameraMode ~= ac.CameraMode.Free then ac.setCurrentCamera(ac.CameraMode.Free) end
  ac.setCameraPosition(q + vec3(0, 1.5, 0)); ac.setCameraDirection(d, vec3(0, 1, 0)); ac.setCameraFOV(60)
end
local rate
local function shot(name) note(rate()); busy = true; ac.makeScreenshot(dir..'out/'..name..'.jpg', ac.ScreenshotFormat.JPG, function () busy = false; note(string.format('%s point %.0f fps %.0f slow frames %d worst %.0f ms pieces %s failed %s', name, g, ac.getSim().fps, slow, worst * 1000, tostring(ac.load('stream_shown')), tostring(ac.load('stream_failed')))); slow = 0; worst = 0; t = 0 end) end
local FN, FT, FW, FL = 0, os.preciseClock(), 0, os.preciseClock()      -- real frames, by the clock
rate = function() local n_, s = FN, os.preciseClock() - FT local w = FW FN, FT, FW = 0, os.preciseClock(), 0 return string.format('REAL %.1f frames/s over %.1f s, longest %.0f ms', n_ / s, s, w * 1000) end
function script.update(dt)
  local now = os.preciseClock() if not busy then FN = FN + 1 FW = math.max(FW, now - FL) end FL = now
  if #pts == 0 then return end
  t0 = t0 + dt; t = t + dt
  if t0 < 6 then return end
  if phase == 0 then phase = 1; t = 0; ac.tryToStart(true); ac.setAppsHidden(true); note('start') end
  if t > .3 and not busy then if dt > .04 then slow = slow + 1 end; worst = math.max(worst, dt) end
  if phase == 1 then cam(1, 0); if t > hold and not busy then phase = JUMP > 0 and 7 or hold > 14 and 5 or 2; shot('a_start') end
  elseif phase == 7 then      -- teleports: far jumps, 4 s at each place
    cam(place, 0); if t > 4 and not busy then n = n + 1; if n > JUMP then phase = 5; shot('last') return end; place = 1 + (place + math.floor(#pts * (.31 + .13 * (n % 3)))) % (#pts - 5); t = 0; note(string.format('jump %d to point %d pieces %s failed %s', n, place, tostring(ac.load('stream_shown')), tostring(ac.load('stream_failed')))); if n % (JUMP <= 12 and 1 or 10) == 0 then JP = true end end
    if JP and t > 3 and not busy then JP = false; shot(string.format('j%02d', n)) end
  elseif phase == 2 then
    if not busy then g = g + math.min(dt, .1) * speed / 10 end
    if g >= #pts - 1 then phase = 3; g = 1; t = 0; note('jump back'); return end
    cam(math.floor(g), g % 1); if t > (tonumber(io.load(dir.."every.txt") or "") or 14) and not busy then n = n + 1; shot(string.format('f%02d', n)) end
  elseif phase == 3 then cam(1, 0); if t > 3 and not busy then phase = 4; shot('b_3s') end
  elseif phase == 4 then cam(1, 0); if t > 12 and not busy then phase = 5; shot('c_15s') end
  elseif phase == 5 and not busy and t > 2 then note('done'); phase = 6; ac.shutdownAssettoCorsa() end
end
