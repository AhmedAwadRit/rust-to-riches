extends "res://tests/play/pictures_steps.gd"
## One and the same car from one and the same place, as it was found and as it could be. For the page where you wipe the rust off.

const PLACES := {
	"rear": [Vector3(-2.15, 1.02, 2.95), Vector3(0.12, 0.60, 0.25), 50.0],
	"low": [Vector3(-2.5, 0.72, 2.4), Vector3(0.1, 0.62, 0.1), 52.0],
}

func _go() -> void:
	var a := OS.get_cmdline_user_args()
	out = a[0]
	DirAccess.make_dir_recursive_absolute(out)
	get_node("/root/Saves").set("folder", "user://test_saves")
	main = (load(MAIN) as PackedScene).instantiate()
	get_tree().root.add_child(main)
	get_tree().current_scene = main
	game = get_node("/root/Game")
	await until(func() -> bool: return main.mode == 1, "the title", 240)
	await sec(5.0)
	await act("title", "workshop", {"empty": true})
	await until(free_hands, "walking in the garage", 60)
	add_child(cam)
	cam.near = 0.03
	main.hud.visible = false
	for n: Node3D in main.garage.find_children("*", "Node3D", true, false): # what stands between the eye and the car
		if "jack" in n.name.to_lower() or "stand" in n.name.to_lower():
			n.visible = false
	for x: String in a.slice(1):
		var w := x.split(":")
		game.g.cars.clear()
		main.shop.place_cars()
		await sec(0.3)
		var c: Dictionary = SimCar.create(SimRng.make(int(w[3]) if w.size() > 3 else 5), w[0], "page " + x, float(w[2]))
		SimGame.buy(game.g, {"car": c, "sellerName": "a test"}, 100)
		SimPlay.take_slot(game.g, c)
		main.shop.place_cars()
		var car: Car = main.shop.cars[c.id]
		main.player.place(Transform3D(Basis.IDENTITY, car.global_position + Vector3(0, 0.1, 9)))
		main.player.visible = false
		await sec(2.0)
		var far := car.size.z / 3.7 # the frame fits the car
		for when_: String in ["before", "after"]:
			if when_ == "after":
				car.surface.set_paint(Color("#" + w[1]))
				for tool: String in ["wash", "grind", "sand", "fill", "prime", "spray", "polish"]:
					car.surface.finish(tool, 100.0, true)
				for i in range(car.surface.dents.size() - 1, -1, -1) if "dents" in car.surface else []:
					car.surface.pull_dent(i, 1.0)
				await sec(1.5)
			c.body.metrics = car.surface.measure()
			print("%s %s: worth %s" % [x, when_, SimCar.round_money(SimCar.appraise(c, {"faults": SimCar.real_faults(c), "hidden": true}).value)], ", body only ", SimCar.round_money(SimCar.appraise(c, {"hidden": true}).value), " ", c.year, " ", c.miles, " ", SimCar.appraise(c, {"hidden": true}).lines.map(func(l: Dictionary) -> String: return "%s %d" % [l.label, l.amount]))
			for p: String in PLACES:
				var v: Array = PLACES[p]
				await look(car.to_global((v[0] as Vector3) * Vector3(far, 1.0, far)), car.to_global(v[1]), v[2])
				await sec(1.2)
				await shot("%s_%s_%s" % [x.replace(":", "_"), p, when_])
	print("flow done")
	get_tree().quit()
