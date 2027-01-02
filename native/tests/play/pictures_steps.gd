extends "res://tests/play/career_steps.gd"
## A free workshop with one tired Pico, and pictures of everything worth judging: gd.sh -s res://tests/play/pictures.gd -- <folder> [only these] [model=pico]

var cam := Camera3D.new()
var only: Array = []

func want(id: String) -> bool:
	return only.is_empty() or only.any(func(o: String) -> bool: return id.begins_with(o))

func look(from: Vector3, at: Vector3, fov := 45.0) -> void:
	cam.fov = fov
	cam.global_transform = Transform3D(Basis.looking_at(at - from), from)
	cam.make_current()
	await sec(0.25)

func pic(id: String, from: Vector3, at: Vector3, fov := 45.0) -> void:
	if want(id):
		await look(from, at, fov)
		await shot(id)

func numbers(what: String) -> void:
	var n := 0
	var t := Time.get_ticks_usec()
	while Time.get_ticks_usec() - t < 1500000:
		await get_tree().process_frame
		n += 1
	census()
	var v := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(v, true)
	for i in 6:
		await get_tree().process_frame
	print("%-14s card %.1f ms  processor %.1f ms" % ["", RenderingServer.viewport_get_measured_render_time_gpu(v), RenderingServer.viewport_get_measured_render_time_cpu(v) + RenderingServer.get_frame_setup_time_cpu()])
	print("%-14s fps %.1f  draw calls %d  triangles %d  video memory %d MB (textures %d)" % [what, n / 1.5, Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME),
		int(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0), int(Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1048576.0)])

## What the picture is made of: how many things are drawn from here, by what they belong to.
func census() -> void:
	var v := get_viewport()
	print("  objects %d, shadows %d; draw calls %d, shadows %d; triangles %d, shadows %d" % [
		v.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_OBJECTS_IN_FRAME), v.get_render_info(Viewport.RENDER_INFO_TYPE_SHADOW, Viewport.RENDER_INFO_OBJECTS_IN_FRAME),
		v.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME), v.get_render_info(Viewport.RENDER_INFO_TYPE_SHADOW, Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME),
		v.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME), v.get_render_info(Viewport.RENDER_INFO_TYPE_SHADOW, Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME)])

func _go() -> void:
	var a := OS.get_cmdline_user_args()
	out = a[0]
	var model := "pico"
	for x: String in a.slice(1):
		if x.begins_with("model="):
			model = x.trim_prefix("model=")
		else:
			only.append(x)
	DirAccess.make_dir_recursive_absolute(out)
	get_node("/root/Saves").set("folder", "user://test_saves")
	main = (load(MAIN) as PackedScene).instantiate()
	get_tree().root.add_child(main)
	get_tree().current_scene = main
	game = get_node("/root/Game")
	await until(func() -> bool: return main.mode == 1, "the title", 240)
	await sec(5.0)
	if want("title"):
		await sec(9.0) # the bolt turns first, then the garage comes up
		await shot("title")
		await numbers("title")
	await act("title", "workshop", {"empty": true})
	await until(free_hands, "walking in the garage", 60)
	add_child(cam)
	cam.near = 0.03
	var c: Dictionary = SimCar.create(SimRng.make(5), model, "pictures", 0.55)
	for f: String in ["rockerGasket", "plugs", "bald", "battery"]:
		if SimFaults.FAULTS.has(f) and not c.signs.has(f):
			c.signs[f] = SimFaults.FAULTS[f].signs.keys()
	SimGame.buy(game.g, {"car": c, "sellerName": "a test"}, 100)
	SimPlay.take_slot(game.g, c)
	main.shop.place_cars()
	var car: Car = main.shop.cars[c.id]
	await sec(0.6)
	await numbers("one car")
	var o: Vector3 = car.global_position
	var f: Vector3 = -car.global_basis.z
	var r: Vector3 = -car.global_basis.x # towards the middle of the garage, the wall is on the other side
	var w := func(side: float, up: float, front: float) -> Vector3: return o + r * side + Vector3.UP * up + f * front
	await pic("car_front", w.call(1.9, 1.45, 3.0), w.call(0.0, 0.6, 0.3), 55)
	await pic("car_rear", w.call(1.9, 1.45, -3.0), w.call(0.0, 0.6, -0.3), 55)
	await pic("car_side", w.call(3.1, 1.1, 0.2), w.call(0.0, 0.65, 0.1), 50)
	await pic("car_rust", w.call(1.7, 0.75, -1.9), w.call(0.75, 0.5, -1.1), 38)
	await pic("car_wheel", w.call(1.65, 0.5, 1.55), w.call(0.7, 0.3, 1.15), 36)
	await pic("car_inside", w.call(-1.35, 1.25, 0.1), w.call(0.2, 0.7, 0.3), 60)
	car.set_open("door_r", true, true) # the one on the wall's side, where this camera stands
	await pic("car_door", w.call(-1.7, 1.3, -0.5), w.call(0.1, 0.6, 0.35), 55)
	car.set_open("door_r", false, true)
	car.set_open("hood", true, true)
	for id: String in ["hatch", "trunk", "engine"]:
		car.set_open(id, true, true)
	car.add_engine()
	await sec(0.5)
	await pic("open_all", w.call(2.0, 1.7, 3.0), w.call(0.0, 0.7, 0.2), 58)
	await pic("open_hatch", w.call(-1.2, 1.5, -2.9), w.call(0.0, 0.6, -0.9), 50)
	await numbers("hood open")
	await pic("bay", w.call(0.15, 1.42, 2.15), w.call(0.0, 0.62, 1.2), 46)
	await pic("bay_close", w.call(-0.35, 1.15, 1.75), w.call(0.0, 0.72, 1.2), 42)
	for id: String in ["hatch", "trunk", "engine"]:
		car.set_open(id, false, true)
	if want("work"):
		main.player.place(Transform3D(Basis.IDENTITY, w.call(0.3, 0.05, 2.7)))
		main.player.face(w.call(0.0, 0.7, 1.2))
		main.player.cam.make_current()
		main.shop.work_on(car)
		await sec(1.4)
		await shot("work_start")
		await numbers("at work")
		var work: Node = main.shop.repair.work
		var asm: Assembly = car.asm
		work.focus_part("valve_cover")
		await sec(0.8)
		await shot("work_valve_cover")
		for p: String in ["air_box_lid", "air_filter", "air_box"]:
			await _off(work, asm, p)
		await sec(0.6)
		await shot("work_air_box_off")
		var bolts: Array = asm.ps("valve_cover").fasteners.keys()
		if bolts:
			work.focus_part("valve_cover")
			await sec(0.7)
			work.aim("fastener", bolts[0])
			work.press()
			for i in 26:
				work.drag(Vector2(9, 3), Vector2(660 + i * 6, 360 + i * 3))
				await get_tree().process_frame
			await shot("work_bolt")
			work.release()
		for p: String in ["vacuum_hose", "ignition_leads", "valve_cover"]:
			await _off(work, asm, p)
		await sec(0.8)
		await shot("work_valve_cover_off")
		work.leave()
		await until(free_hands, "putting the tools down")
	await pic("bench", Vector3(car.global_position.x + 0.8, 1.75, -6.6), Vector3(car.global_position.x - 0.6, 0.95, -9.4), 55)
	if want("hands"):
		car.set_open("hood", false, true)
		main.player.place(Transform3D(Basis.IDENTITY, w.call(-1.35, 0.05, -0.2)))
		main.player.face(w.call(0.0, 0.75, 0.3))
		main.player.cam.make_current()
		await sec(0.5)
		await shot("hands_idle")
		main.player.hands.walking = 1.0
		main.player.hands.hands.play("walk")
		await sec(0.3)
		await shot("hands_walk")
		main.player.hands.act("door")
		await sec(0.3)
		await shot("hands_door")
		await sec(0.6)
		main.shop.sit(car)
		while not main.shop.driver.active or main.shop.busy:
			await get_tree().process_frame
		await sec(0.8)
		await shot("hands_wheel")
		var mine: MyHands = main.player.hands
		print("  wheel %s, hands %s seen %s, eye %s, palms %s %s, pose %s %s, wheel at %s" % [car.find("part_steering_wheel"), mine.get_path(), mine.is_visible_in_tree(), main.shop.driver.camera.global_position, mine.hands.palm("r"), mine.hands.palm("l"), mine._pose, mine.hands.now, car.find("part_steering_wheel").global_position if car.find("part_steering_wheel") else null])
		main.shop.driver._pitch = -0.55
		main.shop.driver._yaw = -0.35
		await sec(0.5)
		await shot("hands_down")
		main.shop.driver._pitch = -0.12
		main.shop.driver._yaw = 0.0
		Input.action_press("move_left")
		await sec(1.2)
		await shot("hands_turn")
		Input.action_release("move_left")
		main.shop.driver.leave()
		await until(free_hands, "getting out")
	if want("paint"):
		car.set_open("hood", false, true)
		main.player.place(Transform3D(Basis.IDENTITY, w.call(1.75, 0.05, -0.8)))
		main.player.face(w.call(0.75, 0.6, -1.0))
		main.player.cam.make_current()
		main.shop.bodywork.tool = "grind"
		await sec(0.4)
		var ev := InputEventAction.new()
		ev.action = "use"
		ev.pressed = true
		Input.parse_input_event(ev)
		Input.action_press("use")
		for i in 90:
			main.player.face(w.call(0.75, 0.55 + 0.2 * sin(i * 0.17), -1.5 + i * 0.012))
			await get_tree().process_frame
		await shot("paint_grind")
		main.shop.bodywork.tool = "prime"
		for i in 90:
			main.player.face(w.call(0.75, 0.55 + 0.2 * sin(i * 0.17), -1.5 + i * 0.008))
			await get_tree().process_frame
		await shot("paint_prime")
		main.shop.bodywork.color = Color("#b3322a")
		main.shop.bodywork.tool = "spray"
		for i in 120:
			main.player.face(w.call(0.75, 0.55 + 0.2 * sin(i * 0.17), -1.5 + i * 0.006))
			await get_tree().process_frame
		await shot("paint_spray")
		Input.action_release("use")
		main.shop.bodywork.tool = ""
		await pic("paint_after", w.call(2.3, 1.1, -2.2), w.call(0.6, 0.55, -0.7), 42)
	if want("night"):
		main.shop.set("process_mode", Node.PROCESS_MODE_DISABLED)
		main.set_hour(20.5)
		car.set_lights(true)
		await sec(0.6)
		await pic("night_garage", Vector3(6.6, 1.7, -1.0), Vector3(-3, 1.1, -5.5), 60)
		await pic("night_car", w.call(2.6, 1.3, 3.8), w.call(0.0, 0.6, 0.3), 42)
	if want("outside"):
		main.set_hour(16.0)
		await pic("outside_front", Vector3(9, 1.7, 17), Vector3(0, 2.2, 0), 55)
		await pic("outside_wide", Vector3(-26, 6, 34), Vector3(2, 2, -4), 50)
	if want("far"):
		main.set_hour(11.0)
		await pic("far_near", w.call(1.5, 1.6, 12.0), w.call(0.0, 0.7, 0.0), 14)
		await numbers("far_near")
		await pic("far_far", w.call(1.9, 1.7, 16.5), w.call(0.0, 0.7, 0.0), 10)
		await numbers("far_far")
	if want("family") and main.town and not only.is_empty(): # every model that has a body of its own, side by side at the curb of Harbor Road
		main.set_hour(10.5)
		var row: Array[Car] = []
		var k := 0
		for id: String in SimModels.MODELS:
			if not ResourceLoader.exists(Car.MODELS % id):
				continue
			var one := Car.make(SimCar.create(SimRng.make(40 + k), id, "show", [0.25, 0.8, 0.5][k % 3]), {"small_maps": true})
			main.add_child(one)
			one.global_transform = Where.grounded(main.get_world_3d(), Transform3D(Basis(Vector3.UP, deg_to_rad(205.0)), Vector3(-22.0 - k * 3.4, 0, 13.4)))
			one.park(true)
			row.append(one)
			k += 1
			await sec(0.4)
		await sec(1.0)
		var mid := row[row.size() / 2].global_position
		var top := mid.y
		for v: Array in [["family_front", Vector3(3.0, 1.75, 11.5), Vector3(0.0, 0.7, 0.0), 78.0], ["family_left", Vector3(13.5, 1.6, 6.8), Vector3(4.0, 0.7, 0.0), 55.0], ["family_right", Vector3(-14.5, 1.6, 6.8), Vector3(-5.0, 0.7, 0.0), 55.0], ["family_above", Vector3(1.0, 9.0, 13.0), Vector3(0.0, 0.0, 0.0), 62.0], ["family_back", Vector3(2.0, 2.2, -10.0), Vector3(0.0, 0.7, 0.0), 78.0]]:
			await pic(v[0], mid + v[1], mid + v[2], v[3])
			await numbers(v[0])
		for old in row:
			old.queue_free()
	if want("town") and main.town:
		main.set_hour(10.5)
		for v: Array in [["town_yard", Vector3(4, 1.7, 8), Vector3(-40, 2, 17)], ["town_east", Vector3(0, 1.7, 12), Vector3(60, 2, 14)], ["town_row", Vector3(20, 1.7, -99), Vector3(60, 2, -101)], ["town_rico", Vector3(-6, 1.7, 14), Vector3(14, 1.5, 34)], ["town_high", Vector3(-60, 45, 70), Vector3(20, 0, -40)]]:
			# On the ground there, wherever the ground is: the streets climb.
			var q := PhysicsRayQueryParameters3D.create(v[1] + Vector3.UP * 60.0, v[1] + Vector3.DOWN * 30.0, 1)
			var hit: Dictionary = main.get_world_3d().direct_space_state.intersect_ray(q)
			var up: float = maxf(0.0, hit.position.y + 1.7 - v[1].y) if hit and v[0] != "town_high" else 0.0
			await pic(v[0], v[1] + Vector3.UP * up, v[2] + Vector3.UP * up, 62)
			await numbers(v[0])
		main.set_hour(18.6)
		await pic("town_dusk", Vector3(-6, 1.7, 20), Vector3(40, 2, 10), 62)
	print("flow done")
	get_tree().quit()

## Takes a part off by the rules, with everything that shows it.
func _off(work: Node, asm: Assembly, part: String) -> void:
	if not asm.parts.has(part) or not asm.is_on(part):
		return
	for fid: String in asm.ps(part).fasteners:
		for i in 60:
			var s: Dictionary = asm.fs(fid)
			if s.state in ["snapped", "missing"] or float(s.turn) <= 0.001:
				break
			var fit: Dictionary = work.best_tool(fid)
			var r: Dictionary = work.view.turn(fid, fit.get("tool", "ratchet"), -240.0, {"socket": fit.get("socket", 0.0), "size": fit.get("socket", 0.0)})
			if not r.get("ok", true):
				break
	var r: Dictionary = work.view.take_off(part)
	if not r.get("ok", false):
		print("  could not take off %s: %s" % [part, r.get("why", "")])
	else:
		await sec(0.5)
		work.view.put_down()
	await sec(0.4)
