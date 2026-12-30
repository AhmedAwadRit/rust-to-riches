extends SceneTree
## Everything heavy in the garage, done by the assist: gd.sh -s res://tests/play/workshop.gd -- <folder> [meters lift hoist tools paper]

func _init() -> void:
	(func() -> void: root.add_child((load("res://tests/play/workshop_steps.gd") as GDScript).new())).call_deferred()
