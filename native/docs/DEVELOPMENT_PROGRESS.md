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

**2026-12-30**
- The game plays a whole career by itself in a test: new career, seller's driveway, five looks, haggling, work, parts, sale, order, auction with bidding, court,
  twenty nights, saving and loading. `tests/play/career.gd`.
- The Pico, its engine and its 54 chassis parts come apart under one set of rules.
- Video memory of the garage went from 1,401 to 946 MB, with a further cut coming.
- Parts inside the engine are only drawn once something is off that hides them: 45 of 92.
- Taken-off parts are laid out on blankets next to the car.

**2026-12-29**
- Native project started: player, settings, saves, driving model where the faults can be felt.
