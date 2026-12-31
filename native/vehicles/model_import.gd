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
	if not (layout.painted(scene) as Array).is_empty():
		layout.of(scene)
	Slim.scene(scene)
	return scene
