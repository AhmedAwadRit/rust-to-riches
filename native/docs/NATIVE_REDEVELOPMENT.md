# Rust to Riches, native: the contract

Everybody who works on the native game reads this first. It says where things go, what they are called and what "done" means.
The browser game in the repo root (tag `web-prototype`) is the reference for rules and numbers. Never edit it.

## What we are building
A standalone, offline Windows game. First person. You buy damaged cars, find out what is wrong with your own hands, repair them bolt by
bolt, decide what to admit, and sell them. The rules of the prototype stay: faults are never shown, only their symptoms; evidence is
bargaining power; what you hide can come back.

- Godot 4.8, Forward+, GDScript. Direct3D 12 since 2026-12-31, Vulkan as the second choice: with Vulkan the reference PC's driver resets ([KNOWN_ISSUES.md](KNOWN_ISSUES.md)). Windows x86_64. No browser, no web server, no Electron.
- Reference PC: i9-9880H, Radeon Pro 5500M 4 GB, 16 GB RAM. High preset at 1920x1080 has to hold 60 fps on it.

## Folders and who owns them
One owner per folder at a time. Need something from another folder? Write it down in your report, do not edit it.

| Folder (under `native/`) | What | Owner role |
|---|---|---|
| `project.godot`, `core/`, `player/`, `main/`, `tools/`, `export_presets.cfg` | project, autoloads, first person, startup, build tools | Lead |
| `sim/`, `tests/sim/` | rules, ported from `src/sim/`, no nodes | Gameplay migration |
| `mech/`, `tests/mech/` | parts, fasteners, tools, assembly logic and its 3D view | Interactive repair |
| `mech/data/engines/`, `assets/engines/`, `art/engines/` | engine data, models, sources | Engine assembly |
| `vehicles/`, `assets/vehicles/`, `art/vehicles/` | car bodies, interiors, paint and rust | Vehicle art |
| `world/garage/`, `assets/garage/`, `art/garage/` | the garage and its props | Environment art |
| `world/town/`, `assets/town/`, `art/town/` | roads, buildings, plants | Map and level |
| `people/`, `assets/people/`, `art/people/` | characters | Character art |
| `ui/`, `assets/ui/` | theme, icons, screens, title | UI/UX |
| `audio/`, `assets/audio/`, `art/audio/` | sounds, engine synth, mixing | Audio |
| `shaders/`, `assets/materials/` | shared shaders and tiling materials | Shader and material |
| `docs/` | each owner writes their own file; the lead owns this one | |

`art/` holds sources (Python build scripts, `.blend`). It has a `.gdignore`, so Godot never imports it. `assets/` holds what the game loads.
Only the lead commits. Nobody switches branches, pushes, or touches files outside their folders.

## Units, axes, names
- Meters, kilograms, seconds, real-world size. A door is 2.03 m, a workbench 0.9 m, eye height 1.68 m.
- Blender: Z up, **front faces +Y**, right is +X. The glTF exporter turns that into Godot's Y up, **front faces -Z**, right is +X.
- Apply scale and rotation. An object's origin is where it turns or is held: a hood's origin is on its hinge line, a wheel's at its center,
  a bolt's at the seat under its head with local +Z (Blender) pointing out of the hole.
- The town's origin is the garage floor at the middle of the shutter line. Shutters face +Z, toward Harbor Road and the sea. Positions: `docs/WORLD_DESIGN.md`.
- Camera: 60 degrees vertical for walking, 40 to 45 for close work.
- File and node names: `snake_case`. Prefixes carry meaning and code relies on them:

| Prefix | Meaning |
|---|---|
| `part_<id>` | a mechanical part you can take off; `<id>` matches the data file |
| `bolt_<fastener id>` | one fastener, its own object, instanced mesh allowed |
| `mount_<id>` | an empty: where something attaches |
| `hinge_<id>` | an object that swings; origin on the hinge, swings about local X (hood, hatch) or Z (doors) in Blender axes |
| `glass_`, `light_` | glass and lamps, separate so materials and bulbs can change |
| `col_<id>` | simple collision shape, convex, not rendered |
| `..._lod1`, `..._lod2` | hand-made lower detail, only where Godot's automatic LOD is not good enough |

- Materials are named by what they are: `paint_body`, `rubber`, `steel_bare`, `cast_iron`, `alloy_cast`, `concrete_floor`. The game swaps them by name.
- UV1 is for tiling or trim textures at an even texel density. Anything that can rust or be painted also has **UV2**: unique, no overlaps, 0..1,
  shared by every painted panel of that car, with at least 4 px between islands at 2048.

## The mechanical data format
`mech/data/engines/<id>.json`, and later `mech/data/systems/<id>.json` for brakes, suspension and the rest.
```json
{ "id": "i4", "name": "Fazzari 1108 cc four", "model": "res://assets/engines/i4.glb",
  "parts": [ {
    "id": "valve_cover", "name": "Valve cover", "about": "Keeps the oil in and your fingers out.",
    "sys": "engine", "kg": 2.1, "price": 48, "consumable": false,
    "slide": [0, 1, 0], "travel": 0.16,
    "blocked_by": ["air_box", "ignition_leads"],
    "holds": ["valve_cover_gasket"],
    "fasteners": [ { "id": "valve_cover_1", "type": "bolt", "head": "hex", "size": 10, "thread": 22, "pitch": 1.0, "torque": 9 } ],
    "shows": ["tappets"], "cures": ["rockerGasket"], "where": "bay" } ] }
```
- `type`: bolt, nut, screw, clamp, clip, connector, plug, filter. `head`: hex, slotted, phillips, torx, allen, hand. `size` in mm (hex) or number.
- `slide` is in Godot axes, in the engine's own space: the direction the part comes off. `travel` is how far until it is free.
- `blocked_by`: parts that must be off first. It must be true in the geometry too: nothing leaves through solid metal.
- `shows`: fault ids (from the prototype) you can see for certain once this part is off and in your hand. `cures`: fault ids a new one fixes.
- `where`: `bay` (reachable in the car), `under` (from below), `stand` (engine out and on the stand).
- Every fault in `src/sim/faults.js` with a `part` must be cured by something, somewhere.

State lives apart from data, one dictionary per part, so it saves as JSON: `{on, cond 0..1, grade, dirt, fasteners: {id: {turn 0..1, tight 0..1, rust 0..1, state}}}`.

## Rules the simulation keeps
`sim/` is a line-for-line port with the same dictionaries as the browser game, so a browser save loads and a test can compare both.
Same seed, same car, same price. Randomness only through `SimRng` (mulberry32). No `randf()` in `sim/`.
The hands-on layer sits on top: taking a part off and looking at it *proves* or *clears* its faults; fitting a new one and tightening it
calls the same function the old repair button called.

## Look
Stylized semi-realism: true proportions, true materials, edited detail. A coastal industrial town, about 1994, after the good years.
- Light tells you where to look: cool sea daylight outside and through dirty windows, warm tungsten and one honest fluorescent inside.
- Everything has been used. Wear follows cause: feet, hands, water, oil, sun. No noise for its own sake.
- Forms are beveled and have thickness. No bare cubes, no unbeveled edges that catch no light, no flat walls with a picture of a window on them.
- Palette for paint, signs and interface: carbon `#101214`, graphite `#1B1E22`, gunmetal `#292E34`, warm ivory `#F1EFE9`, muted silver `#A2ABB5`,
  burnt orange `#E87832`, workshop green `#73AE89`, muted red `#D35F5F`. Cars and nature have their own colors.
- Nothing copied: no real brands, logos, model names or recognizable copies of real cars or of other games' assets.

Details, reference values and the review checklist: `docs/ART_DIRECTION.md`. Red text is `#E68484`; text on orange is carbon.

## Budgets (High, 1080p)
| | Triangles | Textures |
|---|---|---|
| Car on screen, hood closed | 120k | 2k paint mask, 2k interior, 1k trim |
| Engine, everything visible | 160k | 2k |
| Garage, all of it | 900k | shared 1k and 2k tiling sets, 2k trim sheets |
| Hero prop / small prop | 12k / 2k | 1k / shared |
| Town from the garage door | 900k, 900 draw calls | 600 MB |
| Town from the top road | 1.4M | same |
| Whole frame | 2.5M drawn, 2,500 draw calls | 1.8 GB video memory |

Repeat things with shared meshes. Export `.glb` with embedded or adjacent `.jpg`/`.png` at the size it is used.

## Assets and licenses
Original models for cars, engines, tools and important places. Textures and skies may come from CC0 libraries (Poly Haven, ambientCG). Fonts under the
Open Font License. Sounds original or CC0. Every outside file gets a line in `docs/ASSET_LICENSES.md` the moment it is downloaded: file, source URL,
author, license, date. No line, no file. No accounts, no purchases, no API credits.

## How to run things
- `bash native/tools/gd.sh <godot arguments>` runs Godot 4.8 on the project. It waits its turn, because two imports at once break the cache.
- `bash native/tools/gd.sh --headless --import` after adding assets or `class_name` scripts.
- `bash native/tools/gd.sh --headless -s res://tests/run.gd` runs every test, or `-- mech` for one folder.
- `bash native/tools/gd.sh -s res://tools/shot.gd -- <scene> <out.png> [x,y,z x,y,z] [WxH]` takes a picture of a scene in the real renderer: camera position, look-at point.
- A script started with `-s` compiles before the autoloads exist. In it, never name a class that uses `Settings`, `Sfx` or `Game`: `load()` it inside
  the first function instead. A script that fails to compile hangs until the timeout and keeps everyone waiting, so set `GD_TIMEOUT=60` for quick runs.
- `node native/tools/gltf/check.mjs <file.glb> [--kind car|engine|garage|hero|small]` checks a model before Godot gets it (run `npm ci --ignore-scripts` in that folder once).
- Godot 4.8 refuses Draco, meshopt and quantized files. Never import with static lightmaps: it overwrites UV2, where rust and paint live.
- EEVEE crashes without a window on this PC. Preview with Cycles or Workbench, judge in Godot. More tested advice: `docs/CRAFT_NOTES.md`, `docs/TOOLS.md`.
- Blender: `"C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" --background --python <script>`. Previews go to the scratchpad, not the repo.

## Done means
1. It runs in Godot, not only in Blender. 2. You looked at pictures of it from several sides, listed what is wrong, fixed it and looked again.
3. Someone who did not make it has reviewed it. 4. Tests pass. 5. Its document says what it is and what is still missing.
Say plainly what was not checked.
