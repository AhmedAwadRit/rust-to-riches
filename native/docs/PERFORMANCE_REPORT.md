# Performance

Reference PC: i9-9880H, 15.9 GB, Radeon Pro 5500M with 4 GB, Windows 10, a 3072 x 1920 monitor. Godot 4.8, Forward+, Vulkan.

**Every frame rate below was measured while other programs used the processor fully and the graphics card in part.** Counts (draw calls, triangles,
memory) do not depend on that and can be compared. Frame rates cannot, and there is no measurement on a quiet PC yet.

## Counts in the running game, 1280 x 720, preset high, 2026-12-30

| View | Draw calls before | Draw calls now | What changed |
|---|---|---|---|
| One car in the bay | 2,255 | 871 | Small engine and chassis parts are only drawn, and only throw shadows, up close |
| Hood open | 2,973 | 1,219 | 45 of 92 engine parts are not drawn until something in front of them is off |
| Title, garage at night | | 2,839 | Not worked on yet: many lamps with shadows |
| Garage, empty bay | | 251 to 282 | |
| Garage with the town outside | | 1,141 | |

Video memory: about 1,200 MB in the garage with a car, 1,900 MB with the town. Memory in use by the game itself: under 300 MB.

## Frame rates on the busy PC

| View | Frames per second | |
|---|---|---|
| Title | 15 | 1280 x 720 |
| Garage | 17 | |
| One car | 17 | |
| Working on the engine | 6 | the first look at an engine also compiles its shaders |
| Driver's seat | 8 | |

Before that day the same garage, alone on the card at 1920 x 1080, took 15.3 ms a frame, about 65 a second (`shaders/fx/bench_cost`).

## Loading

| | Seconds | |
|---|---|---|
| Player, garage and town | 5 to 8 | the finished game, all scenes together |
| First car of a model | 2 to 4 | its paint atlas is worked out once. Happens behind the loading screen |

`ResourceLoader.load_threaded_request` must not be called with sub threads. It saves about two seconds and **hung the finished game in two starts out of
three**: every file is a task, and all sixteen threads wait for each other. The development engine never showed it.

## What the first start chooses

`Settings.pick`: a card of its own gets "high", graphics inside the processor get "low". The picture is drawn with about 2.2 (or 1.2) million pixels and
scaled up with FSR, so a 3072 x 1920 monitor gets a render scale of 0.61. The player can change all of it.

## Paint

See [GRAPHICS_PIPELINE.md](GRAPHICS_PIPELINE.md): a stroke costs 0.2 to 0.3 ms on the card and as much on the processor, 16 MB of maps for each car.

## Still to do

1. Measure everything again on a quiet PC, at 1920 x 1080, on all four presets.
2. The title: fewer lamps with shadows.
3. The town while driving.
4. A long run (an hour) to see whether the graphics driver still resets. It did twice, both times with several programs drawing at once.
