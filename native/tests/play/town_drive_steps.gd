extends "res://tests/play/career_steps.gd"
## Drives the test loop of the plan from the driver's seat, with the player's own controls: pedals and wheel, nothing else.
## Says for every stretch how fast the picture was, what the longest frame took, how far the car got off its lane and how hard it was shaken.
##   gd_copy.sh <mirror> -s res://tests/play/town_drive.gd -- <folder> [model=pico] [hour=10.5] [wet] [hints (do what the box says)] [from=<meter>] [probe=<meter>] [mirrors|nomirrors] [to=<meter>]

var car: Car
var route := PackedVector2Array()      ## the middle of the lane, a point every meter
var stretch: Array[String] = []        ## name of the road for each point
var pace := PackedFloat32Array()       ## meters a second there
var book := {}                         ## stretch: numbers

func road(plan: Dictionary, id: String) -> Dictionary:
	for r: Dictionary in plan.roads:
		if r.id == id:
			return r
	return {}

## A road as points in the plane, its bends as arcs.
func line_of(r: Dictionary) -> PackedVector2Array:
	var out_ := PackedVector2Array()
	for i in r.points.size():
		var bend := {}
		for c: Dictionary in r.get("corners", []):
			if int(c.point) == i:
				bend = c
		if bend.is_empty():
			out_.append(Vector2(r.points[i][0], r.points[i][1]))
			continue
		var m := Vector2(bend.center[0], bend.center[1])
		var a := Vector2(bend.arc_from[0], bend.arc_from[1]) - m
		var b := Vector2(bend.arc_to[0], bend.arc_to[1]) - m
		var turn := a.angle_to(b)
		for k in 13:
			out_.append(m + a.rotated(turn * k / 12.0))
	return out_

func part(p: PackedVector2Array, from: Vector2, to: Vector2) -> PackedVector2Array:
	var a := near(p, from)
	var b := near(p, to)
	var out_ := PackedVector2Array([a.at])
	if a.along <= b.along:
		for i in p.size():
			if dist(p, i) > a.along + 0.5 and dist(p, i) < b.along - 0.5:
				out_.append(p[i])
	else:
		for i in range(p.size() - 1, -1, -1):
			if dist(p, i) < a.along - 0.5 and dist(p, i) > b.along + 0.5:
				out_.append(p[i])
	out_.append(b.at)
	return out_

func dist(p: PackedVector2Array, i: int) -> float:
	var l := 0.0
	for k in range(1, i + 1):
		l += p[k].distance_to(p[k - 1])
	return l

func near(p: PackedVector2Array, q: Vector2) -> Dictionary:
	var best := {"d": INF}
	var l := 0.0
	for i in range(1, p.size()):
		var c := Geometry2D.get_closest_point_to_segment(q, p[i - 1], p[i])
		if c.distance_to(q) < best.d:
			best = {"d": c.distance_to(q), "at": c, "along": l + c.distance_to(p[i - 1])}
		l += p[i].distance_to(p[i - 1])
	return best

func plan_route() -> void:
	var plan: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://world/town/plan.json"))
	var raw := PackedVector2Array()
	var who: Array[String] = []
	for leg: Array in [["harbor_road", Vector2(20, 17), Vector2(-90, 17), 11.0], ["slip_lane", Vector2(-90, 17), Vector2(-190, 17), 6.0], ["ropewalk_bends", Vector2(-190, 17), Vector2(-150, -200), 9.0],
			["railside", Vector2(-150, -200), Vector2(170, -200), 16.0], ["customs_hill", Vector2(170, -200), Vector2(170, 17), 11.0], ["harbor_road", Vector2(170, 17), Vector2(20, 17), 13.0]]:
		var r := road(plan, leg[0])
		var p := part(line_of(r), leg[1], leg[2])
		var off: float = float(r.width) * 0.25
		for i in range(1, p.size()):
			var d := (p[i] - p[i - 1]).normalized()
			var side := Vector2(-d.y, d.x) * off # right of the way you go, seen from above with z toward you
			for k in maxi(1, int(p[i].distance_to(p[i - 1]))):
				raw.append(p[i - 1] + d * k + side)
				who.append(leg[0])
				pace.append(leg[3])
	# Round off what the joints left: corners of five meters or so.
	for turn in 5:
		var next := raw.duplicate()
		for i in raw.size():
			var m := Vector2.ZERO
			for k in range(-3, 4):
				m += raw[clampi(i + k, 0, raw.size() - 1)]
			next[i] = m / 7.0
		raw = next
	route = raw
	stretch = who
	# Slow enough for the bend that comes: 3 m/s² to the side, 2.5 m/s² on the brakes.
	for i in route.size():
		var a := route[clampi(i - 4, 0, route.size() - 1)]
		var b := route[i]
		var c := route[clampi(i + 4, 0, route.size() - 1)]
		var bend := absf((b - a).angle_to(c - b)) / maxf(a.distance_to(c) * 0.5, 0.1)
		pace[i] = minf(pace[i], sqrt(3.0 / maxf(bend, 0.001)))
	for i in range(route.size() - 2, -1, -1):
		pace[i] = minf(pace[i], sqrt(pace[i + 1] * pace[i + 1] + 2.0 * 2.5 * route[i].distance_to(route[i + 1])))

var _said := ""
var _says := 0

func press(action: String, k: float) -> void:
	if k > 0.02:
		Input.action_press(action, clampf(k, 0.0, 1.0))
	else:
		Input.action_release(action)

func _go() -> void:
	var a := OS.get_cmdline_user_args()
	out = a[0]
	var model := "pico"
	var hour := 10.5
	var first := 0
	var probe := 0
	var looked := false
	for x: String in a.slice(1):
		if x.begins_with("model="):
			model = x.trim_prefix("model=")
		elif x.begins_with("hour="):
			hour = float(x.trim_prefix("hour="))
		elif x.begins_with("from="):
			first = int(x.trim_prefix("from="))
		elif x.begins_with("probe="):
			probe = int(x.trim_prefix("probe="))
	DirAccess.make_dir_recursive_absolute(out)
	get_node("/root/Saves").set("folder", "user://test_saves")
	if "hints" in a: # the box is for those who let the game do the bolts
		(get_node("/root/Settings").get("values") as Dictionary).gameplay.merge({"wrench": "simple", "hints": true}, true)
	main = (load(MAIN) as PackedScene).instantiate()
	get_tree().root.add_child(main)
	get_tree().current_scene = main
	game = get_node("/root/Game")
	await until(func() -> bool: return main.mode == 1, "the title", 240)
	await sec(4.0)
	await act("title", "workshop", {"empty": true})
	await until(free_hands, "walking in the garage", 60)
	var c: Dictionary = SimCar.create(SimRng.make(5), model, "pictures", 0.2)
	c.signs = {}
	SimGame.buy(game.g, {"car": c, "sellerName": "a test"}, 100)
	SimPlay.take_slot(game.g, c)
	main.shop.place_cars()
	car = main.shop.cars[c.id]
	await sec(1.0)
	plan_route()
	main.set_hour(hour)
	if "wet" in a:
		main.town.set("wet", 1.0)
	main.shop.sit(car)
	var driver: Driver = main.shop.driver
	await until(func() -> bool: return driver.active and not main.shop.busy, "getting in", 20)
	await sec(0.6)
	ok(driver.active and driver.may_drive, "in the seat, allowed to drive")
	var start := Vector3(route[first].x, 0, route[first].y)
	var ahead := Vector3(route[first + 3].x, 0, route[first + 3].y) - start
	var down := main.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(start + Vector3.UP * 60.0, start + Vector3.DOWN * 30.0, 1)) as Dictionary
	if down: # the streets climb
		start.y = down.position.y
	car.global_transform = Transform3D(Basis.looking_at(ahead.normalized()), start + Vector3.UP * 0.1)
	car.reset_physics_interpolation()
	if hour > 18.0 or hour < 7.0:
		car.set_lights(true)
	await sec(0.8)
	driver.turn_key()
	await until(func() -> bool: return car.engine_on, "the engine", 12)
	var i := first
	var view := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(view, true)
	var told := -1
	var last := Time.get_ticks_usec()
	var from := Time.get_ticks_msec()
	var stood := 0.0
	var shots: int = maxi(0, ceili((first - 25) / 95.0))
	var worst_y := 0.0
	var built := _pipes()
	var skip := 0
	var up_v := 0.0
	var end := route.size() - 3
	for x: String in a:
		if x.begins_with("to="):
			end = mini(end, int(x.trim_prefix("to=")))
		elif x == "nomirrors":
			driver.mirrors.shut()
	print("    built before the start:%s" % _built({"canvas": 0, "mesh": 0, "surface": 0, "draw": 0, "special": 0, "video": 0, "nodes": 0}))
	if "why" in a: # is it the time or the place that makes the driver build new draw programs?
		var t0 := Time.get_ticks_msec()
		var was := _pipes()
		while Time.get_ticks_msec() - t0 < 12000:
			await get_tree().process_frame
			if _pipes().surface - was.surface > 5 or _pipes().draw - was.draw > 5:
				print("      standing, after %.1f s:%s" % [(Time.get_ticks_msec() - t0) / 1000.0, _built(was)])
			was = _pipes()
		last = Time.get_ticks_usec()
		from = Time.get_ticks_msec()
	var seen_before := {} # slow: every step looks through the whole town
	while i < end and Time.get_ticks_msec() - from < 420000:
		await get_tree().process_frame
		if absf(float(main.garage.get("time_of_day")) - hour) > 0.01: # the free workshop puts the clock back to eight
			main.set_hour(hour)
		if "why" in a:
			var seen_now := _special()
			for x: String in seen_now:
				if not seen_before.has(x):
					print("      %.1f m in sight: %s   (surface %d, draw %d)" % [car.global_position.x, x, _pipes().surface, _pipes().draw])
			for x: String in seen_before:
				if not seen_now.has(x):
					print("      %.1f m gone: %s" % [car.global_position.x, x])
			seen_before = seen_now
		var now := Time.get_ticks_usec()
		var ms := (now - last) / 1000.0
		last = now
		var here := Vector2(car.global_position.x, car.global_position.z)
		while i < route.size() - 1 and here.distance_to(route[i + 1]) < here.distance_to(route[i]) + 0.05:
			i += 1
		var v: float = maxf(car.speed, 0.0)
		var aim := route[mini(i + int(3.5 + v * 0.75), route.size() - 1)]
		var to := car.global_basis.inverse() * (Vector3(aim.x, car.global_position.y, aim.y) - car.global_position)
		var bend := 2.0 * to.x / maxf(to.length_squared(), 1.0)          # of the circle through the point ahead
		var want := clampf(atan(bend * float(car.info.get("wheelbase", 2.4))) / 0.56, -1.0, 1.0)
		var goal := pace[i]
		var gas := clampf((goal - v) * 0.5 + 0.25, 0.0, 1.0) if v < goal + 0.3 else 0.0
		var brake := clampf((v - goal - 0.8) * 0.4, 0.0, 1.0)
		if "hints" in a: # do as the box at the top left says
			var say: String = main.hud.get("_goal_now").get("text", "")
			if say != _said:
				_said = say
				print("      %4d m, %4.1f m/s: %s | %s" % [i, v, say, main.hud.get("_goal_now").get("how", "")])
				await shot("said_%02d" % _says)
				_says += 1
				last = Time.get_ticks_usec()
			match say:
				"Press the gas all the way.", "Go a little faster.", "Speed up until it is in third gear.":
					if brake == 0.0:
						gas = 1.0
				"Now brake hard.":
					gas = 0.0
					brake = 1.0
					stood = 0.0
				"Let go of the wheel.":
					if absf(want) < 0.12 and here.distance_to(route[i]) < 1.4:
						want = 0.0
		press("steer_right", want)
		press("steer_left", -want)
		press("gas", gas)
		press("brake", brake)
		stood = stood + ms / 1000.0 if v < 0.4 else 0.0
		if stood > 6.0:
			ok(false, "stuck at %s on %s, %.1f m off the lane, gear %d, engine %s" % [car.global_position, stretch[i], here.distance_to(route[i]), car.gear, car.engine_on])
			await shot("stuck")
			break
		if i / 10 != told: # the last line of a run that dies says where it was
			told = i / 10
			print("    %4d %s %.0f,%.0f  gpu %.1f ms, cpu %.1f ms, calls %d, video %d MB, own memory %d MB, nodes %d" % [i, stretch[i], here.x, here.y, RenderingServer.viewport_get_measured_render_time_gpu(view), RenderingServer.viewport_get_measured_render_time_cpu(view), Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0, OS.get_static_memory_usage() / 1048576.0, Performance.get_monitor(Performance.OBJECT_NODE_COUNT)])
		if probe > 0 and i >= probe:
			probe = 0
			await _who_draws(main, 2)
			_what_is_on(car)
			last = Time.get_ticks_usec()
			skip = 5
		if skip > 0: # the frame after a picture was taken says nothing
			skip -= 1
			up_v = car.linear_velocity.y
			continue
		var key: String = stretch[i] + ("" if i < 200 or stretch[i] != "harbor_road" else " back")
		var b: Dictionary = book.get_or_add(key, {"n": 0, "ms": 0.0, "worst": 0.0, "slow": 0, "off": 0.0, "fast": 0.0, "calls": 0, "jolt": 0.0, "tris": 0.0})
		b.n += 1
		b.ms += ms
		b.worst = maxf(b.worst, ms)
		b.slow += 1 if ms > 50.0 else 0
		if ms > 90.0:
			print("      long: %4.0f ms at %d m, %.0f,%.0f%s" % [ms, i, here.x, here.y, _built(built)])
		built = _pipes()
		b.off = maxf(b.off, here.distance_to(route[i]))
		b.fast = maxf(b.fast, v)
		b.calls = maxi(b.calls, int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)))
		b.tris = maxf(b.tris, Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6)
		b.jolt = maxf(b.jolt, absf(car.linear_velocity.y - up_v))
		up_v = car.linear_velocity.y
		var hit := main.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(car.global_position + Vector3.UP * 0.6, car.global_position + Vector3.DOWN * 3.0, 1)) as Dictionary
		if hit:
			worst_y = maxf(worst_y, absf(hit.position.y - car.global_position.y))
		if i > first + 60 and not looked and ("mirrors" in a):
			looked = true
			for look: Array in [["mirror_left", 0.62, -0.16], ["mirror_inside", -0.42, 0.16], ["over_shoulder", 2.3, -0.1]]:
				driver._yaw = look[1]
				driver._pitch = look[2]
				for k in 6:
					await get_tree().process_frame
				await shot(look[0])
			driver._yaw = 0.0
			driver._pitch = -0.08
			skip = 5
			last = Time.get_ticks_usec()
		if i >= 25 + shots * 95:
			await shot("seat_%02d_%s" % [shots, stretch[i]])
			shots += 1
			skip = 5
			last = Time.get_ticks_usec()
	for k: String in book:
		var b: Dictionary = book[k]
		print("  %-20s %5.1f fps  longest %4.0f ms, %2d over 50  | %4d draw calls, %.2f M triangles | off the lane %.1f m, fastest %2.0f km/h, jolt %.2f m/s" % [k, 1000.0 * b.n / maxf(b.ms, 1.0), b.worst, b.slow, b.calls, b.tris, b.off, b.fast * 3.6, b.jolt])
		ok(b.off < 1.9, "%s: stays in its lane" % k)
	ok(i >= end, "all the way round (%d of %d m) in %d s" % [i, route.size(), (Time.get_ticks_msec() - from) / 1000])
	ok(worst_y < 0.45, "always on the road (%.2f m at most)" % worst_y)
	for x: String in ["steer_left", "steer_right", "gas", "brake"]:
		Input.action_release(x)
	print("  seen on the way: %s" % [driver._done.keys()])
	print("drive: %d good, %d bad, video memory %d MB" % [good, bad.size(), Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0])
	get_tree().quit(1 if bad else 0)

## How many draw programs the graphics driver has had to build so far, by reason. Building one while somebody drives is a hitch.
func _pipes() -> Dictionary:
	return {"canvas": Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_CANVAS), "mesh": Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_MESH), "surface": Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_SURFACE),
		"draw": Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_DRAW), "special": Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_SPECIALIZATION), "video": Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0, "nodes": Performance.get_monitor(Performance.OBJECT_NODE_COUNT)}

## Lights with a shadow, light volumes, probes and decals the camera can see: each kind may ask for draw programs of its own.
func _special() -> Dictionary:
	var cam := get_viewport().get_camera_3d()
	var planes := cam.get_frustum()
	var out := {}
	for n: Node in get_tree().root.find_children("*", "VisualInstance3D", true, false):
		if n is GeometryInstance3D or not (n as VisualInstance3D).is_visible_in_tree() or n is DirectionalLight3D:
			continue
		var box: AABB = (n as VisualInstance3D).global_transform * (n as VisualInstance3D).get_aabb()
		var inside := true
		for pl: Plane in planes:
			if pl.is_point_over(box.get_support(-pl.normal)):
				inside = false
				break
		if not inside:
			continue
		var extra := ""
		if n is Light3D:
			var d: float = box.get_center().distance_to(cam.global_position)
			if n.distance_fade_enabled and d > n.distance_fade_begin + n.distance_fade_length:
				continue
			extra = " shadow" if n.shadow_enabled and (not n.distance_fade_enabled or d < n.distance_fade_shadow) else ""
			if n is OmniLight3D and extra:
				extra += " cube" if n.omni_shadow_mode == OmniLight3D.SHADOW_CUBE else " paraboloid"
			if n.light_projector:
				extra += " projector"
			if n.light_size > 0.0:
				extra += " soft"
		out["%s %s%s" % [n.get_class(), n.name, extra]] = true
	return out

func _built(before: Dictionary) -> String:
	var now := _pipes()
	var s := ""
	for k: String in now:
		if absf(now[k] - before[k]) > 0.4:
			s += "  %s %+d" % [k, now[k] - before[k]]
	return s if s else "  nothing built"

## What the picture costs without each branch: the difference is what it draws.
func _who_draws(top: Node, deep: int, pre := "") -> void:
	var all := await _calls()
	for n: Node in top.get_children():
		if not n is Node3D or not n.visible:
			continue
		n.visible = false
		var less := all - await _calls()
		n.visible = true
		await _calls()
		if less > 25:
			print("    probe %s%s: %d of %d calls" % [pre, n.name, less, all])
			if deep > 1:
				await _who_draws(n, deep - 1, pre + "    ")

func _calls() -> int:
	for k in 3:
		await get_tree().process_frame
	return int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))

## Every mesh of the car that may be drawn right now, the most expensive first.
func _what_is_on(n: Node3D) -> void:
	var list: Array = []
	var cam := get_viewport().get_camera_3d()
	for m: Node in n.find_children("*", "GeometryInstance3D", true, false):
		var g := m as GeometryInstance3D
		var d := g.global_position.distance_to(cam.global_position)
		if g.is_visible_in_tree() and g.layers != 0 and (g.visibility_range_end == 0.0 or d < g.visibility_range_end) and d >= g.visibility_range_begin:
			var surfaces: int = g.mesh.get_surface_count() if g is MeshInstance3D and g.mesh else 1
			list.append([surfaces, String(g.name), g.layers, g.cast_shadow])
	list.sort_custom(func(a: Array, b: Array) -> bool: return a[0] > b[0])
	var sum := 0
	for x: Array in list:
		sum += x[0]
	print("    car: %d meshes on, %d surfaces: %s" % [list.size(), sum, list.map(func(x: Array) -> String: return "%s:%d%s%s" % [x[1], x[0], "s" if x[2] == 2 else "", "" if x[3] else "-"])])
