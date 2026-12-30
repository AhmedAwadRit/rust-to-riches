extends SceneTree
## People in the real workshop and in town: gd.sh -s res://people/preview_place.gd -- <folder> [night over back far crowd]

func _init() -> void:
	_go.call_deferred()

func _go() -> void:
	root.add_child((load("res://people/preview_place_steps.gd") as GDScript).new())
