extends SceneTree
## The real game: everything in the garage is switched on, then the career ends, is loaded, and a new one begins. Nothing may go on sounding.
##   bash tools/gd_copy.sh <mirror> --headless -s res://tests/audio/garage_in_game.gd

func _init() -> void:
	_go.call_deferred()

func _go() -> void:
	var steps := load("res://tests/audio/garage_in_game_steps.gd") as GDScript
	if steps == null or not steps.can_instantiate():
		quit(1)
		return
	root.add_child(steps.new())
