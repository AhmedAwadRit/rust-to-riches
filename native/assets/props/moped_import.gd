@tool
extends EditorScenePostImport
## Runs when moped.glb is imported: its materials by name from this folder, and one mesh for near, one for far.
const NEAR_TO := 30.0 ## meters

func _post_import(scene: Node) -> Object:
	for mi: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
		for i in mi.mesh.get_surface_count():
			var m := mi.mesh.surface_get_material(i)
			var path := "res://assets/props/%s.tres" % (m.resource_name if m else "")
			if ResourceLoader.exists(path):
				mi.mesh.surface_set_material(i, load(path))
			else:
				push_warning("moped: no material '%s'" % path)
		if String(mi.name).ends_with("far"):
			mi.visibility_range_begin = NEAR_TO
			mi.visibility_range_end = 140.0
		else:
			mi.visibility_range_end = NEAR_TO
	Slim.scene(scene)
	return scene
