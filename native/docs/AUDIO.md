# Audio

**Nobody has listened to any of this yet.** Every sound was judged by measurement and by looking at waveforms and spectrograms. That proves timing, level, pitch range,
seams and that faults differ. It does not prove that a sound is pleasant or convincing. The first person with headphones should start with the list at the end.

Everything is original and synthesized. No recordings were used and nothing was downloaded.

## Files
| Where | What |
|---|---|
| `audio/sfx.gd` | the autoload `Sfx`: one shots, loops, footsteps, places, music, volumes |
| `audio/engine_voice.gd` | `EngineVoice`, a node for a car |
| `audio/garage_sounds.gd` | what the garage sounds like when hands use it |
| `audio/ears.gd` | what stands between you and a sound: shutters, car doors, hoods |
| `audio/rain_sounds.gd` | the rain for where you are: how loud each bed has to be |
| `audio/murmur.gd`, `audio/voices.json` | people murmuring while their words are on screen, and everybody's voice |
| `audio/sound_bank.gd`, `audio/audio_buses.gd` | shared: the table and its variations; the mixer |
| `audio/sounds.json`, `audio/engines.json` | written by the builder, do not edit by hand |
| `assets/audio/` | the sounds. WAV, and Ogg Vorbis for beds and music |
| `art/audio/` | the sources: `synth.py` (models), `foley_tools.py`, `foley_shop.py`, `ambience.py`, `weather.py`, `people.py`, `voice.py` (the murmur; writes `voices.json`), `music.py`, `engine.py`, `build.py`, `check.py`, `listen.py` |
| `tests/audio/` | `test_audio.gd`, `test_walls.gd`, `test_garage.gd`, `test_cabin.gd`, `test_rain.gd`, `test_murmur.gd`, `garage_in_game.gd` (the real game: title, load, new career), and `record_engine.gd`, `record_walls.gd` and `record_rain.gd`, which record through Godot's mixer for `listen.py` and `walls.py` |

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
Sfx.space("garage")                                # echo only: outside, garage, hall, office, car
Sfx.building(garage, room); Sfx.sit_in(car)        # the garage and the driver's seat say this themselves. null when you get out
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
v.lid = func(): return hood.at      # how far the hood is open, 0..1. Without it the engine sounds as if it were open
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

## Walls, doors and hoods
Nothing is traced. `ears.gd` knows the garage, the car you sit in and where the camera is, and looks eight times a second how far things are open.
Each barrier takes something from everything and more from what lies above 600 Hz: garage 8 and 18 dB, car 5 and 16 dB, hood 2.5 and 9.5 dB. Half open
lets half the power through. Open takes nothing, and the sound is then the same as before there were walls. A change glides in about 0.4 s.

- The mixer has two buses in front of Engines, Tools, Voices, Ambience and Music: `Tools street` and `Tools hall`, for sounds outside and inside the garage.
  `play()` and `loop()` pick one by position. A sound without a position goes past them, and so does anything within 1.3 m of the driver's head
  or marked `cabin` in the table (turn signals, wipers, side windows: the far door of a wide car is more than 1.3 m away).
- Up to four running engines have a pair of buses each: `Hood n` for the bay, the top, the belts and the starter, `Engine n` for the rest. The sump, the exhaust and
  the wheels are not under the hood. From underneath the car and with the stethoscope the hood does not count.
- Your own engine is not muffled by your own doors. The body carries it into the cabin, and on a test drive you have to hear the faults.
- `garage_day` was made with the door up. With the shutters down it is muffled like the street, and the room of `garage_night` comes in underneath (`room` in its recipe).
- Garage: one shutter all the way up counts as open. Car: the doors, the hatch and the soft top count. Glovebox, trunk and hood do not.

## What the driver operates
| Id | What it is | Length |
|---|---|---|
| `signal_on`, `signal_off` | the relay behind the dash, off is lower and softer | 0.05 to 0.06 s |
| `wiper_sweep` | one stroke in one direction: the lip flips over, then the glide. Start it at every turn-around, with pitch 1.35 on fast. Number four squeaks a little | 0.60 s |
| `window_wind` | loop, cranked by hand at one turn a second. Ends with `window_stop` | 4 s |
| `window_motor` | loop for electric windows. Begins with `window_motor_start`, ends with `window_motor_stop` | 4 s |

`Sfx.stop(handle, fade, false)` ends a window without the sound of the glass arriving, for a hand that lets go halfway.

## Rain
`Sfx.weather(node)` once, and `rain_sounds.gd` reads `rain` and `wet` (0 to 1) from that node by itself. Nothing else has to be called. If the node is gone, the rain fades out.

| What | Where | Id |
|---|---|---|
| the ground | outside, all around. In the shop with a gate open: from that gate, with three open mostly from the nearest. Gate shut: through the wall | `rain_ground` |
| the roof | over your head in the shop, single taps up to `rain` 0.4, one drumming from 0.75, both layers in between. From the street 9 dB softer and gone after some steps | `rain_roof_light`, `rain_roof` |
| your car | around your head in the driver's seat, not if the car stands in the shop, 14 dB softer with the soft top open | `rain_car` |
| the edge | single drops along all three gates, about 4 a second right after the rain, none below `wet` 0.5 | `rain_drip` |
| tires | on top of `road_loop`, grows twice as fast with speed as the tire itself | `tire_wet` |

Rain ten times as hard is 15 dB louder. The files keep one even level from end to end, within 1 dB in half-second windows (3 dB for the taps). While somebody talks, the rain steps back 5 dB.

## People
`person.say(seconds, line)` moves the mouth and calls `Sfx.speak(person, seconds, line)`. The murmur is worked out on another thread at that moment: no words and no language, but the melody of the line.
Syllables of 90 to 220 ms, a pause at every comma and full stop if there is time for it, falling at the end, rising before a question mark. Angry (`body.mood_now`) is higher, quicker, rougher and chopped.

- One person at a time: whoever starts takes the word, the one before fades in 0.06 s. The second of a couple listens.
- `voices.json` gives everybody pitch, size of the throat, tempo, roughness, breath and brightness. Pitch and size come from the sex, years, height and build in `art/people/cast.py`, the rest is drawn from the id.
  Run `python art/audio/voice.py` after somebody new joins the cast. Rico's voice is set by hand.
- `Sfx.chant(auctioneer, on)` every frame while the bidding is open. It is silent while anybody speaks and stops at the hammer.
- `murmur.gd` is `voice.py` sample for sample, so that what is measured is what is played. Change both or neither; `test_murmur.gd` compares them.

## Things in the garage
`garage_sounds.gd` is a child of the garage. It hears `thing_used` and then looks at the real thing, so it never plays a door that has not shut yet.

| Thing | What you hear |
|---|---|
| Shutter | the button, then a loop for as long as the slats move. Turned round: it halts and starts again. Stopped on the way: `shutter_halt`. At the ends: floor or top. The same from the road as from inside |
| Radio | two songs in turn, at the bench, on the Music bus |
| Compressor | fills its tank in 28 s and cuts out. Old fittings leak, so it runs again for about 13 s every one to three minutes while it is on. Primer and spray gun draw from the tank |
| Tap | spindle, a stream into the sink, the drain and three drops |
| Fridge | seal and jars, a thud when it is really shut. It hums for one and a half to three minutes, then rests. An open door makes it start sooner |
| Office door | latch and hinge, the hinge on the way back, wood on frame and the latch when it is shut |
| Light switch | a click at the switch next to you. The bad tube ticks each time it catches, together with its light |

A loop out of earshot is stopped and comes back when you do. `title_look()` in `garage.gd` is called when a career ends, is loaded or begins: everything stops then,
and radio, compressor and tap are switched off. The sink is ceramic in the model, so the water falls into ceramic.

## Building
`python native/art/audio/build.py` makes everything, `--new` only what is missing, or name ids and groups. `--check` measures the files. It needs numpy and scipy, and Blender for its Ogg encoder.
WAV files are imported uncompressed on purpose: Godot's default (QOA) overshoots on bright clicks and clipped a dropped bolt.

**Real recordings.** Put `.wav` files into `art/audio/recordings/<id>/` and build that id. They are trimmed, leveled and faded like the rest and replace the synthesized version.
Every file needs its line in `ASSET_LICENSES.md` first.

## What was measured
| | Result |
|---|---|
| Files | 190 ids and 182 engine loops, 790 files, 69 MB. All inside the length and brightness range written next to each recipe. **I chose those ranges from knowledge of the real sounds, not from reference recordings, and widened a few after the first try** |
| Level | loudest peak -1.3 dBFS. Files are leveled to -20 dB (K-weighted), `db` in the table sets the mix |
| Loops | largest step across a loop point is 0.95 of the ordinary steps in that file (over 1 would be a click). Ogg beds and songs, decoded by Godot across the loop point: at most 2.2 times the usual step, and that one is a note that starts there. The encoder spoiled the last samples at first (8 times, a tick), so `build.py` now encodes past the end and cuts the surplus packets off |
| Idle, i4, heard 1.6 m from the wing | -32 dB before the 5 dB makeup on Master. Full throttle on the spot: -21 dB |
| Script cost | 0.08 to 0.09 ms a frame for one engine with changing revs in a debug build, up to 0.7 ms while other programs used the whole processor. Only the script: the mixing itself runs on the audio thread and was not measured. Nor was the real game |
| Rain, in the shop (K-weighted, like the idle above) | `rain` 0.4: -42 dB, 0.8: -36 dB, 1.0: -35 dB; the shop's air alone is -47 dB. An idling engine 1.6 m from the wing goes from -34 to -32 dB at `rain` 0.8, so the noises of faults keep nearly all of their distance. In the driver's seat outside -38 dB, on the road -38 dB (`record_rain.gd`) |
| Murmur | -40 dB at 1.45 m, the distance of a negotiation. A ratchet at arm's length: -37 dB. All 70 voices within 4 dB of each other, highest peak below 0.87. 5 to 6.5 syllables a second, against 4 to 5 for a reading voice with the same four sentences; statements end 3 to 9 semitones below the middle of the line, questions 3 to 7 above (the reading voice: 3 to 4 below, up to 3.5 above). Muffled on purpose: 1 to 2.5 kHz lies 15 to 23 dB under the whole, against 8 to 10 dB. The reading voice was the one built into Windows, used to measure only. About 0.04 ms a frame on a quiet computer; a line of 2.6 s takes about 0.1 s on its own thread, so the voice starts that much after the mouth |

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

Walls, recorded in the real garage with a real car (`record_walls.gd`, `walls.py`). The change when it shuts, in dB:

| What shuts | What you hear | below 300 Hz | 300 to 1000 | 1000 to 3000 | overall |
|---|---|---|---|---|---|
| shutter | compressor on the road, from the hall | -8.2 | -14.5 | -24.3 | -9.1 |
| shutter, half | the same | -2.4 | -2.6 | -3.0 | -2.5 |
| shutter | a car's engine on the road, from the hall | -8.1 | -12.9 | -25.4 | -9.2 |
| shutter | the day's air, from the hall | -3.3 | -7.8 | -23.3 | -4.5 |
| shutter | compressor in the hall, from the road | -8.1 | -14.5 | -23.1 | -9.1 |
| car doors | compressor in the hall, from the seat | -5.1 | -10.7 | -19.6 | -6.0 |
| car doors | the town, from the seat | -5.3 | -9.0 | -20.1 | -6.2 |
| hood | idle, 1.6 m from the wing | -0.4 | -3.2 | -5.4 | -1.5 |
| hood | idle, from the seat | +0.1 | -2.1 | -4.4 | -0.4 |

With everything open, 16 recordings were compared with the version without walls: 0.2 dB apart at most, apart from single hits counted over windows of different length
(0.5 dB; the hits themselves are equal) and bands so quiet that only rounding is left. Sounds on your own side of the wall, flat sounds, music, the horn and the gear stick do not change.
The script takes 0.012 ms a frame on average, and 0.007 ms more for each look at an engine. What the 18 extra buses cost the mixer was less than the measurement scatters
(the whole program used 3 to 8 % of one core, with and without them).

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
8. **The murmur**: rhythm and melody are right in numbers. Whether it sounds like a person or like a toy, no number says.
9. **Rain on the roof**: may hiss more than it drums.
10. **The mix as a whole**: levels between groups were set by numbers. Nobody has heard an engine, a radio and a ratchet together.

## Still missing
- Recordings. See "Real recordings" above. Candidates that a web search lists as CC0 on OpenGameArt: "68 Workshop Sounds" (bart), "Mechanical Sounds" (BMacZero), "100 CC0 metal and wood SFX" and
  "100 CC0 SFX #2" (rubberduck). The site refused automated reading, so **their license pages and sizes are not checked**. The owner of the project has to say yes before anything is downloaded.
- Words. People murmur, they never say anything.
- The office wall, the houses in the town and the closed doors of cars you do not sit in block nothing.
