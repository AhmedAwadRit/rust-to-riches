extends SceneTree
## What a street full of people costs: 14 at once, near and far, with shadows. Needs a window.
##   gd.sh -s res://people/measure_group.gd [-- <picture.jpg>]

func _init() -> void:
	_go.call_deferred()
	create_timer(500.0).timeout.connect(func() -> void:
		print("took too long")
		quit(1))

func _count(kind: RenderingServer.ViewportRenderInfoType, what: RenderingServer.ViewportRenderInfo) -> int:
	return RenderingServer.viewport_get_render_info(root.get_viewport_rid(), kind, what)

func _state(note: String, start: Vector2) -> void:
	for f in 40:
		root.size = Vector2i(1920, 1080)
		await process_frame
	RenderingServer.viewport_set_measure_render_time(root.get_viewport_rid(), true)
	var gpu := 0.0
	for f in 60:
		await process_frame
		if f >= 20:
			gpu += RenderingServer.viewport_get_measured_render_time_gpu(root.get_viewport_rid()) / 40.0
	var seen := RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE
	var dark := RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW
	print("%s: seen %d draws %d triangles, shadows %d draws %d triangles, %.2f ms on the graphics card, %.1f MB more than before: pictures and screen %.1f, meshes %.1f" % [note, _count(seen, RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME), _count(seen, RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME),
		_count(dark, RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME), _count(dark, RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME), gpu, _mem().x + _mem().y - start.x - start.y, _mem().x - start.x, _mem().y - start.y])

func _mem() -> Vector2:
	return Vector2(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_BUFFER_MEM_USED)) / 1048576.0

func _go() -> void:
	root.unfocusable = true
	root.size = Vector2i(1920, 1080)
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	var world := Node3D.new()
	root.add_child(world)
	load("res://people/preview_glb.gd").light(world, "day")
	var ground := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(80, 80)
	ground.mesh = plane
	world.add_child(ground)
	var cam := Camera3D.new()
	cam.fov = 60
	cam.near = 0.04
	cam.position = Vector3(0, 1.65, 0)
	world.add_child(cam)
	cam.make_current()
	await _state("nobody", _mem())
	var start := _mem()
	var ids: Array = JSON.parse_string(FileAccess.get_file_as_string("res://assets/people/cast.json")).who.values()
	var made := {}
	var group: Array[Actor] = []
	for i in ids:
		if made.has(i) or group.size() == 14:
			continue
		made[i] = true
		var a := Actor.new()
		world.add_child(a)
		a.bring(i)
		a.rotation.y = PI
		a.position.z = -2.2
		group.append(a)
		if group.size() == 1:
			await _state("one person", start)   # brings along what the first one switches on for the whole screen
			start = _mem()
	# three to talk to, the others spread behind them
	for i in 14:
		var far := 2.2 + 0.4 * i if i < 3 else 9.0 + 1.6 * (i - 3)
		group[i].position = Vector3((i % 5 - 2) * 0.42 * minf(far, 9.0) * 0.5, 0, -far)
		group[i].shadow_from(far)
	await _state("13 more, 3 of the 14 close", start)
	if not OS.get_cmdline_user_args().is_empty():
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg(OS.get_cmdline_user_args()[0], 0.92)
	for i in 14:
		group[i].position = Vector3((i % 5 - 2) * 1.6, 0, -9.0 - i)
		group[i].shadow_from(9.0 + i)
	await _state("all 14 between 9 and 22 m", start)
	quit(0)
