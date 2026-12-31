extends "res://tests/mech/base.gd"
## Up, onto stands and down again. The order in which people get hurt has to be refused.

func _car() -> LiftState:
	return LiftState.make({"fl": Vector3(-0.66, 0.27, -1.18), "fr": Vector3(0.66, 0.27, -1.18), "rl": Vector3(-0.66, 0.27, 1.18), "rr": Vector3(0.66, 0.27, 1.18)},
		{"fl": Vector3(-0.69, 0.17, -0.5), "fr": Vector3(0.69, 0.17, -0.5), "rl": Vector3(-0.69, 0.17, 0.7), "rr": Vector3(0.69, 0.17, 0.7)},
		{"fl": Vector3(-0.4, 0.15, -0.56), "fr": Vector3(0.4, 0.15, -0.56), "rl": Vector3(-0.48, 0.25, 0.84), "rr": Vector3(0.48, 0.25, 0.84)})

func _up(s: LiftState, id: String) -> int:
	s.place(id)
	var n := 0
	while not s.can_stand(id).ok and n < 20:
		s.pump()
		n += 1
	return n

func test_it_stands_level_on_its_wheels() -> void:
	var s := _car()
	s.settle()
	ok(s.plane.length() < 0.0001, "at rest it has moved by %s" % s.plane)
	eq(s.how(), "", "nothing holds it")
	ok(not s.under().ok, "no room underneath")

func test_one_corner_rises() -> void:
	var s := _car()
	s.place("fl")
	for i in 5:
		s.pump()
	var h := {}
	for id: String in LiftState.IDS:
		h[id] = s.height(s.wheel[id])
	ok(absf(s.height(s.jack_at.fl) - s.jack_up) < 0.01, "the car sits on the saddle: %.3f on %.3f" % [s.height(s.jack_at.fl), s.jack_up])
	ok(h.fl > h.fr and h.fr > h.rr and h.fl > h.rl, "the jacked corner is the highest: %s" % h)
	ok(h.rr < 0.02, "the far corner stays down: %.3f" % h.rr)
	ok(s.in_air("fl"), "the wheel is off the ground")
	ok(s.hang("fl") > 0.08, "and hangs")
	eq(s.how(), "floor_jack", "on the jack")
	ok(not s.under().ok and "jack" in s.under().why, "nobody goes under: %s" % s.under().why)

func test_all_four_up_and_down_again() -> void:
	var s := _car()
	for id: String in LiftState.IDS:
		var n := _up(s, id)
		ok(n >= 1 and n <= 9, "%s takes %d strokes" % [id, n]) # the last one is almost up already: the car is stiff
		ok(s.set_stand(id).ok, "a stand goes under the %s" % id)
		s.release(1.0)
		eq(s.jack_up, 0.0, "the jack comes free at the %s" % id)
		if id != "rr":
			ok(not s.under().ok, "not yet with %d stands" % s.count())
	eq(s.how(), "jack_stands", "on stands")
	ok(s.under().ok, "now you may")
	for id: String in LiftState.IDS:
		ok(s.in_air(id), "%s hangs free" % id)
		ok(absf(s.height(s.stand_at[id]) - LiftState.STAND) < 0.01, "%s sits on its stand" % id)
	ok(absf(s.plane.y) < 0.01 and absf(s.plane.z) < 0.01, "level: %s" % s.plane)
	for id: String in ["rr", "rl", "fr", "fl"]:
		ok(not s.take_stand(id).ok, "the stand at %s carries the car" % id)
		s.place(id)
		var n := 0
		while not s.can_take(id).ok and n < 9:
			s.pump()
			n += 1
		ok(s.take_stand(id).ok, "%s comes out after %d strokes" % [id, n])
		s.release(1.0)
	ok(s.plane.length() < 0.002, "back on the ground: %s" % s.plane)
	eq(s.how(), "", "nothing holds it")

## Every order that is allowed, on every car. Two of them could not be raised at all: the jack was at its top and the stand did not fit under.
func test_every_car_goes_up_and_down() -> void:
	for f in DirAccess.get_files_at("res://vehicles/data"):
		if f.get_extension() != "json":
			continue
		var car: Node3D = load("res://play/car.gd").make(SimCar.create(SimRng.make(7), f.get_basename(), "bench", 0.2), {})
		tree().root.add_child(car)
		var l := Lifting.new()
		tree().root.add_child(l)
		await tree().physics_frame
		var real: LiftState = l.state_of(car)
		var most := 0.0
		var tried := 0
		var high := 0.0
		for order: Array in _orders():
			var s := LiftState.make(real.wheel, real.jack_at, real.stand_at, real.droop)
			s.settle()
			var fine := true
			for id: String in order:
				fine = fine and s.place(id).ok
				while fine and not s.can_stand(id).ok and s.pump().ok:
					pass
				most = maxf(most, s.jack_up)
				fine = fine and s.set_stand(id).ok
				s.release(1.0)
				fine = fine and s.take_jack().ok
				for c: String in LiftState.IDS:
					high = maxf(high, s.height(s.wheel[c]))
			ok(fine and s.how() == "jack_stands", "%s goes up in the order %s" % [f.get_basename(), order])
			for id: String in order:
				fine = fine and s.place(id).ok
				while fine and not s.can_take(id).ok and s.pump().ok:
					pass
				most = maxf(most, s.jack_up)
				fine = fine and s.take_stand(id).ok
				s.release(1.0)
				fine = fine and s.take_jack().ok
			ok(fine and s.how() == "" and s.plane.length() < 0.002, "%s comes down in the order %s" % [f.get_basename(), order])
			tried += 1
		print("       %s: %d orders, the jack at most %.3f up, no wheel higher than %.3f" % [f.get_basename(), tried, most, high])
		ok(high < 0.45, "%s: no corner jumps up when the jack goes, %.3f" % [f.get_basename(), high])
		l.free()
		car.free()

func _orders() -> Array:
	var out := []
	for a: String in LiftState.IDS:
		for b: String in LiftState.IDS:
			for c: String in LiftState.IDS:
				for d: String in LiftState.IDS:
					var o := [a, b, c, d]
					var pair := [a, b]
					pair.sort()
					if o.all(func(x: String) -> bool: return o.count(x) == 1) and not pair in [["fl", "rr"], ["fr", "rl"]]:
						out.append(o)
	return out

func test_what_is_refused() -> void:
	var s := _car()
	ok(not s.pump().ok, "no pumping without a place")
	ok(not s.set_stand("fl").ok, "no stand under a car on its wheels")
	_up(s, "fl")
	ok(not s.place("rr").ok, "the jack stays where it carries")
	ok(not s.take_jack().ok, "and is not pulled out")
	ok(not s.set_stand("fr").ok, "a stand goes where the jack is")
	s.release(1.0)
	s.take_jack()
	s.engine_on = true
	ok(not s.place("fl").ok, "not with the engine running")

func test_a_corner_without_a_wheel_stays_up() -> void:
	var s := _car()
	_up(s, "fl")
	s.bare = ["fl"]
	ok(not s.release(0.05).ok, "not down onto the hub")
	ok(s.set_stand("fl").ok, "a stand is fine")
	ok(s.release(1.0).ok, "then the jack may go")
	_up(s, "fl")
	ok(not s.take_stand("fl").ok, "the stand stays until the wheel is on: %s" % s.can_take("fl").why)
	s.bare = []
	ok(s.take_stand("fl").ok, "with the wheel on it may go")

func test_a_save_keeps_the_stands_and_not_the_jack() -> void:
	var s := _car()
	for id: String in LiftState.IDS:
		_up(s, id)
		s.set_stand(id)
		s.release(1.0)
	_up(s, "fl")
	var t := _car()
	t.restore(JSON.parse_string(JSON.stringify(s.to_dict())))
	eq(t.how(), "jack_stands", "still on stands")
	eq(t.jack, "", "the jack is put away")
	ok(absf(t.height(t.wheel.fl) - LiftState.STAND) < 0.03, "still up: %.3f" % t.height(t.wheel.fl))

func test_the_hoist_does_not_come_through_the_door() -> void:
	var l := Lifting.new()
	tree().root.add_child(l)
	var gear := Node3D.new()
	var m := MeshInstance3D.new()
	m.mesh = BoxMesh.new() # 1 m, so its back is at 0.5
	gear.add_child(m)
	l.add_child(gear)
	await tree().physics_frame
	ok(absf(l._free_behind(gear, 1.6) - 1.6) < 0.001 + 0.0005, "nothing behind it: all the way")
	var wall := StaticBody3D.new()
	var c := CollisionShape3D.new()
	c.shape = BoxShape3D.new()
	(c.shape as BoxShape3D).size = Vector3(6, 4, 0.1)
	wall.add_child(c)
	wall.position.z = 1.15 # its near face at 1.10
	tree().root.add_child(wall)
	await tree().physics_frame
	await tree().physics_frame
	ok(absf(l._free_behind(gear, 1.6) - 0.55) < 0.01 + 0.0005, "as far as the wall")
	wall.position.z = 0.4
	await tree().physics_frame
	await tree().physics_frame
	ok(absf(l._free_behind(gear, 1.6) - 0.0) < 0.001 + 0.0005, "no room: it stands there")
	wall.free()
	l.free()
