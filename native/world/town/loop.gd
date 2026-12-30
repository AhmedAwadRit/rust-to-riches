extends SceneTree
## Drives the test loop from the seat like tests/play/town_drive.gd (same words behind --, and warm), but really at the hour you ask for: sitting down in a car
## sets the light by the game's own clock, so the clock itself has to stand at that hour (8 to 20). Tells of every frame over 60 ms what was made in it.
var _hour := 10.5
var _wet := false
var _last := 0
var _was: Array = []
var _warm := false
var _bare := -1

func _init() -> void:
	for x: String in OS.get_cmdline_user_args():
		if x.begins_with("hour="): _hour = float(x.trim_prefix("hour="))
		elif x == "wet": _wet = true
		elif x == "warm": _bare = 0; _warm = true # calls town.warm_up() behind the title, as the game should while it loads
	_go.call_deferred()

func _go() -> void:
	var steps := load("res://tests/play/town_drive_steps.gd") as GDScript
	if steps == null or not steps.can_instantiate(): print("the test script does not load"); quit(1); return
	root.add_child(steps.new())
	process_frame.connect(_look)

func _numbers() -> Array:
	return [Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_CANVAS), Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_MESH), Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_SURFACE), Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_DRAW), Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_SPECIALIZATION),
		Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0, Performance.get_monitor(Performance.OBJECT_NODE_COUNT), RenderingServer.viewport_get_measured_render_time_cpu(root.get_viewport_rid()), Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0, Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0, Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)]

func _look() -> void:
	var game := root.get_node_or_null("Game"); var g: Variant = game.get("g") if game else null; var main := current_scene
	if g is Dictionary and g.has("used"): g.used = clampf(_hour - 8.0, 0.0, 12.0); game.set("free", false); game.set("_dirty", false) # a free game puts its clock back to 8 all the time; nothing is saved
	if main and main.get("mode") != 1 and main.get("town") and g is Dictionary and g.has("used") and absf(main.town.time_of_day - _hour) > 0.02: print("the light stood at %.1f" % main.town.time_of_day); main.set_hour(_hour)
	if _wet and main and main.get("town") and main.town.get("wet") < 1.0: main.town.set("wet", 1.0)
	if _warm and main and main.get("mode") == 1 and main.get("town"):
		_warm = false; var t := Time.get_ticks_msec(); var things: Array = []
		var car: Node3D = (load("res://play/car.gd") as GDScript).call("make", load("res://sim/sim_car.gd").call("create", load("res://sim/sim_rng.gd").call("make", 5), "loaf", "pictures", 0.2), {}); main.add_child(car); things.append(car)
		var crowd: Variant = main.life.get("crowd") if main.get("life") else null
		if crowd and not crowd.walkers.is_empty(): things.append(crowd.walkers[0].body)
		await main.town.warm_up(main.set_hour, things); car.queue_free(); print("warm_up: %d ms with %d things" % [Time.get_ticks_msec() - t, things.size()]); _last = 0; return
	if _bare >= 0 and main and main.get("shop") and main.shop.get("driver") and main.shop.driver.active: # the car you sit in, drawn twice without bounced light: outside it needs other orders
		var gi := main.garage.get_node_or_null("gi") as Node3D
		if gi: gi.visible = _bare >= 3
		_bare = -1 if _bare >= 3 else _bare + 1
	var now := Time.get_ticks_usec(); var ms := (now - _last) / 1000.0; _last = now; var n := _numbers(); var cam := root.get_camera_3d()
	if ms > 60.0 and _was and cam and _last > 0 and ms < 60000.0:
		print("LONG %5.0f ms at %.0f, %.0f   pipelines: canvas %d, mesh %d, surface %d, draw %d, special %d   video %+.1f MB, nodes %+d, drawing %.0f ms, scripts %.0f ms, physics %.0f ms, calls %d -> %d" % [ms, cam.global_position.x, cam.global_position.z, n[0] - _was[0], n[1] - _was[1], n[2] - _was[2], n[3] - _was[3], n[4] - _was[4], n[5] - _was[5], n[6] - _was[6], n[7], n[8], n[9], _was[10], n[10]])
		if n[3] > _was[3]: _tell_new(main, cam)
	_note(main, cam); _was = n

var _known := {}
func _in_view(main: Node, cam: Camera3D) -> Array:
	var out: Array = []; var f := cam.get_frustum()
	for m: GeometryInstance3D in main.find_children("*", "GeometryInstance3D", true, false):
		if not m.is_visible_in_tree() or (main.get("garage") and main.garage.is_ancestor_of(m)) or (main.get("town") and main.town.is_ancestor_of(m)): continue
		var c := m.global_transform * m.get_aabb().get_center(); var r := m.get_aabb().size.length() * 0.5; var ok := true
		for p in f: if p.distance_to(c) > r: ok = false; break
		if ok: out.append(m)
	return out
func _note(main: Node, cam: Camera3D) -> void:
	if main and cam and Engine.get_process_frames() % 6 == 0: for m: Node in _in_view(main, cam): _known[m.get_instance_id()] = true
func _tell_new(main: Node, cam: Camera3D) -> void:
	var names := {}; if main == null: return
	for m: Node in _in_view(main, cam):
		if not _known.has(m.get_instance_id()): var k := String(main.get_path_to(m)).get_slice("/", 0) + "/.../" + String(m.name); names[k] = true
	print("     new in the picture: ", ", ".join(names.keys().slice(0, 12)), " and %d more" % maxi(names.size() - 12, 0))
