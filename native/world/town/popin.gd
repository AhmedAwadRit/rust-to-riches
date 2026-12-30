extends SceneTree
## What is not drawn yet when you drive the test loop. At every stop two pictures: as the game shows it, and with every draw distance taken away.
## The difference is what will pop in.   gd_copy.sh <mirror> -s res://world/town/popin.gd -- <out dir> [hour=10.5] [step=30] [from=0] [to=9999]
var _eye: SubViewport
func _init() -> void: _go.call_deferred()
func _frames(n: int) -> void: for i in n: await process_frame
func _go() -> void:
	var a := OS.get_cmdline_user_args(); var hour := 10.5; var step := 30.0; var from := 0.0; var to := 9999.0
	for s in a.slice(1):
		if s.begins_with("hour="): hour = float(s.substr(5))
		elif s.begins_with("step="): step = float(s.substr(5))
		elif s.begins_with("from="): from = float(s.substr(5))
		elif s.begins_with("to="): to = float(s.substr(3))
	root.unfocusable = true; root.size = Vector2i(480, 270); root.disable_3d = true
	_eye = SubViewport.new(); _eye.size = Vector2i(960, 540); _eye.render_target_update_mode = SubViewport.UPDATE_ALWAYS; root.add_child(_eye)
	for k in ["mesh_lod_threshold", "positional_shadow_atlas_size", "use_occlusion_culling", "anisotropic_filtering_level"]: _eye.set(k, root.get(k))
	_eye.msaa_3d = Viewport.MSAA_2X
	var c := Camera3D.new(); c.near = 0.05; c.far = 5000.0; c.fov = 60.0; _eye.add_child(c); c.make_current(); c.position = Vector3(22, 8.2, -93); await _frames(6)
	var town: Node3D = (load("res://world/town/town.tscn") as PackedScene).instantiate(); root.add_child(town); town.set("time_of_day", hour); await _frames(20)
	var ends: Array = []
	for n: GeometryInstance3D in town.find_children("*", "GeometryInstance3D", true, false):
		if n.visibility_range_end > 0.0: ends.append([n, n.visibility_range_end])
	for i in 3: await physics_frame
	var plan: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://world/town/plan.json")); var way := _way(plan); var long := 0.0; var next := from; var i := 0
	while i < way.size() - 1 and next < to:
		var l := way[i].distance_to(way[i + 1])
		if long + l < next: long += l; i += 1; continue
		var p := way[i].lerp(way[i + 1], (next - long) / l); var q := _at(way, i, next - long + 28.0); c.position = _ground(p) + Vector3.UP * 1.25; c.look_at(_ground(q) + Vector3.UP * 1.3)
		await _frames(14); await RenderingServer.frame_post_draw; _eye.get_texture().get_image().save_png("%s/%04d_a.png" % [a[0], int(next)])
		for e: Array in ends: e[0].visibility_range_end = 0.0
		await _frames(6); await RenderingServer.frame_post_draw; _eye.get_texture().get_image().save_png("%s/%04d_b.png" % [a[0], int(next)])
		for e: Array in ends: e[0].visibility_range_end = e[1]
		print("%d  %.0f, %.0f" % [int(next), p.x, p.y]); next += step
	print("OK"); quit(0)

func _ground(p: Vector2) -> Vector3:
	var h := _eye.get_camera_3d().get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(p.x, 40, p.y), Vector3(p.x, -20, p.y), 1))
	return h.position if h else Vector3(p.x, 0, p.y)

func _at(way: PackedVector2Array, i: int, d: float) -> Vector2:
	while i < way.size() - 1 and d > way[i].distance_to(way[i + 1]): d -= way[i].distance_to(way[i + 1]); i += 1
	return way[i] if i >= way.size() - 1 else way[i].lerp(way[i + 1], d / way[i].distance_to(way[i + 1]))

## The right lane of the loop, clockwise: Harbor Road west, up the Bends, Railside, down Customs Hill, Harbor Road back.
func _way(plan: Dictionary) -> PackedVector2Array:
	var out := PackedVector2Array()
	for leg: Array in [["harbor_road", Vector2(0, 17), Vector2(-190, 17)], ["ropewalk_bends", Vector2(-190, 17), Vector2(-150, -200)], ["railside", Vector2(-150, -200), Vector2(170, -200)], ["customs_hill", Vector2(170, -200), Vector2(170, 17)], ["harbor_road", Vector2(170, 17), Vector2(0, 17)]]:
		var r: Dictionary = plan.roads.filter(func(x: Dictionary) -> bool: return x.id == leg[0])[0]; var p := PackedVector2Array()
		for i in r.points.size():
			var bend: Array = r.get("corners", []).filter(func(x: Dictionary) -> bool: return int(x.point) == i)
			if bend.is_empty(): p.append(Vector2(r.points[i][0], r.points[i][1])); continue
			var m := Vector2(bend[0].center[0], bend[0].center[1]); var u := Vector2(bend[0].arc_from[0], bend[0].arc_from[1]) - m; var turn := u.angle_to(Vector2(bend[0].arc_to[0], bend[0].arc_to[1]) - m)
			for k in 13: p.append(m + u.rotated(turn * k / 12.0))
		var a := _near(p, leg[1]); var b := _near(p, leg[2]); var s := PackedVector2Array([a[1]])
		if a[0] < b[0]: for k in p.size(): if _len(p, k) > a[0] + 0.5 and _len(p, k) < b[0] - 0.5: s.append(p[k])
		if a[0] >= b[0]: for k in range(p.size() - 1, -1, -1): if _len(p, k) < a[0] - 0.5 and _len(p, k) > b[0] + 0.5: s.append(p[k])
		s.append(b[1])
		for k in s.size():
			var d := (s[mini(k + 1, s.size() - 1)] - s[maxi(k - 1, 0)]).normalized(); out.append(s[k] + Vector2(-d.y, d.x) * float(r.width) * 0.25)
	return out

func _len(p: PackedVector2Array, i: int) -> float:
	var l := 0.0
	for k in range(1, i + 1): l += p[k].distance_to(p[k - 1])
	return l

func _near(p: PackedVector2Array, q: Vector2) -> Array:
	var best := [0.0, p[0], INF]; var l := 0.0
	for i in range(1, p.size()):
		var c := Geometry2D.get_closest_point_to_segment(q, p[i - 1], p[i])
		if c.distance_to(q) < best[2]: best = [l + c.distance_to(p[i - 1]), c, c.distance_to(q)]
		l += p[i].distance_to(p[i - 1])
	return best
