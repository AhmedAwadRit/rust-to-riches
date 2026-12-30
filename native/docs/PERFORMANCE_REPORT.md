# Performance

Reference PC: i9-9880H, 15.9 GB, Radeon Pro 5500M with 4 GB, Windows 10, a 3072 x 1920 monitor. Godot 4.8, Forward+, Vulkan.

**Every frame rate below was measured while other programs used the processor fully and the graphics card in part.** Counts (draw calls, triangles,
memory) do not depend on that and can be compared. Frame rates cannot, and there is no measurement on a quiet PC yet.

## Counts in the running game, 1280 x 720, preset high, 2026-12-30

| View | Draw calls before | Draw calls now | What changed |
|---|---|---|---|
| One car in the bay | 2,928 | 747 | Small engine and chassis parts are only drawn, and only throw shadows, up close. The town no longer goes into the shadows of the garage's lamps |
| Hood open | 4,083 | 1,112 | 45 of 92 engine parts are not drawn until something in front of them is off |
| Title, garage at night | 6,328 | 1,314 | The town has a layer of its own. The leftover sun, too weak to see, is off: its shadow alone was 1,777 (measured by switching it off, `tests/play/title_lamps.gd`) |
| Town at street level | | 103 to 221 | Streets are a few large meshes |
| Town from above, everything in view | | 837 | |

**Why "before" is so high:** a lamp in the garage reaches nine meters, a street is one mesh that starts within them, so every lamp drew the whole street
into its shadow. `TOWN_LAYER` in `main/main.gd` keeps them apart.

Video memory: about 1,240 MB with garage, town and a car. Every person on the street adds 8 MB, nine at most. Memory in use by the game itself: under 300 MB.

## Frame rates on the busy PC

| View | Frames per second | |
|---|---|---|
| Title | 15 | 1280 x 720 |
| Garage | 17 | |
| One car | 17 | |
| Working on the engine | 6 | the first look at an engine also compiles its shaders |
| Driver's seat | 7 to 8 | |

The demo 0.1 as a finished game at 3072 x 1920 on the same busy PC: title 28, garage 38, one car 25, engine work 11, driver's seat 7. It was built before
the shadow layers above.

The same evening with less running beside it, 1280 x 720, development engine: one car 55, hood open 49, all places in town 60 (the limit of the monitor).

Before that day the same garage, alone on the card at 1920 x 1080, took 15.3 ms a frame, about 65 a second (`shaders/fx/bench_cost`).

## A lap of the test loop, from the driver's seat

`tests/play/town_drive.gd` drives the 1,160 m by itself and writes down every stretch. 1280 x 720, preset high, mirrors on, 2 to 5 other programs of this
project running.

| Car | Frames per second by stretch | Draw calls | Longest frame |
|---|---|---|---|
| Bremer 320 | 55 to 60 after the first stretch | 1,109 to 3,535 | 1,940 ms (before the fix below) |
| Kasai Sprint | 24, 46, 48, 51, 59, 58 | 1,131 to 3,489 | 464 ms |
| Cuneo | 52, 60, 59, 60, 60, 49 | 929 to 2,065 | 453 ms |
| Fazzari Pico at 20:30, first 112 m | 49, 43 | 1,045 to 1,887 | 187 ms |

**The two-second stop at the gate.** Everybody would have had it on the first drive: when the garage's light volume (VoxelGI) leaves the picture for the
first time, Godot builds every draw program again without it, 165 at once. Now `Main._first_look` shows the town, a car and the passers-by once behind the
black picture at the start, and getting into a car does the same for the view from the seat (`Main.rehearse`). 2,051 ms became 298 ms at most on the same
60 m. The rest of the long frames were passers-by who were loaded when they appeared; they are all made at the start now.

**Shadows in town.** The sun's shadow reached 34 m, made for the garage. In town it now reaches 130 m in four steps. That costs about 1,000 to 1,500 draw
calls and was not visible in the frame rate above.

## Loading

| | Seconds | |
|---|---|---|
| Player, garage and town | 5 to 8 | the finished game, all scenes together |

**From the start to the title** (`tests/play/start.gd`, development engine, PC busy): 39.8 s, now 24.1 s. The longest time the picture stood still was
10.2 s, now 3.6 s. The finished game is faster, but has not been measured since.

**What a car costs to bring in** (`tests/play/car_cost.gd`, milliseconds, Kasai Sprint GT with its engine):

| | Before | Now | |
|---|---|---|---|
| Finding out which paint can be seen from outside | 1,430 | 40 | worked out while importing, kept in the model (`vehicles/model_import.gd`) |
| Body, first car of a kind | 1,690 | 1,260 | |
| Engine, first car of a kind | 1,640 | 1,600 | |
| Body and engine, every further car of that kind | 3,250 | 1,310 | collision shapes are kept on the mesh (`core/shapes.gd`) |

The cars of the title load together with the garage now. What is left is mostly setting up 100 parts and 190 bolts one by one.

`ResourceLoader.load_threaded_request` must not be called with sub threads. It saves about two seconds and **hung the finished game in two starts out of
three**: every file is a task, and all sixteen threads wait for each other. The development engine never showed it.

## What the first start chooses

`Settings.pick`: a card of its own gets "high", graphics inside the processor get "low". Up to about 1920 x 1200 the picture is drawn in full. On a bigger
monitor "medium" and "high" draw 1.5 million pixels and put the picture together from several frames (FSR 2). A 3072 x 1920 monitor gets a render scale of
0.5. The scale follows the window, so a small window is drawn in full. What the player sets by hand stays.

Until 2026-12-31 it was FSR 1 at 0.61 with MSAA 2x and SMAA. That one scales up single frames, and every thin seam on a car became a dotted line. Measured at
3072 x 1920, a Magpie in the garage, each against FSR 1 at 0.61 right before and after it (`tests/play/gpu_cost.gd`). Test runs without a picture used the
processor meanwhile, and the card slowed down while the battery charged, so take these as directions:

| Way | Time on the card | Seams |
|---|---|---|
| FSR 1 at 0.50 | -20 % | dotted |
| FSR 1 at 0.70 | +43 % | dotted |
| **FSR 2 at 0.50** | **-49 %** | solid |
| FSR 2 at 0.59 | -8 % | solid |
| FSR 2 at 0.67 | -13 % | solid |

The two last ones cannot both be right; FSR 2 costs about as much as before at the same scale, and clearly less at half. Share of the parts in the same
picture: lamps 25 %, ambient occlusion 21 %, haze 19 %, SMAA 17 %, shadows of the lamps 11 %, sun's shadow 4 %, glow 4 %, light volume 3 %, MSAA nothing.

The first switch to FSR 2 stops the picture for five seconds, once. Later ones take a tenth of a second.

## Paint

See [GRAPHICS_PIPELINE.md](GRAPHICS_PIPELINE.md): a stroke costs 0.2 to 0.3 ms on the card and as much on the processor, 16 MB of maps for each car.

## Still to do

1. Measure everything again on a quiet PC, at 1920 x 1080, on all four presets.
2. A long run (an hour) with nothing else drawing, to see whether the graphics driver still resets. See the first point in [KNOWN_ISSUES.md](KNOWN_ISSUES.md).
