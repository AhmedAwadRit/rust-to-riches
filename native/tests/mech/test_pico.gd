extends "res://tests/mech/base.gd"
## The real car: up on stands, a wheel, a brake and a seat with the mouse, the engine on its stand, and whether every bolt can be seen and reached.
## Cars are loaded here and not at the top: the car script needs the autoloads.

var car: Car
var work: WorkMode
var lifting: Lifting
var box: MechTools
var cam: Camera3D
var said := []
var lay := Callable() ## (car): puts the engine somewhere else first
var kinds := {} ## extension: how many bolts want it

func _set_up(extra := {}, signs := {}) -> void:
	var d := SimCar.create(SimRng.make(7), "pico", "bench", 0.2)
	d.signs = signs
	d.body.rustLevel = 0.0
	car = Car.make(d, extra)
	tree().root.add_child(car)
	if lay.is_valid():
		lay.call(car)
	car.add_engine()
	cam = Camera3D.new()
	tree().root.add_child(cam)
	cam.look_at_from_position(Vector3(-2.4, 1.5, -2.4), Vector3(0, 0.5, 0))
	box = MechTools.fresh(true)
	lifting = Lifting.new()
	tree().root.add_child(lifting)
	lifting.always_assist = true
	said = []
	lifting.hud.connect(func(m: String, a: Array) -> void:
		if m == "toast":
			said.append(a[0]))
	work = WorkMode.new()
	tree().root.add_child(work)
	work.message.connect(func(t: String, _k: String) -> void: said.append(t))
	await tree().physics_frame
	await tree().physics_frame

func _tear_down() -> void:
	work.free()
	lifting.free()
	car.free()
	cam.free()

## Puts it on four stands without the pumping.
func _stands() -> void:
	var s := lifting.state_of(car)
	Lifting.ground(car)
	for id: String in LiftState.IDS:
		s.stands[id] = LiftState.STAND
	s.settle()
	Lifting.pose(car, s)
	car.asm.state.lift = s.to_dict()
	car.asm.raise(s.how())
	await tree().physics_frame
	await tree().physics_frame

func _begin(part: String) -> void:
	work.enter(car.engine, box, cam, part)
	work.set_process(false)
	work.focus_part(part)
	for i in 60:
		work.tick(0.05)

## Works a part off with the mouse: every bolt with real strokes, then the pull. Returns the strokes it took.
func _by_hand(part: String) -> int:
	var strokes := 0
	var v := car.engine
	while not car.asm.bolts_in(part).is_empty() and strokes < 150:
		var fid: String = car.asm.bolts_in(part)[0]
		work.aim("fastener", fid)
		var b := work.best_tool(fid)
		if b.tool == "":
			ok(false, "nothing undoes %s: %s" % [fid, b.why])
			return strokes
		if b.tool == "impact_wrench":
			b.tool = "breaker_bar"
		work.choose_tool(b.tool)
		if b.socket > 0.0:
			work.choose_socket(b.socket)
		work.loosen = true
		work.press()
		if work.doing != WorkMode.Doing.TURNING:
			ok(false, "%s: %s" % [fid, said[-1] if said else "no answer"])
			return strokes
		while work.doing == WorkMode.Doing.TURNING and not work._halt and strokes < 150:
			strokes += 1
			for i in 24:
				_along(14.0 if i < 12 else -14.0)
				work.tick(1.0 / 60.0)
		work.release()
	work.aim("part", part)
	work.press()
	for i in 80:
		work.tick(1.0 / 60.0)
		if not car.asm.is_on(part):
			break
	work.release()
	ok(not car.asm.is_on(part), "%s is off after %d strokes" % [part, strokes])
	ok(v.held == part, "and in your hands")
	for i in 30:
		await tree().process_frame
	return strokes

func _along(px: float) -> void:
	if work._bolt != "":
		work.drag(work._round().normalized() * px * (1.0 if work.loosen else -1.0), work.cursor)

func _done_up(part: String) -> void:
	ok(MechDataCheck.do_up(car.asm, box, part), "%s is done up" % part)

# ---------- up and down ----------

func test_up_on_four_stands_and_down_again() -> void:
	await _set_up()
	var top := car.to_local(car.engine.seat_of("strut_fl_1").origin)
	var y := car.global_position.y
	ok(not car.asm.can_remove("wheel_fl").ok, "not with its weight on it: %s" % car.asm.can_remove("wheel_fl").why)
	ok(await lifting.up(car, cam), "up it goes")
	eq(car.asm.state.raised, "jack_stands", "the rules know")
	ok(car.global_position.y - y > 0.2, "%.2f m higher" % (car.global_position.y - y))
	var knuckle := car.find("knuckle_fl")
	ok(knuckle.position.y < car.spots.wheel_fl.y - 0.07, "the wheels hang down: %.3f" % (car.spots.wheel_fl.y - knuckle.position.y))
	ok(car.asm.reach("exhaust_front").ok, "you may go under")
	var nut := car.to_local(car.engine.seat_of("strut_fl_1").origin)
	ok(absf(nut.y - top.y) < 0.012, "the strut's top nut stays in the body: %.3f, was %.3f" % [nut.y, top.y])
	var again := Car.make(car.car, JSON.parse_string(JSON.stringify(car.remember())))
	tree().root.add_child(again)
	again.add_engine()
	lifting.restore(again)
	eq(again.asm.state.raised, "jack_stands", "a loaded game leaves it there")
	ok(absf(again.global_position.y - car.global_position.y) < 0.002, "at the same height")
	again.free()
	car.asm.ps("wheel_rr").on = false
	ok(not await lifting.down(car, cam), "not down on three wheels: %s" % said[-1])
	car.asm.ps("wheel_rr").on = true
	ok(await lifting.down(car, cam), "down again")
	eq(car.asm.state.raised, "", "on its wheels")
	ok(absf(car.global_position.y - y) < 0.002, "where it was")
	ok(absf(knuckle.position.y - car.spots.wheel_fl.y) < 0.002, "the wheels carry it")
	for id: String in car.engine._home:
		if not (car.engine._home[id] as Transform3D).is_equal_approx(car.engine.get_meta("level")[0][id]):
			ok(false, "%s did not go back to its place" % id)
	_tear_down()

func test_a_wheel_that_is_off_carries_nothing() -> void:
	await _set_up()
	await _stands()
	car.asm.ps("wheel_fl").on = false
	eq(Lifting.count_wheels(car), ["fl"], "one is off")
	ok(car.wheels.fl.node == null and car.wheels.fl.pos.y > 10.0, "its ray finds no road")
	ok(car.wheels.fr.node != null and car.wheels.fr.pos.is_equal_approx(car.spots.wheel_fr), "the others are where they were")
	ok(car._turning.fl.all(func(p: Array) -> bool: return not String(p[0].name).begins_with("part_wheel")), "and it does not roll on the blanket")
	car.asm.ps("wheel_fl").on = true
	eq(Lifting.count_wheels(car), [], "back on")
	ok(car.wheels.fl.node != null and car.wheels.fl.pos.is_equal_approx(car.spots.wheel_fl), "it carries again")
	_tear_down()

# ---------- by hand on the real car ----------

func test_a_wheel_and_a_front_brake() -> void:
	await _set_up()
	await _stands()
	_begin("wheel_fl")
	var list := {}
	for p: String in ["wheel_fl", "caliper_fl", "pads_fl", "disc_fl"]:
		work.focus_part(p)
		for i in 40:
			work.tick(0.05)
		list[p] = await _by_hand(p)
		work.put_down()
	print("       strokes by hand: %s" % list)
	ok(list.wheel_fl <= 60, "four wheel bolts in a sensible time")
	for p: String in ["disc_fl", "pads_fl", "caliper_fl"]:
		var r := car.engine.fit(p)
		ok(r.ok, "%s back: %s" % [p, r.why])
		_done_up(p)
	ok(car.engine.fit("wheel_fl").ok, "the wheel goes back")
	# Crossing over, in two rounds.
	eq(car.asm.next_to_tighten("wheel_fl"), {"id": "wheel_fl_1", "stop": 0.5}, "starts at the first")
	var order := []
	for i in 8:
		var n := car.asm.next_to_tighten("wheel_fl")
		order.append(String(n.id).right(1))
		car.asm.turn(n.id, "torque_wrench", 40000.0, {"stop": n.stop})
	eq("".join(order), "13241324", "crossing over, twice")
	var a: Vector3 = car.engine._bolt_home.wheel_fl_1.origin
	var b: Vector3 = car.engine._bolt_home.wheel_fl_3.origin
	var c: Vector3 = car.engine._bolt_home.wheel_fl_2.origin
	ok(a.distance_to(b) > a.distance_to(c) * 1.3, "1 and 3 face each other")
	eq(car.asm.order_quality("wheel_fl"), 1.0, "by the book")
	ok(car.asm.settled("wheel_fl"), "and tight")
	work.leave()
	_tear_down()

func test_a_seat() -> void:
	await _set_up()
	for d: String in ["door_l", "door_r"]:
		car.set_open(d, true, true)
	car.engine.zone = "cabin"
	await tree().physics_frame
	await tree().physics_frame
	_begin("seat_l")
	var n := await _by_hand("seat_l")
	print("       seat: %d strokes" % n)
	work.put_down()
	ok(car.engine.fit("seat_l").ok, "back in")
	_done_up("seat_l")
	work.leave()
	_tear_down()

func test_the_engine_comes_out() -> void:
	await _set_up()
	var home := car.engine_model.global_position
	ok(not await lifting.engine_out(car, cam), "still bolted in: %s" % said[-1])
	for p: String in car.asm.data.hoist.off:
		for q in car.asm.path_to(p):
			car.asm.ps(q).on = false
	car.engine.refresh()
	ok(await lifting.engine_out(car, cam), "out")
	ok(car.asm.state.engine_out, "the rules know")
	var seat := lifting.stand_pose()
	ok(car.engine_model.global_position.distance_to(seat.origin + Vector3.UP * 0.8) < 0.8, "it hangs on the stand: %s" % car.engine_model.global_position)
	ok(car.engine.bounds().get_center().distance_to(car.engine_model.global_position) < 0.6, "and that is where you look")
	ok(car.asm.reach("block").ok, "the block can be reached")
	ok(not car.asm.reach("wheel_fl").ok, "a wheel of the car cannot")
	var y := car.engine_model.global_basis.y
	car.engine.turner.call(90.0)
	ok(absf(y.dot(car.engine_model.global_basis.y)) < 0.01, "it turns on the stand")
	ok(await lifting.engine_in(car, cam), "back in: %s" % [said[-1] if said else ""])
	ok(car.engine_model.global_position.distance_to(home) < 0.001, "where it was")
	ok(not car.asm.state.engine_out, "the rules know that too")
	_tear_down()

## Where a point of a part (given where it is on a level car, in the car's space) is now.
func _now(id: String, at: Vector3) -> Vector3:
	var level: Transform3D = car.engine.get_meta("level")[0][id]
	return (car.engine._home[id] as Transform3D) * (level.affine_inverse() * at)

func _carrier(end: String) -> Node3D:
	return car.find("carrier_" + end)

func _rear_hangs(kind: String) -> void:
	lay = func(c: Node3D) -> void: lay_rear(c, kind)
	await _set_up()
	var v := car.engine
	var level := {"fl": 0.0, "fr": 0.0, "rl": 0.0, "rr": 0.0}
	Lifting.hang_wheels(car, level)
	var was := {}
	for id: String in v.part_nodes:
		was[id] = v._home[id]
	var bolts := v._bolt_home.duplicate()
	var straight := {"rl": _carrier("rl").transform, "rr": _carrier("rr").transform}
	for l: Array in [[0.09, 0.09], [0.08, 0.0], [0.0, 0.07], [0.03, 0.10]]:
		var lows := {"fl": 0.0, "fr": 0.0, "rl": l[0], "rr": l[1]}
		Lifting.hang_wheels(car, lows)
		var what := "%s, %d and %d mm" % [kind, l[0] * 1000, l[1] * 1000]
		for end: String in ["rl", "rr"]:
			var hub: Vector3 = car.spots["wheel_" + end]
			var wheel := _carrier(end)
			ok(absf(wheel.position.y - (hub.y - lows[end])) < 0.001, "%s: wheel %s hangs %.1f mm down" % [what, end, (hub.y - wheel.position.y) * 1000.0])
			ok(wheel.position.distance_to(hub) < lows[end] + 0.03, "%s: and stays under its arch" % what)
			var leader := "axle_rear" if kind == "axle" else "arm_" + end
			ok(_now(leader, hub).distance_to(wheel.position) < 0.001, "%s: %s still holds the wheel %s" % [what, leader, end])
			ok(wheel.basis.is_equal_approx(((v._home[leader] as Transform3D).basis * (was[leader] as Transform3D).basis.inverse()) * (straight[end] as Transform3D).basis), "%s: which leans with it" % what)
			for s: String in ["spring_" + end, "shock_" + end]:
				var foot: Vector3 = (was[s] as Transform3D).origin
				var top := foot + Vector3(0, (v._box[s] as AABB).end.y, 0)
				ok(_now(s, foot).distance_to(_now(leader, foot)) < 0.001, "%s: %s stands on %s" % [what, s, leader])
				ok(_now(s, top).distance_to(top) < 0.001, "%s: the top of %s stays in the body" % [what, s])
			var one: Vector3 = (bolts["arm_%s_1" % end] as Transform3D).origin
			var two: Vector3 = (bolts["arm_%s_2" % end] as Transform3D).origin
			ok((v._bolt_home["arm_%s_1" % end] as Transform3D).origin.distance_to(one) < 0.002, "%s: the front bolt of the %s arm stays in the body" % [what, end])
			if kind == "arms":
				ok((v._bolt_home["arm_%s_2" % end] as Transform3D).origin.distance_to(two) < 0.002, "%s: so does the outer one" % what)
				ok(lows[end] > 0.0 or (v._home[leader] as Transform3D).is_equal_approx(was[leader]), "%s: the arm of the side that carries does not move" % what)
				var shaft := "driveshaft_" + end
				var inner := Vector3(0.11 * signf(hub.x), hub.y, hub.z)
				ok(_now(shaft, hub).distance_to(wheel.position) < 0.001, "%s: the shaft stays in the hub: %.1f mm" % [what, _now(shaft, hub).distance_to(wheel.position) * 1000.0])
				ok(_now(shaft, inner).distance_to(inner) < 0.020, "%s: and slides in the differential by %.1f mm" % [what, _now(shaft, inner).distance_to(inner) * 1000.0])
			else:
				ok((v._bolt_home["arm_%s_2" % end] as Transform3D).origin.distance_to(_now("axle_rear", two)) < 0.002, "%s: the link stays on the axle: %.1f mm" % [what, (v._bolt_home["arm_%s_2" % end] as Transform3D).origin.distance_to(_now("axle_rear", two)) * 1000.0])
		if kind == "axle":
			var tilt := rad_to_deg((v._home.axle_rear as Transform3D).basis.x.signed_angle_to(Vector3.RIGHT, Vector3.BACK))
			ok(is_equal_approx(signf(tilt), signf(l[1] - l[0])) or l[0] == l[1] and absf(tilt) < 0.01, "%s: the axle leans %.1f degrees" % [what, tilt])
			var b: Vector3 = (bolts.panhard_2 as Transform3D).origin
			ok((v._bolt_home.panhard_1 as Transform3D).origin.distance_to((bolts.panhard_1 as Transform3D).origin) < 0.003, "%s: the Panhard rod stays on the body" % what)
			ok((v._bolt_home.panhard_2 as Transform3D).origin.distance_to(_now("axle_rear", b)) < 0.002, "%s: and on the axle: %.1f mm" % [what, (v._bolt_home.panhard_2 as Transform3D).origin.distance_to(_now("axle_rear", b)) * 1000.0])
	Lifting.hang_wheels(car, level)
	ok(v.part_nodes.keys().all(func(id: String) -> bool: return (v._home[id] as Transform3D).is_equal_approx(was[id])), "%s: back on its wheels, everything is where it was" % kind)
	ok(_carrier("rl").transform.is_equal_approx(straight.rl) and _carrier("rr").transform.is_equal_approx(straight.rr), "%s: and the wheels stand straight" % kind)
	await _stands()
	ok(_carrier("rl").position.y < (car.spots.wheel_rl as Vector3).y - 0.02, "%s: on four stands the rear wheels hang" % kind)
	_tear_down()
	lay = Callable()

func test_trailing_arms_follow_the_wheels() -> void:
	await _rear_hangs("arms")

func test_a_live_axle_follows_the_wheels() -> void:
	await _rear_hangs("axle")

func _loosen_engine() -> void:
	for p: String in car.asm.data.hoist.off:
		for q in car.asm.path_to(p):
			car.asm.ps(q).on = false
	car.engine.refresh()

## Out and in again, and every part ends where it was, turned as it was. Says where the engine was at its lowest and how it moved.
func _out_and_in(what: String) -> Dictionary:
	var was := car.engine_model.global_transform
	var log := {"hoist_z": 0.0, "high_inside": -INF, "far": 0.0, "inside": [], "last_list": [], "near": INF}
	var body := Rect2(-car.size.x / 2.0, -car.size.z / 2.0, car.size.x, car.size.z)
	var listen := func(method: String, args: Array) -> void:
		if method == "checklist" and not (args[0] as Array).is_empty():
			log.last_list = args[0]
	lifting.hud.connect(listen)
	var watch := func() -> void:
		var o := car.engine_model.global_position
		if lifting._hoist and lifting._hooked and lifting._path > 0.0 and lifting._path < 1.0:
			var hook := car.to_local(lifting._hoist.global_transform * Lifting.HOOK)
			var post := car.to_local(lifting._hoist.global_position)
			if lifting._path > 0.35 and body.grow(0.25).has_point(Vector2(hook.x, hook.z)):
				log.inside.append(["engine", snappedf(lifting._path, 0.01), hook])
			if lifting._path > 0.35 and body.has_point(Vector2(post.x, post.z)): # its legs belong under the car at first
				log.inside.append(["hoist", snappedf(lifting._path, 0.01), post])
		var eye := car.to_local(lifting.camera.global_position)
		if lifting._round and lifting._hooked and lifting._blend >= 1.0:
			log.near = minf(log.near, lifting.camera.global_position.distance_to(car.engine_model.global_position))
		if lifting._blend >= 1.0 and eye.y < 1.6 and body.has_point(Vector2(eye.x, eye.z)):
			log.inside.append(["eye", snappedf(lifting._path, 0.01), eye])
		var away := Vector2(o.x - was.origin.x, o.z - was.origin.z).length()
		log.far = maxf(log.far, absf(o.z - was.origin.z)) if o.y < was.origin.y + 0.03 else log.far
		if away < 0.5 and lifting._path <= 0.0:
			log.high_inside = maxf(log.high_inside, o.y - was.origin.y)
		if lifting._hoist and lifting._hooked and lifting._path <= 0.0:
			log.hoist_z = car.to_local(lifting._hoist.global_position).z
	tree().process_frame.connect(watch)
	ok(await lifting.engine_out(car, cam), "%s: out: %s" % [what, said[-1] if said else ""])
	ok(car.engine_model.global_transform.is_equal_approx(lifting._seat(0.0)), "%s: it hangs on the stand the way every engine does" % what)
	ok((car.engine_model.global_basis * Vector3.LEFT).dot(lifting.stand_pose().basis.z) > 0.99, "%s: gearbox to the plate" % what)
	ok(await lifting.engine_in(car, cam), "%s: in: %s" % [what, said[-1] if said else ""])
	tree().process_frame.disconnect(watch)
	lifting.hud.disconnect(listen)
	ok(car.engine_model.global_transform.is_equal_approx(was), "%s: back where it was, turned as it was: %s" % [what, car.engine_model.global_transform])
	return log

## A lengthwise engine: +X, the pulley side, points forward. What its data calls left, right and forward turns with it; what the car's data says does not.
func test_a_lengthwise_engine() -> void:
	lay = func(c: Node3D) -> void: lay_engine(c, Vector3(0, 0.45, -1.15), 90.0)
	await _set_up()
	var v := car.engine
	ok((car.engine_model.global_basis * Vector3.RIGHT).is_equal_approx(-car.global_basis.z), "the pulleys point forward")
	var turned := 0
	for id: String in v.part_nodes:
		var s: Array = car.asm.parts[id].get("slide", [0, 1, 0])
		var d := Vector3(s[0], s[1], s[2]).normalized()
		var of_car: bool = car.asm.parts[id].get("of", "") == "car"
		var want := (car.global_basis * (d if of_car else car.engine_turn * d)).normalized()
		if not v.way_out(id).is_equal_approx(want):
			ok(false, "%s comes off towards %s, not %s" % [id, v.way_out(id), want])
		var n: Node3D = v.part_nodes[id]
		var parent_way := ((n.get_parent() as Node3D).global_basis * (v._slide[id] as Vector3)).normalized()
		if parent_way.dot(want) < 0.999:
			ok(false, "%s slides towards %s, not %s" % [id, parent_way, want])
		turned += int(not of_car and absf(d.y) < 0.9)
	ok(turned > 10, "%d parts come off sideways or forward" % turned)
	car.set_open("hood", true, true)
	for id: String in ["valve_cover", "timing_belt"]:
		for q in car.asm.path_to(id):
			if q != id:
				car.asm.ps(q).on = false
		v.refresh()
		await tree().physics_frame
		await tree().physics_frame
		var n: Node3D = v.part_nodes[id]
		var home := n.global_transform
		_begin(id)
		var eye := work.camera.global_position - v.part_center(id)
		ok(eye.normalized().dot(v.way_out(id)) > 0.25, "%s: you look at the side it comes off, not along it: %.2f" % [id, eye.normalized().dot(v.way_out(id))])
		var strokes := await _by_hand(id)
		work.leave()
		work.put_down()
		ok(v.fit(id).ok, "%s: back on" % id)
		while v.busy():
			await tree().process_frame
		_done_up(id)
		v.refresh()
		ok(n.global_transform.origin.distance_to(home.origin) < 0.001 and n.global_basis.is_equal_approx(home.basis), "%s: where it was, after %d strokes: %.4f m off" % [id, strokes, n.global_position.distance_to(home.origin)])
	_loosen_engine()
	var log := await _out_and_in("lengthwise")
	ok(log.inside == [], "neither the engine, nor the hoist, nor your eyes went through the car: %s" % [log.inside.slice(0, 4)])
	eq(log.last_list.filter(func(i: Dictionary) -> bool: return not i.done), [], "every step ticked at the end")
	_tear_down()
	lay = Callable()

## In the tail under a lid: straight up, with the hoist behind the car.
func test_an_engine_in_the_tail() -> void:
	lay = func(c: Node3D) -> void: lay_engine(c, Vector3(0, 0.45, 1.25), 90.0, {"engine_lid": "hatch"})
	await _set_up()
	_loosen_engine()
	var log := await _out_and_in("tail")
	ok(car.is_open("hatch") and not car.is_open("hood"), "the lid over the engine is open, the hood is not")
	ok(log.inside == [], "neither the engine, nor the hoist, nor your eyes went through the car: %s" % [log.inside.slice(0, 4)])
	eq(log.last_list.filter(func(i: Dictionary) -> bool: return not i.done), [], "every step ticked at the end")
	ok(log.hoist_z > car.spots.engine.z + 0.4, "the hoist stands behind the car: %.2f" % log.hoist_z)
	ok(log.high_inside > 0.5, "it went straight up")
	_tear_down()
	lay = Callable()

## In the tail under the body: a panel off, out on the jack, then up.
func test_an_engine_that_comes_out_backwards() -> void:
	lay = func(c: Node3D) -> void: lay_engine(c, Vector3(0, 0.40, 1.30), 0.0, {"engine_lid": "hatch", "engine_out": "back", "engine_ties": ["seat_l"]})
	await _set_up()
	lifting.refusal("out", car)
	for p: String in car.asm.data.hoist.off:
		if p != "seat_l":
			for q in car.asm.path_to(p):
				car.asm.ps(q).on = false
	car.engine.refresh()
	ok("seat" in lifting.refusal("out", car).to_lower(), "a panel in the way counts: %s" % lifting.refusal("out", car))
	_loosen_engine()
	var log := await _out_and_in("backwards")
	ok(log.inside == [], "neither the engine, nor the hoist, nor your eyes went through the car: %s" % [log.inside.slice(0, 4)])
	eq(log.last_list.filter(func(i: Dictionary) -> bool: return not i.done), [], "every step ticked at the end")
	ok(log.near > 1.4, "and it never came closer to your eyes than %.2f m" % log.near)
	ok(log.far > Lifting.OUT_BY - 0.05, "it came out %.2f m on the jack" % log.far)
	ok(log.high_inside < 0.05, "and never went up under the body: %.2f" % log.high_inside)
	ok(log.hoist_z > car.spots.engine.z + Lifting.OUT_BY + 0.4, "the hoist stands behind it: %.2f" % log.hoist_z)
	ok(not lifting._jack.visible, "the jack is gone again")
	_tear_down()
	lay = Callable()

# ---------- can you see it, and does a tool go on? ----------

## For every fastener of the chassis: with everything before it off, from how many of 160 directions is it visible, and how far can a handle swing?
func test_every_bolt_can_be_reached() -> void:
	await _set_up()
	for d: String in ["door_l", "door_r", "hood", "hatch"]:
		car.set_open(d, true, true)
	await _stands()
	var v := car.engine
	kinds = {}
	var hard := []
	var none := []
	var n := 0
	var was: Dictionary = car.asm.state.parts.duplicate(true)
	for part: String in car.asm.part_ids:
		if car.asm.ps(part).fasteners.is_empty() or not v.part_nodes.has(part) or car.asm.parts[part].get("where", "bay") == "stand":
			continue
		car.asm.state.parts = was.duplicate(true)
		for q in car.asm.path_to(part):
			if q != part:
				car.asm.ps(q).on = false
		# What is off is out of the way, not on a blanket under your nose.
		for q: String in v.part_nodes:
			var hit := v.part_nodes[q].get_node_or_null("hit") as StaticBody3D
			if hit:
				hit.collision_layer = AssemblyView.LAYER if car.asm.is_on(q) else 0
		await tree().physics_frame
		await tree().physics_frame
		for fid: String in car.asm.ps(part).fasteners:
			n += 1
			var r := _reach(fid)
			var line := "%s (%s): %d of %d views, %s%s" % [fid, car.asm.parts[part].get("where", "bay"), r.seen, r.of, r.tool, "" if r.by.is_empty() else ". In the way: " + ", ".join(r.by)]
			if r.seen == 0 or r.arc < 15:
				none.append(line)
			elif r.seen < 4 or r.arc < 45:
				hard.append(line)
	print("       %d fasteners looked at; extensions: %s" % [n, kinds])
	print("       cannot be seen, or no tool goes on: %s" % ("none" if none.is_empty() else ""))
	for s: String in none:
		print("         ", s)
	print("       narrow: %s" % ("none" if hard.is_empty() else ""))
	for s: String in hard:
		print("         ", s)
	for s: String in none + hard:
		for p: String in ["wheel_f", "wheel_r", "caliper_f", "disc_f", "seat_"]:
			ok(not s.begins_with(p), s)
	_tear_down()

func _reach(fid: String) -> Dictionary:
	var v := car.engine
	var f: Dictionary = car.asm.fasteners[fid]
	var own: String = f.part if not v.bolt_nodes.has(fid) else ""
	var seat := v.seat_of(fid)
	var up := seat.basis.y
	var p := seat.origin + up * 0.004
	var seen := 0
	var of := 160
	var by := {}
	var side := up.cross(Vector3.UP if absf(up.y) < 0.9 else Vector3.RIGHT).normalized()
	for i in of: # directions spread evenly over the half that faces the head
		var y := 1.0 - (i + 0.5) / of * 0.94
		var a := i * 2.39996
		var d := up * y + (side * cos(a) + up.cross(side) * sin(a)) * sqrt(1.0 - y * y)
		for far: float in [0.6, 0.4, 0.22]:
			var eye := p + d * far
			if eye.y > 0.06 and _clear(eye, p, own):
				seen += 1
				break
	var out := {"seen": seen, "of": of, "arc": 360.0, "tool": "by hand", "by": []}
	if f.type in ["clip", "connector", "clamp", "filter"] or f.get("head", "") == "hand":
		pass # fingers and pliers go in from any side
	elif f.get("head", "") in ["slotted", "phillips"]:
		out.arc = 360.0 if _clear(p + up * 0.20, p + up * 0.01, own) else 0.0
		out.tool = "screwdriver %s" % ("goes on" if out.arc > 0.0 else "does not go on")
	else:
		var r := v.room(fid, 0.24, side)
		out.arc = r.arc
		out.tool = "%s swings %d deg" % ["ring spanner" if r.ext < 0.0 else "ratchet on a %d mm extension" % (r.ext * 1000.0), r.arc]
		kinds[r.ext] = kinds.get(r.ext, 0) + 1
	if seen < 4 or out.arc < 45.0: # what is it that is so close?
		for i in 24:
			var a := TAU * i / 8.0
			var d := [up, (up + side * cos(a) + up.cross(side) * sin(a)).normalized(), side * cos(a) + up.cross(side) * sin(a)][i / 8] as Vector3
			var hit := v._ray(p + up * 0.006, p + up * 0.006 + d * 0.24)
			if hit:
				var id: String = hit.collider.get_meta("part", "")
				by[id if id else "the body"] = true
		out.by = by.keys()
	if seen == 0: # where it sits, and what lies over it
		var over := v._ray(p + up * 0.6, p)
		var own_node := v.bolt_nodes.has(fid)
		out.tool += ". It is at %s, points to %s, %s" % [car.to_local(seat.origin).snapped(Vector3.ONE * 0.01), (car.global_basis.inverse() * up).snapped(Vector3.ONE * 0.1),
			"free from straight above, below %.2f m of the floor" % p.y if over.is_empty() else "%d mm under %s" % [over.position.distance_to(p) * 1000.0, over.collider.get_meta("part", "") if over.collider.get_meta("part", "") else "the body"]]
		if not own_node:
			out.tool += " (no node of its own)"
	return out

## Nothing between two points. The last few millimeters round the head do not count.
func _clear(from: Vector3, to: Vector3, own: String) -> bool:
	var hit := car.engine._ray(from, to)
	return hit.is_empty() or hit.position.distance_to(to) < 0.006 or (own != "" and hit.collider.get_meta("part", "") == own)

func test_brush_and_scraper_on_the_real_engine() -> void:
	await _set_up()
	car.set_open("hood", true, true)
	var a := car.asm
	for id: String in ["valve_cover", "valve_cover_gasket", "oil_cap"]:
		a.ps(id).dirt = 0.9
	await tree().physics_frame
	await tree().physics_frame
	work.enter(car.engine, box, cam, "valve_cover")
	work.set_process(false)
	work.orbit(PI + 0.25, 0.85, 0.75)
	for i in 60:
		work.tick(0.05)
	work.choose_tool("parts_brush")
	_rub_over("part", "valve_cover", car.engine.part_center("valve_cover"))
	eq(a.ps("valve_cover").dirt, 0.0, "the cover is clean")
	for q in a.path_to("valve_cover_gasket"):
		for f in a.bolts_in(q):
			MechDataCheck.undo(a, box, f)
		a.remove(q)
	car.engine.refresh()
	await tree().physics_frame
	await tree().physics_frame
	work.choose_tool("ratchet")
	_rub_over("face", "valve_cover_gasket", car.engine.face_bounds("valve_cover_gasket").get_center())
	eq(a.ps("valve_cover_gasket").face, 0.0, "the old gasket is off")
	work.leave()
	_tear_down()

## Rubs in circles that slowly walk over the thing, as a hand would, for a minute at most.
func _rub_over(kind: String, id: String, at: Vector3) -> void:
	var mid := work.camera.unproject_position(at)
	work.cursor = mid
	work.aim(kind, id)
	work.press()
	eq(work.doing, WorkMode.Doing.CLEANING, "rubbing the %s" % id)
	var t := 0.0
	var met := {}
	while t < 60.0 and work.doing == WorkMode.Doing.CLEANING and not work._halt:
		t += 1.0 / 60.0
		var to := mid + Vector2(sin(t * 0.7) * 190.0 + sin(t * 11.0) * 60.0, cos(t * 0.45) * 60.0 + cos(t * 11.0) * 40.0)
		work.drag(to - work.cursor, to)
		work.tick(1.0 / 60.0)
		var h := car.engine.touch(work.camera, to)
		met["%s %s" % [h.kind, h.id]] = met.get("%s %s" % [h.kind, h.id], 0) + 1
	print("       %s %s: %.0f s of rubbing, over %s" % [kind, id, t, met])
	work.release()
	work.tick(0.05)
