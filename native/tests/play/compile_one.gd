extends SceneTree
## Loads the scripts you name and says where they stop: gd_copy.sh <mirror> --headless -s res://tests/play/compile_one.gd -- res://mech/assembly_view.gd
func _init() -> void:
	(func() -> void:
		for f in OS.get_cmdline_user_args():
			print(f, " ", "ok" if load(f) and load(f).can_instantiate() else "FAIL")
		quit()).call_deferred()
