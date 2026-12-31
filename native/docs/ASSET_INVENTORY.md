# Asset inventory

Written by `python tools/inventory.py` from what is in `assets/`. Everything was made for this game; what came from outside is in [ASSET_LICENSES.md](ASSET_LICENSES.md).

| Folder | Files | Size | Made in | How |
|---|---:|---:|---|---|
| `assets/audio` | 801 | 69.1 MB | `art/audio` | calculated in Python: every sound is a formula, no recordings |
| `assets/engines` | 133 | 102.4 MB | `art/engines` | modeled in Blender by script |
| `assets/garage` | 104 | 41.4 MB | `art/garage` | modeled in Blender by script |
| `assets/materials` | 138 | 45.5 MB | `art/garage, shaders/` | textures made in Python, materials for Godot |
| `assets/people` | 216 | 200.4 MB | `art/people` | modeled in Blender by script |
| `assets/props` | 15 | 2.0 MB | `art/garage` | modeled in Blender by script |
| `assets/town` | 56 | 213.6 MB | `art/town` | modeled in Blender by script |
| `assets/ui` | 172 | 1.7 MB | `art/ui` | drawn as SVG; fonts from Google Fonts, see ASSET_LICENSES |
| `assets/vehicles` | 251 | 222.2 MB | `art/vehicles` | modeled in Blender by script |

## Models

| Model | Triangles | Surfaces | Named parts | Size |
|---|---:|---:|---:|---:|
| `engines/i2.glb` | 157,996 | 441 | 199 | 16.4 MB |
| `engines/i4.glb` | 159,769 | 676 | 246 | 16.4 MB |
| `engines/i6.glb` | 158,754 | 628 | 280 | 14.9 MB |
| `engines/tools.glb` | 126,574 | 182 | 56 | 10.6 MB |
| `engines/v8.glb` | 174,213 | 682 | 298 | 14.7 MB |
| `engines/v8_cuneo.glb` | 25,268 | 35 | 8 | 1.8 MB |
| `garage/props/batten.glb` | 2,324 | 7 | 4 | 0.2 MB |
| `garage/props/bench_clutter.glb` | 8,196 | 13 | 2 | 0.5 MB |
| `garage/props/bench_grinder.glb` | 2,588 | 10 | 4 | 0.2 MB |
| `garage/props/bench_lamp.glb` | 1,844 | 3 | 3 | 0.1 MB |
| `garage/props/bicycle.glb` | 5,178 | 7 | 3 | 0.3 MB |
| `garage/props/bin.glb` | 4,824 | 8 | 3 | 0.3 MB |
| `garage/props/binder_shelf.glb` | 1,192 | 5 | 2 | 0.1 MB |
| `garage/props/boxes_pile.glb` | 1,782 | 5 | 3 | 0.1 MB |
| `garage/props/broom.glb` | 1,268 | 2 | 2 | 0.1 MB |
| `garage/props/bucket.glb` | 2,186 | 5 | 3 | 0.1 MB |
| `garage/props/buoy.glb` | 870 | 2 | 2 | 0.0 MB |
| `garage/props/clock.glb` | 1,082 | 4 | 4 | 0.1 MB |
| `garage/props/coat_rack.glb` | 5,948 | 4 | 2 | 0.3 MB |
| `garage/props/coffee_corner.glb` | 4,948 | 9 | 3 | 0.3 MB |
| `garage/props/compressor.glb` | 7,868 | 8 | 3 | 0.5 MB |
| `garage/props/computer.glb` | 1,768 | 6 | 4 | 0.1 MB |
| `garage/props/crab_pot.glb` | 1,048 | 3 | 2 | 0.1 MB |
| `garage/props/creeper.glb` | 4,324 | 6 | 3 | 0.3 MB |
| `garage/props/customer_chair.glb` | 1,404 | 4 | 3 | 0.1 MB |
| `garage/props/desk.glb` | 1,292 | 12 | 6 | 0.1 MB |
| `garage/props/desk_clutter.glb` | 1,450 | 7 | 2 | 0.1 MB |
| `garage/props/dinghy.glb` | 23,470 | 14 | 7 | 1.0 MB |
| `garage/props/door_mat.glb` | 1,088 | 1 | 2 | 0.0 MB |
| `garage/props/drain_pan.glb` | 1,106 | 3 | 3 | 0.1 MB |
| `garage/props/engine_hoist.glb` | 4,468 | 10 | 5 | 0.3 MB |
| `garage/props/engine_stand.glb` | 5,156 | 7 | 5 | 0.3 MB |
| `garage/props/engine_tarp.glb` | 14,248 | 7 | 4 | 0.6 MB |
| `garage/props/extension_reel.glb` | 10,108 | 3 | 2 | 0.6 MB |
| `garage/props/filing_cabinet.glb` | 1,484 | 20 | 8 | 0.1 MB |
| `garage/props/fire_extinguisher.glb` | 1,778 | 5 | 2 | 0.1 MB |
| `garage/props/first_aid.glb` | 294 | 4 | 2 | 0.0 MB |
| `garage/props/fish_crate.glb` | 2,124 | 1 | 2 | 0.1 MB |
| `garage/props/floor_jack.glb` | 4,816 | 11 | 4 | 0.3 MB |
| `garage/props/fridge.glb` | 4,000 | 13 | 4 | 0.2 MB |
| `garage/props/hose_reel.glb` | 9,670 | 5 | 2 | 0.6 MB |
| `garage/props/inspection_lamp.glb` | 1,268 | 3 | 3 | 0.1 MB |
| `garage/props/jack_stand.glb` | 1,546 | 5 | 3 | 0.1 MB |
| `garage/props/key_board.glb` | 1,390 | 5 | 3 | 0.1 MB |
| `garage/props/ladder.glb` | 488 | 1 | 2 | 0.0 MB |
| `garage/props/ledger.glb` | 324 | 5 | 3 | 0.0 MB |
| `garage/props/life_ring.glb` | 2,208 | 2 | 2 | 0.1 MB |
| `garage/props/net_pile.glb` | 5,756 | 5 | 3 | 0.2 MB |
| `garage/props/notebook.glb` | 432 | 6 | 3 | 0.0 MB |
| `garage/props/notice_board.glb` | 788 | 4 | 2 | 0.1 MB |
| `garage/props/oil_drum.glb` | 3,036 | 7 | 3 | 0.2 MB |
| `garage/props/outboard.glb` | 2,226 | 8 | 3 | 0.1 MB |
| `garage/props/paint_tins.glb` | 3,504 | 4 | 2 | 0.2 MB |
| `garage/props/pallet.glb` | 1,988 | 3 | 3 | 0.2 MB |
| `garage/props/panel_door.glb` | 1,212 | 3 | 2 | 0.1 MB |
| `garage/props/panel_fender.glb` | 2,632 | 1 | 2 | 0.1 MB |
| `garage/props/panel_hood.glb` | 1,200 | 2 | 2 | 0.0 MB |
| `garage/props/parts_cart.glb` | 6,752 | 14 | 10 | 0.4 MB |
| `garage/props/pegboard.glb` | 18,100 | 11 | 2 | 1.2 MB |
| `garage/props/phone.glb` | 2,054 | 3 | 3 | 0.1 MB |
| `garage/props/poster_boat.glb` | 144 | 2 | 2 | 0.0 MB |
| `garage/props/poster_engine.glb` | 144 | 2 | 2 | 0.0 MB |
| `garage/props/poster_jack.glb` | 144 | 2 | 2 | 0.0 MB |
| `garage/props/poster_oil.glb` | 144 | 2 | 2 | 0.0 MB |
| `garage/props/radio.glb` | 2,110 | 6 | 3 | 0.1 MB |
| `garage/props/rim.glb` | 2,416 | 1 | 2 | 0.1 MB |
| `garage/props/rope_coil.glb` | 4,066 | 1 | 2 | 0.2 MB |
| `garage/props/rope_hung.glb` | 2,248 | 2 | 2 | 0.1 MB |
| `garage/props/sail_roll.glb` | 3,768 | 2 | 2 | 0.2 MB |
| `garage/props/shelf_load_a.glb` | 22,616 | 11 | 2 | 1.4 MB |
| `garage/props/shelf_load_b.glb` | 13,992 | 12 | 2 | 0.9 MB |
| `garage/props/shelf_unit.glb` | 3,800 | 4 | 3 | 0.3 MB |
| `garage/props/sign_exit.glb` | 108 | 1 | 2 | 0.0 MB |
| `garage/props/sign_smoke.glb` | 108 | 1 | 2 | 0.0 MB |
| `garage/props/sign_tenant.glb` | 206 | 3 | 2 | 0.0 MB |
| `garage/props/sink.glb` | 4,640 | 7 | 3 | 0.3 MB |
| `garage/props/stool.glb` | 1,384 | 5 | 3 | 0.1 MB |
| `garage/props/swivel_chair.glb` | 4,400 | 9 | 4 | 0.3 MB |
| `garage/props/timber.glb` | 448 | 2 | 2 | 0.0 MB |
| `garage/props/tire.glb` | 9,592 | 1 | 2 | 0.7 MB |
| `garage/props/tool_chest.glb` | 27,958 | 61 | 12 | 1.8 MB |
| `garage/props/tub.glb` | 2,460 | 3 | 3 | 0.1 MB |
| `garage/props/wall_calendar.glb` | 166 | 3 | 3 | 0.0 MB |
| `garage/props/welder.glb` | 24,940 | 5 | 4 | 0.9 MB |
| `garage/props/workbench.glb` | 8,204 | 19 | 9 | 0.6 MB |
| `garage/shell/brick.glb` | 3,494 | 21 | 20 | 0.2 MB |
| `garage/shell/cladding.glb` | 57,629 | 5 | 5 | 2.4 MB |
| `garage/shell/coast.glb` | 18,276 | 7 | 4 | 1.1 MB |
| `garage/shell/door_personnel.glb` | 3,028 | 12 | 5 | 0.2 MB |
| `garage/shell/floor.glb` | 23,010 | 35 | 31 | 0.2 MB |
| `garage/shell/frame.glb` | 25,968 | 13 | 10 | 1.9 MB |
| `garage/shell/front.glb` | 18,336 | 12 | 8 | 1.2 MB |
| `garage/shell/ground.glb` | 52,872 | 13 | 10 | 3.1 MB |
| `garage/shell/light_switch.glb` | 352 | 5 | 4 | 0.0 MB |
| `garage/shell/office.glb` | 7,458 | 19 | 11 | 0.5 MB |
| `garage/shell/roof.glb` | 65,880 | 7 | 5 | 2.5 MB |
| `garage/shell/services.glb` | 20,632 | 15 | 4 | 1.3 MB |
| `garage/shell/shutter.glb` | 25,312 | 54 | 47 | 1.5 MB |
| `garage/shell/shutter_control.glb` | 1,284 | 5 | 3 | 0.1 MB |
| `garage/shell/wall_lamp.glb` | 1,716 | 2 | 3 | 0.1 MB |
| `garage/shell/window_high.glb` | 3,934 | 6 | 3 | 0.3 MB |
| `garage/shell/window_high_broken.glb` | 4,306 | 7 | 3 | 0.3 MB |
| `garage/shell/window_office.glb` | 2,080 | 6 | 3 | 0.2 MB |
| `people/hands.glb` | 29,330 | 4 | 77 | 1.5 MB |
| `props/moped.glb` | 28,178 | 11 | 3 | 1.7 MB |
| `town/coast.glb` | 81,674 | 48 | 53 | 3.3 MB |
| `town/far.glb` | 128,355 | 14 | 14 | 5.3 MB |
| `town/front.glb` | 164,502 | 43 | 49 | 6.5 MB |
| `town/ground.glb` | 135,664 | 198 | 200 | 5.5 MB |
| `town/houses.glb` | 399,398 | 30 | 40 | 21.3 MB |
| `town/lots.glb` | 331,431 | 127 | 133 | 12.4 MB |
| `town/plants.glb` | 10,402 | 36 | 36 | 2.2 MB |
| `town/rail.glb` | 231,354 | 67 | 77 | 14.9 MB |
| `town/roads.glb` | 32,270 | 42 | 42 | 2.9 MB |
| `town/shops.glb` | 443,056 | 84 | 101 | 24.5 MB |
| `town/street.glb` | 83,040 | 150 | 155 | 3.9 MB |
| `town/works.glb` | 184,980 | 27 | 30 | 11.3 MB |
| `vehicles/brute.glb` | 136,562 | 682 | 422 | 13.6 MB |
| `vehicles/brute_far.glb` | 5,929 | 2 | 1 | 0.3 MB |
| `vehicles/cuneo.glb` | 135,059 | 634 | 381 | 11.8 MB |
| `vehicles/cuneo_far.glb` | 5,824 | 2 | 1 | 0.2 MB |
| `vehicles/goshawk.glb` | 135,945 | 575 | 390 | 12.9 MB |
| `vehicles/goshawk_far.glb` | 5,980 | 2 | 1 | 0.3 MB |
| `vehicles/hauler.glb` | 132,665 | 639 | 402 | 12.2 MB |
| `vehicles/hauler_far.glb` | 5,981 | 2 | 1 | 0.3 MB |
| `vehicles/kanzler.glb` | 138,077 | 664 | 415 | 14.1 MB |
| `vehicles/kanzler_far.glb` | 5,836 | 2 | 1 | 0.3 MB |
| `vehicles/loaf.glb` | 136,909 | 580 | 356 | 13.0 MB |
| `vehicles/loaf_far.glb` | 5,862 | 2 | 1 | 0.3 MB |
| `vehicles/magpie.glb` | 136,672 | 629 | 379 | 12.7 MB |
| `vehicles/magpie_far.glb` | 5,121 | 2 | 1 | 0.2 MB |
| `vehicles/nonna.glb` | 143,245 | 585 | 376 | 11.4 MB |
| `vehicles/nonna_far.glb` | 5,900 | 2 | 1 | 0.3 MB |
| `vehicles/pico.glb` | 136,861 | 562 | 353 | 12.1 MB |
| `vehicles/pico_far.glb` | 5,716 | 2 | 1 | 0.2 MB |
| `vehicles/quarry.glb` | 128,641 | 693 | 425 | 12.9 MB |
| `vehicles/quarry_far.glb` | 5,935 | 2 | 1 | 0.3 MB |
| `vehicles/sedan.glb` | 137,288 | 661 | 410 | 14.1 MB |
| `vehicles/sedan_far.glb` | 5,991 | 2 | 1 | 0.3 MB |
| `vehicles/sprint.glb` | 136,099 | 603 | 381 | 12.8 MB |
| `vehicles/sprint_far.glb` | 5,950 | 2 | 1 | 0.3 MB |
| `vehicles/wagon.glb` | 135,297 | 651 | 402 | 13.7 MB |
| `vehicles/wagon_far.glb` | 5,911 | 2 | 1 | 0.3 MB |

143 models. Triangles count every placed copy.
