# Known issues

What is wrong or missing in the native game today. Newest state: 2027-01-02.

## Serious

1. **Demo 0.1 on the releases page cannot be played in the garage.** The jack listened for E, both mouse buttons, the wheel and Escape from the first
   moment on and kept them for itself, so no door opened there, no computer and no hood. Version 0.2.0, which was never handed out, had the same fault.
   Repaired in 0.2.1. No test noticed, because all of them called what a key does instead of pressing it. `tests/play/pad.gd` now plays with real keys and with a
   controller's buttons only, and the finished game presses its own keys in `main/self_check.gd`.
   Version 0.2.1 was not handed out either: the garage worked, but many repairs could not be finished (see [DEVELOPMENT_PROGRESS.md](DEVELOPMENT_PROGRESS.md),
   2026-12-31, midday). Repaired in 0.2.2, and `tests/play/fix.gd` plays whole repairs with real keys.
   Version 0.2.2 was not handed out either: on the four cars with a V8 the gearbox (41 kg) could not be taken out, and with it no clutch, no synchromesh and no
   rear main seal. Repaired in 0.2.3: on stands, the floor jack lets it down.
   **In 0.3.0 a sale can get stuck.** When a buyer names a fault they found, your answer changes nothing on the screen: the two answers stay, there is no price and
   no way to walk away, and only closing the game helps. Found on 2027-01-01 in the source that 0.3.0 was built from, not tried in the published .exe. Repaired in 0.3.1 (`play/facts.gd`,
   `talk`), published on 2027-01-02.
2. **With Vulkan this PC's graphics driver resets. The game now uses Direct3D 12.** Windows counted 36 resets between 2026-12-30 10:44 and 2026-12-31 05:23,
   and three in the whole year before. Each one belongs to a run of this game, and the game is then gone at once. What was found on 2026-12-31:
   - One view of the street, 1920 x 1080, a few people walking, nothing else drawing: **lost in 8 of 8 runs with Vulkan**, after 25 to 113 seconds.
     It made no difference whether it rained, whether the card's time was measured, or whether the picture was limited to 30 a second. So it is not the rain,
     not the measuring and not the heat of a card that works too hard.
   - The same view with Direct3D 12 stood 3 minutes and then 7 minutes without a reset, at the same load. The picture is the same but for what moves.
   - Smaller windows (1280 x 720) mostly lived for many minutes with Vulkan, which is why it took so long to find.
   - The driver is from November 2021 (27.20.14540.15002, Radeon Pro 5500M). A newer one has not been tried; that is the owner's decision. Which part of the
     picture the driver fails on is not known, and other cards have not been tried at all.
   - Direct3D 12 takes more video memory: 2.3 GB for that view instead of 1.4 GB. Settings, Display, Graphics driver still offers Vulkan, and where Direct3D 12
     cannot run the engine takes Vulkan by itself. Files saved by demo 0.1 say "Vulkan" though nobody chose it, so that word is not counted (`core/settings.gd`).
   - The engine picks its driver before any script runs, so with Vulkan chosen the game starts twice. After a crash with Vulkan the next start stays with
     Direct3D 12 and says what happened, so nobody is locked out. To try Direct3D 12 once while Vulkan is saved, start the game with
     `--rendering-driver d3d12 -- --driver-tried`; without the second part it goes back to Vulkan.
   - A run that broke off is noticed at the next start: the title says so, says when the career was last saved, and offers the other driver (`core/last_run.gd`).
   - **Demo 0.1 on the releases page still uses Vulkan.**
3. **High and Ultra do not reach 60 pictures a second everywhere on this PC** once the card is warm: about 51 and 30 in the garage at 1920 x 1080, 42 with High at
   3072 x 1920, and 28 to 33 there in the finished game after a while. Since 0.2.2 the game draws the world a little smaller by itself when that happens. At 1920 x 1080 Low does everywhere and Medium just about (59 at worst). See [PERFORMANCE_REPORT.md](PERFORMANCE_REPORT.md).

4. **Windows demo 0.2.7 can stand still while it loads on a PC with few processor cores, for good.** Every file loads on a thread of its own and then waits for its
   shaders, which need a free thread too. With all of them loading, none is left. Proven here with three threads, Vulkan and an empty shader cache: the old version stood still
   at 46 seconds of processor time, the new one reaches the title. With Direct3D 12, which demo 0.2.7 uses, the shaders come finished with the game, so there it is unlikely, but
   nobody has tried it on such a PC. Repaired in 0.3.0 (`main/main.gd`, `_load_world`), not in the published Windows version.
5. **In Windows demo 0.2.7, paint, clothes and beards fail with OpenGL**, which the engine falls back to on a PC without Direct3D 12 and Vulkan. Repaired in 0.3.0.
6. **No real Mac has run the Mac version yet.** On GitHub's virtual Mac both programs in it pass their check with the right pictures: the one for Apple chips (Metal) and the one for
   Intel (Vulkan through MoltenVK). Intel needs macOS 11 or newer, Apple chips need macOS 13 or newer: that is how the engine is built. Intel's own graphics chips may draw badly;
   the way out is OpenGL. From 0.3.1 on the game finds it by itself. 0.3.0 needs the Terminal: `open -a "Rust to Riches" --args --rendering-method gl_compatibility`.

   **The first start on an Apple chip has become slower.** To the title with an empty shader cache on the virtual Mac: 638 s in 0.3.1, 178 s in 0.3.0 (Metal). The check as a whole took 775 and 805 s in two runs, 299 before.
   For Intel (Vulkan): 155, 190, 193 and 221 s, before 128 to 161. Why is not known. Later starts were not measured. The page and the release say that it takes long.
7. **Until 0.2.7, washing, grinding and painting your own car never changed its price.** The surface measured itself, but nobody wrote the result down.
   Repaired in 0.3.0 (`play/car.gd`); careers from before are measured again when they load. `tests/play/test_body_counts.gd`.

8. **Until 0.2.7, a car of yours had more rust every time you loaded your career** (3 percent of its body more on a neglected Pico), and was worth less for it.
   Repaired in 0.3.0 (`shaders/body_surface.gd`). Rust that an older version has already added stays: nobody can tell it from the real one. `tests/play/test_paint_kept.gd`.

9. **Until 0.2.7, the last tenant's boat things stayed in bays 2 and 3 after you had paid for them,** and your car stood in the middle of them. The garage had a switch for it that
   nobody used. Repaired in 0.3.0 (`play/shop.gd`, `_clear_bays`). `tests/play/keep.gd` looks whether every car has its bay to itself.

10. **Until 0.2.7, a car in pieces started, drove and sold like a whole one.** With 78 parts on the floor, the battery among them, a Pico was worth exactly what it was worth before. The
    rule that knows what is missing was there (`Assembly.ready()`), and the key had a place for a reason (`wont_start`), but nobody connected them. Oil and coolant ran out and could
    never be filled up again, and the game told you to use a drain pan that nobody could pick up. Repaired in 0.3.0: `Assembly.key()`, `Shop.grounded_by()`, `Shop.pan()`,
    `Shop.fill_up()`. In a career from 0.2.7, every closed engine is full again when it is loaded. `tests/play/apart.gd`, and `fix.gd` ends every repair with a car that starts.

## Missing

- The list of keys has no button of its own on a controller: there the button for hints does it when it is held.

- The rear windows stay shut: nobody can reach their winders from the driver's seat. Both front windows, the wipers and the turn signals work (`play/seat_controls.gd`).
- Closed shutters, car doors and hoods muffle ([AUDIO.md](AUDIO.md)). Not covered: the office wall, houses in the town, and other cars' closed doors.

## Small things

What the people who built the parts say about their own work. None of it stops you from playing.
What is weak in each car is in [VEHICLE_KIT.md](VEHICLE_KIT.md).

- **Cabins:** sedan and Kanzler have a small red patch beside the parcel shelf, seen only from the back seat. The Brute has a slit of 2 cm between the roof lining
  and the top of the windshield. The Goshawk's rear pillar has a jagged edge under the lining. On the Nonna, door steel shows through the card in narrow places.
- **Wipers:** the arms were modeled too short, so they stretch a little while they sweep. The Sprint's touch the windshield seal.
- **Work:** two to four of a hundred bolts on each car cannot be seen from anywhere, such as the inner bolts of the lower arms. They glow through the metal and the
  hand finds them, but the tool then goes through what is in front of it. The table for every car: `tests/mech/reach_cars.gd`.
- **Signs of a fault:** the hole in the frame is painted on, without depth. On the Quarry the wet carpet can hardly be seen. Only the hood or the right fender hangs crooked,
  never the left one. The coolant tanks have no marks for full and empty.
- **Rain:** on wet nights the edge of the garage's light shows faintly on the apron. In heavy rain Harbor Road is an even gray. Drops are not seen on the paint
  of a car, nor in the mirrors.
- **Moped:** its mirror is blotchy. It changes to the simpler model at 30 m without a fade.
- **Sound:** the auctioneer's chant is one loop of 7.8 seconds. The murmur of people has no consonants. Settings, Sound, Voices turns it down.
- **On this PC the card slows down** when it is warm, after about 45 seconds of full work, with either driver. The same picture then takes about 40 % longer.

- **The very first start** can take up to two minutes, and the window does not react while the graphics driver translates the shaders.

## In the game, not yet played through by a person

- Test drives in the town, raising a car on stands, hoisting the engine, the measuring tools, photos in the paper, Rico's lot across the road.

## Never checked by a person

- How anything sounds. All sounds are made by calculation and were judged by measurement only.
- A real controller in somebody's hands. `tests/play/pad.gd` plays a flip, the jack, all five instruments and a bolt with a controller's buttons and sticks alone,
  as the engine reports them. How it feels, and whether other makes of controller report the same, nobody knows.
- How long a first career takes and whether it is fun.

## Traps for whoever builds it

- Load scenes in the background without sub threads (see the performance report).
- The finished game does not forgive what the development engine only reports: a missing file becomes a crash. `tools/make_exe.sh` runs the finished
  game's own check for that reason. Never hand out a build that did not pass it.
- Nothing that moves all the time may throw a shadow in the garage. A lamp there draws its shadows again when something in its light moves, and with six
  lamps that is 2,800 draw calls in every picture. Render layers and `shadow_caster_mask` do not prevent it, `cast_shadow` off does.
- Never read from the graphics card inside the answer of another read. Use `call_deferred`.
