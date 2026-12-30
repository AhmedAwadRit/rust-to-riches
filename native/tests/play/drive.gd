extends SceneTree
## Drives the car model on a flat plane and measures it: gd.sh --headless -s res://tests/play/drive.gd

var fails := 0
var passes := 0
const Car := preload("res://play/car_body.gd")

func _init() -> void:
	_go.call_deferred()

func check(ok: bool, what: String) -> void:
	passes += int(ok)
	fails += int(not ok)
	print("ok   " if ok else "FAIL ", what)

func make(signs: Array, seed_value := 2, body := {}) -> RigidBody3D:
	var c := Car.new()
	var s := CollisionShape3D.new()
	var b := BoxShape3D.new()
	b.size = Vector3(1.5, 0.9, 3.5)
	s.shape = b
	s.position.y = 0.85
	c.add_child(s)
	root.add_child(c)
	c.setup(body)
	c.set_condition(signs, seed_value)
	c.global_position = Vector3(0, 0.1, 0)
	c.start_engine()
	for i in 90:
		await physics_frame
	return c

func run(c: RigidBody3D, seconds: float, gas := 0.0, brakes := 0.0, wheel := 0.0) -> void:
	c.throttle = gas
	c.brake = brakes
	c.steer = wheel
	for i in int(seconds * 60):
		await physics_frame

func to_speed(c: RigidBody3D, v: float) -> float:
	var t := 0.0
	c.throttle = 1.0
	c.shift_to(1)
	while c.speed < v and t < 60.0:
		await physics_frame
		t += 1.0 / 60.0
	return t

func heading(c: RigidBody3D) -> float:
	return rad_to_deg(atan2(c.global_basis.z.x, c.global_basis.z.z))

func _go() -> void:
	var f := StaticBody3D.new()
	var s := CollisionShape3D.new()
	var ground := BoxShape3D.new() # an endless plane ends after a kilometer
	ground.size = Vector3(3000, 1, 12000)
	s.shape = ground
	s.position.y = -0.5
	f.add_child(s)
	root.add_child(f)

	var c := await make([])
	check(absf(c.global_position.y) < 0.03 and c.linear_velocity.length() < 0.05, "stands still at its own height, %.3f m" % c.global_position.y)
	var t := await to_speed(c, 27.8)
	check(t > 13.0 and t < 22.0, "0 to 100 km/h in %.1f s" % t)
	await run(c, 30.0, 1.0)
	check(c.speed * 3.6 > 128 and c.speed * 3.6 < 160, "top speed %.0f km/h in gear %d at %.0f rpm" % [c.speed * 3.6, c.gear, c.rpm])
	check(absf(heading(c)) < 1.0, "tracks straight, %.2f degrees off" % heading(c))
	while c.speed > 27.8:
		await run(c, 0.1, 0.0, 0.3)
	var from := c.global_position
	while c.speed > 0.2:
		await run(c, 1.0 / 60.0, 0.0, 1.0)
	var d := from.distance_to(c.global_position)
	check(d > 38 and d < 56, "stops from 100 km/h in %.0f m" % d)
	await run(c, 2.0, 0.0, 1.0)
	check(c.linear_velocity.length() < 0.05, "and stays put")
	c.free()

	for m: String in DriveNumbers.OF:
		var want: Dictionary = DriveNumbers.OF[m]
		var body := {}
		if FileAccess.file_exists("res://vehicles/data/%s.json" % m):
			var own: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://vehicles/data/%s.json" % m))
			body = {"mass": own.drive.mass, "radius": own.drive.radius, "com": Vector3(own.drive.com[0], own.drive.com[1], own.drive.com[2]), "wheels": {}}
			for id: String in own.wheels:
				body.wheels[id] = Vector3(own.wheels[id].at[0], own.wheels[id].at[1], own.wheels[id].at[2])
		if body.is_empty():
			var y: float = want.radius
			body = {"radius": y, "wheels": {"fl": Vector3(-0.7, y, -1.3), "fr": Vector3(0.7, y, -1.3), "rl": Vector3(-0.7, y, 1.3), "rr": Vector3(0.7, y, 1.3)}}
			body.merge(DriveNumbers.of(m, true), true)
		else:
			body.merge(DriveNumbers.of(m), true)
		c = await make([], 2, body)
		t = await to_speed(c, 27.8)
		check(absf(t - want.t100) < want.t100 * 0.22, "%s: 0 to 100 km/h in %.1f s, wanted %.1f" % [m, t, want.t100])
		await run(c, 45.0, 1.0)
		check(absf(c.speed * 3.6 - want.top) < want.top * 0.09, "%s: top speed %.0f km/h in gear %d, wanted %.0f" % [m, c.speed * 3.6, c.gear, want.top])
		check(absf(heading(c)) < 1.5 and c.global_basis.y.y > 0.99, "%s: tracks straight" % m)
		c.free()

	c = await make([])
	await to_speed(c, 11.0)
	await run(c, 4.0, 0.25, 0.0, 1.0)
	var r: float = c.linear_velocity.length() / maxf(absf(c.angular_velocity.y), 0.01)
	check(r > 4.2 and r < 40.0 and c.global_basis.y.y > 0.97, "corners on a %.0f m radius without tipping over" % r)
	check(c.angular_velocity.y < 0, "steering right goes right")
	c.free()

	c = await make(["brakePull"], 2)
	await to_speed(c, 22.0)
	var h := heading(c)
	while c.speed > 1.0:
		await run(c, 1.0 / 60.0, 0.0, 0.8)
	check(absf(heading(c) - h) > 3.0 and absf(heading(c) - h) < 60.0, "a seized caliper pulls the car %.0f degrees round" % (heading(c) - h))
	c.free()

	c = await make(["drifts"])
	await to_speed(c, 14.0)
	await run(c, 4.0, 0.3)
	check(absf(c.global_position.x) > 1.5, "bad alignment drifts %.1f m off line" % c.global_position.x)
	c.free()

	var slow := await make(["downOnPower"])
	t = await to_speed(slow, 27.8)
	check(t > 25.0, "down on power takes %.1f s" % t)
	slow.free()

	c = await make(["clutchSlip"])
	await to_speed(c, 12.0)
	var turning: float = c.speed / 0.27 * absf(c.ratio(c.gear)) * 60.0 / TAU
	check(c.rpm > turning * 1.25, "a slipping clutch revs to %.0f when the wheels want %.0f" % [c.rpm, turning])
	c.free()

	var sway := []
	for signs: Array in [[], ["bouncy"]]:
		c = await make(signs)
		c.apply_central_impulse(Vector3.DOWN * 900.0)
		var most := 0.0
		await run(c, 0.7)
		for i in 60:
			await physics_frame
			most = maxf(most, absf(c.linear_velocity.y))
		sway.append(most)
		c.free()
	check(sway[1] > sway[0] * 4.0 and sway[1] > 0.05, "dead shocks still bounce after 0.7 s: %.3f against %.3f m/s" % [sway[1], sway[0]])
	print("pass %d fail %d" % [passes, fails])
	quit(1 if fails else 0)
