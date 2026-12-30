extends SceneTree
## What each picture setting costs, in a real room at 1920x1080. gd.sh -s res://shaders/bench_settings.gd [-- scene.tscn camx,camy,camz lookx,looky,lookz] [heavy]
## Windows resets the graphics driver for everybody when one job keeps the card for two seconds. That happened here with SDFGI switched on
## and other programs drawing too (30 December 2026), just after SSIL had cost 121 ms a frame. So those two are measured only with "heavy" at the end, and anything that makes a frame longer than TOO_LONG is switched off at once.

const TOO_LONG := 90.0

func _init() -> void:
	_go.call_deferred()

func _vec(s: String) -> Vector3:
	var p := s.split_floats(",")
	return Vector3(p[0], p[1], p[2])

## Fastest tenth of the frames: other programs use the graphics card too, and the quick frames are the ones where they did not.
func _cost(frames := 40) -> Array:
	var g := []
	var c := []
	var id := root.get_viewport_rid()
	for i in frames:
		root.size = Vector2i(1920, 1080)
		await process_frame
		if i > frames / 4:
			g.append(RenderingServer.viewport_get_measured_render_time_gpu(id))
			c.append(RenderingServer.viewport_get_measured_render_time_cpu(id) + RenderingServer.get_frame_setup_time_cpu())
	g.sort()
	c.sort()
	return [g[g.size() / 10], c[c.size() / 2]]

## With and without, taking turns, because the load on the card changes from second to second.
func _with(what: String, on: Callable, off: Callable, frames := 40) -> void:
	var a := INF
	var b := INF
	for turn in 4:
		on.call()
		for i in 4:
			await process_frame
		var now := RenderingServer.viewport_get_measured_render_time_gpu(root.get_viewport_rid())
		if now > TOO_LONG:
			off.call()
			print("  %s: stopped, one frame took %.0f ms" % [what, now])
			await process_frame
			return
		a = minf(a, (await _cost(frames))[0])
		off.call()
		b = minf(b, (await _cost(frames))[0])
	print("  %s: %+.2f ms (%.2f against %.2f)" % [what, a - b, a, b])

func _go() -> void:
	var a := OS.get_cmdline_user_args()
	var heavy := "heavy" in a
	a = PackedStringArray(Array(a).filter(func(w: String) -> bool: return w != "heavy"))
	root.unfocusable = true
	root.size = Vector2i(1920, 1080)
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	RenderingServer.viewport_set_measure_render_time(root.get_viewport_rid(), true)
	var s := (load(a[0] if a else "res://world/garage/garage.tscn") as PackedScene).instantiate() as Node3D
	root.add_child(s)
	var cam := Camera3D.new()
	cam.fov = 60
	root.add_child(cam)
	cam.position = _vec(a[1]) if a.size() > 1 else Vector3(3.5, 1.65, -8.5)
	cam.look_at(_vec(a[2]) if a.size() > 2 else Vector3(-1.5, 1.0, -2.0))
	cam.make_current()
	for i in 30:
		await process_frame
	var we := s.find_children("*", "WorldEnvironment", true, false)
	if we.is_empty():
		print("no WorldEnvironment")
		quit(1)
		return
	var e: Environment = (we[0] as WorldEnvironment).environment
	print("%s, %d objects, %d draw calls, %.2f M triangles, %.0f MB of video memory" % [s.scene_file_path.get_file(), Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6, Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0])
	print("as the scene comes: ssao %s ssil %s sdfgi %s ssr %s fog %s glow %s" % [e.ssao_enabled, e.ssil_enabled, e.sdfgi_enabled, e.ssr_enabled, e.volumetric_fog_enabled, e.glow_enabled])
	print("as it comes: %.2f ms" % (await _cost())[0])
	s.visible = false
	print("the same picture with the room hidden, so mostly other programs and the sky: %.2f ms" % (await _cost())[0])
	s.visible = true
	for k: String in ["ssao_enabled", "ssil_enabled", "sdfgi_enabled", "ssr_enabled", "volumetric_fog_enabled", "glow_enabled"]:
		e.set(k, false)
	root.msaa_3d = Viewport.MSAA_DISABLED
	root.use_taa = false
	root.screen_space_aa = Viewport.SCREEN_SPACE_AA_DISABLED
	root.scaling_3d_scale = 1.0
	var bare: Array = await _cost()
	print("bare: graphics %.2f ms, processor %.2f ms" % bare)
	var list := [["ssao_enabled", "SSAO"], ["ssr_enabled", "SSR"], ["volumetric_fog_enabled", "volumetric fog"], ["glow_enabled", "glow"]]
	if heavy:
		list.append_array([["ssil_enabled", "SSIL"], ["sdfgi_enabled", "SDFGI"]])
	for k: Array in list:
		await _with(k[1], e.set.bind(k[0], true), e.set.bind(k[0], false), 90 if k[1] == "SDFGI" else 40)
	for m: Array in [["MSAA 2x", Viewport.MSAA_2X], ["MSAA 4x", Viewport.MSAA_4X]]:
		await _with(m[0], root.set.bind("msaa_3d", m[1]), root.set.bind("msaa_3d", Viewport.MSAA_DISABLED))
	for m: Array in [["FXAA", Viewport.SCREEN_SPACE_AA_FXAA], ["SMAA", Viewport.SCREEN_SPACE_AA_SMAA]]:
		await _with(m[0], root.set.bind("screen_space_aa", m[1]), root.set.bind("screen_space_aa", Viewport.SCREEN_SPACE_AA_DISABLED))
	await _with("TAA", root.set.bind("use_taa", true), root.set.bind("use_taa", false))
	root.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR
	await _with("drawn at 77% with FSR 1", root.set.bind("scaling_3d_scale", 0.77), root.set.bind("scaling_3d_scale", 1.0))
	root.scaling_3d_mode = Viewport.SCALING_3D_MODE_BILINEAR
	var lights: Array = s.find_children("*", "Light3D", true, false).filter(func(l: Light3D) -> bool: return l.shadow_enabled)
	var all := func(v: bool) -> void:
		for l: Light3D in lights:
			l.shadow_enabled = v
	if lights:
		await _with("shadows of %d lights" % lights.size(), all.bind(true), all.bind(false))
	quit(0)
