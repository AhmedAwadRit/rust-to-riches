extends "res://tests/play/weather_steps.gd"
## How many pictures a second each preset manages in the views a player has, without waiting for the monitor. Only means something when nothing else runs.
## `high:fsr2=0.85` is that preset with another way of smoothing edges and another render scale, `short` leaves out all but the first three views.
## The card slows down when it has been busy for a while, so the first view is measured again at the end of each preset: the two numbers say how far.

const VIEWS := {                 ## name: [sky, hour, eye, target, fov], or for the driver's seat [sky, hour, place, heading, km/h, wipers]
	"street": ["clear", 13.0, "4,1.7,9", "-30,1.2,14", 60.0],
	"street, rain at night": ["rain", 20.5, "4,1.7,9", "-30,1.2,14", 60.0],
	"driving": ["clear", 13.0, "-40,0.1,18.5", 270.0, 30.0, 0],
	"driving, rain at night": ["rain", 20.5, "-40,0.1,18.5", 270.0, 30.0, 2],
}
var _pushing: Callable

## [pictures a second, the slowest in milliseconds, the card's middle time in milliseconds] over some seconds
func pace(seconds := 4.0) -> Array:
	var rid := get_viewport().get_viewport_rid()
	var ms: Array[float] = []
	var card: Array[float] = []
	var from := Time.get_ticks_usec()
	var last := from
	while Time.get_ticks_usec() - from < seconds * 1e6:
		await get_tree().process_frame
		var now := Time.get_ticks_usec()
		ms.append((now - last) / 1000.0)
		card.append(RenderingServer.viewport_get_measured_render_time_gpu(rid))
		last = now
	ms.sort()
	card.sort()
	return [ms.size() / ((last - from) / 1e6), ms[-1], card[card.size() / 2]]

func report(preset: String, view: String) -> void:
	var p := await pace()
	print("%-14s %-24s %5.1f fps, slowest %4.0f ms, card %5.1f ms, %4d draw calls, %4d MB" % [preset, view, p[0], p[1], p[2],
		RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), int(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0)])

func drive(v: Array) -> void:
	var car: Car = main.shop.cars.values()[0]
	var d: Driver = main.shop.driver
	car.global_transform = Transform3D(Basis(Vector3.UP, deg_to_rad(-v[3])), point(v[2]))
	car.reset_physics_interpolation()
	if not d.active:
		d.enter(car)
	d.camera.make_current()
	car.set_lights(v[1] > 17.5)
	d.controls.wiping = v[5]
	_pushing = func() -> void: car.linear_velocity = -car.global_basis.z * v[4] / 3.6
	await sec(1.5)
	get_tree().physics_frame.connect(_pushing)

func _go() -> void:
	var a := OS.get_cmdline_user_args()
	out = a[0]
	DirAccess.make_dir_recursive_absolute(out)
	get_node("/root/Saves").set("folder", "user://test_saves")
	main = (load(MAIN) as PackedScene).instantiate()
	get_tree().root.add_child(main)
	get_tree().current_scene = main
	game = get_node("/root/Game")
	await until(func() -> bool: return main.mode == 1, "the title", 240)
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	await sec(3.0)
	await act("title", "workshop", {"empty": true})
	await until(free_hands, "walking in the garage", 60)
	add_child(cam)
	cam.near = 0.05
	var model := "magpie"
	var presets: Array[String] = []
	for x in a.slice(1):
		if x.begins_with("car="):
			model = x.trim_prefix("car=")
		elif x != "short":
			presets.append(x)
	if presets.is_empty():
		presets = ["low", "medium", "high", "ultra"]
	var c: Dictionary = SimCar.create(SimRng.make(5), model, "pictures", 0.55)
	SimGame.buy(game.g, {"car": c, "sellerName": "a test"}, 100)
	SimPlay.take_slot(game.g, c)
	main.shop.place_cars()
	var car: Car = main.shop.cars[c.id]
	var home := car.global_transform
	car.add_engine()
	await sec(1.0)
	var f := -home.basis.z
	var r := home.basis.x
	var o := home.origin
	var settings: Node = get_node("/root/Settings")
	print("window %s, %s, %s" % [get_window().size, RenderingServer.get_current_rendering_driver_name(), RenderingServer.get_video_adapter_name()])
	for preset in presets:
		settings.set_value("graphics", "preset", preset.get_slice(":", 0))
		if ":" in preset:
			settings.set_value("graphics", "aa", preset.get_slice(":", 1).get_slice("=", 0))
			settings.set_value("graphics", "render_scale", float(preset.get_slice("=", 1)))
		var g: Dictionary = settings.values.graphics
		print("%s: scale %.2f, %s" % [preset, get_viewport().scaling_3d_scale, g.aa])
		car.set_open("hood", true, true)
		sky("clear", 13.0)
		for k: String in ["car in the garage", "engine", "street", "street, rain at night", "driving", "driving, rain at night", "car again"]:
			if "short" in a and (k.begins_with("driving") or k.ends_with("night")):
				continue
			match k:
				"car in the garage", "car again":
					look(o - f * 4.6 - r * 2.6 + Vector3.UP * 1.6, o + Vector3.UP * 0.6)
				"engine":
					look(o + f * 2.2 + Vector3.UP * 1.45, o + f * 1.1 + Vector3.UP * 0.6)
				_:
					var v: Array = VIEWS[k]
					sky(v[0], v[1])
					if k.begins_with("driving"):
						car.set_open("hood", false, true)
						await drive(v)
					else:
						look(point(v[2]), point(v[3]), v[4])
			await settled()
			await sec(2.5)
			await report(preset, k)
			await shot("%s_%s" % [preset.validate_filename(), k.replace(", ", "_").replace(" ", "_")])
			if k.begins_with("driving"):
				get_tree().physics_frame.disconnect(_pushing)
				car.linear_velocity = Vector3.ZERO
				if k.ends_with("night"): # back into the bay
					main.shop.driver.leave()
					cam.make_current()
					car.global_transform = home
					car.reset_physics_interpolation()
					sky("clear", 13.0)
	print("frame rates: %d good, %d bad" % [good, bad.size()])
	print("flow done")
	get_tree().quit(1 if bad else 0)
