extends "res://tests/play/people_steps.gd"
## Pictures of the running game in any weather, and what the weather costs.
##   gd_copy.sh <mirror> -s res://tests/play/weather.gd -- <folder> [car=magpie] [cost] view ...
## seat:name|weather|hour|x,y,z|heading|km/h|wipers 0 to 2|pitch,yaw  is the view from the driver's seat of the car, after ten seconds there.
## switch:ssao=0 (or gi, interior, shadow) between two views changes that for all that follow.
## A view is  name|weather|hour|eye|target|fov , with points as x,y,z or a name from PLACES, for example  apron|rain|11|0,1.7,9|-20,1,14|60

const SKIES := {
	"clear": {"cloud": 0.0, "dark": 0.0, "rain": 0.0, "wet": 0.0},
	"overcast": {"cloud": 0.96, "dark": 0.12, "rain": 0.0, "wet": 0.0},
	"rain": {"cloud": 1.0, "dark": 0.85, "rain": 0.85, "wet": 1.0},
	"light": {"cloud": 1.0, "dark": 0.85, "rain": 0.42, "wet": 1.0},
	"after": {"cloud": 0.48, "dark": 0.15, "rain": 0.0, "wet": 0.67},
	"wet": {"cloud": 0.0, "dark": 0.0, "rain": 0.0, "wet": 1.0},
}

func point(s: String) -> Vector3:
	var p := s.split(",")
	return Vector3(float(p[0]), float(p[1]), float(p[2]))

func sky(id: String, hour: float) -> void:
	main.weather.held = SKIES[id]
	main.set_hour(hour)
	main.weather.rain = main.weather.now.rain
	main.weather.wet = main.weather.now.wet
	main.weather._soak()

## The sky's light needs some pictures until it has come round, and the rain some rays until it knows all roofs.
func settled() -> void:
	for i in 24:
		await get_tree().process_frame
	await sec(1.0)
	var r: Node = main.weather.falling
	if r.visible:
		await until(func() -> bool: return r._queue.is_empty(), "the roofs", 40)
		await get_tree().process_frame

func switch(what: String, on: bool) -> void:
	var e: Environment = (main.garage.get_node("environment") as WorldEnvironment).environment
	match what:
		"ssao": e.ssao_enabled = on
		"gi": (main.garage.get_node("gi") as VoxelGI).visible = on
		"interior": (main.garage.get_node("gi") as VoxelGI).data.interior = on
		"fog": e.fog_enabled = on
		"leaf":
			for n: Node in main.town.find_children("*_0_0", "MeshInstance3D", true, false):
				if n.name in ["low_0_0", "bush_0_0"]:
					(n as MeshInstance3D).gi_mode = GeometryInstance3D.GI_MODE_STATIC if on else GeometryInstance3D.GI_MODE_DISABLED
		"probes":
			for n: Node in main.garage.find_children("*", "ReflectionProbe", true, false):
				(n as ReflectionProbe).visible = on

## Sits down in the first car, puts it on the street and rolls along at that speed.
func seat(p: PackedStringArray) -> void:
	var car: Car = main.shop.cars.values()[0]
	var d: Driver = main.shop.driver
	sky(p[1], float(p[2]))
	var turn := Basis(Vector3.UP, deg_to_rad(-float(p[4])))
	car.global_transform = Transform3D(turn, point(p[3]))
	car.reset_physics_interpolation()
	if not d.active:
		d.enter(car)
	d.camera.make_current()
	car.set_lights(float(p[2]) > 17.5)
	d.controls.wiping = int(p[6])
	var go := func() -> void: car.linear_velocity = -car.global_basis.z * float(p[5]) / 3.6
	if float(p[5]) > 0.0:
		get_tree().physics_frame.connect(go)
	await sec(10.0)
	d._pitch = float(p[7].get_slice(",", 0))
	d._yaw = float(p[7].get_slice(",", 1))
	await sec(0.1)
	var g: WetGlass = main.weather.glass
	print("%s: %d draw calls, water %.2f on %d panes, wipers %d at %.2f, rain falls on it: %s, km/h %.0f" % [p[0], RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), g.hangs, g._panes.size(), d.controls.wipers.size(), d.controls.phase, main.weather.rain > 0.0 and g._open(), car.speed * 3.6])
	await shot(p[0])
	if "cost" in OS.get_cmdline_user_args():
		await price(p[0])
	if float(p[5]) > 0.0:
		get_tree().physics_frame.disconnect(go)
	car.linear_velocity = Vector3.ZERO

## The card's time for one picture in milliseconds: the middle of 45 pictures.
func cost() -> float:
	await sec(0.25)
	var a: Array[float] = []
	for i in 45:
		await get_tree().process_frame
		a.append(RenderingServer.viewport_get_measured_render_time_gpu(get_viewport().get_viewport_rid()))
	a.sort()
	return a[a.size() / 2]

## What the falling water costs in this view: each time without it between two times with it. The same for the wet glass and the same view in dry air.
func price(id: String) -> void:
	var w: Weather = main.weather
	var line := "cost %s:" % id
	for what: String in ["rain", "splashes", "wet glass", "all of the weather"]:
		if what == "wet glass" and w.glass.car == null:
			continue
		var sums := [0.0, 0.0]
		for turn in 4:
			for on: bool in [true, false]:
				match what:
					"rain": w.falling.fall.visible = on
					"splashes": w.falling.splash.layers = 1 if on else 0
					"wet glass":
						w.glass.process_mode = Node.PROCESS_MODE_INHERIT if on else Node.PROCESS_MODE_DISABLED
						if not on:
							w.glass._dry()
					"all of the weather":
						sky("rain" if on else "overcast", main.town.time_of_day)
						if not on:
							w.glass.hangs = 0.0
						await sec(0.5)
				sums[0 if on else 1] += await cost()
		line += "  %s %+.2f ms (%.2f with, %.2f without)" % [what, (sums[0] - sums[1]) / 4.0, sums[0] / 4.0, sums[1] / 4.0]
	print(line)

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
	await sec(3.0)
	await shot("title")
	await act("title", "workshop")
	await until(free_hands, "walking in the garage", 60)
	add_child(cam)
	cam.near = 0.05
	if main.hud:
		main.hud.set("visible", false)
	if "cost" in a:
		RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	main.life.process_mode = Node.PROCESS_MODE_DISABLED if "nobody" in a else Node.PROCESS_MODE_INHERIT
	for x in a.slice(1):
		if x.begins_with("car="):
			var c: Dictionary = SimCar.create(SimRng.make(5), x.trim_prefix("car="), "pictures", 0.35)
			SimGame.buy(game.g, {"car": c, "sellerName": "a test"}, 100)
			SimPlay.take_slot(game.g, c)
			main.shop.place_cars()
			await sec(0.6)
		if x.begins_with("switch:"):
			switch(x.get_slice(":", 1).get_slice("=", 0), x.ends_with("=1"))
		if not "|" in x:
			continue
		if x.begins_with("seat:"):
			await seat(x.trim_prefix("seat:").split("|"))
			continue
		if main.shop.driver.active:
			main.shop.driver.leave()
			cam.make_current()
		var p := x.split("|")
		sky(p[1], float(p[2]))
		look(point(p[3]), point(p[4]), float(p[5]) if p.size() > 5 else 60.0)
		await settled()
		await shot(p[0])
		if "cost" in a:
			await price(p[0])
		print("%s: %d draw calls, %.1f ms" % [p[0], RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), 1000.0 / maxf(Engine.get_frames_per_second(), 1.0)])
	print("weather: %d good, %d bad" % [good, bad.size()])
	print("flow done")
	get_tree().quit(1 if bad else 0)
