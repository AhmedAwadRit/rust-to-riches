# Audio

**Nobody has listened to any of this yet.** Every sound was judged by measurement and by looking at waveforms and spectrograms. That proves timing, level, pitch range,
seams and that faults differ. It does not prove that a sound is pleasant or convincing. The first person with headphones should start with the list at the end.

Everything is original and synthesized. No recordings were used and nothing was downloaded.

## Files
| Where | What |
|---|---|
| `audio/sfx.gd` | the autoload `Sfx`: one shots, loops, footsteps, places, music, volumes |
| `audio/engine_voice.gd` | `EngineVoice`, a node for a car |
| `audio/sound_bank.gd`, `audio/audio_buses.gd` | shared: the table and its variations; the mixer |
| `audio/sounds.json`, `audio/engines.json` | written by the builder, do not edit by hand |
| `assets/audio/` | the sounds. WAV, and Ogg Vorbis for beds and music |
| `art/audio/` | the sources: `synth.py` (models), `foley_tools.py`, `foley_shop.py`, `ambience.py`, `music.py`, `engine.py`, `build.py`, `check.py`, `listen.py` |
| `tests/audio/` | `test_audio.gd`, and `record_engine.gd`, which records engines through Godot's mixer |

`project.godot` needs `Sfx="*res://audio/sfx.gd"` under `[autoload]`, after `Settings`.

## Sfx
```gdscript
Sfx.play("bolt_crack", bolt.global_position)       # returns its length in seconds, 0 if nothing plays. Optional: volume_db, pitch
Sfx.play("ui_select")                              # no position: flat
var h := Sfx.loop("grinder_free", tool.global_position)   # plays grinder_start by itself
Sfx.follow(h, tool)                                # or move(h, at)
Sfx.swap(h, "grinder_loop")                        # it bites: same handle
Sfx.tune(h, -3.0, 0.95)                            # level in dB, pitch
Sfx.stop(h)                                        # plays grinder_stop by itself
Sfx.footstep("wood", 0.6)                          # 0.3 crouch, 0.6 walk, 1 run, or the words
Sfx.ambience("garage_night")                       # crossfades. Gulls, cars and horns come by themselves. "" is silence
Sfx.space("garage")                                # echo: outside, garage, hall, office, car (muffles the world)
Sfx.music("title_theme")                           # the shop radio is loop("radio_1", radio.global_position)
Sfx.set_bus_volume("Tools", 0.8)
```
Volumes and "mute when unfocused" are read from `Settings` and follow its `changed` signal. World sounds stop when the tree is paused, flat ones go on.
A click that belongs to an angle should use `ratchet_click` (one tooth) instead of `tool_ratchet` (a whole stroke).

## EngineVoice
```gdscript
var v := EngineVoice.new(); v.layout = "i4"; v.set_faults_from(car.faults + symptoms); car_body.add_child(v)
v.start()            # returns the seconds until it fires, then emits `caught`. start(false) cranks and gives up. click() is a dead battery
v.rpm = 3200; v.load = 0.8          # rpm 0 means idle
v.wheel_speed = 15.0; v.brake = 0.5 # tires, bearing, brakes
v.rev(); v.shift(); v.bump(0.8); v.stall(); v.turn_off()
v.listen_to("bottom")               # stethoscope: exhaust, bay, top, bottom, belt, under. "" for normal
v.exhaust_condition = 0.4; v.places["exhaust"] = Vector3(0.5, 0.3, 2.1)   # set places before it enters the tree
```
**How it works.** Each loop is a whole number of four-stroke cycles at one speed, with every event at its crank angle. All loops play in Godot's `AudioStreamSynchronized` with
their mix rate set so that pitch 1.0 is 1000 rpm. One pitch value moves all of them, neighboring speeds crossfade in phase and a fault stays on its cylinder.
No samples are made in script, so nothing can starve. Exhaust: one pressure pulse per cylinder through its own runner, a pipe with reflections, a muffler and a tail. The V8 has two
pipes that each fire unevenly, which is where the burble comes from.

`faults` takes the simulation's fault ids. Some faults make a noise only sometimes (water pump: squeal, alternator: slow cranking, manifold: blowing, exhaust: clonk, tires: hum). If the list
also has symptom ids, such a noise plays only when its symptom is listed. **Pass both**: the car's faults and its active symptoms.

| Fault | What you hear | When |
|---|---|---|
| bigEnd | heavy, low knock from the sump, a light echo half a cycle later | 13 degrees after cylinder one fires. Worst near 2300 rpm and under load |
| heatShield | thin tin buzzing, no rhythm of its own | only near 1000 and 2750 rpm. Rev it and it is gone: that is how you tell it from a rod |
| tappets | small bright ticks, 2 to 5 to the cycle | when valves close |
| manifold | one gasp of gas per cycle, no metal in it, louder under load and cold | when cylinder one's exhaust valve opens |
| belt | squeal, worst just after starting and while the revs rise | not tied to the cycle |
| waterPump | grumble that turns with the pulley, squeals only with the symptom | 2.5 times a cycle |
| plugs | misses that come and go, pops, uneven revs | cylinder two mostly |
| burntValve | the same cylinder always weak, with a puff | once a cycle, regular |
| vacuumLeak | hiss, revs that hunt up and down, better under load | idle |
| exhaust | loud, tearing, every cylinder | from the middle of the car |
| battery, alternator, starter | cranks at 85 rpm instead of 220 and for longer. The starter also grinds | |
| synchro, clutchCable | crunch on `shift()` | |
| bearing / tires | growl that turns with the wheel / a smoother, higher howl | follows `wheel_speed` |
| discs | shudder once or twice a wheel turn | braking |
| bushes / shocks | double steel clonk / squeak and two more bounces | `bump()` |

Not audible on purpose: head gasket, rings, valve seals, fueling and air filter. In the prototype you see those, you do not hear them.

## Building
`python native/art/audio/build.py` makes everything, `--new` only what is missing, or name ids and groups. `--check` measures the files. It needs numpy and scipy, and Blender for its Ogg encoder.
WAV files are imported uncompressed on purpose: Godot's default (QOA) overshoots on bright clicks and clipped a dropped bolt.

**Real recordings.** Put `.wav` files into `art/audio/recordings/<id>/` and build that id. They are trimmed, leveled and faded like the rest and replace the synthesized version.
Every file needs its line in `ASSET_LICENSES.md` first.

## What was measured
| | Result |
|---|---|
| Files | 164 ids and 182 engine loops, 720 files, 64 MB. All inside the length and brightness range written next to each recipe. **I chose those ranges from knowledge of the real sounds, not from reference recordings, and widened a few after the first try** |
| Level | loudest peak -1.3 dBFS. Files are leveled to -20 dB (K-weighted), `db` in the table sets the mix |
| Loops | largest step across a loop point is 0.95 of the ordinary steps in that file (over 1 would be a click). Ogg beds and songs, decoded by Godot across the loop point: at most 2.2 times the usual step, and that one is a note that starts there. The encoder spoiled the last samples at first (8 times, a tick), so `build.py` now encodes past the end and cuts the surplus packets off |
| Idle, i4, heard 1.6 m from the wing | -32 dB before the 5 dB makeup on Master. Full throttle on the spot: -21 dB |
| Script cost | 0.08 to 0.09 ms a frame for one engine with changing revs in a debug build, up to 0.7 ms while other programs used the whole processor. Only the script: the mixing itself runs on the audio thread and was not measured. Nor was the real game |

Faults, recorded through Godot's mixer and compared with the healthy i4 at idle. The limits were written down before the first recording.

| Fault | Change | Limit |
|---|---|---|
| bigEnd | once-a-cycle beat in 250 to 900 Hz +0.31, level there +6.4 dB | 0.10, 1.5 dB |
| heatShield | 0.9 to 2.5 kHz +8.8 dB, 2.5 to 6 kHz +5.3 dB | 2 dB, 3 dB |
| tappets | 2.5 to 6 kHz +6.2 dB, three beats a cycle +0.21 | 3 dB, 0.05 |
| manifold | above 6 kHz +15 dB, one beat a cycle +0.26 | 4 dB, 0.15 |
| belt | a line near 2.4 kHz 16 dB clearer | 6 dB |
| waterPump | 0.9 to 2.5 kHz +6.4 dB, beat at 2.5 a cycle +0.36 | 1 dB, 0.08 |
| plugs | cycles differ from one another by 0.16 more | 0.01 |
| burntValve | once-a-cycle dip +0.18 | 0.08 |
| vacuumLeak | above 6 kHz +9 dB | 5 dB |
| exhaust | +4.6 dB overall, 0.9 to 2.5 kHz +5.7 dB | 2 dB, 3 dB |

The hardest to tell apart by these numbers: a burnt valve from a healthy engine, and a heat shield from a belt or a holed exhaust. `listen_to(place)` is there for that.
No hole of more than 4 ms was found in any of the 29 recordings, or in nine more starts, while an engine cranked or ran.

Driving faults, starts and the other three layouts were recorded and looked at, but have no numeric limits. On a busy machine the recordings
come out short (once a quarter of the real time), so judge timing only from a quiet one.

## Trust these least
1. **Voices**: `crowd`, `crowd_react`, `cough`. Synthetic mumbling. May sound like robots. First to replace with recordings.
2. **Creaks and squeals**: the hinges in `door_open` and `hood_open`, `hose_pull`, `belt_squeal`, `brake_squeal`. Can come out as buzzing or as electronic.
3. **Paper and cloth**: `cash`, `paper`, `pen`, `ui_page`, `hand_cleaner`. Shaped noise, little more.
4. **Six-cylinder at high revs**: one tone still dominates.
5. **`horn`**: right notes, may be too clean.
6. **Doors, hood, heavy parts**: timing is right, weight is a guess.
7. **`gull` and the radio's lead guitar**: right pitch and shape, possibly toy-like.
8. **The mix as a whole**: levels between groups were set by numbers. Nobody has heard an engine, a radio and a ratchet together.

## Still missing
- Recordings. See "Real recordings" above. Candidates that a web search lists as CC0 on OpenGameArt: "68 Workshop Sounds" (bart), "Mechanical Sounds" (BMacZero), "100 CC0 metal and wood SFX" and
  "100 CC0 SFX #2" (rubberduck). The site refused automated reading, so **their license pages and sizes are not checked**. The owner of the project has to say yes before anything is downloaded.
- Speech or mumbling for characters. A sound for wipers, windows, turn signal.
- Walls do not block sound yet. `Sfx.space()` only changes the echo.
