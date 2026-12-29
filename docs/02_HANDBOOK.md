# Handbook: a new road from its name to the installed track

Commands run in Git Bash. In the new folder every call begins with
`cd <Documents>/road_NAME; . circle/low.sh; export PYTHONIOENCODING=utf-8`

## Step 0: which road

```
python roadkit/new.py predmeja "Lokavec - Predmeja" 45.91866,13.89265 45.93523,13.87744 --near
```

- Points as `lat,lon` or as a place ("Predmeja, Slovenia"), in driving order. `--near` writes nothing.
- Read the answer: road numbers and lengths ("609 3.5 km"), total length, corners over 60 degrees. A corner that is no hairpin or junction means a wrong turn: add a VIA point on the right road. The router likes village streets and by-passes.
- A place name puts the end somewhere in the village, often at the school or church, with a false start through side streets. Use the coordinates of the junction. For a whole numbered road take the junctions where the number begins and ends (OpenStreetMap relation, or read the number along the route).
- Without `--near` the folder `../road_NAME` is made. Then correct `road.json` by hand: `title`, `from`, `to`, and in `starts` the `name`, `id` (small letters), `s` (metres, negative = from the end) and `dir`. Add starts in the big places on the way: `{"id":"col","name":"Col","s":7300,"dir":1,"text":"..."}`. The first and last 60 m are needed for the barrier.

Length: 5-25 km is one good job. More works the same way, only longer; the circle was done as halves.

## Step 1: data and road line

`bash circle/prep.sh` (safe to repeat, finished downloads stay; run again when a server failed).

Then **look at every `out/look_NN.png`**: aerial photo pieces every 60 m, the found line on it.
- The line must lie on the middle of the asphalt. In the forest shade it may look odd: judge by the road before and after.
- `newroad` prints other possible places for the line. Take only those that sit on the painted middle. In the circle 21 of 37 were wrong (edge line, kerb, yard).
- `python circle/plansheet.py 3.3 3.5` draws a part again (`out/part_3.30_01.png`), `python circle/topsheet.py 3.4 40 out/x.jpg` one place larger with a grid in metres.

**Roads without painted lines need the most care here:** nothing proves the middle, and the line can be 1-3 m off in shade, at yards and at wide junctions. On a 4 km village road four places had to be traced by hand.

`topsheet.py` needs the finished axis: run `base.sh` once first, look, correct, run it again. It prints the coordinates of the picture's middle; add the grid numbers to them.

Corrections go into **`circle/fixes.py`** (every table is explained there):
| Seen | Table |
|---|---|
| line jumped onto a yard, a parallel road, an edge line | `FIX_LINE=[(1.20,1.34)]` |
| map cuts a bend, line crosses a ravine | `TRACE_LINE` with points read from `topsheet.py` |
| a suggestion of newroad is right | `NEWROAD_OK=[1.83]` |

## Step 2: the road itself

`bash circle/base.sh` (seconds to a few minutes). Read what it prints:
- **bridges**: compare each with map and photo. Not a bridge there: `NO_BRIDGE`. In hills a culvert or a deep gully beside the road often looks like one. A bridge that is missing: `BRIDGE`.
- **tightest radius**: below 10 m look at the place from above; real hairpins are 9-15 m.
- **grade**: over 14 % on a public road is suspicious.
- **side roads joining**: look at junctions with `python circle/jn.py; python circle/jnsheet.py` (pictures `survey/jN.png`).

Then `python circle/ride.py` after step 6, or `python circle/check.py` once the pieces are published, for bumps.

Traced knowledge comes in the same way: `circle/roads_cXXX.py` (real asphalt edges, side roads, yards, lines, tone) and `circle/lines_cXXX.py` (solid, dashed, none) per section, written in step 4. After any change in them or in `fixes.py`: `base.sh` again, then the sections it touches.

`data/sections.json` holds the sections, about 2 km each, named by their first km: `c000`, `c002` ..

## Step 3: first scenery

`bash circle/allsec.sh` or `bash circle/allsec.sh c004 c006`. 3-5 minutes per section, four at once. The last line of each must end with `[] {}`; `ST_` and `KP_PLANT` hits are far tree pictures and may stay. A failed tool names its log.

Look: `bash circle/see.sh c002 a 2.2 2.8 3.2:180` -> `out/a.png`. Angle 180 looks back, 90 to the right. Further numbers: metres sideways, eye height, metres back. Only this one section is loaded: sky at its ends is normal. **Look from both directions, and from 1.2 m height**, not only from above.

## Step 4: the survey (the step that makes the quality)

One helper (subagent) per 1-3 sections, at most 6 at a time, each with `survey/BRIEF.md` (in the road folder) as its order plus the names of its sections and the folder. Use a capable model: this is judgement, not typing. 28 km took six helpers 70 minutes. Without helpers do it yourself, section by section.

They write `spec_`, `roads_`, `lines_cXXX.py` and notes, build and compare their own sections, and report corrections for `fixes.py`. You own the tools, the line and `fixes.py`.

While they work: do not run base.sh (it changes the ground under them). When all have reported:
1. enter their `fixes.py` lines, look at contradictions at section borders;
2. `python circle/roadcheck.py cXXX` for every section with a `roads_` file: `problems 0`;
3. `base.sh`, then `allsec.sh`;
4. look yourself: one picture per 100 m forward, every 200 m back. Compare 10 random places with Street View.

Reading Street View: `python circle/views.py 1.05 1.20:180` prints links. The built-in browser shows it; wait until sharp. Its `fov` is the vertical angle. Never save the pictures.

## Step 5: search for faults over the whole road

Run them together, they are independent (each under a minute for 10 km). They need published pieces: `bash circle/publish.sh` first.

| Tool | Finds | Good is |
|---|---|---|
| `check.py` | holes, steps, grass over the road, buried paint, things in the lane | all 0 (a start gate or tree hit: look) |
| `obstacles.py` | anything within the driving space | only high leaves |
| `mouths.py` | things on side roads, bays, forecourts | empty |
| `posts.py` | posts and signs on asphalt, in water, sunk | 0; `write` moves them |
| `treecheck.py` | trees on hard ground or in water | 0 |
| `across.py` | large triangles through the driving space | none near the road |
| `overlap.py cXXX` | gravel or patches lying over asphalt | only decals |
| `linecheck.py` | kinks and scraps in painted lines | over 4: 0, scraps 0 |
| `walkcheck.py` | pavements missing or interrupted | explainable |
| `edges: fringe.py` | ragged strips of asphalt at the edge | none; `write` corrects |
| `watercheck.py` | water lying at road height | none |
| `normcheck.py` | faces that would shine wrongly | none on the road |
| `seethrough.py cXXX` | sky through the ground | 0-2 tiny patches |
| `floatfar.py cXXX` | floating or sunk things | none near the road |

A hit is a place to look at, not a proof: about half are false alarms of the tool. And no hit is no proof either: all lines passed when the driver saw crooked ones. **Look.**

## Step 6: finish

`bash circle/final.sh` puts the pieces together and makes starts, AI lines, map, sounds, teleports, traffic lanes, cameras, server files and the loading pieces. The result is `out/stream/track`. Read all printed blocks:
- grid: every place `OK`, 24 places per start, "server places bad: 0";
- cameras: "car seen" about 98-99 %, emergency 0-2 ("length in the game" is the game's own measure and longer than the road, that is right);
- ride: median acceleration about 1 m/s2 at 90 km/h; look at the worst places, hairpins are naturally higher;
- trafficcheck: gap between the lanes 2.8 m or more, on narrow roads less (2.6 m on a 5.5 m road); a "ground loop" is a kerb or edge under a car.

`circle/ext_config.ini` holds the look settings (plant brightness, lamps, grass). Change it there, never in `out/`.

## Step 7: in the game

With the game closed `python circle/install.py`. Then, only if the computer is idle and unlocked:

```
powershell -NoProfile -ExecutionPolicy Bypass -File circle/t_game.ps1 -Name first -Km "0.1 0.8 1.6r 2.4" -Hour 12.5
```

It starts the game, photographs the places, closes it and restores the settings; pictures in `game/first`. Look at midday, about 8:00 and 19:00. Things only the game shows: black signs, wrong brightness, missing pieces, shadows, wrong reflections. Then drive it with the person, or ask them to: a driver finds in ten minutes what checks do not.

After changes: sections -> `final.sh` -> `install.py`. A change of the version number in `road.json` keeps the zips apart.

## Step 8: share

`python circle/release.py` makes `out/zip/NAME_VERSION.zip` with track, server pack and credits. See `07_GAME_SERVER_SHARING.md`. Uploading it anywhere needs the person's yes.

## Which command after which change

| Changed | Run |
|---|---|
| `fixes.py`: line | `base.sh`, all sections, `final.sh` (metres may shift!) |
| `fixes.py`: rest, `roads_`, `lines_` | `base.sh`, touched sections, `final.sh` |
| `spec_` | that section, `final.sh` |
| only signs or walls | `SEC=cXXX python circle/things.py`, then `rails`, `clearlane`, `hard` run again in the full `section.sh` before the end, `final.sh` |
| `ext_config.ini`, starts in `road.json` | `final.sh` |

## Last step: give back what you learned

See `CONTRIBUTING.md`, "For Claude". Note faults and cures in `survey/NOTES.md` while you work, then this takes minutes.

## Other countries

Which countries have the data, with tested sources: `docs/08_COUNTRIES.md`.

`new.py` stops outside Slovenia, because these sources are Slovenian:
| What | Tool | Replace by |
|---|---|---|
| heights 1 m (ARSO/GURS LiDAR) | `findtiles.py`, `getdata.py dem` | the country's LiDAR terrain model, 1 m or better |
| aerial photo 0.25 m (GURS) | `getdata.py photo` | the country's official photo service (WMS/WMTS), 0.25 m or better |
| tree species (forest service) | `cover.py` | a species map, or fixed shares from the survey |
| grid D96/TM | `scripts/tm3794.py` | any metric grid; keep names and meaning of `tm(lat,lon)` |
| signs, houses, hayracks | survey, `scripts/things32.py` | that country's look |

Write the new data into the same files and grids (`dem/`, `ortho/`, `data/`) and everything after `prep.sh` works unchanged. Without 1 m heights the quality cannot be reached: banks, walls and ditches come from them.
