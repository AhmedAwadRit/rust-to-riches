@tool
extends EditorScenePostImport
## Runs when a .glb is imported. Gives every surface the shared material with its name from assets/materials/, turns `col_` meshes into
## static collision on layer 1, and `occ_` meshes into occluders. Set it as import script in the .import file.
const DIR := "res://assets/materials/"
const NO_SHADOW := ["print", "leak", "skylight", "glass_window", "glass_clear", "lamp_tube", "lamp_bulb", "puddle"]
var _seen := {}

func _post_import(scene: Node) -> Object:
	_walk(scene, scene)
	if get_source_file().begins_with("res://assets/garage/"): _flatten(scene)
	Slim.scene(scene)
	return scene

## A model's own root would sit one level below the scene root. Lift its children up, so paths are short: shutter_1/slat_00.
func _flatten(scene: Node) -> void:
	if scene.get_child_count() != 1 or scene.get_child(0).get_class() != "Node3D": return
	var r := scene.get_child(0) as Node3D
	if not r.transform.is_equal_approx(Transform3D.IDENTITY): return
	for c: Node in r.get_children():
		_own(c, null); r.remove_child(c); scene.add_child(c); _own(c, scene)
	scene.remove_child(r); r.free()

func _own(n: Node, o: Node) -> void:
	n.owner = o
	for c: Node in n.get_children(): _own(c, o)

func _walk(n: Node, root: Node) -> void:
	for c in n.get_children(): _walk(c, root)
	if not (n is MeshInstance3D): return
	var mi := n as MeshInstance3D
	if String(mi.name).begins_with("col_"): _collider(mi, root); return
	if String(mi.name).begins_with("occ_"): _occluder(mi, root); return
	var shadow := false
	for i in mi.mesh.get_surface_count():
		var m := mi.mesh.surface_get_material(i); var id := String(m.resource_name) if m else ""
		if not NO_SHADOW.has(id): shadow = true
		var path := DIR + id + ".tres"
		if _seen.has(id) or ResourceLoader.exists(path):
			if not _seen.has(id): _seen[id] = load(path)
			mi.mesh.surface_set_material(i, _seen[id])
		else: push_warning("no material '%s' for %s" % [id, mi.name])
	mi.gi_mode = GeometryInstance3D.GI_MODE_STATIC
	if not shadow: mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

func _put(body: Node3D, mi: MeshInstance3D, root: Node, child: Node3D) -> void:
	body.name = mi.name; body.transform = mi.transform; var p := mi.get_parent(); p.remove_child(mi); p.add_child(body); body.owner = root
	body.add_child(child); child.owner = root; mi.free()

func _collider(mi: MeshInstance3D, root: Node) -> void:
	var b := StaticBody3D.new(); b.collision_layer = 1; b.collision_mask = 0; var s := CollisionShape3D.new(); s.name = "shape"
	if String(mi.name).contains("mesh"): s.shape = mi.mesh.create_trimesh_shape()
	elif mi.mesh.get_faces().size() == 36:
		var bx := BoxShape3D.new(); var a := mi.mesh.get_aabb(); bx.size = a.size; s.shape = bx; s.position = a.get_center()
	else: s.shape = mi.mesh.create_convex_shape(true, true)
	_put(b, mi, root, s)

func _occluder(mi: MeshInstance3D, root: Node) -> void:
	var o := OccluderInstance3D.new(); var bx := BoxOccluder3D.new(); var a := mi.mesh.get_aabb(); bx.size = a.size; o.occluder = bx
	var h := Node3D.new(); o.position = a.get_center(); _put(h, mi, root, o)
