# Known issues

What is wrong or missing in the native game today. Newest state: 2026-12-30.

## Serious

1. **The graphics driver reset twice in long test runs** (`Vulkan device was lost`). Both times several other programs were drawing on the same card and
   the garage used 1.4 GB of video memory. The reflection store is now 460 MB smaller; the indirect-light grid (535 MB) is being made smaller. Not yet proven to be gone:
   needs a long run on a quiet PC.
2. **Too many draw calls close to an engine** (2,973 before the hidden-parts rule). Not measured on a quiet PC yet.
3. **Only one car has its own body.** The other twelve models borrow the Pico's shape.

## Missing

- The town is not in the game, so there are no test drives and sellers stand on a plain concrete slab.
- People are plain figures until the real ones arrive.
- Hands are modeled but not shown while you work.
- Raising the car, so wheels, brakes and exhaust cannot be taken off yet.
- Puddles, steam, car photos in the paper, and the receipt value in the parts catalog (all in the browser game).
- Sounds for wipers, windows and turn signals. Walls do not muffle sound.

## Never checked by a person

- How anything sounds. All sounds are made by calculation and were judged by measurement only.
- A real controller. The buttons are mapped and the screens show them, nobody has held one.
- How long a first career takes and whether it is fun.
