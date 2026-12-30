extends SceneTree
## What people cost: triangles and surfaces near and far, and video memory. Needs a window, headless knows no video memory.
##   gd.sh -s res://people/measure_people.gd

func _init() -> void:
	_go.call_deferred()
	create_timer(400.0).timeout.connect(func() -> void:
		print("took too long")
		quit(1))

func _drawn(cam: Camera3D, far: float) -> Vector2i:
	cam.position = Vector3(0, 1.4, -far)
	cam.look_at(Vector3(0, 1.0, 0))
	for f in 12:
		root.size = Vector2i(1920, 1080)
		await process_frame
	await RenderingServer.frame_post_draw
	var v := root.get_viewport_rid()
	return Vector2i(RenderingServer.viewport_get_render_info(v, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME), RenderingServer.viewport_get_render_info(v, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME))

func _mem() -> float:
	return RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / 1048576.0

func _go() -> void:
	root.unfocusable = true
	root.size = Vector2i(1920, 1080)
	var world := Node3D.new()
	root.add_child(world)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-50, 160, 0)
	sun.shadow_enabled = true
	world.add_child(sun)
	var cam := Camera3D.new()
	cam.fov = 60
	world.add_child(cam)
	cam.make_current()
	var none := await _drawn(cam, 1.5)
	var scene: PackedScene = load("res://people/person.tscn")
	var list: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/people/cast.json"))
	var before := _mem()
	var start := before
	var i := 0
	for n: String in ["Rico Valdane", "Bev Costigan", "Theo Marsh", "Walt Hennigan", "Hana"]:
		var p: Node3D = scene.instantiate()
		p.set_person(n, {})
		world.add_child(p)
		p.look_at_point(Vector3(0, 1.5, -9))
		var line := "%s:" % n
		var full := 0
		var parts := 0
		for m: MeshInstance3D in p.body.skeleton.find_children("*", "MeshInstance3D", false, false):
			if String(m.name) in ["shade", "mid", "far"]:
				continue
			for k in m.mesh.get_surface_count():
				full += (m.mesh as ArrayMesh).surface_get_array_index_len(k) / 3
				parts += 1
		line += " %d triangles at full detail, %d surfaces;" % [full, parts]
		for far: float in [1.5, 5.0, 10.0, 25.0]:
			var d := await _drawn(cam, far)
			line += " %d m %d tris %d draws;" % [far, d.x - none.x, d.y - none.y]
		var now := _mem()
		print(line, " video memory +%.1f MB" % (now - before))
		before = now
		p.visible = false
		i += 1
	# everybody at once: what is really shared
	for n: String in list.who:
		var p: Node3D = scene.instantiate()
		p.set_person(n, {})
		p.visible = false
		world.add_child(p)
		i += 1
	for f in 10:
		await process_frame
	print("everybody (", list.who.size(), "): %.0f MB together" % (_mem() - start))
	quit(0)
