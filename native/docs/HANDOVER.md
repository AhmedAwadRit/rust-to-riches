# Handover

For whoever works on this next, human or not. Read this first, then [NATIVE_REDEVELOPMENT.md](NATIVE_REDEVELOPMENT.md) (the contract: units, axes, names, folders).

## Where things are

| Folder | What | Written by hand or made |
|---|---|---|
| `main/` | Start, loading, title, going places, `self_check.gd` | hand |
| `play/` | The game you play: car, garage, visits, auction, customers, repair, paint, driver, hands | hand |
| `sim/` | The rules (money, faults, haggling, days). A port of `../src/game`. Never knows about 3D | hand |
| `mech/` | Taking things apart: assemblies, fasteners, tools, meters, jack and hoist | hand; `mech/data/engines` and `vehicles/data` come from `art/` |
| `ui/` | HUD, 25 screens, `look.gd` (colors, type), `kit.gd` (parts) | hand |
| `people/`, `world/` | Townspeople, hands, garage, town | hand; `.tscn` files are written by `art/*/write_scene.py` |
| `shaders/` | Paint, rust, repair on the graphics card (`body_surface.gd`), materials | hand |
| `assets/` | Everything the game loads | made by `art/`. Do not edit |
| `art/` | Blender and Python sources of every model, texture and sound | hand |
| `tests/`, `tools/` | Checks and launchers | hand |

## Every day

```bash
bash tools/gd.sh --headless --import                                         # after new assets
bash tools/gd_copy.sh <mirror folder> --import --headless -s res://tests/play/compile.gd    # does every script load
bash tools/gd_copy.sh <mirror folder> --headless -s res://tests/play/career.gd              # plays a whole career by itself, 38 checks
bash tools/gd_copy.sh <mirror folder> -s res://tests/play/pictures.gd -- <folder> [title car open bay work hands paint night outside town far]
bash tools/gd_copy.sh <mirror folder> --headless -s res://tests/run.gd -- [test_rules test_assembly …]  # the rules and the mechanics
```

`gd_copy.sh` works on a private copy, so it never waits for anybody. `gd.sh` works on the project itself, one at a time.

## Making the game

```bash
~/Tools/Godot-4.8/Godot_v4.8-stable_win64_console.exe --path . --export-release "Windows" build/windows/RustToRiches.exe
build/windows/RustToRiches.exe -- --check <folder>
```

Not `--headless`: the shaders for Direct3D 12 are only prepared while the engine can draw. The second line is the proof: the finished game opens the title, walks into the garage, buys a car, works on it, starts it, saves and reads the save, and writes
`check.txt` and pictures. The game is `RustToRiches.exe` and `RustToRiches.pck` side by side. Saves and settings are in `%APPDATA%/Rust to Riches`.

`bash tools/make_exe.sh <mirror folder> <output folder>` does all of it, from the import to that check. `bash tools/package.sh <output folder> <version> <zip folder>`
packs the game with `tools/package/READ ME.txt` and all licenses for handing out.

## Traps that cost us time

- **Never read from the graphics card inside the answer to an earlier read.** `buffer_get_data` inside a `buffer_get_data_async` callback crashes Godot 4.8. Answers go through `call_deferred`.
- Scripts run with `-s` start before the autoloads. Load anything that uses `Game`, `Settings` or `Sfx` at run time.
- Do not sort the keys of the rules' state when saving. Weighted picks walk through it in order.
- A car's nose is -Z of its model. In a bay it is turned by 180 degrees.
- EEVEE crashes without a window on this PC. Use Cycles or Workbench in scripts.
- New textures need `python tools/compress_textures.py`, or they stay uncompressed in video memory.
- When an engine model or its data changes, run `tools/bury.gd` again. It decides which parts cannot be seen until a cover is off.
- Committing while others save files: never `git add`. It reads the sizes first and the files half a minute later, and commit 2f1dc86 got seven files cut off
  at their old length. `python tools/stage.py <list of paths> <mirror the tests ran in>` stages what was tested, and refuses code that asks for missing files.

- What moves all the time in the garage must not throw a shadow, or every lamp there draws all of its shadows again in every picture. The layer masks do not help.
  `tests/play/test_running_car.gd` checks the cars.
- `*_far.glb` is out of sight up close but still in the light: `Car._shade_of_far` switches its shadow.
- `tests/play/frame_rates.gd` measures all presets, `tests/play/gpu_cost.gd` the parts of the picture. Alone on the card (`GD_ALONE=1`), or the numbers mean nothing.

- Without a window (`--headless`) the screen is 1920 x 1920, not 16:9. A test that asks whether something is in the picture has to set `root.size` first.

## A new car

1. `art/vehicles/<id>_*.py` builds `assets/vehicles/<id>.glb` with the node names of the contract, `<id>_far.glb`, masks and AO.
2. `vehicles/data/<id>.json`: spots, hinges, lamps, drive, chassis parts and fasteners. `mech/data_check.gd` finds what is wrong with it.
3. Nothing else. `play/car.gd` finds everything by name, and models without a body of their own borrow the Pico's.
