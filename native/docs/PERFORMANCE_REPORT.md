# Performance

Reference PC: i9-9880H, 15.9 GB, Radeon Pro 5500M with 4 GB, Windows 10, a 3072 x 1920 monitor. Godot 4.8, Forward+. Numbers up to 2026-12-31 05:30 are from Vulkan, later ones from Direct3D 12.

## OpenGL, 2027-01-01

On the reference PC, in the garage: 69 to 86 ms a frame before, 15 to 22 ms now. Every lamp that throws shadows draws the scene once more there, so with OpenGL only the sun
does, the lamps are plain, and a soft dark patch under each car stands in for the rest (`Settings.plain`, `play/car_shade.gd`). Not measured on a Mac.

## Less video memory, and a steady pace, 2026-12-31, afternoon

**Every buffer costs at least 64 KB with Direct3D 12.** A car with its engine has about 900 surfaces. Each had one buffer for every level of detail, and all of it
again as a simpler shape for shadows: 500 MB for 20 MB of shapes. Together with whatever else is open that filled the 4 GB of the card, and then the same
picture took 60 to 240 ms instead of 13. Shapes with fewer than 2,000 triangles go without both now (600 in the town, where things are seen from far away). The
import scripts of all models call `core/slim.gd` for that.

| High, 1920 x 1080, a Magpie with its engine | Before | Now |
|---|---|---|
| Video memory | 2,770 MB | 2,388 MB |
| of that the car | 508 MB | 283 MB |
| Triangles in the garage | 1.46 million | 1.49 million |
| Time on the card, enough memory | 13.2 ms | 13.5 to 14.0 ms |
| Time on the card, another program holding 1.3 GB | 61 ms | 13.5 ms |

The pictures are the same. The rows of times are single runs on a PC that was busy with other work: they show that nothing got slower and that there is more room
before the card is full, not a gain of a few percent. The tables below were measured before this change and have not been repeated on a quiet PC. When the processor is
busy at the same time, the card of this PC still drops to 100 ms and more for some seconds: the two share their power and cooling.

**The game keeps its pace by itself** (`core/pace.gd`, Settings, Graphics, "Keep it smooth", on from the start). When fewer than 56 pictures a second are shown
for two seconds and the graphics card is the reason, the world is drawn at 90, then 80, then 70 % of the chosen scale. When there is time to spare for eight seconds it
goes back up, and after a step up that was too much it waits a minute and a half. Words and buttons stay sharp. At a scale of 1.2, far too much for this
card, it went from 26 to 48 pictures a second within ten seconds. It does nothing when the processor is the slow one, when a lower frame limit was asked for, and in the
test runs below (`RTR_DEV`), so those numbers are without it.

## Frame rates on the quiet PC, 2026-12-31

`tests/play/frame_rates.gd` with Direct3D 12, a Magpie with its engine, nothing else running (processor 2 % busy), not waiting for the monitor. Every
preset goes through all views in this order without a break. Pictures a second:

**1920 x 1080**

| View | Low | Medium | High | Ultra |
|---|---|---|---|---|
| A car in the garage | 95 | 67 | 69 | 30 |
| Its engine, hood open | 91 | 62 | 69 | 30 |
| The street | 193 | 81 | 95 | 62 |
| The street, rain at night | 183 | 77 | 95 | 51 |
| Driving | 141 | 72 | 83 | 49 |
| Driving, rain at night | 128 | 69 | 78 | 48 |
| The first view again, card warm | 114 | 59 | 51 | 30 |

**3072 x 1920** (the picture is put together from smaller ones, at half the size)

| View | Low | Medium | High |
|---|---|---|---|
| A car in the garage | 81 | 48 | 42 |
| Its engine, hood open | 81 | 47 | 42 |
| The street | 144 | 65 | 60 |
| The street, rain at night | 123 | 57 | 56 |
| Driving | 126 | 62 | 55 |
| Driving, rain at night | 106 | 55 | 52 |
| The first view again, card warm | 97 | 49 | 42 |

Video memory in use: Low 2539 MB, Medium 2617 MB, High 2789 MB, Ultra 3109 MB; at 3072 x 1920 High 2977 MB.

**The finished game** (`RustToRiches.exe -- --check`, first start of a new player, 3072 x 1920, High, waiting for the monitor): title 42, empty garage 53, a car in
the bay 44, at work on its engine 41, in the driver's seat 44. The title comes up after 29 seconds with an empty folder and after 8
later on. On a PC that has never drawn the game the graphics driver has to translate the shaders as well, which is not in these 29 seconds, and Windows looks through a freshly
unpacked game: 62 seconds from the zip. With Vulkan it
took about two minutes the first time, with the window not reacting, and 15 seconds after that. With
a warm card, right after other runs, it was 28 to 33, and with tests using the processor at the same time 16 to 30: the two share their cooling in this PC.

- **The card gets slower when it is warm.** After some minutes at full load the same picture takes 40 % longer (High before the change below: 17.7 ms, then
  24.8 ms). The presets ran one after the other, so Low had the coolest card and Ultra the warmest. High at 1920 x 1080 was measured again alone, after the change.
- **High at 1920 x 1080 uses FSR 2 at 0.79 now** instead of MSAA 2x with SMAA in full. With a warm card the garage took 19.9 ms at 0.77 instead of 24.1 ms, and
  seams and wires hold together better. SMAA alone is as fast but dots every thin edge. Up to 1600 x 900 High still draws in full.
- Low is held back by the processor (6.6 ms on the card at 95 pictures a second), the others by the card.

**Where the time goes**, High at 1920 x 1080 in full, one part switched off at a time (`tests/play/gpu_cost.gd`, `window`):

| Part | Car, 17.7 ms | Engine, 18.9 ms | Hall, 23.9 ms | Street, 19.4 ms |
|---|---|---|---|---|
| Lamps | 29 % | 30 % | 17 % | 5 % |
| Shadows of the lamps | 11 % | 12 % | 16 % | 1 % |
| MSAA 2x | 19 % | 11 % | 18 % | 14 % |
| Light volume | 12 % | 8 % | 12 % | 28 % |
| Sun's shadow | 5 % | 6 % | 4 % | 7 % |
| Ambient occlusion | 4 % | 4 % | 0 | 7 % |
| Haze | 4 % | 4 % | 3 % | 3 % |
| SMAA | 3 % | 3 % | 3 % | 6 % |

### What moves in the light of a lamp

A lamp draws all its shadows again as soon as something in its light moves that throws one. Six lamps in the garage have shadows. Draw calls in the same view:

| | Before | Now | What moved |
|---|---|---|---|
| The engine runs | 3,681 | 1,151 | the needles on the dash, 2 cm long |
| A tool in the hand | 4,024 | 1,382 | the tool follows the mouse |
| Sitting in the car | 4,172 | 799 | the car trembled on its springs; now it comes to rest |

`cast_shadow` off is what helps. Render layers with `shadow_caster_mask` do not: the lamp draws again all the same. `tests/play/test_running_car.gd` checks
all 13 cars.

## Before that

**Every frame rate from here on was measured while other programs used the processor fully and the graphics card in part.** Counts (draw calls, triangles,
memory) do not depend on that and can be compared. Frame rates cannot.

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

`Settings.pick`: a card of its own gets "high", graphics inside the processor get "low". "Medium" draws up to about 1920 x 1200 in full, "high" up to 1600 x 900. On a bigger
monitor they draw 1.5 and 1.3 million pixels and put the picture together from several frames (FSR 2). A 3072 x 1920 monitor gets a render scale of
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

## 0.3.0 against 0.2.7

2027-01-01, three finished games in turn, three times each, on mains power, 3072 x 1920, quality High, nothing else busy. Pictures a second, the middle one of three:

| Place | 0.2.7 | 0.3.0, first build | 0.3.0 now |
|---|---|---|---|
| Title | 48 | 49 | 49 |
| Garage | 48 | 55 | 52 |
| One car | 45 | 50 | 49 |
| At work on the engine | 48 | 50 | **54** |
| Driver's seat | 51 | 52 | 51 |

Single runs differ by 5 and more, so only the engine and "0.3.0 is not slower" count as a result. **Do not measure on battery:** the same games gave 24 to 49 there, and 0.3.0
looked slower at the engine than 0.2.7, which was not true.

Every script was timed at the engine without drawing: of 7 ms a picture, 6.4 were `WorkMode`, and most of that was finding the bolt under the mouse. For each of the 254 bolts it asked
whether it can be turned right now before it looked whether it is near the mouse at all. 0.2.7 did the same. Now it asks only for the few that are near: 1.9 ms instead of 4.9 for all
of the work, and 6.9 ms from picture to picture instead of 10.6, without drawing. The old and the new way gave the same answer at 2,482 places.

## Still to do

1. A long run (an hour) with nothing else drawing, to see whether the graphics driver still resets. See the first point in [KNOWN_ISSUES.md](KNOWN_ISSUES.md).
