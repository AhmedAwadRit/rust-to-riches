extends SceneTree
## A beginner who does what the H key says, and nothing else: see told_steps.gd.
##   gd_copy.sh <mirror> --headless -s res://tests/play/told.gd -- [days=20] [seed=7]

func _init() -> void:
	_go.call_deferred()

func _go() -> void:
	var steps := load("res://tests/play/told_steps.gd") as GDScript
	if steps == null or not steps.can_instantiate():
		quit(1)
		return
	root.add_child(steps.new())
