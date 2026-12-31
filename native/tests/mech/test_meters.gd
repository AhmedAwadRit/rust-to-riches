extends "res://tests/mech/base.gd"
## Each instrument works itself through on the real car, and leaves the car as it was. The clock runs six times as fast.

const FAST := 6.0
const LIMIT := 120.0

var model := "pico"
var _engine := "" ## the one in the last car
var lay := Callable() ## (car): puts the engine somewhere else first

func _use(kind: String, faults: Array, stop_after := 0.0) -> Dictionary:
	var d := SimCar.create(SimRng.make(7), model, "bench", 0.3)
	if dice:
		d.seed = dice
	d.signs = {}
	for f: String in faults:
		d.signs[f] = SimFaults.FAULTS[f].signs.keys()
	var car := Car.make(d)
	tree().root.add_child(car)
	if lay.is_valid():
		lay.call(car)
	car.add_engine()
	var cam := Camera3D.new()
	tree().root.add_child(cam)
	cam.look_at_from_position(Vector3(-1.6, 1.6, -2.6), Vector3(0, 0.7, -0.8))
	cam.make_current()
	var m := Meters.new()
	tree().root.add_child(m)
	m.always_assist = stop_after == 0.0
	var notes := []
	m.read_off.connect(func(id: String, text: String) -> void: notes.append([id, text]))
	var parts := {}
	for id: String in car.engine.part_nodes:
		parts[id] = [car.engine.part_nodes[id].global_transform, car.engine.part_nodes[id].visible]
	await tree().physics_frame
	Engine.time_scale = FAST
	if stop_after > 0.0:
		tree().create_timer(stop_after).timeout.connect(func() -> void:
			var e := InputEventAction.new()
			e.action = "cancel"
			e.pressed = true
			m._input(e))
	eq(m.refusal(kind, car), "", "%s can be used now" % kind)
	_engine = car.asm.data.get("id", "")
	var step := {"text": ""}
	var hung := car.visible_signs._crooked.duplicate()
	var hangs: Transform3D = (hung.node as Node3D).transform if hung else Transform3D.IDENTITY
	m.hud.connect(func(method: String, args: Array) -> void:
		if method == "checklist":
			step.text = str(args[0]))
	var sump := {"on_ramps": false, "drawn": false, "chain": true}
	var clock := {"t": 0.0} # what the instrument has lived through, however slow the PC is
	var tick := func() -> void:
		clock.t += minf(m.get_process_delta_time(), 0.1)
		if kind == "ramps" and not sump.on_ramps and m.job and m.job.get("up") == 1.0 and m.job.get("_settle") == 0:
			sump.on_ramps = true
			sump.drawn = car.engine._own.oil_pan.all(func(n: MeshInstance3D) -> bool: return n.layers != 0)
		if kind == "pull" and m.job:
			sump.chain = m.job.get("clear_way")
		if clock.t > LIMIT and not m._away:
			ok(false, "%s hangs at %s" % [kind, step.text])
			m._away = true
	tree().process_frame.connect(tick)
	var done := await m.run(kind, car, cam)
	var out := {"result": m.result, "care": m.care}
	tree().process_frame.disconnect(tick)
	await m.done(cam)
	Engine.time_scale = 1.0
	if kind == "ramps" and stop_after == 0.0:
		ok(sump.on_ramps and sump.drawn, "from under the car you see the engine, though the hood is shut")
	ok(sump.chain, "%s: nothing of the car is in the way of the chain" % model)
	ok(not car.from_below, "%s: nobody lies under it any more" % kind)
	await tree().process_frame
	var moved := []
	for id: String in parts:
		var n: Node3D = car.engine.part_nodes[id]
		if n.global_position.distance_to((parts[id][0] as Transform3D).origin) > 0.003 or n.visible != parts[id][1]:
			moved.append(id)
	eq(moved, [], "%s: every part is where it was" % kind)
	ok(not car.engine_on, "%s: the engine is off again" % kind)
	ok(cam.current, "%s: you have your eyes back" % kind)
	if hung:
		hung_ones[String((hung.node as Node3D).name)] = true
		var goal: Transform3D = hung.home if m.result == "right" and kind == "panel" else hangs
		await tree().create_timer(1.0).timeout # its hood closes again
		var is_: Transform3D = (hung.node as Node3D).transform
		ok(is_.origin.distance_to(goal.origin) < 0.0004 and (is_.basis.x - goal.basis.x).length() + (is_.basis.z - goal.basis.z).length() < 0.0005, "%s: %s hangs %s" % [kind, (hung.node as Node3D).name, "straight" if m.result == "right" else "as before"])
	var left := m.get_children().filter(func(n: Node) -> bool: return n is VisualInstance3D and (n as Node3D).is_visible_in_tree())
	eq(left.size(), 0, "%s: nothing left lying about" % kind)
	m.free()
	car.free()
	cam.free()
	return {"done": done, "took": clock.t, "notes": notes, "result": out.result, "care": out.care}

func test_all_five_measure() -> void:
	for j: Array in [["multimeter", ["alternator"], 5], ["compression", ["rings"], 5], ["stethoscope", ["waterPump"], 1], ["scanner", ["vacuumLeak"], 9], ["ramps", ["exhaust"], 10]]:
		var r := await _use(j[0], j[1].filter(func(f: String) -> bool: return SimFaults.FAULTS.has(f)))
		ok(r.done, "%s: measured" % j[0])
		ok(r.took < 60.0, "%s: in %.0f s" % [j[0], r.took])
		eq(r.notes.size(), j[2], "%s: things read off, each of them once" % j[0])
		print("       %s, by itself in %.0f s: %s" % [j[0], r.took, "; ".join(r.notes.map(func(n: Array) -> String: return n[1]))])

func test_put_away_halfway() -> void:
	for kind: String in ["multimeter", "compression", "stethoscope", "scanner", "ramps"]:
		var r := await _use(kind, [], 3.0)
		ok(not r.done, "%s: put away, so nothing was measured" % kind)

## The same instruments on an engine that lies lengthwise, on one in the tail, and on one in the tail with the body above it. The battery stays in front.
func test_wherever_the_engine_is() -> void:
	for l: Array in [["lengthwise", Vector3(0, 0.45, -1.15), 90.0, {}], ["in the tail", Vector3(0, 0.45, 1.25), 90.0, {"engine_lid": "hatch"}], ["under the tail", Vector3(0, 0.40, 1.35), 0.0, {"engine_lid": "hatch", "engine_out": "back"}]]:
		lay = func(c: Node3D) -> void: lay_engine(c, l[1], l[2], l[3])
		for k: Array in [["multimeter", ["alternator"], 5], ["compression", ["rings"], 5], ["stethoscope", ["waterPump"], 1], ["scanner", ["vacuumLeak"], 9], ["ramps", ["exhaust"], 10]]:
			var r := await _use(k[0], k[1])
			ok(r.done and r.took < 70.0, "%s, %s: measured in %.0f s" % [l[0], k[0], r.took])
			eq(r.notes.size(), k[2], "%s, %s: things read off" % [l[0], k[0]])
			print("       %s, %s: %.0f s" % [l[0], k[0], r.took])
	lay = Callable()

## All of them on every car there is. Engines without a model yet are left out: that car gets the four-cylinder.
func test_every_car() -> void:
	for f in DirAccess.get_files_at("res://vehicles/data"):
		model = f.get_basename()
		if f.get_extension() != "json" or model == "pico" or not ResourceLoader.exists("res://assets/vehicles/%s.glb" % model):
			continue
		lay = func(c: Node3D) -> void:
			if not ResourceLoader.exists("res://assets/engines/%s.glb" % SimModels.MODELS.get(model, {}).get("engine", "i4")):
				(c.get("car") as Dictionary).model = "pico"
		for k: Array in [["multimeter", ["alternator"], 5], ["compression", ["rings"], 5], ["stethoscope", ["waterPump"], 1], ["scanner", ["vacuumLeak"], 9], ["ramps", ["exhaust"], 10]]:
			var r := await _use(k[0], k[1])
			ok(r.done and r.took < 70.0, "%s, %s: measured in %.0f s" % [model, k[0], r.took])
			var want: int = k[2]
			if k[0] == "compression": # one for each cylinder, and one with oil in it
				var id: String = SimModels.MODELS.get(model, {}).get("engine", "i4")
				var d := Assembly.load_data("res://mech/data/engines/%s.json" % (id if ResourceLoader.exists("res://assets/engines/%s.glb" % id) else "i4"))
				want = d.parts.filter(func(p: Dictionary) -> bool: return (p.id as String).begins_with("spark_plug_")).size() + 1
			eq(r.notes.size(), want, "%s, %s: things read off" % [model, k[0]])
		print("       %s: all five" % model)
	model = "pico"
	lay = Callable()

## An engine that has a model before the car it belongs to has one: lengthwise in the Pico and in the pickup, all five instruments.
func test_an_engine_that_waits_for_its_car() -> void:
	for engine in engines():
		if SimModels.MODELS.keys().any(func(id: String) -> bool: return SimModels.MODELS[id].get("engine", "i4") == engine and ResourceLoader.exists("res://assets/vehicles/%s.glb" % id)):
			continue
		var plugs: int = Assembly.load_data("res://mech/data/engines/%s.json" % engine).parts.filter(func(p: Dictionary) -> bool: return (p.id as String).begins_with("spark_plug_")).size()
		for where: String in ["pico", "hauler"]:
			model = where
			lay = func(c: Node3D) -> void:
				give_engine(c, engine)
				if where == "pico":
					lay_engine(c, Vector3(0, 0.45, -1.15), 90.0)
			for k: Array in [["multimeter", ["alternator"], 5], ["compression", ["rings"], plugs + 1], ["stethoscope", ["waterPump"], 1], ["scanner", ["vacuumLeak"], 9], ["ramps", ["exhaust"], 10]]:
				var r := await _use(k[0], k[1])
				eq(_engine, engine, "%s in the %s: that is the engine it has" % [engine, where])
				ok(r.done and r.took < 70.0, "%s in the %s, %s: measured in %.0f s" % [engine, where, k[0], r.took])
				eq(r.notes.size(), k[2], "%s in the %s, %s: things read off" % [engine, where, k[0]])
				print("       %s in the %s, %s: %.0f s, %d read off" % [engine, where, k[0], r.took, r.notes.size()])
	model = "pico"
	lay = Callable()

## What an engine has twice: with one of the two off you do not measure, and the leads of both banks come off and go on again.
func test_two_banks() -> void:
	for f in DirAccess.get_files_at("res://mech/data/engines"):
		var id := f.get_basename()
		var d := Assembly.load_data("res://mech/data/engines/" + f)
		var a := Assembly.create(d, SimCar.create(SimRng.make(7), "pico", "bench", 0.3))
		for what: String in ["cylinder_head", "valve_cover", "exhaust_manifold", "ignition_leads", "starter", "alternator", "oil_pan"]:
			ok(a.both(what).size() in [1, 2], "%s: %s is there: %s" % [id, what, a.both(what)])
	for f in DirAccess.get_files_at("res://vehicles/data"):
		var car_id := f.get_basename()
		var engine: String = SimModels.MODELS.get(car_id, {}).get("engine", "i4")
		if not ResourceLoader.exists("res://assets/engines/%s.glb" % engine) or not ResourceLoader.exists("res://assets/vehicles/%s.glb" % car_id):
			continue
		var c := Car.make(SimCar.create(SimRng.make(7), car_id, "bench", 0.3))
		tree().root.add_child(c)
		c.add_engine()
		var m := Meters.new()
		tree().root.add_child(m)
		eq(m.refusal("compression", c), "", "%s: ready to be measured" % car_id)
		for what: String in c.asm.both("cylinder_head"):
			c.asm.ps(what).on = false
			ok(m.refusal("compression", c) != "", "%s: not with the %s off" % [car_id, c.asm.name_of(what)])
			c.asm.ps(what).on = true
		for what: String in c.asm.both("ignition_leads"):
			c.asm.ps(what).on = false
			ok(m.refusal("scanner", c) != "", "%s: not with the %s off" % [car_id, c.asm.name_of(what)])
			c.asm.ps(what).on = true
		m.free()
		c.free()

## From underneath: every place the light goes to is a thing that this car really has, and it is where the light finds it.
func test_every_place_underneath_is_there() -> void:
	for f in DirAccess.get_files_at("res://vehicles/data"):
		var car_id := f.get_basename()
		if not ResourceLoader.exists("res://assets/vehicles/%s.glb" % car_id):
			continue
		var c := Car.make(SimCar.create(SimRng.make(7), car_id, "bench", 0.3))
		tree().root.add_child(c)
		c.add_engine()
		var r := Readings.of(c.car)
		for place: String in Readings.UNDER:
			for p in r.under(place):
				var there: Array = (p.nodes as Array).filter(func(id: String) -> bool: return c.find(id) is MeshInstance3D or c.engine.part_nodes.has(id))
				ok(not there.is_empty(), "%s: %s/%s sits on something: %s" % [car_id, place, p.id, p.nodes])
		c.free()

## Lying under any car: whatever is left to put the light on is in the picture, not beyond its edge where the hand cannot go.
func test_every_place_underneath_is_in_the_picture() -> void:
	var was := tree().root.size
	tree().root.size = Vector2i(1920, 1080) # without a window the picture is square, and more fits into it than on any monitor
	for f in DirAccess.get_files_at("res://vehicles/data"):
		var car_id := f.get_basename()
		if f.get_extension() != "json" or not ResourceLoader.exists("res://assets/vehicles/%s.glb" % car_id):
			continue
		var c := Car.make(SimCar.create(SimRng.make(7), car_id, "bench", 0.3))
		tree().root.add_child(c)
		c.add_engine()
		var m := Meters.new()
		tree().root.add_child(m)
		m.car = c
		var job: MeterJob = load("res://mech/meters/ramps.gd").new()
		job.m = m
		job.car = c
		job.r = Readings.of(c.car)
		job.up = 1.0
		await tree().physics_frame
		await tree().physics_frame
		ok(m._screen().is_equal_approx(Vector2(1920, 1080)), "a real screen, not %s" % m._screen())
		var turned := []
		for place: String in job.places:
			job.here = job.places.find(place)
			job._last_view = Transform3D.IDENTITY
			job._back = 0.0
			job.points[place] = []
			job._find(place)
			var looks := []
			while not job._open().is_empty():
				var view: Transform3D = job.view()
				var step: Dictionary = job.next()
				var p: Dictionary = job._open().filter(func(o: Dictionary) -> bool: return o.id == step.id)[0]
				var q := view.affine_inverse() * (p.at as Vector3)
				var on := Vector2(q.x * 9.0 / 16.0, q.y) / maxf(-q.z, 0.001) / tan(deg_to_rad(m.fov) * 0.5)
				ok(q.z < -0.1 and maxf(absf(on.x), absf(on.y)) < 0.9, "%s: %s/%s is in the picture: %s, %.2f m away" % [car_id, place, p.id, on, -q.z])
				ok(on.x < 1.0 - 2.0 * 420.0 / 1920.0, "%s: %s/%s is not behind the checklist: %.2f" % [car_id, place, p.id, on.x])
				if not looks.any(func(l: Transform3D) -> bool: return l.is_equal_approx(view)):
					looks.append(view)
				job.seen[place + "/" + p.id] = true
			ok(looks.size() <= 3, "%s: %s in %d looks" % [car_id, place, looks.size()])
			if looks.size() > 1 or job._back > 0.0:
				turned.append("%s %.2f m further back, %d looks" % [place, job._back, looks.size()])
		if turned:
			print("       %s: %s" % [car_id, ", ".join(turned)])
		m.free()
		c.free()
	tree().root.size = was

## With two banks the camera stands on the side where the plug is, and on no engine does it look at the lid of the air cleaner instead.
func test_every_plug_is_in_sight() -> void:
	for f in DirAccess.get_files_at("res://vehicles/data"):
		var car_id := f.get_basename()
		if not ResourceLoader.exists("res://assets/vehicles/%s.glb" % car_id):
			continue
		var c := Car.make(SimCar.create(SimRng.make(7), car_id, "bench", 0.3))
		tree().root.add_child(c)
		c.add_engine()
		var s: Array = c.info.get("size", [])
		ok(Lifting.size_of(c).is_equal_approx(Vector3(s[0], s[1], s[2])), "%s: measured by its own size" % car_id)
		var m := Meters.new()
		tree().root.add_child(m)
		m.car = c
		var job := MeterJob.new()
		job.m = m
		job.car = c
		await job.open_up()
		for id: String in c.engine.part_nodes:
			if id.begins_with("spark_plug_"):
				var p := job.place(id, 0, 56, 0.66)
				var off: float = c.to_local(p.at).x - (c.spots.engine as Vector3).x
				if c.asm.both("cylinder_head").size() == 2 and absf(c.engine_turn.x.z) > 0.7:
					ok(signf(p.yaw) == signf(off), "%s: %s is looked at from its own side" % [car_id, id])
				var from := c.to_global(m.eye(p.yaw, p.pitch, p.dist, c.to_local(p.at)))
				var hit := c.engine._ray(from, p.at)
				ok(hit.is_empty() or not str(hit.collider.get_meta("part", "")).begins_with("air_"), "%s: %s is not under the air cleaner from there" % [car_id, id])
		m.free()
		c.free()

# ---------- work that sets something right ----------

const SET := [["panel", "sloppyFit", "right"], ["panel", "bentFrame", "frame"], ["align", "alignment", "right"], ["align", "bentFrame", "frame"], ["align", "shocks", "fine"],
	["weld", "frameRot", "right"], ["weld", "shocks", "fine"], ["pull", "bentFrame", "right"], ["pull", "shocks", "fine"]]
var dice := 0     ## the car's own number, if it matters
var hung_ones := {} ## what hung crooked
const FEW := ["pico", "cuneo", "brute"] ## engine in front, engine in the tail, a big one. All of them take a quarter of an hour: RTR_ALL=1
var kinds: Array = [] ## and which work, for the same
var only: Array = [] ## models, for whoever looks into one of them

## Every car: the panel comes straight, the wheels come into line, and on a bent frame neither does and the job says so.
func test_set_right_on_every_car() -> void:
	for id: String in only if only else SimModels.MODELS.keys() if OS.has_environment("RTR_ALL") else FEW:
		model = id
		for row: Array in SET.filter(func(x: Array) -> bool: return kinds.is_empty() or x[0] in kinds):
			for n: int in [2, 4] if row[0] == "panel" else [0]: # one of the two hangs its hood crooked, the other one its fender
				dice = n
				await _sets_right(id, row)
	dice = 0
	model = "pico"
	if kinds.is_empty():
		eq(hung_ones.size(), 2, "hoods and fenders: %s" % [hung_ones])

func _sets_right(id: String, row: Array) -> void:
	var r := await _use(row[0], [row[1]])
	ok(r.done and r.result == row[2], "%s, %s with %s: %s" % [id, row[0], row[1], r.result])
	ok(r.took < 70.0, "%s, %s: in %.0f s" % [id, row[0], r.took])
	if row[2] == "right":
		ok(r.care > 0.4, "%s, %s: done well, %.2f" % [id, row[0], r.care])
	print("       %s, %s with %s: %s in %.0f s, care %.2f" % [id, row[0], row[1], r.result, r.took, r.care])

func test_set_right_put_away_halfway() -> void:
	model = "pico"
	for row: Array in [["panel", "sloppyFit"], ["align", "alignment"], ["weld", "frameRot"], ["pull", "bentFrame"]]:
		var r := await _use(row[0], [row[1]], 3.0)
		ok(not r.done and r.result == "", "%s: put away, so nothing was set right" % row[0])

## Nothing to do is said before you walk over.
func test_set_right_refuses() -> void:
	var d := SimCar.create(SimRng.make(7), "pico", "bench", 0.3)
	d.signs = {}
	var car := Car.make(d)
	tree().root.add_child(car)
	car.add_engine()
	var m := Meters.new()
	tree().root.add_child(m)
	ok(m.refusal("panel", car) != "", "straight panels: %s" % m.refusal("panel", car))
	eq(m.refusal("align", car), "", "the wheels can always be measured")
	car.asm.raise("stands")
	ok(m.refusal("align", car) != "", "on stands: %s" % m.refusal("align", car))
	m.free()
	car.free()
