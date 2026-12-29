# Which countries have the data

Checked on 29 December 2026. A road needs three things: **heights with a grid of 1 m or finer** (terrain without trees and houses), an **aerial photo** of about 0.25 m, and map data (OpenStreetMap, which covers every country). The heights decide everything.

**Only Slovenia works without extra work.** In every other country the first Claude has to write the connection (see the end). "Tested" means: real heights of a real mountain road were read from the official server, without an account. It does not mean that a track was built there.

## Best candidates: heights tested

| Country | Heights | Tested at | Photo | Licence of the heights |
|---|---|---|---|---|
| Austria | 1 m, whole country | Grossglockner road | basemap.at, tested | CC BY 4.0 |
| Switzerland, Liechtenstein | 0.5 m, whole country | Furka pass | swisstopo 0.1-0.25 m, tested | free, name swisstopo |
| France | 0.5 m, planned complete by end of 2026 | Col de Turini, Alpe d'Huez valley | IGN, tested | Licence Ouverte 2.0 |
| Germany: Bavaria | 1 m | Sudelfeld | 0.2 m, tested | CC BY 4.0 |
| Czechia | service gives 1 m (from ground points of 2009-2013) | Giant Mountains | tested | CC BY 4.0 |
| Netherlands | 0.5 m, whole country | Vaals | tested | CC0 |
| Belgium: Flanders | 1 m | Kwaremont | tested | free open data |
| USA | 1 m, most of the country, check your road | Angeles Crest, Tail of the Dragon | NAIP 0.3-0.6 m, tested | public domain |
| Norway | 1 m, whole country | Trollstigen | not found without an account yet | CC BY 4.0 |
| Canada | 1 m where LiDAR was flown | Sea to Sky area | no national source found yet | check |

## Data exists, but nobody has read it with these tools yet

| Country | What is known |
|---|---|
| Spain | 0.5 m, national, CC BY 4.0, as files from the CNIG download centre. The direct service only gave 5 m. Photo tested |
| England | 1 m, nearly everything, Open Government Licence. The server refused our test because of too many requests. No free national photo found |
| Wales, Scotland | Wales has terrain data; Scotland is being flown 2025-2027 |
| Poland | 1 m, national, free for any use. The server did not answer our test in time |
| Slovakia | 1 m, new flights 0.5 m, CC BY 4.0, as files |
| Luxembourg | 0.5 m, national, CC0 |
| Estonia | 1 m, national, Estonian open data licence |
| Denmark | 0.4 m, national, CC BY 4.0; needs a free account |
| Sweden | 1 m, CC BY 4.0; the files need an account |
| Finland | 2 m, national, CC BY 4.0; the service needs a key. 2 m is coarser than these tools expect |
| Latvia | laser points, CC BY 4.0; a grid has to be made from them |
| Portugal | 0.5 m, CC BY 4.0, 90 % of the country finished in June 2025 |
| Rest of Germany | every state has its own portal. Baden-Württemberg 1 m free; North Rhine-Westphalia has free laser points; the others were not checked |
| Italy | patchwork by region: 1 m in many, Friuli Venezia Giulia 0.5-1 m; South Tyrol 0.5 m only for settlements, else 2.5 m |
| Belgium: Wallonia | terrain model 2021-2022, access not tested |
| Romania | about 50 000 km² at 1 m, download not confirmed |
| Ireland | parts of the country, 1 m, CC BY 4.0 |
| New Zealand | 1 m, over 80 % of the country, photos too |
| Australia | 1 m in many surveyed areas, not everywhere; licence differs |
| Japan | 1 m in a growing part of the country; read the licence before sharing a track |
| Hong Kong | 0.5 m is said to exist, source not checked |

## Not possible or unclear today

- **Croatia:** the country was measured by LiDAR and photos can be seen freely, but the height model is listed with registration and a fee. No free 1 m download confirmed.
- **Greece, Hungary, Serbia:** no open fine height data found. **Bosnia, Bulgaria, Montenegro, North Macedonia, Lithuania, South Korea:** nothing confirmed.
- **Taiwan:** only 20 m found. **Brazil:** no national source.
- Worldwide data (30 m) is far too coarse: no banks, no ditches, bumpy roads.

Not in the lists = not checked. Please add what you find, see [`CONTRIBUTING.md`](../CONTRIBUTING.md).

## Connecting a new country

1. `pip install rasterio`, then `python roadkit/heightcheck.py CODE LAT LON` with a point on the road. It shows grid, holes and heights. Its source shows how each tested server is asked.
2. Write a fetcher `roadkit/lands/CODE.py` that makes the same files as in Slovenia: `dem/TM1_E_N.txt` (1 km tiles, one line `east;north;height` per metre, names in km) and `ortho/N_E_N.png` (500 m tiles, 2000 x 2000 pixels, names in metres), in one metric grid without a jump inside the road.
3. Replace `tm(lat,lon)` in `scripts/tm3794.py` by that grid's formula. Search the tools for `3794`, `gov.si` and `45.35`: those are the Slovenian places (`new.py`, `findtiles.py`, `getdata.py`, `cover.py`, `osm.py` ..).
4. Trees: a species map of that country, or fixed shares from the survey. Signs, road lines, house shapes and guardrails look different in each country: note them in the survey.
5. Check one point with a known height, lay the road line over the photo, build **3 km first**.
6. Put licence and source into `CREDITS.txt` of the track. If the licence forbids changed or shared versions, do not share the track.
7. Send the connection back, so the next person gets that country ready-made.
