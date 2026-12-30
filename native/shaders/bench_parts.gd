extends SceneTree
## Pictures of chrome, rubber, castings, glass, lamps and what flies off tools.
##   gd.sh -s res://shaders/bench_parts.gd -- <folder> [name filter ...]

var b: PaintBench
var c: Camera3D
var folder := ""
var want := []

func _init() -> void:
	_go.call_deferred()

func _go() -> void:
	var a := OS.get_cmdline_user_args()
	folder = a[0]
	want = Array(a.slice(1))
	DirAccess.make_dir_recursive_absolute(folder)
	root.unfocusable = true
	root.size = Vector2i(1280, 720)
	b = (load("res://shaders/bench.tscn") as PackedScene).instantiate() as PaintBench
	b.car_dirt = 0.1
	b.rust_level = 0.4
	root.add_child(b)
	c = Camera3D.new()
	c.near = 0.02
	root.add_child(c)
	c.make_current()
	await process_frame
	for l: String in ["sun", "lamp"]:
		b.light = l
		await process_frame
		b.panels.visible = false
		var shelf := Node3D.new()
		shelf.position = Vector3(0, 0.55, 0)
		b.add_child(shelf)
		var x := -0.6
		for kind: Array in [["chrome", {}], ["rubber", {}], ["alloy_cast", {}], ["cast_iron", {}], ["alloy_machined", {}]]:
			for k in 3:
				var dirt: float = [0.0, 0.45, 1.0][k]
				_put(shelf, kind[0], Vector3(x, 0.22 * (2 - k), 0), {"dirt": dirt, "wear": [0.05, 0.4, 0.8][k]})
			x += 0.27
		await _shoot("parts_" + l, Vector3(0, 0.95, 1.55), Vector3(0, 0.75, 0), 45)
		await _shoot("parts_close_" + l, Vector3(0.02, 0.86, 0.36), Vector3(-0.02, 0.78, 0), 45)
		shelf.free()
		var panes := Node3D.new()
		panes.position = Vector3(0, 0.75, 0)
		b.add_child(panes)
		var i := 0
		for w: Dictionary in [{"dirt": 0.0, "wear": 0.05}, {"dirt": 0.6, "wear": 0.4, "wiper": Vector4(-0.225, -0.2, 0.04, 0.34)}, {"dirt": 0.1, "wear": 0.2, "crack": Vector4(0.26, 0.05, -0.01, 0.26)}, {"dirt": 0.15, "wear": 0.2, "rain": 0.8}]:
			_pane(panes, Vector3(-0.675 + 0.45 * i, 0, 0), w)
			i += 1
		panes.position.x = 0
		await _shoot("glass_" + l, Vector3(0.05, 0.95, 1.5), Vector3(0, 0.75, 0), 50)
		await _shoot("glass_close_" + l, Vector3(0.45, 0.85, 0.55), Vector3(0.45, 0.76, 0), 60)
		panes.free()
		var lamps := Node3D.new()
		lamps.position = Vector3(0, 0.7, 0)
		b.add_child(lamps)
		i = 0
		for w: Array in [["lens_clear", 0.0, 0.05], ["lens_clear", 1.0, 0.2], ["lens_clear", 0.0, 1.0], ["lens_amber", 0.0, 0.2], ["lens_amber", 1.0, 0.2], ["lens_red", 0.0, 0.2], ["lens_red", 1.0, 0.2]]:
			_lamp(lamps, w, Vector3(-0.66 + 0.22 * i, 0, 0))
			i += 1
		await _shoot("lamps_" + l, Vector3(0.0, 0.85, 1.05), Vector3(0, 0.7, 0), 50)
		lamps.free()
		for name: String in ["i4", "i2", "i6", "v8"]:
			var file := "res://assets/engines/%s.glb" % name
			if not ResourceLoader.exists(file) or not ["engine_", "engine_close_", "engine_clean_"].any(func(n: String) -> bool: return _wanted(n + l)):
				continue
			var e := (load(file) as PackedScene).instantiate() as Node3D
			e.position = Vector3(0, 0.55, 0)
			b.add_child(e)
			for n in e.find_children("col_*", "", true, false):
				n.visible = false
			CarMaterials.dress(e, {"dirt": 0.85, "wear": 0.55})
			await _shoot("engine_" + l, Vector3(0.75, 0.98, 0.85), Vector3(0, 0.62, 0), 45)
			await _shoot("engine_close_" + l, Vector3(0.25, 0.85, 0.42), Vector3(0.02, 0.68, 0.05), 50)
			CarMaterials.tell(e, {"dirt": 0.05, "wear": 0.05})
			await _shoot("engine_clean_" + l, Vector3(0.75, 0.98, 0.85), Vector3(0, 0.62, 0), 45)
			e.free()
		b.panels.visible = true
		for f: String in ["grind", "sand", "spray", "wash", "polish"]:
			var fx := ToolFx.make(f)
			b.add_child(fx)
			var h := b.body.hit(Vector3(2, 0.6, 0.05), Vector3.LEFT, 3.0)
			fx.aim(h.position, h.normal, h.position + Vector3(0.24, 0.10, 0.02) if f == "spray" else h.position + Vector3(0.45, 0.25, 0.12))
			fx.set_color(Color("35537a") if f == "spray" else Color(0.72, 0.66, 0.58))
			fx.run(true)
			await _shoot("fx_%s_%s" % [f, l], Vector3(1.75, 0.95, 0.75), Vector3(0.8, 0.58, 0.0), 45, 75)
			fx.free()
	quit(0)

func _wanted(n: String) -> bool:
	return want.is_empty() or want.any(func(s: String) -> bool: return n.match(s))

func _shoot(n: String, from: Vector3, to: Vector3, fov: float, frames := 14) -> void:
	if not _wanted(n):
		return
	c.fov = fov
	c.position = from
	c.look_at(to)
	for i in frames:
		root.size = Vector2i(1280, 720)
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(folder.path_join(n + ".png"))
	print(n)

func _named(n: String, col := Color(0.7, 0.7, 0.69), metal := 1.0, rough := 0.55) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.resource_name = n
	m.albedo_color = col
	m.metallic = metal
	m.roughness = rough
	return m

## A stand-in for a casting: a housing with a flange and a pipe, dirt in its corners and oil under the flange, in vertex colors.
func _put(to: Node3D, kind: String, at: Vector3, say: Dictionary) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for piece: Array in [[SphereMesh.new(), Vector3.ZERO, 0.062], [CylinderMesh.new(), Vector3(0, -0.035, 0), 0.08], [TorusMesh.new(), Vector3(0, 0.03, 0), 0.07]]:
		var m: PrimitiveMesh = piece[0]
		if m is SphereMesh:
			m.radius = piece[2]; m.height = piece[2] * 2.0
		elif m is CylinderMesh:
			m.top_radius = piece[2]; m.bottom_radius = piece[2]; m.height = 0.016; m.rings = 2; m.radial_segments = 48
		else:
			m.inner_radius = 0.045; m.outer_radius = 0.066
		var ar := m.get_mesh_arrays()
		var v: PackedVector3Array = ar[Mesh.ARRAY_VERTEX]
		var nr: PackedVector3Array = ar[Mesh.ARRAY_NORMAL]
		for i: int in ar[Mesh.ARRAY_INDEX]:
			var p: Vector3 = v[i] + piece[1]
			var near := clampf(1.0 - absf(p.y + 0.027) / 0.03, 0.0, 1.0)
			var oil := clampf(1.0 - absf(atan2(p.x, p.z)) / 0.5, 0.0, 1.0) * clampf((0.03 - p.y) / 0.03, 0.0, 1.0)
			st.set_color(Color(1.0 - clampf(near * 0.9 + maxf(nr[i].y, 0.0) * 0.5, 0.0, 1.0), 1.0 - oil, 1.0 - near * 0.4))
			st.set_normal(nr[i])
			st.set_uv(Vector2.ZERO)
			st.add_vertex(p)
	var mi := MeshInstance3D.new()
	mi.mesh = st.commit()
	mi.mesh.surface_set_material(0, _named(kind, Color(0.30, 0.29, 0.28) if kind == "cast_iron" else Color(0.86, 0.86, 0.85) if kind == "alloy_machined" else Color(0.68, 0.68, 0.665), 0.0 if kind == "cast_iron" else 1.0, 0.3 if kind == "alloy_machined" else 0.6))
	mi.position = at
	to.add_child(mi)
	CarMaterials.dress(to)
	CarMaterials.tell(mi, say)

func _pane(to: Node3D, at: Vector3, say: Dictionary) -> void:
	var mi := MeshInstance3D.new()
	var m := BoxMesh.new()
	m.size = Vector3(0.42, 0.42, 0.004)
	m.material = _named("glass_clear")
	mi.mesh = m
	mi.position = at
	mi.rotation_degrees.x = -12
	to.add_child(mi)
	CarMaterials.dress(to)
	CarMaterials.tell(mi, say)
	# Something to look at behind it.
	var back := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = Vector3(0.16, 0.2, 0.1)
	bm.material = _named("x", Color("b9552e") if int(at.x * 10.0) % 2 else Color("3c5a4a"), 0.0, 0.7)
	back.mesh = bm
	back.position = at + Vector3(0.02, -0.05, -0.3)
	to.add_child(back)

func _lamp(to: Node3D, w: Array, at: Vector3) -> void:
	var bowl := MeshInstance3D.new()
	var bm := SphereMesh.new()
	bm.radius = 0.085
	bm.height = 0.12
	bm.is_hemisphere = false
	bm.flip_faces = true
	bm.material = _named("reflector", Color(0.9, 0.9, 0.9), 1.0, 0.12)
	bowl.mesh = bm
	bowl.rotation_degrees.x = 90
	bowl.position = at + Vector3(0, 0, -0.012)
	to.add_child(bowl)
	var mi := MeshInstance3D.new()
	var m := BoxMesh.new()
	m.size = Vector3(0.18, 0.14, 0.012)
	m.material = _named(w[0])
	mi.mesh = m
	mi.position = at + Vector3(0, 0, 0.03)
	to.add_child(mi)
	CarMaterials.dress(to)
	CarMaterials.tell(mi, {"lit": w[1], "wear": w[2], "dirt": w[2] * 0.8, "middle": Vector4(at.x, at.y, at.z, 0.085)})
