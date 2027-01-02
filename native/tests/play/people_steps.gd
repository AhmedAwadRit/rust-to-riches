extends "res://tests/play/career_steps.gd"
## People in the running game: is every sidewalk free to walk on, who is about at which hour, does somebody jump out of a car's way, and how
## does a buyer go round a car. gd_copy.sh <mirror> -s res://tests/play/people.gd -- <folder>

var cam := Camera3D.new()

func look(from: Vector3, at: Vector3, fov := 60.0) -> void:
	cam.fov = fov
	cam.global_transform = Transform3D(Basis.looking_at(at - from), from)
	cam.make_current()

## Things in the way of somebody walking there, once per thing.
func blocked(points: PackedVector3Array) -> Dictionary:
	var out := {}
	var space: PhysicsDirectSpaceState3D = main.get_world_3d().direct_space_state
	var ball := SphereShape3D.new()
	ball.radius = 0.22
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = ball
	q.collision_mask = 1
	for i in range(1, points.size()):
		var a := points[i - 1]
		var b := points[i]
		var n := int(a.distance_to(b) / 0.4)
		for k in n:
			var p := a.lerp(b, float(k) / n)
			var ray := PhysicsRayQueryParameters3D.create(p + Vector3.UP * 0.8, p + Vector3.DOWN * 1.2, 1)
			var hit := space.intersect_ray(ray)
			if hit.is_empty():
				out["no ground"] = out.get("no ground", 0) + 1
				continue
			q.transform.origin = Vector3(p.x, hit.position.y + 1.0, p.z)
			for h: Dictionary in space.intersect_shape(q, 4):
				var id: String = String((h.collider as Node).get_path()).get_slice("/town/", 1) + " near %d,%d" % [roundi(p.x / 6.0) * 6, roundi(p.z / 6.0) * 6]
				out[id] = out.get(id, 0) + 1
	return out

## The same line, led around whatever stands there: the cheapest way through a grid of places one meter apart and 0.1 m aside.
func led_around(points: PackedVector3Array) -> PackedVector3Array:
	var space: PhysicsDirectSpaceState3D = main.get_world_3d().direct_space_state
	var ball := SphereShape3D.new()
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = ball
	q.collision_mask = 1
	var at: Array[Vector3] = []
	var aside: Array[Vector3] = []
	for i in range(1, points.size()):
		var d := points[i] - points[i - 1]
		var n := maxi(1, roundi(d.length()))
		for k in n + (1 if i == points.size() - 1 else 0):
			at.append(points[i - 1] + d * (float(k) / n))
			aside.append(d.normalized().cross(Vector3.UP).normalized())
	const N := 13
	var cost: Array[PackedFloat32Array] = []
	var from: Array[PackedInt32Array] = []
	for i in at.size():
		var row := PackedFloat32Array()
		var back := PackedInt32Array()
		for o in N:
			var off := (o - 6) * 0.1
			var p := at[i] + aside[i] * off
			var c := absf(off) * 0.4
			var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3.UP * 0.9, p + Vector3.DOWN * 1.4, 1))
			if hit.is_empty():
				c += 60.0
			else:
				for up: float in [0.65, 1.2]:
					q.transform.origin = Vector3(p.x, hit.position.y + up, p.z)
					ball.radius = 0.3
					if not space.intersect_shape(q, 1).is_empty():
						c += 200.0
						continue
					ball.radius = 0.52
					if not space.intersect_shape(q, 1).is_empty():
						c += 4.0
			var best := 0.0
			var b := o
			if i > 0:
				best = INF
				for k in range(maxi(0, o - 3), mini(N, o + 4)):
					var s: float = cost[i - 1][k] + (o - k) * (o - k) * 0.25
					if s < best:
						best = s
						b = k
			row.append(best + c)
			back.append(b)
		cost.append(row)
		from.append(back)
	var o := 0
	for k in N:
		if cost[-1][k] < cost[-1][o]:
			o = k
	var line := PackedVector3Array()
	line.resize(at.size())
	for i in range(at.size() - 1, -1, -1):
		line[i] = at[i] + aside[i] * ((o - 6) * 0.1)
		o = from[i][o]
	# Only the points where it turns.
	var thin := PackedVector3Array([line[0]])
	for i in range(1, line.size() - 1):
		if (line[i] - thin[-1]).normalized().dot((line[i + 1] - line[i]).normalized()) < 0.9998 or thin[-1].distance_to(line[i]) > 40.0:
			thin.append(line[i])
	thin.append(line[-1])
	return thin

func bake(life: Node) -> void:
	var all: Array = []
	var plain: Array = life.lines(JSON.parse_string(FileAccess.get_file_as_string("res://world/town/plan.json")))
	for i in plain.size():
		var line := led_around(plain[i][0])
		var n := 0
		for v: int in blocked(line).values():
			n += v
		print("  sidewalk %d: %d points, %d places still blocked %s" % [i, line.size(), n, blocked(line) if n else ""])
		all.append({"liked": plain[i][1], "line": Array(line).map(func(p: Vector3) -> Array: return [snappedf(p.x, 0.01), snappedf(p.y, 0.01), snappedf(p.z, 0.01)])})
	var f := FileAccess.open(out.path_join("walks.json"), FileAccess.WRITE)
	f.store_string(JSON.stringify(all))
	f.close()

## One pixel that is not a number becomes a white ball of light. Everybody at 22 to 70 m, forty frames, once with the shader as it is and once
## without its guard, so the test shows that it would notice.
func white_balls(life: Node) -> void:
	main.set_hour(19.2)
	look(Vector3(6, 1.7, 9), Vector3(40, 1.2, 14))
	await sec(9.0)
	life.process_mode = Node.PROCESS_MODE_DISABLED
	life.crowd.process_mode = Node.PROCESS_MODE_ALWAYS
	var shader: Shader = load("res://people/person_far.gdshader")
	var good_code := shader.code
	for turn in 2:
		shader.code = good_code if turn == 0 else good_code.replace("max(COLOR.rgb, vec3(0.0))", "COLOR.rgb")
		for i in life.crowd.walkers.size():
			life.crowd.send(life.crowd.walkers[i], PackedVector3Array([Vector3(26, 0.1, 11.6), Vector3(76, 0.1, 11.6)]), float(i) / life.crowd.walkers.size(), i % 2 == 0)
		await sec(0.6)
		var hit := 0
		for f in 40:
			for k in 3:
				await get_tree().process_frame
			await RenderingServer.frame_post_draw
			var im := get_tree().root.get_texture().get_image()
			im.resize(320, 180, Image.INTERPOLATE_BILINEAR)
			var white := 0
			for y in range(60, 150):
				for x in 320:
					var c := im.get_pixel(x, y)
					if minf(c.r, minf(c.g, c.b)) > 0.9:
						white += 1
			if white > 30:
				hit += 1
				if hit == 1:
					await shot("white_ball_%d" % turn)
		print("  %s: a white ball in %d of 40 frames" % ["shader as it is" if turn == 0 else "without its guard", hit])
		if turn == 0:
			ok(hit == 0, "nobody on the street turns into a ball of light")
	shader.code = good_code
	life.process_mode = Node.PROCESS_MODE_PAUSABLE
	life.crowd.process_mode = Node.PROCESS_MODE_INHERIT

## A buyer goes round the car: engine, wheel, exhaust, cabin. Every stop is a picture.
func buyer_round(car: Car) -> void:
	var people: Node = main.shop.people
	people._car = car
	var who := StandIn.somebody("Dana Okafor", {})
	main.add_child(who)
	who.global_position = people._ground(car.to_global(Vector3(-car.size.x * 0.5 - 1.2, 0, 1.0)))
	main.player.place(Transform3D(Basis.IDENTITY, people._ground(car.to_global(Vector3(-3.0, 0, -3.5)))))
	main.player.face(car.global_position)
	await sec(0.4)
	people.walk_round(who, [{"at": "engine", "text": "", "hit": false}, {"at": "wheel_fl", "text": "", "hit": true}, {"at": "exhaust", "text": "", "hit": false}, {"at": "cabin", "text": "", "hit": false}, {"at": "body", "text": "", "hit": true}])
	var inside := 0
	var last := ""
	for i in 1200:
		await sec(0.05)
		var p: Vector3 = car.to_local(who.global_position)
		if absf(p.x) < car.size.x * 0.5 + 0.1 and absf(p.z) < car.size.z * 0.5 + 0.1:
			inside += 1
		var now: String = who.get("body").pose_now
		if now != last:
			last = now
			await sec(0.75)
			print("  %5.1f s  %s at %.2f, %.2f" % [i * 0.05, now, p.x, p.z])
			if now != "neutral":
				await shot("buyer_%s_%02d_%s" % [car.car.model, i, now])
		if main.player.cam.current:
			break
	ok(inside == 0, "the buyer never walks through the %s (%d samples inside)" % [car.car.model, inside])
	ok(main.player.cam.current, "the round of the %s ends and the eyes are yours again" % car.car.model)
	if is_instance_valid(who):
		who.queue_free()

## `buyers=cuneo,hauler`: only that, once for each of these models.
func buyers(models: PackedStringArray) -> void:
	main.set_hour(10.5)
	for id in models:
		var c: Dictionary = SimCar.create(SimRng.make(5), id, "pictures", 0.55)
		SimGame.buy(game.g, {"car": c, "sellerName": "a test"}, 100)
		SimPlay.take_slot(game.g, c)
		main.shop.place_cars()
		var car: Car = main.shop.cars[c.id]
		await sec(0.6)
		car.global_transform = main.shop.row_place(0)
		car.reset_physics_interpolation()
		await buyer_round(car)
		game.g.cars.erase(c)
		main.shop.place_cars()
		await sec(0.3)

## `rico`: only that. Five different cars on the lot across the road: none touches another, the ground or a person, and what they cost to draw.
func rico_lot() -> void:
	main.set_hour(11.0)
	var r: SimRng = SimRng.make(9)
	for id: String in ["hauler", "cuneo", "kanzler", "nonna", "brute"]:
		SimRival.take_in(game.g, r, SimCar.create(SimRng.make(id.length() + 3), id, "rico_" + id, 0.5), 900, false)
	main.shop.rico.refresh()
	await sec(2.0)
	var cars: Array = main.shop.rico.cars.values()
	ok(cars.size() == 5, "five cars stand on the lot, got %d" % cars.size())
	for c: Car in cars:
		var low := 9.0
		for id: String in ["fl", "fr", "rl", "rr"]:
			low = minf(low, (c.global_transform * (c.spots["wheel_" + id] as Vector3)).y)
		var gap := 99.0
		for d: Car in cars:
			if d != c:
				gap = minf(gap, absf(c.to_local(d.global_position).x) - (c.size.x + d.size.x) * 0.5)
		ok(gap > 1.2, "%s: %.1f m to the next one, wheels at %.2f m" % [c.title(), gap, low])
	for v: Array in [["rico_street", Vector3(-9.0, 1.7, 16.0), Vector3(-9.0, 0.6, 28.0), 75.0], ["rico_walk", Vector3(5.5, 1.7, 22.5), Vector3(-12.0, 0.5, 27.5), 60.0], ["rico_close", Vector3(-6.5, 1.6, 22.2), Vector3(-9.0, 0.6, 27.5), 60.0]]:
		look(v[1], v[2], v[3])
		await sec(1.5)
		print("%s: %d draw calls" % [v[0], RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)])
		await shot(v[0])

## However few frames there are, both feet keep up with the body. Walks somebody 6 m at 1.4 m a second, moved on every 0.02 to 0.4 s.
func slow_frames(life: Node) -> void:
	life.crowd.process_mode = Node.PROCESS_MODE_DISABLED
	var body: Node3D = life.crowd.walkers[0].body
	for dt: float in [0.0167, 0.067, 0.15, 0.4]:
		var behind := 0.0
		var low := 0.0
		body.call("live", 0.02, Transform3D(Basis.IDENTITY, Vector3(50, 0, 0)))
		for i in int(6.0 / 1.4 / dt):
			var at := Transform3D(Basis.IDENTITY, Vector3(50, 0, 1.4 * dt * (i + 1)))
			body.call("live", dt, at)
			if i * dt > 1.5:
				for f: Variant in body.get("_feet"):
					behind = maxf(behind, absf(f.at.origin.z - at.origin.z))
				low = maxf(low, absf(body.get("_drop")))
		ok(behind < 0.75 and low < 0.18, # every walker is a different one, the tallest sink 0.17
			 "moved on every %.3f s: feet %.2f m from the body at most, hips %.2f m low" % [dt, behind, low])
	life.crowd.process_mode = Node.PROCESS_MODE_INHERIT

func _go() -> void:
	out = OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute(out)
	get_node("/root/Saves").set("folder", "user://test_saves")
	main = (load(MAIN) as PackedScene).instantiate()
	get_tree().root.add_child(main)
	get_tree().current_scene = main
	game = get_node("/root/Game")
	await until(func() -> bool: return main.mode == 1, "the title", 240)
	await sec(4.0)
	await act("title", "workshop", {"empty": true})
	await until(free_hands, "walking in the garage", 60)
	add_child(cam)
	cam.near = 0.05
	for x in OS.get_cmdline_user_args():
		if x.begins_with("buyers="):
			await buyers(x.trim_prefix("buyers=").split(","))
			print("people: %d good, %d bad" % [good, bad.size()])
			get_tree().quit(1 if bad else 0)
			return
	if "rico" in OS.get_cmdline_user_args():
		await rico_lot()
		print("people: %d good, %d bad" % [good, bad.size()])
		get_tree().quit(1 if bad else 0)
		return
	var life: Node = main.life
	if "bake" in OS.get_cmdline_user_args():
		bake(life)
		get_tree().quit()
		return
	var stuck := 0
	for p: Array in life.paths:
		for v: int in blocked(p[0]).values():
			stuck += v
	ok(stuck < 5, "nothing stands on the walking lines (%d places)" % stuck)
	slow_frames(life)
	if "feet" in OS.get_cmdline_user_args():
		print("people: %d good, %d bad" % [good, bad.size()])
		get_tree().quit(1 if bad else 0)
		return
	await white_balls(life)
	main.set_hour(10.5)
	look(Vector3(-3.5, 1.75, 21.0), Vector3(-0.6, 2.6, 0.0), 50.0)
	await sec(0.6)
	await shot("garage_front")
	look(Vector3(24.0, 1.75, 13.0), Vector3(0.0, 2.6, -6.0), 50.0)
	await sec(0.6)
	await shot("garage_side")
	for v: Array in [["harbor", 10.5, Vector3(4, 1.7, 9), Vector3(-30, 1.2, 14)], ["market", 12.5, Vector3(-57.5, 3.2, -30), Vector3(-60, 3.2, -70)], ["evening", 19.2, Vector3(6, 1.7, 9), Vector3(40, 1.2, 14)]]:
		main.set_hour(v[1])
		look(v[2], v[3])
		await sec(14.0)
		var near := 0
		for w: Variant in life.crowd.walkers:
			if w.body.visible:
				near += 1
		print("%s at %.1f: %d walkers, %d of them drawn; fps %.0f" % [v[0], v[1], life.crowd.walkers.size(), near, Engine.get_frames_per_second()])
		await shot("people_" + v[0])
	main.set_hour(10.5)
	# A car comes along the sidewalk.
	var c: Dictionary = SimCar.create(SimRng.make(5), "pico", "pictures", 0.55)
	SimGame.buy(game.g, {"car": c, "sellerName": "a test"}, 100)
	SimPlay.take_slot(game.g, c)
	main.shop.place_cars()
	var car: Car = main.shop.cars[c.id]
	await sec(0.6)
	car.global_transform = main.shop.row_place(0)
	car.reset_physics_interpolation()
	var ghost := Runaway.new()
	main.add_child(ghost)
	await sec(1.0)
	var w: Variant = life.crowd.walkers[0]
	life.crowd.send(w, PackedVector3Array([Vector3(-20, 0.1, 11.8), Vector3(20, 0.1, 11.8)]), 0.6, false)
	life.process_mode = Node.PROCESS_MODE_PAUSABLE
	life._next = 99.0
	ghost.global_position = Vector3(w.body.global_position.x - 14.0, 0, w.body.global_position.z + 0.3)
	ghost.linear_velocity = Vector3(9, 0, 0)
	life.crowd.car = ghost
	look(w.body.global_position + Vector3(3.0, 1.7, -6.0), w.body.global_position + Vector3.UP)
	var least := INF
	for i in 160:
		await get_tree().process_frame
		ghost.global_position += ghost.linear_velocity * get_process_delta_time()
		var d: Vector3 = w.body.global_position - ghost.global_position
		if absf(d.x) < 2.0:
			least = minf(least, absf(d.z))
			if i % 6 == 0:
				await shot("jump_%d" % i)
	ok(least > 1.0, "the walker gets out of the car's way (%.2f m beside its middle line)" % least)
	life.crowd.car = null
	await buyer_round(car)
	print("people: %d good, %d bad" % [good, bad.size()])
	get_tree().quit(1 if bad else 0)

class Runaway extends Node3D:
	var linear_velocity := Vector3.ZERO
