extends "res://tests/play/people_steps.gd"
## Pictures of the running game in any weather, and what the weather costs.
##   gd_copy.sh <mirror> -s res://tests/play/weather.gd -- <folder> [car=magpie] [cost] view ...
## seat:name|weather|hour|x,y,z|heading|km/h|wipers 0 to 2|pitch,yaw  is the view from the driver's seat of the car, after ten seconds there.
## setting:graphics.fog=0 between two views changes a setting of the player's, switch:ssao=0 (or gi, interior, fog, leaf, probes, roofs) something of the scene for all views that follow.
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
		"roofs": main.weather.falling.set_physics_process(on) # 0: the map of roofs is not sent to the card any more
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

## stay:90 stands in the last view for so many seconds, price:90 switches the weather's parts there all that time as `cost` does. Either says every
## five seconds how late it is and what is being done, so that a run the card did not survive tells how far it came. `measure` in the arguments
## has the card's time measured without switching anything.
func stay(seconds: float, switching: bool, measuring: bool) -> void:
	var from := Time.get_ticks_msec()
	var end := from + int(seconds * 1000.0)
	_doing = "standing"
	var beat := func() -> void:
		var ms := (", %.1f ms on the card" % RenderingServer.viewport_get_measured_render_time_gpu(get_viewport().get_viewport_rid())) if measuring else ""
		print("%s  %3d s, %s, %d pictures a second%s" % [Time.get_time_string_from_system(), roundi((Time.get_ticks_msec() - from) / 1000.0), _doing, Engine.get_frames_per_second(), ms])
	var clock := Timer.new()
	clock.wait_time = 5.0
	clock.timeout.connect(beat)
	add_child(clock)
	clock.start()
	beat.call()
	while Time.get_ticks_msec() < end:
		if switching:
			await price("stay")
		else:
			await sec(0.5)
	beat.call()
	clock.queue_free()
	_doing = ""

var _doing := ""                 ## what price() has switched just now

func meet(p: PackedStringArray) -> void:
	sky(p[1], float(p[2]))
	look(point("4,1.7,9"), point("-30,1.6,14"), 55.0)
	await sec(4.0)
	var with := 0
	var all := 0
	var who: Actor
	for w: Crowd.Walker in main.life.crowd.walkers:
		all += 0 if w.off else 1
		if not w.off and w.body.touch != null:
			with += 1
			who = w.body if who == null or w.body.global_position.distance_to(cam.global_position) < who.global_position.distance_to(cam.global_position) else who
	print("%s: %d people out, %d with an umbrella, they walk %.2f times as fast" % [p[0], all, with, main.life.crowd.haste])
	if who == null:
		return
	var at := who.global_position
	var front := -who.global_basis.z
	look(at + front * float(p[3]) + who.global_basis.x * float(p[3]) * 0.35 + Vector3(0, 1.6, 0), at + front * 0.4 + Vector3(0, 1.25, 0), 50.0)
	await sec(0.35)
	await shot(p[0])
	if p.size() > 4:
		await over(who, p[0])

## They are knocked over: the umbrella has to leave the hand, lie on the ground and come back.
func over(who: Actor, id: String) -> void:
	var crowd: Crowd = main.life.crowd
	var w: Crowd.Walker = crowd.walkers.filter(func(x: Crowd.Walker) -> bool: return x.body == who)[0]
	var up: Umbrellas = get_tree().root.find_children("*", "Umbrellas", true, false)[0]
	var m: MeshInstance3D = up._up[who]
	crowd.go_on(w)
	ok(crowd.knock(w, who.global_basis.x * 3.5), "%s goes down" % id)
	for at: float in [0.3, 0.5, 1.0]:
		await sec(at)
		look(who.global_position + Vector3(2.6, 1.9, 2.2), m.global_position.lerp(w.tumble.middle() if w.tumble else who.global_position, 0.5), 50.0)
		await shot("%s_%.1f" % [id, at])
	var lean := m.global_basis.y.normalized().angle_to(Vector3.UP)
	ok(lean > 0.8 and who.touch == null, "the umbrella lies on its side, %.0f degrees, and nobody holds it" % rad_to_deg(lean))
	ok(m.global_position.y - w.ground - crowd.global_position.y < 0.6, "on the ground: %.2f m above it" % (m.global_position.y - w.ground - crowd.global_position.y))
	ok(await until(func() -> bool: return w.tumble == null, "they get up again", 15.0), "they get up again")
	await sec(1.0)
	look(who.global_position - who.global_basis.z * 2.6 + Vector3(0, 1.6, 0), who.global_position + Vector3(0, 1.25, 0), 50.0)
	await sec(0.2)
	await shot(id + "_again")
	ok(is_instance_valid(m) and who.touch != null and m.scale.x > 0.9, "and hold it over their head again")
	ok(m.global_position.distance_to(who.palm().origin) < 0.05, "it is in their hand")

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
	for what: String in ["rain", "splashes", "wet glass", "all of the weather"]:
		if what == "wet glass" and w.glass.car == null:
			continue
		var sums := [0.0, 0.0]
		for turn in 4:
			for on: bool in [true, false]:
				_doing = "%s %s" % [what, "on" if on else "off"]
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
		w.falling.fall.visible = true
		w.falling.splash.layers = 1
		w.glass.process_mode = Node.PROCESS_MODE_INHERIT
		print("cost %s: %s %+.2f ms (%.2f with, %.2f without)" % [id, what, (sums[0] - sums[1]) / 4.0, sums[0] / 4.0, sums[1] / 4.0]) # one by one: a card that gives up says where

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
	await act("title", "workshop", {"empty": true})
	await until(free_hands, "walking in the garage", 60)
	add_child(cam)
	cam.near = 0.05
	if main.hud:
		main.hud.set("visible", false)
	if "cost" in a or "measure" in a:    # measure: only that, for stay:
		RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	main.life.process_mode = Node.PROCESS_MODE_DISABLED if "nobody" in a else Node.PROCESS_MODE_INHERIT
	for x in a.slice(1):
		if x.begins_with("car="):
			var c: Dictionary = SimCar.create(SimRng.make(5), x.trim_prefix("car="), "pictures", 0.35)
			c.signs = {} # its wipers have to run
			SimGame.buy(game.g, {"car": c, "sellerName": "a test"}, 100)
			SimPlay.take_slot(game.g, c)
			main.shop.place_cars()
			await sec(0.6)
		if x.begins_with("switch:"):
			switch(x.get_slice(":", 1).get_slice("=", 0), x.ends_with("=1"))
		if x.begins_with("setting:"):    # for example  setting:graphics.fog=0
			var what := x.trim_prefix("setting:").get_slice("=", 0)
			get_node("/root/Settings").set_value(what.get_slice(".", 0), what.get_slice(".", 1), str_to_var(x.get_slice("=", 1)))
		if x.begins_with("fps:"):        # fps:30 limits the pictures a second. The player's own limit does not count in test runs
			Engine.max_fps = int(x.get_slice(":", 1))
			continue
		if x.begins_with("stay:") or x.begins_with("price:"):
			await stay(float(x.get_slice(":", 1)), x.begins_with("price:"), "cost" in a or "measure" in a)
			continue
		if not "|" in x:
			continue
		if x.begins_with("meet:"):       # meet:name|weather|hour|how far[|over]  somebody who walks with an umbrella, and with `over` is knocked down
			await meet(x.trim_prefix("meet:").split("|"))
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
