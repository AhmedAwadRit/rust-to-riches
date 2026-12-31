extends RefCounted
## What a car that stands with its engine running costs. A lamp draws its shadows again as soon as something in its light moves, so nothing
## in a standing car that moves may throw one. A needle of two centimeters did, and the garage ran at half its speed whenever an engine ran.

const T := preload("res://tests/t.gd")
const CARS := ["brute", "cuneo", "goshawk", "hauler", "kanzler", "loaf", "magpie", "nonna", "pico", "quarry", "sedan", "sprint", "wagon"]

func _tree() -> SceneTree:
	return Engine.get_main_loop()

func _car(id: String) -> Car:
	var car := Car.make(SimCar.create(SimRng.make(7), id, "bench", 0.9))
	_tree().root.add_child(car)
	car.park(true)
	await _tree().process_frame
	return car

func test_nothing_that_moves_throws_a_shadow() -> void:
	for id: String in CARS:
		var car := await _car(id)
		car.add_engine()
		car.start_engine()
		for i in 4:
			await _tree().process_frame
		var was := {}
		for g: Node in car.find_children("*", "GeometryInstance3D", true, false):
			var m := g as GeometryInstance3D
			if m.is_visible_in_tree() and m.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_OFF and m.layers & ~Car.SMALL:
				T.check(not m is GPUParticles3D, "%s: %s is a cloud and throws no shadow" % [id, m.name])
				was[m] = m.global_transform
		var turned: float = car.rpm
		for i in 6:
			await _tree().process_frame
		var moved: Array = was.keys().filter(func(m: GeometryInstance3D) -> bool: return m.global_transform != was[m])
		T.check(car.rpm != turned, "%s: the engine runs meanwhile" % id)
		T.check(moved.is_empty(), "%s: throws a shadow and moves: %s" % [id, moved.slice(0, 4).map(func(m: Node) -> String: return m.name)])
		car.free()

## A car came home in first gear and stayed in it: with the wheels standing the engine got to 2,100 and the analyser waited for 2,500 for ever.
func test_a_parked_car_is_out_of_gear() -> void:
	for id: String in CARS:
		var car := await _car(id)
		car.park(false)
		car.gear = 1
		car.shift_to(2)
		car.park(true)
		car.start_engine()
		car.throttle = 0.72
		for i in 180:
			car._engine(1.0 / 60.0)
		T.check(car.gear == 0 and car.rpm > 2500.0, "%s: gear %d, %.0f a minute with the pedal down" % [id, car.gear, car.rpm])
		car.free()

## The same goes for a tool, which follows the mouse all the time.
func test_nothing_in_your_hands_throws_a_shadow() -> void:
	var t := HandTool.new()
	_tree().root.add_child(t)
	for tool: Array in [["ratchet", 10.0], ["spanner", 13.0], ["torch", 0.0], ["brush", 0.0]]:
		t.hold(tool[0], tool[1])
		for m: Node in t.find_children("*", "GeometryInstance3D", true, false):
			T.check((m as GeometryInstance3D).cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_OFF, "%s: %s throws none" % [tool[0], m.name])
	t.free()

## The simple body for the distance has its windows painted on. Up close its shadow kept every lamp out of the cabin.
func test_the_far_body_is_out_of_the_light_up_close() -> void:
	var eye := Camera3D.new()
	_tree().root.add_child(eye)
	eye.make_current()
	for id: String in CARS:
		var car := await _car(id)
		if car._far_body.is_empty():
			car.free()
			continue
		for far: Array in [[5.0, GeometryInstance3D.SHADOW_CASTING_SETTING_OFF], [40.0, GeometryInstance3D.SHADOW_CASTING_SETTING_ON]]:
			eye.global_position = car.global_position + Vector3(far[0], 1.5, 0)
			await _tree().process_frame
			await _tree().process_frame
			T.check(car._far_body.all(func(m: MeshInstance3D) -> bool: return m.cast_shadow == far[1]), "%s: the far body's shadow is right from %d m" % [id, far[0]])
		car.free()
	eye.free()

## A car on its springs always moves by a hair. One that stands with the handbrake on comes to rest, and wakes up when somebody wants to drive.
func test_a_standing_car_comes_to_rest() -> void:
	var ground := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	shape.shape = WorldBoundaryShape3D.new()
	ground.add_child(shape)
	_tree().root.add_child(ground)
	var car := await _car("pico")
	car.park(false)
	car.handbrake = 1.0
	for i in 240:
		await _tree().physics_frame
	T.check(car.sleeping, "it is at rest after four seconds")
	var at := car.global_position
	car.start_engine()
	for i in 30:
		await _tree().physics_frame
	T.check(car.sleeping, "the engine alone does not wake it")
	car.handbrake = 0.0
	car.shift_to(1)
	car.throttle = 0.7
	for i in 150:
		await _tree().physics_frame
	T.check(not car.sleeping and car.global_position.distance_to(at) > 1.0, "it drives off, %.1f m" % car.global_position.distance_to(at))
	car.throttle = 0.0
	car.brake = 1.0
	for i in 240:
		await _tree().physics_frame
	T.check(car.sleeping, "and rests again behind the brake")
	car.free()
	ground.free()
