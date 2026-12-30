# Vehicle kit

How to build a car with the scripts in `art/vehicles/`. The Fazzari Pico is the example: every file named `pico_*` is what a car needs of its own, everything else is shared.
Axes, name prefixes and UV2 rules are in `NATIVE_REDEVELOPMENT.md`. Meters; Blender axes: x right, y forward, z up; the origin is on the ground in the middle of the car.
The Vehicle Artist owns the shared files. If one does not fit your car, write to them and do not change it yourself.

## The six files of a car
Copy the Pico's, rename them to `<id>_*.py`, change the imports, then work from top to bottom. Draw the right side only; the left is mirrored.

| File | Must define |
|---|---|
| `<id>_numbers.py` | Wheels: `YF YR` axles, `TRACK_F TRACK_R` half track, `WR` tire radius, `WZ` hub height, `TIRE_W`, `RIM_R`, `ARCH_R ARCH_Z ARCH_N` wheel opening, `RA RA_R` inner housings. Openings: `YD YE` door gap front and rear, `PILLAR`, `HZ0` hatch lower edge, `LAMPS`. Driver: `DX`, `EYE`, `WHEEL_AT`, `WHEEL_AXIS`. Hinges: `HINGE_HOOD`, `HINGE_HATCH`. `FIT` and `PLACE`, see below. No Blender imports here. |
| `<id>_shape.py` | The surfaces `S(y,z)` side, `smooth_side` (without wheel flares), `WIDE(y)`, `H(x,y)` hood, `WS(x,z)` windshield, `FRONT(x,z)`, `REAR(x,z)`, `zs(y)` shoulder line, and `body(P)`, which joins them (negative inside). The charts `SIDE HOOD ROOFC HATCH TAIL SCREEN` with `RHO Q YA YB`. The outlines `door_loop door_window quarter_window hatch_loop hatch_window hood_outline screen_loop`, and `rail A0 A_DIR RAIL_ROOF XS HOOD_BACK ws_pt _shift` for roof rail, pillar and windshield. |
| `<id>_skin.py` | `skins()` returns `hood fender door side_r side_l flap roof hatch nose tail`, cut out of the charts with `panel()`. |
| `<id>_trim.py` | `lamps_front()`, `lamps_rear()` (same keys as the Pico), `grille()`, `badge()`, `badges()`, `vent()`; the bumper sections `BUMPER_F BUMPER_R`, moldings `RUB`, `WIPERS`, `PLATES`. Optional: `LOOK`, extra or changed materials. |
| `<id>_dash.py` | `dash()`, `stack()`, `cluster()`, `glovebox()`, `needle()`, `vent()` and the places `CL CLM RADIO`. |
| `<id>_data.py` | `CAR` (name, engine, years, colors, mass, drive, how far things open), `PARTS` (changes to the parts list; `None` drops a part), `finish()` for last additions. |

- **`FIT`** says where this car has its nose, axles, bulkhead, floor edge, roof and so on. Shared pieces are drawn at the Pico's size and moved or stretched between those lines (`fit.py`). Keep all keys. Lines that cross stop the build with a message.
- **`PLACE`** gives one object its own place if the fitted one is bad: `{'part_battery': (.343, .906, .612)}`. Bolts, hoses and cables that touch it follow. An engine that sits lengthwise usually needs this for battery, radiator and heater core.
- **`<id>_stages.py`** is optional. Its `STAGES` replaces or adds a stage, its `POSE` says how an unusual lid opens in the pictures. Pictures in `textures/<id>/` win over the shared ones.

## Shared files
`build.py` runs the stages skin, trim, chassis, inner, bay, cabin, finish. Their pieces are in `common_trim.py` (bumpers, glass, seals, mirrors, handles), `common_wheels.py` (tires, rims, brakes, hubs), `common_fwd.py` or another chassis, `common_inner.py` (door shuts, inner frames, floor, bulkhead, trunk), `common_bay.py`, `common_cabin.py` and `common_finish.py` (fasteners, `mount_`, `col_`). `kit.py`, `common_shape.py` and `common_skin.py` hold the mesh tools, `materials.py` the looks. `atlas.py`, `bake.py` and `make_masks.py` make UV2, shade and rust masks; `make_data.py` writes the data file.

## Which chassis
`LAYOUT` in the numbers file picks `common_<LAYOUT>.py` (the pieces) and `parts_<LAYOUT>.py` (their entries in the data file). Without it the car gets `fwd`: engine across, front-wheel drive.
- **`rwd`**, engine lengthwise in front, rear-wheel drive: `RWD = dict(rear='arms', brake='drum')`. `rear` is `arms` (trailing arms, separate differential) or `axle` (live axle on links with a Panhard rod). `brake` is `drum` or `disc`. `engine=(x, y, z)` moves the engine, `kind` is the engine: `i4`, `v8` or `i6`. The last two stand on feet of the front crossmember, `cross=y` moves it. Bulkhead to radiator needs about 1.05 m.
- **`TUNNEL = dict(h=((y, height), ...), w=(half width at the top, at the bottom))`** makes room for gearbox and shaft, in the places of the Pico. The test car used `h=((-.66, .150), (.10, .155), (.50, .215), (.80, .250)), w=(.115, .155)`. Gear lever, handbrake and floor mats of the shared cabin stand on it by themselves. The exhaust runs through it at `common_rwd.XP = -.087` and its silencer reaches .128 from the middle. With a half width under about .135 at the bottom it comes through the carpet: set `XP` closer to the middle, as `magpie_stages.py` does, and check the distance to the shaft.
- **`WELL = (x, y)`** is the middle of the spare wheel well, in your car. On `rwd` the tank sits ahead of it and the silencer to its left.
- **A layout of your own** starts with `from common_fwd import *` and has to define `chassis(s, opt, build)`, `bolts(s, screw, un)`, `bay_parts(s)` (hoses and brackets), `cables()`, `shock_ends()`, `TIE`, `STEER`, `LOW` and `BRAKE_R`. `common_rwd.py` shows each of them.

- **`FUEL = (y, z)`** is the middle of the filler flap. The pipe finds its own way to the tank. If the flap is not in `body_side_r`, `FLAP_AT = (object name, y, z)` tells the masks where rust starts round it.

**Written by other artists:** an engine in the back (`common_rear.py`) and a ladder frame (`common_frame.py`). **Not covered yet:** a folding roof.

**Head lamps that hide, optional:** two nodes `hinge_lamp_l` and `hinge_lamp_r` with the lid, its housing and `light_head_l`/`_r` under them, and in the data file `"lamps_up": {"nodes": ["hinge_lamp_l", "hinge_lamp_r"], "axis": [1, 0, 0], "degrees": 48}`. The game turns them when the head lamps go on: a plus sign lifts the front edge of a lid that is hinged at its rear edge, a minus sign the rear edge of one that is hinged in front. Close the well under the lid.

**A roof of cloth, optional:** one parent for the raised roof and one for the folded one, and in the data file `"soft_top": {"up": ["top_up"], "down": ["top_down"]}`. The first name in each list is the roof; more names under "up" are only shown together with it, such as raised door glasses. The game starts with the roof up.

**An engine without some of its parts, optional:** `"engine_without": ["cooling_fan"]` in the data file. The game takes these parts and their bolts out, and nothing waits for them.

## Rear doors and a trunk lid
`sedan` has both. Copy from its files.
- **Rear doors:** `DOORS = 4` and `YR2`, the rear edge of the rear door, in the numbers file. `YE` is then the gap in the middle of the B post. The shape file needs `door_loop_r()` and `door_window_r()`, the skin file one more piece `door_r`. Inner frame, card, bolster beside the rear seat, winder, belts and post come from `common_doors.py`, which runs the code of the front door with the numbers of the rear one.
- **Trunk lid with a fixed rear window:** `LID = 'trunk'`. `HINGE_HATCH` is then the hinge line of the lid. The shape file needs `DECK(x, y)`, the charts `LIDC` (lid) and `BACK` (rear window with its frame), `lid_loop()`, `LID_FRONT(x)`, `back_ab(P)`, `back_window()` and `c_seam()`, the welded seam down the rear pillar. The skin file returns `trunk` and `back` in place of `hatch`. Shelf, trunk walls, gutter and the two swing arms come from `common_trunk.py`. In the data file the lid is `trunk` and its hide list `trunk_shut`.
- **Lamps and dashboard, optional:** `common_lamps.py` has `front()` for lamps in a band across the nose and `rear()` for a lamp cluster cut into cells. `common_dash.py` has all dashboard pieces and `Board`, a dashboard made from an outline, with a strip and a center console turned to the driver.
- **Switches in the numbers file:** `RIM = 'cast'` gives cast wheels, `CAP_BADGE = True` puts `badge()` on the caps of pressed ones, `COWL_CORNERS = (y, z)` lays molded pieces over the lower corners of the windshield; the pair is the front upper corner of the body side in `SIDE`. `RIM_SLOTS` is the number of slots in a cast wheel, `BUMPER_MAT = 'chrome'` gives chrome bumpers. `SLAM = x` is where the slam panel steps back behind the lamps; set it if the lamps begin further in than on the Pico, or body color shows through their glass.
- **Taller than the Pico:** `HEIGHTS = dict(belt, pillar_0, pillar_1, pillar_bend, hatch_corner, hatch_foot)` says at which heights the panels are cut, see `common_skin.py`. `Board(LIFT=.03).raised()` lifts the whole dashboard.
- **Wagon:** `LOAD = True`, and `load_area()` and `back_in()` in the dash file: cover, floor and side lining behind the back seat. `more()` in the trim file may return a `roof_rack`. Copy from `wagon`.
- **Pictures of your own:** `saloon_textures.py` draws gauges, plate, label, notes, cloth and tire for sedan, wagon and kanzler into `textures/<id>/`. A picture in there wins over the shared one of the same name.
- **Footwell:** `kick(m)` closes the side of the front footwell between carpet and door flange. `pillars()` and `moldings()` bring it along; call it yourself if you replace them.
- **Corners of a gap:** where a gap edge meets a welded seam (`BUTT`), `panel()` slides the corner along the seam, so both pieces meet by themselves. Give both the same close points beside the corner, about 2.5, 9 and 18 mm away; far apart they leave a hairline. Rows along such a seam: `layers_for(o, k, ds, skip=(3, 0))` leaves out the first points, so that the rows do not lie over the gap.
- **Edges that turn down:** put the last grid lines (`vs`) of hood and trunk lid 10 to 25 mm apart up to the edge. With a wide gap the skin is cut flat there, and the inner frame pokes through as a thin dark line.

## Commands, from `native/`
One Blender at a time on this PC. Without `CAR` you build the Pico.

- **Look:** `CAR=x CAR_SHOTS=<folder> bash tools/bl.sh --factory-startup --python art/vehicles/build.py -- --pose 60,0,80 --shots q_front:clay,right:zebra,bay:mat`. `--pose` is hood, doors, hatch in degrees. Views: `front rear left right top under q_front q_rear q_low eye bay nose tailc sidec`. Modes: `clay zebra wire mat cyc`. `--only skin` builds the body alone; use it until the shape is right.
- **Ship:** `CAR=x bash art/vehicles/ship.sh 2.2 bake --blend` builds, makes atlas, shade and masks, writes the data file, thins the mesh, makes the far version and copies all of it to `assets/vehicles/` and `vehicles/data/`. The number is how hard it thins. `ship.sh 2.2 rest` repeats only what comes after Blender. A car with more doors needs about 3 instead of 2.2. The far version loosens by itself until it fits; `FAR_LOOSE` sets where it starts.

## Names the game looks for
- Opens: `hinge_hood`, one of `hinge_hatch hinge_trunk hinge_tailgate hinge_engine`, `hinge_door_l r rl rr`, `hinge_glovebox`, `hinge_fuel`.
- Each wheel `_fl _fr _rl _rr`: `knuckle_` (steered) or `carrier_`, and under it `part_wheel_ part_hub_ part_disc_` or `part_drum_`, `bolt_wheel_`.
- `mount_engine`, `mount_driver_eye`, `mount_exhaust_tip`, `mount_plate_f`, `mount_jack_ mount_stand_ mount_lift_` for each corner.
- **Engine lengthwise:** turn `mount_engine` a quarter turn, `xf(place, (0, 0, 1), (0, 1, 0))`. The crank pulley then points to the front, the gearbox to the back, the exhaust side of the i4 to the left. The game takes place and rotation from this node.
- Lamps: `light_head_ light_tail_ light_brake_ light_indicator_ light_reverse_` with the side. Name bulb and lens materials with `bulb` and `lens`.
- Dash lamps: `light_warn_oil battery temp brake high_beam indicator`, one mesh each, with `lamp_red`, `lamp_blue` or `lamp_green` in surface 0. The game switches them.
- Driver: `part_steering_wheel`, `needle_speed temp fuel rpm`, `pedal_throttle brake clutch`, `gear_lever`, `handbrake`, `ignition_key`.
- Every part in the data file is `part_<id>`, every fastener `bolt_<id>`. Painted metal is `paint_body`, plates are `plate`. A fixed rear window is `glass_rear` with `seal_rear_glass`.

## One name for one thing: the part ids
The same part has the same id on every chassis. If you need a new one, ask the Vehicle Artist first and add it here. `_fl _fr _rl _rr` is the corner.
- **Corner:** `wheel_ hub_ disc_ caliper_ pads_ drum_ shoes_ spring_` (coil or leaf) `shock_ driveshaft_` (to the wheel, front or rear). `strut_` only for a real strut. `arm_` is the lower front arm, or whatever leads a rear wheel (trailing arm or link). `arm_f_upper_fl fr` is the upper front arm.
- **Steering:** `rack`, or `steering_box center_link idler_arm`; `tie_rod_fl fr`; `antiroll antiroll_rear`.
- **Frame:** `subframe` (front crossmember), `subframe_rear`, `crossmember` (under the gearbox), `rail_l rail_r` (what rots).
- **Driveline:** `propshaft propshaft_front transfer_case`; `differential` if it is bolted to the body; `axle_rear axle_front` for a live axle with its differential inside; `beam` for a twist beam; `panhard`.
- **Exhaust and fuel:** `exhaust_front exhaust_mid exhaust_rear tank`.
- **Engine bay:** `radiator fan fan_shroud hose_top hose_bottom coolant_tank battery battery_clamp battery_lead_neg battery_lead_pos fuse_box loom`.
- **Cabin:** `seat_l seat_r heater_core seal_windshield`.

## Budgets
| | Limit | Pico | Sedan | Wagon | Kanzler |
|---|---|---|---|---|---|
| Triangles with hood and hatch shut | 120,000 | 118,091 in 454 surfaces | 118,489 in 541 | 117,811 in 539 | 118,043 in 543 |
| Triangles, everything visible | 200,000 | 136,559 in 541 surfaces | 136,241 in 633 | 134,451 in 628 | 136,993 in 636 |
| Far version, from 14 m | 6,000, at most 3 surfaces | 5,716 in 2 | 5,991 in 2 | 5,911 in 2 | 5,836 in 2 |
| Textures | masks and shade 2048, cabin 2048, trim 1024 | 14 pictures, `.glb` 12 MB | the same, 14 MB | the same, 14 MB | the same, 14 MB |

## Before you call it done
1. `ship.sh` ends with 0 validator errors. The only OVER may be the count for everything visible, which it measures against 120,000. Pixels used twice in UV2 stay near 1,000.
2. `bash tools/gd_copy.sh <mirror> --import`, then `python tools/check_import.py <mirror>` says "0 wrong".
3. A test like `tests/mech/test_pico.gd` for your data file passes.
4. Pictures from the game: `bash tools/gd_copy.sh <mirror> -s res://tests/play/pictures.gd -- <folder> car open bay`. Look with everything shut, with everything open, with only the hood open, from below, from the driver's seat, and with rust. Look back from the driver's seat and out of the rear seat as well.
5. `python leak.py $TEMP/<car>_cache/<car>_full.glb` finds places in the cabin where a cover is missing. The back of the outer skin is not drawn, so there one looks out through the body. A few rays at the waist line of the doors are hairlines, dozens at `body_side`, `body_back` or `body_roof` are a hole.

## The four mistakes that cost the most time
1. **Believing a picture after a failed import.** Godot goes on showing the old car. One piece without triangles is enough to make it refuse the whole file. Run check 2 before you look.
2. **Paint that shares texels.** Curved panels can unfold onto themselves, so rust shows up in two places. Sheets that lie flat against a panel turn black in the shade. Look at the masks and `<id>_ao.png` after each change to painted metal, and always ship with `bake`, because the atlas moves.
3. **Pictures without small copies.** They glitter black and white in the sun. New ones get them by default now, and `ship.sh` ends with `tools/compress_textures.py`, which repairs older ones.
4. **Editing files while a build runs.** Blender and bash read them as they go, and you get half old and half new. Work in a copy of the folder.
