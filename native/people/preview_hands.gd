extends SceneTree
## Pictures of the player's hands as the player sees them.
##   gd.sh -s res://people/preview_hands.gd -- <shots.json>
## {"out": "a.jpg", "size": [w,h], "cols": 3, "light": "day|shop", "look": {"skin": 3}, "shots": ["idle", {"pose": "ratchet_swing", "at": 0.4, "from": [x,y,z], "aim": [x,y,z], "fov": 60, "look": {}}]}

const STEEL := Color("9aa0a4")
const DARK := Color("1c1f22")
var _hands: Node3D
var _props := {}

func _init() -> void:
	_go.call_deferred()

func _mat(c: Color, metal := 0.0, rough := 0.6) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.metallic = metal
	m.roughness = rough
	return m

func _part(to: Node3D, mesh: Mesh, m: Material, at := Vector3.ZERO, turn := Vector3.ZERO) -> void:
	var n := MeshInstance3D.new()
	n.mesh = mesh
	n.material_override = m
	n.position = at
	n.rotation_degrees = turn
	to.add_child(n)

func _rod(r: float, l: float, r2 := -1.0) -> CylinderMesh:
	var c := CylinderMesh.new()
	c.top_radius = r
	c.bottom_radius = r if r2 < 0.0 else r2
	c.height = l
	c.radial_segments = 32
	return c

func _box(s: Vector3) -> BoxMesh:
	var b := BoxMesh.new()
	b.size = s
	return b

## Stand-ins with the true size of each thing. Tools lie along +X with their working end at the origin.
func _prop(pose: String) -> Node3D:
	var n := Node3D.new()
	var lie := Vector3(0, 0, 90)
	var at := Transform3D.IDENTITY
	if pose.begins_with("ratchet"):
		_part(n, _rod(0.017, 0.022), _mat(STEEL, 1, 0.25))
		_part(n, _rod(0.0065, 0.10), _mat(STEEL, 1, 0.25), Vector3(0.065, 0, 0), lie)
		_part(n, _rod(0.0125, 0.125), _mat(Color("7a1f1a"), 0, 0.45), Vector3(0.178, 0, 0), lie)
		at.origin.x = 0.178
	elif pose.begins_with("screwdriver"):
		_part(n, _rod(0.0035, 0.11), _mat(STEEL, 1, 0.25), Vector3(0.055, 0, 0), lie)
		_part(n, _rod(0.0165, 0.105), _mat(Color("b88a1c"), 0, 0.35), Vector3(0.16, 0, 0), lie)
		at.origin.x = 0.165
	elif pose.begins_with("spray"):
		_part(n, _rod(0.0155, 0.12), _mat(STEEL, 1, 0.35), Vector3(0.09, 0, 0), lie)
		_part(n, _rod(0.014, 0.17), _mat(STEEL, 1, 0.35), Vector3(0.018, 0.045, 0))
		_part(n, _rod(0.042, 0.10), _mat(DARK), Vector3(-0.055, 0.03, 0), lie)
		at.origin.x = 0.09
	elif pose.begins_with("grinder"):
		_part(n, _rod(0.030, 0.26), _mat(Color("2c4a42"), 0, 0.5), Vector3(0.18, 0, 0), lie)
		_part(n, _rod(0.0575, 0.006), _mat(DARK), Vector3(0.0, -0.035, 0))
		_part(n, _rod(0.026, 0.06), _mat(STEEL, 1, 0.4), Vector3(0.02, -0.005, 0))
		_part(n, _rod(0.0155, 0.12), _mat(DARK), Vector3(0.0, 0.085, 0))
		at.origin.x = 0.24
	elif pose.begins_with("flashlight"):
		_part(n, _rod(0.0175, 0.17), _mat(DARK, 0.6, 0.35), Vector3(0.12, 0, 0), lie)
		_part(n, _rod(0.0175, 0.045, 0.026), _mat(DARK, 0.6, 0.35), Vector3(0.015, 0, 0), lie)
		at.origin.x = 0.12
	elif pose.begins_with("hold_small"):
		_part(n, _rod(0.006, 0.030), _mat(STEEL, 1, 0.3), Vector3.ZERO, lie)
		_part(n, _rod(0.0095, 0.007), _mat(STEEL, 1, 0.3), Vector3(-0.017, 0, 0), lie)
	elif pose.begins_with("grab"):
		var s := SphereMesh.new()
		s.radius = 0.034
		s.height = 0.068
		_part(n, s, _mat(STEEL, 1, 0.4))
	elif pose.begins_with("write"):
		_part(n, _rod(0.0045, 0.14), _mat(Color("20365c"), 0, 0.3), Vector3(0.045, 0, 0), lie)
	elif pose.begins_with("key"):
		_part(n, _box(Vector3(0.026, 0.0024, 0.024)), _mat(DARK), Vector3.ZERO)
		_part(n, _box(Vector3(0.03, 0.002, 0.008)), _mat(STEEL, 1, 0.3), Vector3(-0.026, 0, 0))
	elif pose.begins_with("money"):
		_part(n, _box(Vector3(0.068, 0.140, 0.004)), _mat(Color("7f9a80"), 0, 0.9), Vector3(0, 0.045, 0))
	else:
		return null
	n.set_meta("grip", at)
	return n

func _board() -> Node3D:
	var n := Node3D.new()
	_part(n, _box(Vector3(0.23, 0.32, 0.0032)), _mat(Color("5c4128"), 0, 0.7), Vector3(0.02, 0.16, 0))
	_part(n, _box(Vector3(0.205, 0.285, 0.0008)), _mat(Color("e8e4d6"), 0, 0.95), Vector3(0.02, 0.15, 0.002))
	n.set_meta("grip", Transform3D.IDENTITY)
	return n

func _go() -> void:
	var j: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(OS.get_cmdline_user_args()[0]))
	root.unfocusable = true
	var world := Node3D.new()
	root.add_child(world)
	load("res://people/preview_glb.gd").light(world, j.get("light", "day"))
	_part(world, _box(Vector3(12, 0.1, 12)), _mat(Color("77756f"), 0, 0.9), Vector3(0, -1.72, 0))
	_part(world, _box(Vector3(12, 5, 0.1)), _mat(Color("8b9089"), 0, 0.9), Vector3(0, 0.6, -4))
	var cam := Camera3D.new()
	cam.near = 0.04
	cam.fov = 60
	world.add_child(cam)
	_hands = load("res://people/hands.gd").new()
	cam.add_child(_hands)
	var eye := Camera3D.new()
	eye.near = 0.02
	world.add_child(eye)
	_hands.look(_opt(j.get("look", {})))
	var s := Vector2i(j.size[0], j.size[1])
	var cols: int = j.get("cols", 3)
	var shots: Array = j.shots
	var sheet := Image.create(s.x * mini(cols, shots.size()), s.y * ceili(float(shots.size()) / cols), false, Image.FORMAT_RGB8)
	for i in shots.size():
		var o: Dictionary = shots[i] if shots[i] is Dictionary else {"pose": shots[i]}
		var p: String = o.pose
		if o.has("look"):
			_hands.look(_opt(o.look))
		for side: String in ["r", "l"]:
			var had: Node3D = _hands.grip(null, side)
			if had:
				had.free()
		_hands.let_go()
		if _hands.data.clips.has(p):
			_hands.play(p, 0.001, 0.0)
			_hands.scrub(o.get("at", 0.0))
		else:
			_hands.pose(p, 0.001)
		var t := _prop(p)
		if t and not o.get("bare", false):
			_hands.grip(t)
		if p.begins_with("write") or p.begins_with("clipboard"):
			_hands.grip(_board(), "l")
		var extra := Node3D.new()
		cam.add_child(extra)
		if p == "carry":
			_part(extra, _box(Vector3(0.334, 0.24, 0.30)), _mat(Color("9a7a52"), 0, 0.9), Vector3(0, -0.19, -0.58))
		elif p.begins_with("steer"):
			var tor := TorusMesh.new()
			tor.inner_radius = 0.170 - 0.0135
			tor.outer_radius = 0.170 + 0.0135
			var wheel := Node3D.new()
			extra.add_child(wheel)
			_part(wheel, tor, _mat(DARK, 0, 0.6), Vector3.ZERO, Vector3(90, 0, 0))
			_part(wheel, _box(Vector3(0.31, 0.03, 0.012)), _mat(DARK, 0, 0.6), Vector3(0, 0, -0.02))
			wheel.position = Vector3(0, -0.28, -0.50)
			wheel.rotation_degrees = Vector3(-22, 0, 0)
			wheel.rotate_object_local(Vector3.BACK, deg_to_rad(o.get("turn", 0.0)))
			_hands.steer(wheel)
		root.size = s
		if o.has("from"):
			eye.position = _v(o.from)
			eye.look_at(_v(o.aim))
			eye.fov = o.get("fov", 35)
			eye.make_current()
		else:
			cam.fov = o.get("fov", 60)
			cam.make_current()
		for f in 40 if i == 0 else 24:
			root.size = s
			await process_frame
		await RenderingServer.frame_post_draw
		var im := root.get_texture().get_image()
		im.convert(Image.FORMAT_RGB8)
		if j.has("each"):
			im.save_jpg("%s/%02d_%s.jpg" % [j.each, i, p], 0.92)
		sheet.blit_rect(im, Rect2i(Vector2i.ZERO, s), Vector2i((i % cols) * s.x, (i / cols) * s.y))
		extra.free()
	if j.has("out"):
		sheet.save_jpg(j.out, 0.9)
		print("saved ", j.out)
	quit(0)

func _v(a: Array) -> Vector3:
	return Vector3(a[0], a[1], a[2])

func _opt(d: Dictionary) -> Dictionary:
	for k: String in ["sleeve", "glove"]:
		if d.get(k) is String:
			d[k] = Color(d[k])
	return d
