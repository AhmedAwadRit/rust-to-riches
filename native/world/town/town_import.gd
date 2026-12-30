@tool
extends EditorScenePostImport
## Runs when one of the town's .glb files is imported: shared materials by name, collision, occluders, draw distances and repeated props.
## What to do is written on each node by art/town/build.py (glTF "extras").
const DIR := "res://assets/town/materials/"
var _mats := {}

func _post_import(scene: Node) -> Object:
	for n in scene.find_children("*", "", true, false):
		if is_instance_valid(n): _node(n, scene)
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
	var b := StaticBody3D.new(); b.name = "body_" + n.name; b.collision_layer = 1; b.collision_mask = 0; b.set_meta("surface", e.get("surface", "concrete")); b.set_meta("grip", e.get("grip", 1.0)); b.transform = n.transform; _own(b, n.get_parent(), root)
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
	for t: Array in list: cells.get_or_add(Vector2i(floori(t[0] / size), floori(t[2] / size)), []).append(t)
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

## [x, y, z, kind, order]: street lamps and house lights. town.gd switches them.
func _lamps(n: Node, root: Node, list: Array) -> void:
	for l: Array in list:
		var o: Light3D = null
		if l[3] == "street":
			var sp := SpotLight3D.new(); sp.rotation_degrees.x = -90.0; sp.spot_range = 13.0; sp.spot_angle = 66.0; sp.spot_angle_attenuation = 0.7; sp.light_energy = 7.0; sp.spot_attenuation = 1.1; o = sp
		else:
			var om := OmniLight3D.new(); om.omni_range = 5.5 if l[3] == "porch" else 9.0; om.light_energy = 1.6 if l[3] == "porch" else 2.6; o = om
		o.name = "lamp"; o.position = Vector3(l[0], l[1], l[2]); o.shadow_enabled = false; o.add_to_group("town_lamps", true); o.set_meta("order", l[4]); o.light_color = Color("ff9a3d") if l[3] in ["street", "sodium"] else Color("ffc58f"); o.distance_fade_enabled = true; o.distance_fade_begin = 90.0; o.distance_fade_length = 30.0; o.light_specular = 0.6; o.visible = false
		_own(o, n.get_parent(), root)
