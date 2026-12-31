@tool
extends EditorScenePostImport
## For cars and engines: works out while importing what would otherwise keep the player waiting each time such a car comes into the picture.
## Collision shapes stay on the meshes (core/shapes.gd), what can be seen of the paint from outside stays on the root (shaders/body/body_layout.gd).
## tools/compress_textures.py enters this script in the .import file of every car and engine.

func _post_import(scene: Node) -> Object:
	var shapes := load("res://core/shapes.gd") as GDScript
	var layout := load("res://shaders/body/body_layout.gd") as GDScript
	for n: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
		if n.mesh == null:
			continue
		if String(n.name).begins_with("col_"):
			shapes.hull(n.mesh)
			shapes.full_hull(n.mesh)
		else:
			shapes.exact(n.mesh)
	for n: Node in _touched(scene):
		for m: Node in [n] + n.find_children("*", "MeshInstance3D", true, false):
			if m is MeshInstance3D and m.mesh and not String(m.name).begins_with("col_"):
				shapes.hull(m.mesh)
	if not (layout.painted(scene) as Array).is_empty():
		layout.of(scene)
	Slim.scene(scene)
	return scene

## Lids that have no helper mesh of their own (fuel flap, glovebox), and the two cloth roofs: play/hinge.gd and play/soft_top.gd wrap what is seen.
func _touched(scene: Node) -> Array[Node]:
	var out: Array[Node] = []
	for n: Node in scene.find_children("hinge_*", "Node3D", true, false):
		var id := String(n.name).trim_prefix("hinge_")
		if not scene.find_child("col_" + id, true, false) and not scene.find_child("col_hinge_" + id, true, false):
			out.append(n)
	var info: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://vehicles/data/%s.json" % get_source_file().get_file().get_basename()))
	if info is Dictionary and info.has("soft_top"):
		for k: String in ["up", "down"]:
			var n := scene.find_child(info.soft_top[k][0], true, false)
			if n:
				out.append(n)
	return out
