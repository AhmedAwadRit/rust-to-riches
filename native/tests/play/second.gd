extends SceneTree
## The second car, the first one without the lesson: see second_steps.gd.
##   gd_copy.sh <mirror> -s res://tests/play/second.gd -- keys [seed=7] [ad=<model>] <folder for pictures>

func _init() -> void:
	_go.call_deferred()

func _go() -> void:
	var steps := load("res://tests/play/second_steps.gd") as GDScript
	if steps == null or not steps.can_instantiate():
		quit(1)
		return
	root.add_child(steps.new())
