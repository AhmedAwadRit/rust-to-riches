extends SceneTree
## Starts people_steps.gd once the autoloads exist: gd.sh -s res://tests/play/people.gd -- <folder> [car bay work paint night outside title]

func _init() -> void:
	_go.call_deferred()

func _go() -> void:
	root.add_child((load("res://tests/play/people_steps.gd") as GDScript).new())
