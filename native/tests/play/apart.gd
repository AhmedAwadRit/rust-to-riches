extends SceneTree
## tools/gd_copy.sh <mirror> [--headless] -s res://tests/play/apart.gd [-- <folder for pictures>]
func _init() -> void:
	_go.call_deferred()

func _go() -> void:
	root.add_child((load("res://tests/play/apart_steps.gd") as GDScript).new())
