# Task board

Who works on what in the native game. One owner per folder; the lead joins the pieces, runs the whole game and is the only one who commits.
Last updated: 2026-12-30, evening.

| Area | Folders | State |
|---|---|---|
| Lead: play layer, integration, tests, builds | `main/`, `core/`, `player/`, `play/`, `tests/play/`, `tools/` | working |
| Rules (faults, economy, haggling, auction, orders, Rico) | `sim/`, `tests/sim/` | done, identical to the browser game in 35 full games |
| Interface | `ui/`, `assets/ui/` | done: 25 screens, HUD, logo, icons. Real data still to be checked at every size |
| Sound | `audio/`, `assets/audio/`, `art/audio/` | done: 164 sounds, 4 engine voices. Nobody has listened yet |
| Repair rules and close work | `mech/`, `tests/mech/` | meters, jack, stands, ramps and hoist work in the game. Now: engines that lie lengthwise or at the back |
| Engines and hand tools | `art/engines/`, `assets/engines/`, `mech/data/engines/` | four-cylinder (92 parts, 161 fasteners) and all 26 tools done. Now: V8, then the inline six, then the water-cooled two-cylinder |
| Pico, shared car kit, sedan, wagon, kanzler | `art/vehicles/pico_*`, `common_*`, `kit.py`, `build.py` and the ship scripts, `assets/vehicles/`, `vehicles/data/` | Pico in the game, kit written (`VEHICLE_KIT.md`). Now: rear-wheel-drive chassis with the sedan |
| loaf, sprint, magpie | `art/vehicles/{loaf,sprint,magpie}_*` and their assets and data | started |
| hauler, quarry, brute | the same for these three, and `common_frame.py` | started |
| nonna, cuneo, goshawk | the same for these three, and `common_rear.py` | started |
| Garage | `art/garage/`, `assets/garage/`, `world/garage/` | done |
| Paint, rust, dents, glass | `shaders/`, `tests/shaders/` | done |
| Town of Careen | `art/town/`, `assets/town/`, `world/town/` | in the game. Now: fewer draw calls, plants, faults seen in the ad photos |
| People and hands | `art/people/`, `assets/people/`, `people/` | 70 people in the game. Now: lighter versions for a distance |

## Waiting for an owner

- Independent review of pictures, controls and difficulty

## House rules

- A shared Godot lock: `tools/gd.sh`. For tests and pictures use a private copy: `tools/gd_copy.sh`.
- Blender only through `tools/bl.sh` (up to three at a time, low priority, the second and third only while 1.8 GB of memory are free).
- Shared car scripts have one owner. Whoever needs a change asks for it.
- Nothing counts as done until it was seen in the running game.
