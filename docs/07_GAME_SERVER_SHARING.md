# In the game, on a server, sharing

## Before touching the game

- `tasklist | grep -i "^acs"` must be empty. A running game belongs to the person: wait.
- Game tests start only when nobody has used the computer for 3 minutes and the screen is not locked (`t_game.ps1` checks both). Tell the person before a long test.
- The tests change the game's settings (`race.ini`, video, controls) and put them back. If a test is stopped halfway, look into `Documents/Assetto Corsa/cfg` for the saved copies. `race.ini` can contain a server password: never print it.

## Tests

| Test | How |
|---|---|
| photos at places and times of day | `circle/t_game.ps1` with the app `shotapp/ShotRun` (free camera). Usable hours about 8:00 to 19:40 |
| teleports and memory, fast flight | `shotapp/StreamRun`: loads per second, missing pieces, graphics memory |
| places of the teleport list | `shotapp/TeleRun` |
| joining online | start the server from `out/server/pack` on this computer, join, teleport through the list |

Pictures of the game show what the preview cannot: brightness, shadows, reflections, black pictures, mist. The person plays with the "Pure" weather; judge colours with it.

What the person should drive: each start once, a village, the tightest hairpins, a replay with the track cameras, one evening drive.

## Traffic

The track carries the lanes (`traffic.json`) for the traffic modes of Custom Shaders Patch. About 20 cars feel right; the stock mode starts with far more. **Models made from Kunos cars must never be passed on.** The standard server has no traffic.

## Replay cameras and teleports

- Cameras are made for every start and both directions, outside the car, called "Roadside". In a replay: F3.
- Teleports work online through the server's settings (`csp_extra_options.ini`, chat window, light bulb). In single player an app is needed.

## A server

`final.sh` makes `out/server/pack`: track settings, places, start file, readme. 24 places per start. All players need the same build: the server compares `surfaces.ini` and every `models_*.ini`. Different kn5 files are not noticed, but look and physics would differ.

## Sharing the track

`python circle/release.py` packs track, server pack, `CREDITS.txt` and a readme, and refuses if game cars, backups or private words are inside. Put own names and server addresses as a list `"private"` into `local.json` first.

`python examples/loop/update.py OLD NEW` (in the repository) compares two release zips and packs only the changed files, so people who have OLD do not download everything again (1.5 to 1.6: 33 MB instead of 10 GB). Keep the last shared zip for this. They copy it over the installed track; they must not delete the old track first.

- Uploading or publishing needs the person's yes, each time.
- The zip of 120 km is 10 GB; about 0.15 GB per km.
- Raise `version` in `road.json` for every zip that leaves the computer.

### Licences

| Source | Licence | Means |
|---|---|---|
| Heights, aerial photos (GURS, ARSO) | CC BY 4.0 | name the source. The photos are only measured, not contained |
| OpenStreetMap | ODbL | name it with the link |
| Forest stands (Zavod za gozdove Slovenije) | public service | name it |
| Building kit (materials, pictures, sounds) | CC BY-NC-SA 4.0 | **the track must stay free and non-commercial** |
| ambientCG, Poly Haven, OpenGameArt spruce | CC0 | free |
| Assetto Corsa cars, pictures of other tracks | property of others | never in a shared file |
| Google Street View | property of Google | look only: no picture, no texture made from it |

Keep `CREDITS.txt` in every zip.

## Where to show a track

Where such a track can be shown: OverTake (formerly RaceDepartment), r/assettocorsa, Assetto Corsa groups on Facebook and Discord, local car and sim groups. Read each place's rules on self-promotion; lead with trailer, pictures and the free download. Posting is the person's decision.
