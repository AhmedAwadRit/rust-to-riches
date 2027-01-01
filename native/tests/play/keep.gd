extends SceneTree
## tools/gd_copy.sh <mirror> [--headless] -s res://tests/play/keep.gd [-- <folder for pictures>]
func _init() -> void:
	_go.call_deferred()

func _go() -> void:
	root.add_child((load("res://tests/play/keep_steps.gd") as GDScript).new())
