extends "res://tests/mech/base.gd"
## The eyes go round the car from one place to another, never through it. Flying from the engine to a wheel used to lead through doors and seats.
## Some cars alone: gd_copy.sh <mirror> --headless -s res://tests/mech/route.gd -- cuneo

var only: PackedStringArray = []

func test_a_straight_way_stays_straight() -> void:
	var way := ViewRoute.plan(Vector3(0, 1, 0), Vector3(1, 1, 0), AABB(Vector3(-1, 0, -2), Vector3(2, 1.4, 4)), Transform3D.IDENTITY, func(_a: Vector3, _b: Vector3) -> float: return 0.0)
	eq(way.size(), 2, "nothing in between")
	ok(ViewRoute.at(way, 0.25).is_equal_approx(Vector3(0.25, 1, 0)), "a quarter of the way")

func test_round_a_box() -> void:
	var hull := AABB(Vector3(-0.9, 0, -2), Vector3(1.8, 1.4, 4))
	var free := func(a: Vector3, b: Vector3) -> bool: return not hull.grow(-0.02).intersects_segment(a, b)
	var from := Vector3(-1.4, 0.5, -1.3)
	var to := Vector3(1.4, 0.5, 1.3)
	var way := ViewRoute.plan(from, to, hull, Transform3D.IDENTITY, func(a: Vector3, b: Vector3) -> float: return 0.0 if free.call(a, b) else ViewRoute.BLOCKED)
	ok(way.size() > 2 and way[0] == from and way[-1] == to, "round it, from here to there")
	var l := ViewRoute.length(way)
	ok(l < 9.0, "and not further than needed: %.1f m" % l)
	var was := from
	for i in range(1, 101):
		var p := ViewRoute.at(way, l * i / 100.0)
		ok(free.call(was, p), "step %d outside" % i)
		ok(p.distance_to(was) < l * 0.02, "step %d without a jump" % i)
		was = p
	ok(was.is_equal_approx(to), "and there")

func test_never_through_the_car() -> void:
	for f in DirAccess.get_files_at("res://vehicles/data"):
		var id := f.get_basename()
		if f.get_extension() == "json" and (only.is_empty() or id in only):
			await _car(id)

func _car(id: String) -> void:
	var t: Object = (load("res://tests/mech/test_pico.gd") as GDScript).new()
	t.model = id
	await t._set_up()
	var car: Node3D = t.car
	var v: AssemblyView = car.engine
	var w: WorkMode = t.work
	var rides := 0
	var through := []
	var slowest := 0
	var longest := 0.0
	for up: bool in [false, true]:
		if up:
			await t._stands()
		var stops: Array = ["valve_cover", "wheel_rr", "wheel_fl", "alternator", "wheel_rl", "battery", "wheel_fr"] if not up else ["caliper_fl", "disc_rr", "exhaust", "disc_fr", "starter", "disc_rl", "oil_pan"]
		stops = stops.filter(func(p: String) -> bool: return v.part_nodes.has(p))
		car.set_open(car.engine_lid(), true, true)
		for l: String in car.hinges:
			car.set_open(l, true, true)
		await tree().physics_frame
		await tree().physics_frame
		for p: String in stops:
			if not w.active:
				w.enter(v, t.box, t.cam, p)
			w.set_process(false)
			var began := Time.get_ticks_msec()
			w.focus_part(p)
			slowest = maxi(slowest, Time.get_ticks_msec() - began)
			rides += 1
			longest = maxf(longest, w._way_time)
			var way := w._way.duplicate()
			var was := w.camera.global_position
			var hits := {}
			for i in 200:
				w._place_camera(1.0 / 60.0)
				var now := w.camera.global_position
				if now.distance_to(was) > 0.0005:
					for pair: Array in [[was, now], [now, was]]:
						var hit := v._ray(pair[0], pair[1])
						if hit and not String(hit.collider.get_meta("part", "")).begins_with("hose"): # one may brush past your ear
							hits["%s %s" % [hit.collider.get_parent().name, String(hit.collider.get_meta("part", ""))]] = true
							if not hits.has("at"):
								hits["at"] = hit.position
				was = now
			ok(was.distance_to(w._eye(w._focus, w._yaw, w._pitch, w._dist)) < 0.03, "%s: the view arrives at the %s" % [id, p])
			if hits:
				through.append("%s: %s" % [p, hits])
				print("       %s: %s" % [p, way])
	print("       %s: %d rides, at most %.1f s, choosing at most %d ms%s" % [id, rides, longest, slowest, "" if through.is_empty() else ". THROUGH " + "; ".join(through)])
	ok(through.is_empty(), "%s: round the car, not through it: %s" % [id, through])
	t._tear_down()
