extends "res://tests/play/career_steps.gd"
## Drives the test loop of the plan from the driver's seat, with the player's own controls: pedals and wheel, nothing else.
## Says for every stretch how fast the picture was, what the longest frame took, how far the car got off its lane and how hard it was shaken.
##   gd_copy.sh <mirror> -s res://tests/play/town_drive.gd -- <folder> [model=pico] [hour=10.5] [wet]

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
	for x: String in a.slice(1):
		if x.begins_with("model="):
			model = x.trim_prefix("model=")
		elif x.begins_with("hour="):
			hour = float(x.trim_prefix("hour="))
	DirAccess.make_dir_recursive_absolute(out)
	get_node("/root/Saves").set("folder", "user://test_saves")
	main = (load(MAIN) as PackedScene).instantiate()
	get_tree().root.add_child(main)
	get_tree().current_scene = main
	game = get_node("/root/Game")
	await until(func() -> bool: return main.mode == 1, "the title", 60)
	await sec(4.0)
	await act("title", "workshop")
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
	await sec(0.6)
	var driver: Driver = main.shop.driver
	ok(driver.active and driver.may_drive, "in the seat, allowed to drive")
	var start := Vector3(route[0].x, 0, route[0].y)
	var ahead := Vector3(route[3].x, 0, route[3].y) - start
	car.global_transform = Where.grounded(main.get_world_3d(), Transform3D(Basis.looking_at(ahead.normalized()), start)).translated(Vector3.UP * 0.05)
	car.reset_physics_interpolation()
	if hour > 18.0 or hour < 7.0:
		car.set_lights(true)
	await sec(0.8)
	driver.turn_key()
	await until(func() -> bool: return car.engine_on, "the engine", 12)
	var i := 0
	var last := Time.get_ticks_usec()
	var from := Time.get_ticks_msec()
	var stood := 0.0
	var shots := 0
	var worst_y := 0.0
	var skip := 0
	var up_v := 0.0
	while i < route.size() - 3 and Time.get_ticks_msec() - from < 420000:
		await get_tree().process_frame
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
		press("move_right", want)
		press("move_left", -want)
		var goal := pace[i]
		press("move_forward", clampf((goal - v) * 0.5 + 0.25, 0.0, 1.0) if v < goal + 0.3 else 0.0)
		press("move_back", clampf((v - goal - 0.8) * 0.4, 0.0, 1.0))
		stood = stood + ms / 1000.0 if v < 0.4 else 0.0
		if stood > 6.0:
			ok(false, "stuck at %s on %s, %.1f m off the lane, gear %d, engine %s" % [car.global_position, stretch[i], here.distance_to(route[i]), car.gear, car.engine_on])
			await shot("stuck")
			break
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
		b.off = maxf(b.off, here.distance_to(route[i]))
		b.fast = maxf(b.fast, v)
		b.calls = maxi(b.calls, int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)))
		b.tris = maxf(b.tris, Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6)
		b.jolt = maxf(b.jolt, absf(car.linear_velocity.y - up_v))
		up_v = car.linear_velocity.y
		var hit := main.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(car.global_position + Vector3.UP * 0.6, car.global_position + Vector3.DOWN * 3.0, 1)) as Dictionary
		if hit:
			worst_y = maxf(worst_y, absf(hit.position.y - car.global_position.y))
		if i >= 25 + shots * 95:
			await shot("seat_%02d_%s" % [shots, stretch[i]])
			shots += 1
			skip = 5
			last = Time.get_ticks_usec()
	for k: String in book:
		var b: Dictionary = book[k]
		print("  %-20s %5.1f fps  longest %4.0f ms, %2d over 50  | %4d draw calls, %.2f M triangles | off the lane %.1f m, fastest %2.0f km/h, jolt %.2f m/s" % [k, 1000.0 * b.n / maxf(b.ms, 1.0), b.worst, b.slow, b.calls, b.tris, b.off, b.fast * 3.6, b.jolt])
		ok(b.off < 1.9, "%s: stays in its lane" % k)
	ok(i >= route.size() - 3, "all the way round (%d of %d m) in %d s" % [i, route.size(), (Time.get_ticks_msec() - from) / 1000])
	ok(worst_y < 0.45, "always on the road (%.2f m at most)" % worst_y)
	for x: String in ["move_left", "move_right", "move_forward", "move_back"]:
		Input.action_release(x)
	print("  seen on the way: %s" % [driver._done.keys()])
	print("drive: %d good, %d bad, video memory %d MB" % [good, bad.size(), Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0])
	get_tree().quit(1 if bad else 0)
