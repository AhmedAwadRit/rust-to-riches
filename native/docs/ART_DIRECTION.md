# Art direction

For everyone who makes something you can see. **F** marks a fact, with its source number from the end of this page. **C** marks our own call,
which you may argue with. Lengths are meters unless it says mm. Colors are sRGB, 0 to 255 or hex.

## The look
A harbor town that used to have work, on a clear October day in 1994. The sea is on one side of everything. It gives cold light, salt and
wind, and it eats whatever faces it. Inside, a few warm lamps make small islands where people fix things. Shapes are true, edges are soft
from use, and every mark has somebody or something that made it. Nothing is new except what somebody just paid for, and new things look
slightly wrong here. Rust is the warmest color in the world outdoors. Your eye should go looking for it, because so does the player.

## Light
The sun follows hours used, not the wall clock: 08:00 plus the hours you spent (C). Angles are for 44° north in early October, computed.
Godot axes: sea at +Z, east at +X.

| Clock | Sun height | Direction to the sun | Sun | Sky fill | What it does |
|---|---|---|---|---|---|
| 08:00 | 18° | 0.86, 0.30, 0.40 | `#FFD9A8` | `#C4D3E4` | Long light down Harbor Road from the left |
| 10:00 | 35° | 0.50, 0.57, 0.66 | `#FFEFDB` | `#C9D9E8` | The honest hour. Judge paint here |
| 12:00 | 42° | 0, 0.66, 0.75 | `#FFF4E6` | `#CCDCEA` | Straight in through the shutters, 3.6 m deep |
| 15:00 | 27° | -0.70, 0.45, 0.55 | `#FFE9CC` | `#C3D2E2` | Dents and filler show in raking light |
| 17:00 | 8° | -0.96, 0.13, 0.24 | `#FFB56B` | `#A9BBD2` | Shadows 7 times as long as things are tall |
| 18:00 on | set 17:42 | moon 0.4, 0.6, 0.7 | `#8FA6C4` | `#26344A` | Lamps take over |

- Overcast: no sun shadow, sky `#DDE5EE`. Use it on one day in four (C).
- Lamps: tungsten 2,500 to 2,900 K, noon sun 5,000 to 5,400 K, overcast 6,000 to 7,500 K (F1); sodium street lamps about 2,000 K (F2). Eyes adapt,
  so use softened colors (C): tungsten `#FFC58F`, fluorescent `#EAF2E6`, sodium `#FF9A3D`.
- Inside: one fluorescent pair per open bay, one tungsten lamp at the bench, one hand lamp you carry. Front third of a bay is daylight, back third is lamps.
- Really, noon outside is about 130,000 lux (F1) and a workshop a few hundred, eight stops apart. We show **2.5 stops** (C). From the bench, the
  street is bright but the sea still has a horizon. Never more than 5% of a picture pure white.
- Set exposure by hand per zone. Automatic exposure may move it by 0.7 stops at most, over 0.8 seconds.

**Reading small parts** (all C)
1. A fastener differs from what it sits in by 20 L* or more, or it carries a highlight its seat does not have.
2. In the working view a bolt head is at least 20 pixels wide. A 10 mm head at 0.5 m is 19 pixels with the walking camera (60° from top to bottom) and 28 with 42°. Narrow the view to work.
3. With the hand lamp on, less than 15% of the engine bay is darker than L* 10. The lamp comes from above the left shoulder and casts shadows.
4. Outline only what the hand can reach now, in burnt orange, never through metal.
5. Test: make the screenshot gray and quarter size. You can still count the bolts.

## Materials
Metallic is 0 or 1, never between, except where dust or rust is mixed into one texel (F3). Rust is not a metal: metallic 0 (F4).

| Material | Base color | Metallic | Roughness | Notes |
|---|---|---|---|---|
| `paint_body`, cared for | the color, kept in 30..240 (F1) | 0 | 0.5, clear coat 1.0 at 0.08 | Reflection 4% (F1). No glitter you can count |
| `paint_body`, ten years by the sea | 10 to 20% paler | 0 | 0.6, clear coat 0.5 at 0.3 | Roof and hood chalk first. Doors stay glossy |
| `steel_bare`, ground | 192,190,187 (F5) | 1 | 0.25..0.45 | Scratches follow the grinder |
| Chromed tool | 211,216,218 (F5) | 1 | 0.08..0.25 | Rougher where held |
| Rust: fresh, old, scale | 150,85,50 / 105,60,38 / 62,42,34 | 0 | 0.8..0.95 | Old rust is dark. Scale has thickness, 0.5 to 2 mm |
| `cast_iron`, raw | 75..95 gray-brown | 0 | 0.65..0.8 | Machined faces: 170..190, metallic 1, 0.4 |
| `alloy_cast`, sand-cast | 165..185 | 1 | 0.5..0.7 | Grain 0.3 to 0.8 mm, a parting line, draft angles |
| `alloy_machined` | 225..245 (F5: 245) | 1 | 0.2..0.35 | Tool marks. Put it beside cast on the same part |
| `rubber` | 42..53 (F4, F5), old 75 | 0 | 0.7..0.9 | Shiny only where oily or rubbed |
| Wet oil | what is under it, 40% darker | as under | 0.08..0.2 | Runs down, collects at the lowest edge |
| Baked oil and dust | 40,35,30 | 0 | 0.6..0.8 | 1 to 4 mm thick around leaks |
| `concrete_floor` | 110..145, fresh 190 (F5) | 0 | 0.75, wheel paths 0.5 | Joints every 3 to 4 m, cracks start at corners |
| Asphalt | fresh 39, worn 80 (F3) | 0 | 0.85 | Wheel tracks smoother, center oily |
| Brick | 140,87,70 to 148,125,117 (F4, F5) | 0 | 0.9 | Mortar 150..170, set back 4 mm |
| Corrugated steel, zinc | 150..175 | 1 | 0.45..0.65 | Real waves near the player: 76 by 18 mm |
| Corrugated steel, painted | the color, chalky | 0 | 0.6..0.8 | Rust starts at cut ends, screws and the foot |
| `glass` | clear, slight green | 0 | 0..0.05 | Visible 4 mm edge. Dirt is a second layer at 0.4 |

## Wear and dirt, by cause
Before you add a mark, name what made it. No answer, no mark.

| Cause | Where | What you see | Where it never is |
|---|---|---|---|
| Salt wind | Faces toward +Z, and the foot of everything | Rust, chalked paint, white bloom | Leeward sides: those get moss instead |
| Water | Under sills, gutters, screws, hood edges | Streaks straight down from a source | Starting from nowhere |
| Road spray | Behind wheels, lower 0.4 of a car, chassis rails | Fine gray fan, stone chips, rust from inside out | Roof, glass top |
| Feet | Door mat to bench to lift | A polished path, dirt at its edges | Corners: those are dusty |
| Hands | 0.8 to 1.3 high, door edges, drawer fronts | Dark grease, then bare shiny metal | Above 2.0 |
| Oil and heat | Below the leak, downwind of the fan | Wet, then brown crust. Manifolds blue, then red-brown | Above the leak |
| Sun | Roofs, dashboards, sign faces to +Z | Faded, red first | Under eaves, behind stickers |
| Tools and jacks | Bolt heads, sills at jack points, bench edge | Rounded corners, bright nicks | Smooth panel centers |
| Repairs | One panel, one wall patch | A better or worse match of color, new screws beside old | Everywhere at once |

## Shape and detail by distance
One pixel is about 1.1 mm for every meter away (60° view, 1080p). A bevel catches light from about 2 pixels.

| Distance | Smallest useful bevel | Must be real geometry | Normal map is fine for |
|---|---|---|---|
| 0.5 m, hands | 1.5 mm | Bolt heads and washers, clamps, ribs, hose ends, panel thickness | Threads, knurling, grain |
| 1 to 2 m | 3 to 5 mm | Handles, switches, pipes, drawer gaps, 4 to 6 mm door gaps | Panel screws, stitching |
| 5 m | 12 mm | Window reveals (90 mm or more), sills, gutters, tire shoulders | Brick courses, tread |
| 15 m | 40 mm | Roof edges, downpipes, sign depth, doorsteps | Siding |
| 50 m on | silhouette only | Chimneys, aerials, poles, wires, ridge lines | Everything else |

Shape language: heavy bases, thin tops. Square old things with rounded corners. Repairs are straight and quick. Nothing is exactly level except glass and water.

## Real sizes

| Thing | Size |
|---|---|
| Small 1980s hatch | 3.64 by 1.55 by 1.43, wheelbase 2.36 (F6). The prototype Pico is 3.36 by 1.52 by 1.40 |
| Its door | Sill top 0.38, belt line 0.92, handle 0.80, door 1.1 long (C) |
| Its wheel | 135/80 R13: 546 mm across, 135 wide. Four M12 bolts |
| 1.1 liter four | 1,108 cc is 70 by 72 mm (F7). Iron block, alloy head, 69 kg for the 1.0 version (F7). Bare engine about 0.50 long, 0.48 wide, 0.60 high (C) |
| Hex heads, as used in the 1980s | M5 8, M6 10, M8 13, M10 17, M12 19 mm. Newer ISO bolts: M10 16, M12 18 (F8). Head height 3.5, 4, 5.3, 6.4, 7.5 mm |
| Sockets, 3/8 drive | 10 mm: 15 across. 13: 18. 17: 24. 19: 26. All 27 long. Ratchet 200 (C) |
| Two-post lift | Posts 3.66 high, 2.95 between them, 2.64 to drive through, lifts 1.80 (F9). Overall width 3.5 to 3.7, so a lift bay is at least 4.2 wide and 4.0 clear |
| Shutter opening | 3.3 wide, 3.2 high. Slats 75 mm. Small shops often use 3.05 by 3.05 (F10) |
| Workbench | 0.90 high, 0.65 deep, 2.0 long. Vise jaws 125 mm. Tool chest 0.70 by 0.46 by 1.0 |
| Door | 2.03 by 0.81, 45 mm thick, handle at 1.0, frame set back 90 mm |
| Stairs | Rise 170 to 190 mm, tread 250 to 280. Legal limits at work: rise 240 at most, tread 240 at least (F11). Rail 0.9 |
| Street | Lane 3.05 is enough in town (F12). Curb 150 mm, sidewalk 1.8 to 2.5, fall 2% from the crown (F13) |
| Wood utility pole | 10.7 long, 1.8 of it buried, about 40 apart in town (F14) |
| Brick, block | 215 by 65 by 102 mm, 390 by 190 by 190 mm, 10 mm joints |

## Color
- Outdoors: 70% cold and pale (sky, concrete, sea, chalked paint), 20% dark neutral, 10% color. Cars supply most of the color.
- Rust stays dark: L* 45 or lower. Burnt orange is L* 62, flat and clean. That gap is how players tell "decay" from "use this".
- Burnt orange means "you can act here". In the world, only your own things wear it (two characters' work jackets aside). Workshop green is the garage's own wall color. Muted red warns.
- Rico owns purple `#4B2A66`. No other business gets it.
- Text: ivory or silver on dark is safe everywhere. Carbon on orange is 6.4:1, ivory on orange fails at 2.5:1. Muted red reaches
  4.5:1 only on carbon (gunmetal 3.6:1), so red *text* uses `#E68484`. State never depends on color alone.

## Signs and lettering, 1994
Vinyl cutters pushed out sign painters during the 1980s (F15), so the town shows three layers: faded wall paint from before 1960, hand-painted boards,
and new cut vinyl or plastic light boxes on whoever still has money.
- Capital letters are at least 16 mm high for every meter of reading distance (C, 15 pixels). Across the road from the garage that is 0.4 m.
- Paint has brush laps, screw heads through letters and the old name underneath. Vinyl lifts at corners. Light boxes have one dead tube.
- Phone numbers are 555-01xx. Prices end in .9. No web addresses, QR codes, photo prints or LED screens.
- Open Font License faces to try: League Gothic (painted block), Barlow Semi Condensed (roads, official), Yesteryear (enamel script), Courier Prime (paper), Bowlby One (Rico).

## What gives cheap work away
1. Every edge worn the same amount. 2. The same grunge at the same scale on everything. 3. One roughness value over a whole object.
4. Boxes pushed through each other, no joint, no foot. 5. Window glass flush with the wall, or black. 6. Props at random angles that nobody put there.
7. Bolts that hold nothing. 8. Sharp and blurred textures side by side. 9. Repeats you can count. 10. Things floating or sunk by 5 mm.
11. Pure black, pure white. 12. All cars equally dirty. 13. Stretched or mirrored letters. 14. Bloom, haze or color grading used to hide the above.

## Acceptance checklist
The reviewer answers yes, no or not shown, from engine pictures. One "no" in bold sends it back.

**Vehicles.** V1 **Reads as its type in black silhouette.** V2 **Nobody can name a real car it copies.** V3 Door gaps even, 4 to 6 mm, with depth. V4 Reflections flow
across panels without ripples. V5 Wheels fill the arches and touch the ground. V6 Rust starts at seams, arches and sills. V7 Glass shows a real interior.
V8 **From below: rails, exhaust, tank, axles, lines, all connected.** V9 Lamps have depth. V10 Painted-over rust fools you at 3 m, not at 0.5 m.

**Engines.** E1 **Each part is held by something you can see.** E2 **Every bolt can be reached by its tool.** E3 Cast, machined, rubber and pressed steel tell apart in gray.
E4 Hoses and wires start and end somewhere, and sag. E5 Bolt heads match the listed size. E6 Oil sits below its leak. E7 Passes the gray quarter-size test.
E8 **Nothing passes through solid metal coming off.** E9 A mechanic could name ten parts.

**Rooms.** R1 **You see where to go within two seconds.** R2 Three light sources with different colors, each with a visible lamp. R3 Every wall meets floor and ceiling with a joint.
R4 Wear follows the walking path. R5 Things stand where a person would put them. R6 No repeat visible from the door. R7 Sizes match the table. R8 **Bench work is lit.** R9 It looks different at 08:00, 12:00 and 17:00.

**Exteriors.** X1 **A landmark is visible, or the sea is.** X2 Windows sit back 90 mm. X3 Roofs, gutters and ground meet properly. X4 +Z faces are more weathered. X5 Wires and pipes go somewhere.
X6 Ground changes at edges: curb, gutter, weeds. X7 Signs readable at their distance. X8 **No bare flat wall longer than 6 m near the player.** X9 Night has pools of light and real dark.

**Interface.** U1 **Readable at 1280x720 and on a couch at 1080p.** U2 One main action per screen. U3 Text contrast 4.5:1 or more. U4 Focus visible with a controller. U5 Numbers line up.
U6 Hover, pressed, chosen and disabled all differ without color. U7 Nothing covers the hands. U8 Looks like paper, enamel or steel from this town, not a phone.

## Sources
1 [Filament](https://google.github.io/filament/Filament.md.html). 2 Lamp listings and a Signify datasheet*. 3 [Unreal materials](https://dev.epicgames.com/documentation/en-us/unreal-engine/physically-based-materials-in-unreal-engine).
4 [Filament material notes](https://google.github.io/filament/notes/material_properties.html). 5 [Physically Based](https://physicallybased.info/), its public data file, converted to sRGB. 6 Autoevolution, Wikipedia, 1983 Fiat Uno*.
7 [Italian Wikipedia, FIRE engine](https://it.wikipedia.org/wiki/Motore_FIRE). 8 Wermac, Würth, Wikipedia*. 9 ATD and Princess Auto lift listings*. 10 Timberline Buildings*. 11 OSHA 1910.25*.
12 [NACTO lane width](https://nacto.org/publication/urban-street-design-guide/street-design-elements/lane-width/)*. 13 TxDOT, Seattle street standards*. 14 Wikipedia, utility pole*. 15 99% Invisible, Sign Media*.
Sources with a star were read as search summaries, not opened. Unmarked numbers in the tables are ours. Real cars and engines are here for size only: do not copy their shapes.
