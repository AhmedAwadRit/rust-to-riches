extends SceneTree
## test_first_look.gd for some cars only.

func _initialize() -> void:
	_run.call_deferred()

func _run() -> void:
	var t: Object = (load("res://tests/mech/test_first_look.gd") as GDScript).new()
	t.only = OS.get_cmdline_user_args()
	await t.test_the_first_look_shows_where_to_begin()
	print("done")
	quit()
