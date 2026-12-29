-- temporary: puts the car at listed places on the trial map, photographs from the bumper view, closes the game.
local dir = ac.getFolder(ac.FolderID.ACAppsLua)..'/ShotRun/'
local pts, idx, t, busy, log, t0 = {}, 0, 0, false, {}, 0
local raw = io.load(dir..'tele.csv')
if raw then for line in raw:gmatch('[^\r\n]+') do local p = line:split(','); if #p >= 7 then pts[#pts+1] = {n=p[1], pos=vec3(tonumber(p[2]),tonumber(p[3]),tonumber(p[4])), dir=vec3(tonumber(p[5]),tonumber(p[6]),tonumber(p[7]))} end end end
local drv = io.load(dir..'drive.txt'); local still = drv and tonumber(drv) or 0; local sc, camsf = 0, io.load(dir..'cams.txt')
local meshq, MS = io.load(dir..'mesh.txt'), nil; local probe = io.load(dir..'probe.txt'); local jump = io.load(dir..'jump.txt'); local glide, gs, every = tonumber(io.load(dir..'glide.txt') or ''), 1, tonumber(io.load(dir..'every.txt') or '3.5'); local cock = io.load(dir..'cock.txt')
local function cam(q) if ac.getSim().cameraMode ~= ac.CameraMode.Free then ac.setCurrentCamera(ac.CameraMode.Free) end; ac.setCameraPosition(q.pos + vec3(0, 1.5, 0)); ac.setCameraDirection(q.dir, vec3(0, 1, 0)); ac.setCameraFOV(60) end
local begun = false
local feel, FD, top = tonumber(io.load(dir..'feel.txt') or ''), {}, tonumber(io.load(dir..'top.txt') or '60'); local offs = tonumber(io.load(dir..'off.txt') or '')      -- feel.txt: seconds of driving at every place, what every wheel feels goes to out/feel.csv
local light = io.load(dir..'light.txt'); light = light and light:match('%d')
local rainv = tonumber(io.load(dir..'rain.txt') or '')
local function note(s) log[#log+1] = s; io.save(dir..'log.txt', table.concat(log, '\n')) end
function script.windowMain(dt) ui.text('ShotRun '..idx..'/'..#pts) end
local function finish() note('done'); pts = {}; still = 0; ac.shutdownAssettoCorsa() end
local hide = io.load(dir..'hide.txt')      -- hide.txt: names of meshes that are switched off (to see what lies under them)
function script.update(dt)
  if hide and t0 > 7 then for q in hide:gmatch('%S+') do local m = ac.findMeshes(q); note('hidden '..q..' '..m:size()); m:setVisible(false) end hide = nil end
  if #pts == 0 and still == 0 then return end
  t0 = t0 + dt; t = t + dt
  if t0 < 8 then return end
  if still > 0 then
    if not begun then begun = true; t = 0; ac.setCurrentCamera(ac.CameraMode.Drivable); ac.setCurrentDrivableCamera(ac.DrivableCamera.Bumper) end
    if sc == 0 and t < 3 then ac.tryToStart(true); ac.setAppsHidden(true) end
    if t > 1 then pcall(function () physics.setCarAutopilot(true) end) end
    if t > (sc == 0 and 6 or 3) and not busy then
      if sc >= still then return finish() end
      busy = true; sc = sc + 1
      if camsf then local m = math.floor(sc / 8) % 3; ac.setCurrentCamera(m == 2 and ac.CameraMode.Drivable or ac.CameraMode.Track) end
      local nm = string.format('d%02d', sc)
      ac.makeScreenshot(dir..'out/'..nm..'.jpg', ac.ScreenshotFormat.JPG, function (err) note(string.format('%s %.0fkmh fps %.0f spline %.4f up %.2f', nm, ac.getCar(0).speedKmh, ac.getSim().fps, ac.getCar(0).splinePosition, ac.getCar(0).up.y)); busy = false; t = 0 end)
    end
    return
  end
  if feel then
    local c = ac.getCar(0)
    if idx == 0 then ac.tryToStart(true); ac.setAppsHidden(true); if t0 < 12 then return end; ac.setCurrentCamera(ac.CameraMode.Drivable); ac.setCurrentDrivableCamera(ac.DrivableCamera.Chase); idx = 1; t = 0; gs = 0; FD[1] = 'place,t,x,y,z,kmh,up,ffb,rainwet,rainwater,'..'g,v,l,w,py,s,g,v,l,w,py,s,g,v,l,w,py,s,g,v,l,w,py,s'; note('physics '..tostring(physics.allowed())) end
    local p = pts[idx]
    if gs == 0 then gs = 1; t = 0; physics.setCarPosition(0, p.pos, -p.dir); physics.setCarAutopilot(true); physics.setAITopSpeed(0, top); return end
    if gs == 1 and t > 1.2 then gs = 2; physics.setCarVelocity(0, p.dir * math.min(top, 50) / 3.6); physics.setCarAutopilot(true); physics.setAITopSpeed(0, top); if offs then physics.setAISplineAbsoluteOffset(0, offs, true) end end
    if t > 3 then
      local L = {p.n, string.format('%.3f,%.3f,%.4f,%.3f,%.1f,%.3f,%.3f,%.2f,%.2f', t, c.position.x, c.position.y, c.position.z, c.speedKmh, c.up.y, c.ffbPure or 0, ac.getSim().rainWetness, ac.getSim().rainWater)}
      for i = 0, 3 do local w = c.wheels[i]; L[#L+1] = string.format('%.3f,%.3f,%.0f,%.4f,%.4f,%.4f', w.surfaceGrip, w.surfaceVibrationGain, w.load, w.waterThickness or 0, w.contactPoint.y, w.suspensionTravel) end
      FD[#FD+1] = table.concat(L, ',')
    end
    if t > feel / 2 and gs == 2 then gs = 3; ac.makeScreenshot(dir..'out/'..p.n..'.jpg', ac.ScreenshotFormat.JPG, function () end) end
    if t > feel then note(string.format('%s %.0f kmh fps %.0f up %.2f', p.n, c.speedKmh, ac.getSim().fps, c.up.y)); idx = idx + 1; gs = 0; io.save(dir..'out/feel.csv', table.concat(FD, '\n')); if idx > #pts then feel = nil; finish() end end
    return
  end
  if glide then
    if idx == 0 then ac.tryToStart(true); ac.setAppsHidden(true); idx = 1; gs = 1; t = 0; note('physics '..tostring(physics.allowed())); physics.setCarPosition(0, pts[1].pos, -pts[1].dir); return end
    if t0 < 12 then return end
    if not busy then gs = gs + math.min(dt, 0.1) * glide / 10 end
    local i = math.floor(gs)
    if i >= #pts then if not busy then finish() end return end
    local f, a, b = gs - i, pts[i], pts[i + 1]
    local q, d = a.pos * (1 - f) + b.pos * f, (a.dir * (1 - f) + b.dir * f):normalize()
    if not busy then physics.setCarPosition(0, q, -d); physics.setCarVelocity(0, d * glide) end
    if cock then if ac.getSim().cameraMode ~= ac.CameraMode.Cockpit then ac.setCurrentCamera(ac.CameraMode.Cockpit) end
    elseif ac.getSim().cameraMode ~= ac.CameraMode.Track then ac.setCurrentCamera(ac.CameraMode.Track) end
    if t > every and not busy then busy = true; local n = a.n; local c = ac.getCar(0); local cp = ac.getSim().cameraPosition
      ac.makeScreenshot(dir..'out/'..n..'.jpg', ac.ScreenshotFormat.JPG, function () note(string.format('%s spline %.4f cam %.1f %.1f %.1f dist %.0f fov %.0f', n, c.splinePosition, cp.x, cp.y, cp.z, cp:distance(c.position), ac.getSim().cameraFOV)); busy = false; t = 0 end) end
    return
  end
  if meshq then      -- mesh.txt: name of one mesh; reports on it and photographs the first place after each change
    if idx == 0 then idx = 1; ac.tryToStart(true); ac.setAppsHidden(true); t = 0; physics.setCarPosition(0, pts[1].pos, -pts[1].dir)
      MS = ac.findMeshes(meshq); note('found '..MS:size())
      for i = 1, MS:size() do local r = MS:at(i); local c = vec3(); local rad = r:boundingSphere(1, c); local a, b = r:getStaticAABB(); note(string.format('%s mat %s shader %s sphere %s %s aabb %s %s parent %s', r:name(1), r:materialName(1), r:shaderName(1), tostring(c), tostring(rad), tostring(a), tostring(b), tostring(r:getParent():name(1)))); local v = r:getVertices(); note('vertices '..tostring(v and #v)) end
      local p0 = pts[1].pos + vec3(0, 1, 0); local ry = render.createRay(p0, vec3(0, -1, 0), 10); note('scene ray to mesh '..tostring(MS:raycast(ry))); note('physics ray '..tostring(physics.raycastTrack(p0, vec3(0, -1, 0), 10)))
    end
    local steps = {'plain', 'up12', 'up25', 'back40', 'lower', 'upper'}
    local q = {pos = pts[1].pos + vec3(0, steps[idx] == 'up12' and 12 or steps[idx] == 'up25' and 25 or 0, 0) - pts[1].dir * (steps[idx] == 'back40' and 40 or 0), dir = (pts[1].dir + vec3(0, -0.35, 0)):normalize()}
    cam(q); if busy or t < 2.5 then return end
    if idx > #steps then return finish() end
    busy = true; local n = steps[idx]
    ac.makeScreenshot(dir..'out/m'..idx..'_'..n..'.jpg', ac.ScreenshotFormat.JPG, function () note('shot '..n); idx = idx + 1; t = 0; busy = false; local m = steps[idx]
      if m == 'lower' or m == 'upper' then      -- one of the two patches as a mesh of its own
        local V, I = MS:getVertices(), {}; local raw = io.load(dir..'mesh_idx.txt'); for x in raw:gmatch('%d+') do I[#I+1] = tonumber(x) end
        local K, mid = {}, -130; for k = 1, #I, 3 do local low = V[I[k] + 1].pos.y < mid; if low == (m == 'lower') then K[#K+1] = I[k]; K[#K+1] = I[k+1]; K[#K+1] = I[k+2] end end
        local ok, r = pcall(function () return MS:getParent():createMesh('TEST_'..m, 'asphalt', V, ac.IndicesBuffer(K)) end); note(m..' '..#K..' '..tostring(ok)..' '..tostring(r and (type(r) == 'string' and r or r:size()))); if ok and r then r:setMaterialsFrom(MS) end
      end end)
    return
  end
  if probe then
    if idx == 0 then idx = 1; ac.tryToStart(true); t = 0
      local L = {}
      for i = 0, 2000 do local w = ac.trackProgressToWorldCoordinate(i / 2000, false); L[#L+1] = string.format('P %.4f %.3f %.3f %.3f', i / 2000, w.x, w.y, w.z) end
      note(table.concat(L, '\n')); note('len '..tostring(ac.getSim().trackLengthM)..' layout '..tostring(ac.getTrackLayout())..' car '..ac.getCar(0).splinePosition)
    end
    if t > 2 then finish() end
    return
  end
  if jump then
    if idx == 0 then ac.tryToStart(true); ac.setAppsHidden(true); idx = 1; t = 0 end
    if idx > #pts then if t > 2 and not busy then finish() end return end
    cam(pts[idx])
    if not busy and t > 1.7 then busy = true; local n = pts[idx].n; ac.makeScreenshot(dir..'out/'..n..'.jpg', ac.ScreenshotFormat.JPG, function (err) note(string.format("%s fps %.0f", n, ac.getSim().fps)) note('   '..tostring(ac.load('stream_shown'))..' failed '..tostring(ac.load('stream_failed'))..' not yet: '..tostring(ac.load('stream_near'))); idx = idx + 1; t = 0; busy = false end) end
    return
  end
  if idx == 0 then
    ac.tryToStart(true); ac.setAppsHidden(true); ac.setCurrentCamera(ac.CameraMode.Drivable); ac.setCurrentDrivableCamera(ac.DrivableCamera.Bumper or 3)
    note('physics '..tostring(physics.allowed())); idx = 1; t = 0
    local q = pts[1]; physics.setCarPosition(0, q.pos, -q.dir); return
  end
  if camsf then if ac.getSim().cameraMode ~= ac.CameraMode.Track then ac.setCurrentCamera(ac.CameraMode.Track) end else
  if ac.getSim().cameraMode ~= ac.CameraMode.Drivable then ac.setCurrentCamera(ac.CameraMode.Drivable) end; ac.setCurrentDrivableCamera(ac.DrivableCamera.Bumper) end
  if light then pcall(function () ac.setHeadlights(true); ac.setHighBeams(light == '2') end) end      -- light.txt: 1 = low beam, 2 = high beam
  if busy then return end
  if idx > #pts then if t > 2 then finish() end return end
  if t > (idx == 1 and 5 or 1.7) then
    busy = true; local s = pts[idx]; local c = ac.getCar(0); local e = c.position:distance(s.pos)
    ac.makeScreenshot(dir..'out/'..s.n..'.jpg', ac.ScreenshotFormat.JPG, function (err)
      note(string.format('%s %s off %.2f m up %.2f speed %.0f fps %.0f', s.n, tostring(err or 'ok'), e, c.up.y, c.speedKmh, ac.getSim().fps)); note(string.format('   spline %.4f cam %.1f %.1f dist %.0f fov %.1f', c.splinePosition, ac.getSim().cameraPosition.x, ac.getSim().cameraPosition.z, ac.getSim().cameraPosition:distance(c.position), ac.getSim().cameraFOV))
      idx = idx + 1; t = 0; busy = false; if pts[idx] then physics.setCarPosition(0, pts[idx].pos, -pts[idx].dir) end end)
  end
end
