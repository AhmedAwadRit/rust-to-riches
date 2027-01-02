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
bash tools/gd_copy.sh <mirror folder> --headless -s res://tests/play/pad.gd                 # the same with a controller's buttons only
bash tools/gd_copy.sh <mirror folder> --headless -s res://tests/play/pad.gd -- keys         # and with keys and the mouse only
bash tools/gd_copy.sh <mirror folder> --headless -s res://tests/play/fix.gd -- keys car=pico,brute fix=thermostat,discs   # whole repairs, without `fix` a handful of them
bash tools/gd_copy.sh <mirror folder> --headless -s res://tests/play/days.gd -- keys        # orders, the auction, Rico, letters, nights, the hoist, saves, with real keys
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

## The Mac version

A Mac is needed to put the app together and to check it. There is none here, so one of GitHub's does it (`macos-latest`, a virtual Mac with an Apple chip and three cores).

1. First the Windows version goes out: the Mac's data are almost the same, and the job takes them from that release.
2. Here, from the same mirror the .exe was built from: `Godot ... --headless --path <mirror> --export-pack "Mac data" mac.pck`, then only the difference:
   `python tools/mac/delta.py make <RustToRiches.pck of the release> mac.pck change.bin`.
3. A temporary branch `mac-publish` holds the files of `tools/mac`, `licenses/`, `notes.md` and `change.bin`, with `publish.yml` (set its version) in `.github/workflows/`. Pushing it
   starts the job: `app.sh` takes the engine's official Mac program and puts the data in, `package.sh` packs it, `check.sh` unpacks it like a player and lets the game check itself.
   Only after "all good" the zip goes to the release. The Mac's answers come back on the branch `mac-result-publish`. Afterwards delete both branches.
   For 0.3.0 that took nine minutes, and `change.bin` was 230 KB. Make it before the mirror is thrown away: a new import writes the models anew, and for 0.3.1 `change.bin` was 152 MB.
   GitHub takes no file over 100 MB, so it went up in pieces (`change_00`, `change_01`), and the job joined them with `cat`.

The Windows zip goes up the same way: no GitHub program is installed here, so a temporary branch `demo-upload` gets the zip in pieces of 90 MB, one commit and push each, about 1.5 minutes
a piece. The last push adds the job that joins them, checks the SHA-256 and makes the release. Delete the branch afterwards. Switch the page only when the file is really there.

When a check fails with `GPU Timeout Error`, look at `load.txt` and the times first: a virtual Mac that has too much to do loses its graphics card. Let the check run again on fresh machines, without publishing, before you
believe either the game or the machine. GitHub's status page answers only 60 questions an hour; `git ls-remote origin mac-result-publish` can be asked as often as you like.

The app is not signed by Apple (that takes a paid account), so macOS stops it once: System Settings, Privacy & Security, Open Anyway. GitHub's Intel Mac is of no use: its
graphics card is a stand-in on which even an empty game crashes.

The program for Intel is checked on the Mac with the Apple chip (`arch -x86_64`), always with `MVK_CONFIG_USE_MTLHEAP=0`. Without it even a plain box comes out torn on the virtual
graphics card there. On AMD cards MoltenVK does without these heaps by itself. Look at the pictures, too.

On an Intel Mac the game first draws a red box and a green ball where nobody sees them (`core/picture_test.gd`). Torn: it starts itself again with OpenGL, keeps that and says so at
the title. Two starts in a row that break off before the title lead there as well (`core/last_run.gd`). Windows never changes the driver by itself.

## The page

`public/windows/` on branch `main` (`git worktree add <folder> main`), online under `https://ahmedawadrit.github.io/rust-to-riches/windows/`. `npm run deploy` there builds the
browser game and the page and replaces the branch `gh-pages`. When a version is released, the paragraph and the button under `id="get"` in `index.html` change.
The two pictures you rub are `tests/play/page.gd`, the others come from `tests/play/pad.gd -- keys <folder>`. The two prices are printed by `page.gd`: they are the game's own.

## The post about a new version

The user wants every version with its patch notes posted to their webhook (asked for on 2027-01-02). The address is in the repository secret `RUST_TO_RICHES`, and nobody but the job can read it.
Last step of a release, when the downloads are really there: write `announce/<version>.md` on branch `main` (like `0.3.1.md`: a head with title, version and picture, then up to 4,000 characters), look at it with
`node tools/announce.mjs announce/<version>.md --dry`, and push. The job `announce.yml` posts a new file once, with the links and sizes from the release. A file that is changed later posts nothing; to post again,
start the job by hand on GitHub. `announce/logo.png` is the picture of the sender. A release itself still needs the user's yes every time.

## Traps that cost us time

- **`set_process(false)` or `set_process_input(false)` in `_init()` does nothing.** The engine switches on whatever `_process` and `_input` a node has when it enters
  the tree, after `_init`. Switch off in `_ready()`. The jack listened from the start for that reason and swallowed every key in the garage, in demo 0.1 too.
- **A test has to press the key.** `career.gd` calls what a button does. That checks the rules and the screens, not whether a key arrives. For that there is `pad.gd`.
- **When every git command takes minutes**, git is trying to tidy up and fails: the path of this folder is too long for it, and each try leaves 1.4 GB in
  `.git/objects/pack/tmp_*`. Delete those while no git runs, then `git -c core.longpaths=true gc` once. Done on 2026-12-31.
- A controller is not always number 0. New `InputEventJoypad…` have `device = 0` and hear only the first one: use `-1`. The engine's menus have no
  controller button for yes and back (`core/controls.gd`, `MENUS`).
- **Never read from the graphics card inside the answer to an earlier read.** `buffer_get_data` inside a `buffer_get_data_async` callback crashes Godot 4.8. Answers go through `call_deferred`.
- **Do not ask a mesh for its triangles while the game loads** (`create_convex_shape`, `get_faces`, `surface_get_arrays`). That reads from the graphics card, and on a Mac a busy card
  gives back an unfinished copy. Make shapes in the import script (`vehicles/model_import.gd`).
- **Threads that load files must leave some free for shaders**, or everything waits for everything (`main/main.gd`, `_load_world`). To try it: `threading/worker_pool/max_threads=3` in
  `override.cfg`, Vulkan, and an empty shader cache.
- `textureQueryLod` does not exist in OpenGL. Shaders that use it need the stand-in, see `shaders/car_paint.gdshader`.
- Scripts run with `-s` start before the autoloads. Load anything that uses `Game`, `Settings` or `Sfx` at run time.
- Do not sort the keys of the rules' state when saving. Weighted picks walk through it in order.
- A car's nose is -Z of its model. In a bay it is turned by 180 degrees.
- EEVEE crashes without a window on this PC. Use Cycles or Workbench in scripts.
- New textures need `python tools/compress_textures.py`, or they stay uncompressed in video memory.
- New models need an import script that ends with `Slim.scene(scene)` (`core/slim.gd`), or each small part takes up to 700 KB of video memory. After a change to an
  import script, delete `.godot/imported/*.glb-*` in the mirror: Godot does not import again by itself.
- When an engine model or its data changes, run `tools/bury.gd` again. It decides which parts cannot be seen until a cover is off.
- Committing while others save files: never `git add`. It reads the sizes first and the files half a minute later, and commit 2f1dc86 got seven files cut off
  at their old length. `python tools/stage.py <list of paths> <mirror the tests ran in>` stages what was tested, and refuses code that asks for missing files.

- What moves all the time in the garage must not throw a shadow, or every lamp there draws all of its shadows again in every picture. The layer masks do not help.
  `tests/play/test_running_car.gd` checks the cars.
- A lamp that is added after loading needs `shadow_caster_mask = 1`, like the ones `main.gd` sets, or it draws every small part of the car again: 730 draw calls for one lamp
  (`world/garage/yard.gd`, `_far`).
- `*_far.glb` is out of sight up close but still in the light: `Car._shade_of_far` switches its shadow.
- `tests/play/frame_rates.gd` measures all presets, `tests/play/gpu_cost.gd` the parts of the picture. Alone on the card (`GD_ALONE=1`), or the numbers mean nothing.

- Without a window (`--headless`) the screen is 1920 x 1920, not 16:9. A test that asks whether something is in the picture has to set `root.size` first.

## A new car

1. `art/vehicles/<id>_*.py` builds `assets/vehicles/<id>.glb` with the node names of the contract, `<id>_far.glb`, masks and AO.
2. `vehicles/data/<id>.json`: spots, hinges, lamps, drive, chassis parts and fasteners. `mech/data_check.gd` finds what is wrong with it.
3. Nothing else. `play/car.gd` finds everything by name, and models without a body of their own borrow the Pico's.
