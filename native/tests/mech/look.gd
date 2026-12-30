extends SceneTree
## Pictures of the fixture engine and the hands-on layer, in the real renderer:
##   gd.sh -s res://tests/mech/look.gd -- <folder for the pictures> [name of one shot]

var out := ""
var only := ""
var stage: Node3D
var cam: Camera3D

func _init() -> void:
	_go.call_deferred()

func _go() -> void:
	var a := OS.get_cmdline_user_args()
	out = a[0]
	only = a[1] if a.size() > 1 else ""
	root.unfocusable = true
	root.size = Vector2i(1600, 900)
	root.msaa_3d = Viewport.MSAA_4X
	stage = Node3D.new()
	root.add_child(stage)
	light(stage)
	cam = Camera3D.new()
	cam.near = 0.01
	cam.fov = 45
	stage.add_child(cam)
	cam.make_current()
	for m in get_script().get_script_method_list():
		if m.name.begins_with("shot_") and (only == "" or m.name == "shot_" + only):
			await call(m.name)
	quit(0)

static func light(to: Node3D) -> void:
	var e := Environment.new()
	var sky := Sky.new()
	var m := ProceduralSkyMaterial.new()
	m.sky_top_color = Color("6f8391")
	m.sky_horizon_color = Color("c9ccc6")
	m.ground_bottom_color = Color("26282b")
	m.ground_horizon_color = Color("8a8b88")
	sky.sky_material = m
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color("24282c")
	e.sky = sky
	e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	e.ambient_light_energy = 0.55
	e.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	e.tonemap_mode = Environment.TONE_MAPPER_AGX
	e.ssao_enabled = true
	e.ssao_radius = 0.06
	var w := WorldEnvironment.new()
	w.environment = e
	to.add_child(w)
	for d: Array in [[Vector3(-0.8, 1.5, -0.9), Color("ffd9a8"), 2.2, true], [Vector3(1.1, 0.9, 0.9), Color("bcd6e8"), 1.1, false]]:
		var l := SpotLight3D.new()
		l.light_color = d[1]
		l.light_energy = d[2]
		l.shadow_enabled = d[3]
		l.spot_range = 5.0
		l.spot_angle = 45.0
		l.light_size = 0.05
		l.shadow_blur = 1.5
		to.add_child(l)
		l.look_at_from_position(d[0], Vector3(0, 0.2, 0))

func aim(from: Vector3, at: Vector3) -> void:
	cam.look_at_from_position(from, at)

func snap(name: String, frames := 12) -> void:
	for i in frames:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out.path_join(name + ".png"))
	print("saved ", name)

func shot_fixture() -> void:
	var e := FixtureEngine.build()
	stage.add_child(e)
	aim(Vector3(0.62, 0.72, -0.62), Vector3(0, 0.2, 0))
	await snap("fixture_right")
	aim(Vector3(-0.6, 0.6, -0.55), Vector3(0, 0.22, 0))
	await snap("fixture_left")
	e.free()

func shot_tools() -> void:
	var i := 0
	var bolt := MechShapes.new().hex_bolt(0.013, 0.03).commit(FixtureEngine.mat("steel_bare"))
	for id: String in ["ratchet", "breaker_bar", "torque_wrench", "impact_wrench", "screwdriver_slotted", "screwdriver_phillips", "pliers", "filter_wrench", "extractor_set", "penetrating_oil", "torch"]:
		var t := HandTool.new()
		stage.add_child(t)
		t.visible = true
		t.hold(id, 13)
		t.spin = -0.25
		var p := Vector3((i % 4) * 0.32 - 0.6, 0, (i / 4) * 0.26 - 0.3)
		var b := MechShapes.instance(bolt)
		stage.add_child(b)
		b.position = p
		t.place(Transform3D(Basis.IDENTITY, p + Vector3.UP * 0.008))
		i += 1
	var floor := MeshInstance3D.new()
	floor.mesh = PlaneMesh.new()
	floor.material_override = MechShapes.material(Color("5b6064"), 0.0, 0.8)
	floor.position.y = -0.001
	stage.add_child(floor)
	aim(Vector3(0.05, 0.85, 0.85), Vector3(0.05, 0, 0.0))
	await snap("tools")
	for c in stage.get_children():
		if c is HandTool or c is MeshInstance3D:
			c.free()

# ---------- the hands-on layer ----------

var view: AssemblyView
var work: WorkMode

func _shop(car := {}) -> void:
	var c := {"seed": 11, "rust": 0.45, "dirt": 0.55, "trueMiles": 130000, "signs": {"headGasket": [], "airFilter": [], "manifold": []}}
	c.merge(car, true)
	view = AssemblyView.new()
	stage.add_child(view)
	view.bind(FixtureEngine.build(), Assembly.create(Assembly.load_data("res://tests/mech/fixture.json"), c))
	var bench := MeshInstance3D.new()
	var top := MechShapes.new().to(Vector3(0, -0.05, 0)).block(Vector3(1.4, 0.05, 0.62), 0.004, 0.01)
	bench.mesh = top.commit(MechShapes.material(Color("6e5236"), 0.0, 0.75))
	view.add_child(bench)
	bench.position = Vector3(1.0, 0.05, 0.1)
	view.add_bench(bench, Vector2(1.05, 0.58))
	var tray := MechShapes.instance(MechShapes.new().lathe([Vector2(0, 0), Vector2(0.10, 0), Vector2(0.118, 0.018), Vector2(0.121, 0.018), Vector2(0.121, 0.014), Vector2(0.104, -0.003), Vector2(0, -0.003)], 40).commit(HandTool.mat("chrome")))
	bench.add_child(tray)
	tray.position = Vector3(0.6, 0.005, 0)
	view.tray = tray
	work = WorkMode.new()
	stage.add_child(work)
	work.message.connect(func(t: String, k: String) -> void: print("       [%s] %s" % [k, t]))
	work.enter(view, MechTools.fresh(true))
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	work.set_process(false)

func _close() -> void:
	work.free()
	view.free()

func _off(part: String) -> void:
	for p in view.asm.path_to(part):
		for f in view.asm.bolts_in(p):
			MechDataCheck.undo(view.asm, work.tools, f)
		view.asm.remove(p)
	view.refresh()

func _run(seconds: float) -> void:
	var until := Time.get_ticks_usec() + int(seconds * 1e6)
	while Time.get_ticks_usec() < until:
		await process_frame
		work.tick(work.get_process_delta_time())

## Holds a pose: pointing stays where we put it.
func _pose(kind: String, id: String) -> void:
	work.cursor = work.camera.unproject_position(view.seat_of(id).origin if kind == "fastener" else view.part_center(id))
	work.aim(kind, id)

func shot_work() -> void:
	_shop()
	await _run(0.5)
	await physics_frame
	_pose("part", "valve_cover")
	work._place_camera(1.0)
	work.doing = WorkMode.Doing.LOOKING
	await snap("work_1_blocked")
	work.doing = WorkMode.Doing.NOTHING
	_off("air_box")
	work.orbit(0.85, 0.75, 0.62)
	await _run(0.8)
	_pose("part", "valve_cover")
	work.doing = WorkMode.Doing.LOOKING
	await snap("work_2_six_bolts")
	work.doing = WorkMode.Doing.NOTHING
	_pose("fastener", "valve_cover_4")
	work.choose_tool("ratchet")
	work.choose_socket(10)
	work.press()
	for i in 24:
		work._work(0.03)
		work.tick(1.0 / 60.0)
	for i in 14:
		work._work(0.03)
		work.tick(1.0 / 60.0)
		await process_frame
	await snap("work_3_ratchet")
	work.release()
	work.choose_tool("impact_wrench")
	_pose("fastener", "valve_cover_6")
	work.choose_tool("impact_wrench")
	work.press()
	await _run(0.18)
	await snap("work_4_impact")
	work.release()
	_close()

func shot_exhaust() -> void:
	_shop({"rust": 0.95, "seed": 4})
	work.orbit(1.75, 0.35, 0.6)
	await _run(1.0)
	_pose("fastener", "exhaust_nut_2")
	work.choose_tool("penetrating_oil")
	work.press()
	await _run(0.3)
	await snap("exhaust_1_oil")
	work.release()
	work.choose_tool("torch")
	work.press()
	await _run(0.6)
	await snap("exhaust_2_torch", 6)
	work.release()
	view.asm.fs("exhaust_nut_3").state = "snapped"
	_off("exhaust_manifold")
	await _run(0.3)
	_pose("fastener", "exhaust_nut_3")
	work.choose_tool("extractor_set")
	work.press()
	await _run(0.25)
	await snap("exhaust_3_stud")
	work.release()
	_close()

func shot_bench() -> void:
	_shop()
	_off("head_gasket")
	work.orbit(0.9, 0.7, 1.7)
	work._focus = Vector3(0.5, 0.12, 0.05)
	await _run(1.2)
	await snap("bench_1")
	view.to_hand("cylinder_head")
	work.orbit(0.6, 0.6, 1.1)
	work._focus = Vector3(0.1, 0.2, 0.0)
	await _run(1.0)
	work.aim("", "")
	await snap("bench_2_ghost")
	_close()

func shot_inspect() -> void:
	_shop()
	for p: Array in [["head_gasket", 1], ["exhaust_manifold", 2], ["air_box", 3]]:
		_off(p[0])
		view.to_hand(p[0])
		await _run(0.6)
		work.inspect(true)
		await _run(0.7)
		var n: Node3D = work._seen_marks[0].node
		# Turn it until the mark faces us.
		for i in 200:
			var facing := n.global_basis.y.normalized()
			var want := (work.camera.global_position - n.global_position).normalized()
			if facing.dot(want) > 0.9:
				break
			var axis := work.camera.global_basis.inverse() * facing.cross(want)
			work._turn_basis = Basis(axis.normalized(), 0.06) * work._turn_basis
			work.tick(1.0 / 60.0)
			await process_frame
		await _run(0.6)
		await snap("inspect_%d_%s" % [p[1], p[0]])
		work.inspect(false)
		work.put_down()
		await _run(0.6)
	_close()
