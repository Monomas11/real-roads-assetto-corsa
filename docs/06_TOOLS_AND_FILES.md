# Tools and files

## Coordinates and names

- **s**: metres along the road, the index into `data/axis.npz`. **l**: metres sideways from the road middle, right positive.
- **Track coordinates** (x, y up, z): metres. `base.d2w` turns the Slovenian grid D96 (E,N) into x,z; `w2d` goes back. The origin is in `scratchpad/reg.npz`, the height of y=0 in `road.json` (`y0`). `tm3794.tm(lat,lon)` makes D96 from latitude and longitude.
- `world.py` is the road for all other tools: `at(s,l)` gives a place, `proj(points)` the way back (s, l, distance), `roady(s,l)` the height of the asphalt.
- **Section** `c004` = the piece that begins at km 4. Metres in `data/sections.json`.

## Files of a road folder

| File | Content |
|---|---|
| `road.json` | name, title, version, starts, centre, y0. Written by `new.py`, edited by hand |
| `local.json` | where the game is; `"private"`: a list of own words (names, addresses) that `release.py` refuses to pack |
| `circle/fixes.py` | corrections of line, heights, walls, rails, pavements |
| `circle/spec_cXXX.py`, `roads_cXXX.py`, `lines_cXXX.py` | description of a section: see `survey/HOWTO_SPEC.md`, `HOWTO_ROADS.md` |
| `data/line0.npz`, `line.npz` | found road middle every 0.5 m (Q: E,N; L, H: distance to edge lines), before and after corrections |
| `data/axis0.npz`, `axis.npz` | the final line every 1 m: P (x,z), ry height, lo/hi asphalt edges, cross slope, bridges; before and after `refine.py` |
| `data/side.pkl`, `lay.npz`, `lay.json`, `ground.npz` | side roads; things beside the road; ground mesh |
| `dem/`, `ortho/` | height tiles and photo tiles (large, can be downloaded again) |
| `kit/v33_*.kn5` | links to the building kit: materials, plants, pictures. Never write into them |
| `out/sec/cXXX/` | built pieces and logs of one section |
| `out/track/` | the whole track, plain; `out/stream/track/` the same, loaded near the car. This one is installed |
| `out/server/` | server settings and the server pack; `out/zip/` the zip to share |

## The track folder in Assetto Corsa

`content/tracks/NAME/` with per start (layout): `models_START.ini` (which kn5 files), `START/ai/fast_lane.ai`, `START/data/` (`surfaces.ini`, `map.ini`, `cameras.ini`, `traffic.json`), `START/map.png`, `ui/START/` (menu text and picture); shared: `*.kn5`, `extension/ext_config.ini`, scripts and sounds.

**kn5** is the game's model file: pictures, materials, then a tree of nodes with meshes. `scripts/kn5full.py` reads and writes it, `scripts/knlib.py` and `kw.py` build new ones.

Rules that crash or spoil things when broken:
- at most 65,535 corners per mesh; no NaN; unit normals;
- a mesh name with number + key (`1ROAD_x`, `1GRASS_x`, `1GRAVEL_x`, `1WALL_x`) is solid, everything else only visible; no KEY=WALL in `surfaces.ini`;
- empty nodes `AC_START_n`, `AC_PIT_n`, `AC_TIME_n_L/R` (loop) or `AC_AB_START_L/R`, `AC_AB_FINISH_L/R` (open road): z axis = driving direction, 1-2 m above ground is safe;
- `fast_lane.ai` points 0.35 m above solid road;
- exponents of gloss and fresnel at least 1;
- the same picture name in two files must be the same picture;
- meshes directly under the root of the file, spread over cells of some 50-100 m, so that far ones can be skipped;
- big far meshes get `lodOut`, small things small distances (tufts 60 m, signs 400 m).

**Replay cameras** (`cameras.ini`): `IN_POINT`/`OUT_POINT` are the game's own progress, which is not length. `prog.py` calculates it.

**traffic.json** is the format of the traffic planner of Custom Shaders Patch: lanes with points about every 3 m on the road height, priority, speed zones. See `traffic.py`.

## Tools of this repository

| Tool | What it does |
|---|---|
| `roadkit/new.py` | makes the folder for a new road |
| `roadkit/getkit.py` | downloads and checks the building kit |
| `roadkit/heightcheck.py` | reads real heights at a point in ten other countries |
| `roadkit/share.py` | prepares a lesson for everybody and checks it for private data |

## The tools

All in `roadkit/circle/`, copied into every new road folder as `circle/`. Run from the road folder: `python -W ignore circle/x.py`.

**Data and line**

| Tool | What it does |
|---|---|
| `findtiles` | which server folder (block) holds each 1 km height tile -> data/dem_index.json |
| `getdata` | dem/photo/far : height tiles (ARSO LiDAR, 1 m) and aerial photos (GURS, 0.25 m) for the route. Safe to run again: finished tiles are kept. |
| `osm` | OpenStreetMap things beside the route (small map boxes, filtered here) -> data/osm.json ; prints bridges, tunnels, roundabouts on the route |
| `places` | towns, villages and hamlets around the road (OpenStreetMap, names for the teleport places) -> data/places.json. Server down: the names from the small map boxes and the two ends of the road |
| `demgrid` | height tiles -> dem/G.npy (float32, 1 m, row = north, column = east, nan = no data) and dem/Go.npy (origin E,N) |
| `line` | exact road middle and edge lines. 1) flat strip in the height data, 2) painted lines in the aerial photo -> data/line.npz (per 0.5 m, with a trust value) |
| `newroad` | the height data is older than some rebuilt stretches. A second search starts from the map line instead of the heights; where the paint in the photo clearly fits it better, it wins -> data/line.npz. Order: line, newroad, fixline |
| `edges` | asphalt edges without paint: from colour (grey against green) and from the end of the flat strip in the heights -> data/edges.npz ; compares with the painted lines |
| `fixline` | corrections of the found road line, from circle/fixes.py (FIX_LINE, TRACE_LINE); base.sh runs it on a fresh copy of data/line0.npz every time |
| `plansheet` | [km0 km1] : the found road line (magenta) and the map line (cyan) on the aerial photo from above, a picture every 60 m, 80 m wide -> out/look_01.png .. |
| `sheet` | km km ... : straightened aerial photo, 150 m each, with the found lines (magenta middle, red left, yellow right) -> data/sheet.png |
| `heights` | first look at the road's height along the height-data line; finds bridges and other odd places -> prints only |

**The road**

| Tool | What it does |
|---|---|
| `fixes` | everything about the BASE of this road that the measurements get wrong and somebody has looked at. The only base file to edit by hand. After a change: bash circle/base.sh, then the sections that are touched. |
| `axis` | final axis every 1 m in map coordinates: widths, height profile, crossfall, bridges -> data/axis.npz ; side roads -> data/side.pkl |
| `refine` | data/axis0.npz (axis.py) -> data/axis.npz. 1) heights and crossfall fitted anew to all height points of the asphalt; points off the common plane (banks, walls, old ground) lose their weight, bends in the profile are limited to what a car takes smoothly. 2) asp |
| `calm` | calm lines. Runs after refine.py and seam36.py; changes data/axis.npz (may run again, the traced values stay in it as raw_*). |
| `humps` | takes false humps (leftover bushes or roofs in the height data) out of data/ground.npz; ground.py runs it at the end. FLAT=(from s, to s, from l, to l) |
| `lay` | what stands beside the road, measured from the height scan and the map -> data/lay.npz + data/lay.json ; first guardrails, walls and pavements for the spec files (autospec.py) |
| `ground` | one ground mesh without gaps along the new road (points: road grid, asphalt edges, coarser with distance) -> data/ground.npz. python circle/ground.py [first_km last_km] |
| `build` | data/ground.npz -> game files in out/track (road, ground, bridges, lines, barriers). "part" = the test piece |
| `bridges` | what stands along the edges of each bridge of the road, compared with Street View. Used by build.py |
| `roads` | reads circle/roads_NAME.py, the exact road data of the sections traced on the aerial photo and checked in Street View. Format: survey/HOWTO_ROADS.md |
| `lines` | road lines corrected after Street View; build.py uses them over what the aerial photo shows |
| `sections` | the detail sections (metres along the frozen axis). SEC=c042 python circle/... chooses one |
| `base` | shared base of a road: map coordinates <-> D96, heights, aerial photo, strips along a line. Heights in the map = real height - y0 of road.json |
| `world` | the finished axis and side roads as fields: where is asphalt, how high is it, whose ground is it |
| `jn` | every side road that meets the road: place, side, angle, width, surface |
| `jfix` | corrections of side roads: level on bridges, no mouth steeper than the ground allows |
| `v33part` | writes one mesh of a track file back to bytes (used by many tools; the name is historical) |

**One section**

| Tool | What it does |
|---|---|
| `autospec` | first description of every section from the height scan; only where circle/spec_NAME.py does not exist yet |
| `facts` | SEC=name ; everything the map data knows about a section -> out/sec/NAME/facts.txt, strip.jpg (straightened aerial photo) and views.json (Street View links, forward and back) |
| `cover` | land cover of a section, 1 m grid (row 0 = south): tree, yard, mown, build, rgb from the aerial photo, OpenStreetMap and the forest service's stands -> out/sec/NAME/cover.npz + cover.png ; stand species -> scratchpad/zgs.npz |
| `skin` | the ground of a section with its real covers (meadow, mown, forest floor, yards, rock) and the streams -> out/sec/NAME/NAME_ground.kn5. build.py leaves the same triangles out |
| `houses` | houses, yards, cars, hedges of a section, from OpenStreetMap outlines and the section's spec (what Street View shows) -> out/sec/NAME/NAME_houses.kn5 |
| `things` | walls, signs, lamps, bus stops, chapels, cracks of a section (things() in its spec) -> NAME_near.kn5, NAME_far.kn5 |
| `rails` | guardrails of a section (RAILS in the spec: side, from, to[, distance from the edge]) with the v33 rail -> out/sec/NAME/NAME_rails.kn5 |
| `sink` | SEC=NAME ; the ground of a section goes down under its pavements and roundabout rings, so that no grass or gravel comes through them. Runs after things.py / rails.py, may run again. "dry" = count only |
| `taken` | map of everything already built in a section, so that plants keep off it |
| `plants` | trees/under/grass/hills : plants of a section with the v33 generators -> out/sec/NAME/NAME_<what>.kn5 |
| `detail` | slope/rock : the fine layers that make it crisp near the road -> out/sec/NAME/NAME_slope.kn5, NAME_rock.kn5. After slope32.py, foot32.py, rock32.py of v33. Runs after taken.py; clearlane.py trims slope afterwards |
| `clearlane` | near plants of a section (SEC) lose the leaf faces that hang into the driving space (up to 3.4 m over the lane). Runs after plants.py |
| `tuftcut` | takes out grass tufts and weeds of a section (SEC) that stand on asphalt or a pavement, more than 25 cm from its edge. Runs after clearlane.py |
| `twigs` | SEC=NAME ; loose leaf tufts that hang in the air near the road (left over when clearlane.py cut a branch) are taken out of NAME_trees.kn5. Runs after clearlane.py, may run again at any time |
| `wear` | tyre tracks, patched road tone, crumbling edges, soft gravel borders, cracks, fallen leaves of a section (v33's xwear.py) -> NAME_wear.kn5 |
| `worn` | run by wear.py: crack webs, long cracks, dark repairs and the ragged edge, from the `lane_cracks(..)` notes of the section and the `COND` list at its top. Only seen; `feel` makes it felt. Pictures come from `worntex.py` |
| `feeldata` | driving feel 1: reads the finished track once: road, ground, cracks, repairs, lines, lids, gutters near the road -> out/feel |
| `retilt` | driving feel 2: compares the cross tilt with the height scan and turns clear errors (over 1.5 %, at most 4 %) together with everything beside them. Runs once per build; `dry` only counts. Then `feeldata` again |
| `feel` | driving feel 3: the skin, `feel_*.kn5`: invisible (`renderable 0`), solid, a few mm over the asphalt, in pieces of 100 m. `feel.py c 1200 1800` makes only that piece to look at the numbers |
| `feelsurf` | the surfaces of the skin: grip, sound, vibration. **Tune here**; everybody needs the same `surfaces.ini` online |
| `feelcheck` | the rules for the skin: coverage, height, no long waves, no edges |
| `mouthblend` | after `feeldata`: the worn road fades out over driveways and side roads instead of ending at a line |
| `flicker` | check: area where ground and asphalt lie at the same height, per file; `flicker.py fix` takes the ground under the asphalt away |
| `roadnet` | second, only visible layer of all lanes 2 cm under the asphalt, against a road piece the game leaves out |
| `contact` | OUT.jpg FOLDER .. : game pictures side by side, for before and after |
| `hard` | SEC=NAME ; nothing soft on hard ground: grass tufts and weeds that stand on asphalt or pavement go, and so do crumbling edges and gravel shoulders where the asphalt simply continues (bus lanes, widenings), and gravel borders that lie over a pavement. |
| `shoulder` | (SEC) a solid grass shoulder where the ground drops beside the asphalt and no rail stands there. Goes into <SEC>_ground.kn5 as 1GRASS_SHO_..; can be run again. Runs after rails.py and things.py |
| `underlay` | (SEC) a closed layer of ground under everything within 32 m of the road, at least 10 cm below the lowest surface, so that no crack between road, pavement, kerb, rock and ground lets the sky through. |
| `sec` | base for the details of one section: axis, ground, land cover, materials of v33. Everything uses metres s and sideways l (right +) |
| `shim` | makes the building blocks in scripts/ work on this road; import it first |
| `lmzones` | clear ground around far landmarks (hill churches, masts, ski jumps, flags): no trees there. data/clear.json: [[latitude, longitude, radius in m], ..], written by hand; empty or missing = none |
| `drivemask` | map of the drivable ground beside the lane (side roads, bus bays, forecourts) of a section, half metre cells, with its height. hit(q) -> is it drivable, height |

**Looking**

| Tool | What it does |
|---|---|
| `views` | km[:angle[:pitch[:fov]]] ... : Google Street View links at places on the road (look only, never save pictures). angle 0 = driving direction, + right |
| `strip` | km0 km1 [half width m] : aerial photo straightened along the road, left = left, with metres, houses (numbers = data/osm order) and streams -> data/strip.png |
| `tracesheet` | km0-km1 [out] [half=40] : straightened aerial photo with a (s,l) grid to trace side roads, bus bays, forecourts and pavements. 80 m per row, 20 dots per metre along AND across; drawn on it: red = asphalt edge now, yellow = edge line, orange = side roads (with  |
| `topsheet` | km [half=40] [out] : aerial photo north up around the road at that km with an (east,north) grid in metres from the road middle; points to trace are written (s,east,north) with s = the metre given. Same colours as tracesheet.py |
| `top` | km ... [ground file]: the built surfaces from above on the photo: asphalt outline red, gravel yellow, bridge blue -> data/top.png (120 m wide) |
| `look` | NAME files km[:angle[:side[:height[:back m]]]] ... : pictures of the built files (no game needed) -> out/NAME.png. Files are paths inside out/ without .kn5 |
| `under` | km:l [km:l ..] : everything that lies at a point of the track, from top to bottom: height against the road, object, material, file. l = metres right of the painted middle line |
| `jnlist` | every junction with a real street, roundabout and bus bay -> data/jnlist.json [[metre, kind, side]..], neighbours within 35 m joined |
| `jnsheet` | close-up of every junction (44 m, main road left to right, side road upwards) with our edges -> survey/jN.png |
| `bends` | tight bends of the finished axis: radius, width, and a picture from above -> out/bends.jpg |
| `t_places` | OUT km ... : camera places on the road middle, looking along the road ("r" after the number = looking back) |

**Checking**

| Tool | What it does |
|---|---|
| `check` | [part] : measures the finished road like a car would: holes, steps, bumps, things over the lane, joints, file health |
| `check_sec` | checks the files of one section (SEC=name): file health, things on the lane, floating or buried ground joint, size |
| `ride` | how the road feels: height of the solid road under both wheel tracks every 0.25 m -> unevenness per 50 m in several wavelengths, and what a wheel feels at 90 km/h (vertical acceleration) |
| `grid` | server places: enough of them, on the asphalt, level, far enough apart |
| `obstacles` | [SECTION ..] : anything that stands inside a driving lane between 5 cm and 2.6 m above the road |
| `mouths` | [NAME ..] : what stands on drivable ground beside the lane: side roads, bus bays, forecourts (0.07-2.3 m above it) and what is a step of more than 7 cm. Lists place, size, object and file |
| `posts` | posts, signs, lamps on asphalt, in water or sunk; "write" finds a better place and remembers it in data/moved.json |
| `treecheck` | [NAME ..] : trees whose trunk stands on asphalt or a pavement near the road, or in water |
| `across` | large triangles (longest side over 2.5 m) that cut through the driving space (0.4-3.6 m over the road, within 2.6 m of the middle), and cards of plants with an impossible size. All files |
| `overlap` | finds anything of a section (gravel, patches, pavements) lying over the asphalt inside the road edges. python circle/overlap.py c058 [c060 ..] |
| `linecheck` | [paint.kn5] : how calm the painted lines are, read from the finished file. Follows every line piece by piece: kinks (turn per metre beyond what the road itself does), scraps shorter than 0.7 m |
| `walkcheck` | pavements of OpenStreetMap beside the main road against the built ones; also places where the built pavement stops and goes on again within 40 m without a side road |
| `lowwalk` | [write] : where a raised pavement stops at a drive, a yard or a car park and goes on behind it, it goes on there with a lowered kerb (as in real life), except across real streets. |
| `fringe` | [NAME ..] : thin ragged strips of yard asphalt or gravel along the edge of the road in the finished ground (no yard, no drive, no pavement): side, from, to, mean width, asphalt or gravel. "write" puts the asphalt ones into data/fringe.json, skin.py makes grass |
| `watercheck` | every water surface of the built track against the road: lists the places where water lies beside the road at nearly road height |
| `normcheck` | surfaces of the built track that would shine wrongly: normals that are zero, not length 1 or pointing down on ground/road, broken texture coordinates and tangents |
| `seethrough` | SEC [step] : places where the sky shows through the ground: small patches of sky below the skyline in driver views, both ways |
| `floatfar` | SEC .. : things and trees standing clearly above or below the real ground (height tiles); lists the worst places. Cause to look for: g_() in things32.py gives an average height outside the loaded ground |
| `sides` | A B : both sides of the asphalt of the new road from km A to B every half metre: a hole (no solid ground at all) or a drop of more than 30 cm within 1.5 m of the edge that no rail, fence or wall guards |
| `roadcheck` | NAME : checks circle/roads_NAME.py and lists what is still untraced |

**Finishing**

| Tool | What it does |
|---|---|
| `layouts` | start places, AI lines, map pictures and menu files for the track folder out/track. Open road from A to B; the starts come from road.json ("starts": id, name, s = metre (negative: counted from the end), dir = 1 or -1, text) |
| `life` | sounds of streams, forest and villages, chimney smoke, bells, cows and morning mist: fills the place tables of kit/extension/road_*.lua -> out/track/extension/. Run after publish.sh |
| `teleports` | teleport places along the road for a server -> out/server/csp_extra_options.ini, welcome.txt and data/teleports.json : every 1.5 km (every 750 m under 6 km) a spot named after the nearest village, 6 places each, beside the lane where there is free level ground |
| `traffic` | lanes for the game's traffic modes -> <start>/data/traffic.json. Two open lanes, one each way, from the middle line and the road edges. "check" looks for kerbs, islands, walls and missing asphalt under the cars |
| `cameras` | replay cameras beside the road; "vox" first (what blocks the view), then without a word |
| `prog` | where the game thinks a point of the AI line lies (0..1). It adds up 1000 tiny single precision steps between two points, so a metre far from the map centre counts for up to 1.3 of one near it. |
| `serverfiles` | the small set of files a server needs, without models |
| `serverpack` | [start] : everything to run a server of the finished track -> out/server/pack (copy its contents into assettocorsa/server), with teleports, 24 places and cars every player has |
| `stream` | [SRC DST] : splits a finished track so that the game keeps only what is near the car in graphics memory. Nothing is thinned out. |
| `streamlib` | the parts of stream.py that run in several processes at once |
| `install` | [SRC] : copies out/stream/track into the game as its own track (name: "track" in road.json). Refuses while the game runs. Touches no other track |
| `release` | the zip to share -> out/zip/ : the track, the server pack, credits and a guide. Stops if game cars, backups or private words are inside. After final.sh and stream.py |

**Shell scripts**: `prep.sh`, `base.sh`, `allsec.sh`, `section.sh NAME`, `see.sh`, `publish.sh`, `final.sh`; `slot.sh COMMAND` waits for a free place (limits how many sections build at once when several helpers work); `low.sh` lowers the priority; `t_game.ps1` takes pictures in the game.

## The building blocks in `scripts/`

Written for v33 and used through `shim.py`. The scripts with numbers at the end (`tree25`, `rock32`) are the version in which they were made; the highest number is the valid one.

| Script | Content |
|---|---|
| `kn5full.py`, `knlib.py`, `kw.py` | read and write track files |
| `things32.py`, `more32.py`, `kit32.py` | walls, fences, signs, lamps, bus stops, chapels, drains, crossings .. as functions |
| `xhouse.py`, `xspec.py` | houses, windows, balconies, yards, gardens |
| `tree25.py` | trees from branches and leaf sprays, leaf pictures |
| `rock32.py` | fine layers of slopes and rock, wall pictures |
| `look.py`, `rr.c` | picture of track files without the game: ray tracer in C, called from Python |
| `tm3794.py`, `where.py` | coordinates; folders from `local.json` |

`python circle/look.py` (through `see.sh`) is the most used tool of all: seconds instead of a minute in the game.
