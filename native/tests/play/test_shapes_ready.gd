extends "res://tests/mech/base.gd"
## A car that comes into the picture brings its shapes along. Working one out means asking the graphics card for the mesh: see Shapes.made.

func test_no_car_has_to_ask_the_graphics_card() -> void:
	for id: String in SimModels.MODELS:
		var before := Shapes.made
		var car := Car.make(SimCar.create(SimRng.make(7), id, "bench", 0.6))
		tree().root.add_child(car)
		await tree().process_frame
		car.add_engine()
		await tree().process_frame
		T.check(Shapes.made == before, "%s: %d shapes had to be made while the game runs" % [id, Shapes.made - before])
		car.queue_free()
		await tree().process_frame
