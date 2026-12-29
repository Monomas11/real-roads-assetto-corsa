# Loops, and joining a new road to a finished track

The starter builds one open road with a barrier at each end. The files in `examples/loop/` come from a finished 92 km loop with two joined roads. They are examples to read, not tools to run: they name that track's own places.

## Closing a loop

A closed road is the same line whose last point is the neighbour of the first.
- `road.json` gets `"closed": true`. Tools that look ahead or back (`cameras.py`, `teleports.py`, `prog.py`) already obey it. In `base.py`, `calm.py`, `line.py` and `traffic.py` the ends must be treated as neighbours: take indices modulo n and smooth with `mode='wrap'`. Compare with the same files in `examples/loop/`: they are the closed form.
- Build the line open with 300 m overlap, then blend both ends over those 300 m (place, height, width). A height difference of centimetres must be spread out, never a step.
- `layouts.py`: the AI line is written closed, no barrier. A start in the middle of a loop is just a rotation of the same line. The other driving direction is the reversed line with its own cameras.
- Choose the joint on a straight, open stretch without side roads.

## Joining a road to a finished track

What worked for the two mountain roads (28 km, 4 joints), see `examples/loop/join.py`, `examples/loop/extra.py`:

1. **Own folder** with the same tools, `new.py` with the joint points as ends. The finished track is only read.
2. **One coordinate system.** Copy `scratchpad/reg.npz` and `y0` in `road.json` from the finished track before `prep.sh`, so both lie in the same metres. Two origins cannot be repaired later.
3. **The joint is a T-junction.** The finished road keeps its line, height and edge. The new road's last 30-40 m are bent to its height and cross slope, and its asphalt is cut exactly along the edge of the old one. Round the corners.
4. **One owner for every place.** Whoever's line is nearer owns the ground, trees and things there; the other side's are removed. Never let two grounds overlap: they flicker, and grass comes through asphalt. In narrow valleys the border runs in the middle between the roads.
5. Remove the old barrier, the old side road stub and what stands on the new mouth: posts, rails, pavement, trees.
6. **Measure the joint** with `check.py` on both sides: steps 0.00. Drive it in both directions.
7. **One driving line for all.** The game knows one AI line per start. Cameras, teleports and the map need it to pass over every road. `extra.py` makes one line through all roads with hidden connections across the fields, far enough away that a car on a road is always nearer to its own line. The game's progress along that line is not metres: measure it (`prog.py`).
8. Traffic lanes only where wanted: `traffic.json` needs closed lanes, or open ones that turn at the end.
9. Then sounds, teleports, cameras, `serverpack.py`, `stream.py` over the joined track.

## Two people, two halves

Works if one person's build is the shared one that both install: two builds of the same sources are not byte for byte equal. Agree on one line, one conversion and one owner per section before starting. Keep shared tools in one place and write every change down.
