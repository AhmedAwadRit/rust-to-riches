extends SceneTree
## Bakes the light grid of the garage, once with bay 1 open and once closed. Needs a GPU, so no --headless:
##   bash tools/gd.sh -s res://world/garage/bake_gi.gd
## The game's materials are shaders, which the baker cannot read, so every surface gets a plain stand-in with its average color.
## Sheet walls, roof and shutters get a second skin further out: one grid cell (26 cm, 64 cells on the long side) is thicker than the sheet, and without it the
## sun on the outside would glow on the inside.
## Glass and lamps stay out: light has to pass the glass, and the lamps are real lights that can be switched.
const SKIP := ["glass_window", "glass_clear", "skylight", "lamp_tube", "lamp_bulb", "lamp_dead", "lamp_sodium", "screen_on", "indicator", "net", "glass_jar", "sea", "far", "leaf"]
const THIN := ["steel_sheet", "steel_shutter"]
const FIXED := {"brick_inside": Color("#7d8878"), "brick_outside": Color("#8a5f4c"), "concrete_floor": Color("#6f6c66"), "print": Color("#9a9078"), "oil": Color("#0c0b0a")}
var _avg := {}

func _initialize() -> void:
	var g: Node3D = (load("res://world/garage/garage.tscn") as PackedScene).instantiate(); root.add_child(g); await process_frame; await process_frame
	var src := g.get_node("gi") as VoxelGI
	for state: String in ["open", "closed"]:
		g.call("set_shutter", 0, 1.0 if state == "open" else 0.0); await process_frame
		var t := Time.get_ticks_msec(); var stage := Node3D.new(); root.add_child(stage); var n := 0
		var box := src.global_transform * AABB(-src.size * 0.5, src.size)
		for m: Node in g.find_children("*", "MeshInstance3D", true, false):
			var mi := m as MeshInstance3D
			if not mi.is_visible_in_tree() or mi.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY or not box.intersects(mi.global_transform * mi.get_aabb()): continue
			var out := ArrayMesh.new()
			for i in mi.mesh.get_surface_count():
				var mat := mi.mesh.surface_get_material(i); var id := String(mat.resource_name) if mat else ""
				if SKIP.has(id): continue
				var arr := mi.mesh.surface_get_arrays(i)
				if THIN.has(id):
					var skin := _skin(arr, mi.global_transform, src.size.x / (64 << src.subdiv) * 1.6)
					if skin.size() > 0: out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, skin); var k := StandardMaterial3D.new(); k.albedo_color = Color(0.3, 0.3, 0.3); out.surface_set_material(out.get_surface_count() - 1, k)
				var s := StandardMaterial3D.new(); s.albedo_color = _color(id, mat) * _tint(arr); s.albedo_color.a = 1.0; out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr); out.surface_set_material(out.get_surface_count() - 1, s)
			if out.get_surface_count() == 0: continue
			var c := MeshInstance3D.new(); c.mesh = out; c.gi_mode = GeometryInstance3D.GI_MODE_STATIC; stage.add_child(c); c.global_transform = mi.global_transform; n += 1
		var v := VoxelGI.new(); v.size = src.size; v.subdiv = src.subdiv; stage.add_child(v); v.global_transform = src.global_transform; await process_frame
		v.bake(stage, false); await process_frame
		if v.data == null: push_error("bake gave nothing"); quit(1); return
		v.data.energy = 1.1; v.data.dynamic_range = 4.0; v.data.bias = 1.0; v.data.normal_bias = 0.6; v.data.propagation = 0.75; v.data.use_two_bounces = true; v.data.interior = false
		var p := "res://world/garage/garage_gi_%s.res" % state; var e := ResourceSaver.save(v.data, p, ResourceSaver.FLAG_COMPRESS)
		print("baked ", state, " from ", n, " meshes in ", Time.get_ticks_msec() - t, " ms, save ", error_string(e), ", ", FileAccess.get_file_as_bytes(p).size() / 1024, " KB"); stage.free()
	quit()

func _skin(arr: Array, t: Transform3D, off: float) -> Array:
	var v := arr[Mesh.ARRAY_VERTEX] as PackedVector3Array; var ix := arr[Mesh.ARRAY_INDEX] as PackedInt32Array; var p := PackedVector3Array(); var nn := PackedVector3Array(); var inv := t.affine_inverse()
	for i in range(0, ix.size(), 3):
		var a := t * v[ix[i]]; var b := t * v[ix[i + 1]]; var c := t * v[ix[i + 2]]; var n := (b - a).cross(c - a).normalized().abs(); var m := (a + b + c) / 3.0; var o := Vector3.ZERO
		if m.y > 4.0 and n.y > 0.7: o = Vector3(0, 1, 0)
		elif m.x > 7.5 or m.x < -7.5: o = Vector3(signf(m.x), 0, 0)
		elif m.z > -0.4: o = Vector3(0, 0, 1)
		elif m.z < -9.6: o = Vector3(0, 0, -1)
		else: continue
		for q: Vector3 in [a, b, c]: p.append(inv * (q + o * off)); nn.append(inv.basis * o)
	if p.is_empty(): return []
	var r := []; r.resize(Mesh.ARRAY_MAX); r[Mesh.ARRAY_VERTEX] = p; r[Mesh.ARRAY_NORMAL] = nn; return r

func _tint(arr: Array) -> Color:
	var c: Variant = arr[Mesh.ARRAY_COLOR]
	if c == null or (c as PackedColorArray).is_empty(): return Color.WHITE
	var a := c as PackedColorArray; var s := Vector3.ZERO; var k := maxi(1, a.size() / 200); var n := 0
	for i in range(0, a.size(), k): s += Vector3(a[i].r, a[i].g, a[i].b); n += 1
	s /= n; return Color(s.x, s.y, s.z)

func _color(id: String, m: Material) -> Color:
	if FIXED.has(id): return FIXED[id]
	if _avg.has(id): return _avg[id]
	var c := Color(0.5, 0.5, 0.5)
	if m is ShaderMaterial:
		var sm := m as ShaderMaterial; var al: Variant = sm.get_shader_parameter("albedo"); c = al if al is Color else Color.WHITE; var t := sm.get_shader_parameter("albedo_tex") as Texture2D; var gain: Variant = sm.get_shader_parameter("gain")
		if t:
			var im := t.get_image(); if im.is_compressed(): im.decompress()
			im.clear_mipmaps(); im.resize(8, 8, Image.INTERPOLATE_BILINEAR); var s := Vector3.ZERO
			for y in 8:
				for x in 8: var q := im.get_pixel(x, y); s += Vector3(q.r, q.g, q.b)
			s /= 64.0; c = Color(c.r * s.x, c.g * s.y, c.b * s.z)
		if gain is float: c = Color(c.r * pow(gain, 0.45), c.g * pow(gain, 0.45), c.b * pow(gain, 0.45))
	elif m is StandardMaterial3D: c = (m as StandardMaterial3D).albedo_color
	_avg[id] = c; return c
