extends SceneTree
## Art check: loads .glb files without importing them and puts several views on one sheet.
##   gd.sh -s res://people/preview_glb.gd -- <shots.json>
## {"file": "a.glb", "out": "a.png", "size": [w,h], "cols": 3, "light": "day|shop|plain", "wire": false,
##  "views": [{"from": [x,y,z], "at": [x,y,z], "fov": 30}]}

func _init() -> void:
	_go.call_deferred()

static func v3(a: Array) -> Vector3:
	return Vector3(a[0], a[1], a[2])

func _go() -> void:
	var j: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(OS.get_cmdline_user_args()[0]))
	var doc := GLTFDocument.new()
	var st := GLTFState.new()
	if doc.append_from_file(j.file, st) != OK:
		print("cannot read ", j.file)
		quit(1)
		return
	root.unfocusable = true
	root.add_child(doc.generate_scene(st))
	for n in root.find_children("*", "MeshInstance3D", true, false):
		if j.has("only") and not (String(n.name) in j.only):
			n.visible = false
	light(root, j.get("light", "plain"))
	var s := Vector2i(j.size[0], j.size[1])
	var cam := Camera3D.new()
	cam.near = 0.01
	root.add_child(cam)
	cam.make_current()
	if j.get("wire", false):
		RenderingServer.set_debug_generate_wireframes(true)
		root.debug_draw = Viewport.DEBUG_DRAW_WIREFRAME
	var cols: int = j.get("cols", 3)
	var views: Array = j.views
	var sheet := Image.create(s.x * mini(cols, views.size()), s.y * ceili(float(views.size()) / cols), false, Image.FORMAT_RGB8)
	for i in views.size():
		root.size = s
		cam.fov = views[i].get("fov", 30)
		cam.global_position = v3(views[i].from)
		var d := (v3(views[i].at) - cam.global_position).normalized()
		cam.look_at(v3(views[i].at), Vector3.UP if absf(d.y) < 0.95 else Vector3.FORWARD)
		for f in 6 if i else 20:
			root.size = s
			await process_frame
		await RenderingServer.frame_post_draw
		var im := root.get_texture().get_image()
		im.convert(Image.FORMAT_RGB8)
		sheet.blit_rect(im, Rect2i(Vector2i.ZERO, s), Vector2i((i % cols) * s.x, (i / cols) * s.y))
	sheet.save_jpg(j.out, 0.9) if String(j.out).ends_with(".jpg") else sheet.save_png(j.out)
	print("saved ", j.out)
	quit(0)

## Three lights to judge people by. day: noon beside the sea. shop: tungsten at the bench and a cold tube above. plain: soft and even.
static func light(to: Node, kind: String) -> void:
	var e := Environment.new()
	var sky := Sky.new()
	var m := ProceduralSkyMaterial.new()
	e.background_mode = Environment.BG_COLOR
	e.sky = sky
	sky.sky_material = m
	e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	e.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	e.tonemap_mode = Environment.TONE_MAPPER_AGX
	e.ssao_enabled = true
	e.ssao_radius = 0.25
	e.ssao_intensity = 1.5
	var lamps: Array = []
	match kind:
		"day":
			m.sky_top_color = Color("7f9cc0")
			m.sky_horizon_color = Color("ccdcea")
			m.ground_bottom_color = Color("6f7072")
			m.ground_horizon_color = Color("a9aba8")
			e.background_color = Color("9fb2c2")
			e.ambient_light_energy = 0.85
			lamps = [["sun", Vector3(-42, 38, 0), Color("fff4e6"), 2.0]]
		"shop":
			m.sky_top_color = Color("2b2c2e")
			m.sky_horizon_color = Color("3d3a36")
			m.ground_bottom_color = Color("2a2623")
			m.ground_horizon_color = Color("38332e")
			e.background_color = Color("2b2927")
			e.ambient_light_energy = 0.9
			lamps = [["omni", Vector3(-1.3, 2.2, -1.2), Color("ffc58f"), 5.0], ["omni", Vector3(1.2, 3.2, 0.6), Color("eaf2e6"), 5.0]]
		_:
			m.sky_top_color = Color("8fa3b3")
			m.sky_horizon_color = Color("d9dcd8")
			m.ground_bottom_color = Color("3a3d40")
			m.ground_horizon_color = Color("a9aba8")
			e.background_color = Color("6d7378")
			e.ambient_light_energy = 0.6
			lamps = [["sun", Vector3(-35, 145, 0), Color.WHITE, 1.3], ["sun", Vector3(-20, -30, 0), Color.WHITE, 0.6]]
	var w := WorldEnvironment.new()
	w.environment = e
	to.add_child(w)
	for l: Array in lamps:
		var n: Light3D
		if l[0] == "sun":
			n = DirectionalLight3D.new()
			n.rotation_degrees = l[1]
			n.directional_shadow_max_distance = 12.0
		else:
			n = OmniLight3D.new()
			n.position = l[1]
			n.omni_range = 9.0
			n.light_size = 0.05
		n.light_color = l[2]
		n.light_energy = l[3]
		n.shadow_enabled = true
		n.shadow_blur = 1.0
		to.add_child(n)
