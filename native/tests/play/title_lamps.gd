extends SceneTree
## What every lamp of the title costs, and what is missing in the picture without its shadow or without it:
## gd_copy.sh <mirror> -s res://tests/play/title_lamps.gd -- <folder>
## `apart` is how far the picture moves on average (0..255) when the shadow goes, `most` is the worst tile of 16 x 16 pixels.

func _init() -> void:
	_go.call_deferred()

func _go() -> void:
	var out: String = OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute(out)
	root.get_node("Saves").set("folder", "user://test_saves")
	var main := (load("res://main/main.tscn") as PackedScene).instantiate()
	root.add_child(main)
	current_scene = main
	while main.get("mode") != 1:
		await process_frame
	await create_timer(9.0).timeout
	main.get("stack").set("visible", false)
	var cam := root.get_camera_3d()
	var still := cam.global_transform
	main.set_process(false) # the camera drifts, and two pictures would never be the same
	cam.global_transform = still
	RenderingServer.viewport_set_measure_render_time(root.get_viewport_rid(), true)
	var base := await _look("as it is", out, null)
	for l: Light3D in root.find_children("*", "Light3D", true, false):
		if not l.is_visible_in_tree() or l.light_energy <= 0.0 or not l.shadow_enabled:
			continue
		if l is not DirectionalLight3D and l.global_position.distance_to(cam.global_position) > 60.0:
			continue
		l.shadow_enabled = false
		await _look("%s without shadow" % l.name, out, base)
		l.shadow_enabled = true
	quit()

func _look(what: String, out: String, base: Image) -> Image:
	for i in 12:
		await process_frame
	var calls := 0.0
	var card := 0.0
	for i in 30:
		await process_frame
		calls += Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME) / 30.0
		card += RenderingServer.viewport_get_measured_render_time_gpu(root.get_viewport_rid()) / 30.0
	await RenderingServer.frame_post_draw
	var im := root.get_texture().get_image()
	im.save_png("%s/%s.png" % [out, what.replace(" ", "_")])
	var apart := 0.0
	var most := 0.0
	if base:
		var a := base.duplicate() as Image
		var b := im.duplicate() as Image
		a.convert(Image.FORMAT_RGB8)
		b.convert(Image.FORMAT_RGB8)
		a.resize(im.get_width() / 16, im.get_height() / 16, Image.INTERPOLATE_TRILINEAR)
		b.resize(im.get_width() / 16, im.get_height() / 16, Image.INTERPOLATE_TRILINEAR)
		var x := a.get_data()
		var y := b.get_data()
		for i in range(0, x.size(), 3):
			var d := (absi(x[i] - y[i]) + absi(x[i + 1] - y[i + 1]) + absi(x[i + 2] - y[i + 2])) / 3.0
			apart += d / (x.size() / 3.0)
			most = maxf(most, d)
	print("%-34s draw calls %5.0f  card %5.1f ms  apart %.2f  most %.0f" % [what, calls, card, apart, most])
	return im
