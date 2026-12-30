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
- `asm.come_undone(days)` lists faults your own bad work has turned into. **The game has to ask for it**, for example when a buyer has driven the car for some days.
- `asm.risks()` gives the reasons, for a buyer's inspection or a hint. `asm.ready()` says whether the engine can run.

### Events
`part_off {part}`, `part_on {part, grade}`, `secured {part, quality}`, `proved {faults, part}`, `cleared {faults, part}`, `cured {faults, parts, care, grade}`,
`renewed` (the same, nothing was wrong), `hardware {part, count, price}` (new bolts), `spill {fluid}`, `drained {fluid}`.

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
| Modes | `Settings` `gameplay/wrench` (`manual`, `assisted`), `gameplay/auto_socket`, `gameplay/reduced_motion` |

| Action | Does |
|---|---|
| `use` | turn a bolt, hold to pull a part, put a part back |
| `alt` + mouse / wheel | look around / closer |
| `tool_next`, `tool_prev`; with `sprint` | next tool; next socket |
| `rotate_part` | loosen or tighten; turns the part while you inspect |
| `inspect`, `interact`, `cancel` | look at the part in your hand; put it down; one step back |

One second in here is one game minute, for oil and heat.

## Adding an engine

1. `mech/data/engines/<id>.json` in the contract's format, and `assets/engines/<id>.glb` with `part_<id>` and `bolt_<fastener id>`.
2. Bolt origin at the seat under the head, local +Z (Blender) out of the hole. A part without a node of its own for its clip, clamp, plug or filter turns itself.
3. Run `bash native/tools/gd.sh --headless -s res://tests/run.gd -- mech/test_engine_data`. It checks every file in the folder: ids, `blocked_by`, `holds`, cycles, tools and sockets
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

## Adding a system (brakes, suspension, ...)

The same format in `mech/data/systems/<id>.json`. Load it alone, or `Assembly.merge` it with the engine when parts block each other. `sys` decides the rust. Use `where` for how you get there:
`under` needs `asm.raise("stands")` or `"lift"`, `wheel` needs the car off its wheels. Faults that nothing cures yet are printed as a warning by the data test.

## Sounds

`Sfx.play(id, at, db)`, if the autoload exists. Ids are the ones in `art/audio/foley_tools.py`: `ratchet_fwd`, `ratchet_back`, `tool_impact`, `tool_screwdriver`, `tool_pliers`,
`torque_click`, `breaker_creak`, `bolt_crack`, `bolt_spin`, `bolt_seat`, `bolt_round`, `bolt_snap`, `bolt_drop_tray`, `clip`, `plug_pull`, `hose_pull`, `part_off`, `part_seat`,
`part_down` (`_medium` over 3 kg, `_heavy` over 15), `oil_drain`, `tool_pick`, `tool_put`, `spray_start`, `spray_stop`, `weld_start`, `jack_pump`, `lift_start`, `hoist_stop`, `ui_refuse`, `ui_notify`.
Which tool makes which sound: `sounds` in `tools.json`. The torch borrows `weld_start` and the extractor `tool_impact`; they have none of their own yet.

## Missing

- No engine has gone through the 3D layer except the test fixture. `i4.json`, `i4.glb` and `tools.glb` did not exist when this was written.
- Jack, stands, lift, hoist and engine stand are rules and prices only: `raise`, `can_hoist`, `hoist`. Nothing moves on screen, and the engine cannot be turned on a stand.
- Meters (multimeter, compression tester, stethoscope, analyser) can be bought but have no hands-on use here.
- No hands on the tools.
- Cleaning and repairing a part: `asm.clean()` exists, no control uses it. Parts are replaced, not mended.
- No systems data, so faults outside the engine have nothing that cures them yet.
- Wheel bolts have an order, but nothing makes a wheel fall off.
