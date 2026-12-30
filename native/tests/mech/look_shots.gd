extends Node3D
## Pictures of the instruments, the jack and the cleaning at work on a real car, in the real renderer:
##   GD_SIZE=1920x1080 gd_copy.sh <copy> -s res://tests/mech/look_car.gd -- <folder for the pictures> [names, comma separated]
## look_car.gd only starts this: a main script is read before the autoloads exist, and the car needs them.

var out := ""
var only: PackedStringArray = []
var lay := [] ## [where, degrees, what the car's file says]: the engine somewhere else than a Pico has it
var stage: Node3D
var cam: Camera3D

var root: Window

func _ready() -> void:
	root = get_tree().root
	_go.call_deferred()

func _go() -> void:
	var a := OS.get_cmdline_user_args()
	out = a[0]
	only = a[1].split(",") if a.size() > 1 else PackedStringArray()
	root.unfocusable = true
	root.size = Vector2i(1920, 1080)
	root.msaa_3d = Viewport.MSAA_4X
	for m in get_script().get_script_method_list():
		if m.name.begins_with("shot_") and (only.is_empty() or m.name.trim_prefix("shot_") in only):
			_stage()
			await call(m.name)
			stage.queue_free()
			await get_tree().process_frame
	get_tree().quit(0)

## A concrete floor, a garage's worth of gray around it, two lamps overhead and the light clipped to the hood.
func _stage() -> void:
	stage = Node3D.new()
	root.add_child(stage)
	preload("res://tests/mech/look.gd").light(stage)
	for c in stage.get_children():
		if c is SpotLight3D:
			c.position = Vector3(1.6 * signf(c.position.x), 2.9, -2.6 if c.position.x < 0.0 else 0.6)
			c.spot_range = 9.0
			c.light_energy *= 3.0
			c.look_at(Vector3(0, 0.6, -0.8))
	var f := MeshInstance3D.new()
	var p := PlaneMesh.new()
	p.size = Vector2(12, 12)
	f.mesh = p
	var m := StandardMaterial3D.new()
	m.albedo_color = Color("6b6a66")
	m.roughness = 0.85
	f.material_override = m
	stage.add_child(f)
	cam = Camera3D.new()
	cam.near = 0.02
	cam.fov = 65
	stage.add_child(cam)
	cam.look_at_from_position(Vector3(0.9, 1.65, -2.9), Vector3(0, 0.8, -1.2))
	cam.make_current()

func _car(faults: Array, seed_value := 7, model := "pico") -> Car:
	var d := SimCar.create(SimRng.make(seed_value), model, "look", 0.45)
	d.signs = {}
	for f: String in faults:
		d.signs[f] = SimFaults.FAULTS[f].signs.keys()
	var c := Car.make(d)
	stage.add_child(c)
	if lay:
		preload("res://tests/mech/base.gd").lay_engine(c, lay[0], lay[1], lay[2])
	return c

func snap(name: String, frames := 10) -> void:
	for i in frames:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out.path_join(name + ".png"))
	print("saved ", name)

func shot_bay() -> void:
	var c := _car([])
	c.set_open("hood", true, true)
	c.add_engine()
	var e: Vector3 = c.spots.engine
	for v: Array in [["above", Vector3(0.05, 1.45, -2.15), e + Vector3(0, 0.2, 0.05), 44.0], ["left", Vector3(-0.75, 1.4, -2.0), e + Vector3(-0.15, 0.2, 0.15), 44.0], ["right", Vector3(0.8, 1.4, -2.0), e + Vector3(0.1, 0.2, 0.1), 44.0],
			["front", Vector3(0.1, 1.0, -2.45), e + Vector3(0.0, 0.1, 0.0), 44.0]]:
		cam.fov = v[3]
		cam.look_at_from_position(v[1], v[2])
		await snap("bay_" + v[0], 14)
	for id: String in ["battery", "engine", "dash"]:
		print(id, c.spots[id])
	for p: String in ["starter", "alternator", "fan_belt", "water_pump", "oil_pan", "exhaust_manifold", "heat_shield", "valve_cover", "carburetor", "intake_manifold", "spark_plug_1", "ignition_leads", "distributor"]:
		print(p, " ", c.engine.part_center(p).snapped(Vector3.ONE * 0.001))
	for n: String in ["part_fuse_box", "part_battery_lead_pos", "part_battery_lead_neg", "part_loom", "part_radiator"]:
		print(n, " ", c.here(c.find(n)) if c.find(n) else null)

## Lets an instrument work by itself and takes pictures on the way: at every new step, and at the end.
func _measure(kind: String, faults: Array, seed_value := 7, most := 12, model := "pico", as_name := "") -> void:
	var c := _car(faults, seed_value, model)
	var hud: Node = (load("res://ui/hud.tscn") as PackedScene).instantiate()
	root.add_child(hud)
	var m := Meters.new()
	stage.add_child(m)
	m.hud.connect(func(method: String, args: Array) -> void: hud.callv(method, args))
	m.read_off.connect(func(id: String, text: String) -> void: print("   ", id, " = ", text))
	m.always_assist = true
	var state := {"over": false, "ok": false}
	var t0 := Time.get_ticks_msec()
	var run := func() -> void:
		state.ok = await m.run(kind, c, cam)
		state.over = true
	run.call()
	var last := ""
	var shots := 0
	var frames := 0
	while not state.over and Time.get_ticks_msec() - t0 < 120000:
		await get_tree().process_frame
		if m.job == null or not m.job.ready:
			continue
		var now := str(m.job.items().filter(func(i: Dictionary) -> bool: return i.get("now", false)).map(func(i: Dictionary) -> String: return i.text)) + str(m.job.next().get("prompt", {}).get("verb", ""))
		frames = frames if now == last and m.walking() else frames + 1 if now == last else 0 # not on the way to the next place
		last = now
		if frames == 24 and shots < most:
			shots += 1
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_png(out.path_join("%s_%02d.png" % [as_name if as_name else kind, shots]))
	print("%s: %s after %.1f s, %d pictures" % [kind, state.ok, (Time.get_ticks_msec() - t0) / 1000.0, shots])
	for n: Node in [m, hud, c]:
		if is_instance_valid(n) and not n.is_queued_for_deletion():
			n.queue_free()
	await get_tree().process_frame

## Lets the lifting gear work by itself. `job` starts it; a picture at every new line of the list, and every `gap` seconds in between.
func _heave(name: String, l: Lifting, job: Callable, gap := 2.5, most := 14) -> void:
	var state := {"over": false, "ok": false, "now": ""}
	l.hud.connect(func(method: String, args: Array) -> void:
		if method == "checklist":
			state.now = str((args[0] as Array).filter(func(i: Dictionary) -> bool: return i.get("now", false)).map(func(i: Dictionary) -> String: return i.text))
		elif method == "toast":
			print("   says: ", args[0]))
	var run := func() -> void:
		state.ok = await job.call()
		state.over = true
	var t0 := Time.get_ticks_msec()
	run.call()
	var last := ""
	var shots := 0
	var since := 0.0
	while not state.over and Time.get_ticks_msec() - t0 < 150000:
		await get_tree().process_frame
		since += minf(get_process_delta_time(), 0.1)
		if (state.now != last and since > 0.5) or since > gap:
			last = state.now
			since = 0.0
			shots += 1
			if shots <= most:
				await RenderingServer.frame_post_draw
				root.get_texture().get_image().save_png(out.path_join("%s_%02d.png" % [name, shots]))
	print("%s: %s after %.1f s, %d pictures" % [name, state.ok, (Time.get_ticks_msec() - t0) / 1000.0, mini(shots, most)])

func _lifting(c: Car) -> Array:
	var hud: Node = (load("res://ui/hud.tscn") as PackedScene).instantiate()
	root.add_child(hud)
	var l := Lifting.new()
	stage.add_child(l)
	l.hud.connect(func(method: String, args: Array) -> void: hud.callv(method, args))
	l.always_assist = true
	c.add_engine()
	return [l, hud]

func shot_lift() -> void:
	var c := _car([])
	var x := _lifting(c)
	await _heave("lift", x[0], func() -> bool: return await x[0].up(c, cam))
	cam.fov = 50
	cam.look_at_from_position(Vector3(-3.3, 0.75, -3.1), Vector3(0, 0.55, 0))
	cam.make_current()
	await snap("lift_done", 20)
	cam.look_at_from_position(Vector3(-1.5, 0.45, -1.9), Vector3(-0.6, 0.45, -1.1))
	await snap("lift_wheel", 10)
	await _heave("lower", x[0], func() -> bool: return await x[0].down(c, cam), 5.0, 6)
	x[1].queue_free()

func shot_hoist() -> void:
	var c := _car([])
	c.set_open("hood", true, true)
	var x := _lifting(c)
	for p: String in c.asm.data.hoist.off:
		for q in c.asm.path_to(p):
			c.asm.ps(q).on = false
	c.engine.refresh()
	await _heave("hoist", x[0], func() -> bool: return await x[0].engine_out(c, cam), 2.2)
	await get_tree().create_timer(1.0).timeout
	for m: MeshInstance3D in stage.find_children("*", "MeshInstance3D", true, false):
		var b := m.global_transform * m.get_aabb()
		if m.is_visible_in_tree() and b.get_center().y < 0.12 and b.size.y < 0.05 and b.size.x > 0.12 and b.size.x < 0.7:
			print("   flat on the floor: ", m.get_path().get_concatenated_names().right(70), " ", b.get_center().snapped(Vector3.ONE * 0.01), " ", b.size.snapped(Vector3.ONE * 0.01))
	var e: Vector3 = c.engine_model.global_position
	cam.fov = 50
	cam.look_at_from_position(e + Vector3(-1.5, 0.75, 1.1), e)
	cam.make_current()
	await snap("hoist_stand", 20)
	c.engine.turner.call(75.0)
	await snap("hoist_turned", 10)
	x[1].queue_free()

## The same in the real garage, with its own hoist and stand.
func shot_garage() -> void:
	for n in stage.get_children():
		if n != cam:
			n.free()
	var room := (load("res://world/garage/garage.tscn") as PackedScene).instantiate() as Node3D
	stage.add_child(room)
	var c := _car([])
	var bay := room.find_child("bay_2", true, false) as Node3D
	room.set("junk_bay_2", false)
	c.global_transform = bay.global_transform
	print("bay ", bay.global_transform, " stand ", (room.find_child("engine_stand", true, false) as Node3D).global_transform)
	c.set_open("hood", true, true)
	var x := _lifting(c)
	x[0].garage = room
	for p: String in c.asm.data.hoist.off:
		for q in c.asm.path_to(p):
			c.asm.ps(q).on = false
	c.engine.refresh()
	await _heave("garage", x[0], func() -> bool: return await x[0].engine_out(c, cam), 2.4)
	await get_tree().create_timer(1.0).timeout
	var e: Vector3 = c.engine_model.global_position
	cam.fov = 55
	for v: Array in [["garage_stand", c.global_position + Vector3(0, 1.7, 0)], ["garage_stand_2", e + Vector3(1.3, 0.8, 1.0)]]:
		var from: Vector3 = v[1]
		cam.look_at_from_position(e + (from - e).limit_length(1.9), e)
		cam.make_current()
		await snap(v[0], 25)
	x[1].queue_free()

## Hands on the car itself: a wheel, the brake behind it, a seat.
func shot_hands() -> void:
	var c := _car(["discs"])
	var x := _lifting(c)
	var l: Lifting = x[0]
	var st := l.state_of(c)
	Lifting.ground(c)
	for id: String in LiftState.IDS:
		st.stands[id] = LiftState.STAND
	st.settle()
	Lifting.pose(c, st)
	l._show_stands(c)
	c.asm.raise(st.how())
	c.set_open("door_l", true, true)
	var box := MechTools.fresh(true)
	var w := WorkMode.new()
	stage.add_child(w)
	w.hover_changed.connect(func(i: Dictionary) -> void: x[1].work_hover(i))
	w.tool_changed.connect(func(i: Dictionary) -> void: x[1].tool(i))
	c.at_work(true)
	w.enter(c.engine, box, cam, "wheel_fl")
	for p: Array in [["wheel_fl", "wheel_fl_1"], ["caliper_fl", "caliper_fl_1"], ["pads_fl", ""], ["disc_fl", "disc_fl_1"], ["hub_fl", "hub_fl_1"], ["arm_fl", "arm_fl_1"], ["strut_fl", "strut_fl_1"], ["seat_l", "seat_l_1"]]:
		c.set_open("hood", p[0] == "strut_fl", true)
		for q in c.asm.path_to(p[0]):
			if q != p[0]:
				c.asm.ps(q).on = false
		c.engine.refresh()
		w.focus_part(p[0])
		await snap("hands_" + p[0], 50)
		if p[1] != "":
			w.aim("fastener", p[1])
			var b := w.best_tool(p[1])
			w.choose_tool("breaker_bar" if b.tool == "impact_wrench" else b.tool)
			w.choose_socket(b.socket)
			w._start_bolt(p[1])
			for i in 30:
				await get_tree().process_frame
			await snap("hands_%s_tool" % p[0], 6)
			w.release()
	w.leave()
	x[1].queue_free()

func shot_clean() -> void:
	var c := _car(["headGasket"])
	c.car.body.dirt = 0.95
	c.set_open("hood", true, true)
	var hud: Node = (load("res://ui/hud.tscn") as PackedScene).instantiate()
	root.add_child(hud)
	c.add_engine()
	for id: String in c.asm.part_ids:
		c.asm.ps(id).dirt = 0.95
	c.engine.refresh()
	var w := WorkMode.new()
	stage.add_child(w)
	w.hover_changed.connect(func(i: Dictionary) -> void: hud.call("work_hover", i))
	w.tool_changed.connect(func(i: Dictionary) -> void: hud.call("tool", i))
	w.message.connect(func(t: String, k: String) -> void: hud.call("toast", t, k))
	c.at_work(true)
	w.enter(c.engine, MechTools.fresh(true), cam, "valve_cover")
	w.orbit(PI + 0.25, 0.85, 0.75)
	w.choose_tool("parts_brush")
	await snap("clean_before", 50)
	await _rubbing(w, "part", "valve_cover", 0.35)
	await snap("clean_brush", 1)
	await _rubbing(w, "part", "valve_cover", 0.0)
	w.release()
	await snap("clean_after", 10)
	for q in c.asm.path_to("head_gasket"):
		for f in c.asm.bolts_in(q):
			MechDataCheck.undo(c.asm, w.tools, f)
		c.asm.remove(q)
	c.engine.refresh()
	w._focus = c.engine.face_bounds("head_gasket").get_center()
	w.orbit(PI + 0.25, 0.95, 0.75)
	w.choose_tool("ratchet")
	await snap("face_before", 50)
	await _rubbing(w, "face", "head_gasket", 0.45)
	await snap("face_scraper", 1)
	await _rubbing(w, "face", "head_gasket", 0.0)
	w.release()
	await snap("face_after", 10)
	w.leave()
	hud.queue_free()

## Rubs over it by itself until this share is left.
func _rubbing(w: WorkMode, kind: String, id: String, until: float) -> void:
	var box: AABB = w.view.face_bounds(id) if kind == "face" else w.view.part_nodes[id].global_transform * (w.view._box[id] as AABB)
	w.cursor = w.camera.unproject_position(box.get_center())
	if w.doing != WorkMode.Doing.CLEANING:
		w._start_rub(kind, id)
	var t := 0.0
	var n := 0
	while n < 1500:
		n += 1
		t += 1.0 / 60.0
		w._clock = t
		w._rub_by_itself(1.0 / 60.0)
		var left := float(w.asm.ps(id).get("face" if kind == "face" else "dirt", 0.0))
		if left <= until:
			break
		if n % 6 == 0:
			await get_tree().process_frame
	print("   %s %s: %.2f left after %.1f s of rubbing" % [kind, id, w.asm.ps(id).get("face" if kind == "face" else "dirt", 0.0), t])

func shot_multimeter() -> void:
	await _measure("multimeter", ["alternator", "loom"])

func shot_compression() -> void:
	await _measure("compression", ["rings"])

func shot_stethoscope() -> void:
	await _measure("stethoscope", ["waterPump", "tappets"])

func shot_scanner() -> void:
	await _measure("scanner", ["vacuumLeak", "plugs", "clocked"])

func shot_ramps() -> void:
	await _measure("ramps", ["rearMain", "exhaust", "bentFrame", "shocks"])

func shot_gear() -> void:
	var x := -1.6
	for id: String in ["floor_jack", "jack_stand", "engine_hoist", "engine_stand", "drain_pan", "sink", "tub"]:
		var n := (load("res://assets/garage/props/%s.glb" % id) as PackedScene).instantiate() as Node3D
		stage.add_child(n)
		n.position = Vector3(x, 0, -1.0)
		for m in n.find_children("*", "MeshInstance3D", true, false):
			print(id, " ", m.name, " ", n.global_transform.affine_inverse() * (m as Node3D).global_transform * (m as MeshInstance3D).get_aabb())
		x += {"engine_hoist": 1.1, "engine_stand": 0.9, "floor_jack": 0.7}.get(id, 0.6)
	cam.fov = 50
	cam.look_at_from_position(Vector3(0.6, 1.5, -4.6), Vector3(0.2, 0.7, -1.0))
	await snap("gear_front")
	cam.look_at_from_position(Vector3(-3.4, 1.4, -2.4), Vector3(-0.6, 0.6, -1.0))
	await snap("gear_side")

## Close-ups of the socket on the bolt and the handle on the socket: from the side, and with the tool lifted off a little.
func shot_sockets() -> void:
	var c := _car([])
	c.set_open("hood", true, true)
	var x := _lifting(c)
	var st: LiftState = x[0].state_of(c)
	Lifting.ground(c)
	for id: String in LiftState.IDS:
		st.stands[id] = LiftState.STAND
	st.settle()
	Lifting.pose(c, st)
	c.asm.raise(st.how())
	var w := WorkMode.new()
	stage.add_child(w)
	c.at_work(true)
	w.enter(c.engine, MechTools.fresh(true), cam, "valve_cover")
	w.message.connect(func(t: String, _k: String) -> void: print("   says: ", t))
	var near := Camera3D.new()
	near.near = 0.004
	near.fov = 34
	stage.add_child(near)
	for p: Array in [["valve_cover_2", "ratchet", 0], ["valve_cover_2", "breaker_bar", 0], ["valve_cover_3", "ratchet", 0.002], ["valve_cover_3", "breaker_bar", 0.002],
			["cylinder_head_3", "torque_wrench", 0], ["wheel_fl_1", "impact_wrench", 0], ["wheel_fl_1", "breaker_bar", 0], ["alternator_1", "ratchet", 0]]:
		var fid: String = p[0]
		if not c.asm.fasteners.has(fid):
			print("no ", fid)
			continue
		for q in c.asm.path_to(c.asm.fasteners[fid].part):
			if q != c.asm.fasteners[fid].part:
				c.asm.ps(q).on = false
		var s := c.asm.fs(fid)
		s.state = "ok"
		s.turn = 1.0 if p[1] != "torque_wrench" else 0.9
		c.engine.refresh()
		w.focus_part(c.asm.fasteners[fid].part)
		w.aim("fastener", fid)
		w.loosen = p[1] != "torque_wrench"
		w.choose_tool(p[1])
		w.choose_socket(float(c.asm.fasteners[fid].size))
		w.loosen = p[1] != "torque_wrench"
		w._start_bolt(fid)
		for i in 40:
			await get_tree().process_frame
		if w._bolt == "":
			print("refused: ", fid)
			continue
		var seat := w._seat()
		var n: Node3D = c.engine.bolt_nodes[fid]
		print("%s %s: size %s, corner of the bolt %.1f deg, of the socket %.1f deg, gap to the handle %.1f mm" % [fid, w.tool, w.socket, rad_to_deg(seat.basis.x.signed_angle_to(n.global_basis.x, seat.basis.y)), rad_to_deg(w.tool_view._socket.rotation.y), w.tool_view._mesh_top * 1000.0])
		var side := (seat.basis.x * 0.35 + seat.basis.z * (1.0 if (near.global_position - seat.origin).dot(seat.basis.z) >= 0.0 else -1.0)).normalized()
		if (w.camera.global_position - seat.origin).dot(side) < 0.0:
			side = (seat.basis.x * 0.35 - seat.basis.z * signf(side.dot(seat.basis.z))).normalized()
		w.set_process(false)
		if p[2] > 0.0: # as if there were no room for an extension
			w.tool_view.hold(p[1], w.socket, "hex", p[2])
			w.tool_view.place(seat, 0.0)
			fid += "_short"
		near.look_at_from_position(seat.origin + side * 0.15 + seat.basis.y * 0.075, seat.origin + seat.basis.y * 0.022, seat.basis.y)
		near.make_current()
		await snap("socket_%s_%s" % [fid, p[1]], 6)
		w.tool_view.place(seat, 0.22)
		near.look_at_from_position(seat.origin + side * 0.15 + seat.basis.y * 0.075, seat.origin + seat.basis.y * 0.022, seat.basis.y)
		await snap("socket_%s_%s_off" % [fid, p[1]], 6)
		w.set_process(true)
		w.camera.make_current()
		w.release()
	w.leave()
	x[1].queue_free()

## The valve cover on its way off: whatever is under it has to be there from the first moment on.
func shot_cover() -> void:
	var c := _car([])
	c.set_open("hood", true, true)
	c.add_engine()
	var w := WorkMode.new()
	stage.add_child(w)
	c.at_work(true)
	w.enter(c.engine, MechTools.fresh(true), cam, "valve_cover")
	for id: String in ["air_box_lid", "valve_cover"]:
		for q in c.asm.path_to(id):
			for f in c.asm.bolts_in(q):
				MechDataCheck.undo(c.asm, w.tools, f)
			if q != id:
				c.asm.remove(q)
		c.engine.refresh()
		w.focus_part(id)
		w.orbit(PI + 0.2, 1.05, 0.62)
		await snap("cover_%s_0" % id, 50)
		print(id, " ", c.engine.take_off(id))
		for i in 5:
			await snap("cover_%s_%d" % [id, i + 1], 4)
		await snap("cover_%s_9" % id, 60)
	w.leave()

## The Pico with its engine where other cars have it. The body does not fit it, of course: this is about where you stand, what comes from where, and what turns how.
func _elsewhere(name: String, where: Array, backs: bool) -> void:
	lay = where
	var c := _car([])
	var x := _lifting(c)
	x[0].refusal("out", c)
	for p: String in c.asm.data.hoist.off:
		for q in c.asm.path_to(p):
			c.asm.ps(q).on = false
	c.engine.refresh()
	await _heave("else_%s_out" % name, x[0], func() -> bool: return await x[0].engine_out(c, cam), 1.6 if backs else 2.6, 16)
	if backs:
		await _heave("else_%s_in" % name, x[0], func() -> bool: return await x[0].engine_in(c, cam), 1.8, 14)
	x[1].queue_free()
	c.queue_free()
	await get_tree().process_frame
	for k: Array in [["multimeter", ["alternator"]], ["compression", ["rings"]], ["scanner", ["vacuumLeak"]]]:
		stage.queue_free()
		_stage()
		await _measure(k[0], k[1], 7, 6, "pico", "else_%s_%s" % [name, k[0]])
	lay = []

func shot_lengthwise() -> void:
	await _elsewhere("long", [Vector3(0, 0.45, -1.15), 90.0, {}], false)

func shot_tail() -> void:
	await _elsewhere("tail", [Vector3(0, 0.45, 1.25), 90.0, {"engine_lid": "hatch"}], false)

func shot_backwards() -> void:
	await _elsewhere("back", [Vector3(0, 0.40, 1.30), 0.0, {"engine_lid": "hatch", "engine_out": "back"}], true)

## The invented rear ends from below and behind: on its wheels, both hanging, one hanging. The colored boxes are arms, shafts, axle and Panhard rod.
func shot_rear() -> void:
	for kind: String in ["arms", "axle"]:
		var c := _car([])
		preload("res://tests/mech/base.gd").lay_rear(c, kind)
		c.add_engine()
		for id: String in ["exhaust_mid", "exhaust_rear", "tank", "bumper_rear", "body_ends"]:
			var n := c.find("part_" + id) if c.find("part_" + id) else c.find(id)
			if n:
				n.visible = false
		var lamp := OmniLight3D.new()
		lamp.light_energy = 2.0
		lamp.omni_range = 5.0
		stage.add_child(lamp)
		lamp.position = Vector3(0.4, 0.3, 2.6)
		cam.fov = 40
		cam.make_current()
		for l: Array in [["level", 0.0, 0.0], ["both", 0.09, 0.09], ["left", 0.09, 0.0]]:
			Lifting.hang_wheels(c, {"fl": 0.0, "fr": 0.0, "rl": l[1], "rr": l[2]})
			c.position.y = 0.35
			cam.look_at_from_position(Vector3(0.15, 0.30, 3.3), Vector3(0, 0.62, 1.1))
			await snap("rear_%s_%s" % [kind, l[0]])
		cam.look_at_from_position(Vector3(-1.5, 0.12, 2.6), Vector3(-0.3, 0.62, 1.05))
		await snap("rear_%s_side" % kind)
		c.queue_free()
		lamp.queue_free()
		await get_tree().process_frame

## The real rear-wheel-drive cars from below, with their wheels hanging, and then the engine coming out of each.
func shot_real() -> void:
	for id: String in ["sedan", "sprint", "hauler", "nonna"]:
		if not ResourceLoader.exists("res://assets/vehicles/%s.glb" % id):
			continue
		var c := _car([], 7, id)
		if not ResourceLoader.exists("res://assets/engines/%s.glb" % SimModels.MODELS[id].engine):
			c.car.model = "pico"
		c.add_engine()
		var lamp := OmniLight3D.new()
		lamp.light_energy = 1.6
		lamp.omni_range = 5.0
		stage.add_child(lamp)
		var z: float = c.spots.wheel_rl.z
		lamp.position = Vector3(0.3, 0.25, z + 0.9)
		cam.fov = 60
		cam.make_current()
		for l: Array in [["level", 0.0, 0.0], ["both", 0.09, 0.09], ["left", 0.09, 0.0]]:
			Lifting.hang_wheels(c, {"fl": 0.0, "fr": 0.0, "rl": l[1], "rr": l[2]})
			c.position.y = 0.45
			cam.look_at_from_position(Vector3(-0.15, 0.22, z - 1.25), Vector3(0, 0.78, z + 0.1))
			await snap("real_%s_%s" % [id, l[0]])
		cam.look_at_from_position(Vector3(-0.1, 0.18, z - 0.7), Vector3(-0.75, 0.80, z + 0.05))
		await snap("real_%s_side" % id)
		c.position.y = 0.0
		Lifting.hang_wheels(c, {"fl": 0.0, "fr": 0.0, "rl": 0.0, "rr": 0.0})
		lamp.queue_free()
		var x := _lifting(c)
		x[0].refusal("out", c)
		for p: String in c.asm.data.hoist.off:
			for q in c.asm.path_to(p):
				c.asm.ps(q).on = false
		c.engine.refresh()
		await _heave("real_%s_out" % id, x[0], func() -> bool: return await x[0].engine_out(c, cam), 2.6, 8)
		x[1].queue_free()
		c.queue_free()
		await get_tree().process_frame

## The front ends without struts, wheels off, on the ground and hanging. Then a V8 with the gauge, the tip and the trolley at it.
func shot_front() -> void:
	for id: String in ["hauler", "quarry"]:
		if not ResourceLoader.exists("res://assets/vehicles/%s.glb" % id):
			continue
		var c := _car([], 7, id)
		c.add_engine()
		for w: String in ["wheel_fl", "wheel_fr"]:
			c.asm.ps(w).on = false
		c.engine.refresh()
		var z: float = c.spots.wheel_fl.z
		var x: float = c.spots.wheel_fl.x
		var lamp := OmniLight3D.new()
		lamp.light_energy = 1.4
		lamp.omni_range = 5.0
		stage.add_child(lamp)
		lamp.position = Vector3(x - 0.7, 0.7, z - 0.9)
		cam.fov = 50
		cam.make_current()
		c.position.y = 0.4
		for l: Array in [["level", 0.0], ["hangs", 0.08]]:
			Lifting.hang_wheels(c, {"fl": l[1], "fr": l[1], "rl": 0.0, "rr": 0.0})
			cam.look_at_from_position(Vector3(x - 0.75, 0.62, z - 0.55), Vector3(x + 0.22, 0.82, z))
			await snap("front_%s_%s" % [id, l[0]])
			cam.look_at_from_position(Vector3(0.1, 0.15, z - 1.0), Vector3(x * 0.6, 0.72, z))
			await snap("front_%s_%s_below" % [id, l[0]])
		c.queue_free()
		lamp.queue_free()
		await get_tree().process_frame

func shot_v8() -> void:
	for k: Array in [["compression", ["rings"]], ["stethoscope", ["exhaust"]], ["multimeter", ["alternator"]], ["scanner", ["vacuumLeak"]]]:
		await _measure(k[0], k[1], 7, 12, "hauler", "v8_" + k[0])

## The straight six on the hook, where it is tightest: in the pickup.
func shot_i6() -> void:
	var c := _car([], 7, "hauler")
	preload("res://tests/mech/base.gd").give_engine(c, "i6")
	var x := _lifting(c)
	x[0].refusal("out", c)
	for p: String in c.asm.data.hoist.off:
		for q in c.asm.path_to(p):
			c.asm.ps(q).on = false
	c.engine.refresh()
	await _heave("i6_out", x[0], func() -> bool: return await x[0].engine_out(c, cam), 1.3, 12)
	x[1].queue_free()
	c.queue_free()

## From underneath: engine in the tail, engine in the middle, and a live axle in front.
func shot_under() -> void:
	for id: String in ["pico", "goshawk", "kanzler", "nonna", "cuneo", "quarry"]:
		await _measure("ramps", ["exhaust", "bushes", "rearMain"], 7, 12, id, "under_" + id)

## A mid-engined V8: the gauge and the engine out.
func shot_mid() -> void:
	await _measure("compression", ["rings"], 7, 6, "cuneo", "mid_compression")
	var c := _car([], 7, "cuneo")
	c.add_engine()
	for w: String in ["wheel_rl", "wheel_rr"]:
		c.asm.ps(w).on = false
	c.engine.refresh()
	c.position.y = 0.4
	var at: Vector3 = c.spots.wheel_rl
	cam.fov = 50
	cam.make_current()
	for l: Array in [["level", 0.0], ["hangs", 0.09]]:
		Lifting.hang_wheels(c, {"fl": 0.0, "fr": 0.0, "rl": l[1], "rr": l[1]})
		cam.look_at_from_position(Vector3(0.12, 0.14, at.z - 0.85), Vector3(at.x * 0.62, 0.66, at.z + 0.05))
		await snap("mid_rear_%s" % l[0])
	c.queue_free()
