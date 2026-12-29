# How to trace the roads of a section exactly

Work from the project folder. NAME = section (`circle/sections.py`). s = metres along the road (km x 1000), l = metres sideways from the road middle, right positive, left negative, seen driving with rising s. Result: `circle/roads_NAME.py`, corrected `circle/lines_NAME.py`, corrected `circle/spec_NAME.py`, notes `survey/roads_NAME.md`.
Why it matters: after the first drive the complaints were always the same: widths wrong, lines wrong, junctions and side roads missing, asphalt colour not like in reality, pavements wrong, bus stops and petrol stations not drivable.

## Look
Put `ONLY=NAME` before every python command (example: `ONLY=c000 python -W ignore circle/tracesheet.py ...`), other people write the other sections at the same time.
- `python -W ignore circle/tracesheet.py 1.50-1.68 out/t_NAME_1.jpg [half width 24]` : aerial photo straightened, 90 m per row, 20 dots per metre, grid 10 m / 4 m. Red = asphalt edge now, yellow = edge line, orange = side roads now (id, `grav` = gravel), cyan = areas, white = traced lines. At most 2-3 rows per picture, so you can read it to 0.1-0.2 m.
- `python -W ignore circle/topsheet.py 1.5 40 out/top_NAME.jpg` : north-up map view with grid east/north from the road middle at that metre. Use it at bends, roundabouts, big junctions, forecourts: sideways metres are distorted there.
- Street View (built-in browser): links in `out/sec/NAME/views.json`; more: `python circle/views.py km[:angle[:pitch[:fov]]]`. Look every 20-25 m in villages and at junctions, every 40-50 m on open road, in BOTH directions. Pictures are for looking only: never save, copy or use them. Keep to your own tab. Close it at the end.
- Where trees or shade hide the road in the aerial photo, take the width from Street View: compare with a lane of known width before/after, with 3 m dashes, 0.12 m lines, 0.5 m crossing bars.

## circle/roads_NAME.py (plain Python lists)
A point is `(s,l)`, or `(s,east,north)` read from topsheet.py (s = the metre given there).
- Both EDGE lists are needed as soon as the file exists (`roadcheck.py` refuses empty ones). Where the red line of tracesheet.py already fits, copy its values.
- `EDGE_L=[(s,l),..]` (l negative), `EDGE_R=[(s,l),..]`: the real edge of the main road's asphalt, or the kerb face. Cover the whole section from first to last metre; points where it changes, at least every 50 m, straight in between. At mouths run straight across. Real narrowings and widenings (turning lanes, islands) belong in it, bus bays do not.
- `SIDE=[([points],width or [width per point],'asph'|'grav'),..]`: every visible side road, drive, farm track, field entry, from the edge of the main road outwards, 50-60 m long or to its real end (house, gate). Give more width at the first points so that the mouth is as wide as in reality. The builder rounds the corners a little.
- `OSM_OFF=[id,..]`: drop the orange map road when your SIDE replaces it. If the orange one fits, leave it. A dropped road must be traced as far as it matters (60 m), and never drop roundabout rings.
- `AREA=[('asph'|'grav',[corners]),..]`: other drivable surfaces: bus stop bays, petrol station forecourts, car parks, wide corners, lay-bys, yards open to the road. Corners must reach 0.3 m into the main road so no strip of grass stays between. Do not cover grass islands or houses: use several shapes.
- `LINES=[('solid'|'dash A B',[points],width),..]`: painted lines that are not the centre line or edge lines: give-way line `('dash .5 .5',..,.5)`, stop line `('solid',..,.5)`, turning lanes, bus bay marks `('dash 1 1',..,.12)`, side-road centre lines, parking bays. Zebra crossings, arrows, words, hatching stay in the spec (`zebra()`, `arrow()`, `busword()`, `hatch()`).
- `TONE=[(s0,s1,'dark'|'mid'|'normal'|'light'|'pale'),..]`: colour of the lane in Street View in dry even light compared with the white lines. dark = fresh black, mid = few years old, normal = usual grey, light = old light grey, pale = bleached, almost concrete. Change only where a real joint is visible.

## Correct as well
- `lines_NAME.py`: `C` centre line and `E` edge lines (solid / dash / none), exact start and end metres. The edge line is painted 0.35 m inside EDGE; `none` at kerbs without line.
- `spec_NAME.py`: pavements (`pave`, `kerb`): side, start, end, width, and OPEN at every side road, drive, area. Walls, fences, hedges, rails, poles, signs, lamps, bins: none may stand on EDGE, SIDE or AREA surfaces. Numbers written as `R(..)`, `L(..)`, `r_`, `l_`, `pave` move with the edge; plain numbers do not, check them wherever the edge moved more than 0.2 m. Bus shelters stand behind the bay, pumps and canopies stand on their real place on the forecourt with free lanes (see the petrol station pieces in the finished specs). No simple cars, buses, tractors.
- Anything Street View shows and the spec lacks: add it (`survey/HOWTO_SPEC.md`).

## Finish
`python -W ignore circle/roadcheck.py NAME` must say `problems 0`; draw the whole section once more with tracesheet.py and check every row: red on the real edge, orange/cyan on the real asphalt. Do NOT run base.sh, build.py, ground.py, refine.py, publish.sh or install.py, do not touch other sections, shared files or git. Never start or stop a program you did not start. Report: what was wrong and corrected (counts), bus stops and petrol stations, doubtful places with metres, and far landmarks you saw from the road (hill churches, masts, ski jumps, flags) with metre and direction.

## How it reaches the track
Your files take effect only when the main session runs `bash circle/base.sh` (a few seconds to minutes) and then your section again. Do not judge road, lines, side roads and areas in pictures before that. An edge may lie on the other side of the measuring line where that line leaves the road (down to 1.5 m). Never define the same function twice in a spec file: the later one silently wins.
