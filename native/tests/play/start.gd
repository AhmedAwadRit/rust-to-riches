extends SceneTree
## How long the start takes and what it looks like: gd_copy.sh <mirror> -s res://tests/play/start.gd -- <folder>
## Prints when each thing is there, in seconds since the engine started, and takes a picture every half second until the logo stands.

func _init() -> void:
	_go.call_deferred()

func _go() -> void:
	var out: String = OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute(out)
	root.get_node("Saves").set("folder", "user://test_saves")
	print("engine up       %5.1f" % _now())
	var scene := load("res://main/main.tscn") as PackedScene
	print("main scene read %5.1f" % _now())
	var main := scene.instantiate()
	root.add_child(main)
	current_scene = main
	print("first frame     %5.1f" % _now())
	var n := 0
	var next := 0.0
	var longest := 0.0
	var last := _now()
	var said := ""
	var there := 0.0
	while there == 0.0 or _now() < there + 3.0:
		await process_frame
		longest = maxf(longest, _now() - last)
		last = _now()
		var w: Node = main.get("_wait")
		var t := "title" if main.get("mode") == 1 else String(w.get("_word").text) if w else "black"
		if t != said:
			print("%-24s from %5.1f  (longest standstill so far %.1f)" % [t, _now(), longest])
			said = t
			next = 0.0
		if t == "title" and there == 0.0:
			there = _now()
		if _now() >= next:
			next = _now() + 0.5
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_png("%s/%02d.png" % [out, n])
			n += 1
	print("start over, %d pictures" % n)
	quit()

func _now() -> float:
	return Time.get_ticks_msec() / 1000.0
