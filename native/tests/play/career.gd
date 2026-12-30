extends SceneTree
## Starts career_steps.gd once the autoloads exist: gd.sh --headless -s res://tests/play/career.gd [-- <folder for pictures>]

func _init() -> void:
	_go.call_deferred()

func _go() -> void:
	root.add_child((load("res://tests/play/career_steps.gd") as GDScript).new())
