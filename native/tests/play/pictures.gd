extends SceneTree
## Starts pictures_steps.gd once the autoloads exist: gd.sh -s res://tests/play/pictures.gd -- <folder> [car bay work paint night outside title]

func _init() -> void:
	_go.call_deferred()

func _go() -> void:
	root.add_child((load("res://tests/play/pictures_steps.gd") as GDScript).new())
