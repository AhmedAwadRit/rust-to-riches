# Rust to Riches

A browser game about flipping bad cars. Play it at **https://ahmedawadrit.github.io/rust-to-riches/**

![The garage](public/cover.jpg)

There is also a bigger version for Windows in the making, in first person, where you turn every bolt yourself. [See what it looks like](https://ahmedawadrit.github.io/rust-to-riches/windows/). Its source is on the [`native` branch](https://github.com/AhmedAwadRit/rust-to-riches/tree/native/native).

You have $1,500, one garage bay and a fridge magnet. Buy a damaged car, work out what is wrong with it, fix it (or hide it), and sell it for more than you put in.

## How it plays

The first paper has one car marked as a good first buy, and a short list walks you through your first flip.

- **Find out what you are buying.** Every fault shows up only as symptoms: white smoke, a knock, a puddle. Each check uses up the seller's patience, and one symptom can have several causes.
- **Use what you found.** Proof moves the price. Suspicions can be waved away. Silence sometimes works better than talking.
- **Fix it, or don't.** Rust is on the car itself, pixel by pixel. Wash it, grind it back to metal, prime it and spray it. Or spray straight over the rust, which looks just as good until it bubbles back through.
- **Go to the auction.** From day 9, every five days, four cars go under the hammer and you get 20 minutes to look at all of them. The other bidders each know something: when the bodywork expert quits early, think about the paint. Jump the price to rattle them, or read out a proven fault and watch their limits drop.
- **Watch the lot across the road.** Once you have sold a car, Rico Valdane turns up. Rico buys from the same paper as you, and the car Rico wants is marked a day ahead. Rico paints over the rust and sells it on, so inspect a car first and you will know what is under the paint. Use that to buy it back cheaply, or to answer a buyer who says Rico has one for less. Cross Rico and you get bid against out of spite, which costs Rico money too.
- **Learn the cars.** Thirteen kinds, from a tiny rear-engined runabout to a supercar, and each has three weak spots nobody tells you about. Prove one and it goes in your notebook. After that you know where to look, which cause is likely, and what to bluff about.
- **Take car orders.** Once you have sold a couple, people ask for a particular car. They say what has to be right and what they do not care about: a driving school wants a good clutch, a film crew only needs it to look right from ten feet. Fix what is on the list, leave the rest, and hand it over before the day they named.
- **Decide what to admit.** Buyers run their own checks. What you hide can cost you the sale, your name around town, or a day in small claims court.
- **Pay the rent** every seven days, buy tools and more bays, and save up to buy the whole place.

Drag to look around, scroll or pinch to zoom, and drag on the car to use a tool. The game saves in your browser at the end of each action.

## Run it locally

```
npm install
npm run dev      # http://localhost:5178
npm test         # game rules, economy bots and the rust simulation
npm run build
npm run deploy   # builds and publishes to the gh-pages branch
```

`npm run models` rebuilds the 3D models. It needs Blender 5.2 and Python with Pillow. The finished models are already in the repo, so you only need this to change them.

## Where things are

| Path | What it is |
| --- | --- |
| `src/sim` | The rules: cars, faults, people, haggling, money. No graphics, fully testable |
| `src/surface` | Rust, paint and filler as pixels on the car |
| `src/render` | Three.js scene, cars, people, camera, test-drive road |
| `src/audio` | All sound, generated in the browser. Engines sound like what is wrong with them |
| `src/app.js`, `src/ui/` | Screens and game flow |
| `tools/blender` | Scripts that build every car and place |
| `tests/bots.mjs`, `tools/*-survey.mjs` | Bots and surveys used to balance the economy |
| `docs/DESIGN.md` | Design notes |

Made with Three.js, Vite and Blender. Fonts: Bowlby One and Sofia Sans Semi Condensed (SIL Open Font License).
