extends SceneTree
## Looks for single pixels that are far too bright (each one becomes a white ball once the glow gets hold of it): stands still at some places
## and compares many frames, with people walking by.   gd_copy.sh <mirror> -s res://world/town/glare.gd -- <out dir> [hour=19.2] [frames=240] [nobody] name:x,y,z:x,y,z ...
var _eye: SubViewport
func _init() -> void: _go.call_deferred()
func _frames(n: int) -> void: for i in n: await process_frame
func _go() -> void:
	var a := OS.get_cmdline_user_args(); var hour := 19.2; var frames := 240; var nobody := false; var views: Array[String] = []
	for s in a.slice(1):
		if s.begins_with("hour="): hour = float(s.substr(5))
		elif s.begins_with("frames="): frames = int(s.substr(7))
		elif s == "nobody": nobody = true
		else: views.append(s)
	root.unfocusable = true; root.size = Vector2i(480, 270); root.disable_3d = true
	_eye = SubViewport.new(); _eye.size = Vector2i(960, 540); _eye.render_target_update_mode = SubViewport.UPDATE_ALWAYS; root.add_child(_eye); _eye.msaa_3d = Viewport.MSAA_2X
	var c := Camera3D.new(); c.near = 0.05; c.far = 5000.0; c.fov = 60.0; _eye.add_child(c); c.make_current(); c.position = Vector3(22, 8.2, -93); await _frames(6)
	var town: Node3D = (load("res://world/town/town.tscn") as PackedScene).instantiate(); var parts: Array[Node3D] = []
	for n in town.get_children(): if n is Node3D and n.name != "spots": n.visible = false; parts.append(n)
	root.add_child(town); town.set("time_of_day", hour); await _frames(8)
	for n in parts: n.visible = true; await _frames(6)
	var crowd: Node3D = null; var cast: Array = JSON.parse_string(FileAccess.get_file_as_string("res://assets/people/cast.json")).crowd; var lines: Array = JSON.parse_string(FileAccess.get_file_as_string("res://world/town/walks.json"))
	for v in views:
		var p := v.split(":"); var e := p[1].split_floats(","); var t := p[2].split_floats(","); c.global_position = Vector3(e[0], e[1], e[2]); c.look_at(Vector3(t[0], t[1], t[2]))
		if crowd: crowd.free()
		if not nobody:
			crowd = (load("res://people/crowd.gd") as GDScript).new(); root.add_child(crowd); var n := 0; var ahead := c.global_position - c.global_basis.z * 34.0
			for l: Dictionary in lines:
				for i in l.line.size() - 1:
					var x := Vector3(l.line[i][0], l.line[i][1], l.line[i][2]); var y := Vector3(l.line[i + 1][0], l.line[i + 1][1], l.line[i + 1][2]); var q := Geometry3D.get_closest_point_to_segment(ahead, x, y)
					if q.distance_to(ahead) < 26.0 and x.distance_to(y) > 6.0 and n < cast.size():
						for k in 4: if n < cast.size(): crowd.call("walk", PackedVector3Array([x, y]), {"id": cast[n], "at": clampf(x.distance_to(q) / x.distance_to(y) + (k - 1.5) * 4.0 / x.distance_to(y), 0.02, 0.98), "loop": true}); n += 1
			print("%s: %d people" % [p[0], n])
		await _frames(30); var counts: Array[int] = []; var most := -1; var best: Image
		for f in frames:
			await RenderingServer.frame_post_draw
			if f % 3: continue
			var im := _eye.get_texture().get_image(); var small := im.duplicate() as Image; small.convert(Image.FORMAT_RGB8); small.resize(240, 135, Image.INTERPOLATE_BILINEAR); var d := small.get_data(); var n := 0
			for i in range(0, d.size(), 3): if d[i] > 238 and d[i + 1] > 238 and d[i + 2] > 232: n += 1
			counts.append(n)
			if n > most: most = n; best = im
		best.save_png("%s/%s.png" % [a[0], p[0]]); counts.sort(); print("%s  white pixels of 32400: least %d, middle %d, most %d" % [p[0], counts[0], counts[counts.size() / 2], counts[-1]])
	quit(0)
