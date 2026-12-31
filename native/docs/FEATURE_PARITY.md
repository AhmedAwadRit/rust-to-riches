# Feature parity: browser game and native game

Everything the browser prototype (tag `web-prototype`, folder `src/`) can do, with its numbers, and where each thing stands in the native
game. You should not need the old source to know what is missing.

**How far to trust the status.** The rules were compared with the browser game by a machine: 36 recorded games, 18,200 steps, every answer
and every change to the saved game (`native/tests/sim/`). The screens were not: their status comes from reading the code in `native/` on
30 December 2026 around 11:20, and again for every row that was open on 31 December around 03:40, while other people were working in it. "In play" means the code is connected, not that somebody has played it.

| Status | Means |
|---|---|
| **in play** | The rules are ported and tested, and the native game has a screen or an action that uses them |
| **partly** | Some of it works. The text says what is missing |
| **rules only** | The rules are ported and tested. Nothing in the native game uses them yet |
| **tested** | Ported and compared, for sums that need no screen of their own |
| **not started** | Nothing native yet |
| **not needed** | It only made sense in a browser |

## Contents

1. What is missing, in one list
2. Screens
3. First flip and one-time tips
4. Days, money and the building
5. The cars
6. Faults and symptoms
7. Checks, tools and what you know
8. What a car is worth
9. Repairs
10. Body and paint
11. Buying: sellers and haggling
12. Selling: buyers, questions and people who come back
13. The auction
14. Rico Valdane
15. Car orders
16. The notebook
17. What happens overnight, in order
18. Everything in a save
19. Sound, controls and settings
20. Bugs in the browser game
21. What the native rules add

## 1. What is missing, in one list

Of what the browser game had:

- **The paint of an imported browser career** cannot come along: its spots only fit the browser's car shapes

Everything else is in. Until 0.2.3 the badly hung panel was not: the native game showed it and no screen could repair it. Until 0.2.4
pulling a bent frame and welding a rotten rail were a click with a price and hours, as in the browser. Now every repair is done by hand. The native game goes further in two places: people murmur when they talk, and ten signs of a fault that were only words in the browser
can be seen on the car (`play/visible_signs.gd`).

Nobody has listened to the sounds yet, and no person has played it from start to finish. A program has: buying, repairing and selling, an order, an auction, nights and
Rico (`tests/play/career.gd`), and every car once round the town (`tests/play/town_drive.gd`).

## 2. Screens

| Screen in the browser | Where | What is on it | Native status | Native place | What the native game changes or adds |
|---|---|---|---|---|---|
| Title | `app.js title` | A tired car on the forecourt, one paragraph of pitch, Continue (day and cash), New garage (asks before replacing a save) | in play | `ui/screens/title`, `new_career`, `load_career`, `main/main.gd` | Several careers, each with a name. Free workshop, settings, credits, exit |
| Garage | `app.js hub` | Cars in bays with "Work on it", cars on the lot with price and number of buyers, bar with every other screen, rent countdown, news | in play | `play/shop.gd` | You walk through it. The computer, phone, notebook, calendar, tool chest, shelf, ledger and door open the screens |
| Status, top left | `app.js hud` | Cash, day, hours left as ten bars | in play | `main.gd _on_changed` | A clock that starts at 8 in the morning |
| Menu | `app.js menu` | Rank, lifetime profit, cars sold, best flip, your name in words, things kept quiet, last 8 lines of the ledger, start over | in play | `ui/screens/pause`, `finances` | 40 lines of the ledger, and what each of your cars has cost you |
| Paper | `app.js paper` | News, each ad with photo, price, miles, seller, ad text, your notes, tags for orders and Rico, then Rico's own ads, then when the next auction is. The good first car is on top until your first sale, the rest by price | in play | `ui/screens/computer`, `Facts.ads`, `play/photos.gd` | On the office computer, with a photo of each car |
| At the seller's | `app.js visit, viewing` | Car, seller, their minutes, labels on the car for the five checks at the car, start it, drive it, magnet, your tools, talk money, leave it | in play | `play/visit.gd`, `viewing.gd` | You walk round the car and reach for things. Every seller lives somewhere in the town |
| What you know, side panel | `app.js evidence` | Proof in pink, suspicions in yellow with every possible cause (ruled-out ones crossed off), harmless in green, new parts, your notes, the order list, then: sells for, repairs from-to, your time from-to, pay at most | in play | `ui/screens/clipboard`, `Facts.clipboard` | A clipboard in your hand |
| Test drive | `app.js drive, maneuver` | Five moves on a road, the car stays put and the world goes by. Needs 3 minutes of the seller's time | in play | `play/driver.gd`, `viewing.gd _driven` | You drive it yourself through the town, and each move you make counts as its check |
| Haggling | `app.js haggleUI` | A line with your marker and theirs, past offers, a mark where you stop earning, patience as dots, stickers to play | in play | `play/bargain.gd`, `ui/screens/negotiation` | Face to face |
| Workshop | `app.js workUI` | Five body tools and the magnet with what is left for each, ten paint colors plus the car's own, the kid you can hire, check again, test drive, sell | in play | `play/bodywork.gd`, `shop.gd`, `ui/screens/toolbox` | Tools in your hands, pointed at the real spot |
| Repair | `app.js repair` | For a suspicion: every part it could be. Price and hours from three sources, what a receipt adds when it is a weak spot | in play | `play/repair.gd`, `ui/screens/parts_catalog`, `parts_shelf` | Buy a part, take the old one off, fit it. The catalog says what each receipt adds |
| Bolts | `app.js bolts` | Three bolts, hold and let go in the green | in play | `mech/work_mode.gd` | Replaced by real bolts and torque. `care` is still 0 to 1. A job done in one go counts as care 0.65. Careless work comes back after some nights |
| Sell it | `app.js price` | Price slider, a sentence about the price, tell or keep quiet for each thing you know, what each costs, scrap it | in play | `ui/screens/sell`, `Facts.sell` | |
| A car on the lot | `app.js saleCar` | Who came, meet them, take it back inside, change the price | in play | `play/customers.gd`, `ui/screens/sell` | Buyers stand next to the car |
| Buyer looks at the car | `app.js` | They walk to up to four places before they talk | in play | `play/customers.gd walk_round` | They go to what they find fault with |
| Sold | `app.js soldSheet` | Profit, sold for, paid, parts and paint, your hours, one line about secrets | in play | `ui/screens/sale_summary` | A new rank and a new best flip are named |
| Tools and space | `app.js shop` | Five tools for finding faults, three for the workshop, the next bay, the whole place | in play | `ui/screens/upgrades` | |
| Somebody is back | `app.js comeback` | What was wrong, whether you knew, refund or "sold as seen" | in play | `ui/screens/letter`, `computer` | A letter in the morning, which can wait. The court writes too |
| Auction yard and bidding | `ui/auction.js` | Section 13 | in play | `play/auction_day.gd`, `ui/screens/auction` | In the railway yard |
| Rico's ads and news | `ui/rival.js` | Section 14 | in play | `Facts._ad`, `_rico_news` | |
| Car orders | `ui/orders.js` | Section 15 | in play | `ui/screens/orders`, `customers.gd hand_over` | |
| Notebook | `ui/notebook.js` | Section 16 | in play | `ui/screens/notebook` | |
| End of the day | `app.js endDay` | Fade with day and news, then a line for everything that happened: rent, seized car, rust coming back, buyers, auction, Rico, orders | in play | `shop.gd end_day`, `Facts.morning` | Asks first when there is more than an hour left |
| Broke | `app.js broke` | Days lasted, cars sold, best flip, a tip. The save is deleted | in play | `ui/screens/game_over` | The save stays in the list, on purpose |
| It is yours | `app.js riches` | The ending: $1,500 and a fridge magnet to owning the building. You can go on playing | in play | `ui/screens/game_over` | |
| Import a browser save | none | | in play | `Load career`, `Game.from_browser`, `docs/import-browser-save.md` | New |

## 3. First flip and one-time tips

The first-flip list is **in play** (`Facts.first_day`, in the corner of the picture). The good first car is **in play**. Ten tips are **in play**
(`viewing.gd tip`, `shop.gd`); they can be switched off in the settings. The one for the workshop is a different one here, because the tools are.

| Thing | When | What it says |
|---|---|---|
| First flip list, 5 steps | Until the first sale | Go and see a car. Buy it for less than they ask. Fix it, or hide it. Put it up for sale. Agree on a price with a buyer. The current step has one line on how |
| The good first car | Day 1 | Always a Fazzari Pico from somebody clearing out a garage, $980 to $1,050, they take 74% of that. 88,000 to 112,000 miles, bald tires, a leaking valve cover gasket, a dent, some rust, nothing hidden. 60 minutes to look, 5 days in the paper |
| `view` | First visit | Click a label to check that part. Every check costs patience |
| `yellow` | First suspicion | One sign, more than one cause. Checking elsewhere can settle it |
| `pink` | First proof | Proof cannot be waved away |
| `haggle` | First talk with a seller | Play stickers, drag the marker, insults cost patience |
| `bench` | First time in the workshop | Wash, grind, prime, spray. Or spray straight over it |
| `sell` | First buyer | They come up as you come down |
| `tools` | After exactly one sale | Buy a tool next |
| `notebook` | After a sale, with one weak spot found | Every model has its own usual faults |
| `rival` | First time Rico marks a car | Gone tomorrow unless you buy it today |
| `orders` | First order | They say what has to be right |
| `auction` | First auction | 20 minutes for four cars. Watch who gives up early |

## 4. Days, money and the building

| Feature and numbers | Browser | Native status | Native place | What the native game changes or adds |
|---|---|---|---|---|
| You start with $1,500, a magnet, one bay, a name of 40 out of 100, day 1 | `game.js newGame` | in play | `SimGame.new_game(seed)` | The free workshop starts with $250,000, every tool, four bays and no clock (`play/game.gd`) |
| A day has 10 hours. Seeing a car 2, Rico's lot 1, a buyer 1, handing over an order 1, the auction 3, a check on your own car 0.2 | `game.js` | in play | constants on `SimGame` | |
| A long job runs past closing and tomorrow starts late, up to 20 hours carried over | `fitPart`, `endDay` | in play | `SimGame.fit_part`, `end_day` | Jobs done in one go carry over. Work by hand stops counting at 10 hours (`Game.spend_minutes`) |
| Rent every 7 days | `endDay` | in play | `SimGame.end_day` | The free workshop has none: the building counts as yours |
| Cannot pay: the landlord takes your cheapest car at half its real worth | `endDay` | in play | `report.seized` | |
| Cannot pay and no cars: the game is over | `endDay` | in play | `g.over` | |
| Your own building: $100,000, no more rent, the ending | `buyLot` | in play | `SimGame.buy_lot` | |
| Your name, 0 to 100. In words: under 12 Crook, 28 Dodgy, 48 Nobody knows you, 68 Decent, 88 Trusted, else "People drive two hours to buy from you". Under 40 it recovers 0.4 a day | `repWord`, `endDay` | in play | `SimPlay.rep_word`, `g.rep` | |
| Rank by lifetime profit: Tire kicker ($0), Driveway dealer ($2,500), Known at the auction ($9,000), Proper trader ($25,000), Has people for that ($70,000), Rust baron ($150,000) | `RANKS` | in play | `SimGame.rank_of` | |
| Every payment is in a ledger: day, amount, why | `spend`, `earn` | in play | `g.ledger` | |
| News changes every 4 days, never the same twice in a row, and moves prices by kind of car | `NEWS` | in play | `g.news`, `SimGame.demand_for` | |
| Paper: 5 cars, one more with a name over 65, and one more with three bays. Each stays 2 to 4 days. At most two cost more than 1.15 times your cash | `refreshListings` | in play | `g.listings` | |
| Which cars turn up depends on what you are worth: under $3,000 mostly tier 0, then 1.2 to $9,000, 2 to $22,000, 3 to $55,000, 4 above. The supercar never before $45,000 | `tierWeight` | in play | inside `SimGame` | |
| Somebody waits for a car you do not have: every night a 50% chance that one of that kind is put in the paper | `scout` | in play | inside `SimGame` | |

All rows: `BAYS` in `SimGame`, tested.

| Space | Cars | Rent a week | To move in |
|---|---|---|---|
| One bay | 1 | $260 | you start here |
| Two bays | 2 | $420 | $2,800 |
| Three bays | 3 | $650 | $9,000 |
| Four bays and a showroom window | 4 | $1,100 | $26,000 |

All rows: `NEWS` in `SimGame`. Not compared as a table (the browser game does not hand it out), but every recorded game runs through it.

| News | Moves prices by |
|---|---|
| Fuel jumps nine cents. Small cars gone by lunchtime. | small x 1.2, work x 0.92 |
| New estates going up on the east side. Contractors want anything with a bed. | work x 1.22 |
| School starts Monday. Parents counting seat belts. | family x 1.2 |
| Street racing film breaks box office record. | fast x 1.18 |
| Auction house reports a run on old metal. | classic x 1.2 |
| Insurance goes up for anything quick. | fast x 0.86, family x 1.05 |
| Nothing much happened. The paper printed a crossword. | nothing |
| Salt trucks out early. Everybody checking their wheel arches. | cheap x 0.9, work x 1.08 |
| Tax refunds land this week. | cheap x 1.15, small x 1.05 |

## 5. The cars

All 13 are **in play** as rules: `SimModels.MODELS`, every number and text compared. Whether a car has a native body is in the vehicle artist's
documents. Tier 0 is cheap, 4 is a dream. "Rust" is how fast this one rots.

| Car | Kind | Years | Price of a good one | Tier | Part price factor | Rust | Engine | Tags | Three weak spots | Hardly ever | Colors |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Fazzari Pico `pico` | City hatch | 1986-1996 | $3,100 | 0 | 0.65 | 1.25 | i4 | small, cheap | rotten chassis rail, stretched clutch cable, failing water pump | worn piston rings, knocking rod bearings, chafed wiring harness | 5 |
| Kasai Loaf `loaf` | Micro van | 1988-1999 | $4,300 | 0 | 0.7 | 1 | i4 | small, work | slipping clutch, dead alternator, rusted-through exhaust | blown head gasket, bent frame from a crash | 4 |
| Vollmer 240 Wagon `wagon` | Wagon | 1983-1993 | $5,600 | 1 | 0.85 | 0.75 | i4 | family, work | chafed wiring harness, split heater core, worn suspension bushings | worn piston rings, knocking rod bearings, blown head gasket | 5 |
| Stallard Hauler `hauler` | Pickup | 1982-1997 | $7,200 | 1 | 0.9 | 1.1 | v8 | work | cracked manifold, leaking rear main seal, torn seats | worn synchromesh, slipping clutch | 5 |
| Bremer 320 `sedan` | Sedan | 1984-1994 | $8,200 | 1 | 1.2 | 0.95 | i4 | family, fast | failing water pump, worn suspension bushings, noisy lifters | rotten chassis rail, dying starter motor | 5 |
| Kasai Sprint GT `sprint` | Coupe | 1989-1998 | $12,800 | 2 | 1.05 | 1.1 | i4 | fast | bent frame from a crash, slipping clutch, wheels out of line | chafed wiring harness, failing water pump | 5 |
| Stallard Brute `brute` | Muscle coupe | 1968-1974 | $27,500 | 3 | 1.45 | 1.2 | v8 | fast, classic | worn carb or injectors, warped brake rotors, rotten chassis rail | knocking rod bearings, blown head gasket | 5 |
| Fazzari Cuneo `cuneo` | Supercar | 1981-1989 | $98,000 | 4 | 4.2 | 1.3 | v8 | fast, classic | slipping clutch, chafed wiring harness, worn carb or injectors | warped brake rotors, rusted-through exhaust | 4 |
| Fazzari Nonna `nonna` | Rear-engined runabout | 1963-1974 | $3,700 | 0 | 0.6 | 1.3 | i2 | small, cheap, classic | rotten chassis rail, dying starter motor, burnt exhaust valve | chafed wiring harness, dead alternator | 5 |
| Hobday Magpie `magpie` | Soft-top roadster | 1966-1979 | $9,600 | 1 | 0.95 | 1.2 | i4 | fast, classic | leaking windshield seal, chafed wiring harness, rotten chassis rail | knocking rod bearings, seized brake caliper | 5 |
| Stallard Quarry `quarry` | Off-roader | 1981-1995 | $11,400 | 2 | 1 | 1.05 | i4 | work, family | worn wheel bearing, worn synchromesh, worn suspension bushings | blown head gasket, worn piston rings, knocking rod bearings | 5 |
| Bremer Kanzler `kanzler` | Luxury sedan | 1979-1991 | $15,800 | 2 | 2.3 | 0.8 | v8 | family | blown shock absorbers, chafed wiring harness, dead alternator | rotten chassis rail, slipping clutch | 5 |
| Hobday Goshawk `goshawk` | Grand tourer | 1967-1975 | $46,000 | 3 | 2.2 | 1.25 | i6 | fast, classic | blown head gasket, corroded radiator, torn seats | worn synchromesh, bent frame from a crash | 5 |

| Feature and numbers | Browser | Native status | Native place |
|---|---|---|---|
| 1 to 6 real faults: about 1 + 4.5 times how rough it is, give or take one | `car.js createCar` | in play | `SimCar.create` |
| A weak spot is picked with a weight of 34, against 3 to 9 for other faults. "Hardly ever" gets 15% of its weight | `createCar` | in play | `SimCar.odds_of` |
| 0, 1 or 2 false alarms (4 : 5 : 2) | `createCar` | in play | `SimCar.create` |
| 38% have rust somebody has painted over already, 35% to 95% of it | `createCar` | in play | `car.body.cover` |
| Miles: 55,000 to 150,000 plus up to 60,000 for a rough one. Half that for classics. A wound-back odometer shows 42% to 65% of it | `createCar` | in play | `car.miles`, `car.trueMiles` |
| 0 to 6 dents of 0.13 to 0.3 m, dirt, one panel in another shade (65%) or color (35%) when the sign is there | `createCar` | in play | `car.body` |

## 6. Faults and symptoms

The player never sees a fault, only what it does. 45 faults: 39 real (38 can be fixed) and 6 false alarms. 35 symptoms. All **in play** as rules in
`SimFaults`, every number and text compared with the browser game.

- **Part price** is for a car with part price factor 1. **Hours** are at average care.
- **Scare** is how many times over the repair bill it drags the price down: drop = (part + hours x $40) x scare. Only in the native game, on purpose, times `SimCar.stakes`: 1 on the cheapest cars, about 3 on the dearest, so that a fault matters on every car.
- **Signs** with no number are always there, so not seeing one clears the fault.
- `clocked` has no part. It takes off the difference between the price at the shown miles and at the real ones.

### Real faults

| Fault | System | Part | Part price | Hours | Scare | Odds | Signs (always, or how often) |
|---|---|---|---|---|---|---|---|
| Blown head gasket `headGasket` | engine | Head gasket set | $380 | 5 | 1.9 | 7 | white smoke, creamy oil cap 75%, low coolant 80%, runs hot 60% |
| Worn piston rings `rings` | engine | Ring and bearing kit | $780 | 8 | 1.7 | 5 | blue smoke, down on power 60% |
| Hard valve stem seals `valveSeals` | engine | Valve seal set | $90 | 3 | 1.7 | 7 | blue smoke |
| Burnt exhaust valve `burntValve` | engine | Valve and lapping kit | $340 | 5 | 1.7 | 4 | rough idle, down on power 80% |
| Knocking rod bearings `bigEnd` | engine | Bottom-end rebuild | $900 | 9 | 1.7 | 3 | knocking |
| Noisy lifters `tappets` | engine | Shims and gasket | $40 | 2 | 1.4 | 6 | ticking |
| Leaking valve cover gasket `rockerGasket` | engine | Valve cover gasket | $22 | 1 | 1.6 | 9 | oily block, oil puddle 60% |
| Leaking rear main seal `rearMain` | engine | Rear main seal | $190 | 6 | 1.6 | 5 | oil puddle, oily block 30% |
| Corroded radiator `radiator` | cooling | Radiator | $130 | 2 | 1.5 | 7 | low coolant, green puddle 80%, runs hot 70% |
| Failing water pump `waterPump` | cooling | Water pump | $110 | 2.5 | 1.5 | 5 | belt squeal 70%, green puddle 80%, runs hot 80% |
| Stuck thermostat `thermostat` | cooling | Thermostat | $24 | 1 | 2 | 6 | runs hot |
| Glazed fan belt `belt` | engine | Fan belt | $18 | 0.5 | 1.8 | 8 | belt squeal, battery light 30% |
| Fouled plugs and leads `plugs` | ignition | Plugs and leads | $36 | 1 | 1.8 | 9 | rough idle, down on power 40% |
| Split vacuum hose `vacuumLeak` | fuel | Vacuum hose | $12 | 1 | 2 | 6 | rough idle |
| Worn carb or injectors `fuelling` | fuel | Fuel system rebuild | $240 | 3 | 1.5 | 5 | black smoke, down on power 50% |
| Blocked air filter `airFilter` | fuel | Air filter | $14 | 0.5 | 1.6 | 7 | black smoke |
| Tired battery `battery` | electric | Battery | $75 | 0.5 | 1.3 | 9 | slow start |
| Dying starter motor `starter` | electric | Starter motor | $130 | 2 | 1.4 | 5 | slow start |
| Dead alternator `alternator` | electric | Alternator | $160 | 2 | 1.4 | 5 | battery light, slow start 50% |
| Blown fuse `fuse` | electric | Box of fuses | $4 | 0.5 | 2.5 | 6 | dead electrics |
| Chafed wiring harness `loom` | electric | Wiring harness | $390 | 6 | 1.7 | 4 | dead electrics, battery light 30% |
| Slipping clutch `clutch` | drivetrain | Clutch kit | $260 | 5 | 1.6 | 7 | clutch slip |
| Worn synchromesh `synchro` | drivetrain | Transmission rebuild | $480 | 7 | 1.6 | 5 | gear crunch |
| Stretched clutch cable `clutchCable` | drivetrain | Clutch cable | $28 | 1 | 1.8 | 6 | gear crunch |
| Warped brake rotors `discs` | brakes | Rotors and pads | $120 | 2 | 1.5 | 8 | brake judder, scored rotor 70% |
| Seized brake caliper `caliper` | brakes | Brake caliper | $110 | 1.5 | 1.6 | 6 | pulls when braking, scored rotor 50% |
| Worn wheel bearing `bearing` | chassis | Wheel bearing | $70 | 2 | 1.5 | 6 | wheel hum |
| Bald tires `tires` | chassis | Set of tires | $220 | 1 | 1.2 | 8 | bald tires, wheel hum 40% |
| Wheels out of line `alignment` | chassis | Four-wheel alignment | $60 | 1 | 1.6 | 7 | drifts to one side, uneven tire wear 90% |
| Blown shock absorbers `shocks` | chassis | Set of shocks | $180 | 3 | 1.4 | 7 | bouncy ride, uneven tire wear 40% |
| Worn suspension bushings `bushes` | chassis | Bushing kit | $75 | 3 | 1.5 | 7 | suspension clonk |
| Rusted-through exhaust `exhaust` | exhaust | Exhaust system | $140 | 1.5 | 1.4 | 8 | loud exhaust, suspension clonk 30% |
| Cracked manifold `manifold` | exhaust | Exhaust manifold | $170 | 4 | 1.5 | 4 | loud exhaust 70%, ticking |
| Leaking windshield seal `screenSeal` | cabin | Windshield seal | $38 | 1.5 | 1.6 | 6 | wet carpet |
| Split heater core `heaterCore` | cabin | Heater core | $190 | 5 | 1.5 | 4 | wet carpet, low coolant 40% |
| Torn seats `seats` | cabin | Retrimmed seats | $150 | 1.5 | 1.3 | 7 | torn seats |
| Rotten chassis rail `frameRot` | structure | Plate, weld and seal | $380 | 7 | 1.9 | 6 | soft chassis rail |
| Bent frame from a crash `bentFrame` | structure | Jig and pull | $980 | 9 | 1.9 | 4 | crooked gaps, mismatched paint 85%, drifts to one side 70%, uneven tire wear 50% |
| Wound-back odometer `clocked` | history | cannot be fixed |  |  | 1 | 5 | worn pedals |

### False alarms

They show a sign and are worth nothing. Proving one is good news: buyers who bring it up can be shown.

| False alarm | System | Part | Part price | Hours | Odds | Signs |
|---|---|---|---|---|---|---|
| Cold-morning condensation `condensation` | none | nothing to fit |  |  | 9 | white smoke |
| Short trips, never warmed up `shortTrips` | none | nothing to fit |  |  | 5 | creamy oil cap |
| Loose heat shield `heatShield` | exhaust | Hose clamp | $3 | 0.5 | 7 | knocking |
| Honest panel respray `respray` | none | nothing to fit |  |  | 6 | mismatched paint |
| Previous owner wore boots `hardLife` | none | nothing to fit |  |  | 4 | worn pedals |
| Badly hung panel `sloppyFit` | none | Shims and patience | $2 | 1 | 5 | crooked gaps |

### Symptoms

The last column is what the browser game shows or plays. A native car needs at least that. "Text only" is where the native game can do most: the
player should see the sludge under the cap, not read about it.

The native car (`play/car.gd`, `car_body.gd`, `audio/engine_voice.gd`) has the smoke, all the engine sounds, all the driving faults and the odd panel
(`shaders/body_surface.gd`), the puddles with a drop that falls (`play/leak.gd`), the steam, the lamps on the dash and bald tires. Every symptom is also said in words
when it is found.

| Symptom | Short name | Check that shows it | What it could be | What the browser game shows or plays, besides the text |
|---|---|---|---|---|
| White smoke at the exhaust `whiteSmoke` | White smoke | Start it up | blown head gasket, cold-morning condensation | white smoke from the tailpipe |
| Blue smoke when revved `blueSmoke` | Blue smoke | Start it up | worn piston rings, hard valve stem seals | blue smoke from the tailpipe |
| Black, sooty smoke `blackSmoke` | Black smoke | Start it up | worn carb or injectors, blocked air filter | black smoke from the tailpipe |
| Metallic knocking from low down `knock` | Knocking | Start it up | knocking rod bearings, loose heat shield | a low knock on every fourth stroke |
| Fast ticking that follows the revs `tick` | Ticking | Start it up | noisy lifters, cracked manifold | a high tick on every second stroke |
| Squeal from the belt end `squeal` | Belt squeal | Start it up | failing water pump, glazed fan belt | a 2.3 kHz squeal |
| Lumpy, uneven idle `roughIdle` | Rough idle | Start it up | burnt exhaust valve, fouled plugs and leads, split vacuum hose | missed strokes, and the car shakes three times as much |
| Slow, tired cranking `slowCrank` | Slow start | Start it up | tired battery, dying starter motor, dead alternator | 7 slow turns of the starter over 2.9 s, not 5 over 0.8 s |
| Battery light stays on `batteryLight` | Battery light | Start it up | glazed fan belt, dead alternator, chafed wiring harness | text only |
| Exhaust blowing loudly `blowing` | Loud exhaust | Start it up | rusted-through exhaust, cracked manifold | hiss with every stroke, noise twice as loud |
| Creamy sludge under the oil cap `mayoCap` | Creamy oil cap | Open the hood | blown head gasket, short trips, never warmed up | text only |
| Coolant tank nearly empty `lowCoolant` | Low coolant | Open the hood | blown head gasket, corroded radiator, split heater core | text only |
| Engine block wet with oil `oilyBlock` | Oily block | Open the hood | leaking valve cover gasket, leaking rear main seal | text only |
| Green puddle under the nose `greenPuddle` | Green puddle | Crawl underneath | corroded radiator, failing water pump | a green puddle under the nose |
| Fresh oil on the ground `oilPuddle` | Oil puddle | Crawl underneath | leaking valve cover gasket, leaking rear main seal | a black puddle under the engine |
| Screwdriver goes through the chassis rail `rottenRail` | Soft chassis rail | Crawl underneath | rotten chassis rail | text only |
| Tires worn on one edge only `unevenTire` | Uneven tire wear | Check the wheels | wheels out of line, blown shock absorbers, bent frame from a crash | text only |
| No tread left `baldTires` | Bald tires | Check the wheels | bald tires | text only |
| Deep grooves in the brake rotor `scoredDisc` | Scored rotor | Check the wheels | warped brake rotors, seized brake caliper | text only |
| Panel gaps do not line up `panelGap` | Crooked gaps | Walk round it | bent frame from a crash, badly hung panel | text only |
| One panel is a different shade `paintMismatch` | Mismatched paint | Walk round it | bent frame from a crash, honest panel respray | one panel in another shade, or another color |
| Carpet is soaking wet `dampCarpet` | Wet carpet | Sit inside | leaking windshield seal, split heater core | text only |
| Pedals worn smooth, odometer says low `wornPedals` | Worn pedals | Sit inside | wound-back odometer, previous owner wore boots | text only |
| Seats split at the seams `tornSeats` | Torn seats | Sit inside | torn seats | text only |
| Windows and radio are dead `deadElectrics` | Dead electrics | Sit inside | blown fuse, chafed wiring harness | text only |
| Struggles to pull `downOnPower` | Down on power | Floor it | worn piston rings, burnt exhaust valve, fouled plugs and leads, worn carb or injectors | tops out at 17 m/s, not 27 |
| Revs climb, speed does not `clutchSlip` | Clutch slip | Floor it | slipping clutch | the engine races, the car tops out at 14 m/s |
| Crunch going into second `crunch` | Gear crunch | Run through the gears | worn synchromesh, stretched clutch cable | a crunch and a jolt at the first change |
| Wheel shakes under braking `judder` | Brake judder | Brake hard | warped brake rotors | the car and the camera shake |
| Lunges to one side under braking `brakePull` | Pulls when braking | Brake hard | seized brake caliper | the car turns and moves 0.95 m to the side |
| Wanders off line with hands off `drifts` | Drifts to one side | Hands off the wheel | wheels out of line, bent frame from a crash | the car wanders 1.7 m to the side |
| Droning hum that rises with speed `hum` | Wheel hum | Hands off the wheel | worn wheel bearing, bald tires | a low drone |
| Keeps bouncing after a bump `bouncy` | Bouncy ride | Hit the potholes | blown shock absorbers | it goes on bouncing, about a tenth of the damping |
| Clonk over every bump `clonk` | Suspension clonk | Hit the potholes | worn suspension bushings, rusted-through exhaust | a clonk at every pothole, not a tap |
| Temperature gauge climbs into red `hotGauge` | Runs hot | Floor it | blown head gasket, corroded radiator, failing water pump, stuck thermostat | steam from the radiator |

## 7. Checks, tools and what you know

Status: **in play** on your own cars (`SimGame.check_own`), at a seller's (`check_listing`) and at the auction (`check_lot`), except the five that need driving,
which wait for the town. A check at a seller's costs their minutes. In your own garage it costs 0.2 hours.

| Check | Minutes | How | Shows | Settles for certain |
|---|---|---|---|---|
| Walk round it `panels` | 2 | at the car | crooked gaps, mismatched paint |  |
| Open the hood `hood` | 3 | at the car | creamy oil cap, low coolant, oily block |  |
| Check the wheels `wheels` | 3 | at the car | uneven tire wear, bald tires, scored rotor |  |
| Sit inside `cabin` | 3 | at the car | wet carpet, worn pedals, torn seats, dead electrics |  |
| Start it up `start` | 4 | at the car | white smoke, blue smoke, black smoke, knocking, ticking, belt squeal, rough idle, slow start, battery light, loud exhaust |  |
| Crawl underneath `under` | 5 | at the car | green puddle, oil puddle, soft chassis rail |  |
| Floor it `floorIt` | 4 | driving | down on power, clutch slip, runs hot |  |
| Run through the gears `gears` | 3 | driving | gear crunch |  |
| Brake hard `brakeHard` | 3 | driving | brake judder, pulls when braking |  |
| Hands off the wheel `handsOff` | 3 | driving | drifts to one side, wheel hum |  |
| Hit the potholes `potholes` | 3 | driving | bouncy ride, suspension clonk |  |
| Compression test `compression` | 8 | with the compression tester |  | blown head gasket, worn piston rings, burnt exhaust valve, hard valve stem seals, cold-morning condensation |
| Listen with the stethoscope `stethoscope` | 5 | with the mechanic's stethoscope |  | knocking rod bearings, noisy lifters, loose heat shield, cracked manifold, glazed fan belt, failing water pump, worn wheel bearing |
| Probe the electrics `multimeter` | 4 | with the multimeter |  | tired battery, dead alternator, dying starter motor, blown fuse, chafed wiring harness |
| Get it up on ramps `ramps` | 7 | with the portable ramps |  | bent frame from a crash, badly hung panel, leaking rear main seal, leaking valve cover gasket, corroded radiator, rusted-through exhaust, worn suspension bushings, stretched clutch cable, worn synchromesh, honest panel respray, blown shock absorbers, wheels out of line |
| Plug in the analyser `scanner` | 4 | with the engine analyser |  | fouled plugs and leads, split vacuum hose, worn carb or injectors, blocked air filter, stuck thermostat, split heater core, leaking windshield seal, wound-back odometer, previous owner wore boots, short trips, never warmed up |

| Feature and numbers | Browser | Native status | Native place |
|---|---|---|---|
| Something seen that has several causes is a suspicion | `suspicions` | in play | `SimCar.suspicions` |
| A sign that should always be there and is not clears that fault | `runCheck` | in play | `SimCar.run_check` |
| Only one cause left: that proves it | `runCheck` | in play | `SimCar.run_check` |
| The analyser also shows the real miles | `runCheck` | in play | `car.known.miles` |
| The magnet falls off filler. 4 of the seller's minutes, once per car. Twice off, or more than 42 spots of 20 cm swept, and you know about rust under the paint | `app.js magnetTick` | in play | `play/magnet.gd`, `SimPlay.magnet_out`, `magnet_done`, `MAGNET_*` |
| Taking something apart and seeing it | none | in play | `SimGame.found` (new, section 21) |

Tools: **in play** (`SimGame.buy_tool`, `ui/screens/upgrades`). Air tools are passed on to the hands-on toolbox as an impact wrench.

| Tool | Price | For | What it does |
|---|---|---|---|
| Fridge magnet `magnet` | you start with it | finding faults | Sticks to steel. Does not stick to filler. Drag it over the paint. |
| Multimeter `multimeter` | $60 | finding faults | Tells a dead battery from a dead alternator, starter or harness. |
| Mechanic's stethoscope `stethoscope` | $95 | finding faults | Pins a noise to one part. Knock, tick, squeal or hum. |
| Compression tester `compression` | $140 | finding faults | Settles what the smoke means. The most profitable thing you will buy. |
| Portable ramps `ramps` | $220 | finding faults | See the frame, the transmission and every leak from below. |
| Engine analyser `scanner` | $380 | finding faults | Fuel, spark and temperature faults, plus the true mileage. |
| Air tools `airTools` | $850 | the workshop | Every repair takes a third less time. |
| Belt sander `sander` | $600 | the workshop | Grinds twice the area in the same hour. |
| Spray booth `booth` | $2,400 | the workshop | Paint and primer in half the time, and a finish worth more. |

## 8. What a car is worth

All **tested**, in `SimCar`. Every total never goes below scrap: 6% of a good one's price plus $90.

| Part of the sum | Numbers |
|---|---|
| A good one of this age and mileage | Price of a good one x (0.88 to 1.12 from oldest to newest) x (1.24 - 0.24 x miles / 115,000, or / 60,000 for classics; between 0.68 and 1.18) x news |
| Rust you can see, and rust under the paint once it is known | Up to 36%: 36% x (1 - e^(-11 x share of the body)) |
| Bare metal and primer | Up to 30%, with 9 in place of 11 |
| Two colors that do not match | Up to 30%, with 7 |
| Dirt | Up to 7% |
| Each dent | 2.2% x (0.6 + 2 x its size in meters) |
| A panel in another shade, or color | 3%, or 5% |
| A whole fresh respray in one color (over 85% of the body) | Adds 5%, or 8% out of your own booth |
| A fault you know of | Its drop, section 6 |
| A suspicion | Half the average drop of what it could be |
| Receipts | Section 9 |
| Prices are said in steps | $10 under $1,000, $50 under $10,000, $100 under $40,000, then $500 |
| Your own time | $40 an hour, when working out what to pay at most |

## 9. Repairs

| Feature and numbers | Browser | Native status | Native place | What the native game changes or adds |
|---|---|---|---|---|
| Any fixable fault can be repaired, proven or guessed. A wrong guess costs the part | `fitPart` | in play | `SimGame.fit_part` | Made to be done by hand, with parts bought first (`done` in section 21). Until there is engine data: in one go, care 0.65 |
| Hours = the fault's hours x (1.2 - 0.4 x care) x 0.67 with air tools, plus the source's extra time | `fitHours` | in play | `SimGame.fit_hours` | By hand, the time you really take counts first and this fills up the rest |
| Care is 0 to 1. Below 0.25 the chance of a bad part goes up by 12% | `fitPart` | in play | `care` | By hand: from how each bolt was tightened |
| Bolts: green zone 15% of the dial. In it 0.7 to 1, loose 0.15 to 0.6, too tight 0.2, stripped 0. "Just fit it" 0.5 | `bolts` | in play | `mech/` | Replaced by hand tools and torque |
| You are not told whether it worked. What the part could cause has to be looked at again | `fitPart` | in play | `car.known` | |
| A receipt for a weak spot gives back 35% of the part's price more | `receiptFor` | in play | `SimGame.receipt_for` | |

All rows: `SOURCES` in `SimGame`, tested.

| Part from | Price | No good | Extra time | A receipt gives back |
|---|---|---|---|---|
| Junkyard `scrap` | x 0.4 | 28% | 1 h | nothing |
| Aftermarket `new` | x 1 | 3% | none | 10% of the price |
| Factory part `oem` | x 1.65 | 0% | none | 75% of the price |

## 10. Body and paint

Everything is a share of the body, in `car.body.metrics`: `rust` you can see, `hidden` under paint, `bare`, `primer`, `fresh` (your paint), `dirt`, `patchy`
(the smaller of old and new paint, when you changed the color).

| Feature and numbers | Browser | Native status | Native place | What the native game changes or adds |
|---|---|---|---|---|
| Rust covers up to 24% of the body: 0.24 x level^1.3. It starts at arches, sills, nose, tail and roof edge, then noise decides | `surface.js generate` | tested | `SimSurface.generate` | `play/bodywork.gd` has its own surface. It has to give the same metrics |
| Each spot of 2 cm remembers rust, what is on top, dirt and filler | `surface.js` | tested | `SimSurface` | |
| Work costs time and money by the percent of the body it changed | `bodyWork` | in play | `SimGame.body_work`, `SimPlay.stroke` | Sanding (35% of the grinder's time), filling (80% of the primer's time and money) and polishing (free) are new |
| Belt sander: grinding takes half the time. Booth: paint and primer take half | `bodyWork` | in play | `SimGame.body_work` | |
| Spraying over rust hides it. A spray over a filled spot is a cover-up | `brush` | tested | `SimSurface.brush` | |
| Rust under paint comes back overnight, in clusters: about 10% of the spots under your paint each night, about 2% under somebody else's filler (measured). Without a surface the rules do the sum: a quarter of the hidden rust each night, from the third night after painting | `bubble`, `endDay` | in play | `SimGame.end_day(g, bubble)` | The browser always had a surface. Give `end_day` a function that lets the native one bubble and measures it |
| Bare metal under fresh paint without primer starts rusting again | `bubble` | tested | `SimSurface.bubble` | |
| Money runs out while painting: cash stays at 0 and the gun is put down | `app.js toolTick` | in play | `SimPlay.stroke`, `dry` | |
| Ten paint colors, plus the car's own | `app.js COLORS` | in play | `play/shop.gd PAINTS` | Eight others, plus the car's own. The browser's ten were `#c4231f #e6c02e #2b5f8c #1f7a6d #e9e6dc #22272c #8a9298 #6b2f4a #d9722b #7aa7b8` |
| The kid: 60% of the hours, $14 for every hour it would take you, plus $4 and the paint. Finishes grinding, primer, washing or paint, or resprays all of it. Stops at closing time | `helper` | in play | `shop.gd _kid`, `SimGame.helper_quote`, `SimPlay.hire` | |

All rows: `BODY_TOOLS` in `SimGame`, tested.

| Body tool | Hours for 1% of the body | Money for 1%, times the part price factor | Radius |
|---|---|---|---|
| Pressure washer `washer` | 0.012 | free | 0.34 m |
| Grinder `grinder` | 0.1 | free | 0.13 m |
| Primer `primer` | 0.025 | $0.5 | 0.26 m |
| Spray gun `paint` | 0.03 | $1.5 | 0.24 m |
| Dent puller `dent` | 0.4 for each dent | free | the dent and 0.08 m around it |

## 11. Buying: sellers and haggling

Status: **in play** (`play/visit.gd`, `bargain.gd`). `SimPeople.SELLERS` and `SimHaggle`, with `SimPlay` around it. Each seller also has their own lines for hello, yes, a counter offer, an
insult, leaving, giving in, shrugging and their last price. All of them are in `SimPeople`, word for word.

| Seller | Reserve: share of what they believe it is worth | Asks: times reserve | Knows of a fault | Admits it when asked | Stubborn | Patience | Minutes | Odds | Names |
|---|---|---|---|---|---|---|---|---|---|
| Leaving town `mover` | 0.86 | 1.36 | 60% | 75% | 0.25 | 5 | 34 | 6 | Dana Okafor, Milo Petrescu, Priya Raman, Jules Haddad |
| Sells cars for a living `trader` | 1.03 | 1.6 | 100% | 10% | 0.8 | 5 | 46 | 5 | Rhea Stanton, Bev Costigan, Len Marchetti, Sol Abramian |
| Clearing out a garage `heir` | 0.82 | 1.38 | 12% | 100% | 0.3 | 4 | 60 | 5 | Ines Kowalczyk, Tomas Bright, Ruth Adeyemi, Oskar Lind |
| Put a lot of money into it `kid` | 1.08 | 1.42 | 70% | 50% | 0.65 | 3 | 40 | 4 | Dex Moreau, Kiki Tanaka, Bram Solberg, Nico Ferrante |
| Just bought a newer one `commuter` | 0.95 | 1.36 | 50% | 70% | 0.45 | 4 | 38 | 7 | Carla Benning, Hugh Sato, Amira Nassar, Pat Lindqvist |
| It has been in the barn `farmer` | 0.88 | 1.34 | 80% | 90% | 0.6 | 5 | 55 | 3 | Walt Hennigan, Greta Moss, Eli Yoder, Svea Dahl |
| Runs the lot across the road `rico` | 1 | 1 | 70% | 15% | 0.7 | 5 | 26 | 0 | Rico Valdane |

| Move or rule | Numbers | Native place |
|---|---|---|
| Asking price | What they believe it is worth, knowing what they know x greed x 0.9 to 1.06 = the least they take, never under 12% to 18% of a good one. Then x markup x 0.94 to 1.08 | `SimGame` |
| The ad hints at what they know | Up to two hints, each with a chance of 35% + half their honesty. A wound-back odometer always shows in the ad of a seller who is less than 60% honest | `listing.ad` |
| Proof (pink) | Takes off 80% of the drop, or 35% if they knew. For the look of the body 20%, for hidden rust as much as proof. Times 1.08 - 0.3 x stubborn | `SimPlay.play` |
| Suspicion (yellow) | They may confess, if they knew and are honest: 42% of the real drop, and now you know. Or shrug, as likely as they are stubborn: costs you one patience. Or give in: 85% of half the average drop | `SimPlay.play` |
| Bluff | One per seller, on a weak spot you know of and have not looked at. 20% of its drop. They call it if it is not there, more often the more they know | `SimNotebook.bluffs`, `SimPlay.play` |
| How low it can go | 52% of the least they would have taken, or 90% of scrap | `h.low` |
| An offer they would take | Yes. Or, 25% + 60% x stubborn, one time: they meet you halfway | `SimPlay.move "offer"` |
| An offer under 62% of that | An insult. Two patience | same |
| An offer in between | One patience, two if you did not move. They come 20% to 65% of the way | same |
| Say nothing | (1 - stubborn) / times you tried it: they come 40% of the way. Else one patience | `"silence"` |
| Walk away | If your last offer was at least 80% of what they would take, 85% - 35% x stubborn that they call you back once, with a last price 1.5% above their least | `"walk"` |
| Patience gone | They stop talking. The ad is gone from the paper | `h.over == "dead"` |
| Your marker | Starts at 65% of their price, goes from 20% to 106% | `SimPlay.first_offer`, `offer_range` |
| No free bay, or not enough money | You can talk but not buy | `SimPlay.move` |

## 12. Selling: buyers, questions and people who come back

Status: **in play** (`play/customers.gd`, `bargain.gd`, `ui/screens/sell`). `SimPeople.BUYERS`, `SimGame`, `SimPlay`.

| Buyer | Pays: share of value | Most they have | Skill | Minds looks | Stubborn | Patience | Likes | Checks | Odds | Names |
|---|---|---|---|---|---|---|---|---|---|---|
| First car, savings in an envelope `student` | 0.94 | $4,500 | 40% | 0.7 | 0.2 | 5 | small, cheap | start, cabin | 6 | Theo Marsh, Lina Farouk, Sam Oduya, Bea Novak |
| Needs room for three kids `family` | 1 | $16,000 | 60% | 0.9 | 0.45 | 4 | family | start, cabin, wheels, brakeHard | 6 | Noor Bakker, Greg Tillman, Yusra Demir, Anneke Vos |
| Brought an uncle who knows cars `uncle`, brings a magnet | 1.02 | $20,000 | 90% | 1 | 0.7 | 4 | family, small | panels, hood, start, under, brakeHard, floorIt | 5 | Marta and Uncle Joe, Dev and Uncle Raj, Hana and Uncle Emil, Chris and Uncle Stan |
| Lives for the back road `driver` | 1.1 | $60,000 | 75% | 0.8 | 0.5 | 4 | fast | start, floorIt, gears, handsOff, potholes | 5 | Remy Laurent, Tess Okonkwo, Hiro Matsuda, Zane Whitlock |
| Needs something to work out of `trade` | 1.02 | $14,000 | 65% | 0.35 | 0.5 | 5 | work | start, under, gears, potholes | 6 | Bo Lindgren, Marisol Vega, Finn Gallagher, Abdi Warsame |
| Another flipper, like you `flipper`, brings a magnet | 0.8 | $40,000 | 95% | 1 | 0.85 | 6 |  | panels, hood, start, under, wheels | 4 | Jo Tremblay, Vic Sandoval, Cass Merriweather |
| Collects them, keeps them indoors `collector`, brings a magnet | 1.18 | $250,000 | 92% | 1.3 | 0.6 | 3 | classic | panels, hood, cabin, under, start | 2 | Augustin Vale, Philippa Thorne, Kenji Arakawa |
| Runs the lot across the road `rico`, brings a magnet | 0.86 | $40,000 | 95% | 1 | 0.85 | 6 |  | panels, hood, start, under, wheels | 0 | Rico Valdane |

| Rule | Numbers | Native place |
|---|---|---|
| What strangers pay | Trust: 0.7 + 0.3 x name / 100, + 6% if you admit to anything or have put anything right (the repair counts only in the native game, on purpose), + 2% for each receipt up to 6%, never above 1.04 | `SimGame.trust` |
| Admitting something | Costs 78% of its drop in the price | `SimGame.asking` |
| What one buyer would pay | Looks minus what you admitted x their share x 1.06 if they like this kind, else 0.95 x 0.92 to 1.08 x trust, up to what they have | `v.max` |
| Who comes in the morning | 0 to 3 people for each car. A good name brings more. Nobody comes whose limit is under 80% of the price | `g.visits` |
| What they find | Each of their checks shows a sign with their skill as the chance, a little less with a good name, much more on a weak spot. At most the three worst | `v.findings` |
| Fresh paint over rust | Gives itself away with a chance of 12% + 6 x the hidden share, up to 75%, times 0.5 + skill. With a magnet at least their skill | `v.findings` |
| Price in words | Over 1.22 of fair: nobody will drive over. 1.1 ambitious. 0.94 about right. 0.8 cheap. Under that: giving it away | `SimPlay.price_word` |
| They start at | 74% to 86% of your price, or 97% of their limit if that is lower | `SimPlay.open_sell` |
| Your marker | From 62% of their start to 105% of your price | `SimPlay.offer_range` |
| They bring up what they found | The first at once, each next one after a move with a chance of 75% | `h.raised` |
| "Take something off for it" | The most they will pay falls by 70% of the drop, their offer by 56%. The button says "about" 60%. One patience back | `SimPlay.reply "own"` |
| "It is harmless", with proof | Costs nothing | `"explain"` |
| "They all do that" | They believe it with 95% - 75% x skill + (name - 40) / 220 - 15% for each earlier lie, between 8% and 90%. Caught: 115% of the drop, two patience and 3 points off your name | `"deny"` |
| Sold with a secret | 1.5 points off your name for each. Sold clean: +2.5, or +4 if you admitted something | `SimGame.sell` |
| They come back after 3 to 8 days | For each thing you did not mention: 85% if you denied it, 60% if you knew, 42% if you did not. One visit, about the worst of it | `g.comebacks`, `g.mail` |
| Refund | For each thing 90% of its drop, at most 70% of the price. They ask for 85% of the sum, at most 80% of the price. Costs 4 points if you knew. Gains 1.5 if you did not | `SimGame.answer_comeback` |
| "Sold as seen" | Costs 6 points, or 12 if you knew. Then 25% + (100 - name) / 160 that they sue and win 1.35 times the refund | same |
| Torn seats | Nobody comes back for those. For a wound-back odometer only if you knew | `SimGame.sell` |
| Scrap it | 6% of a good one's price plus $90, at once | `SimGame.scrap_car` |

## 13. The auction

Status: **in play** (`play/auction_day.gd`). `SimAuction` for the bidding, `SimGame` for the day, `SimPlay` for what the browser's screen did.

| Bidder | Notices | Pays: share of a good one | Listens to proof read out | A jump changes their limit by |
|---|---|---|---|---|
| Nadia Brandt, runs an engine shop `engines` | everything mechanical | 0.64 | 0.55 | x 0.9 to 0.99 |
| Walt Pruitt, does bodywork for a living `panels` | everything about the metal | 0.62 | 0.6 | x 0.9 to 0.99 |
| Cleo Marsh, buys for a dealership `dealer` | nothing | 0.46 | 0.45 | x 0.86 to 0.96 |
| Teo Varga, falls in love easily `heart` | nothing | 0.44, or 0.66 for fast and classic cars | 0.2 | x 1.03 to 1.1 |
| Rico Valdane, from the lot across the road `rival` | nothing | 0.45 | 0.5 | x 1 to 1.05 |

| Rule | Numbers | Native place |
|---|---|---|
| When | The first on day 9, then every 5 days. Going in takes 3 hours, once. You can come back the same day | `SimGame.auction_in`, `enter_auction` |
| What | 4 cars, rougher than in the paper. At most one that the room would push past what you have | `g.auction.lots` |
| Who | Three of the four regulars. Rico takes the third place when there is $900 to spend: always when sore, else 45% | `g.auction.crowd` |
| Looking | 20 minutes for all four cars together. No test drives | `SimGame.check_lot`, `SimPlay.magnet_out` |
| Starting price | 30% to 50% of the highest limit in the room, in steps of $50 | `lot.start` |
| Each call | Somebody bids (72%, always at the last call), somebody gives up, or the count moves on. Three counts and it is sold | `SimPlay.beat` |
| Giving up early | They stop under 78% of what a good one is worth to them: they noticed something | `e.early` |
| Your bid, or a jump of three steps | A jump lowers careful people's limits and raises Teo's | `SimPlay.bid(g, a, jump)` |
| Read a proven fault out loud | At most twice. No suspicions, nothing they can all see. Those who knew shrug, the others go down by the drop x how much they listen | `SimAuction.tell` |
| Leaving while a car is being sold | Somebody else has it | `lot.done = "gone"` |
| Sold to somebody else | The game says what was wrong with it | `SimPlay.hammer`, `had` |
| Nobody bids | "No takers" | `"unsold"` |
| Rhythm in ms | Opening 2300, after a bid 1250, giving up 1150, going once 2200 and twice 4200 (1400 and 1600 when you cannot or need not bid), after your bid 1300, after a jump 1900. "Let it go" runs four times as fast | `auction_day.gd WAIT` |
| Auctioneer | Gus Ferrante, with lines of his own. Every bidder has lines for giving up, two of them special ones for giving up early | `auction_day.gd LINES` |

## 14. Rico Valdane

Status: **in play** through the paper, the visits, the buyers, the auction and the morning news. Rules in `SimRival`. Rico's lot is not a place yet. Rico has no pronoun in the browser game, on purpose. Keep it that way.

| Rule | Numbers | Native place |
|---|---|---|
| Arrives | Day 10, or day 5 once you have sold something. Starts with $3,500 | `SimRival.arrived` |
| Heat | -60 to 100. From 50 a feud, from 20 sore, above -15 cool, else a friend. Every night 1.5 less, or half a point back up toward 0 | `SimRival.mood` |
| What moves it | You buy from Rico -8. You take the marked car +9. Beating Rico at the auction +5. Sold to Rico straight -12, with a secret +22. Telling a buyer the truth about Rico's car +12. Calling it junk +6 | `SimRival.anger` |
| Marks one car each morning | 42% + heat / 200, between 20% and 90%. Bought that night unless you buy it first. Two cars you can afford are always left alone | `g.rival.eye` |
| The lot | Room for 3. Rust goes under paint. Asks at least 1.3 times the cost. Knows of each fault with a chance of 70%, and never puts it in the ad | `SimRival.take_in` |
| Visiting | One hour, 26 minutes to look. A failed talk: not again today | `SimGame.start_visit` |
| Rico as a buyer | A flipper who turns up is Rico half of the time, except in a feud | `v.buyer == "rico"` |
| "Rico has one for less" | A buyer may bring it up: 30% + heat / 200, if one like yours is under 1.12 times your price. Answers: tell the truth, take something off, show receipts (20% of the drop), call it junk | `SimPlay.replies` |
| At the auction | Goes up to 1.3 times past reason when you are the one to beat | `SimRival.rival_at` |
| Friend | 30% each night to tell you the worst fault of a car in the paper | `listing.tip` |
| Money | Rent $450 a week. Under $0 the lot closes: three days of everything cheap, then away for 7 days, then back with half the heat | `SimRival.night` |

## 15. Car orders

Status: **in play** (`ui/screens/orders`, `play/customers.gd hand_over`). Rules in `SimOrders` and `SimGame`.

| Customer | Wants | Has to be right | Miles at most | Odds | Does not mind |
|---|---|---|---|---|---|
| Marguerite Osei, bakery `baker` | Loaf | electrics, brakes |  | 5 | It is dark at five. Nobody will see the rust. |
| Desmond Achterberg, driving school `instructor` | Pico | clutch and gears, brakes |  | 6 | Dents are part of the job. They will add more. |
| Wren Halloran, goat farm `farm` | Hauler, Quarry | chassis, clutch and gears |  | 5 | It will live in a shed with goats. Do not wash it on my account. |
| Imre Falk, film crew `film` | Pico, 240 Wagon, 320, Nonna | bodywork |  | 4 | If it does not run, we push it. What is under the paint is your business. |
| Tamsin Reyes, courier `courier` | Loaf, 240 Wagon | engine, clutch and gears | 150,000, minus 10,000 to plus 15,000 | 5 | I will never open the back doors with anyone looking. |
| Odd Lindqvist, touring band `band` | Loaf, 240 Wagon | engine, electrics |  | 4 | The inside will be ruined by the second night anyway. |
| Halina Brandt, wants some peace `quiet` | Pico, 320, Kanzler | inside, exhaust |  | 4 | I never go over forty. |
| Kit Moreno, weekend rallying `rally` | 320, Sprint GT | chassis, engine, steering and suspension |  | 5 | I will ruin the paint myself. |
| Solveig Tran, getting married `wedding` | Kanzler, Nonna, Magpie | bodywork, electrics |  | 5 | By Monday it can fall apart. |
| August Delacroix, collector `collector` | Brute, Goshawk | bodywork, no hidden rust, chassis | 90,000, minus 10,000 to plus 15,000 | 5 | It never has to go anywhere. |

| Area | Spoiled by |
|---|---|
| Engine `engine` | any real fault in: engine, cooling, ignition, fuel |
| Clutch and gears `gears` | any real fault in: drivetrain |
| Brakes `brakes` | any real fault in: brakes |
| Steering and suspension `ride` | any real fault in: chassis |
| Electrics `electric` | any real fault in: electric |
| Inside `cabin` | any real fault in: cabin |
| Exhaust `exhaust` | any real fault in: exhaust |
| Chassis `frame` | any real fault in: structure |
| Bodywork `looks` | visible rust, bare metal, two colors, dirt, dents or an odd panel, each worth more than 2% of the car |
| No hidden rust `paint` | more than 1.2% rust under the paint |
| Honest miles `miles` | a rolled-back odometer, if the real miles are over the limit |

| Rule | Numbers | Native place |
|---|---|---|
| When somebody asks | After 2 sales from day 7, or 1 sale from day 12. The first at once, then 35% each night after 5 quiet days | `SimOrders.night` |
| Pays | 60% to 72% of a good one's price. 10% now as a deposit | `o.pay`, `o.deposit` |
| Time | 3 days to answer, then 9 to 12 days | `SimOrders.days_left` |
| At most | 2 at the same time | `SimGame.take_order` |
| Ask for more | Once. 25% + name / 250 for 10% more, else 35% that they hang up | `SimGame.ask_more` |
| Their list next to your car | Each line: fine, not checked (and what would settle it), known to be bad, or something points at it | `SimOrders.needs` |
| Handing over | They check their list and nothing else. A fault is found with 80%, hidden rust 85%, miles 50%, looks always | `SimGame.deliver` |
| Refused | Costs 2 points, 3 if you had seen a sign, 5 if you knew. The second time they are gone, the deposit too, 3 more points | `res.refused`, `res.over` |
| Never delivered | The deposit goes back, 7 points. If Rico is open they buy there | `report.orders.missed` |
| Saying you cannot do it | The deposit goes back, 3 points | `SimGame.drop_order` |
| What is not on their list | Counts as told | `SimOrders.off_list` |

## 16. The notebook

Status: **in play** (`ui/screens/notebook`, and on the clipboard next to each car). Rules in `SimNotebook`.

| Rule | Numbers | Native place |
|---|---|---|
| Three weak spots for each model. Prove one and it is written down for good | 39 in all | `SimNotebook.learn`, `habits` |
| Your notes appear next to the next car of that kind, with the quickest way to find out | | `SimNotebook.spots`, `next_check` |
| All three found | Every check on that kind takes one minute less, and you learn what hardly ever goes wrong | `SimNotebook.mastered`, `minutes` |
| Buyers know weak spots too | They look twice, and a receipt for one gives back 35% more | `SimNotebook.is_weak` |
| Sold how many, and the best profit | | `g.notes[model].sold`, `best` |

## 17. What happens overnight, in order

`SimGame.end_day`, **in play**, compared for 539 nights. The order matters, because everything uses the same dice:

1. The day goes up. Overtime is carried over. Rent, if it is due: a car is taken or the game ends.
2. Every fourth day: news.
3. Rico: cooling down, coming back or closing, selling, paying rent, buying the marked car.
4. Orders: lapsed offers, missed orders, somebody new.
5. The paper: old ads go, new ones come. Cars for your orders. Rico marks one and may give a tip.
6. The auction, if it is a day for one.
7. Rust comes back through the paint (section 10).
8. Buyers for every car on the lot.
9. People who come back move from `comebacks` to `mail`.
10. A name under 40 recovers a little.

## 18. Everything in a save

Status: **in play**. The browser keeps one save under `rtr-save-1`. The native game keeps the same dictionary as `g` inside its own file, with `meta` and
`native` beside it (`core/saves.gd`). `SimSave.check` tests every field below. `?` means it can be missing or null.

| Where | Fields |
|---|---|
| The game | `v` (always 1), `seed`, `rng`, `nextId`, `day`, `used` (hours), `cash`, `rep`, `tools`, `bay` (0 to 3), `cars`, `listings`, `auction?`, `rival`, `orders`, `orderNext`, `notes`, `visits`, `comebacks`, `mail`, `news {text, tags}`, `stats {bought, sold, profit, best?, lies, honest, orders?}`, `ledger [{day, amount, why}]`, `ownsLot`, `over?`, `tips` |
| A car | `id`, `model`, `year`, `seed`, `color`, `miles`, `trueMiles`, `signs {fault: [symptoms]}`, `body`, `known`, `receipts [{id, part, source, bonus}]`, `paid`, `spent`, `hours`; once it is yours: `status` (bay, sale, rival), `boughtDay`, `sellerName`, `slot?`, `price?`, `disclosed`, `listedDay` |
| `body` | `rustLevel`, `cover`, `dirt`, `mismatch?` (shade, other), `mismatchHex?`, `dents [{seed, size, out}]`, `metrics`, `map?`, `paint?`, `covered?` (day it was sprayed), `booth?`, `oddCount?` |
| `known` | `seen`, `checks`, `proven`, `cleared`, `fitted {fault: {source, day}}`, `magnet`, `miles` |
| An ad | `id`, `car`, `seller`, `sellerName`, `ask`, `reserve` (secret), `knows` (secret), `ad`, `minutes`, `left?`, `days`, `place` (street, barn, lot), `seen`, `dead`, `starter?`, `magnetOut?`, `tip?`; Rico's also `rico`, `day`, `before`, `burned`, `cold` |
| The auction | `day`, `crowd`, `left` (minutes), `entered`, `at`, `lots [{id, car, limits (secret), demand, start, dear, done?, price?, magnetOut?}]` |
| `rival` | `heat`, `cash`, `eye?`, `lot`, `ends?`, `shut?` |
| An order | `id`, `client`, `name`, `model`, `miles?`, `needs`, `pay`, `deposit`, `until`, `days`, `due?`, `taken`, `asked`, `tries` |
| A buyer's visit | `id`, `carId`, `buyer`, `name`, `price`, `max` (secret), `findings [{id, fault, label, drop, benign, spot?, rival?, line?}]` |
| Somebody who comes back | `id`, `day`, `name`, `car`, `fault`, `label`, `knew`, `refund` |
| `notes` | For each model you met: `habits`, `sold?`, `best?` |

| Rule | Native status | Native place |
|---|---|---|
| Old saves get the notebook, orders and Rico from here on. Rico lets go of a car marked too early | in play | `SimSave.open`, `upgrade` |
| JSON has one kind of number. Whole ones are made whole again | in play | `SimSave.tidy` |
| The order of keys in a save matters to the dice, so it is never sorted | in play | `SimSave.to_text`, `core/saves.gd` |
| A browser save is checked field by field before it is used | in play | `SimSave.from_browser`, screen `load_career` |
| The browser's paint map (two bytes a spot, about 90 KB a car) fits only its own car shapes. An imported car keeps its numbers and needs new spots | not started | `SimSave.FROM_BROWSER` |

## 19. Sound, controls and settings

| Feature | Browser | Native status | Native place |
|---|---|---|---|
| 21 short sounds, all made by code: tap, page, slap, door, latch, clack, tok, ratchet, torque, strip, pop, cash, spend, no, good, bad, murmur, clonk, screech, crunch, night | `audio.js SFX` | in play | `audio/sfx.gd`, `sound_bank.gd` |
| Loops while you hold a tool: grinder, washer, primer, paint. And the road | `audio.js hold` | in play | `audio/sfx.gd` |
| Engine by kind of engine, with starter, idle, revs and six signs you can hear (section 6) | `audio.js engineOn` | in play | `audio/engine_voice.gd` |
| Wind and gulls | `ambience` | in play | `audio/sfx.gd`, `assets/audio/ambience` |
| People mumble while their words are on screen | `murmur`, `speak` | in play | `audio/murmur.gd`: everybody has a voice of their own, and it follows the sentence |
| Sound off, remembered | `rtr-mute` | in play | sound settings |
| Drag to look, wheel or pinch to zoom, Escape to go back, arrows and Enter on the price line, Space for bolts | `app.js input` | not needed | First person, with mouse and keyboard or controller (`core/controls.gd`) |
| Phones and tablets | CSS, `PRESS` | not needed | |
| Photos of cars in ads | `render/photo.js` | in play | `play/photos.gd`: taken in the game, of the very car |
| Four places to visit: garage, street, barn, lot | `render/world.js` | in play | `world/garage`, `world/town`: one town you can walk and drive through, without loading in between |
| People with moods and poses, who walk to you, round the car and away | `render/person.js` | in play | `people/`: people with faces, clothes and hands of their own |

## 20. Bugs in the browser game

| Bug | What happened | In the native game |
|---|---|---|
| A seller who knows about something harmless and admits it said "You got me. undefined It is the undefined." 11 times in the recorded games | False alarms have no words for an ad | **Fixed**: a proper sentence. The numbers are the same |
| The next finding of a buyer was rolled on the browser's own dice | Reloading could change it | **Changed**: on the saved dice |
| Money below zero is written "$-500" in the rules' sentences, and could be "$-0" | | Kept, but never "$-0" |
| A failing water pump can show no sign at all (30% x 20% x 20%, about 1 in 80) | Only the stethoscope finds it | Kept |
| A test for an odd panel in `createCar` that never does anything, and order news shown twice | No effect | Left out |

## 21. What the native rules add

| Addition | Native place | Tested in |
|---|---|---|
| **A part paid for earlier.** `fit_part(..., done)` with `done.cost`: no money moves and `car.spent` stays, because the shop counted it when it was bought. It is what the receipt goes by, and it is never refused for lack of cash | `SimGame.fit_part` | `tests/sim/test_hands.gd` |
| **Time that has passed already.** `done.hours`: these hours are added in place of `fit_hours()`, and it is not refused because the day is over | `SimGame.fit_part` | same |
| **You took it apart and saw it.** `found(g, car, proven, cleared)` answers like a check with only what is new. Ids that are not true of the car are ignored. The notebook learns | `SimGame.found` | same |
| The rules that lived in the browser's screens, in one place | `SimPlay` | `tests/sim/test_golden.gd` |
| Checking and reading a browser save | `SimSave.from_browser` | `tests/sim/test_save.gd` |
