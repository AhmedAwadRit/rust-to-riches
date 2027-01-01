# Mechanical systems

What is bolted to what, and what your hands do to it. Code: `native/mech/`. Tests: `native/tests/mech/`.
The data format itself is in `NATIVE_REDEVELOPMENT.md`; the fields added to it since are listed below.

## The layers

| File | Does |
|---|---|
| `mech/assembly.gd` `Assembly` | The rules. No nodes, no `randf()`. State is one dictionary and saves as JSON. |
| `mech/mech_tools.gd` `MechTools` | The toolbox: what you own, which socket fits, what a tool can turn. |
| `mech/assembly_view.gd` `AssemblyView` | Binds a `.glb` to an `Assembly`. Moves bolts and parts, picks, highlights, ghost, bench, damage marks. |
| `mech/work_mode.gd` `WorkMode` | Close-up camera, mouse and stick, manual and assisted turning, the part in your hand. |
| `mech/hand_tool.gd` `HandTool` | The tool you see. Uses `tool_<id>` from `assets/engines/tools.glb` if it exists, a stand-in otherwise. |
| `mech/data_check.gd` `MechDataCheck` | Finds mistakes in a data file and takes the whole thing apart and back together. |
| `mech/marks.gd`, `shapes.gd`, `*.gdshader` | Damage pictures, stand-in shapes, highlight and ghost. |
| `mech/hands_on.gd` `HandsOn` | What measuring and lifting share: own eyes, buttons the assist can press, the list of steps. |
| `mech/meters.gd` `Meters`, `meters/*.gd` | The five instruments in use. One file per instrument (`MeterJob`). |
| `mech/readings.gd` `Readings` | The numbers they show, from the car's true faults. No nodes. |
| `mech/gauge_face.gd`, `cable.gd` | Faces drawn in a small viewport (LCD, dial, card, tube) and cables between two points. |
| `mech/lifting.gd` `Lifting`, `lift_state.gd` `LiftState` | Jack, stands, hoist, engine stand; and the statics and the order of things behind them. |
| `mech/data/tools.json`, `damage.json` | Tools and prices; what each fault looks like in the hand. |

## Using it

```gdscript
var data := Assembly.load_data("res://mech/data/engines/i4.json")   # Assembly.merge([a, b]) puts several files together
var asm := Assembly.create(data, car)                               # car: seed, rust, dirt, trueMiles, signs
var asm := Assembly.restore(data, saved)                            # saved = asm.to_dict(), also in the middle of a job
view.bind(AssemblyView.load_model(data), asm)
view.add_bench(bench_top, Vector2(1.8, 0.7))                        # parts are laid out here; without one they lie beside the engine
work.enter(view, toolbox, player_camera, "valve_cover")             # last two optional; emits `left` at the end
```

- `work.message`, `events`, `hover_changed`, `tool_changed`, `turning`, `inspecting`, `damage_found`, `left` are for the HUD. Nothing here draws a menu.
- `enter` confines the mouse and `leave` puts the old mouse mode back. Stop the player yourself (`player.enabled = false`).
- `asm.take_minutes()` returns the game minutes worked since the last call. Do not also charge the hours of the old repair button.
- A repair goes: `cured` or `renewed` event, `SimGame.fit_part(..., e.care, ...)`, then `asm.set_faults(car.signs.keys())`. The rules decide whether the
  part was a dud. If it was, `set_faults` puts the damage back and you find out by looking.
- `asm.come_undone(days)` lists faults your own bad work will turn into. `Shop.will_come_undone` asks for it when the car is sold, for example when a buyer has driven the car for some days.
- `asm.risks()` gives the reasons, for a buyer's inspection or a hint. `asm.ready()` says whether the engine can run.

### Events
`part_off {part}`, `part_on {part, grade}`, `secured {part, quality}`, `proved {faults, part}`, `cleared {faults, part}`, `cured {faults, parts, care, grade}`,
`renewed` (the same, nothing was wrong), `hardware {part, count, price}` (new bolts), `spill {fluid}`, `drained {fluid}`.

`key()` says what the ignition key does: `{how, why}` with `""` (it starts), `stop` (no oil: nobody would turn it), `click` (no battery, lead or starter) or `crank` (it turns over and
does not catch). Parts an engine can do without for a while are in `LUXURY`. `ready()` is stricter and decides whether the car may drive or be sold. `state.pan` is the drain pan,
`state.caught` what is in it, `can_fill(fluid)` and `fill(fluid)` put it back.

## Fasteners

State: `turn` 0 out to 1 seated, `tight` 0 to 1 of its torque, `rust`, `state` (`ok`, `seized`, `rounded`, `snapped`, `stripped`, `missing`), and when they matter
`over`, `dmg`, `oil`, `soak`, `heat`, `broke`, `fix`. Depth and visible rotation follow from `turn`, thread length and pitch.

**Undoing.** The tool winds up until something gives. All in multiples of the bolt's own torque:

| | |
|---|---|
| To start it moving | `0.9 x tight` + `2.8 x rust^1.5` |
| Oil soaked in (10 min) / hot (cools in 12 min) / impact wrench | takes 55% / 60% / 35% off the rust part |
| The bolt snaps at | `2.6 x (1 - 0.45 x rust)` |
| The head rounds at | hex 4.0, Torx 3.4, Allen 3.0, slotted 2.6, Phillips 1.9; less with rust and damage |
| Socket 1 mm too big / more | 0.8 / 0.2, so it slips. The first slip damages the corners, the second rounds them |
| Creak | from 78% of the breaking point. Stop, and nothing has happened |

The lowest one wins, and the tool's own limit counts too: the ratchet gives up at its maximum and says it wants a longer bar.
So patience works on rust: oil, wait, heat, then the bar.

**Out of trouble.** Rounded: pliers on small ones, or the extractor set. Snapped: the part comes off, the stud stays; the extractor drills it out. Stripped: the
extractor set cuts a new thread. Each costs time and a new bolt.

**Doing up.** 60 degrees from touching to full torque. Holds from 60%. Over 160% the thread strips, or snaps if it is rusty. A torque wrench clicks at 100%.

**Order.** Parts with `order` want their bolts in that order and in `stages` (half, then full). A wrong step costs quality. A head without an order in its data gets one
from the bolt positions: middle first.

**What bad work costs.** `quality` 0 to 1 per part. Bolts that do not hold, an uneven head, a squashed gasket used again or one left out each give a chance and a day for
`come_undone`. The fault is the part's `loose`, or the first one its gasket or itself cures, or the one for its system in `damage.json`.

**Old bolts.** Rust per bolt comes from the car's rust, the place (engine 0.42, exhaust 1.35, brakes 1.2, cabin 0.25) and the bolt's own luck. On the test engine a rough car
has 4.6 stubborn or broken fasteners on average, a tidy one none. On rough cars, 3% are missing and 3% rounded by whoever was there before you.

Every number is a constant at the top of `assembly.gd`. "Luck" is always `roll(key)`: a hash of the car's seed and a word, so loading a save changes nothing.

## The feel

| | |
|---|---|
| Manual | hold `use` and circle the mouse, or turn the wheel. Stuck bolts take 42% of your movement and the tool shakes near the limit |
| Assisted | hold `use`. Picks the right tool and socket if you own them, and moves on by itself |
| Repetition | 12 strokes for the first bolt of a part, 7 for the next. Assisted: six cover bolts in 3.7 s, eight head bolts in two stages in 9.3 s. The impact wrench does a row in one burst |
| One button | `SimpleHands` (`mech/simple_hands.gd`), run by `WorkMode` while `gameplay/wrench` is `simple`. Its signal `asked` goes to `Shop._hands_ask`: buy, jack, hoist, fill, done. The words are `Guide._plainly`. `Assembly.drive` turns a bolt without tool or torque |
| Modes | `Settings` `gameplay/wrench` (`simple`, `assisted`, `manual`), `gameplay/auto_socket`, `gameplay/reduced_motion` |

| Action | Does |
|---|---|
| `use` | turn a bolt, hold to pull a part, put a part back |
| `alt` + mouse / wheel | look around / closer |
| `tool_next`, `tool_prev`; with `sprint` | next tool; next socket |
| `rotate_part` | loosen or tighten; turns the part while you inspect |
| `next_job` | turns the view to what comes next: a loose part, one that goes back on, or the first thing in the way of what waits on the shelf |
| `inspect`, `interact`, `cancel` | look at the part in your hand; put it down; one step back |

One second in here is one game minute, for oil and heat.

**Room to work.** `view.room(fid, length, like)` casts rays round a bolt. The tool takes the shortest extension that lets the handle swing 70 degrees (2 mm to 320 mm), or
becomes a ring spanner where no socket fits over the head, and the handle starts in the middle of the free arc. On the Pico 26 of 244 fasteners end up with the spanner.
A bolt you cannot see can still be found by feel, but only on the part you are working on (`view.feel`), and a visible one always comes first.

**Sockets.** `tools.glb` has `socket_<mm>` for every size the engine and the car use; other sizes get a turned stand-in. The hexagon of the socket follows
`view.corner_of(fid)`: every bolt head is modeled with a corner on +X. An extension is built to length between socket and handle. `drive` in `tools.json` (mm, 9.5 if
left out) is the square of the handle: 12.7 gets a thicker end, or an adapter collar where the handle goes straight on the socket.

**Carrying.** A part in your hand is drawn nearer and smaller by the same factor, so it looks the same and never cuts into the engine. While you inspect it, it has its real size.

`test_pico.gd` prints every bolt that is hidden or tight, with what is in the way.
Rays only meet what is drawn up close: a mesh with a `visibility_range_begin` (the far body of the car, closed all round) is left out of the hit shapes.

On the Pico, with all doors open and the car on stands, these cannot be seen from any of 160 views around them, and are found by feel or not at all: the upper nuts of the two
rear shocks (under the trunk), the bolts of the front arms (`arm_fl_2` shows from a single angle), and `gearbox_5`. No screwdriver goes on `fan_1` and `fan_4` with the exhaust manifold in place.
Tight: `valve_cover_4`, `shock_rl_2`, `shock_rr_2`. The strut's top nut is worked from the bay, with the hood open.

## Cleaning

Two tools of kind `clean`. Hold `use` and rub; what counts is how far the tool moves on the metal. Assisted: the hand goes by itself.

- **Brush and degreaser** (`parts_brush`): takes `dirt` off a part, on the car, on the bench, or in the hand while you inspect it. Damage marks show up better on a clean part.
- **Gasket scraper** (`gasket_scraper`): a gasket that has been squashed comes off in pieces. `face` (0 to 1) of it stays on the metal, and you see it there.
  Any tool in your hand will do, `use` on the old gasket takes the scraper.

A gasket (id contains `gasket`, or `"gasket": true` in the data) remembers in `soil` what it was put on: what was left of the old one, plus dirt above 25% on the part
that clamps it. `soil` takes up to 55% off its quality, so it lowers `care`, and is a risk of up to 60% in `risks()`. `can_fit` warns above 15% left.

## Meters, and work that sets something right

Besides the five instruments there are four repairs without a part in a box, `Meters.SETTING`: `panel` (a crooked hood or fender), `align` (toe-in of the front
wheels), `weld` (plates over a rotten rail) and `pull` (a bent frame). They run the same way, but end by themselves, and say in `meters.result` what came of it and in `meters.care` how well: `right`, `fine` (nothing was
wrong) or `frame` (it cannot come right, the frame is bent). `Shop.set_right` turns that into money, hours and knowledge. What they share is in `meters/grip.gd`: a tool on a nut, metal
that follows the hand by the millimeter, rays that hit the metal you see, and the search for a place to look from. A step with `"drag": true` in `next()` is one
where the hand goes along while the button is held, `"sweep": true` one where the button stays down on the way to the next place.

- `weld` (`meters/weld.gd`): two holes, one after the other, each ground bright, covered with a plate, welded round and sealed. Every drop of the bead keeps its own heat: too
  fast leaves a gap, too slow burns a hole, and both lower `care`. The surfaces are in `meters/rail_patch.gd`: they lie on the real metal of the car's rail. The plates
  stay on the car, and in the save (`car.extra.plated`), and are drawn again by `VisibleSigns`.
- `pull` (`meters/pull.gd`): a clamp on the rail, a chain to a tower with a ram, a hand pump, a gauge that compares both rails. The rail springs back when the valve opens, unless
  the crease was hammered while the chain was tight. `perm` is the bend that stays, `pull` what the chain does right now, `shown()` what the gauge says.

```gdscript
var meters := Meters.new(); add_child(meters)
meters.hud.connect(main.hud_call)                       # checklist, tags, toast, crosshair
if meters.refusal("compression", car) == "":            # a sentence when it cannot be done now
    if await meters.run("compression", car, player.cam): # true: measured. The verdict is for SimGame.check_*
        ...
    await meters.done(player.cam)                       # glides back to the player's eyes; done(cam, point) also turns the player to face that point
```

`use` works the instrument, `interact` and `alt` do what the list at the side says, the mouse or right stick moves the hand, `cancel` or B puts it away.
With `gameplay/wrench` on `simple` it waits for one click a step and then does that step itself (`stepped`; what one click covers is `MeterJob.beat`). `always_assist`, for tests, does
not wait. Everything it changes on the car is put back.
A `MeterJob` answers `view()` with where the eye belongs. A new answer is walked to in one second, never cut; `via()` can name a point to swing round by, for example past the
front door to the rear wheel, or round the bumper and in between the ramps. With `reduced_motion` it jumps. Clocks take at most 0.1 s a frame, so down to 10 frames a second nothing slows down.

| Kind | Sound car | Fault |
|---|---|---|
| multimeter | 12.5 to 12.75 V at rest, 10.2 to 10.9 V cranking, 14.0 to 14.35 V running | battery, starter, alternator, fuse, loom each spoil their own point |
| compression | 155 to 180 psi, within 9 of each other | rings: low, and oil brings it back. Valve: one low, oil does nothing. Head gasket: two neighbors low |
| stethoscope | needle low everywhere | loud at the part that makes the noise; the rear wheel is spun by hand |
| scanner | the traces run from the moment the hoses are on, also while it cranks. At idle: mixture 14.5 to 14.9, vacuum 18.4 to 20.2 inHg, 86 to 92 degrees C | mixture, vacuum, spark and temperature faults, and the true mileage on the second page |
| ramps | rolled up while you crouch beside the front bumper, then you crawl under with a lamp: four places, ten points, all sound | leaks, holes, welds and play at the place where they are |

`Readings.of(car)` gives the same numbers every time for one car. A test holds every fault of every check against a sound car.

## Lifting

```gdscript
var lifting := Lifting.new(); add_child(lifting)
lifting.hud.connect(main.hud_call); lifting.garage = garage_node; lifting.tools = toolbox   # tools null: owns everything
await lifting.up(car, player.cam)          # true once it sits on four stands: asm.state.raised = "jack_stands"
await lifting.down(car, player.cam)
await lifting.engine_out(car, player.cam)  # onto the stand; engine_in brings it back
lifting.restore(car)                       # each time a car has been put in its bay (loaded game, new day)
Lifting.count_wheels(car)                  # before it drives; returns the corners without a wheel
```

- `use` is one stroke of the handle, `interact` slides a stand in or out, `alt` opens the valve, left and right choose the corner.
- `LiftState` treats the car as a stiff plate on four springs, a jack and posts, and finds its rest position. One corner up lifts its neighbors a little, as it does in life.
- Refused, with a reason: under it on a jack alone, a stand under a corner the jack does not hold, pulling a stand that carries, letting it down on a bare hub,
  jacking with the engine running, the hoist over a car on stands. Leaving halfway lets the jack down.
- Wheels hang on their springs; arms, driveshafts, struts, springs, shocks and the rear beam follow them (`hang_wheels(car, {fl, fr, rl, rr})`, meters below their place).
- What leads the rear wheels is read from the parts. `beam`: the twist beam of the Pico. `axle_rear`: the axle with both wheels sinks and leans, `arm_r*` are links and `panhard`
  a rod between body and axle. Neither of them: `arm_r*` are trailing arms, each swings about the line through its two bolts, and `driveshaft_r*` pivots in the differential.
  `axle_front` works like `axle_rear`. Springs and shocks have their origin at the foot: it goes with the arm or axle, the top stays. For a rod the origin is the end on the body.
  In front without `strut_f*`, spring and shock stand on the lower arm `arm_f*` the same way, and `propshaft_front` drops with `axle_front`.
  With `arm_f_upper_*` the knuckle hangs between two arms (`_two_arms`): each turns about its own bolts, the wheel leans in a few degrees, the ball joints are the lowest and the highest
  nut of `hub_f*`. How far it can hang ends where the arms bind (`droop`): the short upper arms of Hauler and Brute stop after 5 and 3 cm, and the wheel hangs no lower. `antiroll` and `antiroll_rear` bend: the clamps stay on the body, each end goes with the arm or axle on its side.
  A spring with one bolt 0.3 m or more ahead of the axle and one as far behind it is a leaf spring: the eyes stay, the middle goes with the axle. The back end of `propshaft`
  drops with a live axle too. Those two are bent by a shape key that is made the first time they are needed (`_bend`).
- The engine comes out when everything in `hoist.off` is off, plus the parts of the car that hold on to it (`Assembly.TIES`). With the engine on the stand, engine parts can all be
  reached, and parts of the car keep their own rules.
- On the stand, hold `inspect` with empty hands and move: the engine turns.
- `MechHoist` (`mech/hoist.gd`) takes the one mesh of `engine_hoist.glb` apart at its loose pieces: post, boom, ram, chain, hook. `raise(height, drop)` puts the hook at a height on so
  much chain, and the boom and the ram follow. If the pieces cannot be told apart any more, the hoist stays in one piece and the sling gets shorter instead.
- The sling holds a head at two opposite corners, or both heads of a V engine; there it is long enough to pass the carburetor (`_measure_sling`).
  A long engine comes out with its nose up, so the length is worked out for every tilt on the way: each chain at 45 degrees or steeper and 10 cm of air above the parts under the hook.
- The hoist rolls in from as far back as the wall or door behind it allows (`_free_behind`, collision layer 1). On its way to the stand it goes around the corners of the car
  when the car is in between (`_plan_way`, from `size` in the car's data: `Lifting.size_of(car)`, because `Car.size` is the Pico's for every car). It does not look for anything else in its way.
- The stand holds a longer gearbox further from its plate, worked out once for each car.

## Where the engine is, and which way it lies

`car.engine_turn` is how `mount_engine` is turned in the car: nothing for the Pico, a quarter turn for a lengthwise engine. The pulley side is +X in every engine file, the gearbox -X.

- Engine parts are written in the engine's axes, parts with `"of": "car"` in the car's. `AssemblyView.way_out(part)` gives the way a part comes off in the world, `axes(part)` the
  axes its numbers are in. Never turn a `slide` by the car alone.
- `spots.engine.z > 0`: the engine is in the tail. The hoist, the trolley of the analyser, the crouch by the ramps and every view change ends. A place more than 1.2 m from the
  engine, like the Nonna's battery, is looked at from its own end, and the eye walks round the car to get there. If the battery is at the other end, the black clip moves to the
  cylinder head for the starter and the alternator.
- The camera of work mode looks from another side when bodywork is in between.

| In the car's file | Meaning |
|---|---|
| `engine_lid` | the hinge over the engine, `"hood"` if left out. The hood folds to 100 degrees for the hoist, any other lid to at least 88 |
| `engine_out: "back"` | the body is above the engine: a jack goes under the oil pan, the engine rolls out 0.9 m backwards, and only then does the hoist lift it. Needs the floor jack too. Instruments look in from behind, not from above |
| `engine_ties: [ids]` | parts of the body that must be off first, on top of `Assembly.TIES` |

A lengthwise engine under the hood reaches in under the bulkhead with its gearbox. Then it hangs nose up, 24 to 32 degrees, and the hoist rolls forward while it lifts. How far
(`Lifting._draw_of`) and how high (`_high_of`, the oil pan over the edge the hood lies on) is measured on the car. The path was checked by moving the real shapes of engine and gearbox
through the real bodies of `hauler`, `quarry`, `sedan`, `sprint` and `magpie`: nothing touches but `body_engine_mounts`, a bracket on the bulkhead above the gearbox. In the game
`test_pico.gd` checks the same for every car: no point of gearbox, oil pan or pulley may go through a panel (`_through_the_front`). A loose node `gearbox_tail` in the car's model is hung on `gearbox_cover` (or `gearbox`) by `AssemblyView.bind`, so it comes off with it.

## Engines with two banks

One bank: plain names (`valve_cover`). Two banks: the same names with `_l` and `_r`; a second set of something may also be the plain name plus `_l` (`ignition_leads`, `ignition_leads_l`).
`asm.both("valve_cover")` gives all parts that answer to a name. Everything that looks for a part of the engine by name goes through it: `Meters.refusal` wants all of them on,
`MeterJob.place` takes the first you can see, the compression tester pulls the leads of both. The number of cylinders comes from `Readings.cylinders()`.
What sits more than 10 cm off the middle of such an engine is looked at from its own side of the car. If the middle of a part is covered, `MeterJob.place` tries other spots of it.

`Readings.UNDER` names for each place underneath what it may sit on; the first of these the car has is taken (`part_arm_fl`, or `part_axle_front` with a live axle in front).
On the ramps everything of a place has to be in the picture, because your hand ends at its edge. Where it is not, you lie up to 0.9 m further back (`_find`); where that is not enough either
(Goshawk, Kanzler and Nonna in front) the head turns to what you have not seen yet (`view`). The hand of the automatic mode has the same limits, so a test cannot reach what a player cannot.

## Adding an engine

1. `mech/data/engines/<id>.json` in the contract's format, and `assets/engines/<id>.glb` with `part_<id>` and `bolt_<fastener id>`.
2. Bolt origin at the seat under the head, local +Z (Blender) out of the hole. A part without a node of its own for its clip, clamp, plug or filter turns itself.
3. Run `bash native/tools/gd.sh --headless -s res://tests/run.gd -- test_engine_data`. It checks every file in the folder: ids, `blocked_by`, `holds`, cycles, tools and sockets
   that exist, a full strip and rebuild, a node for everything, and which faults nothing cures.
4. Look at it.

Fields beyond the contract, all optional:

| Field | Meaning |
|---|---|
| `rides_on` | comes off together with that part and can also be worked on there: plugs on the head |
| `order`, `stages` | tightening order and steps, `[0.5, 1.0]` if left out |
| `oily` | its bolts hardly rust |
| `wet` | `"oil"` or `"coolant"`: spills unless drained or a pan is under it |
| `crush` | squashed once it has been tight, so it needs a new one. On by itself for ids with `gasket` or `seal` |
| `optional` | the car runs without it |
| `loose` | the fault it turns into when badly fitted |
| `where: "wheel"`, `"cabin"`, `"boot"` | besides `bay`, `under`, `stand` |
| top level `cure_any` | faults for which one new part is enough. Otherwise every part that lists the fault has to be new |
| top level `hoist.off` | parts that must be off before the engine can come out |
| fastener `name` | what the hover text calls it |

## Engine sizes, for whoever builds the bay

By the engine shop. Meters, in the car's axes (Godot: +X right, +Y up, -Z forward), measured from `mount_engine`: the middle of the crankshaft, halfway along the block.
In every engine file +X is the crank pulley side. An engine that lies lengthwise is turned by the car's `mount_engine`; the numbers below are already turned.
Leave 40 mm of air round these boxes, 70 mm in front of a fan and 30 mm above the air cleaner.
All of them are measured from the finished parts.

| | Left to right | Up, down | Pulley side, bell housing starts at | Gearbox ends at | The exhaust pipe starts at |
|---|---|---|---|---|---|
| `i4`, across | gearbox -0.52 (left), pulley +0.26 (right) | +0.42, -0.15 | front and rear: 0.25 each | in the first column | (0, 0.09, -0.12), pointing down |
| `v8`, lengthwise, pulley to the front | 0.35 to each side, over the valve covers and plug leads | +0.49 (air cleaner), -0.21 (sump, z -0.25 to 0) | z -0.44 (fan), z +0.25 | z +0.86 | (-0.26, -0.01, -0.01) and (0.26, -0.01, 0.01), pointing down |
| `i6`, lengthwise, pulley to the front | -0.24 to +0.31 | +0.46 (air cleaner; oil cap 0.43), -0.21 (sump, z -0.29 to 0) | z -0.46 (fan), z +0.29 | z +0.90 | (-0.16, 0.03, 0.10), pointing down, on the left |
| `i2`, lengthwise, pulley to the REAR | -0.24 (air cleaner) to +0.22 (alternator) | +0.43 (air cleaner), -0.14 (sump, z -0.09 to +0.12) | z +0.18, z -0.10 | z -0.69 | (0.13, 0.05, 0), pointing down, on the right |

Axes, mounts and the way to the wheels. The crankshaft and the gearbox's main shaft lie on one line in all of them: x 0, y 0.

| | Rubber mounts (middle of the rubber) | Gearbox mount | Gearbox outside | Gear lever, clutch | To the wheels |
|---|---|---|---|---|---|
| `v8` | (0.19, -0.01, 0) and (-0.19, -0.01, 0); they stand on a flat plate at y -0.028, stud M10 down to y -0.054 | (0, -0.12, 0.70), plate at y -0.124, stud M12 down to y -0.15 | bell 0.21 to each side, +0.18, -0.17, to z 0.38; case and tail 0.10 to each side, +0.10, -0.16 | lever on the tail at (0, 0.10, 0.68); cable sleeve ends at (-0.233, 0.156, 0.348), pointing back and up | propeller shaft flange at (0, 0, 0.86), 0.088 across |
| `i6` | (0.20, -0.03, -0.03) and (-0.20, -0.03, -0.03), plate at y -0.05 | (0, -0.12, 0.74), plate at y -0.124 | as the V8's, 0.04 further back | lever at (0, 0.10, 0.72); cable sleeve ends at (-0.233, 0.156, 0.388), pointing back and up | propeller shaft flange at (0, 0, 0.90), 0.088 across |
| `i2` | (0.17, -0.03, 0.02) and (-0.17, -0.03, 0.02) | nose at (0, -0.11, -0.62) | inside the box above | cable sleeve ends at (0.08, 0.13, -0.30), coming from the front | driveshaft flanges at (0.10, -0.03, -0.38) and (-0.10, -0.03, -0.38), looking outward, 0.09 across |

What the car connects to. A size is the outside of the hose, or of the stub where it says so.

| | `v8` | `i6` | `i2` |
|---|---|---|---|
| top radiator hose | (0, 0.34, -0.29), forward, 38 mm | (0.105, 0.34, -0.37), forward, 34 mm | (-0.13, 0.28, -0.10), left, stub 32 mm |
| bottom radiator hose | (-0.11, 0.07, -0.33), left and a little down, 42 mm | (-0.12, 0.05, -0.35), left, 38 mm | (-0.15, 0.05, 0.14), left, stub 36 mm |
| heater, hot | (0.10, 0.33, -0.18), back, stub 16 mm | (0.09, 0.30, 0.29), right, stub 16 mm | none |
| heater, return | (0.14, 0.14, -0.31), right, stub 16 mm | (0.13, 0.12, -0.22), back, stub 16 mm | none |
| vacuum, brake servo | (-0.022, 0.28, 0.092), back, stub 10 mm | (0.16, 0.38, 0.22), back, stub 10 mm | none |
| fuel | (0.166, -0.014, -0.094), back, stub 8 mm | (0.12, 0.32, 0.28), back, stub 8 mm; return beside it at (0.10, 0.32, 0.28) | (-0.13, 0.10, -0.114), forward, end of a hose that takes an 8 mm pipe |
| throttle cable | (-0.08, 0.332, -0.066), pulls back | (0.22, 0.36, -0.20), pulls back | (-0.15, 0.30, 0.05) |
| starter cable | (0.19, -0.08, 0.135), stud faces forward | (0.19, -0.08, 0.175), stud faces forward | (-0.16, 0.08, 0.02), studs face back, on the left |
| coil, both terminals | (0.095, 0.32, 0.106) and (0.095, 0.32, 0.152), facing right | (0.136, 0.16, 0.210) and (0.136, 0.16, 0.242), facing up | (0.124, 0.225, -0.124) and (0.124, 0.225, -0.156), facing up |

**`v8`**: starter low on the right, oil filter low on the left. The fan is 0.41 across, its middle 0.16 above the crank.
**`v8` in the Cuneo** (engine in front of the rear axle): the same engine without the fan (the belt side then ends at z -0.41), with its own covers and air cleaner, and a gearbox with the final drive in it. Driveshaft flanges at (0.13, -0.04, 0.47) and (-0.13, -0.04, 0.47), looking outward, 0.10 across; the gearbox ends at z +0.78. The rest is as above.
**`i6`**: exhaust on the left, intake and fuel on the right. The fan is 0.38 across, its middle 0.155 above the crank; the top hose passes over it on the right. The air cleaner belongs to the engine and stands in front of the intake: x 0.13 to 0.31, y 0.28 to 0.46, z -0.44 to -0.26. Starter low on the right.
**`i2`**: water-cooled, gearbox and final drive in front of the engine. The radiator, its two hoses and the electric fan belong to the car. Carburetor, starter and water pump on the left, exhaust, alternator, oil filter and coil on the right. The dipstick stands at (-0.09, 0.32, -0.08) and needs a free way straight up.

## Adding a system (brakes, suspension, ...)

The same format in `mech/data/systems/<id>.json`. Load it alone, or `Assembly.merge` it with the engine when parts block each other. `sys` decides the rust. Use `where` for how you get there:
`under` needs `asm.raise("jack_stands")` or `"lift"`, `wheel` needs the car off its wheels. Faults that nothing cures yet are printed as a warning by the data test.

## Sounds

`Sfx.play(id, at, db)`, if the autoload exists. Ids are the ones in `art/audio/foley_tools.py`: `ratchet_fwd`, `ratchet_back`, `tool_impact`, `tool_screwdriver`, `tool_pliers`,
`torque_click`, `breaker_creak`, `bolt_crack`, `bolt_spin`, `bolt_seat`, `bolt_round`, `bolt_snap`, `bolt_drop_tray`, `clip`, `plug_pull`, `hose_pull`, `part_off`, `part_seat`,
`part_down` (`_medium` over 3 kg, `_heavy` over 15), `oil_drain`, `tool_pick`, `tool_put`, `spray_start`, `spray_stop`, `weld_start`, `jack_pump`, `lift_start`, `hoist_stop`, `ui_refuse`, `ui_notify`.
Which tool makes which sound: `sounds` in `tools.json`. The torch borrows `weld_start` and the extractor `tool_impact`; they have none of their own yet.

## Missing

- `test_every_car` in `test_pico.gd` and `test_meters.gd` takes every car in `vehicles/data/` through hoist and instruments; a car whose engine has no model yet borrows the four-cylinder.
  A rear engine that goes straight up was only tried by moving the Pico's engine (`lay_engine` in `tests/mech/base.gd`); the Nonna's comes out backwards. Handbrake cables and brake
  hoses are bodywork and do not follow a sinking wheel.
- No hands on the tools and no arms on the jack.
- The two-post lift is a price and a word (`raise("lift")`), nothing moves.
- Dirt goes down evenly over a part, not where the brush has been.
- Mending (welding a crack, turning a disc, new rings on an old piston) does not exist. Parts are cleaned or replaced.
- Wheel bolts have an order, but nothing makes a wheel fall off on the road.
