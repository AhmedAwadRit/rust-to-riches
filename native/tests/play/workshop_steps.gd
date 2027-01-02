extends "res://tests/play/career_steps.gd"
## Meters, jack, stands, hoist, the tool catalog and the photos in the paper, in the real garage with the real car.

var only: Array = []

func want(id: String) -> bool:
	return only.is_empty() or only.has(id)

func _go() -> void:
	var a := OS.get_cmdline_user_args()
	if a and not a[0] in ["meters", "lift", "hoist", "tools", "paper"]:
		out = a[0]
		DirAccess.make_dir_recursive_absolute(out)
		a = a.slice(1)
	only = Array(a)
	get_node("/root/Saves").set("folder", "user://test_saves")
	main = (load(MAIN) as PackedScene).instantiate()
	get_tree().root.add_child(main)
	get_tree().current_scene = main
	game = get_node("/root/Game")
	await until(func() -> bool: return main.mode == 1, "the title", 120)
	await sec(0.5)
	if want("tools") or want("paper"):
		await _career()
	if want("meters") or want("lift") or want("hoist"):
		await _workshop()
	print("workshop: %d good, %d bad" % [good, bad.size()])
	for b in bad:
		print("   BAD  ", b)
	print("flow done")
	get_tree().quit(1 if bad else 0)

func _career() -> void:
	await act("new_career", "start", {"name": "Test garage", "slot": 0})
	await until(free_hands, "standing in the garage", 60)
	var g: Dictionary = game.g
	var shop: Shop = main.shop
	if want("tools"):
		print("- the tool catalog")
		var u := Facts.upgrades("tools")
		ok(u.tools.any(func(t: Dictionary) -> bool: return t.id == "hand:torque_wrench"), "hand tools are for sale (%d things)" % u.tools.size())
		var cash: float = g.cash
		shop._show("upgrades", u)
		await act("upgrades", "buy", {"id": "hand:torque_wrench"})
		ok(Repair.toolbox().owns("torque_wrench") and is_equal_approx(g.cash, cash - 85.0), "bought a torque wrench for 85")
		await act("upgrades", "buy", {"id": "hand:engine_stand"})
		ok(not Repair.toolbox().owns("engine_stand"), "no stand without a hoist")
		await act("upgrades", "buy", {"id": "ramps"})
		ok(Repair.toolbox().owns("floor_jack") and Repair.toolbox().owns("jack_stands"), "ramps bring jack and stands")
		await shot("catalog")
		shop.back_to_hands()
	if want("paper") and DisplayServer.get_name() != "headless":
		print("- the paper")
		shop._computer()
		await until(func() -> bool: return shop.photos.shots.size() >= mini(4, g.listings.size()), "the photos", 90)
		await sec(1.2)
		await shot("paper")
		var i := 0
		for id: String in shop.photos.shots:
			if out:
				(shop.photos.shots[id] as Texture2D).get_image().save_png(out.path_join("photo_%d.png" % i))
			i += 1
		shop.back_to_hands()

func _workshop() -> void:
	await act("title" if main.mode == 1 else "pause", "workshop" if main.mode == 1 else "title", {"empty": true})
	if main.mode == 1:
		await sec(0.5)
		await act("title", "workshop", {"empty": true})
	await until(func() -> bool: return free_hands() and game.free, "the free workshop", 60)
	var shop: Shop = main.shop
	var c: Dictionary = SimCar.create(SimRng.make(5), "pico", "test", 0.55)
	for f: String in ["battery", "plugs"]:
		if not c.signs.has(f):
			c.signs[f] = SimFaults.FAULTS[f].signs.keys()
	SimGame.buy(game.g, {"car": c, "sellerName": "a test"}, 100)
	SimPlay.take_slot(game.g, c)
	shop.place_cars()
	var car: Car = shop.cars[c.id]
	main.player.place(Transform3D(Basis.IDENTITY, car.global_position + car.global_basis * Vector3(-1.9, 0.05, -2.2)))
	main.player.face(car.global_position + Vector3.UP * 0.6)
	await sec(0.5)
	shop.meters.always_assist = true
	shop.lifting.always_assist = true
	if want("meters"):
		print("- measuring")
		for k: String in Meters.KINDS:
			if not SimFaults.CHECKS.has(k):
				continue
			var t := Time.get_ticks_msec()
			_later(func() -> void: await shot("meter_" + k), 4.0)
			shop.check(car, k)
			await until(func() -> bool: return not shop.busy, k, 150)
			ok(car.car.known.checks.has(k) or shop.refusal(car, k) != "", "%s measured in %.0f s" % [k, (Time.get_ticks_msec() - t) / 1000.0])
			await until(free_hands, "hands free after it", 10)
	if want("lift"):
		print("- up and down")
		_later(func() -> void: await shot("lift_up"), 9.0)
		shop.lift("up")
		await until(func() -> bool: return not shop.busy, "going up", 200)
		ok(car.asm.state.get("raised", "") == "stands" or car.asm.state.get("raised", "") != "", "it stands on stands (%s), %.2f m up" % [car.asm.state.get("raised", ""), car.global_position.y - (car.get_meta("ground") as Transform3D).origin.y])
		ok(shop.grounded_by(car) != "", "and cannot be driven or sold")
		await shot("on_stands")
		var t0 := Time.get_ticks_usec()
		main.shop.write_down()
		var t1 := Time.get_ticks_usec()
		main.shop.remember()
		print("  saving by itself: %.1f ms, with the paint %.1f ms more" % [(t1 - t0) / 1000.0, (Time.get_ticks_usec() - t1) / 1000.0])
		ok(not car.extra.get("mech", {}).get("lift", {}).is_empty(), "the save knows")
		shop.lift("down")
		await until(func() -> bool: return not shop.busy, "going down", 200)
		ok(shop.grounded_by(car) == "", "back on its wheels")
	if want("hoist"):
		print("- the engine out")
		car.add_engine()
		var asm: Assembly = car.asm
		var why: String = shop.lifting.refusal("out", car)
		ok(why != "", "not while it is connected: %s" % why)
		asm.raise("stands")
		_strip(car, asm)
		asm.raise("")
		why = shop.lifting.refusal("out", car)
		ok(why == "", "everything is off %s" % why)
		if why == "":
			_later(func() -> void: await shot("hoist"), 10.0)
			shop.lift("out")
			await until(func() -> bool: return not shop.busy, "hoisting", 240)
			ok(asm.state.get("engine_out", false), "the engine hangs on the stand")
			await shot("engine_out")
			shop.lift("in")
			await until(func() -> bool: return not shop.busy, "lowering", 240)
			ok(not asm.state.get("engine_out", false), "and it is back in")

func _later(f: Callable, s: float) -> void:
	await sec(s)
	await f.call()

## Takes off what ties the engine to the car, in an order that works.
func _strip(car: Car, asm: Assembly) -> void:
	for round_ in 40:
		var left: Array = asm.can_hoist().parts
		if left.is_empty():
			return
		var moved := false
		var todo: Array = left.duplicate()
		while todo:
			var p: String = todo.pop_front()
			if not asm.is_on(p):
				continue
			for fid: String in asm.ps(p).fasteners:
				var s: Dictionary = asm.fs(fid)
				if s.state != "missing":
					s.turn = 0.0
			var can: Dictionary = asm.can_remove(p)
			if can.ok:
				var r: Dictionary = car.engine.take_off(p)
				moved = moved or r.get("ok", false)
			else:
				for q: String in can.blockers:
					if asm.is_on(q) and not todo.has(q):
						todo.append(q)
		if not moved:
			print("  stuck with ", asm.can_hoist().parts.map(func(p: String) -> String: return "%s (%s)" % [p, asm.can_remove(p).why]))
			return
