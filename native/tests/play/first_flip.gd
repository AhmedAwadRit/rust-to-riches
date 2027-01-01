extends SceneTree
## Plays "Your first flip" from the first step to the last with real keys, then buys a tool, saves and loads. See first_flip_steps.gd.
##   gd_copy.sh <mirror> [--headless] -s res://tests/play/first_flip.gd -- [keys] [<picture folder>]
## Without a picture there is no paint to work on: headless it sets the numbers of the bodywork by hand.

func _initialize() -> void:
	_run.call_deferred()

func _run() -> void:
	var steps := load("res://tests/play/first_flip_steps.gd") as GDScript
	if steps == null or not steps.can_instantiate():
		quit(1)
		return
	root.add_child(steps.new())
