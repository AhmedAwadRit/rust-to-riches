# Progress

Milestones follow section 15 of `BRIEF.md`. A wave is only closed when it was seen working in the running game.

| Wave | What | State |
|---|---|---|
| 0 | Prototype kept safe, tools checked, plan and contract | closed. Tag `web-prototype`, browser game untouched in the root |
| 1 | Native project: player, controls, settings, saves, menus | closed |
| 2 | Art direction, interface, title | screens closed. Title needs its final camera and lighting |
| 3 | Benchmark garage, car, engine | all three in the game together. Refinement running |
| 4 | Repair by hand | bolts, parts, tools and cures work on the real engine. Lifting, meters and hands open |
| 5 | Faults, economy, haggling, auction, orders, Rico | closed: same numbers as the browser game |
| 6 and on | Town, people, more cars, sound mix, optimization, packaging | running or waiting |

## Log

**2026-12-31, first hours**
- The Cuneo has its own body: mid-engined, V8 behind the seats, pop-up lamps. The six-cylinder engine is built and waits for the Goshawk.
- Work on bolts, parts and paint is saved every two minutes. It used to be saved only with the next deal, repair or evening.
- Loading shows the logo's bolt turning in a ring that fills, and takes 24 s instead of 40 in the development engine.
- The lamp over bay 1 reaches the bottom of an open trunk or engine bay.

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
