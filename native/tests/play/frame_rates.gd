extends SceneTree
## Starts frame_rates_steps.gd once the autoloads exist:  GD_ALONE=1 GD_SIZE=1920x1080 gd_copy.sh <mirror> -s res://tests/play/frame_rates.gd -- <folder> [low medium ...] [car=magpie]

func _init() -> void:
	_go.call_deferred()

func _go() -> void:
	var steps := load("res://tests/play/frame_rates_steps.gd") as GDScript
	if steps == null or not steps.can_instantiate(): # does not compile: say so and leave, instead of an empty window forever
		quit(1)
		return
	root.add_child(steps.new())
