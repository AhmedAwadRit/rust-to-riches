extends SceneTree
## Film strips of somebody moving.  gd.sh --fixed-fps 30 -s res://people/preview_moves.gd -- <strips.json>
## {"size": [w,h], "each": folder, "light": "day", "strips": [{"name": "walk", "id": "Rico Valdane", "do": [["walk_to", [0,0,-4], 1.4]], "wait": 0.8, "every": 0.1, "count": 12, "cols": 12, "from": [3,1.2,0], "aim": [0,0.9,0], "fov": 30, "follow": true}]}
## "do" may hold several calls; numbers in it are seconds to wait between them.

func _init() -> void:
	_go.call_deferred()
	create_timer(900.0).timeout.connect(func() -> void:
		print("took too long")
		quit(1))

static func _v(a: Array) -> Vector3:
	return Vector3(a[0], a[1], a[2])

static func _args(a: Array) -> Array:
	return a.map(func(x: Variant) -> Variant: return _v(x) if x is Array else x)

static func _run(tree: SceneTree, who: Node3D, calls: Array) -> void:
	for c: Variant in calls:
		if c is float or c is int:
			await tree.create_timer(float(c)).timeout
		else:
			who.callv(c[0], _args(c.slice(1)))

func _go() -> void:
	await film(self, JSON.parse_string(FileAccess.get_file_as_string(OS.get_cmdline_user_args()[0])))
	quit(0)

static func film(tree: SceneTree, j: Dictionary) -> void:
	var root := tree.root
	root.unfocusable = true
	root.msaa_3d = Viewport.MSAA_2X
	root.screen_space_aa = Viewport.SCREEN_SPACE_AA_SMAA
	var world := Node3D.new()
	root.add_child(world)
	load("res://people/preview_glb.gd").light(world, j.get("light", "day"))
	var floor_ := MeshInstance3D.new()
	var b := BoxMesh.new()
	b.size = Vector3(60, 0.1, 60)
	floor_.mesh = b
	var fm := StandardMaterial3D.new()
	fm.albedo_texture = _checks()
	fm.uv1_scale = Vector3(60, 60, 60)
	fm.uv1_triplanar = true
	fm.uv1_world_triplanar = true
	fm.uv1_scale = Vector3.ONE
	fm.roughness = 0.9
	floor_.material_override = fm
	floor_.position.y = -0.05
	world.add_child(floor_)
	var cam := Camera3D.new()
	cam.near = 0.05
	world.add_child(cam)
	cam.make_current()
	var s := Vector2i(j.size[0], j.size[1])
	var kind: GDScript = load("res://people/person.gd" if ResourceLoader.exists("res://people/person.gd") else "res://people/person.gd")
	if kind == null or not kind.can_instantiate():
		print("person does not compile")
		return
	for o: Dictionary in j.strips:
		var who: Node3D = kind.new()
		who.set_person(o.id, {"hair": "short"})
		who.position = _v(o.get("at", [0, 0, 0]))
		who.rotation.y = deg_to_rad(o.get("turn", 0))
		world.add_child(who)
		cam.position = _v(o.from)
		cam.look_at(_v(o.aim))
		cam.fov = o.get("fov", 30)
		root.size = s
		for f in 30:
			await tree.process_frame
		_run(tree, who, o.do)
		await tree.create_timer(o.get("wait", 0.0)).timeout
		var cols: int = o.get("cols", 12)
		var n: int = o.count
		var sheet := Image.create(s.x * mini(cols, n), s.y * ceili(float(n) / cols), false, Image.FORMAT_RGB8)
		var slid := 0.0
		var was: Array[Vector3] = []
		var stood: Array[bool] = [false, false]
		for i in n:
			if o.get("follow", false):
				cam.position = _v(o.from) + who.global_position
				cam.look_at(_v(o.aim) + who.global_position)
			root.size = s
			await tree.process_frame
			await RenderingServer.frame_post_draw
			var im := root.get_texture().get_image()
			im.convert(Image.FORMAT_RGB8)
			sheet.blit_rect(im, Rect2i(Vector2i.ZERO, s), Vector2i((i % cols) * s.x, (i / cols) * s.y))
			var t0 := 0.0
			while t0 < float(o.get("every", 0.1)) - 0.001:
				await tree.process_frame
				t0 += 1.0 / 30.0
				# How far a standing foot moves over the floor, measured on the ball of the foot itself.
				var body: Node3D = who.body
				for k in 2:
					var foot: Transform3D = body.skeleton.global_transform * body.skeleton.get_bone_global_pose(body.bone["ball_" + "rl"[k]])
					if was.size() < 2:
						was.append(foot.origin)
					elif stood[k] and body._feet[k].t < 0.0 and body._feet[k].up > -1.0:
						slid = maxf(slid, Vector2(foot.origin.x - was[k].x, foot.origin.z - was[k].z).length())
					was[k] = foot.origin
					stood[k] = body._feet[k].t < 0.0 and body._feet[k].up > -1.0
		print(o.name, ": a standing foot moved at most ", snappedf(slid * 1000.0, 0.1), " mm in a frame, live ", snappedf(who.body.speed, 0.01), " m/s")
		sheet.save_jpg("%s/%s.jpg" % [j.each, o.name], 0.88)
		who.queue_free()
		await tree.process_frame
	world.queue_free()
	await tree.process_frame

static func _checks() -> Texture2D:
	var im := Image.create(64, 64, false, Image.FORMAT_RGB8)
	for y in 64:
		for x in 64:
			im.set_pixel(x, y, Color("8a8781") if (x / 16 + y / 16) % 2 else Color("75726c"))
	im.generate_mipmaps()
	return ImageTexture.create_from_image(im)
