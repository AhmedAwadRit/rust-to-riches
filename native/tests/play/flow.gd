extends SceneTree
## Plays the real game from a list of steps and takes pictures on the way:
##   gd.sh -s res://tests/play/flow.gd -- <out folder> title shot:title act:title/new_career shot:new act:new_career/start wait:2 shot:garage key:interact ...
## Steps: shot:<name>, wait:<seconds>, act:<screen>/<action>[/json], key:<action>[/seconds], at:<x,y,z>[/<x,y,z look>], call:<Shop method>[/arg]

const MAIN := "res://main/main.tscn"
var main: Node
var out := ""

func _init() -> void:
	_go.call_deferred()

func _go() -> void:
	var a := OS.get_cmdline_user_args()
	out = a[0]
	DirAccess.make_dir_recursive_absolute(out)
	main = (load(MAIN) as PackedScene).instantiate()
	root.add_child(main)
	current_scene = main
	for s in a.slice(1):
		await _step(s)
	print("flow done")
	quit()

func _step(s: String) -> void:
	var kind := s.get_slice(":", 0)
	var rest := s.substr(kind.length() + 1)
	print("step ", s)
	match kind:
		"title":
			while main.get("mode") != 1:
				await process_frame
			await create_timer(1.6).timeout
		"wait":
			await create_timer(float(rest)).timeout
		"shot":
			for i in 3:
				await process_frame
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_png(out.path_join(rest + ".png"))
		"act":
			var p := rest.split("/", true, 2)
			main.call("_on_action", p[0], p[1], JSON.parse_string(p[2]) if p.size() > 2 else {})
			await create_timer(0.3).timeout
		"play":
			while main.get("mode") != 2:
				await process_frame
			await create_timer(1.2).timeout
		"key":
			var p := rest.split("/")
			Input.action_press(p[0])
			var e := InputEventAction.new()
			e.action = p[0]
			e.pressed = true
			Input.parse_input_event(e)
			await create_timer(float(p[1]) if p.size() > 1 else 0.1).timeout
			Input.action_release(p[0])
			var r := InputEventAction.new()
			r.action = p[0]
			r.pressed = false
			Input.parse_input_event(r)
			await create_timer(0.1).timeout
		"at":
			var p := rest.split("/")
			var pl: Node = main.get("player")
			pl.call("place", Transform3D(Basis(), _v(p[0])))
			if p.size() > 1:
				pl.call("face", _v(p[1]))
			await create_timer(0.2).timeout
		"call":
			var p := rest.split("/", true, 1)
			var shop: Node = main.get("shop")
			if p.size() > 1:
				await shop.call(p[0], str_to_var(p[1]))
			else:
				await shop.call(p[0])
		"fps":
			var n := 0
			var t := Time.get_ticks_usec()
			while Time.get_ticks_usec() - t < 2000000:
				await process_frame
				n += 1
			print("fps %.1f  draw calls %d  triangles %d  video memory %d MB" % [n / 2.0, Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
				Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME), int(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0)])

func _v(s: String) -> Vector3:
	var f := s.split_floats(",")
	return Vector3(f[0], f[1], f[2])
