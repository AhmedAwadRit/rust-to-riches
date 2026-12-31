extends "res://tests/mech/base.gd"
## What the rules say is wrong with a car can be seen on it: every sign shows on every car, goes when the fault is repaired,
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

# ---------- seats, pedals, carpet, panels, tires, rotors, rail ----------

func _prints(c: Car, picture := "sign_") -> Array[Node]:
	return c.model.find_children("*", "Decal", true, false).filter(func(n: Node) -> bool: return picture in (n as Decal).texture_albedo.resource_path)

func _tire_meshes(c: Car) -> Dictionary:
	var out := {}
	for id: String in Car.IDS:
		out[id] = (c.find("tire_" + id) as MeshInstance3D).mesh
	return out

## The radius of every point of the tread that is `from` to `to` meters off the middle of the tire, on the outside.
func _radii(m: Mesh, from: float, to: float) -> PackedFloat32Array:
	var out := PackedFloat32Array()
	for k in m.get_surface_count():
		if m.surface_get_material(k).resource_name == "tire_tread":
			for v: Vector3 in m.surface_get_arrays(k)[Mesh.ARRAY_VERTEX]:
				if v.x >= from and v.x <= to:
					out.append(Vector2(v.y, v.z).length())
	out.sort()
	return out

## How far the corners of a panel moved in one direction at most, in millimeters, and how far it is turned, in degrees.
func _moved(was: Transform3D, now: Transform3D, box: AABB) -> Array:
	var most := 0.0
	for i in 8:
		var d := (now * box.get_endpoint(i) - was * box.get_endpoint(i)).abs() * 1000.0
		most = maxf(most, d[d.max_axis_index()])
	return [most, rad_to_deg((was.basis.inverse() * now.basis).get_rotation_quaternion().get_angle())]

func test_every_other_sign_on_every_car() -> void:
	for id: String in SimModels.MODELS:
		var c := _car(id)
		var v := c.visible_signs
		var nodes := c.model.find_children("*", "", true, false).size()
		var tires := _tire_meshes(c)
		ok(_prints(c).is_empty() and v._crooked.is_empty(), "%s: a sound car has none of it" % id)
		# seats
		_give(c, "seats", "tornSeats")
		var tears := _prints(c)
		ok(tears.size() == 2 and v.shown.has("tornSeats"), "%s: %d torn places on its seats" % [id, tears.size()])
		for d in tears:
			var seat := c._to_model(d.get_parent())
			var q := (d as Decal).transform
			ok(v._from_the_door(seat, q.origin, q.basis.y, 0.3) and v._in_sight(seat, q.origin, q.basis.x, q.basis.y), "%s: you see %s when you look in at the door" % [id, d.name])
		_repaired(c, "seats")
		# pedals
		_give(c, "clocked", "wornPedals")
		ok(_prints(c).size() == 2 and v.shown.has("wornPedals"), "%s: brake and clutch are worn, %d of them" % [id, _prints(c).size()])
		_repaired(c, "clocked")
		# carpet
		var wet := {}
		for fault: String in ["heaterCore", "screenSeal"]:
			_give(c, fault, "dampCarpet")
			if ok(_prints(c).size() == 1 and v.shown.has("dampCarpet"), "%s: a wet patch from %s" % [id, fault]):
				wet[fault] = (_prints(c)[0] as Node3D).position
			_repaired(c, fault)
			ok(_prints(c).is_empty() and not v.shown.has("dampCarpet"), "%s: dry when %s is repaired" % [id, fault])
		if wet.size() == 2:
			ok(wet.heaterCore.x > 0.0 and absf(wet.screenSeal.x) > absf(wet.heaterCore.x) + 0.05, "%s: under the heater %s, at the pillar %s" % [id, wet.heaterCore, wet.screenSeal])
		# rotors
		_give(c, "discs", "scoredDisc")
		ok(_prints(c).size() == 2 and _prints(c).all(func(d: Node) -> bool: return String(d.get_parent().name).begins_with("part_disc_f")), "%s: both front rotors are grooved" % id)
		_repaired(c, "discs")
		# rail
		_give(c, "frameRot", "rottenRail")
		if ok(_prints(c).size() == 2, "%s: %d holes in the rail" % [id, _prints(c).size()]):
			var at := _prints(c).map(func(d: Node) -> Vector3: return c._to_model(d).origin)
			ok(at.all(func(q: Vector3) -> bool: return q.x < -0.2 and q.y < 0.55) and at[0].z > 0.2 and at[1].z < 0.0, "%s: low on the left, %s" % [id, at])
		_repaired(c, "frameRot")
		ok(_prints(c).is_empty() and v.shown.is_empty(), "%s: nothing is left after the repairs: %s" % [id, v.shown])
		# tires
		for row: Array in [["alignment", "unevenTire", ["fl", "fr"]], ["shocks", "unevenTire", ["rl", "rr"]], ["bentFrame", "unevenTire", ["fl", "fr"]], ["tires", "baldTires", ["fl", "fr", "rl", "rr"]]]:
			_give(c, row[0], row[1])
			var now := _tire_meshes(c)
			ok(Car.IDS.all(func(w: String) -> bool: return (now[w] != tires[w]) == (w in row[2])), "%s: %s wears the tires %s" % [id, row[0], row[2]])
			var a: Mesh = tires[row[2][0]]
			var b: Mesh = now[row[2][0]]
			ok(b.get_surface_count() == a.get_surface_count() and v.shown.has(row[1]), "%s: %s, and the tire keeps its materials" % [id, row[1]])
			var good := _radii(a, 0.0, 0.5)
			var deep := good[-1] - _radii(a, 0.0, 0.033)[0]          # a groove
			var outer := _radii(b, 0.040, 0.5)
			if row[1] == "unevenTire":
				ok(good[-1] - outer[-1] > deep * 0.8 and is_equal_approx(_radii(b, 0.0, 0.009)[-1], good[-1]), "%s: the outside is %.1f mm down, the middle is good" % [id, (good[-1] - outer[-1]) * 1000.0])
			else:
				var mid := _radii(b, 0.0, 0.033)
				ok(mid[-1] - mid[0] < 0.0012 and is_equal_approx(mid[-1], good[-1]), "%s: no groove deeper than %.1f mm" % [id, (mid[-1] - mid[0]) * 1000.0])
			_repaired(c, row[0])
			ok(_tire_meshes(c) == tires and not v.shown.has(row[1]), "%s: good tires after %s is repaired" % [id, row[0]])
		# panels
		for seed_: int in [2, 4]: # one hangs its hood crooked, one its fender
			c.car.seed = seed_
			_give(c, "sloppyFit", "panelGap")
			var k := v._crooked.duplicate()
			if not ok(not k.is_empty() and v.shown.has("panelGap"), "%s: a panel hangs crooked" % id):
				continue
			var n: Node3D = k.node
			var off := _moved(Transform3D.IDENTITY, n.transform * (k.home as Transform3D).affine_inverse(), k.box)
			ok(off[0] > 2.9 and off[0] < 6.6 and off[1] > 0.28 and off[1] < 0.62, "%s: %s is %.1f mm off and %.2f degrees" % [id, n.name, off[0], off[1]])
			var hang := n.transform
			_repaired(c, "sloppyFit")
			ok(n.transform.is_equal_approx(k.home), "%s: %s hangs straight again" % [id, n.name])
			_give(c, "bentFrame", "panelGap")
			ok(v._crooked.node == n and n.transform.is_equal_approx(hang), "%s: a bent frame looks just the same" % id)
			if k.hinge:
				c.set_open("hood", true, true)
				await tree().process_frame
				ok(rad_to_deg((hang.basis.inverse() * n.transform.basis).get_rotation_quaternion().get_angle()) > 20.0, "%s: the crooked hood opens" % id)
				c.set_open("hood", false, true)
				await tree().process_frame
				ok(n.transform.is_equal_approx(hang), "%s: and closes as crooked as before" % id)
				c.set_open("hood", true, true)
				_repaired(c, "bentFrame") # repaired with the hood up
				c.set_open("hood", false, true)
				await tree().process_frame
			else:
				_repaired(c, "bentFrame")
			ok(n.transform.is_equal_approx(k.home) and v._crooked.is_empty(), "%s: %s fits after the repair" % [id, n.name])
		ok(c.model.find_children("*", "", true, false).size() == nodes and v.shown.is_empty(), "%s: as many nodes as before, nothing shown: %s" % [id, v.shown])
		c.free()
		await tree().process_frame

## Not every car is torn, wet or crooked in the same place, and one car always in the same.
func test_places_come_from_the_seed() -> void:
	var c := _car("pico")
	var seats := {}
	var panels := {}
	var rails := {}
	for i in 10:
		c.car.seed = 100 + i
		for again in 2:
			for f: Array in [["seats", "tornSeats"], ["sloppyFit", "panelGap"], ["frameRot", "rottenRail"]]:
				_give(c, f[0], f[1])
			var at := str(_prints(c, "sign_tear").map(func(d: Node) -> Vector3: return c._to_model(d).origin.snappedf(0.001)))
			if again:
				ok(seats.has(at), "seed %d tears at the same place again" % c.car.seed)
			seats[at] = 1
			panels[v_name(c)] = 1
			rails[c._to_model(_prints(c, "sign_rot")[0]).origin.snappedf(0.001)] = 1
			for f: String in ["seats", "sloppyFit", "frameRot"]:
				_repaired(c, f)
	ok(seats.size() >= 8, "%d different tears on 10 cars" % seats.size())
	ok(panels.size() == 2, "hoods and fenders: %s" % [panels.keys()])
	ok(rails.size() >= 8, "%d different holes" % rails.size())
	c.free()

func v_name(c: Car) -> String:
	return String(c.visible_signs._crooked.node.name)

## The same through the door the game uses: Repair hears what was done and tells the car.
func test_repair_takes_the_others_away() -> void:
	var game: Node = tree().root.get_node("Game")
	var was := [game.g, game.extra]
	game.g = SimGame.new_game(3)
	game.extra = {"cars": {}}
	var signs := {"tires": ["baldTires"], "seats": ["tornSeats"], "screenSeal": ["dampCarpet"], "sloppyFit": ["panelGap"], "alignment": ["unevenTire"], "discs": ["scoredDisc"], "frameRot": ["rottenRail"]}
	var c := _car("goshawk", signs.duplicate(true))
	game.g.cars.append(c.car)
	var r := Repair.new()
	r.car = c
	for f: String in signs:
		var s: String = signs[f][0] # the bald tires go first: on them nobody sees that one edge is worn more
		ok(c.visible_signs.shown.has(s), "%s shows %s" % [f, s])
		r._events([{"type": "cured", "faults": [f], "parts": ["seat_l"], "grade": "oem", "care": 0.9}])
		ok(not c.visible_signs.shown.has(s), "%s is gone with %s: %s" % [s, f, c.visible_signs.shown])
	game._dirty = false # nothing of this is to be saved
	ok(_prints(c).is_empty() and c.visible_signs._crooked.is_empty(), "nothing is left on the car")
	r.free()
	c.free()
	game.g = was[0]
	game.extra = was[1]

## Plates somebody has welded on are still there when the career is loaded again, over the same two places.
func test_welded_plates_stay() -> void:
	for id: String in ["pico", "hauler", "cuneo"]:
		var d := SimCar.create(SimRng.make(7), id, "bench", 0.5)
		d.signs = {}
		var c := Car.make(d, JSON.parse_string(JSON.stringify({"plated": 0.8})))
		tree().root.add_child(c)
		c.add_engine()
		ok(c.visible_signs.shown.has("plated") or c.visible_signs._prints.has("plated"), "%s: the plates are there" % id)
		eq(c.find_children("bead", "MultiMeshInstance3D", true, false).size(), 2, "%s: welded round" % id)
		var plates := c.find_children("plate", "MeshInstance3D", true, false)
		var places := c.visible_signs.rot_places()
		eq(plates.size(), places.size(), "%s: one for each hole" % id)
		for i in mini(plates.size(), places.size()):
			var n: MeshInstance3D = plates[i]
			var at := c.to_local(n.to_global(n.get_aabb().get_center()))
			ok(absf(at.z - float(places[i][0])) < 0.03, "%s: over the hole at %.2f, not at %.2f" % [id, places[i][0], at.z])
		c.free()
