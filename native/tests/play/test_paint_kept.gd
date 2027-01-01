extends RefCounted
## A car of yours looks after loading as it did when you saved. Up to 0.2.7 it had more rust every time.

const T := preload("res://tests/t.gd")
const KEYS: Array[String] = ["rust", "hidden", "bare", "primer", "fresh", "dirt"]

func _show(c: Dictionary, paint: Variant = null) -> Car:
	var n := Car.make(c, {"paint": paint} if paint else {})
	(Engine.get_main_loop() as SceneTree).root.add_child(n)
	return n

## Yours since a while: some rust gone, some primed, and a few nights have passed.
func _worked_on(seed_: int) -> Car:
	var c: Dictionary = SimCar.create(SimRng.make(seed_), "pico", "check", 0.5)
	var n := _show(c)
	n.surface.finish("wash", 60.0)
	n.surface.finish("grind", 2.0)
	n.surface.finish("prime", 1.0)
	var r := SimRng.make(5)
	for i in 8:
		n.surface.night(i, r)
	c.body.map = "native"
	c.body.metrics = n.surface.measure()
	return n

func _file(d: Dictionary) -> Dictionary:
	return JSON.parse_string(JSON.stringify(d))

func _same(a: Dictionary, b: Dictionary, what: String, give := 0.002) -> void:
	for k in KEYS:
		T.near(b[k], a[k], "%s: %s" % [what, k], give)

func test_loading_again_and_again_changes_nothing() -> void:
	for seed_: int in [33, 71]:
		var n := _worked_on(seed_)
		var c := n.car
		var was: Dictionary = c.body.metrics.duplicate()
		for i in 4:
			var paint := _file(n.surface.save())
			n.free()
			n = _show(c, paint)
			c.body.metrics = n.surface.measure()
			_same(was, c.body.metrics, "car %d, start %d" % [seed_, i + 1])
		n.free()

func test_a_save_of_the_first_evening_in_an_older_version() -> void:
	var n := _worked_on(33)
	var was: Dictionary = n.car.body.metrics.duplicate()
	var paint := _file(n.surface.save())
	paint.erase("found")
	var again := _show(n.car, paint)
	_same(was, again.surface.measure(), "from 0.2.7")
	n.free()
	again.free()

## In the old versions a car you had sprayed all over was made anew in the fresh paint, and nothing was left to write down. Your work must not be lost.
func test_a_sprayed_car_of_an_older_version_stays_sprayed() -> void:
	var c: Dictionary = SimCar.create(SimRng.make(33), "pico", "check", 0.5)
	c.body.map = "native"
	c.body.metrics = {"rust": 0.0, "hidden": 0.0, "bare": 0.0, "primer": 0.0, "fresh": 1.0, "old": 0.0, "odd": 0.0, "dirt": 0.02, "patchy": 0.0}
	var n := _show(c) # made from its numbers, as it was then
	T.check(n.surface.measure().fresh > 0.98, "fresh paint all over: %s" % n.surface.measure().fresh)
	var paint := _file(n.surface.save())
	paint.erase("found")
	var again := _show(c, paint)
	T.check(again.surface.measure().fresh > 0.98, "and after loading: %s" % again.surface.measure().fresh)
	T.near(again.surface.measure().rust, 0.0, "no rust", 0.002)
	n.free()
	again.free()
