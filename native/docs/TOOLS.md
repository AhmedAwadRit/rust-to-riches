# Tools: what is set up, what is not, and why

Checked on 2026-12-30 on the reference PC with Godot 4.8 stable and Blender 5.2.2 LTS. "Ran" means it was run here; anything else says so.
No accounts, purchases, API credits or changes to Claude, MCP or Blender settings were made.

## Two things everybody needs to know
1. **Godot changes nodes whose names end in certain words.** `part_steering_wheel` arrives as a `VehicleWheel3D` called `part_steering`;
   `bolt_wheel_1` and `mount_wheel` change too. The words are `col`, `convcol`, `colonly`, `convcolonly`, `rigid`, `navmesh`, `occ`, `vehicle`,
   `wheel`, `noimp`, also with a number behind them (most of them ran here, the rest are from memory). `part_wheel_fl` is safe. This in `project.godot` turns it off for newly imported files (ran):
   ```ini
   [importer_defaults]
   scene={
   "nodes/use_name_suffixes": false
   }
   ```
   Files that already have a `.import` keep their old setting until that line is changed there. `check.mjs` warns about such names.
2. **EEVEE crashes without a window on this PC.** `blender --background` with EEVEE ends in `EXCEPTION_ACCESS_VIOLATION`, and Blender's Vulkan
   backend says "No Vulkan device found that meets the minimum requirements". The AMD driver is from 2021 (27.20.14540.15002). Cycles and
   Workbench work. Godot runs on Vulkan 1.2.162 with the same driver. A newer driver may fix it; that is the owner's decision.

## Decisions
| Tool | Version, license | Decision | Why, and what was checked |
|---|---|---|---|
| Blender MCP servers `Blender` and `mcp-for-blender` (ahujasid) | already configured, second one GPL-3.0 | keep, untouched | Only recorded. Some `mcp-for-blender` tools cost money or credits (`generate_*`, `render_cloud`): do not use them here. |
| slangwald/godot-mcp | commit 95532c4, MIT, made for Godot 4.6 | **rejected** | Loads in 4.8 and its basic commands work (ran), but it is not safe. See below. |
| OREBRON/godot-mcp | commit ff65bf1, **no license** | **not set up** | Good code, and its plugin works in 4.8 (ran). Without a license nobody may copy it into this project. Its server needs Go 1.27, which is not installed, and there are no releases. See below. |
| alexmeckes/godot-claude-skills | commit 881ff9d, MIT | distilled | `godot-shader`, `godot-scene-design` and `godot-code-gen` read. `godot-interactive` and `godot-live-edit` need a different MCP server that we do not have. |
| majidmanzarpour/blender-game-skills | commit f5a1a73, MIT | distilled | One skill, for modeling from reference images. Sends nothing out. |
| arjun988/blender-skills | commit 7867ac6, MIT | distilled | 11 of its skills read. `meshy-3d` rejected: needs an API key, sends images out, costs credits. The others were not read and are not used. |
| MPFB 2 (MakeHuman) | 2.0.18, code GPL-3.0-or-later, assets CC0 | **set up** | Built two dressed, rigged adults and showed one in Godot (ran). |
| makehumancommunity/mpfb-mcp | commit e0656e3, GPL-3.0-or-later, early beta | not set up | Runs named commands only, never code. But it opens a local port without a password, and the script below already does the job. Not run. |
| Khronos glTF Validator | 2.0.0-dev.3.10, Apache-2.0 | **set up** | In `tools/gltf/`. |
| glTF-Transform | 4.5.1, MIT | **set up** | In `tools/gltf/`. |
| gltfpack, meshoptimizer | 1.3.0, MIT | **set up** | In `tools/gltf/`. |
| xDarkzx/Reaper-MCP | Apache-2.0 | skipped | Needs REAPER, which is not installed and must be paid for after its trial. |
| MuShan-bit/freesound-mcp | MIT | skipped | Needs an API key. The owner would have to make a Freesound account and apply for a key, **and** ask Freesound for a commercial license: their API is free for non-commercial use only. |
| GhazaGG/Game-Sound-Effect-for-Claude | unknown | not available | GitHub says "Not Found". The author's account exists, but none of its public repositories is a renamed copy. A skill directory still lists it as `game-sfx`; that is only a listing. |

### Why there is no Godot MCP server
There is no `mcp-godot.json.example`, because neither candidate passed.

**slangwald** listens on `127.0.0.1:9500` (editor) and `9501` (game) with no password, and has a command that compiles and attaches a script.
A request shaped like the ones any web page can send ran code inside the test editor:
`PROBE: code from an HTTP request ran in the editor`. So a web page open in a browser on this PC could do the same while the editor is open.
The port even opens during `--import`. Also: `undo` answers "Nothing to undo" after its own edits, requests that do not arrive in one piece
fail, and the part inside the game would ship with the game.

**OREBRON** listens on `127.0.0.1:6510` and wants a random 32-byte token. Here a wrong token got `AUTH_FAILED`, the web-style request got no
answer, and adding a node worked. It sends nothing out. To use it, the author has to publish a license and Go has to be installed.
Its Go server was read in part and not built.

Until then: `gd.sh` runs, tests and imports, and `tools/shot.gd` takes pictures.

## glTF tools: `native/tools/gltf/`
Set up once: `cd native/tools/gltf && npm ci --ignore-scripts`. No install scripts run. npm reports 0 vulnerabilities; that needs the newer
`glob` that `package.json` forces. `.gdignore` keeps Godot out of the folder.

```bash
node native/tools/gltf/check.mjs <file.glb> [--kind car|engine|garage|hero|small] [--json]
```
Prints validator errors and warnings, triangles per node and in total, materials, texture sizes and UV sets. Compares with the contract:
budget, names, unapplied scale, painted parts without UV2, UV2 overlaps and islands closer than 4 px, collision shapes that are not convex,
names Godot would change, files Godot cannot import. Exit code 1 means errors or over budget. The kind comes from the folder for vehicles and
engines; give it for props. It cannot judge looks, or whether a part can really come off.

On `art/models/pico.glb`: 0 errors, 0 warnings, 11,984 triangles, 21 materials, 0 textures, no UV2 on the four painted parts, and it faces
sideways compared with the new contract. A test car with planted mistakes got every one of them reported.

**Godot 4.8 cannot import Draco, meshopt or quantized files** (ran). So:

| Job | Command, from `native/tools/gltf` |
|---|---|
| Smaller textures | `npx gltf-transform resize in.glb out.glb --width 1024 --height 1024` |
| Fewer triangles | `npx gltf-transform simplify in.glb out.glb --ratio 0.5 --error 0.005` |
| Pack, keep names | `npx gltfpack -i in.glb -o out.glb -noq -kn -km` (`-noq` is a must, never `-c`) |

Do not use `gltf-transform draco`, `meshopt` or `quantize`, and check the file again afterwards.

## Characters: MPFB
Installed in its own Blender configuration, `~/Tools/blender-rtr` (370 MB), so the owner's Blender stays as it was. From the official
extension site, checksum compared. Clothes, hair and skins come from MakeHuman's `makehuman_system_assets` pack; all 94 entries say CC0.
The makers say they claim nothing on what you export, so characters may be sold with the game without credit.

```bash
BLENDER_USER_RESOURCES="$HOME/Tools/blender-rtr" "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" --background \
  --python "$HOME/Tools/blender-rtr/make_character.py" -- out.glb --name mechanic --gender 1 --age 0.6 \
  --skin middleage_caucasian_male --clothes male_worksuit01 shoes04 --hair short02 --png preview
```
`--list` prints everything to wear. `--proxy male1591` or `female1605` uses a light body. Adults only. The result faces +Y, stands on the
floor, has a 53-bone skeleton and 1k textures.

- Mechanic: 1.742 m, 31,150 triangles, 0 validator errors. Loads in Godot with its skeleton and looks right.
- Customer with the light body: 1.621 m, 15,608 triangles, 0 validator errors.

Still to do for whoever makes the people: the T-shirt `female_casualsuit01` carries the MakeHuman logo, so repaint or avoid it. The light body
leaves a dark gap at the collar. No animations were made and no face shapes are exported. There are 20 pieces of clothing in all, so varied customers need our own.
Copy the script to `art/people/` when its models enter the game, and add MPFB and the pack to `ASSET_LICENSES.md`.

## Libraries
Name your client with a plain name, for example `curl -A "game-asset-fetch/1.0"`. Poly Haven requires that. Never put the project or a person in it.

| Library | License | Account | How |
|---|---|---|---|
| Poly Haven | CC0, commercial use, no credit needed | no | List: `https://api.polyhaven.com/assets?type=textures&categories=concrete` (or `hdris`, `models`). Files, sizes and checksums: `https://api.polyhaven.com/files/<id>`. File: `https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/<id>/<id>_diff_1k.jpg`. Use `nor_gl`, not `nor_dx`. (ran) |
| ambientCG | CC0, may ship in a game, no credit needed | no | List: `https://ambientcg.com/api/v2/full_json?q=concrete&type=Material&include=downloadData`. File: `https://ambientcg.com/get?file=<Id>_1K-JPG.zip`; follow redirects. Use `NormalGL`. (ran) |
| cgbookcase | site says free for any purpose; no license text found | not mentioned | Not used: ask or find the text first. |
| ShareTextures | own version of CC0 with limits: no sharing in collections, no automated downloads | no | By hand only. |
| BlenderKit, now called Blendkit | Royalty Free or CC0 per asset; games allowed, no resale of the asset | not stated for downloads | Not used. |
| Sketchfab | mostly Creative Commons, per model; most need credit, some forbid commercial use | **yes** | Not used. |
| Fab | Fab Standard License or CC BY per asset; games in any engine, no resale of the asset | not stated on the license page | Not used. Only the summary was read. |
