# Progress

Milestones follow section 15 of `BRIEF.md`. A wave is only closed when it was seen working in the running game.

| Wave | What | State |
|---|---|---|
| 0 | The browser game kept safe, tools checked | closed. Tag `web-prototype`, browser game untouched in the root |
| 1 | Research, art direction, structure | closed |
| 2 | Native project, player, picture | closed |
| 3 | Interface, title, settings | closed |
| 4 | Benchmark garage and first car | closed |
| 5 | Repair by hand, from the hood to the start of the engine | closed. Tested on all 13 cars (`tests/play/workshop.gd`, `tests/run.gd -- mech`) |
| 6 | Everything the browser game could do | closed but for the list in [FEATURE_PARITY.md](FEATURE_PARITY.md) section 1 |
| 7 | All cars, engines | closed. 13 cars with a body and a cabin of their own, four engines |
| 8 | The town | in play. A lap of 1.2 km with every kind of car |
| 9 | Sellers, buyers, Rico, auction, people in the street | in play. People murmur, nobody speaks words |
| 10 | Materials, light, weather | day, night, overcast and rain, with a wet windshield and wipers |
| 11 | Sound, moving things | in play. No person has listened to it yet |
| 12 | Speed, graphics settings | closed. Four presets, measured alone on the quiet PC ([PERFORMANCE_REPORT.md](PERFORMANCE_REPORT.md)). Direct3D 12 instead of Vulkan, which was not stable here ([KNOWN_ISSUES.md](KNOWN_ISSUES.md)) |
| 13 | Independent review | closed. Two rounds; the last one found seven faults, all repaired |
| 14 | Corrections, finished .exe, acceptance | demo 0.1 published on 2026-12-30. It cannot be used in the garage ([KNOWN_ISSUES.md](KNOWN_ISSUES.md)). Version 0.2.1 is repaired; publishing it is up to the owner. Open: acceptance by a person |

## Log

**2026-12-31, morning**
- **The garage takes keys again.** The jack had kept E, the mouse buttons and Escape for itself since before demo 0.1. Found when the game was played with real
  key presses for the first time, from the first ad to the money of the sale.
- The whole game can be played with a controller: yes and back in every menu, any controller and not only the first one, gas and brake on the triggers with
  steering alone on the stick, a name for the garage without a keyboard, a pause when the controller goes away.
- A tap opens the toolbox and it stays open. Held, it is still a wheel you let go of.
- A car that is parked goes into neutral. It used to stay in the gear you came home in, the engine got no further than 2,100 rpm, and the engine analyser
  waited for 2,500 for ever.
- Wheels can be looked at directly. The gaze used to go through them, and "Check the wheels" only came up at the edge of the fender.
- The pressure washer reaches 2.6 m instead of 1.5.
- With the instruments, pushing the mouse against the edge of the view brings the next place into it. It used to turn the view away from it.
- Escape on the title no longer ends the game, it goes to "Exit game".
- When you start on an engine, a list says what the keys do.
- The finished game presses real keys in its own check (`main/self_check.gd`), so a build that does not hear them is not handed out again.
- Tests keep their hands off the real mouse (`Controls.mouse`): somebody may be working at this computer.
- The Windows game has a page: `public/windows/` on branch `main`, online under `/rust-to-riches/windows/`. The browser game stays where it was.

**2026-12-31, early morning**
- **The graphics driver no longer resets.** In one and the same view Vulkan lost the card in 8 of 8 runs, Direct3D 12 in none. The game starts
  with Direct3D 12 now.
- The last cars are final: Goshawk, Cuneo, Nonna, Hauler, Brute, Quarry. Every cabin was looked at from the inside: no view out through a gap, no bare steel at
  the doors. The engine of the Cuneo has its own air cleaner and covers.
- In the driver's seat you work the turn signals, wipers and your own window. The wipers clear the rain from the glass in an arc.
- Rain falls, the ground gets wet, puddles stand and dry again. People walk faster and open umbrellas.
- The moped is a moped: a sun-bleached step-through with a crate from the garage on the rack. It used to be five boxes.
- Ten signs of a fault can be seen on the car itself before you measure anything, among them creamy sludge under the oil cap, a crooked hood, torn seats, a wet
  carpet, worn tires, scored discs and holes in the frame.
- When you look a car over, you now see the tread from low in front of the wheel, and the frame past the sill.
- Cabins have light. The simple model a car becomes at 14 m threw its shadow up close too, and kept every lamp and the sun out of the seats.
- Bolts, brake rotors and brackets get dirty and rust. They were bare and beige between dirty parts on all 13 cars.
- The multimeter's "OPEN" no longer runs through the first digit.
- **The garage runs twice as fast while an engine runs, while you hold a tool and while you sit in a car.** The needles of the dash, the tool in the hand and
  a car trembling on its springs each made all six lamps draw their shadows again in every picture: 3,681 draw calls became 1,151, with a tool 4,024 became
  1,382, in the seat 4,172 became 799. A standing car now comes to rest (`play/car_body.gd`), and `tests/play/test_running_car.gd` watches over it on all cars.
- **The first frame rates measured with nothing else running.** High takes 69 pictures a second in the garage and 83 while driving at 1920 x 1080, about 51 in the
  garage once the card is warm. It now puts its picture together from several frames at that size too, which is faster and shows cleaner seams.
- Under a car on the ramps, one look now takes in everything at the front on most cars, and nothing you have to find hides behind the checklist any more. That
  was so on all 13 cars. The test for it had passed because the screen is square without a window (`tests/mech/test_meters.gd` now sets 16:9).
- An independent review of everything since the last commit found seven faults, all repaired. The two serious ones: whoever chose Vulkan was told at every start
  that the game had crashed, and if Vulkan broke off while loading there was no way back into the game. The others: wipers that cleared only one half when you
  got in at the wrong moment, and small things left behind by cars that are gone.
- The V8's oil filler neck has a collar, so no gap shows with the cap off.
- Building the finished game takes 5 to 10 minutes instead of 40, and the shaders for Direct3D 12 are prepared in it.

**2026-12-31, first hours**
- The last six cars have bodies of their own: Cuneo (V8 behind the seats, pop-up lamps), Brute, Kanzler, Goshawk with the new straight six, Magpie with a folding
  soft top, and the wagon. A buyer goes round each kind the right way: to the back on the Cuneo, to the front on the others.
- Driving counts the engine, gears and wheels that have to be spun up. All 13 cars were 10 to 25 % too quick to 100 km/h before; now they lie on both sides of
  what they should do.
- Closed shutters, car doors and hoods muffle what is behind them.
- Work on bolts, parts and paint is saved every two minutes. It used to be saved only with the next deal, repair or evening.
- Loading shows the logo's bolt turning in a ring that fills, and takes 24 s instead of 40 in the development engine.
- The lamp over bay 1 reaches the bottom of an open trunk or engine bay.
- Careless work comes back. Bolts left loose or torqued wrongly, a squashed gasket: after some nights it is a fault, and the morning says so. Doing the work again
  properly cures it without a new part. The rules had worked this out all along, and the game threw the answer away.
- Nonna has her own two-cylinder. Four engines now: two, four and six in a row, and the V8.
- On a big monitor the picture is put together from several frames (FSR 2): thin seams are solid lines now, and the card has less to do.
- With few frames a second, people in the street left their feet behind and sank. They walk properly at any frame rate.
- The Magpie's roof folds without a jump, and its door glasses go down first.
- The shutter, radio, compressor, tap, fridge, office door and light switches of the garage can be heard. So can the pressure washer.
- Rain can be heard: on the shop roof, through an open gate, on your car, from wet tires, and dripping off the gates afterwards.
- People murmur while their words are on screen, everybody in a voice of their own. The auctioneer chants. Settings > Sound > Voices.
- The game notices when it broke off the last time, tells you what was saved, and can go another way through the graphics driver (Direct3D 12).
- Every car says how long and wide it is. Buyers, photos, fender covers and the way out of the seat went by the Pico's size before.

**2026-12-30, night**
- Seven cars have bodies of their own: Pico, Loaf, Hauler, 320, Nonna, Sprint GT, Quarry. The V8 is in.
- Every car drives by its own numbers (`vehicles/drive_numbers.gd`): power, gears, springs, tires, brakes. Checked by `tests/play/drive.gd` against the
  time to 100 km/h and the top speed each should have. Before, all but one drove with the Pico's 36 kW.
- Mirrors reflect while somebody drives. Dash lamps come on for a reason. Pop-up head lamps and folding roofs are ready for the cars that have them.
- A hand lamp hangs under a raised hood.
- An autopilot drives the test loop from the driver's seat and measures every stretch. It found the two-second stop at the gate
  ([PERFORMANCE_REPORT.md](PERFORMANCE_REPORT.md)).
- All 25 sellers live somewhere, with their own things at the door.

**2026-12-30, evening**
- Demo 0.1 published: https://github.com/AhmedAwadRit/rust-to-riches/releases/tag/demo-0.1
- Every car has its own license plate, made from its number.
- The town has dark asphalt, lots with things on them, hedges, 146 lamps that light the road, and a dusk. The garage's dust no longer lies over it.
- 70 people with faces, clothes and moods. They walk on the sidewalks, more at noon than at night, and jump out of the way of a car.
- Buyers go round the car, crouch at the wheels, lean in at the window and knock on the panels.
- A car alone in the bay went from 2,928 to 747 draw calls.

**2026-12-30**
- The game plays a whole career by itself in a test: new career, seller's driveway, five looks, haggling, work, parts, sale, order, auction with bidding, court,
  twenty nights, saving and loading. `tests/play/career.gd`.
- The Pico, its engine and its 54 chassis parts come apart under one set of rules.
- Video memory of the garage went from 1,401 to 946 MB, with a further cut coming.
- Parts inside the engine are only drawn once something is off that hides them: 45 of 92.
- Taken-off parts are laid out on blankets next to the car.

**2026-12-29**
- Native project started: player, settings, saves, driving model where the faults can be felt.
