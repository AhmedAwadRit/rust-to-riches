extends SceneTree
## test_route.gd for some cars only.

func _initialize() -> void:
	_run.call_deferred()

func _run() -> void:
	var t: Object = (load("res://tests/mech/test_route.gd") as GDScript).new()
	t.only = OS.get_cmdline_user_args()
	await t.test_never_through_the_car()
	print("done")
	quit()
