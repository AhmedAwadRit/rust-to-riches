extends "res://tests/mech/base.gd"
## You come to a car with a new part under your arm. What you see then has to be the place where it goes, on every car: not the carpet, not the underside of a shut hood.
## One car alone: gd_copy.sh <mirror> --headless -s res://tests/mech/first_look.gd -- cuneo

var only: PackedStringArray = []

func test_the_first_look_shows_where_to_begin() -> void:
	var slowest := 0
	for f in DirAccess.get_files_at("res://vehicles/data"):
		var id := f.get_basename()
		if f.get_extension() == "json" and (only.is_empty() or id in only):
			slowest = maxi(slowest, await _car(id))
	ok(slowest < 450, "choosing the view takes no longer than a blink, even on a busy computer: %d ms" % slowest)

func _car(id: String) -> int:
	var t: Object = (load("res://tests/mech/test_pico.gd") as GDScript).new()
	t.model = id
	await t._set_up()
	var car: Node3D = t.car
	var asm: Assembly = car.asm
	var v: AssemblyView = car.engine
	var w: WorkMode = t.work
	var poor := []
	var near := []
	var slowest := 0
	var n := 0
	# First on its wheels, then up on stands for what is reached from there.
	for up: bool in [false, true]:
		if up:
			await t._stands()
		for part: String in asm.part_ids:
			var where: String = asm.parts[part].get("where", "bay")
			if asm.parts[part].get("cures", []).is_empty() or not v.part_nodes.has(part) or (where in ["wheel", "under", "stand"]) != up:
				continue
			for l: String in car.hinges:
				car.set_open(l, false, true)
			car.open_for(part, true)
			await tree().physics_frame
			await tree().physics_frame
			if not w.active:
				w.enter(v, t.box, t.cam, part)
			var began := Time.get_ticks_msec()
			w.focus_part(part)
			var took := Time.get_ticks_msec() - began
			if took > 300: # something else on this computer may have cut in
				began = Time.get_ticks_msec()
				w.focus_part(part)
				took = mini(took, Time.get_ticks_msec() - began)
			slowest = maxi(slowest, took)
			n += 1
			var r := _share(w, asm, v, part)
			if r.best < 0.3:
				poor.append("%s (%s): %d %% of the best place to begin is in the open" % [part, where, roundi(r.best * 100)])
			ok(r.best > 0.0, "%s, %s: you see where to begin" % [id, part])
			if not v.shows(r.eye, r.eye + (w._focus - r.eye) * 0.25):
				near.append(part)
	print("       %s: %d parts, at most %d ms%s" % [id, n, slowest, ("" if poor.is_empty() else ". Little to see: " + "; ".join(poor)) + ("" if near.is_empty() else ". Something close in front: " + ", ".join(near))])
	t._tear_down()
	return slowest

## How much of what comes off first can be seen, from where the view was put.
func _share(w: WorkMode, asm: Assembly, v: AssemblyView, part: String) -> Dictionary:
	var eye: Vector3 = w._focus + Vector3(sin(w._yaw) * cos(w._pitch), sin(w._pitch), cos(w._yaw) * cos(w._pitch)) * w._dist
	var to := (eye - w._focus).normalized()
	var seen := func(s: Vector3) -> bool: return (eye - s).normalized().dot(to) > 0.92 and v.shows(eye, s)
	var best := 0.0
	for q: String in asm.path_to(part):
		if not asm.blockers(q).is_empty():
			continue
		var skin := v.skin(q, 40)
		best = maxf(best, minf(1.0, float(skin.filter(seen).size()) / maxf(1.0, skin.size() * 0.5))) # half of any body faces away
		for fid: String in asm.bolts_in(q):
			var h := v.seat_of(fid)
			if seen.call(h.origin + h.basis.y * 0.003):
				best = maxf(best, 0.5)
	return {"best": best, "eye": eye}

## The front shocks of the Cuneo grew through the paint of the fenders as soon as its wheels hung. The top of a shock stays where it is bolted.
func test_no_shock_comes_through_the_bodywork() -> void:
	for f in DirAccess.get_files_at("res://vehicles/data"):
		if f.get_extension() != "json":
			continue
		var t: Object = (load("res://tests/mech/test_pico.gd") as GDScript).new()
		t.model = f.get_basename()
		await t._set_up()
		var car: Node3D = t.car
		var v: AssemblyView = car.engine
		var tops := {}
		for p: String in car.asm.part_ids:
			if (p.begins_with("shock_") or p.begins_with("strut_")) and v.bolt_nodes.has(p + "_1"):
				tops[p + "_1"] = car.to_local(v.seat_of(p + "_1").origin)
		await t._stands()
		for h: String in car.hinges:
			car.set_open(h, false, true)
		await tree().physics_frame
		await tree().physics_frame
		ok(tops.size() >= 2, "%s has shocks" % t.model)
		for b: String in tops:
			var at := v.seat_of(b).origin
			ok(car.to_local(at).distance_to(tops[b]) < 0.02, "%s, %s: the top stays bolted to the car, %.3f m" % [t.model, b, car.to_local(at).distance_to(tops[b])])
			var over := PhysicsRayQueryParameters3D.create(at + Vector3.UP * 1.5, at + Vector3.UP * 0.012)
			ok(not car.get_world_3d().direct_space_state.intersect_ray(over).is_empty(), "%s, %s: and under the bodywork" % [t.model, b])
		t._tear_down()

## Rusted solid, rounded, or both: there is always one more thing to try, and in the end it comes out.
func test_no_bolt_is_a_dead_end() -> void:
	var box := MechTools.fresh(true)
	var w := WorkMode.new()
	w.tools = box
	w.loosen = true
	for f in DirAccess.get_files_at("res://vehicles/data"):
		if f.get_extension() != "json":
			continue
		var car: Node3D = load("res://play/car.gd").make(SimCar.create(SimRng.make(7), f.get_basename(), "bench", 0.2), {})
		tree().root.add_child(car)
		car.add_engine()
		var stuck := {}
		var seen := {}
		for id: String in car.asm.fasteners: # one of every kind, as bad as it gets
			var x: Dictionary = car.asm.fasteners[id]
			var kind := "%s %s %s %s" % [x.type, x.head, x.get("size", 0), Assembly.torque_of(x)]
			if seen.has(kind):
				continue
			seen[kind] = true
			for state: String in ["ok", "seized", "rounded"]:
				for rust: float in [0.0, 0.35, 0.6, 0.8, 1.0]:
					if state == "rounded" and x.head == "hand" or state == "seized" and rust < 0.5:
						continue
					w.asm = car.asm
					var s: Dictionary = car.asm.fs(id)
					s.merge({"turn": 1.0, "tight": 1.0, "rust": rust, "state": state}, true)
					for k: String in ["oil", "soak", "heat", "broke", "over", "dmg"]:
						s.erase(k)
					var way := []
					var out := false
					for i in 8:
						var b := w.best_tool(id)
						if b.tool == "":
							way.append(b.why)
							break
						way.append(b.tool)
						match b.tool:
							"penetrating_oil":
								s.oil = 1.0
								s.soak = 1.0
							"torch":
								s.heat = 1.0
							_:
								if s.state in ["snapped", "stripped"]:
									out = true
								else:
									var p: Dictionary = car.asm.predict(id, b.tool, b.socket)
									out = p.end == "moves"
									if p.end == "snaps":
										s.state = "snapped"
									elif p.end == "slips":
										s.state = "rounded"
						if out:
							break
					if not out:
						stuck[kind] = [state, rust, way]
		ok(stuck.is_empty(), "%s: every bolt comes out somehow: %s" % [f.get_basename(), stuck])
		print("       %s: %d kinds of bolt" % [f.get_basename(), seen.size()])
		car.free()
	w.free()
