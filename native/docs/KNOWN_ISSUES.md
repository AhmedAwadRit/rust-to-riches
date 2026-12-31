# Known issues

What is wrong or missing in the native game today. Newest state: 2026-12-31.

## Serious

1. **The graphics driver resets, and the cause is not known.** Windows counted 22 resets on 2026-12-30 (15 of them between 10:44 and 14:05, the last at 22:49)
   and three in the whole year before. The game then ends with `Vulkan device was lost`. What is known:
   - Most came while several programs of this project were drawing at once. **That is not a condition for it:** on 2026-12-31 at 01:56:40 the card was lost with one
     single game drawing (full screen at 3072 x 1920, changing between two ways of scaling). Two Blender and two test runs without a picture used the processor.
   - The card's memory was not full: 3.1 of 4 GB, recorded every five seconds up to the reset.
   - It does not follow the power supply: resets came on the charger with a full battery and with a nearly empty one.
   - The breadcrumbs of three lost laps end in the same place, three frames back at a plain copy of the picture. Nothing had been built just before.
   - The same laps with the same cars then ran seven times in a row without a reset, with up to four windows open.
   - On 2026-12-31 at 00:50 a lap was lost in the same way, 80 seconds after the PC had come back from a sleep with an empty battery. Windows wrote down no
     reset for that one, so it is probably a different case. The next laps were good.
   - The driver is from November 2021 (27.20.14540.15002). A newer one has not been tried; that is the owner's decision.
   - Direct3D 12 works on this card: one lap of 420 m with the Magpie came to its end, 6 good, 0 bad. One lap proves nothing about resets. It was driven in a
     smaller window than the Vulkan lap before it, so the two cannot be compared for speed either.
   - The finished demo .exe starts with `--rendering-driver d3d12` too and passed its own check (2026-12-31, 03:33). The first start took 91 s, because the shaders
     are only prepared for Vulkan. Full screen, at the title 16 pictures a second, with other work running on the PC.
   - What the game does about it: a run that broke off is noticed at the next start. The title says so, says when the career was last saved, and offers
     Direct3D 12. The same choice is under Settings, Display, Graphics driver (`core/last_run.gd`).
   - Not tried: an hour of play with nothing else running, with either of the two.
2. **All 13 cars have a body of their own.** Some are shipped once more for small things: visors, levers, gaps at the strut towers. Engines: two, four and six in
   a row, and the V8, which also stands in for the Cuneo's own dress.
3. **No frame rate has been measured on a quiet PC.** See [PERFORMANCE_REPORT.md](PERFORMANCE_REPORT.md).

## Missing

- Wipers, side windows and turn signals cannot be operated: the cars have the parts, but no key and no script moves or lights them. Their
  sounds are ready ([AUDIO.md](AUDIO.md)) and stay silent until a script asks for them.
- Closed shutters, car doors and hoods muffle ([AUDIO.md](AUDIO.md)). Not covered: the office wall, houses in the town, and other cars' closed doors.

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
