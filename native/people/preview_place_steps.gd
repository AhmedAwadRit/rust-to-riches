extends "res://tests/play/career_steps.gd"
## See preview_place.gd. Starts the game itself, puts a car in the workshop and people around it.

var cam := Camera3D.new()
var only: Array = []

func want(id: String) -> bool:
	return only.is_empty() or only.has(id)

func pic(id: String, from: Vector3, at: Vector3, fov := 45.0) -> void:
	cam.fov = fov
	cam.global_transform = Transform3D(Basis.looking_at(at - from), from)
	cam.make_current()
	await sec(0.3)
	await shot(id)
	print("picture ", id)

func person(n: String, at: Vector3, to: Vector3) -> Person:
	var p: Person = (load("res://people/person.tscn") as PackedScene).instantiate()
	p.set_person(n, {})
	main.add_child(p)
	p.global_position = at
	p.look_at(Vector3(to.x, at.y, to.z))
	p.look_at_point(to)
	return p

func _go() -> void:
	var a := OS.get_cmdline_user_args()
	out = a[0]
	only = Array(a.slice(1))
	DirAccess.make_dir_recursive_absolute(out)
	get_node("/root/Saves").set("folder", "user://test_saves")
	main = (load(MAIN) as PackedScene).instantiate()
	get_tree().root.add_child(main)
	get_tree().current_scene = main
	game = get_node("/root/Game")
	await until(func() -> bool: return main.mode == 1, "the title", 90)
	await sec(3.0)
	await act("title", "workshop")
	await until(free_hands, "walking in the garage", 90)
	add_child(cam)
	cam.near = 0.04
	var c: Dictionary = SimCar.create(SimRng.make(5), "pico", "pictures", 0.55)
	SimGame.buy(game.g, {"car": c, "sellerName": "a test"}, 100)
	SimPlay.take_slot(game.g, c)
	main.shop.place_cars()
	var car: Car = main.shop.cars[c.id]
	await sec(1.0)
	main.shop.set("process_mode", Node.PROCESS_MODE_DISABLED)
	var o := car.global_position
	var f := -car.global_basis.z
	var r := -car.global_basis.x   # towards the middle of the garage
	var w := func(side: float, up: float, front: float) -> Vector3: return o + r * side + Vector3.UP * up + f * front
	if want("night"):
		main.set_hour(20.0)
		var eye: Vector3 = w.call(4.1, 1.65, 1.2)
		var three: Array[Person] = [person("Rico Valdane", w.call(2.3, 0, 1.9), eye), person("Bev Costigan", w.call(2.2, 0, 1.0), eye), person("Walt Hennigan", w.call(2.4, 0, 0.1), eye)]
		three[0].pose("open")
		three[0].mood("happy")
		three[1].pose("crossed")
		three[1].mood("annoyed")
		three[2].pose("pockets")
		await sec(1.5)
		await pic("night_three", eye, w.call(2.3, 1.15, 1.0), 60)
		for i in 3:
			var h := three[i].head_point()
			await pic("night_face_%d" % i, h + (eye - h).normalized() * 0.9 + Vector3(0, 0.02, 0), h + Vector3(0, -0.06, 0), 32)
		var back: Vector3 = w.call(1.35, 1.7, -1.6)
		await pic("night_back", back, w.call(2.3, 1.1, 1.0), 55)
		for p in three:
			p.queue_free()
	if want("over"):
		main.set_hour(15.0)
		var doors := {"wheel": [w.call(1.35, 0, 1.2), w.call(0.75, 0.3, 1.15)], "window": [w.call(1.30, 0, 0.0), w.call(0.7, 0.95, 0.1)], "panel": [w.call(1.30, 0, -0.9), w.call(0.75, 0.72, -1.0)]}
		for what: String in doors:
			var p := person("Theo Marsh" if what != "window" else "Priya Raman", doors[what][0], doors[what][1])
			p.look_over(what, doors[what][1], 6.0)
			await sec(2.0)
			await pic("over_%s" % what, w.call(2.6, 1.4, 2.4 if what == "wheel" else 1.6 if what == "window" else -2.6), (doors[what][0] + doors[what][1]) * 0.5 + Vector3(0, 0.45, 0), 48)
			await pic("over_%s_side" % what, w.call(2.0, 1.3, -1.2 if what == "wheel" else -1.8 if what == "window" else 0.6), (doors[what][0] + doors[what][1]) * 0.5 + Vector3(0, 0.45, 0), 52)
			await until(func() -> bool: return p.body.pose_now == "neutral", "standing up again", 14)
			await sec(1.0)
			await shot("over_%s_after" % what)
			p.queue_free()
	if want("crowd"):
		main.set_hour(11.0)
		var cr := Crowd.new()
		main.add_child(cr)
		var y := 0.0
		cr.fill([PackedVector3Array([Vector3(-6, y, 15), Vector3(4, y, 15.4), Vector3(14, y, 15)]), PackedVector3Array([Vector3(12, y, 17), Vector3(0, y, 17.3), Vector3(-8, y, 17)])], 6, 7)
		for i in 5:
			await sec(0.7)
			await pic("crowd_%d" % i, Vector3(4, 1.65, 8.5), Vector3(4, 1.0, 16), 62)
		await pic("crowd_10m", Vector3(4, 1.65, 6.0), Vector3(4, 1.0, 16), 34)
	print("flow done, %d wrong" % bad.size())
	get_tree().quit()
