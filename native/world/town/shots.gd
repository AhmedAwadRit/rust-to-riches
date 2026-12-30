extends SceneTree
## Several pictures of the town in one run, with draw calls and triangles for each.
##   gd.sh -s res://world/town/shots.gd -- <out dir> [WxH] [hour=10.5] [wet=0] [garage] name:x,y,z:x,y,z[:fov] ...
## A height starting with g is measured from the ground: 0,g1.68,9

var _msaa := Viewport.MSAA_2X
var _eye: SubViewport # the pictures are drawn here, not in the window

func _init() -> void:
	_go.call_deferred()

func _go() -> void:
	var a := OS.get_cmdline_user_args(); var size := Vector2i(1280, 720); var views: Array[String] = []; var hours: Array[float] = []; var wet := 0.0; var garage := false; var perf := false
	for s in a.slice(1):
		if s.begins_with("hour="): hours.append(float(s.substr(5)))
		elif s.begins_with("wet="): wet = float(s.substr(4))
		elif s == "garage": garage = true
		elif s == "perf": perf = true
		elif s.begins_with("msaa="): _msaa = int(s.substr(5))
		elif s.contains(":"): views.append(s)
		elif s.contains("x"): size = Vector2i(int(s.get_slice("x", 0)), int(s.get_slice("x", 1)))
	if hours.is_empty(): hours = [10.5]
	# A gentle start: an empty picture, the sky, then one part after the other at a small size, the sun last. Showing all of it in the first frame made the driver reset.
	root.unfocusable = true; root.size = Vector2i(480, 270); DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); var t0 := Time.get_ticks_msec()
	root.disable_3d = true; _eye = SubViewport.new(); _eye.size = Vector2i(480, 270); _eye.render_target_update_mode = SubViewport.UPDATE_ALWAYS; root.add_child(_eye)
	for k in ["msaa_3d", "screen_space_aa", "use_taa", "use_debanding", "scaling_3d_mode", "scaling_3d_scale", "mesh_lod_threshold", "positional_shadow_atlas_size", "use_occlusion_culling", "anisotropic_filtering_level"]: _eye.set(k, root.get(k))
	_eye.msaa_3d = _msaa as Viewport.MSAA; _eye.screen_space_aa = Viewport.SCREEN_SPACE_AA_SMAA # what the High preset sets
	var c := Camera3D.new(); c.near = 0.05; c.far = 5000.0; _eye.add_child(c); c.make_current(); c.position = Vector3(22, 8.2, -93); await _frames(6)
	var town: Node3D = (load("res://world/town/town.tscn") as PackedScene).instantiate(); print("loaded in %d ms" % (Time.get_ticks_msec() - t0)); var parts: Array[Node3D] = []
	for n in town.get_children(): if n is Node3D and n.name != "spots": n.visible = false; parts.append(n)
	root.add_child(town); print("ready in %d ms" % (Time.get_ticks_msec() - t0)); var sun := town.get_node("sun") as Light3D; town.set("wet", wet); town.set("time_of_day", hours[0]); sun.visible = false; c.look_at(Vector3(20, 8.5, -80)); await _frames(10)
	for n in parts:
		if n != sun: n.visible = true; await _frames(8)
	sun.visible = true; await _frames(8); print("shown in %d ms" % (Time.get_ticks_msec() - t0))
	if garage and ResourceLoader.exists("res://world/garage/garage.tscn"):
		var g: Node3D = (load("res://world/garage/garage.tscn") as PackedScene).instantiate(); g.set("own_sky", false); var e := g.get_node_or_null("environment"); if e: g.remove_child(e); e.free()
		root.add_child(g); g.set("time_of_day", hours[0]); g.set("show_outside", false) # as main.gd does it: the garage's stand-in for the town goes, its lamps do not draw the street into their shadows
		for m: GeometryInstance3D in town.find_children("*", "GeometryInstance3D", true, false): m.layers = 4
		for l: Light3D in g.find_children("*", "Light3D", true, false): l.shadow_caster_mask = (l.shadow_caster_mask | 4) if l is DirectionalLight3D else (l.shadow_caster_mask & ~4)
	for i in 3: await physics_frame
	for h in hours:
		town.set("time_of_day", h)
		for v in views:
			var p := v.split(":"); c.fov = float(p[3]) if p.size() > 3 else 60.0; c.global_position = _point(p[1], town); c.look_at(_point(p[2], town))
			if _eye.size != size: _eye.size = size
			await _frames(24)
			var ms := 0.0
			if perf:
				RenderingServer.viewport_set_measure_render_time(_eye.get_viewport_rid(), true)
				for i in 40: await process_frame; if i > 9: ms += RenderingServer.viewport_get_measured_render_time_gpu(_eye.get_viewport_rid()) / 30.0
			await RenderingServer.frame_post_draw
			var f := "%s/%s%s.png" % [a[0], p[0], "" if hours.size() == 1 else "_%02d" % int(h)]; _eye.get_texture().get_image().save_png(f)
			print("%s  %d draw calls  %dk triangles  %d objects  %.0f MB%s" % [f.get_file(), Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1000.0, Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME), Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0, ("  seen %dk, for shadows %dk" % [RenderingServer.viewport_get_render_info(_eye.get_viewport_rid(), RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME) / 1000, RenderingServer.viewport_get_render_info(_eye.get_viewport_rid(), RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW, RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME) / 1000]) + ("  gpu %.1f ms (%.0f fps)" % [ms, 1000.0 / maxf(ms, 0.01)] if perf else "")])
	quit(0)

func _frames(n: int) -> void:
	for i in n: await process_frame

func _point(s: String, town: Node3D) -> Vector3:
	var p := s.split(","); var y := p[1]
	if y.begins_with("g"): var h: Dictionary = town.call("surface_at", Vector3(float(p[0]), 14.0, float(p[2]))) if false else _ground(float(p[0]), float(p[2])); return Vector3(float(p[0]), h.y + float(y.substr(1)), float(p[2]))
	return Vector3(float(p[0]), float(y), float(p[2]))

func _ground(x: float, z: float) -> Dictionary:
	var q := PhysicsRayQueryParameters3D.create(Vector3(x, 40, z), Vector3(x, -10, z), 1); var h := root.get_world_3d().direct_space_state.intersect_ray(q); return {"y": h.position.y if h else 0.0}
