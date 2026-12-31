@tool
extends EditorScenePostImport
## Runs when one of the town's .glb files is imported: shared materials by name, collision, occluders, draw distances and repeated props.
## What to do is written on each node by art/town/build.py (glTF "extras").
const DIR := "res://assets/town/materials/"
var _mats := {}
var _joins := {} # [group, block] -> pieces: all plants of one block become one mesh, and so do its boulders

func _post_import(scene: Node) -> Object:
	for n in scene.find_children("*", "", true, false):
		if is_instance_valid(n): _node(n, scene)
	_join_all(scene)
	Slim.scene(scene, 600) # in the distance larger shapes do need their levels of detail
	return scene

func _info(n: Node) -> Dictionary:
	var e: Variant = n.get_meta("extras", {})
	if n is MeshInstance3D and (e as Dictionary).is_empty() and n.mesh: e = n.mesh.get_meta("extras", {})
	return e if e is Dictionary else {}

func _own(n: Node, parent: Node, root: Node) -> void:
	parent.add_child(n); n.owner = root

func _node(n: Node, root: Node) -> void:
	var e := _info(n); var mi := n as MeshInstance3D
	if mi:
		for i in mi.mesh.get_surface_count():
			var m := mi.mesh.surface_get_material(i); var id := String(m.resource_name) if m else ""; var p := DIR + id + ".tres"
			if not _mats.has(id): _mats[id] = load(p) if ResourceLoader.exists(p) else null
			if _mats[id]: mi.mesh.surface_set_material(i, _mats[id])
			else: push_warning("town: no material '%s' for %s" % [id, mi.name])
		if float(e.get("shadow", 1)) < 0.5: mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if float(e.get("shadow", 1)) > 1.5: mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY; mi.ignore_occlusion_culling = true
		if e.has("vis_end"):
			mi.visibility_range_end = e.vis_end; mi.visibility_range_end_margin = minf(8.0, float(e.vis_end) * 0.1)
		if e.has("vis_begin"): mi.visibility_range_begin = e.vis_begin
		if e.has("lod_bias"): mi.lod_bias = e.lod_bias
		mi.gi_mode = GeometryInstance3D.GI_MODE_STATIC
	if e.get("col", "") == "mesh":
		var s := ConcavePolygonShape3D.new(); s.set_faces(mi.mesh.get_faces()); _body(n, root, e, [[s, Transform3D()]])
	if e.has("boxes"): _boxes(n, root, e, JSON.parse_string(e.boxes))
	if e.has("occ"):
		for b: Array in JSON.parse_string(e.occ):
			var o := OccluderInstance3D.new(); var bx := BoxOccluder3D.new(); bx.size = Vector3(b[3], b[4], b[5]); o.occluder = bx; o.position = Vector3(b[0], b[1], b[2]); o.rotation_degrees.y = b[6] if b.size() > 6 else 0.0; o.name = "occluder"; _own(o, n.get_parent(), root)
	if e.has("inst"): _many(mi, root, e, JSON.parse_string(e.inst))
	if e.has("lamps"): _lamps(n, root, JSON.parse_string(e.lamps))
	if n.has_meta("extras"): n.remove_meta("extras")
	if mi and (e.has("inst") or e.get("hidden", 0)): n.get_parent().remove_child(n); n.free()

func _body(n: Node3D, root: Node, e: Dictionary, shapes: Array) -> void:
	var b := StaticBody3D.new(); b.name = "body_" + n.name; b.collision_layer = 1; b.collision_mask = 0; b.set_meta("surface", e.get("surface", "concrete")); b.set_meta("grip", e.get("grip", 1.0)); if e.has("road"): b.set_meta("road", e.road)
	b.transform = n.transform; _own(b, n.get_parent(), root)
	for s: Array in shapes:
		var c := CollisionShape3D.new(); c.shape = s[0]; c.transform = s[1]; _own(c, b, root)

func _boxes(n: Node3D, root: Node, e: Dictionary, list: Array) -> void:
	var by := {}
	for b: Array in list:
		var k: String = b[7] if b.size() > 7 else e.get("surface", "concrete"); var bx := BoxShape3D.new(); bx.size = Vector3(maxf(b[3], 0.02), maxf(b[4], 0.02), maxf(b[5], 0.02))
		by.get_or_add(k, []).append([bx, Transform3D(Basis(Vector3.UP, deg_to_rad(b[6] if b.size() > 6 else 0.0)), Vector3(b[0], b[1], b[2]))])
	for k: String in by: _body(n, root, {"surface": k, "grip": 0.8 if k in ["wood", "metal"] else e.get("grip", 1.0)}, by[k])

## Repeated things: one MultiMesh per 60 m square. inst = [x, y, z, turn, scale, ...]
## A headless import cannot store where the copies stand (the renderer keeps that), so the places travel as metadata and town.gd hands them over.
func _many(mi: MeshInstance3D, root: Node, e: Dictionary, list: Array) -> void:
	var cells := {}; var size: float = e.get("cell", 60.0)
	for t: Array in list: cells.get_or_add(Vector2i(floori(t[0] / size + 0.5), floori(t[2] / size + 0.5)), []).append(t)
	if e.has("bake"):
		for k: Vector2i in cells:
			for part: Array in _round_garage(cells[k]): (_joins.get_or_add([e.bake, k, part[0]], []) as Array).append([mi.mesh, part[1], mi.cast_shadow, mi.visibility_range_end])
		return
	for k: Vector2i in cells:
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = mi.mesh; mm.instance_count = cells[k].size(); var o := MultiMeshInstance3D.new(); o.multimesh = mm; o.name = "%s_%d_%d" % [mi.name, k.x, k.y]
		var buf := PackedFloat32Array(); var box := AABB(); var own := mi.mesh.get_aabb()
		for i in mm.instance_count:
			var t: Array = cells[k][i]; var sc: float = t[4] if t.size() > 4 else 1.0; var b := Basis(Vector3.UP, deg_to_rad(t[3]))
			if t.size() > 5: b = b * Basis(Vector3.RIGHT, deg_to_rad(t[5])) * Basis(Vector3.BACK, deg_to_rad(t[6]))
			var tr := Transform3D(b.scaled(Vector3.ONE * sc), Vector3(t[0], t[1], t[2])); var q := tr.basis; var p := tr.origin
			buf.append_array([q.x.x, q.y.x, q.z.x, p.x, q.x.y, q.y.y, q.z.y, p.y, q.x.z, q.y.z, q.z.z, p.z]); box = tr * own if i == 0 else box.merge(tr * own)
		mm.custom_aabb = box.grow(0.3); o.set_meta("places", buf); o.add_to_group("town_many", true)
		o.cast_shadow = mi.cast_shadow; o.visibility_range_end = mi.visibility_range_end; o.visibility_range_end_margin = mi.visibility_range_end_margin; o.visibility_range_begin = mi.visibility_range_begin; o.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; _own(o, mi.get_parent(), root)

## The garage's light grid (garage.tscn, "gi") blackens whatever touches its box but lies outside of it, as soon as the sun is off. One mesh over the whole
## square touches it. So the grass around it comes in four pieces that do not: in front, behind, left and right.
const GRID := Rect2(-8.3, -10.65, 16.6, 14.6)
func _round_garage(list: Array) -> Array:
	var near := GRID.grow(0.36); var parts := {}
	if not list.any(func(t: Array) -> bool: return near.grow(12.0).has_point(Vector2(t[0], t[2]))): return [["", list]]
	for t: Array in list: parts.get_or_add("s" if t[2] > near.end.y else "n" if t[2] < near.position.y else "w" if t[0] < near.position.x else "e" if t[0] > near.end.x else "in", []).append(t)
	return parts.keys().map(func(k: String) -> Array: return [k, parts[k]])

## [x, y, z, kind, order]: street lamps and house lights. town.gd switches them.
## Energy, reach, angle and color of each kind of lamp. The same numbers stand in art/town/lampmap.py, which paints their light for the distance.
const LAMP := {"street": [17.0, 34.0, 76.0, "ffa552"], "sodium": [6.5, 18.0, 0.0, "ffa552"], "shop": [6.0, 13.0, 0.0, "ffc58f"], "sign": [4.6, 11.0, 0.0, "ffc58f"], "canopy": [5.0, 14.0, 0.0, "fff0dc"], "porch": [2.6, 8.0, 0.0, "ffc58f"]}

## Real light without shadow near the eye, gone at 100 m. x, y, z, kind, how late it goes on.
func _lamps(n: Node, root: Node, list: Array) -> void:
	for l: Array in list:
		var k: Array = LAMP.get(l[3], LAMP.porch); var o: Light3D = null
		if k[2] > 0.0:
			var sp := SpotLight3D.new(); sp.rotation_degrees.x = -90.0; sp.spot_range = k[1]; sp.spot_angle = k[2]; sp.spot_angle_attenuation = 0.7; sp.spot_attenuation = 1.0; o = sp
		else:
			var om := OmniLight3D.new(); om.omni_range = k[1]; om.omni_attenuation = 1.0; o = om
		o.name = "lamp"; o.position = Vector3(l[0], l[1], l[2]); o.light_energy = k[0]; o.light_color = Color(k[3] as String); o.shadow_enabled = false; o.light_specular = 0.6; o.visible = false; o.add_to_group("town_lamps", true); o.set_meta("order", l[4])
		o.distance_fade_enabled = true; o.distance_fade_begin = 70.0; o.distance_fade_length = 32.0
		_own(o, n.get_parent(), root)

func _place(t: Array) -> Transform3D:
	var b := Basis(Vector3.UP, deg_to_rad(t[3]))
	if t.size() > 5: b = b * Basis(Vector3.RIGHT, deg_to_rad(t[5])) * Basis(Vector3.BACK, deg_to_rad(t[6]))
	return Transform3D(b.scaled(Vector3.ONE * (t[4] if t.size() > 4 else 1.0)), Vector3(t[0], t[1], t[2]))

## One mesh out of many copies, with levels of detail of its own where the shape is solid.
func _join_all(root: Node) -> void:
	for key: Array in _joins:
		var group := key[0] as String; var list: Array = _joins[key]; var v := PackedVector3Array(); var nn := PackedVector3Array(); var u := PackedVector2Array(); var u2 := PackedVector2Array(); var c := PackedColorArray(); var ix := PackedInt32Array(); var far := 0.0; var shadow := 0; var mat: Material
		for p: Array in list:
			var a := (p[0] as Mesh).surface_get_arrays(0); mat = (p[0] as Mesh).surface_get_material(0); shadow = maxi(shadow, p[2]); far = maxf(far, p[3]); var i0: PackedInt32Array = a[Mesh.ARRAY_INDEX]
			for t: Array in p[1]:
				var tr := _place(t); var o := v.size(); var ix2 := i0.duplicate()
				for i in ix2.size(): ix2[i] += o
				v.append_array(tr * (a[Mesh.ARRAY_VERTEX] as PackedVector3Array)); nn.append_array(Transform3D(tr.basis.orthonormalized()) * (a[Mesh.ARRAY_NORMAL] as PackedVector3Array)); u.append_array(a[Mesh.ARRAY_TEX_UV]); u2.append_array(a[Mesh.ARRAY_TEX_UV2]); c.append_array(a[Mesh.ARRAY_COLOR]); ix.append_array(ix2)
		var arr := []; arr.resize(Mesh.ARRAY_MAX); arr[Mesh.ARRAY_VERTEX] = v; arr[Mesh.ARRAY_NORMAL] = nn; arr[Mesh.ARRAY_TEX_UV] = u; arr[Mesh.ARRAY_TEX_UV2] = u2; arr[Mesh.ARRAY_COLOR] = c; arr[Mesh.ARRAY_INDEX] = ix
		var st := SurfaceTool.new(); st.create_from_arrays(arr); st.generate_tangents(); var im := ImporterMesh.new(); im.add_surface(Mesh.PRIMITIVE_TRIANGLES, st.commit_to_arrays(), [], {}, mat, group)
		if group in ["wood", "rocks", "track", "poles", "bits"]: im.generate_lods(25.0, 60.0, [])
		var o := MeshInstance3D.new(); o.mesh = im.get_mesh(); o.name = "%s_%d_%d%s" % [group, key[1].x, key[1].y, key[2]]; o.cast_shadow = shadow as GeometryInstance3D.ShadowCastingSetting; o.visibility_range_end = far; o.visibility_range_end_margin = minf(8.0, far * 0.1); o.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; _own(o, root, root)
	_joins.clear()
