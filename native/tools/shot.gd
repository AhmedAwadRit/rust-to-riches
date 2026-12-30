extends SceneTree
## Takes a picture of a scene in the real renderer.
##   gd.sh -s res://tools/shot.gd -- <scene> <out.png> [x,y,z x,y,z] [WxH] [frames=60] [fov=65]
## The two points are the camera's position and what it looks at. Without them the scene's own camera is used.

func _init() -> void:
	_go.call_deferred()

func _vec(s: String) -> Vector3:
	var p := s.split_floats(",")
	return Vector3(p[0], p[1], p[2])

func _go() -> void:
	var a := OS.get_cmdline_user_args()
	if a.size() < 2:
		print("usage: <scene> <out.png> [x,y,z x,y,z] [WxH] [frames=60] [fov=65]")
		quit(1)
		return
	var points: Array[Vector3] = []
	var frames := 60
	var fov := 65.0
	var size := Vector2i(1280, 720)
	for s in a.slice(2):
		if s.begins_with("frames="):
			frames = int(s.substr(7))
		elif s.begins_with("fov="):
			fov = float(s.substr(4))
		elif s.contains(","):
			points.append(_vec(s))
		elif s.contains("x"):
			size = Vector2i(int(s.get_slice("x", 0)), int(s.get_slice("x", 1)))
	root.unfocusable = true
	root.size = size
	var res: Resource = load(a[0])
	if res == null:
		print("cannot load ", a[0])
		quit(1)
		return
	var n: Node = (res as PackedScene).instantiate()
	root.add_child(n)
	if n.find_children("*", "Light3D", true, false).is_empty():
		_studio()
	if points.size() == 2:
		var c := Camera3D.new()
		c.fov = fov
		c.near = 0.02
		root.add_child(c)
		c.global_position = points[0]
		c.look_at(points[1], Vector3.UP if absf((points[1] - points[0]).normalized().y) < 0.99 else Vector3.FORWARD)
		c.make_current()
	for i in frames:
		root.size = size
		await process_frame
	await RenderingServer.frame_post_draw
	var im := root.get_texture().get_image()
	im.save_png(a[1])
	print("saved %s %dx%d, %d draw calls, %d triangles, %.0f MB video memory" % [a[1], im.get_width(), im.get_height(), Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME), Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0])
	quit(0)

## A plain model on its own still needs light to be judged by.
func _studio() -> void:
	var e := Environment.new()
	var sky := Sky.new()
	var m := ProceduralSkyMaterial.new()
	m.sky_top_color = Color("8fa3b3")
	m.sky_horizon_color = Color("d9dcd8")
	m.ground_bottom_color = Color("3a3d40")
	m.ground_horizon_color = Color("a9aba8")
	sky.sky_material = m
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color("6d7378")
	e.sky = sky
	e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	e.ambient_light_energy = 0.7
	e.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	e.tonemap_mode = Environment.TONE_MAPPER_AGX
	e.ssao_enabled = true
	var w := WorldEnvironment.new()
	w.environment = e
	root.add_child(w)
	for d: Array in [[Vector3(-50, 35, 0), 1.6, true], [Vector3(-20, -140, 0), 0.5, false]]:
		var l := DirectionalLight3D.new()
		l.rotation_degrees = d[0]
		l.light_energy = d[1]
		l.shadow_enabled = d[2]
		root.add_child(l)
