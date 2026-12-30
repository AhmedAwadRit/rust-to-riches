# World design: Careen

The town is called **Careen**. To careen a ship is to lay it on its side on the beach, scrape the hull and patch it. That is what the town did for two
hundred years, and what you do now with cars. The name appears on the water tower, the paper and the town hall and nowhere in code.

All positions are meters in Godot axes. **The origin is the garage floor at the shutters, in the middle of the front wall.** The building runs back toward -Z.
The shutters face +Z, toward Harbor Road and the sea. +Z is south, +X is east. Standing in the doorway looking out, east is on your *left*.
**The same plan for programs is `native/world/town/plan.json`.** This document explains it; both were written from one source, and a script compared the numbers in the tables below with that file. If you change one, change both.
The script also checked that no plot, building, road or parked car stands in another, that every place the player can visit touches a road or path, and that every line marked "clear" passes over the buildings and the ground. Trees, poles and parked cars were not part of the sight-line test.

## Six rules of the place
1. **The sea is always on the +Z side.** It is how you know where you are. Faces toward it are the rusty ones.
2. **What stands between you and the sea is Rico.** From your door you look straight over Rico's cars at the water. When Rico goes under, the view opens.
3. **Up is honest work, down is trade.** Harbor level: selling. Middle: living. Top: making and storing.
4. **The kind of house tells you who opens the door.** Boxes on a duplex step: leaving town. Tidy bungalow: just bought a newer one. Old house, shed garage: clearing out. Lock-up: put a lot of money into it.
5. **Every address belongs to somebody, for good.** `sellerName` picks the door. Go there twice and it is the same door.
6. **Nothing is there to fill space.** If a plot has no use, it has weeds and a view.

## Plan
One character is 5 m across and 8 m down. North (-Z) is up. The numbers are X along the top and Z on the left.
```
@@PLAN@@
```
`#` road, `=` footpath with steps, `-` railway, `~` sea, `:` breakwater, `*` harbor light, `.` vacant lot, blank is slope, grass and trees.
`G` garage, `V` Valdane Motors, `b` bait shop, `W` car wash, `F` gas, `L` landlord, `P` parts, `k` bakery, `d` driving school, `n` newspaper, `m` cinema, `e` diner,
`p` paint, `s` photo studio, `l` laundromat, `r` bar, `T` town hall, `c` cone yard, `A` auction, `J` junkyard, `X` cannery, `o` overlook, `g` lock-ups, `q` bungalow,
`u` duplex, `O` old house, `t` water tower, `B` body shop, `N` engine shop, `h` cottage, `C` courier, `$` trader pitches, `S` storage, `I` ice works, `Y` farm,
`E` new estates, `H` headland house.

## Roads
Right-hand traffic. Width is curb to curb. Elevation is the crown. Default crossfall is 2% from the crown to both gutters. Total @@TOTAL@@ km. Corners at junctions have a curb radius of 4 m.

@@ROADS@@

Ropewalk Bends, from the top: start (-150, -200, 13). Each corner is a point and the radius that rounds it. The elevation belongs to the middle of the arc.
@@CORNERS@@

End at (-190, 17, -0.25), a crossroads: Slip Lane is straight ahead.
Slip Lane rounds its two corners with 14 m.

Footpaths:
| Path | Center line (x, z, elevation) | Width | How it climbs |
|---|---|---|---|
@@PATHS@@

Both are short cuts past corners a car has to drive round. Curbs 150 mm, dropped to 25 mm at every entrance.

**Caulkers Row now runs on west of Market Street** to x = -104. Before, the cone yard had no road and Back Lane started in the grass.

**Ground between roads.** Level with the road up to z = -32. Behind the garage a 2.5 m stone retaining wall (z = -32, x -14 to 36), then grass rising to the gardens at 6 to 6.6 along Caulkers Row.
From z = -127 a wooded bank climbs to between @@BANK@@ at z = -151, then to Railside, one flat shelf at 13. All free ground is a lattice of @@NPTS@@ heights in `plan.json`. Inside a plot the ground is the plot's floor; under a road it is the road. Where two levels meet with more than 0.6 m between them, a stone wall stands on the edge of the higher one.
Sea level is -3.0. The quay edge is at z = 47 behind Rico, z = 38 at the bait shop, z = 24 round the harbor basin (x -90 to -25) and z = 80 at the cannery. From x = 44 to 176 the seawall at z = 24 drops to a shingle beach that meets the water at z = 36.
The breakwater runs (-92, 80), (-70, 92), (-42, 98), 6 m wide, top at 1.5. The harbor light stands on its end, 9 m tall. The railway lies at z = -209.

## Plots
Building size is width (X) by depth (Z) by height, then its center. "Faces" as `rotation.y`: -Z is 0, -X is 90, +Z is 180, +X is -90. Floor is elevation.
**In**: you can walk in. **Counter**: a door or hatch with a real room 3 m deep behind it. **Front**: full detail on the street sides only. **Open**: a yard. **Far**: seen, never reached.

| Id | Place | X | Z | Floor | Buildings | Faces | Entrance x, z | Build | Stage | Use |
|---|---|---|---|---|---|---|---|---|---|---|
@@TABLE@@

**The garage** is 15.6 m wide (x -7.8 to 7.8) and 10 m deep (z -10 to 0), with three shutters centered at x = -4.4, 0 and 4.4, bays 4.4 m apart and at least 4.0 m clear above them. A two-post lift is 3.5 to 3.7 m wide, so it fits any bay.
Keep the ridge at or below @@RIDGE@@ m: above that it hides Rico's sign from the overlook. If the model has its origin in the middle of the building, place it at (0, 0, -5).
Bay 4 is the annex, x -14.0 to -7.8, "and a showroom window" as the rules say: a lower building with a glass front that appears when `g.bay` is 3. Until then the strip is bare concrete and your scrap.
Cars reach the yard behind on the east side, between the building and your sales row (@@LANE@@ m wide). The paper on day one calls it "the corner garage": the corner is Harbor Road and the Steps.

**Where a seller's car stands** (ids in `plan.json` under `spots`; 2.0 by 4.9, at least 0.9 m clear on both sides, 1% slope or less, a **pale dry pad** so puddles read, and light on it from the south):
@@SPOTS@@

If two live ads share a name, the second car stands in the second spot, right beside the first. Every seller has one address, one door, and these two spots; `plan.json` lists them by `sellerName`.

| Seller | Address | Door x, z | Car x, z | Second car x, z |
|---|---|---|---|---|
@@SELLERS@@

## The test loop
Clockwise from the garage: **at every junction you turn right**, 1,190 m, about 95 seconds at 45 km/h. Each test in `CHECKS` has its stretch. The numbers are estimates from simple motion, not from the game's car.

| From start | Where | Test | Why it works |
|---|---|---|---|
@@LOOP@@

By Harbor Road instead of Slip Lane, take 16 m off. Between the stop line and the hill, and at the bottom of the hill, the missing 10 to 12 m are the junctions. From an address on Caulkers Row join at Customs Hill.

## What you see from the garage door
Straight out, 22 m away: Rico's front row, flags no higher than 3.5 m, then open water.
| From | To | Distance | Result |
|---|---|---|---|
| Any of the three shutters | Harbor light (-42, 98), 23° right of straight ahead | 106 m | Clear. Keep Rico's plot west of x = -5 below 3.5 m |
| Doorway | Rico's office and its sign (16, 32), 27° left | 35 m | Clear, 0.6 m letters |
| Apron | Headland house, far left | 197 m | Clear. Nothing taller than a railing on the beach side, x 44 to 176 |
| Apron | Gas canopy; landlord's upper window | 102; 150 m | Clear, over the canopy |
| Apron | Diner sign, far right | 42 m | Clear |
| Apron | Water tower | 227 m | **Blocked by your own roof.** You see it from Rico's side of the road |
| Road at x = -28 | Town hall clock | 128 m | Clear, with little to spare. The vacant lot stays empty, the shops on the east side of Market Street stay at the heights in the table, and the center of the clock is 15.5 m above the town hall floor |
| Overlook | Harbor light, Rico's sign over your roof | 163; 101 m | Clear |
| Top of Market Street, top of the Steps, Customs Hill | The sea | | Clear, over the quay and between the roofs |
| Auction gate | Your own sign | 131 m | Blocked by the diner |

**Landmarks, near to far:** Rico's sign, the diner sign, the harbor light, the clock, the water tower, the headland house. Aim for two from every street; only the lines above were tested.

## What each route shows
- **To Rico (22 m).** Eight seconds. You are seen coming. That is the point.
- **Up the Steps (@@W2@@ m to No. 2).** Washing, back gardens, the roof of your own garage from above, then a quiet street with sea at the end of every gap.
- **Up Market Street (@@WB@@ m to Nadia Brandt by Back Lane).** Shops step up the hill, the clock grows, the bar's side door, then trees and an engine on a stand getting louder.
- **West to the auction (145 m).** The basin with two boats that still work and five that do not. The fish hall, too grand for what it does.
- **East by car.** Beach on the right, the only place with nothing to buy. Drivers and lovers park here.
- **Farthest door:** Top Farm, about @@WF@@ m on foot, a bit over three minutes, or under a minute by car.

## Plants, poles and wires
Wind comes off the sea from the southwest, so every tree leans northeast and is bare on the seaward side.
| What | Where | Why |
|---|---|---|
| Beach grass, sea kale | Seawall foot, z 24 to 30 | Marks the edge without hiding water |
| Buddleia, brambles | Cannery, rail fence, gutters of the ice works | Grows where nobody works |
| Weeds in joints | Along walls and fences, never in wheel paths | Feet and tires kill it |
| Clipped hedges, 1.1 m | Bungalow fronts | You still see the car |
| Wind-bent pines | Bank z -128 to -150, inside the Bends | Hide the shelf above; close the view so the straight opens |
| Four street trees | East side of Market Street, above z = -40 | Low, so the clock stays visible |
| Nothing | Your apron, Rico's front, car marks | Puddles, reflections, sight lines |

Wood poles stand on the garage side of Harbor Road every 40 m, but **none between x = -15 and 36**; that span is 54 m and the wires sag across your roof line. They run up the west side of Market Street, the north side of Caulkers Row and Railside.
Every second pole has a sodium lamp at 7.5 m. Steel lamp posts at x = -26 and 27 on the sea side light Rico's corners. Each building in use has a wire to it. Dead ones have a cut stub.

## Traffic and people
- **Cars** are the thirteen models of the game, so players learn shapes on the street. At most 6 moving, 3 in view, 14 parked. One bus, one courier van, one garbage truck.
- Routes: through traffic along Harbor Road between both map edges; the loop, clockwise; Harbor Road, Market Street, Caulkers Row, Customs Hill and back. Speed 40 km/h, 25 in the Bends. They stop for you and use the horn after two seconds.
- **People**, at most 14 by day: Steps to bus shelter to diner; Market Street up one side, down the other; bait shop to quay railing; smokers behind the body shop. Nobody walks Slip Lane or Railside. That makes them good for shouting engines.
- A buyer is seen before they speak: arrives by their own route (table below), stops at the car first, then looks for you.

## Time, day and night
**The sun shows hours used.** 08:00 plus `g.used`. Walking and driving are free; the clock moves when you knock (2 h), cross to Rico (1 h), enter the auction (3 h), see a buyer or hand over an order (1 h), or work. Then the light glides for about four seconds.
This keeps the rule that nothing punishes you for thinking, and lets the town be walked for its own sake.

| Time | What changes |
|---|---|
| Before 08:00 | Bakery and newspaper lit, paper on your mat |
| 08:00 | School car out, vans at the parts store, Rico washes cars |
| 12:00 | Diner full, body shop quiet |
| 17:00 | Drivers at the gas station, light down the length of Harbor Road, last buyers |
| 18:00 on | Lamps come on one by one from the west. Shops dark but diner, bar, gas. Your open shutter is the brightest thing on the street |
| Night | From the apron, count: harbor light (one flash every 6 s), Rico's bulbs, gas canopy, landlord's window, the glass room on the headland. The rest is dark |

One day in four is overcast, one in eight it rains (calls). Rain fills the potholes and finds the screen seals.

## How places change
| When | What you see |
|---|---|
| `g.bay` 0, 1, 2, 3 | Shutters 2 and 3 open one by one. Closed ones have the last tenant's name under your paint. Bay 4 is the annex with the showroom window |
| `RANKS` | Your sign: none, chalk, hand-painted board, cut letters, light box. Cars for sale on gravel, then on swept concrete with lamps |
| `g.ownsLot` | Landlord's window dark for good, the brass plate gone from your wall. The whole front painted in one color, first time in the game |
| `g.rep` over 65 | Uncles nod from the diner, a bakery bag on your step. Under 20: people cross the road |
| `g.rival` not arrived | The lot is empty: chain, puddles, a faded sign of the last dealer |
| `heat` 20, 50 | Rico's flags face you, then a banner naming your prices |
| `ends`, `shut` | Prices on every windshield, then an empty lot, a chain, and open sea for a week |
| Orders done | Bakery van, school car or courier van on the street is **the one you sold**, in its color, with the rust you left |
| Weeks | The estates grow a roof every seven days |

The news line always shows somewhere: gas board up nine cents; contractors at the estates; a "School Monday" banner at the Steps; the film on the marquee; "Old metal wanted" at the auction; an insurance poster at the bus stop; a salt truck on Harbor Road; a line outside the town hall for tax refunds; on a day without news, somebody on a bench with the crossword.

## Who is where
Family links are ours, taken from surnames that already match in the rules. Pronouns stay "they" unless the lead decides otherwise.
| Who | Place |
|---|---|
| **Leaving town:** Dana Okafor, Milo Petrescu, Priya Raman, Jules Haddad | Caulkers Row 5, 7, 6, 8. Rental truck, boxes on the step |
| **Clearing out a garage:** Ines Kowalczyk, Tomas Bright, Ruth Adeyemi, Oskar Lind | Nos. 2, 4, 10, 12. The first car in the first paper is always at one of these four |
| **Bought a newer one:** Carla Benning, Hugh Sato, Amira Nassar, Pat Lindqvist | Nos. 1, 3, 9, 11. The beige new one is in the carport |
| **Put money into it:** Dex Moreau, Kiki Tanaka, Bram Solberg, Nico Ferrante | Lock-ups 1, 3, 5, 7. Music from the open door. The even doors stay shut |
| **Traders:** Rhea Stanton, Bev Costigan, Len Marchetti, Sol Abramian | Railside Pitches 1 to 4 |
| **In the barn:** Walt Hennigan, Greta Moss, Eli Yoder, Svea Dahl | Top Farm, doors 1 to 4. A dog, chickens |
| **Rico Valdane** | Valdane Motors. At the auction: front row, facing you. As a buyer: walks over |
| **Students:** Theo Marsh, Lina Farouk, Sam Oduya, Bea Novak | Flats over the laundromat. Come by bus or down the Steps |
| **Families:** Noor Bakker, Greg Tillman, Yusra Demir, Anneke Vos | New estates. Arrive in one tired car, everybody gets out |
| **With an uncle:** Marta and Joe, Dev and Raj, Hana and Emil, Chris and Stan | The uncles have the window table at the diner. They watch your yard all day |
| **Drivers:** Remy Laurent, Tess Okonkwo, Hiro Matsuda, Zane Whitlock | Gas station after five. Heard on Railside before they arrive |
| **Working people:** Bo Lindgren, Marisol Vega, Finn Gallagher, Abdi Warsame | Parts store at eight, the estates by day |
| **Flippers:** Jo Tremblay, Vic Sandoval, Cass Merriweather | Storage units 11, 14, 19, and the back row at every auction |
| **Collectors:** Augustin Vale, Philippa Thorne, Kenji Arakawa | From out of town, in a dark Kanzler with a driver. Guests at the headland house |
| **Bidders:** Nadia Brandt | Brandt Engines |
| Walt Pruitt | Pruitt Bodywork |
| Cleo Marsh | Corner table at the diner: phone, price list, no view of any car. Related to Theo |
| Teo Varga | Storage unit 6: four cars, none finished |
| **Orders:** Marguerite Osei | Bakery |
| Desmond Achterberg | Driving school, and the cone yard |
| Wren Halloran | Goat shed, Top Farm |
| Imre Falk | Cannery, two film trucks |
| Tamsin Reyes | Courier depot |
| Odd Lindqvist | Carport of No. 11, Pat's place |
| Halina Brandt | The cottage behind Nadia's running engine |
| Kit Moreno | Storage unit 2. Tire marks on the farm track |
| Solveig Tran | Photo studio. The wedding is on the town hall steps |
| August Delacroix | Headland house |
| **Without a name in the rules:** the kid | Bait shop |
| the landlord | Old Customs House |
| the auctioneer; the court clerk; the junkyard owner; counter staff for parts, paint, gas | Their own counters |

## Build order
**Stage 1: what the door sees.** Apron, Harbor Road x -60 to 60, Rico's lot, seawall and sea, harbor light, bait shop, vacant lot, the Steps, No. 2. Everything else as gray masses at the right height, so sight lines are true from day one.
Good enough when a picture from the workbench through the open shutter looks finished.

**Stage 2: the loop and all three kinds of seller.** All roads and ground, guardrails, poles. The first paper can already hold a house, a trader or a barn (`place` is `street`, `lot` or `barn`), so the game counts as playable only when all three exist. The seller is picked at random from all 24, so all ten houses are in this stage.
House types: bungalow, duplex, old house, once each, then repeated with changes: different paint, porch, garden and curtains. Lock-ups, pitches, Top Farm, gas station, water tower, overlook. The auction yard must be in before day 9.

**Stage 3: the working town.** Parts, paint, junkyard, car wash, body and engine shops, storage, diner, bakery, town hall, landlord. Traffic and people.

**Stage 4: life.** The rest of Market Street, courier, cannery, estates, headland house, night life, news signs, all the changes over time.

If time runs out, stop after stage 3 and leave stage 4 plots as closed shutters with old names on them. That still suits the story. Do not build all plots halfway.

## Building it cheaply
- One wall and window kit (block, brick, render, siding; three window types; two gutters), one roof kit, one road kit, one fence kit. Ten houses are three models with different paint, porch, garden and curtains.
- Budget (in the contract): 900k triangles and 900 draw calls from the apron, 1.4M triangles from Railside, inside the frame budget.
- Big dead buildings are placed to hide things: ice works, storage and fish hall as occluders, the pine bank between shelf and houses. From the garage you see south only, which is the cheapest view in the town and the one players see most.
- All of it can stay loaded. No loading screens between places.

## Not checked, and open
- None of this has been driven or walked in Godot. Speeds and distances are arithmetic.
- The ground was tested as numbers, not as a finished surface. Trees, poles, wires and parked cars can still get in the way of a view. Test with the stage 1 masses.
- The view of the clock from the road passes 0.35 m over the photo studio and 0.58 m over the laundromat. If those shops get taller, raise the tower.
- The invented names had one quick web search and no trademark check.
- Back Lane climbs at 10%, steep for a path. It has a handrail and ribbed concrete.
- Godot 4.8 opens `plan.json` and the front directions come out right, but nothing has been built from it yet.

# Appendix: what other games teach us
From reviews, guides and forums. Lines with a star rest on search summaries because the page would not open. Steam review texts could not be read at all.

| Game | Players like | Players complain | For us |
|---|---|---|---|
| Car Mechanic Simulator 2021 | Clear parts, collecting, convenient interface (1) | "The game of clicks" goes stale after about a dozen cars; a seized bolt is only one more click (1). In expert mode the helping highlight is off, so finding a part becomes screw in, check, unscrew (2). Faster bolts are a skill you buy: 10 to 75% (3*) | A bolt is a decision or it is quick. First bolt of a ring by hand, the rest in one sweep round the ring. A seized one asks: oil and wait, heat, longer bar, or risk rounding it. Speed comes from tools you hold and from knowing this engine. A part you have checked keeps a chalk mark |
| Wrench | True threads and torque, learning real assembly (4*, 5) | Sparse goals: the makers themselves call it a sandbox for now (4*). Cannot teach diagnosis (5) | Real sizes and torque, but every job starts from a symptom. When something will not come off, the thing holding it moves or glints, for example the fuel hose |
| My Summer Car | Pride in a car you built, loose parts everywhere, freedom (6*) | Constant changing of wrenches is the worst part; hidden bolts (7). Tight bolts found loose after loading (8*) | The right socket goes on by itself if you own it. The wrong size only happens when you do not. Save every turn of every bolt and test it |
| Mon Bazou | My Summer Car, but trying to be fun (9*) | Days repeat (9*) | Each morning changes one visible thing in town |
| Jalopy | "Wonderfully tactile" tires and fuel (10) | Carrying three things at a time and walking back is fiddly (10). Bugs, thin content (11*) | A tray and a trolley that hold a whole job. Tools come to the car |
| Pacific Drive | Things done in the world, not in menus; bond with the car; guessing causes from symptoms (12) | Constant repairs are busywork for some (13*) | Paper, phone, notebook and price tags are objects. Small care takes seconds; only interesting repairs take minutes |
| Motor Town | Believable driving, many jobs (14*) | The makers say the 24 by 16 km map has empty spots (14*) | 450 m where each door has a name |
| BeamNG.drive | Cars that behave like connected machines (15*) | No story or purpose of its own (15*) | From below, everything is attached to something. Each drive answers one question |
| Forza Horizon 5 | Car surfaces praised even without ray tracing (16*) | Menus overbearing, too many tiles and pop-ups (17*) | Good reflections from probes and paint, not from costly tricks. Two levels of menu at most. No pop-ups while hands are busy |
| Gran Turismo 7 | The menu is a place; calm, slick presentation (18) | Being sent back to the menu, long talks, feels like a phone app (19*) | Title and hub are your garage. Quiet type, big numbers, one voice line, always skippable |

1 [Gamepressure review](https://www.gamepressure.com/editorials/reviews/car-mechanic-simulator-2021-review/zf46e). 2 [Steam discussion](https://steamcommunity.com/app/1190000/discussions/0/4331979507649051338). 3 [Gamepressure skills guide](https://www.gamepressure.com/car-mechanic-simulator-2021/skills/z4ebf7).
4 [Steam page](https://store.steampowered.com/app/936720/Wrench/). 5 [Jalopnik](https://www.jalopnik.com/2289377/wrench-video-game-teach-how-cars-are-put-together/). 6 [Destructoid](https://www.destructoid.com/reviews/review-my-summer-car/), [SCMP](https://www.scmp.com/culture/arts-entertainment/article/2048901/game-review-my-summer-car-both-infuriating-and-liberating).
7 [Gamepressure guide](https://www.gamepressure.com/my-summer-car/the-basics/z1c80f). 8 Steam discussions. 9 [Wasdland](https://www.wasdland.com/game/mon-bazou-1520370), [PC Gamer](https://www.pcgamer.com/heres-a-game-about-selling-maple-syrup-to-soup-up-your-trashy-car-for-street-racing).
10 [bit-tech](https://bit-tech.net/reviews/gaming/pc/jalopy-review/1/). 11 [TechRaptor](https://techraptor.net/gaming/reviews/jalopy-review-communist-clunker). 12 [Game Developer](https://gamedeveloper.com/business/how-pacific-drive-uses-a-diegetic-ui-to-help-players-fall-in-love-with-a-car-), written from a 2023 demo.
13 [Gaming Age](https://gaming-age.com/2024/03/pacific-drive-review-for-pc-ps5/amp/), Backloggd. 14 [Steam page](https://store.steampowered.com/app/1369670). 15 [Epic Games Store](https://store.epicgames.com/news/beamng-drive-and-the-strange-satisfaction-of-simulated-destruction), BeamNG patch notes, GameGeeker.
16 [Tom's Hardware](https://www.tomshardware.com/features/forza-horizon-5-pc-performance-benchmarks-tested), [Shacknews](https://shacknews.com/article/127668/forza-horizon-5-pc-mod-offers-in-game-ray-tracing) and others in one search. 17 [Kritiqal](https://kritiqal.com/articles/paradise-lost), MobileSyrup, Kotaku. 18 [TechRadar](https://www.techradar.com/reviews/gran-turismo-7). 19 Several reviews quoted in one search, Gamepur, Digital Trends and Upcomer among them.
