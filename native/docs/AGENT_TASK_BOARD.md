# Task board

Who works on what in the native game. One owner per folder; the lead joins the pieces, runs the whole game and is the only one who commits.
Last updated: 2026-12-30, day two.

| Area | Folders | State |
|---|---|---|
| Lead: play layer, integration, tests, builds | `main/`, `core/`, `player/`, `play/`, `tests/play/`, `tools/` | working |
| Rules (faults, economy, haggling, auction, orders, Rico) | `sim/`, `tests/sim/` | done, identical to the browser game in 35 full games |
| Interface | `ui/`, `assets/ui/` | done: 25 screens, HUD, logo, icons. Real data still to be checked at every size |
| Sound | `audio/`, `assets/audio/`, `art/audio/` | done: 164 sounds, 4 engine voices. Nobody has listened yet |
| Repair rules and close work | `mech/`, `tests/mech/` | first part done. Now: meters, jack, stands, hoist, cleaning |
| Four-cylinder engine and hand tools | `art/engines/`, `assets/engines/`, `mech/data/engines/` | engine in the game (92 parts, 161 fasteners). Tools coming |
| First car: Fazzari Pico | `art/vehicles/`, `assets/vehicles/`, `vehicles/` | in the game (54 more parts). Dashboard, light version and masks coming |
| Garage | `art/garage/`, `assets/garage/`, `world/garage/` | in the game. Lighter indirect light and a parts trolley coming |
| Paint, rust, dents, glass | `shaders/`, `tests/shaders/` | in the game, being refined |
| Town of Careen | `art/town/`, `assets/town/`, `world/town/` | roads and first buildings, not in the game yet |
| People and hands | `art/people/`, `assets/people/`, `people/` | hands exported, people not in the game yet |

## Waiting for an owner

- 12 more cars, in this order: loaf, sedan, wagon, hauler, sprint, brute, nonna, cuneo, magpie, quarry, kanzler, goshawk
- Engines: two-cylinder, six-cylinder, V8
- Trees, hedges and weeds of the town
- Independent review of pictures, controls and difficulty

## House rules

- A shared Godot lock: `tools/gd.sh`. For tests and pictures use a private copy: `tools/gd_copy.sh`.
- Blender only through `tools/bl.sh` (three at a time, low priority).
- Nothing counts as done until it was seen in the running game.
