# Graphics pipeline: paint, rust and everything that shines

How a car gets its surface, how tools change it, what it costs on the reference PC, and which engine features we use.
Numbers marked **[M]** were measured here (Radeon Pro 5500M 4 GB, i9-9880H, Godot 4.8, 1920x1080). Unmarked ones are design values.

## In one minute
- One material, `shaders/car_paint.gdshader`, draws all painted metal. Three small maps in UV2 say *what* lies at each spot; tiling detail in
  meters decides how the edge of it looks. So a rust patch is a few bytes and still has pits you can see from 30 cm.
- `BodySurface` owns those maps. Tools paint into them with compute shaders on the graphics card. Nothing is read back while you work.
- The rules never look at pictures. They ask `measure()`, which returns the same names the browser game used.

```gdscript
var s := BodySurface.dress(car_node, car, {"key": "pico"})      # finds paint_body, makes the maps, or takes them from car.body.map
var h := s.hit(cam.global_position, -cam.global_basis.z, 1.5)    # {uv2, position, normal, node, part, rest, rest_normal} or {}
s.stroke("grind", h, delta)                                      # every frame the button is down
s.lift()                                                         # button up
s.worked.connect(func(tool, pct, under): ...)                    # percent of the body that changed: the rules charge time and money for it
s.measured.connect(func(m): car.body.metrics = m); s.measure_later()
car.body.map = s.save()                                          # and dress() puts it back
```

## The three maps
RGBA8, 1024 square by default, 2048 with `{"size": 2048}`, full mip chain. Channels:

| Map | R | G | B | A |
|---|---|---|---|---|
| `state_a` | corrosion depth, over 46/255 counts as rust, near 1.0 is a hole | body filler | primer | old paint, 1 is intact |
| `state_b` | new paint, 0.5 covers, over 0.84 runs | gloss of the top layer | dirt | scratches: 1 grinder, 0.35 sandpaper |
| `state_c` | color of the top paint (three channels, sRGB) | | | water, minus what has dried |

"Hidden rust" is not a channel. It is rust with paint or filler over it, so it can never disagree with what is there.

### Where they come from
1. **Layout**, once per model: the car is drawn flat into its own UV2 atlas. That gives every texel its place on the car, its normal, its panel
   and its true area. A few texels are added around each island so that filtering never picks up the neighbor.
2. **Reach**: from every painted triangle five rays look out, none of them steeply down. Metal in the engine bay, the trunk, the door shuts or behind a
   bumper rusts along but does not count in the numbers. Things smaller than 12 cm are taken to hide nothing.
3. **Rust** grows from sills, arches, seams and the nose, with the browser game's noise and seed. The threshold is found by counting area, so
   `rustLevel` gives the same share of the body as before: `0.24 x level^1.3`. Same car, same rust, to the last bit.
4. Baked masks (`assets/vehicles/<id>_masks.png`, or `options.masks`) steer it: **R** where rust starts, **G** where dirt gathers.
   Without them the generator uses height, edges and wheels. B (reach) is not read, see 2. `<id>_ao.png` is shade baked in UV2 and
   darkens gaps and corners. Only the graphics card's version uses masks.

### Working on it
A stroke is a capsule from the last hit to this one, in meters on the car *at rest*, tested against the true position of every texel. So a brush is
round and the right size on every panel, crosses a door gap like a real spray fan, and cannot bleed to an unrelated island of the atlas. Panels that are
open or off are left out. Only 32 x 32 tiles near the capsule are touched (indirect dispatch), and only they are measured again.

| Tool | Radius | Does |
|---|---|---|
| `wash` | 0.34 m | takes dirt, leaves water that dries in place |
| `grind` | 0.13 | takes everything, last of all rust. Leaves bright steel with arcs |
| `sand` | 0.09 | dulls and thins paint, levels filler |
| `fill` | 0.08 | builds filler over anything, rust too |
| `prime` | 0.26 | needs clean metal to last. Over rust it only looks right |
| `spray` | 0.24 | new color. Slow passes gloss, too long in one place runs |
| `polish` | 0.11 | brings back gloss, takes chalk and light scratches |

`night(day, rng)` lets bare and unprimed metal flash-rust and rust come back through paint. `finish(tool, pct)` is the same work done by paid help.

## The layers of the shader
From below: steel, bloom and rust, holes, filler, primer, old paint with chips and hairlines, new paint, dirt, water.
Things worth knowing before changing it:
- Layers are mixed as **light scattered** and **light mirrored**, not as albedo and metallic. Mixing metallic turns every soft edge between steel and paint white.
- The coat is the main highlight. Godot's `CLEARCOAT` keeps the smooth normal, so a dent would not show in it, and dents live in reflections.
- Detail is laid on in meters from the two sides a surface faces most, on the car at rest. It runs on across gaps and does not swim when a door opens.
- Every threshold is at least a pixel wide (`edge()`), which is why the edges do not crawl.
- Hidden rust changes almost nothing head on. The uneven skin and the duller shine grow with the square of the viewing angle; blisters stand up where it starts to lift.
- Dents move the vertices and tilt the pixels (up to 8 a car). `pull_dent(i, amount)` takes them out, `push_dent` makes one.
- Primer is red oxide. On red cars it is gray, or nobody could see where it is.

## The other materials
`CarMaterials.dress(model)` swaps them in by name. `CarMaterials.tell(node, {"dirt": .4, "wear": .2})` changes one part without a new material.

| Shader | For the names | Per part |
|---|---|---|
| `chrome` | `chrome`, `steel_chrome` | `wear` cloud and rust freckles, `dirt` |
| `cast_metal` | `cast_iron`, `cast_iron_painted`, `alloy_cast`, `alloy_machined`, `alloy_dull`, `iron_raw`, `iron_machined`, and with road dirt `wheel_rim`, `steel_wheel`, `exhaust_steel`, `tank_steel` | `dirt` 1 to 0 while you clean, `wear` |
| `rubber` | `rubber`, and with road dirt `tire_*`, `rubber_mat`, `plastic_black`, `plastic_trim` | `wear` gray bloom and cracks, `dirt` |
| `glass_car` | `glass_clear` | `dirt`, `wear` scratches, `rain`, `crack` (point, size), `wiper` (pivot, length) |
| `lamp_lens` | `lens_clear`, `lens_amber`, `lens_red` | `lit`, `middle` (bulb, size), `dirt`, `wear` |

**Vertex color of engine and chassis parts: white is a clean part.** Red goes down where dust and crust gather, green where oil runs, blue where neighbors
shade it. Plastics carry a plain tint instead, with the oil share in alpha (`art/engines/mask.py`).

There are two kinds of dirt. **Machinery** (`settles()` in `paint_common.gdshaderinc`): thin dust only where a face looks up, a dark film in pockets, around
joints and toward the bottom, wet oil where green says so, and little on what stands free. **Road** (`road`): dust from the tires on every side, for wheels,
tires, bumpers and trims. Below a node called `part_*`, wheels excepted, rubber and plastic always count as machinery.

## Sparks, dust, spray, water, foam
`ToolFx.make("grind")` gives the right scene from `shaders/fx/`. Keep one and move it: `aim(position, normal, nozzle)`, `run(true)`. `share` lowers the
number of particles on weak computers. None of them cast shadows, collide or read the screen.

## Costs
The Pico (`pico.glb`, 8.6 m2 of paint in reach, 25 m2 with everything inside), 30 December 2026. Other programs used the card during all runs, so
the ranges cover two or three runs, and the low end is closer to what a player will see.

| [M] | 1024 (default) | 2048 |
|---|---|---|
| texel on the car | 6.3 mm | 3.2 mm |
| video memory for the maps | 16 MB | 64 MB |
| one frame of a stroke, graphics | 0.21 to 0.29 ms | 0.22 to 0.76 ms |
| one frame of a stroke, processor | 0.26 to 0.31 ms | 0.26 to 0.52 ms |
| `hit()` | 0.09 to 0.15 ms | the same |
| `measure_later()` | 0.09 to 0.13 ms | 0.09 to 0.21 ms |
| `measure()`, waits for the card | 5 to 8 ms | 7 to 17 ms |
| another car of a known model | 9 to 11 ms | 20 to 47 ms |
| `save()` after a lot of work | 101 to 108 ms, 336 to 370 KB | 381 to 612 ms, 872 to 967 KB |
| `restore()` | 68 to 77 ms | 215 to 291 ms |
| paint filling the whole 1080p picture, against a plain material | +3.0 to +4.5 ms | +2.8 to +3.1 ms |
| whole car at 3 m | below what can be measured here (-1.4 to +0.5 ms) | the same |

- A car nobody has worked on saves nothing but its seed.
- **The first car of a model takes 2 to 4.4 s** and blocks: about 2 s of it finds out what is in reach, once per model and PC (`user://cache/reach_*`),
  then about 0.5 s. The last eight models stay in memory. Do it behind a loading screen. `save()` also belongs where a tenth of a second does not show.
- 2048 fits the budget of 1 ms a stroke too. An early run said otherwise (up to 4.3 ms), but the card was busy then. We stay at 1024 for memory
  and for the size of saves; `{"size": 2048}` is there for one car on High.

### Why compute shaders
The same brush, one stroke, three ways **[M]**:

| | per frame | also |
|---|---|---|
| **compute shader** | 0.2 to 0.3 ms graphics, 0.3 ms processor | true distances on the car, mipmaps, measuring, no read back |
| SubViewports | 0.17 to 0.26 ms graphics, 0.11 to 0.19 ms processor only to copy the three maps | no brush yet, no mipmaps, twice the memory, no measuring |
| images on the processor | 17 to 27 ms brush loop, 20 to 23 ms mipmaps and upload | far over the budget |

**Never read the card inside its own callback.** `buffer_get_data_async` and `texture_get_data_async` call back in the middle of the card's work, and
reading again in there crashes Godot 4.8. So every late answer goes through `call_deferred`, and listeners of `worked` and `measured` may read whatever
they like. `test_listeners_may_read_the_card` watches this. While a tool runs use `left_later()`, not `left()`.

### Render settings
`garage.tscn` as it was on 30 December 2026 (1836 objects, 1288 draw calls, 2.9 M triangles, 814 MB of video memory), 1920x1080 **[M]**.
As it comes, with SSAO, fog and glow: **15.3 ms** graphics, so just under 60 frames a second, with no car in it. With the room hidden 2.1 ms.

| Setting | Cost | Picture without it at that moment |
|---|---|---|
| glow | +1.0 ms | 14 ms |
| volumetric fog | +0.7 | 12 |
| SSR | +2.1 | 10 |
| SSAO | +3.3 | 9 |
| shadows of the 10 lights | +5.3 | 15 |
| drawn at 77 %, FSR 1 | -3.4 | 19 |
| MSAA 2x | +7.1 | 20 |
| MSAA 4x | +18 | 25 |
| FXAA | +3.5 | 26 |
| SMAA | +4.3 | 28 |
| TAA | +14 | 22 |

The last column should be about 9 to 12 all the way. It grew because other programs took more of the card as the run went on. So the rows from MSAA down
are too high, perhaps by a factor of two, and only good for comparing with each other. Measure again on a quiet PC before deciding on them.

SSIL cost 121 ms on a busy card, and SDFGI made Windows reset the graphics driver, which takes down every program that draws. `bench_settings.gd`
leaves both out unless told `heavy`, and switches off anything that makes a frame longer than 90 ms. Neither belongs in a preset for this card.

## Engine features
| Used | For |
|---|---|
| Compute on the main rendering device, `Texture2DRD` | the maps stay in video memory and are used directly |
| Indirect dispatch | a stroke costs what it touches |
| `buffer_get_data_async` | numbers arrive a few frames later without stopping anything |
| `TriangleMesh` | exact ray hit on the visible metal in native code; physics shapes are too coarse |
| Instance uniforms | one material for all parts of a kind |
| BC7 with mipmaps, one mip level worked out per pixel | detail textures. Only the three state maps are filtered anisotropically |

| Not used | Why |
|---|---|
| `CLEARCOAT` | see above |
| Own `light()` function | loses soft area lights and costs a branch per light |
| Decals for rust and dirt | they do not know what lies under them, cannot be measured, and stack up |
| SubViewport painting, CPU images | see the comparison |
| Screen-space refraction in glass | a second copy of the screen for every pane; beads show by their highlights |
| Static lightmaps on cars | the importer would overwrite UV2 |

## Without a graphics card
`--headless` has no rendering device. `BodyCpu` then does the same work in GDScript at 64 square (`cpu_size`), slower and coarser, so tests of the rules and of the game can
run. `tests/shaders` runs both ways.

## Rules for models
- Material name starts with `paint_body`. UV2 unique, 0..1, shared by all painted panels of the car, 4 px between islands at 2048. Normals present.
- What swings or comes off has its own object below `hinge_`, `part_` or `panel_`. That name is the panel's name (at most 126).
- Export with everything closed. That pose is "rest", where strokes and rust are measured.
- Never import with static lightmaps, and never let anything else write UV2.
- No two places of the car may share a texel, mirrored or not: one texel holds one state, so rust on one spot would show up on the other.
  `tests/shaders/test_models.gd` checks every car in `assets/vehicles`.

## Looking at it
- `shaders/bench.tscn`: sliders for car and for single layers, four lights.
- `gd.sh -s res://shaders/bench_shots.gd -- <folder> [filter]` every paint state; `bench_parts.gd` the other materials and effects.
- `gd.sh -s res://shaders/bench_cost.gd [-- model.glb]` the paint's costs; `bench_settings.gd [-- scene]` the render settings'.
- `gd.sh -s res://shaders/bench_shimmer.gd [-- model.glb]` turns the camera by a quarter of a pixel a frame and compares the flicker with a plain material.
- `gd.sh -s res://tests/run.gd -- shaders`, with and without `--headless`.

## Known weak spots
- The Pico built on 30 December 2026 at 12:21 had an atlas that overlapped itself: 9.4 % of the used texels belonged to two places, 64 % of the inner fender
  tops. It showed as short parallel spikes there and as straight-edged dark bands on outer panels. In the `pico.glb` of 13:40 it is 0.07 %, with 6 % of the
  fender tops left. That was read from the file; no picture of the new build has been taken, and Godot has to import it first.
- `pico_ao.png` has three black windows on each inner fender, in the newest build too. The shader never lets baked shade go below 0.35.
- Up close and without anti-aliasing the paint flickers more than a plain material: at 1 m 3.2 % of the pixels jump by more than 16 of 255 for a quarter
  of a pixel of camera movement, against 0.01 % **[M]**. Part of that is just the detail a plain material does not have. At 3 m and 10 m there is no difference.
- The first car of a model blocks for 2 to 4 s.
- Metallic paint is mild: it brightens toward the light, but single flakes hardly show.
- What people touch or what gets hot cannot be told from the model, so grime follows only its vertex colors, height and direction.
- Hidden rust is meant to be nearly invisible head on. Whether players find it at a glancing angle has not been tried with a player.
- A position in a browser save cannot be carried over, only its shares: the old grid belonged to another car shape.
- Render settings from MSAA down were measured while other programs used the card. See the note there.
- Dents land on metal that can be seen from outside, but trim is not considered: one can sit half under a rubbing strip. The outline of a door does not bend.
