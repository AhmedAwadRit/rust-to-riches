extends SceneTree
## Starts look_shots.gd once the autoloads are there. See that file for how to call it.

func _init() -> void:
	_go.call_deferred()

func _go() -> void:
	await process_frame
	var s := load("res://tests/mech/look_shots.gd") as GDScript
	if s == null or not s.can_instantiate():
		quit(1)
		return
	root.add_child(s.new())
