extends SceneTree
## Takes the pictures of the page where you pick a car (assets/ui/cars): gd_copy.sh <mirror> -s res://tests/play/car_cards.gd -- <folder>
## Again only when a car looks different.

func _init() -> void:
	_go.call_deferred()

func _go() -> void:
	var steps := load("res://tests/play/car_cards_steps.gd") as GDScript
	if steps == null or not steps.can_instantiate():
		quit(1)
		return
	root.add_child(steps.new())
