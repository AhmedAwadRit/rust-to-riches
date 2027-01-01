extends RefCounted
## The phone rings for a new order, and things you pull or open sound like themselves.

const T := preload("res://tests/t.gd")

func _tree() -> SceneTree:
	return Engine.get_main_loop() as SceneTree

func _desk() -> Node3D:
	var g := Node3D.new()
	var o := Node3D.new()
	o.name = "office_things"
	var p := Node3D.new()
	p.name = "phone"
	g.add_child(o)
	o.add_child(p)
	_tree().root.add_child(g)
	return g

func _loops(id: String) -> int:
	return _tree().root.get_node("Sfx")._loops.values().filter(func(l: Dictionary) -> bool: return l.id == id).size()

func _when(id: String) -> float:
	return _tree().root.get_node("Sfx")._when.get(id, [-9.0])[0]

func test_it_rings_until_you_pick_it_up() -> void:
	var g := _desk()
	var p := OfficePhone.new()
	p.garage = g
	_tree().root.add_child(p)
	T.check(not p.ringing and _loops("phone_ring") == 0, "quiet at first")
	p.ring()
	p.ring()
	T.check(p.ringing and _loops("phone_ring") == 1, "it rings, once")
	var before := _when("phone_pickup")
	p.pick_up()
	T.check(not p.ringing and _loops("phone_ring") == 0, "and stops when you lift it")
	T.check(_when("phone_pickup") > before, "which is heard")
	p.ring()
	p._process(OfficePhone.PATIENCE - 1.0)
	T.check(p.ringing, "people wait for five rings")
	p._process(2.0)
	T.check(not p.ringing and _loops("phone_ring") == 0, "and no longer")
	p.ring()
	p.free()
	T.check(_loops("phone_ring") == 0, "nothing goes on ringing after the garage is gone")
	g.free()

func test_no_garage_no_phone() -> void:
	var p := OfficePhone.new()
	p.ring()
	p.pick_up()
	T.check(not p.ringing, "without a desk nothing happens")
	p.free()

func test_the_sounds_are_there() -> void:
	for id: String in ["phone_ring", "phone_pickup", "handbrake", "handbrake_off", "hatch_open", "hatch_close"]:
		T.check(SoundBank.table().has(id), "there is a %s" % id)
	T.check(SoundBank.entry("phone_ring").get("loop", false), "the ring goes round")
