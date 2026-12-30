extends "res://tests/mech/base.gd"
## The Magpie's cloth roof folds without a jump, and its door glasses never stand alone in the air.

func _height(car: Car, nodes: Array) -> float:
	var top := -9.0
	for n: Node3D in nodes:
		for m in Hinge.meshes_of(n):
			if m.is_visible_in_tree():
				var b: AABB = car.global_transform.affine_inverse() * m.global_transform * m.mesh.get_aabb()
				top = maxf(top, b.end.y)
	return top

func test_no_jump_and_no_lonely_glass() -> void:
	var car := Car.make(SimCar.create(SimRng.make(7), "magpie", "bench", 0.6))
	tree().root.add_child(car)
	await tree().process_frame
	var top: Hinge = car.hinges.get("top")
	T.check(top != null, "the Magpie has a soft top")
	if top == null:
		return
	var up: Array = car.info.soft_top.up.map(func(id: String) -> Node: return car.find(id)).filter(func(n: Node) -> bool: return n != null)
	var down: Array = car.info.soft_top.down.map(func(id: String) -> Node: return car.find(id)).filter(func(n: Node) -> bool: return n != null)
	var glasses := up.slice(1)
	T.check(glasses.size() >= 2, "both door glasses belong to the roof, got %d" % glasses.size())
	var home: Array = glasses.map(func(n: Node3D) -> Transform3D: return n.transform)
	var last := -1.0
	var worst := 0.0
	for i in 101:
		top.at = i / 100.0
		top._place()
		var h := _height(car, [up[0], down[0]])
		if last > 0.0:
			worst = maxf(worst, absf(h - last))
		last = h
		if i >= 30:
			T.check(not glasses.any(func(n: Node3D) -> bool: return n.is_visible_in_tree()), "the glasses are gone at %d %%" % i)
	T.check(worst < 0.03, "the roof's top never jumps, got %.0f mm in one of 100 steps" % (worst * 1000.0))
	top.at = 0.0
	top._place()
	for i in glasses.size():
		T.check(glasses[i].is_visible_in_tree() and glasses[i].transform.is_equal_approx(home[i]), "%s is back" % glasses[i].name)
	car.free()
