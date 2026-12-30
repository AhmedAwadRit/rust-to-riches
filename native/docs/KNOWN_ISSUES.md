# Known issues

What is wrong or missing in the native game today. Newest state: 2026-12-30.

## Serious

1. **The graphics driver reset in long test runs** (`Vulkan device was lost`), each time with several programs drawing on the same card. One reset came from a
   test script that switched on the most expensive light effects. The game uses 1.2 to 1.9 GB of video memory. Needs a long run on a quiet PC.
2. **Six cars still borrow the Pico's shape**: wagon, kanzler, magpie, brute, cuneo, goshawk. Seven have their own (pico, loaf, hauler, sedan, nonna,
   sprint, quarry). There are two engines: the four-cylinder and the V8. The six-cylinder and Nonna's two-cylinder still use the four-cylinder.
3. **No frame rate has been measured on a quiet PC.** See [PERFORMANCE_REPORT.md](PERFORMANCE_REPORT.md).

## Missing

- Sounds for wipers, windows and turn signals. Walls do not muffle sound.

## In the game, not yet played through by a person

- Test drives in the town, raising a car on stands, hoisting the engine, the measuring tools, photos in the paper, Rico's lot across the road.

## Never checked by a person

- How anything sounds. All sounds are made by calculation and were judged by measurement only.
- A real controller. The buttons are mapped and the screens show them, nobody has held one.
- How long a first career takes and whether it is fun.

## Traps for whoever builds it

- Load scenes in the background without sub threads (see the performance report).
- The finished game does not forgive what the development engine only reports: a missing file becomes a crash. `tools/make_exe.sh` runs the finished
  game's own check for that reason. Never hand out a build that did not pass it.
- Never read from the graphics card inside the answer of another read. Use `call_deferred`.
