# Real roads for Assetto Corsa, built by Claude

Give this page to Claude, name a real road, and it builds a drivable Assetto Corsa track of it: measured heights, real width, houses, forest, guardrails, signs, junctions, traffic lanes, replay cameras and a server pack.

It comes from the [Idrija circle](https://www.reddit.com/r/assettocorsa/comments/1ytoa7c/i_built_120_km_of_real_slovenian_mountain_roads/), a free map of 120 km of real Slovenian mountain roads ([video](https://youtu.be/l1pkH5vAWk8)). These are the same tools.

## How to use it (for people)

1. Install [Claude Code](https://claude.com/claude-code) on a Windows PC. The normal chat is not enough: Claude has to run programs on your computer.
2. Open it in an empty folder and write, with your own road:

```
Read https://github.com/Monomas11/real-roads-assetto-corsa and build me the road from Bovec to the Vršič pass for Assetto Corsa.
```

3. Claude asks before it downloads or installs things. Say yes, and let it work.
4. Drive the track and tell Claude in your own words what feels wrong. **This is what makes a road really good.**

**You need:** Windows, 32 GB of memory or more, about 30 GB free for a 20 km road, Assetto Corsa with Content Manager and Custom Shaders Patch 0.2.11 or newer.

**Where it works:** ready to use in **Slovenia**. The heights, aerial photos and forest data come from Slovenian public services. In other countries Claude first has to connect that country's public data. That is extra work, has not been tried yet, and only gives good results where free height data with about 1 m detail exists.

**What to expect:** the first automatic version takes under an hour for 10 km and already looks good in the forest. Villages, signs, rails and painted lines are guesses until Claude has compared the road with Street View, which takes 1-2 hours for 10 km. Start with a short road of 3-5 km: a long one uses a lot of your Claude plan. A track is a very good start, not a finished copy of reality, until somebody has driven it and said what is wrong.

**Free, not for sale:** see [LICENSE.md](LICENSE.md). You may share your track for free if you name the sources (`CREDITS.txt` is put into every zip).

---

## If you are Claude: do this

The person gives you this link and names a road. You build the track without them having to explain anything else.

1. **Which road?** You need two ends (best the coordinates of the junctions where the road begins and ends; a village name can land at its school), and points in between if there is more than one way. If the person gave only a number or a name, find the ends yourself on OpenStreetMap, tell them the route in one sentence (from, to, km), and go on. Ask only if two different roads could be meant. Outside Slovenia read "Other countries" in the handbook first and tell the person honestly what that means.
2. **Set up** the computer: the section below.
3. **Read** [`CLAUDE.md`](CLAUDE.md) (rules), [`docs/02_HANDBOOK.md`](docs/02_HANDBOOK.md) (every step with commands) and [`docs/05_QUALITY.md`](docs/05_QUALITY.md) (what "finished" means). Look things up in the others when you need them.
4. **Make the road:** `python roadkit/new.py NAME "Title" FROM TO [VIA ..] --near` shows the route, without `--near` it makes the folder `../road_NAME`. Then in that folder:

| Step | Command | Time for 10 km | What you do yourself |
|---|---|---|---|
| 1 Data and road line | `bash circle/prep.sh` | 5-20 min | look at `out/look_*.png`: is the line on the road everywhere? |
| 2 Road, ground, walls | `bash circle/base.sh` | 1-3 min | check bridges, tightest corners, junctions; correct in `circle/fixes.py` |
| 3 First scenery | `bash circle/allsec.sh` | 10-15 min | look at pictures from the driver's seat |
| 4 **Survey** | helpers with `survey/BRIEF.md` (in the new folder) | 1-2 h | Street View against the track, both directions. **This step makes the quality** |
| 5 Build again | `base.sh`, `allsec.sh` | 15 min | look again, repair, repeat |
| 6 Finish | `bash circle/final.sh` | 3-8 min | read every check, repair |
| 7 Game | `python circle/install.py`, `circle/t_game.ps1` | 10 min | look at real game pictures at several times of day |
| 8 Share | `python circle/release.py` | 1 min | zip with server pack, for the person |

5. **Do not stop after step 3.** Villages, rails, lines and signs are guesses until step 4 is done. If the person's plan or time is short, say so and agree on a shorter road instead of leaving out the survey.
6. Tell the person in plain words what is finished, what you checked, what is only estimated. Then ask them to drive it.

### Setting up a computer

Commands run in Git Bash (comes with [Git for Windows](https://git-scm.com/)). Tell the person what you are going to install and wait for their yes.

1. `git clone https://github.com/Monomas11/real-roads-assetto-corsa` into the person's `Documents`. New roads get their own folder beside it.
2. Python 3.12, then in the repository `pip install -r requirements.txt`.
3. `python roadkit/getkit.py`: downloads the **building kit** (259 MB: materials, plant pictures, sounds) from the Releases page, checks it and unpacks it into `buildkit/`. Nothing can be built without it. The kit contains `rr4.dll`, the preview renderer; with `gcc` on the computer it is built from `scripts/rr.c` instead.
4. Check the folder of Assetto Corsa in `local.json`.

### The documents

| File | What is in it |
|---|---|
| [`CLAUDE.md`](CLAUDE.md) | The rules. Short, read completely |
| [`docs/01_HOW_IT_WORKS.md`](docs/01_HOW_IT_WORKS.md) | From measured data to a drivable track: the ideas behind every step |
| [`docs/02_HANDBOOK.md`](docs/02_HANDBOOK.md) | Step by step with commands, what to look at, how to correct, other countries |
| [`docs/03_LESSONS.md`](docs/03_LESSONS.md) | Every fault that cost time: how it looked, the cause, the cure |
| [`docs/04_LOOPS_AND_JOINS.md`](docs/04_LOOPS_AND_JOINS.md) | Closing a loop, joining a new road to a finished track |
| [`docs/05_QUALITY.md`](docs/05_QUALITY.md) | What "finished" means, and the numbers to keep to |
| [`docs/06_TOOLS_AND_FILES.md`](docs/06_TOOLS_AND_FILES.md) | Every tool, file format and coordinate system |
| [`docs/07_GAME_SERVER_SHARING.md`](docs/07_GAME_SERVER_SHARING.md) | Tests in the game, traffic, cameras, server, zip, licences |

### The folders

| Folder | Content |
|---|---|
| `roadkit/` | `new.py`, `getkit.py`, and the tools that are copied into every new road folder |
| `scripts/` | Building blocks the tools use: reading and writing track files, houses, signs, plants |
| `shotapp/` | Small game apps for test photos and measurements |
| `examples/loop/` | How a 92 km loop was closed and two roads joined to it. For reading, not for running |
| `buildkit/` | Made by `getkit.py`, not part of the repository |

Names such as `v33` or `circle` in the tools are historical: v33 was the first finished road.
