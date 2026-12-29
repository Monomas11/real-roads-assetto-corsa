# How a real road becomes a track

## The idea

Everything hangs on **one line**: the middle of the road, one point per metre, with height, width and side slope. Every house, rail, tree and painted dash is placed by "metres along the line" and "metres sideways". So the line is made first, very carefully, and never moved after the details have begun.

Three kinds of knowledge are laid over each other:

| Source | Knows | Does not know |
|---|---|---|
| Height scan (LiDAR, 1 m grid) | shape of the ground, banks, walls as steps, road surface | bridges, anything rebuilt after the flight, what a wall is made of |
| Aerial photo (0.25 m) | asphalt edge, painted lines, roofs, yards | anything under trees or in shade |
| OpenStreetMap | route, side roads, houses, streams, crossings, bus stops | exact place (1-5 m off), looks |
| Forest service stand map | tree species per stand | single trees |
| Street View (only looked at) | what everything looks like: rails, walls, signs, houses, lines, plants | exact places |

The automatic part does what the first four know. The survey adds the fifth, and that is what makes it look real.

## The chain

```
new.py      route from map -> folder, list of tiles
prep.sh     findtiles getdata osm places      downloads
            demgrid                            heights in one grid
            line                               road middle from paint, asphalt colour and heights
            edges                              asphalt edge and painted edge lines
base.sh     fixline                            your corrections of the line
            axis                               calm line in space: 1 m points, bridges, slope, roads that join, sections
            refine calm                        heights without false bumps, calm edges, traced edges
            lay                                what stands beside the road: walls, rails, pavements, bays
            ground                             ground mesh, finer near the road, side roads cut in
            build                              asphalt, side roads, barriers, painted lines
            autospec facts                     first description of every section
section.sh  cover                              what grows or lies where
            skin                               ground with its materials, water
            houses things rails                buildings; walls, signs, pavements; guardrails
            sink taken                         ground under pavements down; map of what is occupied
            plants detail                      trees, undergrowth, grass, hills; fine layers on slopes and rock
            clearlane tuftcut twigs hard       nothing grows in the driving space or on asphalt
            wear shoulder underlay             cracks, edges; closed ground without gaps
final.sh    publish                            all pieces into one track folder, starts, AI lines, menu
            life teleports traffic cameras     sounds, places for a server, traffic lanes, replay cameras
            check grid ride obstacles          measurements
            serverpack stream                  server folder; pieces that are loaded near the car
```

## The road line

1. The router gives a rough path from the map (metres off in bends).
2. Every half metre a cross-section of aerial photo and heights is sampled. Paint is bright and narrow, asphalt grey and flat, the edge has a height step or a colour change.
3. The best path through all cross-sections is searched as a whole, so one shadow cannot pull the line aside. Dashes of the centre line prove the middle; elsewhere it is the middle between the edges.
4. The line is made calm with a "ruler" of about 40 m: real roads are straights, arcs and transitions. **A line that wobbles 20 cm is measured correctly and still wrong**; drivers see and feel it at once.
5. Height: the scan's profile along the lane, smoothed so that the second difference per metre stays near 0.001, with bridges put in as straight spans, and fine bumps of 1-2 mm added again on purpose.

## The ground

A triangle mesh, 0.5-1 m near the road, coarser outwards, up to 200 m; hills beyond as a coarse mesh with painted texture and distant tree groups. Near the road the measured ground is blended into the road's own edge. Side roads are cut in for about 45-60 m and closed with a barrier. Walls and rock faces are separate meshes, because a height grid cannot be vertical.

A closed layer lies 10 cm below everything (`underlay.py`), so no crack between two meshes shows the sky.

## Scenery

- **Houses:** outline from the map, height from the scan, roof colour from the photo, walls and windows from the description or plausible.
- **Forest:** species shares from the stand map; 3D trees up to ~40 m, simpler ones behind, groups on far hills. Bushes and tall weeds along the edge of the wood hide the bare trunks, as in reality.
- **Near the road:** the last thing that made new stretches "as crisp" as the first ones: several fine layers of tufts, weeds, stones, soil edges and leaf litter within a few metres of the asphalt.
- **Wear:** cracks, patches, darker wheel tracks, crumbling edges, gravel washed onto the lane.

## Physics in Assetto Corsa

The game decides by mesh name. A name that starts with a number and a key from `surfaces.ini` is solid: `1ROAD_..`, `1GRASS_..`, `1GRAVEL_..`, `1WALL_..`. Everything else is only seen. Rules that must hold are in `06_TOOLS_AND_FILES.md`; breaking them crashes the game or lets cars fall through.

## Loading only what is near

A 100 km track in full detail needs ~19 GB of graphics memory. `stream.py` splits it: everything solid, far things and one store of all pictures and materials are normal models; the rest is cut into 500 m pieces that `stream.lua` (a track script) creates near the car and throws away behind it. Nothing is thinned out. Result: 6.5-9 GB including the game. A short road is finished the same way, it costs nothing.
