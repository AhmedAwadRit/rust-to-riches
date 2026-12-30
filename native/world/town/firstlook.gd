extends "res://world/town/popin.gd"
## What costs a long frame when the eye meets it for the first time? Goes round the test loop with everything hidden that was not seen yet, and shows
## those things one by one, each with the time of its longest frame.   gd_copy.sh <mirror> -s res://world/town/firstlook.gd -- <out dir> [hour=10.5] [step=20] [from=0] [least=12]
var _cam: Camera3D
var _last := 0
var _made := ""

## New pipelines by kind: canvas, mesh (loading), surface, draw (both hold the frame up), specialization (in the background).
func _pipes() -> Array:
	return [Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_CANVAS), Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_MESH), Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_SURFACE), Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_DRAW), Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_SPECIALIZATION)]

func _worst(n: int) -> float:
	var w := 0.0; var a := _pipes()
	for i in n:
		_last = Time.get_ticks_usec(); await process_frame; w = maxf(w, (Time.get_ticks_usec() - _last) / 1000.0)
	var b := _pipes(); _made = "pipelines %d/%d/%d/%d/%d" % [b[0] - a[0], b[1] - a[1], b[2] - a[2], b[3] - a[3], b[4] - a[4]]
	return w

func _go() -> void:
	var a := OS.get_cmdline_user_args(); var hour := 10.5; var step := 20.0; var from := 0.0; var least := 12.0; var all := false; var warm := false
	for s in a.slice(1):
		if s.begins_with("hour="): hour = float(s.substr(5))
		elif s.begins_with("step="): step = float(s.substr(5))
		elif s.begins_with("from="): from = float(s.substr(5))
		elif s.begins_with("least="): least = float(s.substr(6))
		elif s == "warm": warm = true; all = true # after town.warm_up()
		elif s == "all": all = true # do not hide anything: only the long frames, as the game has them
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	_cam = Camera3D.new(); _cam.near = 0.05; _cam.far = 5000.0; _cam.fov = 70.0; root.add_child(_cam); _cam.make_current(); _cam.position = Vector3(0, 1.7, -6)
	var garage: Node3D = (load("res://world/garage/garage.tscn") as PackedScene).instantiate(); root.add_child(garage)
	var town: Node3D = (load("res://world/town/town.tscn") as PackedScene).instantiate(); town.set("own_sky", false); root.add_child(town)
	var rest: Array[GeometryInstance3D] = []
	for m: GeometryInstance3D in town.find_children("*", "GeometryInstance3D", true, false): m.layers = 4; if m.visible: rest.append(m)
	for l: Light3D in garage.find_children("*", "Light3D", true, false): l.shadow_caster_mask = (l.shadow_caster_mask | 4) if l is DirectionalLight3D else (l.shadow_caster_mask & ~4)
	garage.set("show_outside", false); garage.set("time_of_day", hour); town.set("time_of_day", hour)
	var first := await _worst(60); print("everything at once, behind the shutter: %.0f ms, %s" % [first, _made])
	if warm:
		var a0 := _pipes(); var t0 := Time.get_ticks_msec(); await town.warm_up(func(h: float) -> void: garage.set("time_of_day", h); town.set("time_of_day", h)); var b0 := _pipes(); print("warm_up: %d ms, %d pipelines while drawing" % [Time.get_ticks_msec() - t0, b0[3] - a0[3]])
	var start := _pipes()
	if not all: for m in rest: m.visible = false
	await _worst(20); for i in 3: await physics_frame
	var plan: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://world/town/plan.json")); var way := _way(plan); var long := 0.0; var next := from; var i := 0; var sum := {}
	while i < way.size() - 1:
		var l := way[i].distance_to(way[i + 1])
		if long + l < next: long += l; i += 1; continue
		var p := way[i].lerp(way[i + 1], (next - long) / l); var q := _at(way, i, next - long + 12.0); _cam.position = _floor(p) + Vector3.UP * 1.25; _cam.look_at(_floor(q) + Vector3.UP * 1.25)
		var w := await _worst(4)
		if w > least: print("%4d  %4.0f, %4.0f  %5.0f ms  for the place itself, %s" % [int(next), p.x, p.y, w, _made])
		if not all:
			for k in range(rest.size() - 1, -1, -1):
				var m := rest[k]; var b := m.global_transform * m.get_aabb(); var c := b.get_center(); var r := b.size.length() * 0.5; var d := c.distance_to(_cam.position)
				if m.visibility_range_end > 0.0 and d > m.visibility_range_end + 2.0: continue
				var seen := d < r + 40.0
				if not seen:
					seen = true
					for f in _cam.get_frustum(): if f.distance_to(c) > r: seen = false; break
				if not seen: continue
				m.visible = true; w = await _worst(3); rest.remove_at(k)
				var mat := ""; var mesh: Mesh = (m as MeshInstance3D).mesh if m is MeshInstance3D else (m as MultiMeshInstance3D).multimesh.mesh if m is MultiMeshInstance3D else null
				if mesh and mesh.get_surface_count() > 0: var x := mesh.surface_get_material(0); mat = x.resource_name if x else "none"
				var t: Array = sum.get_or_add(mat, [0, 0.0]); t[0] += 1; t[1] = maxf(t[1], w)
				if w > least: print("%4d  %4.0f, %4.0f  %5.0f ms  %s (%s, cast %d, %s) %s" % [int(next), p.x, p.y, w, m.name, mat, m.cast_shadow, m.get_class(), _made])
		next += step
	for k: String in sum: print("   %-14s %4d pieces, longest %.0f ms" % [k, sum[k][0], sum[k][1]])
	var end := _pipes(); print("on the way: %d pipelines while drawing, %d for surfaces" % [end[3] - start[3], end[2] - start[2]])
	print("OK, %d never seen" % rest.size()); quit(0)

func _floor(p: Vector2) -> Vector3:
	var h := _cam.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(p.x, 40, p.y), Vector3(p.x, -20, p.y), 1))
	return h.position if h else Vector3(p.x, 0, p.y)
