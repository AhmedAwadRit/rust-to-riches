extends "res://tests/play/keep_steps.gd"
## A car in pieces does not start, drive or sell, and what runs out of it goes into the pan or over the floor.

func _bolts(c: Car, part: String, on: bool) -> void:
	for f: String in c.asm.ps(part).fasteners:
		c.asm.fs(f).state = "ok"
		c.asm.fs(f).turn = 1.0 if on else 0.0
		c.asm.fs(f).tight = 1.0 if on else 0.0

## The part and everything in front of it, off or back on, by the same calls the hands make.
func _take(c: Car, part: String) -> Array:
	var gone: Array = []
	for p: String in c.asm.path_to(part):
		_bolts(c, p, false)
		var r: Dictionary = main.shop.repair.work.view.take_off(p)
		ok(r.ok, "the %s comes off %s" % [p, r.why])
		main.shop.repair.work.view.put_down()
		gone.push_front(p)
	return gone

func _back(c: Car, gone: Array) -> void:
	for p: String in gone:
		ok(c.asm.fit(p, true).ok, "the %s goes back on" % p)
		_bolts(c, p, true)
		c.asm.ps(p).settled = true


func _stands(c: Car, up: bool) -> void:
	var st: LiftState = main.shop.lifting.state_of(c)
	for id: String in LiftState.IDS:
		if up:
			st.place(id)
			for k in 12:
				st.pump()
			st.set_stand(id)
			st.release(1.0)
		else:
			st.stands[id] = 0.0
	st.settle()
	main.shop.lifting.car = c
	main.shop.lifting.state = st
	main.shop.lifting._keep()
	Lifting.pose(c, st)
	ok((c.asm.state.raised != "") == up, "the car is %s" % ("up on stands" if up else "on its wheels"))

func _key(c: Car) -> bool:
	main.shop.sit(c)
	await until(func() -> bool: return main.shop.driver.active and not main.shop.busy, "in the seat", 20)
	main.shop.driver.turn_key()
	await sec(5.5)
	var runs := c.engine_on
	c.stop_engine()
	main.shop.driver.leave()
	await until(free_hands, "out again", 20)
	return runs

func _go() -> void:
	if OS.get_cmdline_user_args():
		out = OS.get_cmdline_user_args()[0]
		DirAccess.make_dir_recursive_absolute(out)
	get_node("/root/Saves").set("folder", "user://test_saves_apart_%d" % OS.get_process_id())
	main = (load(MAIN) as PackedScene).instantiate()
	get_tree().root.add_child(main)
	get_tree().current_scene = main
	game = get_node("/root/Game")
	await until(func() -> bool: return main.mode == 1, "the title", 240)
	await act("title", "new_career")
	await act("new_career", "start", {"name": "Test garage", "seed": 7, "tutorial": false})
	await until(free_hands, "walking", 40)
	for c: Dictionary in game.g.cars.duplicate():
		SimGame.scrap_car(game.g, c)
	main.shop.place_cars()
	_give("pico", 0.9, 50)
	await sec(0.5)
	var said: Array = []
	game.told.connect(func(t: String, _k: String) -> void: said.append(t))
	var car: Car = main.shop.cars[game.g.cars[0].id]
	var shop: Shop = main.shop
	var pan: Node3D = main.garage.get_node("workshop/drain_pan")
	var corner := pan.global_position
	ok(shop.grounded_by(car) == "", "whole: it may go")
	ok(await _key(car), "and it starts")

	print("- no battery")
	shop.work_on(car)
	await sec(0.5)
	var gone := _take(car, "battery")
	ok(Guide.after(car).do == "engine", "the guide sends you back to it")
	shop.repair.work.leave()
	await until(free_hands, "tools down", 20)
	ok(not await _key(car), "the key does nothing: %s" % said.back())
	ok("battery" in String(said.back()), "and says why")
	ok(not shop.may_test_drive(car), "no test drive: %s" % shop.grounded_by(car))
	shop.focus = car
	await shop.on_screen("sell", "list", {"price": 900, "told": []})
	ok(car.car.get("status", "bay") != "sale", "nobody buys it: %s" % said.back())
	shop.work_on(car)
	await sec(0.5)
	_back(car, gone)
	shop.repair.work.leave()
	await until(free_hands, "tools down", 20)
	ok(await _key(car), "with the battery in, it starts")

	for under: bool in [true, false]:
		print("- oil, %s" % ("into the pan" if under else "over the floor"))
		var cash: float = game.g.cash
		if under:
			await shop.pick("pan:in")
			main.player.place(shop._beside(car, car.to_global(car.spots.engine)))
		ok((pan.global_position.distance_to(corner) > 1.0) == under, "the pan lies %s" % ("under the car" if under else "in its corner"))
		_stands(car, true)
		shop.work_on(car)
		await sec(0.5)
		gone = _take(car, "drain_plug")
		ok(shop._spills.size() == (0 if under else 1), "%d puddles" % shop._spills.size())
		ok(car.asm.has_caught("oil") == under, String(said.back()))
		for x: Array in shop._spills:
			var l: Vector3 = car.to_local((x[1] as Node3D).global_position)
			ok(absf(l.x) < car.size.x * 0.5 and absf(l.z) < car.size.z * 0.5, "the puddle is under the car, not under your hands: %s" % l)
		if out:
			shop.repair.work.leave()
			await until(free_hands, "tools down", 20)
			var eye := Camera3D.new()
			main.add_child(eye)
			eye.look_at_from_position(car.to_global(Vector3(-2.0, 0.55, -3.0)), car.to_global(Vector3(0, 0.1, car.spots.engine.z)))
			eye.fov = 50
			eye.make_current()
			await sec(4.0)
			await shot("pan" if under else "puddle")
			main.player.cam.make_current()
			eye.queue_free()
			shop.work_on(car)
			await sec(0.5)
		shop.fill_up(car, "oil")
		ok(car.asm.state.fluids.oil < 0.5, "not with the plug out: %s" % said.back())
		_back(car, gone)
		var n := Guide.after(car)
		ok(n.do == "fill" and n.fluid == "oil", "the guide: %s %s" % [n.say, Guide.words(n.how)])
		shop.open_wrenches()
		await sec(0.3)
		ok(main.stack.top().data.tools.any(func(x: Dictionary) -> bool: return x.id == "fluid:oil"), "oil is in the tools")
		await shot("tools_%s" % under)
		shop.back_to_hands()
		shop.repair.work.leave()
		await until(free_hands, "tools down", 20)
		_stands(car, false)
		ok(not await _key(car), "nobody turns the key without oil: %s" % said.back())
		await shop.pick("fluid:oil")
		ok(is_equal_approx(cash - float(game.g.cash), 0.0 if under else 22.0), "it cost $%d: %s" % [cash - game.g.cash, said.back()])
		ok(shop.grounded_by(car) == "" and await _key(car), "and it runs again")
		if under:
			await shop.pick("pan:out")
			ok(pan.global_position.distance_to(corner) < 0.01, "the pan is back in its corner")
	game.g.day += 1
	shop.place_cars()
	ok(shop._spills.is_empty(), "the floor is clean in the morning")
	print("- bolts left loose")
	for p: String in ["water_pump", "starter", "alternator", "distributor", "carburetor"]:
		car.asm.ps(p).touched = true
		for f: String in car.asm.ps(p).fasteners:
			car.asm.fs(f).tight = 0.1
	var loose := shop.will_come_undone(car)
	ok(not loose.is_empty(), "this will come loose: %s" % [loose])
	shop.focus = car
	shop.on_screen("sell", "list", {"price": 900, "told": []})
	await until(func() -> bool: return asked() != null, "asked before it goes out", 5)
	print("      ", asked().data.text)
	await shot("loose")
	answer(false)
	await sec(0.5)
	ok(car.car.get("status", "bay") != "sale", "no: it stays, you do it again")
	shop.on_screen("sell", "list", {"price": 900, "told": []})
	await until(func() -> bool: return asked() != null, "asked again", 5)
	answer(true)
	await until(func() -> bool: return car.car.get("status", "bay") == "sale" and not shop.busy, "sold like this", 10)
	var back := 0
	for i in 20:
		var g: Dictionary = game.g.duplicate(true)
		g.rng = int(g.rng) + i * 7919
		g.day += i
		SimGame.sell(g, SimMath.by_id(g.cars, car.car.id), 900, {"who": "A test", "loose": loose, "told": []})
		if g.comebacks.any(func(x: Dictionary) -> bool: return x.name == "A test" and x.knew and "your own repair" in x.label):
			back += 1
			if back == 1:
				g.mail = g.comebacks
				print("      ", Facts.mail(g)[0].text)
	ok(back > 0, "the buyer comes back, %d of 20 times with that as the worst" % back)
	print("apart: %d good, %d bad" % [good, bad.size()])
	get_tree().quit(1 if bad else 0)
