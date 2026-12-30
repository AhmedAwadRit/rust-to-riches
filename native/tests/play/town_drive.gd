extends SceneTree
## Starts town_drive_steps.gd once the autoloads exist: gd.sh -s res://tests/play/town_drive.gd -- <folder> [model=pico] [hour=10.5] [laps]

func _init() -> void:
	_go.call_deferred()

func _go() -> void:
	root.add_child((load("res://tests/play/town_drive_steps.gd") as GDScript).new())
