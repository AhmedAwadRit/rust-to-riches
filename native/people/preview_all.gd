extends SceneTree
## Several jobs in one go, since every start of the game costs a minute.
##   gd.sh --fixed-fps 30 -s res://people/preview_all.gd -- <jobs.json>
## [{"pack": folder, "ids": [...]}, {"stills": {...}}, {"moves": {...}}]   for the last two see preview_people.gd and preview_moves.gd

func _init() -> void:
	_go.call_deferred()
	create_timer(1500.0).timeout.connect(func() -> void:
		print("took too long")
		quit(1))

func _go() -> void:
	var t := Time.get_ticks_msec()
	for j: Dictionary in JSON.parse_string(FileAccess.get_file_as_string(OS.get_cmdline_user_args()[0])):
		if j.has("pack"):
			load("res://people/person_pack.gd").pack(j.pack, j.get("ids", []))
		elif j.has("stills"):
			await load("res://people/preview_people.gd").shoot(self, j.stills)
		elif j.has("moves"):
			await load("res://people/preview_moves.gd").film(self, j.moves)
		print(j.keys()[0], " done after ", (Time.get_ticks_msec() - t) / 1000, " s")
	quit(0)
