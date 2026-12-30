extends SceneTree
## Everything heavy in the garage, done by the assist: gd.sh -s res://tests/play/workshop.gd -- <folder> [meters lift hoist tools paper]

func _init() -> void:
	_go.call_deferred()

func _go() -> void:
	var steps := load("res://tests/play/workshop_steps.gd") as GDScript
	if steps == null or not steps.can_instantiate(): # does not compile: say so and leave, instead of an empty window forever
		quit(1)
		return
	root.add_child(steps.new())
