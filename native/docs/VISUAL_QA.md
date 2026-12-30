# Visual quality checks

How pictures of the game are judged, and what was found. Pictures are taken in the running game, never in Blender, at 1280 x 720 or more.
A second person who did not make the thing looks at them against the lists in [CRAFT_NOTES.md](CRAFT_NOTES.md).

## Taking them

`bash tools/gd_copy.sh <mirror> -s res://tests/play/pictures.gd -- <folder> [title car open bay work hands paint night outside town far]`
prints frames per second, draw calls, triangles and video memory beside every group.

## Found and settled

| Seen | Cause | Settled by |
|---|---|---|
| Black diagonal streaks on doors, sills and fenders | About 290,000 texels of the paint atlas belonged to two places at once | New atlas |
| Metal inside the hood floated and shadows crawled | Every bolt threw a shadow from every lamp | Small parts are on a render layer of their own; only the work light draws their shadows |
| Brown filler all over an engine that was half taken apart | Buried parts were drawn before anything was off | `mech/data/buried`: 45 of 92 parts wait for a cover to come off |
| Bands like contour lines across a spare wheel, and an open trunk that stayed dark under the lamp | The door lamp's `shadow_bias` was 0.04. Beyond 3.8 m everything shaded itself, and 16 bits of depth made steps of 2 cm at the edge. Not the resolution, not the blur, not the lamp's own shade: each was tried | 0.1, found by comparing six values. 0.2 is too much, cars lose their shadow on the floor |
| Sellers stood on a gray slab in nowhere | No town yet | The town |
| Mirrors were gold | No reflection in them at all | `play/mirrors.gd`: two small cameras behind the glass, one picture each every other frame |
| The mirror showed the back of its own housing | Its near plane was the glass, and the physics step was 18 cm ahead of the picture | Near plane 12 cm behind the glass, drawn positions |
| An open hood showed a black hole | No light gets in there | `play/hood_lamp.gd` |
| Dash grain glittered black and white | Pictures without smaller versions of themselves | Defaults in `project.godot`, `tools/compress_textures.py` |
| All six warning lamps looked lit | Colored plastic without a dark state | `Car._warn_lamps` |
| No hands on the steering wheel | An opened door was still being "let go of" in the seat | `play/my_hands.gd` |

## Open

| Seen | Where | Who |
|---|---|---|
| An even beige film over alloy, rubber and leads | engine, close up | paint |
| Short parallel dashes on inner fenders and strut towers | engine bay | paint |
| The parts trolley stands in the way of bay 1 | garage | garage |
| Not enough light on a car in bay 1 in the afternoon | garage | garage |

## Not judged yet

Pictures at 1920 x 1080 and more by somebody who did not build the game: garage, car, engine, town, people, screens.
