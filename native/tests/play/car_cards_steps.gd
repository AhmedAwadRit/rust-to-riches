extends "res://tests/play/career_steps.gd"
## Every car once, clean, on the row in front of the garage, from the same side.

func _go() -> void:
	out = OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute(out)
	get_node("/root/Saves").set("folder", "user://test_saves")
	main = (load(MAIN) as PackedScene).instantiate()
	get_tree().root.add_child(main)
	get_tree().current_scene = main
	game = get_node("/root/Game")
	await until(func() -> bool: return main.mode == 1, "the title", 240)
	await act("title", "workshop", {"empty": true})
	await until(free_hands, "walking in the garage", 60)
	game.g.used = 3.0 # eleven in the morning
	game.changed.emit()
	await sec(3.0)
	for model: String in SimModels.MODELS:
		var c: Dictionary = SimCar.create(SimRng.make(5), model, "card_" + model, 0.0)
		c.seed = 12
		c.color = SimModels.MODELS[model].colors[0]
		c.signs = {}
		c.body.merge({"rustLevel": 0.04, "cover": 0, "dirt": 0.02, "mismatch": null, "mismatchHex": null, "dents": []}, true)
		c.body.metrics = SimCar.estimate_metrics(c)
		var car := Car.make(c, {})
		car.process_mode = Node.PROCESS_MODE_DISABLED
		main.add_child(car)
		car.global_transform = main.shop.row_place(1)
		await sec(1.0)
		var im: Image = await main.shop.photos.of(car)
		if im:
			im = im.get_region(Rect2i(27, 42, 381, 254)) # the car and little else
			im.save_jpg(out.path_join("%s.jpg" % model), 0.88)
			print("  ok   ", model)
		car.queue_free()
		await sec(0.1)
	get_tree().quit()
