extends RefCounted
## What you wash, grind and paint yourself is written down on the car, and a buyer pays for it.

const T := preload("res://tests/t.gd")

func test_a_washed_car_is_a_clean_car() -> void:
	var tree := Engine.get_main_loop() as SceneTree
	var c := SimCar.create(SimRng.make(9), "pico", "w1", 0.5)
	c.body.metrics.dirt = 0.9
	var car := Car.make(c)
	tree.root.add_child(car)
	await tree.process_frame
	if not T.check(car.surface != null, "the car has a paint to work on"):
		car.free()
		return
	c.body.metrics = car.surface.measure()
	var was: Dictionary = c.body.metrics.duplicate()
	T.check(was.dirt > 0.05, "it is dirty: %.3f" % was.dirt)
	var worth: float = SimCar.true_worth(c).value
	car.surface.finish("wash", 60.0)
	car.surface.measure_later()
	for i in 60:
		await tree.process_frame
		if c.body.metrics.dirt < was.dirt:
			break
	T.check(c.body.metrics.dirt < was.dirt * 0.8, "washed, and the car knows it: %.3f after %.3f" % [c.body.metrics.dirt, was.dirt])
	car.surface.finish("grind", 100.0)
	car.surface.finish("prime", 100.0)
	car.surface.finish("spray", 100.0)
	var done := [false]
	car.surface.left_later("spray", func(_much: float) -> void: done[0] = true)
	for i in 60:
		await tree.process_frame
		if done[0]:
			break
	T.check(c.body.metrics.rust <= was.rust and c.body.metrics.bare < 0.01, "ground, primed and painted: rust %.3f after %.3f, bare %.3f" % [c.body.metrics.rust, was.rust, c.body.metrics.bare])
	T.check(SimCar.true_worth(c).value > worth, "and it is worth more: %d after %d" % [SimCar.true_worth(c).value, worth])
	car.free()

## "4% of the body still needs it" is no help when nobody says where.
func test_the_next_spot_is_found() -> void:
	var tree := Engine.get_main_loop() as SceneTree
	var car := Car.make(SimCar.create(SimRng.make(9), "pico", "w2", 0.4))
	tree.root.add_child(car)
	await tree.process_frame
	var from := car.to_global(Vector3(-1.6, 1.6, 0.5))
	for tool: String in ["wash", "grind"]:
		var got: Array = [null]
		car.surface.nearest_left(tool, from, func(d: Dictionary) -> void: got[0] = d)
		for i in 60:
			await tree.process_frame
			if got[0] != null:
				break
		if not T.check(got[0] != null and got[0].has("at"), "%s: there is a spot" % tool):
			continue
		var at: Vector3 = got[0].at
		var h: Dictionary = car.surface.hit(at + got[0].out * 0.4, -got[0].out)
		T.check(not h.is_empty() and h.position.distance_to(at) < 0.1, "%s: it is on the metal, at %s" % [tool, car.to_local(at)])
		var p: Dictionary = car.surface.probe(h) if h else {}
		T.check(p.get("rust" if tool == "grind" else "dirt", 0.0) > 0.1, "%s: and it needs it: %s" % [tool, p])
		car.surface.finish(tool, 100.0)
		got[0] = null
		car.surface.nearest_left(tool, from, func(d: Dictionary) -> void: got[0] = d)
		for i in 60:
			await tree.process_frame
			if got[0] != null:
				break
		T.check(got[0] != null and got[0].is_empty(), "%s: nothing left, nothing shown: %s" % [tool, got[0]])
	car.free()
