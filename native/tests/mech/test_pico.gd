extends "res://tests/mech/base.gd"
## The real car: up on stands, a wheel, a brake and a seat with the mouse, the engine on its stand, and whether every bolt can be seen and reached.
## Cars are loaded here and not at the top: the car script needs the autoloads.

var car: Car
var work: WorkMode
var lifting: Lifting
var box: MechTools
var cam: Camera3D
var said := []
var kinds := {} ## extension: how many bolts want it

func _set_up(extra := {}, signs := {}) -> void:
	var d := SimCar.create(SimRng.make(7), "pico", "bench", 0.2)
	d.signs = signs
	d.body.rustLevel = 0.0
	car = Car.make(d, extra)
	tree().root.add_child(car)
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
