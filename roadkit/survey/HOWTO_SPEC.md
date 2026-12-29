# How to describe a section (spec file)

A section NAME (name and metres in `data/sections.json`) is described in `circle/spec_NAME.py`. Ground, forest, all map houses, grass, gravel edges are built automatically. The spec adds what only Street View shows. `examples/spec_c042.py` and `examples/spec_c062.py` are finished examples, read them first. `circle/spec_NAME.py` already exists as a first version from measurements.
Work from the project folder. s = metres along the road (km x 1000), l = metres sideways from the road middle, right positive, left negative, seen driving with rising s. h is always the letter 'C'.

## 1. Look
- `out/sec/NAME/facts.txt`: road edges, slope, bridges, every map building within 70 m (id, s, l, size, house number), side roads, crossings, bus stops, streams.
- `ONLY=NAME python -W ignore circle/tracesheet.py 1.50-1.68 out/t_NAME_1.jpg 30`: aerial photo straightened along the road with a grid.
- `out/sec/NAME/views.json`: Street View links, forward every 80 m, back every 160 m. More: `python circle/views.py km[:angle[:pitch[:fov]]]` (angle + right).
- Street View is reference only: never save, copy or use its pictures. Put your notes into `survey/NAME.md` (text).

## 2. Spec fields
- `OPEN_=[(s0,s1,side,m)]` no trees within m metres of the asphalt on that side (-1 left, 1 right). `BU=[(s0,s1,side,e0,e1,height)]` bushes from e0 to e1 m off the edge. `EX=[(s,l,height,conifer 0/1)]` single trees; needed for garden trees and avenues.
- `VIL=[(s0,s1,side)]` kerb there, no crumbling edge. `RAILS=[(side,s0,s1[,metres off the edge])]` steel guardrails. `POSTS=[(side,s0,s1,off edge,step,'pipe'|'wood'|'beam')]` pipe railing (bridges), timber rail.
- `SIGNS=[('cell','place'|'dir'|'blue'|'brown'|'white'|'green',['TEXT','LINE 2'])]` own sign faces (2:1 wide), then used by cell name in `sign()`. Place names: black on yellow = 'place'. Only texts you can really read. No company logos, only plain names.
- `SKIP=(ids,)` map buildings to leave out (e.g. the shelter you build yourself).

## 3. houses(): dict of OpenStreetMap id -> S(wall, roof, storeys, options)
Undescribed houses get a sensible random look with the roof colour of the aerial photo. Describe every house you can see well within ~40 m, above all those right at the road and all big buildings.
- walls: _w white, _c cream, _y yellow, 'HX_PALE','HX_GREY','HX_OLD' (old plaster),'HX_BRICK','XB_PINK','XB_YEL','XB_OCHRE','XB_MINT','XB_LILAC','XB_CREAM','XB_OLDW','XB_BLOCK' (bare blocks),'XB_RUB' (rubble stone),'XB_DKW' (dark timber),'XB_TIMB','XB_LOG','HX_CORR' (sheet metal, halls),'HX_CONC','XB_RED','XB_BLUE','XB_ORAN','XB_TERRA'
- roofs: _ti red tile, _to old tile, _br brown, _gr grey, _sl slate/dark, 'HX_CORR' sheet
- options: f front, l left end, r right end windows as text, rows from the ground up split by '/': w window, W wide window, n narrow, o small, d door, D double/glass door, G garage door, B barn door, a arch, b balcony door, h small hatch, m q t l variants, '.' nothing. Example f='wwdGG/wwbbw'. f is the side facing the road.
  ev eaves height (default 2.95*storeys+.35), rs roof steepness (.72; flat hall .12-.2), rg ridge height, gz=1 gable faces the road (default gz: ridge along the longer side is chosen by the builder; gz=0 forces ridge along the front), hip= metres of hipped end, mans=1 mansard, over roof overhang (.8), g gable material (timber gable 'XB_DKW'), pl=(material,height) plinth, bands=[(y,height,material)], bal=[(x0,x1,y[,material,depth])] balconies parts 0..1 along the front (y 3.05 first floor), fl=1 flowers, sh=colour shutters, dorm=n dormers, solar=(x0,x1,side), lean=[(side f/l/r,a,b,depth,ylow,yhigh,roof[,post])] lean-to roof, barn=1 no automatic windows/chimney, chim=0, sign=[(side,t,y,w,h,cell)], fr= window frame material ('HX_TRIMW' white).
  Flat-roofed blocks and shops: rs=.05, over=.15 or hip. Factory halls: wall 'HX_CORR', rs=.12, barn=1, f='.G.G..'.

## 4. yards(): run inside the houses builder
`car(gP(s,l)[[0,2]],angle_rad,colour 0-6)` parked cars only on yards/car parks, never on the lane or pavement; `green(s,l)` greenhouse tunnel (vegetable beds: `garden()` in things); `bin_(s,l,'green'|'binyel',n)` rubbish containers; `firewood(s,l,L,H)`; `flowers_(s,l)`; `board(s,l,w,h)` notice board; `bale(s,l)`; `logs`, `sawn`, `pallets`, `tractor`, `trailer`, `parasol`, `play`, `cow`; `run(s0,s1,side,metres off,thuja(height))` garden hedge, `run(..,plank())`, `run(..,wire())`, `run(..,stone())` garden borders. Definitions: scripts/xspec.py.

## 5. things(): walls, signs, lamps ... (functions in scripts/things32.py, scripts/more32.py, circle/things.py)
Start with `h='C'; R=lambda a,b,d:edge(a,b,1,d); L=lambda a,b,d:edge(a,b,-1,d)`: lines d metres outside the real asphalt edge. Use them, or a number read from the hi/lo columns, because the road width changes.
- `pave(s0,s1,side,width)` raised pavement with kerb. `kerb(h,s0,s1,L(..,.08))`, `drain(h,s0,s1,L(..,.2),width)` concrete gutter.
- `wall(h,s0,s1,l,height or [(s,h)..],material,thickness,cap=.12)` materials KT_STONE, KT_CONCOLD, KT_CONCMID, KT_CONCNEW, KT_BLOCKS, KT_ASHLAR, KT_DRY; `capfence(s0,s1,l,wallheight,height)` timber fence on it; `retain` wall under the road.
- `fence(h,s0,s1,l,kind,height)` kind wire/rail/board/picket/mesh/tube/iron. `hedge(h,s0,s1,l,height,width)`. `netfence` rock net.
- `sign(h,s,l,[(cell,shape,w,h),..],to)` shape rect/tri/round/dia; to 'K' = read when driving with rising s, 'I' = against. l about 1-1.5 m outside the edge. Cells: deer rocks slip bendl bendr cross kids cow stripe sola v30 v40 v50 v60 v70 v90 noover endlim nostop noentry priority m300 arrows chl chr busp park ped water blank white mirror blueinfo wooden + your SIGNS. Triangles 'tri' .9,.8. `chevron(h,s,l,'l'|'r',to)`, `mirror(h,s,l,to)`, `board(h,s,l)` red-white post.
- `lamp(h,s,l,height)`, `pole(h,s,l,8.,'wood'|'metal')`, `wires(h,[(s,l),..],8.)` poles with wires, `cabinet(h,s,l)`.
- `shelter(h,s,l,length)` bus shelter, `busword(s,l)`, `yellow(s0,s1,l0,l1)`, `zebra(h,s,l0,l1,n,w)`, `chapel(h,s,l,height)`, `bench`, `hayrack(h,s,l,bays)` kozolec, `shed`, `woodpile`, `stones`, `heap`, `polytunnel`, `container`, `grate`, `lid`, `lane_cracks(h,s0,s1,density,webs)`, `crack`, `island`.
Nothing solid nearer than 0.4 m to the asphalt, nothing across side roads (facts.txt lists them: leave gaps in walls, fences, rails, hedges and pavements at their mouths).

## 6. Road lines: `circle/lines_NAME.py`
`C=[(s0,s1,'solid'|'dash'|'none')]` centre line for the whole section, `E=[(s0,s1,side,'solid'|'dash'|'none')]` edge lines only where they differ from solid both sides. No `import` in this file.

## 7. Build, look, repair
- `bash circle/slot.sh bash circle/section.sh NAME` (2-5 minutes, waits when others build). Errors: `out/sec/NAME/log_*.txt`; "no room" lines name things that were left out because they stood on the road; described houses "found x of y" must match.
- check lines end with `[] {}`. Anything named there with km is a fault to repair (trees ST_ far-away pictures may be ignored).
- `bash circle/slot.sh bash circle/see.sh NAME NAME_a 1.3 1.6:180` makes `out/NAME_a.png`. Compare the same place and direction with Street View. Repair what differs.

## Learned while building 40 sections

- `lean=` takes a and b as parts 0..1 of the wall, not metres. `sh=`, windows and panels work on `f`, `l`, `r` and `b` (back wall).
- Inside `yards()` the name `_sl` is no longer the slate roof: write `'XB_SLATE'`. Use `'XB_MINTD'`, not `'XB_GREEN'`.
- A house that is deeper than wide often turns its front away from the road. Look at it in a render before you believe it.
- `corn(s0,s1,l0,l1)` makes a maize field. The sign face `stop` goes with shape `'oct'`. Arrows ← → ↑ ↓ work in sign texts.
- Random trees move when houses or trees of a section change: run the check again after every rebuild.
- `python circle/overlap.py c0XX` finds things lying over the asphalt.
- Only signs or things changed: `SEC=NAME python -W ignore circle/things.py` (seconds). Only houses: `SEC=NAME python -W ignore circle/houses.py`. Finish with one clean full `section.sh`.
- `LAND=[(kind,[(s,l),..]),..]` plain numbers only: what the ground is: 'lawn' cut grass, 'rough' high grass, 'grav' gravel or bare yard, 'open' no wood here. Needed wherever the picture shows weedy gravel but Street View shows lawn, garden or meadow.
- A wall, kerb or rail that ends in the open needs an end piece: slope it into the ground, no floating cut face.
- Pavements: continuous, constant distance from the road, lowered at drives. No stubs shorter than ~10 m between two drives, no height jumps.
- The renderer shows walls grey on the shade side: compare the sunny side.
