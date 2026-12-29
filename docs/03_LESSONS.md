# Lessons: how it looked, why, what helped

Search here first when something is wrong. Everything below really happened.

## The game crashes or does not start

| Seen | Cause | Cure |
|---|---|---|
| Crash while loading, `AISpline::calculateNormals` | an AI line point lies on or under the road surface, or on a mesh edge | every AI point 0.35 m **above** solid road, with a solid face directly below |
| Whole picture black | a material with gloss or fresnel exponent 0; 3D grass on upright faces | exponents at least 1; grass only on faces that point up. If it still happens once in many runs, repeat at least 5 times before believing any cure |
| Crash after teleports with the streaming version | old Custom Shaders Patch (0.2.7) | 0.2.11 or newer |
| Driver thrown out while joining a server, no message | `models_*.ini` or `surfaces.ini` differ from the server's | the same build for everybody. Models themselves are not compared |
| The game never starts in a test | screen locked | check idle time and lock before every test |
| "The car is slow, very much drag" | handbrake | ask before searching |
| Mesh missing or broken | more than 65,535 corners in one mesh | split |

## Driving

| Seen | Cause | Cure |
|---|---|---|
| Road "squirly", "swirly" | the line follows every measuring error of 10-20 cm | ruler smoothing over ~40 m; judge asphalt, edge lines and centre line together |
| Bumps in random places | bushes, cars or roofs left in the height data; bridge ends; hand-made patches | `refine.py`, `humps.py`; measure with `ride.py`; real roughness only 1-2 mm |
| "Slopes up" at the edge | a cover that is only seen (rock foot, leaves) lay up to 1.3 m over the lane | nothing merely visible may cross the edge line; test painted lines too, not only solid ground |
| Outer metre curls up or down | bank or ditch height bled into the asphalt | the lane keeps its cross slope to the edge |
| Roundabout tilted, wavy | height data older than the roundabout | its own plane (`OLDGROUND`), shape from the photo |
| Bridge in a dry forest | a gully next to the road looks like a gap under it | `NO_BRIDGE`; compare every bridge with map and photo |
| Road crosses a ravine on a bridge that does not exist | the map cuts the bend | trace the real bend from the height picture |
| Car falls beside bridges and walls | ground missing or 0.6-2 m lower right at the asphalt | `shoulder.py`, `edgegap.py`: solid shoulder or a rail |
| Road looks real but drives like glass | the solid road is perfectly smooth, every asphalt has the same grip, no sound | `feel.py`: a thin invisible solid skin a few mm over the asphalt with short bumps where cracks, repairs, lids and bridge joints are drawn, and its own names for grip, sound and vibration |
| The new skin was there on some stretches, on others the car drove on the old road | solid meshes many kilometres long: the game loses the wheels on them | pieces of 100 m of road; always look with a wheel log at which surface is really under the wheels |
| Fear of a bumpy road | long invented waves feel wrong at once, short ones feel like asphalt | only bumps shorter than 3 m, most under 9 mm; `feelcheck.py` refuses added waves over 5 m |
| A bend leans the wrong way for a few metres | cross slope read from noisy height data | `retilt.py`: compares the built tilt with the scan over 25 m and turns only clear errors, with everything beside the road |
| Rain changes nothing | the free Custom Shaders Patch has no rain (log: `Rain FX disabled: not available yet`) | nothing to repair; the puddle materials are listed in `ext_config.ini` for the version that has it |
| Drove through a wall | `KEY=WALL` written into `surfaces.ini` | no WALL entry: the game knows `1WALL_` by itself |
| Side road was there for wheels but not seen | one mesh with two patches 17 m apart in height is skipped by the game | cut meshes into height bands |

## Lines, pavements, junctions: what the test driver complained about most

- **Lane that just ends, line that leads nowhere, right lane into a pavement.** Do not copy the photo blindly; draw a junction that makes sense. Every lane begins and ends with a taper, arrows match the lanes, centre lines run on or stop at a junction for a reason.
- **Lines painted twice** at bus stops and crossings: one owner per line; the centre line stops at zebra crossings.
- **Pavements** wavy, torn, interrupted, with high stubs between two drives. Constant distance from the road, continuous, lowered at drives, no piece shorter than ~10 m.
- **Lamps, signs, posts, trees on the road or in the river.** Places were read in metres from the middle, then the road was widened. Measure from the real edge (`edge()`, `R()`, `L()`), and run `posts.py`, `treecheck.py` after every change of width.
- **A wide mouth on one side widened the other side too:** each side has its own edge.
- **Railings and kerbs across side roads:** openings must follow the mouths. Never close gaps in rails automatically: lay-bys and forest tracks need them.
- **Automatic guesses are wrong half of the time:** 21 of 37 line suggestions, about half of the rails placed by slope, false yards in 13 places on one road.
- There is no public data for lane layouts in junctions. OpenStreetMap knows pavements only in parts.

## Looks

| Seen | Cause | Cure |
|---|---|---|
| Trees see-through | small versions (mipmaps) of leaf pictures have soft transparency | hard-edged transparency in every mipmap; look with the file's own mipmaps |
| Leaves glow at sunset, plants too bright in shade | the plant shader takes much more ambient light | compare picture x ksAmbient and picture x ksDiffuse **separately**: plants 0.38-0.60 of the road. Trees: ambient x0.55, diffuse x1.4 |
| Grass and bushes glow in the headlights | plant values that are right by day are too high for lamps: at night the plants were as bright as the road, with black ground around them | second set of values after sunset: `VALUE_n` night, `VALUE_n_OFF` day, `CONDITION=PLANTS_DARK` (sun angle) in `ext_config.ini`; about 0.7 x ksAmbient, 0.4-0.6 x ksDiffuse. Materials near the car are called `near_..` and need their own lines (`stream.py` writes them) |
| Road looks too new, edge cut with a knife | cracks were drawn but faded until nobody saw them; asphalt ended in a straight line | `worntex.py` + `worn.py`: webs of cracks, long cracks and repairs only where Street View shows them; an irregular strip of soil, gravel, leaves or grass over the edge where no edge line is painted |
| Grass too green | textures from libraries are too saturated | saturation x0.75, compare with Street View in sun **and** shade |
| Trees artificial, bland | few big leaf cards, one species | leaf pictures made of single leaves, species from the forest map, thousands of different trees |
| Trunks stand on bare lawn | no undergrowth | bushes and tall weeds at the edge of the wood, leaf litter below |
| Hills without trees, plain colour | far ground nearly black, no trees beyond 200 m | painted forest and meadow, tree groups up to 3 km |
| New stretch less "crisp" than the old one | the fine layers were missing, not the texture size | several layers of tufts, weeds, stones, soil edge near the road (`detail.py`): per km about 200,000 tuft, 100,000 weed, 70,000 plant and 200,000 rock triangles |
| Gravel places cut out with scissors | hard triangle borders | one surface per place, soft blended edge, stones and weeds over it |
| Sky through thin cracks | meshes that only touch | a closed layer 10 cm below everything (`underlay.py`) |
| A bank over the lane that you can drive through, right at a joint | the closed layer was made from the new road's ground only and did not know the finished road beside it | `underlay.py` must read the asphalt of **both** roads at a joint. Then measure the layer against every road's surface |
| Rock and grass flicker on a joined road | the ground was there twice in the same place: base ground and finished sections. Happens when `build.py` ran before the sections lay in the track folder | `examples/loop/oneground.py` after `join.py`; single roads: `publish.sh` first copies the sections, then runs `build.py` |
| A huge green sheet across the road, solid, far from the road it belongs to | far ground of a neighbouring road has triangles up to 900 m long; they were kept or dropped as a whole, and the road check looked only at small near triangles | `examples/loop/roadclear.py` splits them at the border between the roads, lets nothing go where no other ground is below, and cuts any ground over asphalt. `examples/loop/oversheet.py` measures every road against triangles of every size; `stream.py`, `install.py` and `release.py` refuse files that it has not found clean |
| Green streaks flicker through the asphalt of a yard | the coarse ground under it lies at exactly the same height, and only grass was compared with grass | every paved surface removes the ground under it (`oneground.py`); `flicker.py` measures the area where ground is within 1.5 cm of asphalt |
| Worn road beside a perfect driveway, a knife-sharp line between them | cracks, tone and wear are laid only on the lanes | `mouthblend.py`: the road's own asphalt runs out over the first metres with a ragged fading border, some cracks run on |
| Asphalt yards in the river bed under a bridge | outlines from a map or from a brightness mask do not know height | nothing paved more than 2 m below the road beside a bridge; look under every bridge once |
| A step needs minutes for work that should take seconds | `np.bincount` over hash numbers asks for gigabytes every time | `np.unique`; when something is slow, first look **where** it is slow (a thread that notes the current line every 0.25 s is enough) |
| Grass through asphalt and pavements | ground at the same height | ground 5-10 cm lower below them (`sink.py`, `hard.py`) |
| Black signs | the same picture name in two files: the first loaded wins | new name for every changed picture |
| Rock netting, rails too white | taken from the material library | real rails are dull grey zinc; compare with the asphalt beside |
| Houses all grey-beige | nobody described them | describe every house within 40-50 m |
| Low-poly cars, tractors | "remove low poly vehicles" | none at all |

## Traffic and replay

- 100 cars are far too many, **20 feels right**. The stock Traffic mode of the patch starts at 100 and is not recorded in replays: own mode "Light Traffic" and an app that draws the cars in replays.
- Cars that stop when you overtake, crawl in bends, or stand still: speed zones from curve radius and gradient, and give the cars a wide view of the player.
- Kunos cars make good traffic, but may not be passed on: each player makes them from the own game.
- Replay cameras belong **outside**, beside the road, one per ~180-200 m, each seeing the car freely (`cameras.py` tests it against all walls and leaves).
- The game's progress value is not the share of metres or AI points: off by up to 680 m. Convert with measured values (`prog.py`).

## Graphics memory and speed

- Joining files saves no memory: the game shares equal pictures by itself. Meshes one level deeper than the root of their file are never skipped: a third of the frame rate. Keep them directly under the root.
- `loadKN5Async` never gives memory back; creating meshes with `createMesh` and `dispose()` does.
- Whoever films or flies fast must wait until the pieces near the camera are there.

## Unpainted village roads

| Seen | Cause | Cure |
|---|---|---|
| Line 1-3 m beside the road | no paint, shade, yards at road level | trace by hand, `TRACE_LINE` |
| Meadows brown with high weeds | land cover undescribed | `LAND` in the spec: 'lawn', 'rough' |
| Church a bare grey block, sheds without doors | the map gives only an outline | describe every one near the road; `SKIP` it and build the church from the kit |
| Unevenness at the edges looks terrible in `ride.py` | the measuring track was wider than the road | track stays inside the asphalt now |

## Working

- Measure what the person drives in, not a working copy; finished files are the truth.
- A tool that ran fine on 100 km can fail on a short road: no houses, no walls, no map objects. Every list may be empty.
- Repaired once in the wrong step: the older step brought the fault back at the next build. Correct in the step that makes the fault.
- Two processes writing into the same `out/` folder break each other. One `final.sh` at a time.
- Builds at normal priority made the person's game stutter: always `low.sh`.
- Windows: `\r` in lists from Python (`tr -d '\r'`), output encoding (`PYTHONIOENCODING=utf-8`), files held open by another process.
- Pictures from the offline preview are good for places and shapes, not for brightness.
- **A piece of road was not drawn in one session** (kerbs, rails and cracks were there, the asphalt was not; the next start showed it again). Files, spheres, materials and cache were right, 50 pictures and two drives never showed it, so the cause is NOT known. Answer: `roadnet.py`, a second visible layer 2 cm below, cut at other places and loaded in another way. Proof: switch the normal pieces off and drive over it in the cockpit view.
- Judge such a test from the driver's seat. With the road switched off, the free photo camera moved its near clipping distance out to several metres and cut off everything close, which looked like a missing layer.
- Under a new bridge or path never cut the bank away, lower it: one sees the sky through the hole from the side.
- The autopilot turns round where the driving line runs the other way: stops in a test drive are then no obstacle. Compare the place with the direction of the line first.
