extends "res://tests/play/people_steps.gd"
## Pictures of the running game in any weather, and what the weather costs.
##   gd_copy.sh <mirror> -s res://tests/play/weather.gd -- <folder> [car=magpie] [cost] view ...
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
	main.life.process_mode = Node.PROCESS_MODE_DISABLED if "nobody" in a else Node.PROCESS_MODE_INHERIT
	for x in a.slice(1):
		if x.begins_with("car="):
			var c: Dictionary = SimCar.create(SimRng.make(5), x.trim_prefix("car="), "pictures", 0.35)
			SimGame.buy(game.g, {"car": c, "sellerName": "a test"}, 100)
			SimPlay.take_slot(game.g, c)
			main.shop.place_cars()
			await sec(0.6)
		if not "|" in x:
			continue
		var p := x.split("|")
		sky(p[1], float(p[2]))
		look(point(p[3]), point(p[4]), float(p[5]) if p.size() > 5 else 60.0)
		await sec(1.2)
		await shot(p[0])
		print("%s: %d draw calls, %.1f ms" % [p[0], RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), 1000.0 / maxf(Engine.get_frames_per_second(), 1.0)])
	print("weather: %d good, %d bad" % [good, bad.size()])
	print("flow done")
	get_tree().quit(1 if bad else 0)
