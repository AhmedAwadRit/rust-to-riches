extends SceneTree
## Plays with a controller only, or with keyboard and mouse only, see pad_steps.gd: gd.sh --headless -s res://tests/play/pad.gd [-- [keys] [<folder for pictures>] [only=flip,drive,engine]]

func _init() -> void:
	_go.call_deferred()

func _go() -> void:
	var steps := load("res://tests/play/pad_steps.gd") as GDScript
	if steps == null or not steps.can_instantiate():
		quit(1)
		return
	root.add_child(steps.new())
