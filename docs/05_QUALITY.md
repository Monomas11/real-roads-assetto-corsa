# What "the same quality" means

The measure is the Idrija circle, a free 120 km map made with these tools. If it is installed, drive or photograph Godovič - Hotedršica before you judge your own.

## What drivers wanted (said while testing the first tracks)

- The road "perfect to drive": smooth, calm lines, real width.
- **It has to make sense.** Not broken matters more than exactly like the real world.
- Every junction right, side roads drivable for a few metres and then blocked. Bus stops and petrol stations drivable.
- Everything Street View shows, first; then make it beautiful. "Don't be afraid to make more detail than needed, I can always strip it down later."
- Detail also away from the road; hills with trees; landmarks that are seen from far (a flag, ski jumps, churches).
- The right kind of forest, natural colours in sun, shade and at sunset.
- No low-poly vehicles. About 20 traffic cars, if traffic at all.
- Replay cameras outside the car. Several starts. Many teleport places to meet friends. A server for at least 10 players (we make 24 places).
- No questions while they are away: decide, build, report. The whole job at once, not in small portions.
- Plain language in reports, no tool names.

## Numbers

| Thing | Value |
|---|---|
| Asphalt outside the white edge line | 0.35 m |
| Lane width | measured; main roads 2.75-3.25 m, minor roads down to 2.3 m |
| Edge and centre lines | 0.12-0.15 m wide; dashes as in reality, often 3 m paint / 3 m or more gap |
| Fine unevenness | 1-2 mm short waves; no step over 1 cm |
| Side roads | drivable ~45 m, then a barrier |
| Guardrail | from about 0.5 m outside the asphalt; ends sloped into the ground |
| 3D trees | up to ~40 m from the road, single trees different from each other |
| Plants against road brightness | 0.38-0.60 in sun and shade |
| Grip | asphalt .97, grass .60, gravel .70 |
| Replay cameras | one per 180-200 m, car seen 98 % |
| Teleport places | one spot per 1.5 km, 6 places each |
| Triangles seen at a typical place | 5-6 million |
| Files | about 200-250 MB per km |
| Speed | above 60 pictures a second at 4K on an RTX 4090; about 8-9 GB graphics memory |

## A road is finished when

- [ ] the line was looked at from above along the whole length, and every bridge and hairpin compared with map and photo
- [ ] every section was surveyed in both directions, and everything found is built or listed as left out
- [ ] pictures from the driver's seat were compared with Street View at least every 150 m
- [ ] all checks of handbook step 5 were run and every hit looked at
- [ ] every junction, bus stop and yard: nothing stands in it, its lines make sense
- [ ] every village: houses described, pavements continuous
- [ ] `final.sh` ran without a failure, all places of all starts OK
- [ ] it was seen in the game: midday, morning, evening; cameras, teleports, traffic
- [ ] the credits are complete, no private data in the files
- [ ] the report says what is estimated and what was not tested
- [ ] `feelcheck.py` says FEEL OK

## Typical estimates to mention

Width under trees (+-0.3 to 0.5 m), house backs and houses without Street View, colours of what was only seen from above, poles between surveyed places, everything rebuilt after the height flight.
