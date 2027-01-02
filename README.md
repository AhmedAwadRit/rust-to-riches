# Rust to Riches

Buy damaged cars, find out what is wrong with them, repair them with your own hands, haggle, and sell them for a profit. A first-person game for Windows and Mac, free.

### [Download for Windows](https://github.com/AhmedAwadRit/rust-to-riches/releases/download/demo-0.3.1/RustToRiches-demo-0.3.1-windows.zip)

Demo 0.3.1, a zip of 894 MB. Unpack all of it and start `RustToRiches.exe`. Windows may warn you about an unknown publisher, because the game is not signed: choose **More info**, then **Run anyway**. The first start can take up to two minutes. What is new is on the [release page](https://github.com/AhmedAwadRit/rust-to-riches/releases/tag/demo-0.3.1).

### [Download for Mac](https://github.com/AhmedAwadRit/rust-to-riches/releases/download/demo-0.3.1/RustToRiches-demo-0.3.1-mac.zip)

The same demo for Macs, a zip of 868 MB. It needs macOS 11 or newer on an Intel Mac, and macOS 13 or newer on a Mac with an Apple chip. Unpack it and drag **Rust to Riches** into your Applications folder. The game is not signed by Apple, so macOS stops it the first time: close the message, open **System Settings, Privacy & Security**, scroll down and choose **Open Anyway**. On macOS 12 and older, hold Control, click the game, choose **Open**, and then **Open** once more. The first start takes several minutes, because the graphics have to be prepared for your Mac. On a slow Mac with an Apple chip it can take ten minutes or more, so please let it finish. After that it starts quickly. This version is new: it passed the game's own check on a virtual Mac, but no person has played it on one yet, and Intel Macs are untested.

![A rusty yellow convertible in the garage, the harbor behind it](public/windows/found.webp)

A new career begins with a guided first flip, and **H** says what to do next whenever you are lost. You start with $1,500, a garage with one bay, and a fridge magnet that knows where the filler is.

- **Look before you pay.** Open the hood, crawl underneath, take it for a test drive. Looking costs nothing, and everything you find is a reason to pay less.
- **Click what glows.** The next part lights up blue: click it, watch the screws come out, and put the new one in. Nothing can break. Thirteen cars and four engines come apart piece by piece. If you would rather turn every bolt yourself, there is a setting for that.
- **Measure instead of guessing.** A compression gauge, a multimeter, a stethoscope and a set of ramps tell two faults with the same symptom apart.
- **Get the rust out.** Wash, grind, prime and spray. Or spray straight over it and hope it stays hidden until the car is sold.
- **Decide what to tell the buyer.** Honesty lowers the price. A lie may bring them back, or take you to small claims court.
- **Pick any car you like** in the free workshop and take it apart, with every tool and no clock.
- **Outbid Rico** at the auction, take orders, rent more bays, and save up to buy the whole place.

| | |
| --- | --- |
| ![The next part glows blue: click it and it comes off](public/windows/glow.webp) | ![A compression gauge on an engine, with the four readings on a card](public/windows/gauge.webp) |
| ![A seller next to their car on a driveway](public/windows/visit.webp) | ![Haggling with a buyer over the price](public/windows/buyer.webp) |

**You need** Windows 10 or 11 (64 bit), a graphics card with Direct3D 12 and at least 3 GB of video memory (4 is better), and 2 GB of disk space. Or a Mac: an Intel Mac with macOS 11 or newer and a graphics card of its own with 4 GB, or a Mac with an Apple chip and macOS 13 or newer. Keyboard and mouse, or a controller. No account, no internet.

**It is a demo.** Nobody has judged the sounds by ear yet. If something goes wrong, please [say so](https://github.com/AhmedAwadRit/rust-to-riches/issues).

It is made with Godot 4.8 and Blender. The source is in the folder [`native`](https://github.com/AhmedAwadRit/rust-to-riches/tree/native/native) on the branch `native`.

---

# The browser version

This is where the game began: smaller, seen from outside, and playable right away at **https://ahmedawadrit.github.io/rust-to-riches/**. The new game can load your career from there. This branch, `main`, holds its source.

![The garage in the browser version](public/cover.jpg)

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
