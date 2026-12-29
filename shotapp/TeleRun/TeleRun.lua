-- temporary: online test of the server's teleport list; jumps to listed places, writes position and direction, photographs, closes the game
local dir = ac.getFolder(ac.FolderID.ACAppsLua)..'/TeleRun/'
local chat = require('shared/sim/chat')
local log, t0, t, i, L, ids, busy = {}, 0, 0, 0, nil, {}, false
local function note(s) log[#log+1] = s; io.save(dir..'log.txt', table.concat(log, '\n')) end
for w in (io.load(dir..'ids.txt') or ''):gmatch('%d+') do ids[#ids+1] = tonumber(w) end
function script.windowMain(dt) ui.text('TeleRun '..i) end
local function go()
  i = i + 1; t = 0
  if i > #ids then note('done'); ac.shutdownAssettoCorsa() return end
  local ok, r = pcall(chat.extras.teleportTo, L[ids[i] + 1] and L[ids[i] + 1].ID or ids[i]); note(string.format('go %d -> %s %s', ids[i], tostring(ok), tostring(r)))
end
function script.update(dt)
  t0 = t0 + dt; t = t + dt
  if t0 < 12 then return end
  if not L then
    L = chat.extras.teleportDestinations() or {}
    if #L == 0 and t0 < 40 then L = nil return end
    note(string.format('online %s cars %d places in list %d physics %s track %s', tostring(ac.getSim().isOnlineRace), ac.getSim().carsCount, #L, tostring(physics.allowed()), tostring(ac.getTrackFullID('/'))))
    if L[1] then note('first '..tostring(L[1].ID)..' '..tostring(L[1].group)..' | '..tostring(L[1].name)..' heading '..tostring(L[1].heading)) end
    ac.tryToStart(true); ac.setCurrentCamera(ac.CameraMode.Drivable); ac.setCurrentDrivableCamera(ac.DrivableCamera.Chase); t = 0; return
  end
  if i == 0 then if t > 3 then local c = ac.getCar(0); note(string.format('pit place %.1f %.1f %.1f', c.position.x, c.position.y, c.position.z)); go() end return end
  if i > #ids then return end
  if t > 3.5 and not busy then busy = true; local c = ac.getCar(0); local d = L[ids[i] + 1]
    note(string.format('at %d %s | want %.1f %.1f %.1f h %.1f | is %.1f %.1f %.1f look %.3f %.3f compass %.1f up %.3f speed %.1f fps %.0f', ids[i], d and d.name or '?', d and d.position.x or 0, d and d.position.y or 0, d and d.position.z or 0, d and d.heading or 0, c.position.x, c.position.y, c.position.z, c.look.x, c.look.z, c.compass, c.up.y, c.speedKmh, ac.getSim().fps))
    ac.makeScreenshot(dir..'out/t'..string.format('%03d', ids[i])..'.jpg', ac.ScreenshotFormat.JPG, function () busy = false; go() end)
  end
end
