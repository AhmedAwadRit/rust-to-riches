extends SceneTree
## Pictures of people.  gd.sh -s res://people/preview_people.gd -- <shots.json>
## {"out": "a.jpg", "size": [w,h], "cols": 4, "light": "day|shop|plain", "shots": [{"id": "rico_valdane", "pose": "neutral", "mood": "happy", "turn": 0, "from": [x,y,z], "aim": [x,y,z], "fov": 30, "face": {"smile": 1}, "say": 0.3, "version": "near|mid|far"}]}
## from and aim: y counts from the floor; with "head": true both are measured from the middle of the face.

func _init() -> void:
	_go.call_deferred()
	create_timer(420.0).timeout.connect(func() -> void:
		print("took too long")
		quit(1))

static func _v(a: Array) -> Vector3:
	return Vector3(a[0], a[1], a[2])

func _go() -> void:
	await shoot(self, JSON.parse_string(FileAccess.get_file_as_string(OS.get_cmdline_user_args()[0])))
	quit(0)

static func shoot(tree: SceneTree, j: Dictionary) -> void:
	var root := tree.root
	root.unfocusable = true
	root.msaa_3d = Viewport.MSAA_2X
	root.screen_space_aa = Viewport.SCREEN_SPACE_AA_SMAA
	var world := Node3D.new()
	root.add_child(world)
	load("res://people/preview_glb.gd").light(world, j.get("light", "day"))
	var floor_ := MeshInstance3D.new()
	var b := BoxMesh.new()
	b.size = Vector3(40, 0.1, 40)
	floor_.mesh = b
	var fm := StandardMaterial3D.new()
	fm.albedo_color = Color("77756f")
	fm.roughness = 0.9
	floor_.material_override = fm
	floor_.position.y = -0.05
	world.add_child(floor_)
	var cam := Camera3D.new()
	cam.near = 0.05
	world.add_child(cam)
	cam.make_current()
	var s := Vector2i(j.size[0], j.size[1])
	var cols: int = j.get("cols", 4)
	var shots: Array = j.shots
	var sheet := Image.create(s.x * mini(cols, shots.size()), s.y * ceili(float(shots.size()) / cols), false, Image.FORMAT_RGB8)
	var who: Node3D
	var last := ""
	for i in shots.size():
		var o: Dictionary = shots[i]
		if o.id != last:
			if who:
				who.free()
			var t := Time.get_ticks_msec()
			var kind: GDScript = load("res://people/actor.gd")
			if kind == null or not kind.can_instantiate():
				print("actor.gd does not compile")
				return
			who = kind.new()
			world.add_child(who)
			who.bring(o.id)
			print(o.id, " in ", Time.get_ticks_msec() - t, " ms")
			last = o.id
		who.rotation.y = deg_to_rad(o.get("turn", 0))
		who.gaze = _v(o.gaze) if o.has("gaze") else (_v(o.from) + (Vector3(0, who.face_rest().y, 0) if o.get("head", false) else Vector3.ZERO) if o.get("look", false) else null)
		who.show_only(o.get("version", ""))
		who.still(o.get("pose", "neutral"), o.get("mood", "neutral"), who.global_transform)
		who._blink_t = 5.0
		who._blink = 0.0
		who._faces(0.3)
		for k: String in o.get("face", {}):
			who.face.set_blend_shape_value(who._shape[k], o.face[k])
		var base := Vector3.ZERO
		if o.get("head", false):
			var h: Transform3D = who.skeleton.global_transform * who.skeleton.get_bone_global_pose(who.bone.head)
			base = h.origin + Vector3(0, 0.055, 0)
		cam.position = base + _v(o.from)
		cam.look_at(base + _v(o.aim))
		cam.fov = o.get("fov", 30)
		for f in 40 if i == 0 else 14:
			root.size = s
			await tree.process_frame
		await RenderingServer.frame_post_draw
		var im := root.get_texture().get_image()
		im.convert(Image.FORMAT_RGB8)
		if j.has("each"):
			im.save_jpg("%s/%02d_%s.jpg" % [j.each, i, o.id], 0.92)
		sheet.blit_rect(im, Rect2i(Vector2i.ZERO, s), Vector2i((i % cols) * s.x, (i / cols) * s.y))
	if j.has("out"):
		sheet.save_jpg(j.out, 0.9)
		print("saved ", j.out)
	world.queue_free()
	await tree.process_frame
