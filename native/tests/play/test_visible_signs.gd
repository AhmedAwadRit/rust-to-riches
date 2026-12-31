extends "res://tests/mech/base.gd"
## Sludge under the oil cap, low coolant and fresh oil on the engine: every one of them shows on every car, goes when the fault is repaired,
## and costs nothing while it is not there.

func _car(id: String, signs := {}) -> Car:
	var d := SimCar.create(SimRng.make(7), id, "bench", 0.5)
	d.signs = signs
	var c := Car.make(d)
	tree().root.add_child(c)
	c.add_engine()
	return c

## The rules take the fault away, then the car is told, as Repair does it.
func _repaired(c: Car, fault: String) -> void:
	SimGame.set_right(c.car, fault)
	c.set_condition(c.signs(), 7)

func _give(c: Car, fault: String, sign_: String) -> void:
	c.car.signs[fault] = [sign_]
	c.set_condition(c.signs(), 7)

func _tank(c: Car) -> MeshInstance3D:
	return c.find("part_coolant_tank") as MeshInstance3D

## How high the coolant stands in its tank, 0 to 1.
func _level(c: Car) -> float:
	var t := _tank(c)
	var box := t.mesh.get_aabb()
	for k in t.mesh.get_surface_count():
		if t.mesh.surface_get_material(k).resource_name == "coolant":
			var top := -9.0
			for v: Vector3 in t.mesh.surface_get_arrays(k)[Mesh.ARRAY_VERTEX]:
				top = maxf(top, v.y)
			return (top - box.position.y) / box.size.y
	return -1.0

func _patches(c: Car) -> Array[Node]:
	return c.engine_model.find_children("*", "Decal", true, false).filter(func(n: Node) -> bool: return not n.is_queued_for_deletion())

func _cap_off(c: Car) -> bool:
	var box := MechTools.fresh(true)
	for f: String in c.asm.bolts_in("oil_cap"):
		MechDataCheck.undo(c.asm, box, f)
	return c.engine.take_off("oil_cap").ok

func _smears(c: Car) -> Array[Node]:
	return c.model.find_children("in_the_neck*", "MeshInstance3D", true, false).filter(func(n: Node) -> bool: return not n.is_queued_for_deletion())

func test_every_car() -> void:
	for id: String in SimModels.MODELS:
		var c := _car(id)
		var v := c.visible_signs
		ok(v.shown.is_empty(), "%s shows nothing while it has nothing: %s" % [id, v.shown])
		ok(_patches(c).is_empty() and _smears(c).is_empty(), "%s: nothing extra is drawn while it has nothing" % id)
		# coolant
		var tank := _tank(c)
		if ok(tank != null, "%s has a coolant tank" % id):
			var full := _level(c)
			var parts := tank.mesh.get_surface_count()
			ok(full > 0.35 and full < 0.75, "%s: coolant between min and max, it stands at %.2f" % [id, full])
			_give(c, "radiator", "lowCoolant")
			ok(_level(c) > 0.02 and _level(c) < 0.2 and v.shown.has("lowCoolant"), "%s: low coolant is near the bottom, it stands at %.2f" % [id, _level(c)])
			ok(tank.mesh.get_surface_count() == parts and tank.mesh.get_aabb().is_equal_approx(v._full.get_aabb()), "%s: the tank itself stays as it was" % id)
			_repaired(c, "radiator")
			ok(is_equal_approx(_level(c), full) and not v.shown.has("lowCoolant"), "%s: full again after the repair" % id)
		# oil
		var where := {}
		for fault: String in ["rockerGasket", "rearMain"]:
			_give(c, fault, "oilyBlock")
			ok(v.shown.has(fault) and _patches(c).size() in [1, 2, 3, 4], "%s: oil from %s, %d patches" % [id, fault, _patches(c).size()])
			where[fault] = _patches(c).map(func(n: Node) -> Vector3: return (n as Node3D).position)
			_repaired(c, fault)
			ok(_patches(c).is_empty() and not v.shown.has("oilyBlock"), "%s: the oil is gone when %s is repaired" % [id, fault])
		ok(not where.rockerGasket.any(func(p: Vector3) -> bool: return p in where.rearMain), "%s: the two leaks are in different places" % id)
		_give(c, "rockerGasket", "oilPuddle")
		ok(_patches(c).is_empty(), "%s: a leak that shows only on the floor leaves the block dry" % id)
		_repaired(c, "rockerGasket")
		# sludge
		_give(c, "headGasket", "mayoCap")
		ok(_smears(c).is_empty(), "%s: with the cap on nobody sees the sludge, and it is not drawn" % id)
		if ok(_cap_off(c), "%s: the filler cap comes off by hand" % id):
			ok(v._look == "mayo" and v.shown.has("mayoCap") and _smears(c).size() == 2, "%s: sludge under the cap and in the neck" % id)
			_repaired(c, "headGasket")
			ok(v._look == "oil" and not v.shown.has("mayoCap") and _smears(c).size() == 2, "%s: only clear oil there after the repair" % id)
			c.asm.fit("oil_cap", true)
			c.engine.part_moved.emit("oil_cap", "engine")
			ok(_smears(c).is_empty(), "%s: nothing is drawn there once the cap is back on" % id)
		c.free()
		await tree().process_frame

## A cold engine that only ever does short trips looks the same as one with a blown gasket. That is the trap.
func test_short_trips_look_like_a_blown_gasket() -> void:
	var c := _car("pico", {"shortTrips": ["mayoCap"]})
	_cap_off(c)
	ok(c.visible_signs._look == "mayo", "sludge from short trips")
	c.free()

## Through the same door as in the game: the gasket is done up, Repair hears of it, the oil goes.
func test_repair_takes_it_away() -> void:
	var game: Node = tree().root.get_node("Game")
	var was := [game.g, game.extra]
	game.g = SimGame.new_game(3)
	game.extra = {"cars": {}}
	var c := _car("pico", {"rockerGasket": ["oilyBlock"]})
	game.g.cars.append(c.car)
	ok(not _patches(c).is_empty(), "oil below the valve cover")
	var r := Repair.new()
	r.car = c
	r._events([{"type": "cured", "faults": ["rockerGasket"], "parts": ["valve_cover_gasket"], "grade": "oem", "care": 0.9}])
	game._dirty = false # nothing of this is to be saved
	ok(not c.car.signs.has("rockerGasket"), "the rules call it repaired")
	ok(_patches(c).is_empty(), "and the engine is dry")
	r.free()
	c.free()
	game.g = was[0]
	game.extra = was[1]

func test_a_coat_is_closed_and_thin() -> void:
	for look: String in ["mayo", "oil"]:
		var m := VisibleSigns.coat(PackedVector2Array([Vector2(0.01, -10), Vector2(14, -10), Vector2(16.6, -9), Vector2(16.6, -2)]), look, 5)
		var a := m.surface_get_arrays(0)
		var down := 0
		for i: int in (a[Mesh.ARRAY_VERTEX] as PackedVector3Array).size():
			if a[Mesh.ARRAY_VERTEX][i].y < -0.0098 and a[Mesh.ARRAY_NORMAL][i].y > 0.2:
				down += 1
		ok(down == 0, "%s: the underside looks down, %d points do not" % [look, down])
		ok(m.get_aabb().size.x < 0.042 and m.get_aabb().size.y < 0.014, "%s: %s" % [look, m.get_aabb().size])
		ok(a[Mesh.ARRAY_INDEX].size() / 3 < 2600, "%s: %d triangles" % [look, a[Mesh.ARRAY_INDEX].size() / 3])
