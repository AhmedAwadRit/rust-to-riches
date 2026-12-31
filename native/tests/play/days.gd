extends SceneTree
## Lives a career with real keys: an order, an auction, letters, nights, Rico's lot, the engine on the hoist, saving and loading. See days_steps.gd.
##   gd_copy.sh <mirror> --headless -s res://tests/play/days.gd -- [keys] [only=order,auction] [<picture folder>]

func _initialize() -> void:
	_run.call_deferred()

func _run() -> void:
	var steps := load("res://tests/play/days_steps.gd") as GDScript
	if steps == null or not steps.can_instantiate():
		quit(1)
		return
	root.add_child(steps.new())
