# Rust to Riches for Windows

Buy damaged cars, find out what is wrong with them, repair them by hand, haggle, and sell them for a profit. In first person, in a garage and a small harbor
town. Made with Godot 4.8 and Blender 5.2. The browser game this grew out of is in the root of the repository and still runs.

**Play it:** the newest package is on the [releases page](https://github.com/AhmedAwadRit/rust-to-riches/releases).

## What is in it

- Thirteen cars with bodies of their own, four engines, and every bolt that holds them. Raise a car on stands, hang an engine on the hoist, measure compression
  and voltage, torque the head bolts in the right order.
- Faults show up only as signs: a noise, smoke, a puddle, a damp carpet. One sign has several causes, and every test costs the seller's patience.
- Rust and paint live on the car itself. Wash it, grind it to the metal, prime and spray it. Or spray over the rust and hope the buyer does not look.
- A town to drive through: 25 sellers with a home, an auction, a test loop, Rico's lot across the road, people in the street, day and night, rain.
- Careers are saved by themselves. One from the browser game can be brought along.

## Build it

```bash
bash tools/make_exe.sh <mirror folder> <output folder>     # imports, checks, exports, and lets the finished game check itself
```

Needs Godot 4.8 with its Windows export templates (`GODOT` says where) and Python 3. The models are in the repository. Blender is only needed to change them.

## Read on

| | |
|---|---|
| [docs/HANDOVER.md](docs/HANDOVER.md) | Where things are, how to test, what cost us time. Start here |
| [docs/NATIVE_REDEVELOPMENT.md](docs/NATIVE_REDEVELOPMENT.md) | The contract: units, axes, names, folders |
| [docs/DEVELOPMENT_PROGRESS.md](docs/DEVELOPMENT_PROGRESS.md) | What is done and what is not |
| [docs/KNOWN_ISSUES.md](docs/KNOWN_ISSUES.md) | What is wrong today |
| [docs/PERFORMANCE_REPORT.md](docs/PERFORMANCE_REPORT.md) | What a picture costs |
| [docs/ASSET_LICENSES.md](docs/ASSET_LICENSES.md) | Files from outside and their licenses |
