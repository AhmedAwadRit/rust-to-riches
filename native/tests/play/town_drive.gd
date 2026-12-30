extends SceneTree
## Starts town_drive_steps.gd once the autoloads exist: gd.sh -s res://tests/play/town_drive.gd -- <folder> [model=pico] [hour=10.5] [laps]

func _init() -> void:
	_go.call_deferred()

func _go() -> void:
	var steps := load("res://tests/play/town_drive_steps.gd") as GDScript
	if steps == null or not steps.can_instantiate(): # does not compile: say so and leave, instead of an empty window forever
		quit(1)
		return
	root.add_child(steps.new())
