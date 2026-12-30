# Rust to Riches: design

Buy damaged cars, work out what is wrong with them, fix them (or don't), and flip them.

## The idea underneath

A used-car deal is two people with different information. On the way in, the seller
knows more than you. On the way out, you know more than the buyer. Every system in the
game exists to make that gap something you can see, spend and be tempted by.

The game never tells you what is wrong with a car. It shows **symptoms**. You narrow
down the cause, or you gamble.

## The day

Each day has 10 working hours. Everything costs hours, so the real currency is attention.

1. **Listings.** Pick a car from the paper. The ad is written by someone who wants to sell it.
2. **Viewing.** The seller has limited patience, measured in minutes. Every check burns some.
3. **Haggle.** Evidence you found is your ammunition. No evidence, no discount.
4. **Workshop.** Fix what you choose to fix, by hand, on the car.
5. **Sell.** Decide what to admit, set a price, and face buyers who run checks on *you*.

## Signature systems

### Rust is pixels
Every car body has a surface map: one texel is about 1.5 cm. Each texel stores rust,
paint, dirt and filler separately. That gives us, with no special cases:

- Grinding rust off by dragging a tool over the metal.
- Spraying paint straight over rust. It looks perfect. The rust is still under there and
  bubbles back through in a few days.
- Sellers who did the same thing before you arrived. A magnet will not stick to filler.
- Mismatched paint on a crash-repaired panel, which you can spot by eye.

### Evidence stickers
Found something? A day-glo price sticker goes on the car at that spot.

| Sticker | Meaning |
|---|---|
| Yellow | Suspicion. A symptom with more than one possible cause |
| Pink | Proven fault |
| Green | Fixed, or a genuine good point |

In a haggle you play these stickers. Pink ones are hard to argue with. Yellow ones can be
waved away ("that's just condensation, mate").

### Differential diagnosis
Blue smoke is either valve seals (cheap) or piston rings (ruinous). A compression test
tells them apart, costs patience, and needs a tool you may not own yet.

### Honesty is a mechanic
Each known fault you do not fix can be disclosed or hidden when you list the car.
Hidden faults may be found by a buyer mid-deal, or come back days later as a refund demand.
Reputation decides who calls you and how suspicious they arrive.

### The auction
Four cars, 20 shared minutes to look, then live bidding against people who each know one thing.
The rule from haggling still holds: information is the resource. Here it leaks from the crowd.
A bidder's limit drops for the faults they can spot, so an expert quitting early is evidence.
After a car goes to somebody else the game says what was wrong with it, so you learn to read them.
`tools/auction-survey.mjs` checks the prices: guessing should lose money often, looking should pay,
and a private deal argued well should still beat the auction per car.

### The rival
Rico Valdane is a person with a plan you can read, not a random penalty.
- **Announced.** The car Rico wants is marked for a whole day, and two cars you can afford are always left alone.
- **Your knowledge outlives the deal.** Faults you proved stay proved after Rico repaints the car. That makes an
  inspection worth something even when you do not buy: evidence against Rico, and an answer for your own buyers.
- **Remembers.** Taking the marked car, exposing Rico's cars or selling Rico a lemon builds a feud. Straight deals earn tips.
- **Can lose.** The worse the feud, the further past good sense Rico bids against you (up to 1.3 times), from a purse you can see. Overspend enough and the
  lot has a closing sale and shuts for a week.
`tools/rival-survey.mjs` plays with and without Rico: a careful player should end up about as well off either way.

### The notebook
Every model has three weak spots and a few parts that hardly ever fail. The game never says which.
- **Getting better at the game is the reward.** Money buys tools; the notebook is what *you* learned. Each of the three weak
  spots turns up on roughly a third of the cars of that kind, often enough to be worth knowing and never certain.
- **It works at the car, not in a menu.** Notes sit beside the next one you look at, the usual cause is named first on a yellow
  sticker, and once you know all three every check on that model is a minute quicker.
- **It gives you a bluff.** "They all go there" can shift a seller who does not know, once, and costs patience if they do.
  A refusal never tells you the car is fine. It does not work on a room of bidders, who want proof.
- **Buyers know too.** They look harder at the usual trouble and pay a little more for a receipt that says it is done.

### Car orders
A customer wants one kind of car, names what has to be right, and does not mind the rest.
- **It asks a new question.** Not "what is wrong with it?" but "what is wrong with it that matters to them?" Leaving
  things broken is the right move, and which things depends on who is asking. For the film crew, painting over rust is fine.
- **The list shows only what you have found out**, and says what would settle each open line. Nothing on it is a hint.
- **They check their list and nothing else.** Faults you miss get found four times in five. One more try, then they are gone.
- **Paid less than a full repair would fetch** (60 to 72% of a clean one), for far fewer hours. In simulated games a careful
  player who takes every order ends about a fifth better off. More than that and there is no reason to use the lot.
- **A promise.** Miss the day and the deposit goes back, your name suffers, and Rico may sell them one.

### The first week
One new thing at a time, and each hint waits until the thing it explains is on the screen.
- **A car to learn on.** The first paper has one with two honest faults, one of them ambiguous until you take a second
  look. That is the whole game in three clicks: a yellow sticker, another check, a pink one.
- **A list of what comes next** until the first sale. It follows what you have really done, so there is no script to break.
- **Rico waits** for your first sale (day 5 at the earliest, day 10 at the latest). Car orders start on day 7,
  after two sales. The first auction is on day 9.

## Art direction

- **Low-poly models, 32-bit textures.** The cars are from the same decade as 32-bit
  consoles. Nearest-filtered texels, ordered dither, baked light.
- **Cold world, warm rust.** Walls, sky and concrete stay blue-green so rust is the warm
  thing your eye goes looking for. This is a readability rule, not a mood.
- **UI is red-oxide primer and day-glo sticker stock.** The two materials the trade uses:
  one to stop rust, one to shout a price. Colour in the UI always carries a state.

## Progression

$1,500 and one bay, to a showroom. Tools unlock knowledge (better diagnosis), space unlocks
parallel jobs, reputation unlocks better listings. The wedge supercar in the barn is the summit.

## Not doing

- No timers that punish you for thinking. The clock moves when you act. The auction is the one
  exception, and its last call waits longer while you can still bid.
- No fault that cannot be detected by some means.
- No real car brands.
