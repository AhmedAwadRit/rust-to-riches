extends SceneTree
## Which bolts of which car can be seen and turned, a table for each: gd_copy.sh <mirror> --headless -s res://tests/mech/reach_cars.gd [-- brute kanzler]

func _initialize() -> void:
	_run.call_deferred()

func _run() -> void:
	var t: Object = (load("res://tests/mech/test_pico.gd") as GDScript).new()
	var want := OS.get_cmdline_user_args()
	for f in DirAccess.get_files_at("res://vehicles/data"):
		var id := f.get_basename()
		if f.get_extension() != "json" or (want and not id in want):
			continue
		print("== ", id)
		t.model = id
		await t.test_every_bolt_can_be_reached()
	print("done")
	quit()
