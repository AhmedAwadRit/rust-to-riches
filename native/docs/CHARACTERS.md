# Characters

Hands of the player, people who come to buy and sell, and people who walk by.

## The player's hands: `people/hands.gd`

`Hands` hangs under the camera at the camera's own position. Near plane 0.04, vertical field of view 60.

```gdscript
var hands := Hands.new()
camera.add_child(hands)
hands.look({"skin": 3, "sleeve": Color("2b3b4d"), "gloves": true, "dirt": 0.6})
hands.pose("ratchet")                 # go there and stay
await hands.play("ratchet_swing")     # one movement
hands.grip(tool)                      # the right hand holds this node; grip(null) lets go
hands.hold_at("l", door, handle_xf)   # a hand goes to a place in the world; let_go("l") brings it back
hands.steer(wheel)                    # both hands on a wheel node of 34 cm, they turn with it
```

| | |
|---|---|
| Poses | idle, show, reach, press, grab, hold_small, carry, ratchet, screwdriver, spray, grinder, flashlight, clipboard, write, door, steer, gear, key, handshake, money, thumbs_up |
| Movements | walk, press, ratchet_swing, screwdriver_turn, write, door, key, handshake, money |
| Options | skin 0 to 6, sleeve color, gloves, glove color, dirt 0 to 1 |

In `idle` the hands are out of view and not drawn.

**Where a tool sits.** The working end is at the tool's origin and the handle runs along +X. The spray gun is the exception: its handle runs along +X, it shoots along +Y. The grinder's side handle stands up along +Y at the head, 8.5 cm above the origin, 24 cm in front of the right hand.

## People: `people/person.tscn`

```gdscript
var who := preload("res://people/person.tscn").instantiate()
who.set_person("Rico Valdane", look)   # before add_child
add_child(who)
who.pose("crossed"); who.mood("annoyed"); who.say(2.5)
who.look_at_point(player.cam.global_position)   # turns, then keeps watching the player
await who.walk_to(point, 1.4)
await who.look_over("wheel", point)    # wheel, window, panel, or anything else to just look
await who.act("nod")                   # nod, shake, shrug
```

- The same name gives the same person. A name nobody knows gets somebody who fits `look.hair`, always the same one.
- "Marta and Uncle Joe" are two people. The uncle stands next to the one who talks, and does his own poses.
- The collision capsule is on the node itself, layer 7.
- `head_point()` is the middle of the face and does not bob with every breath. `palm("r")` is where the hand is.
- Feet belong to the floor. Move or turn the node in any way and the person takes the steps. Moving it more than 1.2 m in one frame places it anew.

| | |
|---|---|
| Poses | neutral, neutral_b, open, crossed, hips, pointing, thinking, pockets, watch, phone, handshake, crouch, bend, leaning, knock, raise_hand |
| Moods | neutral, happy, annoyed, angry, shocked, thinking, sad |

`leaning` needs a wall or a car 25 cm behind the person's back.

## Passers-by: `people/crowd.gd`

```gdscript
var crowd := Crowd.new()
add_child(crowd)
crowd.fill([path_a, path_b], 10, seed)   # PackedVector3Array each
```

`crowd.walk(points, {"id": "bo_lindgren", "speed": 1.2, "loop": true, "back": false, "side": 0.35, "at": 0.3})` sends one person along a path.

They walk around the player. Beyond 70 m nobody is drawn; beyond 14 m they move at half or a quarter of the frame rate.

## How they are made

Everything is made by Python scripts with numpy, without Blender. The body, its shape changes and the clothes come from MakeHuman's CC0 data (see `ASSET_LICENSES.md`).

| File in `art/people/` | Job |
|---|---|
| `cast.py` | who everybody is: age, build, face, hair, clothes, colors. **Change people here.** |
| `make_people.py` | builds them: `python native/art/people/make_people.py [id ...]` |
| `person_build.py`, `tailor.py` | body, face, layers of clothes; collars, hats, glasses, beards, cropped hair |
| `person_pose.py` | poses, solved for each body so hands land on that person's own hips, chin and pockets |
| `wardrobe.py` | textures that any garment color can be laid over |
| `hands_build.py`, `hand_poses.py`, `grip.py` | the player's hands; fingers are closed around the real shape of each thing |

After `make_people.py`, turn the result into the game's files, with simpler versions for a distance:

```bash
bash native/tools/gd.sh --headless -s res://people/person_pack.gd -- "$PWD/native/art/people/out" [id ...]
```

Look at the result, then let every person go through every pose once:

```bash
bash native/tools/gd.sh -s res://people/preview_people.gd -- shots.json                  # stills
bash native/tools/gd.sh --fixed-fps 30 -s res://people/preview_moves.gd -- strips.json   # film strips
bash native/tools/gd.sh --fixed-fps 30 -s res://people/preview_all.gd -- jobs.json       # packing, stills and strips in one start
bash native/tools/gd.sh --headless --fixed-fps 30 -s res://people/check_people.gd        # everybody once
```

The head of each file says what goes into the JSON. A run may not take longer than ten minutes, or somebody else's Godot starts next to it.

## Things to know

- **Beards and cropped hair** are thin layers over the skin. `fur_<style>.png` says where hair grows; delete the picture after changing `spot()` or `scalp()` in `tailor.py`, and the next build makes it again.
- **Clothes under clothes** are pushed inwards when a person is built. If a shirt shows through, raise the gap in `person_build.py`.
- **Folded arms** are solved against the front of the clothed body and against the other arm. New poses near the body should end in `"wide"` to get the same search.
- **The phone** appears by itself in the pose `phone`.
