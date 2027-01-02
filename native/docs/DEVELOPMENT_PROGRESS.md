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
| 9 | Sellers, buyers, Rico, auction, people in the street | in play. People murmur and say things as text, nobody speaks words |
| 10 | Materials, light, weather | day, night, overcast and rain, with a wet windshield and wipers |
| 11 | Sound, moving things | in play. No person has listened to it yet |
| 12 | Speed, graphics settings | closed. Four presets, measured alone on the quiet PC ([PERFORMANCE_REPORT.md](PERFORMANCE_REPORT.md)). Direct3D 12 instead of Vulkan, which was not stable here ([KNOWN_ISSUES.md](KNOWN_ISSUES.md)) |
| 13 | Independent review | closed. Two rounds; the last one found seven faults, all repaired |
| 14 | Corrections, finished .exe, acceptance | demo 0.1 published on 2026-12-30. It cannot be used in the garage ([KNOWN_ISSUES.md](KNOWN_ISSUES.md)). Version 0.2.1 took keys again, but many repairs still could not be finished in it; most can in 0.2.2, 0.2.3 has the V8 gearbox too, 0.2.4 hangs panels and aligns wheels by hand, and with 0.2.5 no repair is a click any more, 0.2.6 shows what each job adds to the price, and in 0.2.7 a fault matters on the dear cars too (log, 2026-12-31). Publishing it is up to the owner. Open: acceptance by a person |

## Log

**2027-01-02: 0.3.1 is published for Windows and Mac**
- https://github.com/AhmedAwadRit/rust-to-riches/releases/tag/demo-0.3.1 , with the page and the README. The source of it is 856afc8 (the game in it was built from 22fada5; what came after are read-me files).
- On GitHub's virtual Mac both programs passed their check. The first try failed: with the program for Intel the graphics card was lost (`GPU Timeout Error`) when the first car came in. That machine took 805 seconds for a check
  that took 299 with 0.3.0. Nothing in how a car is drawn has changed since 0.3.0, and three later runs on fresh machines passed. So nothing was published from the first try, and the second job passed both.
- Found on the way, and open: **with Metal the first start takes 638 seconds to the title there, 178 with 0.3.0**. See KNOWN_ISSUES.

**2027-01-02, 0.3.1: goals**
- After the first sale the list under the money was gone and nothing said what to aim for. Now there are 15 goals (`play/goals.gd`), from "Sell 3 cars" to "Buy the whole building". They show you the town one thing after the other:
  tools, orders, a second bay, the auction, Rico. Each pays once. The next three stand under the money, the first with a word about how; not at a seller's, not while you work. All of them: Goals in the pause menu.
- They read what the rules count already. Only two things are counted anew, in `Game.extra.goals`: cars won at the auction and cars bought before Rico. A career from before has what it did ticked off, without money.
- Off with the setting "Goals on the screen". Not in the free workshop. `test_goals.gd`; with real keys at the end of `second.gd`.

**2027-01-02, 0.3.1: the free workshop has cars in it**
- It was an empty garage with $250,000 and not a word about what to do. Now it begins with a page of pictures (`ui/screens/pick_car.gd`, `play/playground.gd`): any of the 13 cars, or a surprise,
  with two small things wrong, a long list, or a wreck. A click and you stand next to it, and the hint key goes on from there. With two small things you are told what they are.
- One more car at any time from the pause menu, or with the hint key when none is left. With all four bays taken one goes, and you are asked first. The hint does not send you to the paper there.
- The pictures are taken of the real cars by `tests/play/car_cards.gd`. Again only when a car looks different.
- `test_playground.gd` goes through all 13; with real keys: `second.gd -- keys start=free ad=brute`, and `state=wreck`. The tests that want an empty workshop ask for `{"empty": true}`.

**2027-01-02, 0.3.1: out of money is not out of the game**
- Whoever had no car and no money when the rent was due lost the whole career, and until that night the hint key only said that new ads come in the morning. Now there is a helping hand
  (`play/lifeline.gd`, in the settings under Gameplay, on by default; `test_lifeline.gd`). The rules of the browser game are as they were, it works around them.
- **The landlord waits once.** What is missing is owed, shows in the money book, and comes off the next sale. Still owing when the next rent is due: then a car goes, as before. During the
  lesson the landlord always waits, or the lesson would have no car left.
- **No car, and none in the paper that you can pay for: in the morning somebody has left an old Pico in your bay.** They say what it needs, two small parts that every garage has the tools
  for, and there is enough under the seat to buy them. Mended it brings about as much as a new career starts with, so going broke on purpose gains nothing.
- A career that had already ended opens again when it is loaded. With the helping hand off it ends as it used to, and the last page says how to save it.
- **The hint key no longer asks for a part or a tool you cannot pay for.** It went on about it for ever. Now it says to sell the car as it is and to say so, and it puts back what is off.
- Played with real keys: `second.gd start=broke` from $12 and the rent due tonight to a sold car and the rent paid, and `days.gd only=closed`.

**2027-01-02, 0.3.1: the auction, the phone and Rico, for somebody who sees them for the first time**
- **At the auction, one click on "Look it over" looks everywhere**, as at a seller's, and comes back to the list, which then says what the car is worth to you. The hint key goes on when you
  stopped halfway. Lit are the next car you have not seen, then "Bid on it" at the one with the most in it, and "Let it go" as soon as the price is above what it is worth.
- **What is lit is never the bad choice.** An order lights up when you can get such a car with your money, and says so: in the garage, in the paper for that price, or not today, and then you
  can wait. "Hand over" is not lit while the list has a red line. When a buyer finds something that you can prove is harmless, that free answer comes first. Enter does what is lit
  (`test_money.gd`).
- **The eyes walk round the car.** Between two looks the camera flew in a straight line, through the seats or the seller's sweater. Now it goes round the nose or the tail, gets in by the door
  and out the same way, keeps clear of people, and goes from one look to the next without going back to you each time (`LookOver.around`, `test_simple.gd`).
- At Rico's a flag hung in front of the face you talk to. Rico stands on the other side of the car, and the camera steps aside when something is in between (`Bargain._in_sight`).

**2027-01-01, 0.3.1: the second car**
- The first car has a lesson, the second has not. A test now plays it from the ad to the sale with the hint key and plain clicks (`tests/play/second.gd`), and what follows is what its
  pictures showed.
- **A buyer who had found something could not be answered.** After "Take something off for it" the two answers stayed on the screen for ever, with no price, no "Walk away", and Escape did
  nothing. `Facts.talk` left `raised` out once it was answered, and `Screen.refresh` keeps what nobody takes back. 0.3.0 has the same lines. No test saw it: they all answered by calling
  the rules, not by clicking what is there. `test_money.gd`, `test_an_answered_question_goes_away`.
- The card, the sign in the window and the buyers speak of the same price now: what the car brings when you tell people what you know. Before, the card said $2,555 and the sign $800. At a
  seller's the card is a sum that adds up: put right it sells for, less repairs, less your work, is the most to pay.
- A car that is worth less than a third of its price is not haggled over: the hint says to leave it and go home. In the talk, the lit button never offers more than the car is worth to
  you, and a red line says when their price would lose you money.
- The hint buys a tool that pays for itself with this one car: a dent puller, or the tester that tells you why it smokes. "Not now" is an answer: it does not ask again that day. Repairs
  that cost more than they bring are left out, unless somebody ordered the car.
- **One press of the hint key looks everywhere.** At a seller's it walks round, opens the hood, checks the wheels, sits inside, starts the engine and looks underneath, one after the other,
  and ends with the card. A click hurries a look along, Escape ends it (`Viewing.look_on`). Until now the hint never told anybody to start the engine before they bought. In the garage
  the same press looks whether a repair worked; one look is enough, nobody has to go out on the road as well.
- Found under a lid, mended while it is open: the new part is offered before the lid goes back on. Before, it went on and came off again. "Not now" counts here too, and closes the car up.
- The hint key opens the sale, and starts the talk when you stand next to the seller. The mark shows the next dent. A car that did not sell overnight says why, if its price is the reason.
- On a test drive one line at a time says what to do, with how far you are. `town_drive.gd -- <folder> hints` does as it says and is done after 124 m. The hood shuts when you sit down to drive.
- One press of the hint key gives one message: the older ones go. Nobody stands in front of the lens any more in the picture of the car as it left.

**2027-01-01, 0.3.1: the last jobs, and a hint key that begins them**
- Welding, wheel alignment, a crooked panel, a bent frame and the five instruments wait for one click a step: "Click here" stands at the place, the hands know how, and then it waits
  again (`Meters._may`, `MeterJob.beat`). A weld is nine clicks, an alignment seven, a compression test six. Since 0.3.0 they had run by themselves without a click, whatever the
  settings said: `gameplay/assist` became a word, and every word counts as yes. With "Hold to turn" and "Turn it yourself" you do them by hand again.
- Next to your own car the hint key does not only say what comes next, it begins it: looks under the car, opens the hood at the right part, puts it on stands, buys the tool or the
  part after asking, starts the weld (`Shop._do_it`). For the test drive it sets you behind the wheel. At a seller's it takes the next look. Driving, selling and sleeping stay your own.
- What glows shines faintly through whatever stands in front of it (`mech/through.gdshader`), also while the view is still on its way. What does not glow has a name under the mouse and
  no "Unscrew it" any more. Measured on five cars, at rest: in 94 of 100 steps or more a good part of what glows is in plain sight (`test_simple.gd`, `_in_sight`).
- After the jack you stand at the wheel you go on with. Before, the view flew close over the hood to the other side.
- Bargaining: their number has a button of its own ("Pay $1,180", "Take $1,800"). Before, you had to drag your marker exactly onto it to agree. A line says what the things you found are
  for. In the lesson the full price is refused once, because the lesson is that you can pay less.
- While a job runs, the list of keys shows the keys of the job and not those of walking, and the blue mark of the washer is gone.
- Proof: `fix.gd -- keys how=simple car=pico fix=sloppyFit,alignment,frameRot,bentFrame`, the same with the five instruments, and `fix=hints`: a car with three faults and rust,
  repaired with the hint key and one button.

**2027-01-01, 0.3.1: one voice at a time**
- The whole lesson was looked at once more, picture by picture, as somebody who has never played. It has 37 steps with one button for everything instead of 45: running, crouching,
  the flashlight and the menu are said along the way, filler and sanding are left to the handbook. A lesson saved at one of the old steps goes on at the next one (`Tutorial.ONCE`).
- While the lesson talks, nobody else does: no tips, no list for the test drive (`Viewing.tip`, `_drive_note`). "Nothing wrong there." is the whole sentence now.
- Messages that had their time go away when a screen opens. They used to lie on the prices of the clipboard.
- Paint works like the engine: the hint key puts the right tool in your hand, the next one follows when it is done, a blue mark shows the next spot, and what you work on has nothing
  written over it (`Shop._lead_the_hand`, `_show_spot`). Proof: `fix.gd -- keys how=simple car=pico fix=paint`.

**2027-01-01, after 0.3.0: click what glows**
- The user played 0.3.0 and got stuck in the first repair, at the lid of the air cleaner: bare hands drew nothing, a screw ran out too fast to be seen turning, moving the mouse
  the wrong way did nothing and said nothing, and taking the lid in the hand again sent the guide round in circles. "It makes it as if you have to have a degree in engineering."
- New standard for working on a car, `mech/simple_hands.gd`: the part that comes next glows blue, one click takes it off or puts it back. The view goes close, every screw turns
  slowly with an arrow round it, the right tool is there by itself, and nothing can break. Buying the part or the tool, the jack and the hoist are one click too. Sets (spark plugs,
  pistons) are bought and changed in one go. The first repair went from 14 steps to 6 clicks. The ways of before stay in the settings ("Hold to turn", "Turn it yourself").
- Settings files from before (format below 3) get the new standard once.
- Looking at somebody else's car costs no patience and no minutes, at the auction neither (`Game.unhurried`; the rules themselves still count, for the comparison with the browser
  game). Each look takes two to three seconds, half of what it was.
- Proof: `tests/play/test_simple.gd` does every repair on all four engines and on the mid-engined Cuneo by clicking alone, and fails as soon as a step comes twice.
  `first_flip.gd -- keys clumsy=3` and `fix.gd -- keys how=simple clumsy=3` play like somebody who has never played: beside it, wrong keys, the wheel, walking away and back.
- OpenGL draws plainer light and a soft patch under each car (`play/car_shade.gd`) instead of shadows from every lamp: 15 to 22 ms a frame where it took 69 to 86 ms.
- Not published yet.

**2027-01-01, after 0.3.0: the hint key knows the business**
- Found with a new robot, `tests/play/told.gd`: a beginner who only ever does what the hint key says, for 25 days. It prints every hint and fails when one leads round in circles.
- New in `play/guide.gd`: cars that somebody ordered, letters, the auction, room for another car, the rent, one more bay. Before a car goes to whoever ordered it, every line of their
  list is looked at, and what they would send it back for is put right first. Two repairs get one test drive, at the end.
- A hint for a wheel or for something under the car no longer says to open the hood. On stands, a wheel and the underside are places to begin (`Shop._works_at`).
- `SimPlay.worth` says what a repair brings once the rest is done as well. The sale screen uses it: on a wreck the plain difference was next to nothing and told people not to bother.
- When a customer sends a car back you now know of what they found.
- Not published yet.

**2027-01-01, macOS 12.7.6 on an Intel Mac**
- Wanted for a 16-inch MacBook Pro of 2019 (Intel, Radeon Pro 5500M). The published 0.3.0 fits: its program for Intel asks for macOS 11, only the one for Apple chips for macOS 13.
- Its Intel program passed the check on GitHub's virtual Mac at about 60 pictures a second (Low, 1024 x 768), and the pictures are right. With OpenGL it passes as well.
  It has not been started on the real MacBook yet.
- After 0.3.0, not published: **on an Intel Mac the game looks at its own picture first.** Torn, it starts itself again with OpenGL, keeps that and says so. Two starts that break off
  before the title lead there too, and the settings offer both ways. Tried on GitHub's virtual Mac with the program for Intel: 19 % of the picture wrong, noticed 8 seconds after the
  first sign of life, back with OpenGL, "all good", pictures right. The second start goes straight to OpenGL. With a right picture it stays with the full graphics.

**2027-01-01, version 0.3.0: knowing what to do**
- Asked for after the owner had played 0.2.7 and did not find out how to play it.
- Published for Windows and Mac on 2027-01-01: https://github.com/AhmedAwadRit/rust-to-riches/releases/tag/demo-0.3.0 . On GitHub's virtual Mac it passed its own check at about 60 pictures
  a second (Low, 1024 x 768); the title took three minutes there.
- New parts: `play/tutorial.gd` (Your first flip, 13 stages), `play/guide.gd` (the one place that knows the next step, for the hint key, the lesson and the marks),
  `play/lessons.gd` and `play/toolkit.gd` (which tools are owned, and how a new one is taught), `play/legend.gd` (keys at the bottom right), `ui/hud_marks.gd`,
  `play/chatter.gd`, `play/punch.gd`, `people/tumble.gd`.
- Working on your own cars costs no business hours (`Game.untimed`). The practice garage is a career of its own that is never saved over yours (`Game.practice`).
- Tests: `test_guide`, `test_money`, `test_body_counts`, `test_hud_always`, `test_hud_loading`, `test_doors`, `test_chatter`, `test_punch`, and `tests/play/first_flip.gd`, which plays
  the first flip with real keys. Tests and tools keep their careers and settings in files of their own now.
- The whole first flip was played from the first step to free play with real keys, and the painting half of it once more in a window, with real paint.
  That found a bolt that snapped on a beginner without an extractor (`Assembly.make_easy`), a marker that pointed at metal nobody can reach (`body_surface.nearest_left`),
  and E putting you back into the seat you had just left.
- Then the same with a controller, which nobody had tried. The lesson could not be finished with one: F1 had no button, Menu opened the pause menu but did not close it, and at the
  engine the smaller socket lay on the button of the parts store. `test_no_button_does_two_things` looks at all of them now.
- The passenger's window opens as well. A door on the right is worked out as the mirror image of one on the left.
- The phone in the office rings in the morning when somebody new wants a certain car (`play/office_phone.gd`). Handbrake and hatch have sounds of their own; those were made long ago and never used.
- Whoever is knocked over in the rain loses the umbrella. It sails off, lies on its rim, and is folded up and opened again (`Umbrellas.Loose`, `test_umbrella`,
  `weather.gd "meet:name|rain|15|2.5|over"`).
- Working on an engine costs the processor 1.9 ms instead of 4.9 ms a picture, see [PERFORMANCE_REPORT.md](PERFORMANCE_REPORT.md).
- Every car you flip is photographed where you found it and when it leaves (`play/album.gd`, `play/photos.gd`). Both pictures are on the page of the sale, all of them in the
  album, and the last eight hang on the board in the office. The pictures lie next to the save, in `<career>_photos`. The camera looks for a place from which nothing is in the way.
- People in the street mention cars you sold, and it is true (`Album.talk`, `ChatterLines` kinds `word_*`). Somebody who was sold a fault has been seen under the hood days before the
  complaint is at the door. Whoever hears of it can ring from the photo board and put it right for 70 percent of the sum and a better name (`SimGame.make_it_right`). The album says how each sale went on.
- **A car in pieces no longer starts, drives or sells.** Without a battery the key only clicks, without a spark plug it turns over and does not catch, and the game says which part it is.
  Oil and coolant are work now: the drain pan goes under the car from the tool wheel, what it catches goes back in for free, what it does not catch is a puddle until the morning and a
  new fill for $22 or $14. The guide asks for it, and a tip comes with the first bolt of a part that is full. Found by listing every function in the game that nobody calls.
- **The last garage is real.** For $26,000 you got a spot on the bare side path, no roof, and no trace of the "showroom window". Now a roof stands on the left wall with two lamps, and bulbs hang over the
  cars for sale and light up at dusk (`world/garage/yard.gd`, models from `art/garage/build_yard.py`). The lit row brings usually one more buyer a car (`SimGame.end_day(g, rust, more)`; the rules' own numbers and names
  stay as the golden tests have them). `tests/play/test_yard.gd`: dry under the roof, room to drive in and out.
- **Careless work follows the car.** Bolts you left loose used to be forgotten with the sale. Now the game names them and asks before the car goes out, and if you sell it anyway the new
  owner comes back about "a dying starter motor, from your own repair" (`Shop.will_come_undone`, `SimGame.sell`, `h.loose`).
- A half-finished job is as you left it after loading, on all 13 cars: up to 166 parts off, bolts half out, on stands. New is that hoods, doors and windows stay open as well.
  `tests/play/keep.gd` takes the cars apart, loads twice and compares; its pictures showed that **a bay you had bought was still full of the last tenant's boats**, with your car in them.
- **Every start of the game made your cars rustier**, found with `career.gd`, which now compares a whole career before and after loading. A car of yours carries the word "native" in
  `body.map`, and the paint took that for a car from the browser game: it made the car anew from its numbers and put your saved work on top of it. A save says now what the car
  was made from (`found` in `BodySurface.save`), and for older ones the better of both ways is taken. `tests/play/test_paint_kept.gd`.

**2027-01-01, the Mac version**
- Demo 0.2.7 for Windows was published on 2026-12-31: https://github.com/AhmedAwadRit/rust-to-riches/releases/tag/demo-0.2.7
- The game runs on a Mac with an Apple chip, on Metal. On a virtual Mac with three cores it passed its own check at about 60 pictures a second with full graphics (Low, 1024 x 768).
  The title takes three to four minutes there the first time. The Mac parts are in `tools/mac`, how to use them in [HANDOVER.md](HANDOVER.md).
- **It stood still while loading.** Files and shaders wait for the same threads, and with three cores none was left for the shaders. At most half of the threads load now.
- **It crashed while loading.** For the shape of a fuel flap the game asked the graphics card for the mesh. A card that is busy making shaders did not answer in time ("timeout
  waiting for fence"), the engine went on with an unfinished copy, asked for minus four bytes of memory and was gone. No car makes a shape in the running game any more
  (`Shapes.made`, `tests/play/test_shapes_ready.gd`).
- Shapes that fit exactly are worse. The engine's own are one to three centimeters too big and close the gaps between the panels. With exact ones the eyes went past the edge of the hood
  and E did nothing. The finished game's check noticed, no test did.

**2026-12-31, around midnight**
- **Whole careers played by simulated people with different habits**, on the rules alone, 24 careers of 90 days for each habit. They are careful in ways a person is not, so only
  compare them with each other. Whoever puts cars right and is honest never goes broke, not even a beginner who looks three times and pays too much. Whoever sells every car
  as it stands goes broke around the fourth week. That is meant to be so, and since 0.2.6 the game says it.
- **From the middle of a career on it did not matter what was wrong with a car.** An average fault took 14 percent off a Pico and 2 percent off a Cuneo, because it went by the price
  of the parts alone. Now it grows with what the car is worth and takes 5 to 14 percent (`SimCar.stakes`, `test_a_fault_matters_on_dear_cars_too`). It works in both directions: more to win at the
  table and in the workshop, more to pay back for a fault you kept quiet about. This is the second rule that differs from the browser game on purpose, see `CHANGED` in `make_golden.mjs`.
- Looking pays: somebody who buys without looking pays back about $2,200 for each car sold, somebody who tries everything about $340.
- **Growing too early ruins people who keep faults quiet.** Of 24 careers, 1 went broke without any upgrades, 12 with more bays, 9 with tools and 19 with both: the money is gone when the
  refunds come. Honest people survive it, but it slows them down for the first month. The garage page now says what a bigger place leaves you for cars and the next rent.
- Not solved: the tools for finding faults hardly pay for themselves. With all five as a gift the simulated player was no richer after 60 days than without, within the spread of 20 careers.

**2026-12-31, close to midnight**
- **Repairs pay now, and the game says so.** Measured on 163 cars a new career could afford, before the change below: a car sold as it stands loses about $250 on average, one put right makes about $1,700.
  The rules were sound, but nobody was told: the first car brought $930 untouched, and the sale screen only said what being honest costs.
  The sale screen now lists the work that would raise the price, with time, parts and what it adds (`SimPlay.work_left`), only from what you have found out. The first-flip list names the best job.
- **The last repair made a car worth less, also in the browser game.** Buyers trust somebody who admits a flaw, and that went away with the last flaw (192 of 300 cars, up to $500 less).
  A repair counts for that too now. `make_golden.mjs` puts this one rule into a copy of the browser rules first, so all the rest is still compared step by step (18,509 steps).
- The receipt after a sale says what the work you left undone would have added, if it would have paid. The clipboard names the looks that turned up nothing in one line.
- A list with more to read below its last button can be read to the end with keys and stick (`Screen.read_on`).

**2026-12-31, late night**
- **The last two one-click repairs are done by hand.** *Weld a rotten rail*: up on the ramps, grind both holes bright, put a plate over each, weld round it with the mask down, spray
  sealer over it. The plates stay on the car. *Pull a bent frame*: a clamp on the rail, a chain to a tower, pump until the needle is a little past zero, hammer the crease while the chain is
  tight, open the valve and read what is left. If you only pump, it springs back.
- **A fault in every job on the ramps, also in 0.2.4:** whoever still held the button while the car rolled down again sent it back up, and the job set itself up a second time.
- **The tool wheel on a slow PC:** below 20 pictures a second it counted held time too slowly, took a hold for a tap and stayed open instead of handing over the tool
  (`tests/play/test_tool_wheel.gd`).
- Tested on all 13 cars (`test_set_right_on_every_car` with `RTR_ALL=1`), and played with real keys and a controller (`tests/play/fix.gd`, `fix=frameRot,bentFrame`).

**2026-12-31, night**
- **Two more repairs by hand.** *Hang a panel*: undo the two bolts of the crooked hood or fender, shut the hood, lever the gap even to half a millimeter at
  both ends (one end moves the other), do the bolts up. *Wheel alignment*: up on the ramps, under the car with a gauge, free the lock nut, turn the tie rod until the
  needle is in the green, both sides. Until then the alignment was a click, and the crooked panel could not be repaired at all, although the browser game could.
- On a car with a bent frame neither comes right: the panel springs back, the thread of the tie rod ends too early. That is how you find out about the frame,
  and you pay nothing for the part.
- Tested on all 13 cars with a sound and a bent frame (`test_set_right_on_every_car`, all of them with `RTR_ALL=1`), and played with real keys and a controller (`tests/play/fix.gd`, `fix=bentFrame>alignment`).

**2026-12-31, evening**
- **The repairs inside the V8, the straight-six and the two-cylinder played from start to finish**, with real keys. Until then that was only done on the
  four-cylinder. It found:
  - The gearbox of a V8 weighs 41 kg, one more than a person lifts, and the game asked for a hoist that nothing in the game ever hooks up. So the Hauler, the
    Brute, the Cuneo and the Kanzler could never get a new clutch, synchromesh or rear main seal by hand. The check of the part lists had not noticed, because it
    switched that hoist on for itself. Now the floor jack lets heavy parts down when the car is on stands, and `test_every_repair_is_possible_with_the_car_on_stands_or_the_engine_out`
    takes all 13 cars apart with nothing switched on.
  - Ignition leads, thin hoses and the remains of a gasket had to be hit to about 3 pixels. What you can pull or scrape off right now wins within 12 pixels
    over what is stuck behind it.
  - Whoever walked against the gap between the drain pan and the jack stand in the garage stopped dead. The pan lies 40 cm further away now.
  - Choosing the view for the next step takes a quarter to a third less time, with the same view for all 190 parts compared.
  - "The ignition leads is in the way", and three more sentences like it.
- git had left 4 GB of temporary files in this folder ([HANDOVER.md](HANDOVER.md)).

**2026-12-31, midday and afternoon**
- **Every repair played from start to finish for the first time**, with real keys and with a controller: buy the part, raise the car, unbolt what is in the way,
  fit the new one, tighten, put everything back (`tests/play/fix.gd`). Until then only the rules of a repair had been tested. That found all of this:
  - Work on the engine began under a shut hood, and what is under a shut hood is not drawn: an empty engine bay. Lids over the part, over its bolts and over
    what comes off before it open by themselves now.
  - The jack did not go high enough for the stands under the Cuneo and the Goshawk. Neither car could be raised at all.
  - The first look often showed the carpet, a fender or the wrong side. Now it looks for the side from which the first step can be seen.
  - Rusted bolts could be a dead end: rounded ones, screws that nothing held, and hub nuts of 27 mm, a size no socket set had. Every kind of bolt on every car
    now comes out one way or another, however rusted (`test_no_bolt_is_a_dead_end`).
  - The warning about dirt on a new gasket came after the gasket was spoiled. Now it comes before, with the brush ready in your hand.
  - With the head on the bench, the hand took the ignition leads instead of the valve that belongs into it.
  - The front shocks of the Cuneo grew through the paint of the fenders as soon as its wheels hung.
  - A hard crash when the car under the jack disappeared.
  - The clamp of a rattling heat shield could not be bought anywhere, although it scares buyers away. It is in the catalog now.
- **The days between the repairs are played with real keys too** (`tests/play/days.gd`): an order, the auction, Rico across the road, letters, nights,
  the engine on the hoist, saving and loading.
  - At the auction the light of a controller jumped from "Bid" to "Let it go" as soon as you had the highest bid, and it stayed there when somebody outbid
    you. One more press gave the car away. It stays on the bid now.
  - Under the hoods at the auction and at a seller's there was nothing until you had paid for a look, so the gaze fell through to the road. The engine is there
    from the start.
  - In the parts catalog the list jumped back up while you turned the wheel.
- Sentences about parts of which there are several are right: "The wishbones are loose. Pull them out."
- **Q, or a press on the right stick, shows what comes next:** what is not tight yet, what goes back on, or the first thing in the way of what waits on the shelf.
  The repair test does nothing but what this key says, so it is known to lead to the end.
- **Bolts you cannot see glow through the metal** once you are at work on their part, and your hand finds them there.
- W, A, S and D, or the left stick, move the view along the car while you work.
- The list of keys stands on the left, no longer over the part in your hand.
- **The view goes round the car, never through it.** It used to fly in a straight line to the next part, through doors, seats and the engine. It now travels
  like somebody who walks round, over the hood or past the corner, and backs out of a wheel arch before it turns away (`mech/view_route.gd`, tested on all 13 cars
  with 146 ways in `tests/mech/route.gd`). Whoever turned "Reduced motion" on is simply there.
- The spray gun could not be picked for a car in its first color. Nobody could paint such a car.
- Grinder, filler, sander, primer and polisher reach 2 m, and "Step closer." says why nothing happens beyond that. They used to do nothing without a word.
- A new part that you fit yourself is never a dud. Three in a hundred were, which looked like a mistake of your own. Scrap parts keep the risk they announce.
- Dirt spoiled a gasket a little before the game warned about it. Warning and damage now begin at the same amount.
- Small things that are due, such as valve stem seals, are found by the hand a few pixels around the pointer.
- A tap on the toolbox key opened the toolbox and closed it at once when the picture stalled for a third of a second meanwhile, as it does the first time.
- **Faster where it matters** ([PERFORMANCE_REPORT.md](PERFORMANCE_REPORT.md)): 400 MB less video memory, and the game keeps itself at 60 pictures a second.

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
