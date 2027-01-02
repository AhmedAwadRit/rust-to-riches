extends "res://tests/play/people_steps.gd"
## What each part of the picture costs the graphics card, full screen, in the views a player has. Everything is measured against the picture as the
## game draws it, by switching one thing off (or over). Only means something when nothing else runs and the battery is full: while it charges the
## card gets so little power that the same picture takes four times as long after 20 seconds. Each change is measured between two unchanged pictures,
## so a card that slows down on the way does not spoil the comparison. `window` keeps the window as it is and leaves out the scales.
## gd_copy.sh <mirror> -s res://tests/play/gpu_cost.gd -- <folder> [magpie] [window]

var v: Viewport

## The card's time for one picture in milliseconds: the middle of 45 pictures, after the change has settled.
func cost() -> float:
	await sec(0.25)
	var a: Array[float] = []
	for i in 30:
		await get_tree().process_frame
		a.append(RenderingServer.viewport_get_measured_render_time_gpu(v.get_viewport_rid()))
	a.sort()
	return a[a.size() / 2]

func _go() -> void:
	out = OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute(out)
	get_node("/root/Saves").set("folder", "user://test_saves")
	main = (load(MAIN) as PackedScene).instantiate()
	get_tree().root.add_child(main)
	get_tree().current_scene = main
	game = get_node("/root/Game")
	await until(func() -> bool: return main.mode == 1, "the title", 240)
	await sec(3.0)
	v = get_viewport()
	RenderingServer.viewport_set_measure_render_time(v.get_viewport_rid(), true)
	var small := "window" in OS.get_cmdline_user_args()
	if not small:
		get_window().mode = Window.MODE_FULLSCREEN
	await sec(1.0)
	var g: Dictionary = get_node("/root/Settings").values.graphics
	print("window %s, scale %.2f, %s, preset %s" % [get_window().size, g.render_scale, g.aa, g.preset])
	print("title: %.1f ms" % await cost())
	await act("title", "workshop", {"empty": true})
	await until(free_hands, "walking in the garage", 60)
	add_child(cam)
	cam.near = 0.05
	var model := "magpie"
	for x in OS.get_cmdline_user_args().slice(1):
		model = x if x != "window" else model
	var c: Dictionary = SimCar.create(SimRng.make(5), model, "pictures", 0.55)
	SimGame.buy(game.g, {"car": c, "sellerName": "a test"}, 100)
	SimPlay.take_slot(game.g, c)
	main.shop.place_cars()
	var car: Car = main.shop.cars[c.id]
	await sec(1.0)
	main.set_hour(13.0)
	car.add_engine()
	car.set_open("hood", true, true)
	await sec(1.5)
	var f := -car.global_basis.z
	var r := car.global_basis.x
	var o := car.global_position
	var e: Environment = (main.garage.find_children("*", "WorldEnvironment", true, false)[0] as WorldEnvironment).environment
	var gi := main.garage.get_node("gi") as VoxelGI
	var lamps: Array = main.garage.find_children("*", "SpotLight3D", true, false) + main.garage.find_children("*", "OmniLight3D", true, false)
	var sun := main.garage.get_node("lights/sun") as DirectionalLight3D
	var off := func(what: String, on: bool) -> void:
		match what:
			"msaa": v.msaa_3d = Viewport.MSAA_2X if on else Viewport.MSAA_DISABLED
			"smaa": v.screen_space_aa = Viewport.SCREEN_SPACE_AA_SMAA if on else Viewport.SCREEN_SPACE_AA_DISABLED
			"ambient occlusion": e.ssao_enabled = on
			"light volume": gi.visible = on
			"fog volume": e.volumetric_fog_enabled = on
			"glow": e.glow_enabled = on
			"sun's shadow": sun.shadow_enabled = on
			"lamps' shadows":
				for l: Light3D in lamps:
					l.shadow_enabled = on and l.get_meta("had", false)
			"lamps":
				for l: Light3D in lamps:
					l.visible = on
	for l: Light3D in lamps:
		l.set_meta("had", l.shadow_enabled)
	var scale := v.scaling_3d_scale
	var views := {"car": [o - f * 4.6 - r * 2.6 + Vector3.UP * 1.6, o + Vector3.UP * 0.6], "engine": [o + f * 2.2 + Vector3.UP * 1.45, o + f * 1.1 + Vector3.UP * 0.6],
		"hall": [Vector3(4.5, 1.7, -0.8), Vector3(-3.0, 1.0, -5.0)], "street": [Vector3(4, 1.7, 9), Vector3(-30, 1.2, 14)]}
	for k: String in views:
		look(views[k][0], views[k][1], 60.0)
		await sec(1.0)
		var all: float = await cost()
		print("%s: %.1f ms, %d draw calls" % [k, all, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)])
		var line := "  share of the picture's time:"
		for what: String in ["msaa", "smaa", "ambient occlusion", "light volume", "fog volume", "glow", "sun's shadow", "lamps' shadows", "lamps"]:
			off.call(what, false)
			var without: float = await cost()
			off.call(what, true)
			var after: float = await cost()
			line += " %s %d %%," % [what, roundi(100.0 * (1.0 - without / ((all + after) * 0.5)))]
			all = after
		print(line)
		if small:
			continue
		line = "  time against now (fsr1 at %.2f):" % scale
		for s: Array in [[0.5, 1], [0.7, 1], [0.5, 2], [0.59, 2], [0.67, 2]]:
			v.scaling_3d_mode = s[1] as Viewport.Scaling3DMode
			v.scaling_3d_scale = s[0]
			off.call("msaa", s[1] == 1)
			off.call("smaa", s[1] == 1)
			var other: float = await cost()
			if k in ["car", "street"]:
				await RenderingServer.frame_post_draw
				v.get_texture().get_image().save_png("%s/%s_fsr%d_%02d.png" % [out, k, s[1], int(s[0] * 100)])
			v.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR
			v.scaling_3d_scale = scale
			off.call("msaa", true)
			off.call("smaa", true)
			var after: float = await cost()
			line += " fsr%d at %.2f %+d %%," % [s[1], s[0], roundi(100.0 * (other / ((all + after) * 0.5) - 1.0))]
			all = after
		print(line)
	print("the last picture again: %.1f ms" % await cost())
	print("flow done")
	get_tree().quit()
