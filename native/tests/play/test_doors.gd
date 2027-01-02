extends RefCounted
## Doors: a press while one moves does nothing, each use makes one sound, the hand pushes what goes away from you and pulls what comes to you, code
## always wins, and a door does not end up inside you.

const T := preload("res://tests/t.gd")

var _heard: Array[String] = []

func _tree() -> SceneTree:
	return Engine.get_main_loop() as SceneTree

func _wait(s: float) -> void:
	await _tree().create_timer(s).timeout

## The sounds that started since `since`, in microseconds.
func _sounds(since: int, ids: Array) -> Array:
	var s := _tree().root.get_node("Sfx")
	var out: Array = []
	for p: Node in s._pool:
		if s._pool[p].since >= since and s._pool[p].id in ids:
			out.append(s._pool[p].id)
	return out

func _floor() -> StaticBody3D:
	var b := StaticBody3D.new()
	b.collision_layer = 1
	var c := CollisionShape3D.new()
	c.shape = WorldBoundaryShape3D.new()
	b.add_child(c)
	_tree().root.add_child(b)
	return b

func _player(at: Vector3, look: Vector3) -> Player:
	var p := (load("res://player/player.tscn") as PackedScene).instantiate() as Player
	_tree().root.add_child(p)
	p.place(Transform3D(Basis.IDENTITY, at))
	p.face(look)
	p.cam.make_current()
	return p

func _car() -> Car:
	var c := Car.make(SimCar.create(SimRng.make(7), "pico", "bench", 0.5))
	_tree().root.add_child(c)
	c.park(true)
	return c

func test_a_moving_door_is_left_alone() -> void:
	var c := _car()
	await _tree().physics_frame
	var h: Hinge = c.hinges.door_l
	var ids := ["door_open", "door_close"]
	var moved := [0]
	h.moved.connect(func(_x: Hinge) -> void: moved[0] += 1)
	var t := Time.get_ticks_usec()
	h.interact(null)
	T.check(h.state == Hinge.State.OPENING and h.prompt(null).verb == "Close", "it opens and says so")
	for i in 6:
		await _wait(0.08)
		h.interact(null)
	T.check(h.open and moved[0] == 1, "six more presses do nothing: %d" % moved[0])
	await _wait(0.5)
	T.check(h.state == Hinge.State.OPEN and h.at == 1.0, "it is open")
	T.check(_sounds(t, ids) == ["door_open"], "one sound: %s" % [_sounds(t, ids)])
	await _wait(1.0)
	t = Time.get_ticks_usec()
	h.interact(null)
	T.check(h.state == Hinge.State.CLOSING and h.prompt(null).verb == "Open", "it can be used again at once")
	h.interact(null)
	await _wait(1.0)
	T.check(h.state == Hinge.State.CLOSED and h.at == 0.0 and h.node.transform.is_equal_approx(h._home), "it is shut")
	T.check(_sounds(t, ids) == ["door_close"], "one sound again: %s" % [_sounds(t, ids)])
	c.free()

func test_code_wins_over_a_moving_door() -> void:
	var c := _car()
	await _tree().physics_frame
	var h: Hinge = c.hinges.door_l
	h.interact(null)
	await _wait(0.25)
	c.set_open("door_l", false, true)
	T.check(h.at == 0.0 and h.state == Hinge.State.CLOSED and not c.is_open("door_l"), "shut at once")
	await _wait(0.2)
	T.check(h.at == 0.0, "and it stays shut")
	c.set_open("door_l", true)
	await _wait(0.3)
	var was := h.node.rotation.y
	c.set_open("door_l", false)
	await _tree().process_frame
	T.check(h.state == Hinge.State.CLOSING and absf(h.node.rotation.y - was) < 0.12, "turned round by code it does not jump: %.3f" % absf(h.node.rotation.y - was))
	await _wait(0.9)
	T.check(h.state == Hinge.State.CLOSED, "and shuts")
	c.shut_all(true)
	c.open_for("", true)
	T.check(c.is_open(c.engine_lid()) and c.hinges[c.engine_lid()].at == 1.0, "open_for as before")
	c.free()

func _way(h: Hinge, from: Vector3) -> String:
	var eyes := Node3D.new()
	_tree().root.add_child(eyes)
	eyes.global_position = from
	eyes.look_at(h.node.to_global(h.box().get_center()))
	var g := h.grip(eyes, not h.open)
	eyes.free()
	# What the hand holds has to be on the door.
	var l: Vector3 = h.node.global_transform.affine_inverse() * (g.at as Vector3)
	T.check(l.distance_to(l.clamp(h.box().position, h.box().end)) < 0.09, "%s, %s: the hand is on it, %.3f m off" % [h.id, g.way, l.distance_to(l.clamp(h.box().position, h.box().end))])
	return g.way

func test_push_and_pull() -> void:
	var c := _car()
	await _tree().physics_frame
	await _tree().physics_frame
	var door: Hinge = c.hinges.door_l
	var beside := c.to_global(Vector3(-c.size.x * 0.5 - 0.75, 1.6, 0.35))
	T.check(_way(door, beside) == "pull", "a car door opens toward you: pull")
	c.set_open("door_l", true, true)
	await _tree().physics_frame
	await _tree().physics_frame
	# In front of the open door you see its outside, behind it its inside.
	var leaf := door.node.to_global(door.box().get_center())
	var out := door.node.global_basis * Vector3.LEFT
	T.check(_way(door, leaf + out * 0.7 + Vector3.UP * 0.7) == "push", "from its outside it shuts away from you: push")
	T.check(_way(door, leaf - out * 0.7 + Vector3.UP * 0.7) == "pull", "from its inside it comes to you: pull")
	var lid: Hinge = c.hinges[c.engine_lid()]
	var before := c.to_global(Vector3(0.2, 1.65, -c.size.z * 0.5 - 0.4))
	T.check(_way(lid, before) == "lift", "a hood is lifted")
	c.set_open(c.engine_lid(), true, true)
	await _tree().physics_frame
	await _tree().physics_frame
	T.check(_way(lid, before) == "lower", "and pushed down")
	c.free()

func test_the_office_door() -> void:
	var g := (load("res://world/garage/garage.tscn") as PackedScene).instantiate() as Garage
	_tree().root.add_child(g)
	var path: String = Garage.DOORS.door[0]
	var node := g._n(path) as Node3D
	await _tree().physics_frame
	await _tree().physics_frame
	var middle := node.global_position + Vector3(-0.42, 1.6, 0.0)
	var way := func(side: float, opens: bool) -> String:
		var eyes := Transform3D(Basis.looking_at(Vector3(0, -0.2, -side)), middle + Vector3(0, 0, side * 0.8))
		return Hinge.hold_of(node, g._box_of(path, node), Vector3.UP, deg_to_rad(Garage.SWING[path]) * (1.0 if opens else -1.0), false, eyes).way
	T.check(way.call(1.0, true) == "pull" and way.call(-1.0, true) == "push", "the office door comes into the shop: %s, %s" % [way.call(1.0, true), way.call(-1.0, true)])
	T.check(way.call(1.0, false) == "push" and way.call(-1.0, false) == "pull", "and goes back to the office")
	g.use(node)
	await _wait(0.2)
	var was := node.rotation.y
	g.use(node)
	T.check(g.door_state(path) == Hinge.State.OPENING and node.get_meta("verb") == "Close", "a press while it moves does nothing")
	await _wait(0.7)
	T.check(node.rotation.y > was and g.door_state(path) == Hinge.State.OPEN, "it is open")
	g.use(node)
	await _wait(0.2)
	g.set_door(path, 1.0)
	await _wait(0.2)
	T.check(g.door_state(path) == Hinge.State.OPEN and node.get_meta("verb") == "Close" and g.is_on("office_door"), "code wins here too")
	g.queue_free()
	await _tree().process_frame

func test_a_door_makes_you_step_back() -> void:
	var ground := _floor()
	var c := _car()
	var at := c.to_global(Vector3(-c.size.x * 0.5 - 0.42, 0, 0.45))
	at.y = 0.02
	var h: Hinge = c.hinges.door_l
	var p := _player(at, h.node.to_global(h.box().get_center()))
	for i in 4:
		await _tree().physics_frame
	var was := p.global_position
	h.interact(p)
	T.check(p.hands.busy and h.state == Hinge.State.OPENING, "the hand goes to the handle")
	await _wait(1.5)
	T.check(h.state == Hinge.State.OPEN, "it opens all the same: %.2f" % h.at)
	var l := h.node.global_transform.affine_inverse() * (p.global_position + Vector3.UP * 0.8)
	T.check(l.distance_to(l.clamp(h.box().position, h.box().end)) > 0.25 and p.global_position.distance_to(was) > 0.05, "and you are not in it: %.2f m, moved %.2f" % [l.distance_to(l.clamp(h.box().position, h.box().end)), p.global_position.distance_to(was)])
	T.check(not p.hands.busy, "the hand is back")
	# In a corner it has to wait, and goes on when you leave.
	c.set_open("door_l", false, true)
	p.global_position = was
	var wall := StaticBody3D.new()
	var s := CollisionShape3D.new()
	s.shape = BoxShape3D.new()
	(s.shape as BoxShape3D).size = Vector3(0.2, 3, 8)
	wall.add_child(s)
	var side := CollisionShape3D.new()
	side.shape = BoxShape3D.new()
	(side.shape as BoxShape3D).size = Vector3(0.8, 3, 0.2)
	side.position = Vector3(0.4, 0, 0.42)
	wall.add_child(side)
	_tree().root.add_child(wall)
	wall.global_position = was + Vector3(-0.42, 1.5, 0)
	for i in 3:
		await _tree().physics_frame
	h.interact(p)
	for i in 400: # by what happens, not by the clock: on a busy computer 1.2 seconds were too short
		if h.state == Hinge.State.BLOCKED:
			break
		await _tree().physics_frame
	await _wait(0.2)
	T.check(h.state == Hinge.State.BLOCKED and h.at < 0.9 and p.global_position.x > wall.global_position.x + 0.3, "no room: it waits at %.2f" % h.at)
	wall.free()
	p.global_position = was + Vector3(0, 0, 6)
	await _wait(0.9)
	T.check(h.state == Hinge.State.OPEN, "and goes on")
	p.free()
	c.free()
	ground.free()

## Opened from where you stand beside it, the driver's door passes in front of you and leaves you at the seat, not behind it.
func test_you_can_get_in() -> void:
	var ground := _floor()
	var p := _player(Vector3(0, 0.02, 20), Vector3(0, 1, 0))
	for id: String in SimModels.MODELS:
		var c := Car.make(SimCar.create(SimRng.make(7), id, "bench", 0.6))
		_tree().root.add_child(c)
		c.park(true)
		await _tree().physics_frame
		var h: Hinge = c.hinges.get("door_l")
		if h and not h.slides:
			var at := c.to_global(Vector3(-1.45, 0, c.spots.eye.z + 0.25))
			p.place(Transform3D(Basis.IDENTITY, Vector3(at.x, 0.02, at.z)))
			p.face(h.node.to_global(h.box().get_center()))
			for i in 3:
				await _tree().physics_frame
			at = p.global_position
			h.interact(p)
			await _wait(1.5)
			T.check(h.state == Hinge.State.OPEN, "%s: it opens" % id)
			var found := -1
			var doors := 0
			for k in 24: # as somebody looks around for the seat, see go_car in pad_steps.gd
				p.face(c.to_global(Vector3(-0.35, 0.6, c.spots.eye.z) + Vector3(sin(k * 2.4), cos(k * 2.4) * 0.6, cos(k * 1.7)) * 0.02 * k))
				for n in 2:
					await _tree().physics_frame
				doors += int(p.looking_at == h)
				if p.looking_at == c and c.zone_at(p.ray.get_collision_point(), p.cam.global_position) == "cabin":
					found = k
					break
			T.check(found >= 0 and doors == 0, "%s: the seat is in reach from %s: look %d, the door in the way %d times" % [id, c.to_local(p.global_position), found, doors])
			T.check(p.global_position.distance_to(at) < 0.8, "%s: a small step, %.2f m" % [id, p.global_position.distance_to(at)])
		c.free()
	p.free()
	ground.free()

func test_prompts_read_like_a_sentence() -> void:
	var n := Node.new()
	for x: Array in [["Look through", "Tool catalog", "Look through the tool catalog"], ["Open", "The books", "Open the books"], ["Close", "Roller shutter 1", "Close roller shutter 1"],
			["Wash hands", "Sink", "Wash your hands at the sink"], ["Go home", "Side door", "Go home through the side door"], ["Open", "driver's door", "Open driver's door"]]:
		Interact.mark(n, "thing", x[1], x[0])
		var p := Interact.prompt_for(n, null)
		T.check("%s %s" % [p.verb, p.name] == x[2], "%s: %s %s" % [x[2], p.verb, p.name])
	Interact.mark(n, "person", "Dana Okafor", "Talk to")
	T.check(Interact.prompt_for(n, null).name == "Dana Okafor", "people keep their name")
	n.free()
