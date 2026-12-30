# Known issues

What is wrong or missing in the native game today. Newest state: 2026-12-31.

## Serious

1. **The graphics driver resets, and the cause is not known.** Windows counted 22 resets on 2026-12-30 (15 of them between 10:44 and 14:05, the last at 22:49)
   and three in the whole year before. The game then ends with `Vulkan device was lost`. What is known:
   - In every case that was looked into, several programs of this project were drawing on the card at once. Not every one of the 22 was looked into, and it does
     not clear the game, which was one of those programs.
   - The breadcrumbs of three lost laps end in the same place, three frames back at a plain copy of the picture. Nothing had been built just before.
   - The same laps with the same cars then ran seven times in a row without a reset, with up to four windows open.
   - On 2026-12-31 at 00:50 a lap was lost in the same way, 80 seconds after the PC had come back from a sleep with an empty battery. Windows wrote down no
     reset for that one, so it is probably a different case. The next laps were good.
   - The driver is from November 2021 (27.20.14540.15002). A newer one has not been tried; that is the owner's decision.
   - Not tried: the same laps with `--rendering-driver d3d12`, and an hour of play with nothing else running.
2. **Six cars still borrow the Pico's shape**: wagon, kanzler, magpie, brute, cuneo, goshawk. Seven have their own (pico, loaf, hauler, sedan, nonna,
   sprint, quarry). There are two engines: the four-cylinder and the V8. The six-cylinder and Nonna's two-cylinder still use the four-cylinder.
3. **No frame rate has been measured on a quiet PC.** See [PERFORMANCE_REPORT.md](PERFORMANCE_REPORT.md).

## Missing

- Wipers, side windows and turn signals cannot be operated: the cars have the parts, but no key and no script moves or lights them. So they have no
  sound either. The sound comes with the function.
- Closed shutters, car doors and hoods muffle ([AUDIO.md](AUDIO.md)). Not covered: the office wall, houses in the town, and other cars' closed doors.
- The shutter, the shop radio, the compressor, the tap, the fridge and the office door work without a sound: nothing listens to `thing_used` in
  `world/garage/garage.gd`. The sounds for the shutter, the radio and the compressor exist.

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
