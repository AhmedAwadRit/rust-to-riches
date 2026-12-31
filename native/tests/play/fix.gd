extends SceneTree
## Repairs cars with real keys: buys the part, unbolts what is in the way, fits it, does it up and puts everything back. See fix_steps.gd.
##   gd_copy.sh <mirror> --headless -s res://tests/play/fix.gd -- [keys] [car=pico] [fix=thermostat,discs] [<picture folder>]

func _initialize() -> void:
	_run.call_deferred()

func _run() -> void:
	var steps := load("res://tests/play/fix_steps.gd") as GDScript
	if steps == null or not steps.can_instantiate():
		quit(1)
		return
	root.add_child(steps.new())
