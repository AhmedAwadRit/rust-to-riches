extends "res://tests/mech/base.gd"
## Each instrument works itself through on the real car, and leaves the car as it was. The clock runs six times as fast.

const FAST := 6.0
const LIMIT := 120.0

var lay := Callable() ## (car): puts the engine somewhere else first

func _use(kind: String, faults: Array, stop_after := 0.0) -> Dictionary:
	var d := SimCar.create(SimRng.make(7), "pico", "bench", 0.3)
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
	var step := {"text": ""}
	m.hud.connect(func(method: String, args: Array) -> void:
		if method == "checklist":
			step.text = str(args[0]))
	var sump := {"on_ramps": false, "drawn": false}
	var clock := {"t": 0.0} # what the instrument has lived through, however slow the PC is
	var tick := func() -> void:
		clock.t += minf(m.get_process_delta_time(), 0.1)
		if kind == "ramps" and not sump.on_ramps and m.job and m.job.get("up") == 1.0 and m.job.get("_settle") == 0:
			sump.on_ramps = true
			sump.drawn = car.engine._own.oil_pan.all(func(n: MeshInstance3D) -> bool: return n.layers != 0)
		if clock.t > LIMIT and not m._away:
			ok(false, "%s hangs at %s" % [kind, step.text])
			m._away = true
	tree().process_frame.connect(tick)
	var done := await m.run(kind, car, cam)
	tree().process_frame.disconnect(tick)
	await m.done(cam)
	Engine.time_scale = 1.0
	if kind == "ramps" and stop_after == 0.0:
		ok(sump.on_ramps and sump.drawn, "from under the car you see the engine, though the hood is shut")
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
	var left := m.get_children().filter(func(n: Node) -> bool: return n is VisualInstance3D and (n as Node3D).is_visible_in_tree())
	eq(left.size(), 0, "%s: nothing left lying about" % kind)
	m.free()
	car.free()
	cam.free()
	return {"done": done, "took": clock.t, "notes": notes}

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
