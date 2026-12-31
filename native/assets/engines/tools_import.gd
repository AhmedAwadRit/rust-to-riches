@tool
extends EditorScenePostImport
## Hands look for a child called `grip` in every tool, but a glTF file wants each name only once.
## So the file says `grip__tool_grinder`, and here it becomes `grip`. The same goes for `grip_left` and `screen`.

func _post_import(scene: Node) -> Object:
	for n: Node in scene.find_children("*__*", "", true, false):
		n.name = String(n.name).get_slice("__", 0)
	Slim.scene(scene)
	return scene
