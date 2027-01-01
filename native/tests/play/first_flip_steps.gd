extends "res://tests/play/fix_steps.gd"
## Somebody who has never played: does only what the blue plate says, in the order it says it.

var _seen: Array[String] = []

func todo() -> Array:
	return ["tutorial", "after", "practice"]

func _menus() -> void:
	get_node("/root/Settings").set_value("gameplay", "taught", false)
	await press(JOY_BUTTON_A if main.stack.top().data.get("intro", false) else JOY_BUTTON_DPAD_DOWN)
	await sec(0.8)
	await choose("new_career")
	await until(func() -> bool: return has("new_career"), "the new career", 5)
	await sec(0.5)
	ok(not main.stack.top().data.options.any(func(o: Dictionary) -> bool: return o.id == "tutorial"), "the first time there is nothing to skip")
	await choose("suggest")
	await choose("start")
	await until(free_hands, "walking in front of the garage", 60)

func how() -> String:
	return opts.get("how", "simple") # as it is when you start it for the first time

func t() -> Tutorial:
	return main.tutorial

## Waits until the lesson has gone on from this step.
func passed(step: String, most := 25.0) -> bool:
	var yes := await until(func() -> bool: return t() == null or not t().on or t().id != step, "the lesson goes on after \"%s\"" % step, most)
	if yes:
		ok(true, "step done: %s" % step)
	return yes

func _tutorial() -> void:
	_eye.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	main.add_child(_eye)
	ok(t() != null and t().on, "the first flip begins by itself")
	ok(main.player.global_position.z > 2.0, "outside, in front of the garage")
	if opts.has("from"): # the rest of it was seen before
		await sec(1.0)
		if t()._index(opts.from) >= t()._index("home"):
			var l: Dictionary = game.g.listings.filter(func(x: Dictionary) -> bool: return x.get("starter", false))[0]
			SimPlay.settle_buy(game.g, l, {"over": "deal", "price": 640})
			for k: String in ["checks"]:
				l.car.known[k] = ["panels", "hood", "wheels"]
			if t()._index(opts.from) >= t()._index("test"): # and mended
				l.car.signs.erase(Tutorial.FAULT)
			l.car.body.map = "native"
			main.shop.place_cars()
		if t()._index(opts.from) > t()._index("box"):
			Toolkit.give(Toolkit.KIT)
		if t()._index(opts.from) >= t()._index("sign"): # washed and painted
			game.g.cars[0].body.metrics.merge({"dirt": 0.0, "rust": 0.0, "bare": 0.0, "primer": 0.0}, true)
		t()._go(opts.from)
		main.player.place(main.spot("spawn_player"))
		main.garage.set_door("building/office/hinge_door_office", 1.0)
	for i in 200:
		if t() == null or not t().on:
			break
		var step: String = t().id
		if t()._tick > 0.0:
			await frames(4)
			continue
		if _seen.count(step) > 4:
			ok(false, "getting on from %s" % step)
			break
		_seen.append(step)
		await sec(0.3)
		await shot("tut_%02d_%s" % [t()._at, step])
		var had := bad.size()
		await _do(step)
		if not t() or not t().on:
			break
		if not await passed(step, 10 if step == "repair" else 30):
			await shot("stuck_%s" % step)
			print("flow done: stuck at %s, nothing after it was tried" % step)
			get_tree().quit(1)
			await sec(60)
		if bad.size() > had + 3:
			break
	await until(func() -> bool: return asked() != null, "the last words", 10)
	await shot("tut_end")
	if asked():
		await choose("yes")
	await until(free_hands, "a garage of your own", 10)
	ok(get_node("/root/Settings").get_value("gameplay", "taught", false), "the game knows that you have been taught")

## From the lot back to the desk. The map in the robot's head is too small for all of it at once.
func _in() -> void:
	if main.player.global_position.z > 0.0:
		for at: Vector3 in [Vector3(6.0, 0, 6.5), Vector3(-3.0, 0, 5.0), Vector3(-3.4, 0, -2.0)]:
			await walk(at, 0.6)
	if absf(thing("door").rotation.y) < 1.0:
		await go_use("door")
		await sec(1.5)

const PAD := {KEY_H: JOY_BUTTON_RIGHT_STICK, KEY_ESCAPE: JOY_BUTTON_START, KEY_TAB: JOY_BUTTON_DPAD_UP, KEY_L: JOY_BUTTON_DPAD_DOWN, KEY_N: JOY_BUTTON_DPAD_LEFT}

func _tap(k: int) -> void:
	if not keys:
		if k == KEY_F1:
			await press(JOY_BUTTON_RIGHT_STICK, 0.9)
		else:
			await press(JOY_BUTTON_B if k == KEY_ESCAPE and shown() and not has("pause") else PAD[k])
		return
	key(k, true)
	await frames(3)
	key(k, false)
	await frames(3)

func _do(step: String) -> void:
	var g: Dictionary = game.g
	var p: Player = main.player
	var v: Visit = main.trip as Visit
	var car: Car = v.car if v else t().mine()
	match step:
		"look":
			for i in 40:
				turn_to(Vector2(0.4, 0.0))
				await frames(3)
			still()
		"walk":
			stick(JOY_AXIS_LEFT_Y, -1.0)
			await sec(2.4)
			still()
		"run":
			await aim(Vector3(2.0, 1.5, 12.0), 0.2) # along the forecourt
			if keys:
				key(KEY_SHIFT, true)
			else:
				button(JOY_BUTTON_LEFT_STICK, true)
			stick(JOY_AXIS_LEFT_Y, -1.0)
			await sec(1.8)
			still()
			if keys:
				key(KEY_SHIFT, false)
			else:
				button(JOY_BUTTON_LEFT_STICK, false)
		"crouch":
			await press(JOY_BUTTON_B)
			await sec(0.4)
			await press(JOY_BUTTON_B)
		"inside":
			await walk(Vector3(-3.4, 0, -2.0), 0.6)
		"door":
			await go_use("door")
		"money":
			await sec(0.6)
			await press(JOY_BUTTON_A) # the wrong key does nothing
			hand("use", 1.0)
			await frames(4)
			hand("use", 0.0)
		"keys":
			await _tap(KEY_F1)
			await sec(0.4)
			await _tap(KEY_F1)
		"hint":
			await _tap(KEY_H)
		"pause":
			await _tap(KEY_ESCAPE)
			await until(func() -> bool: return has("pause"), "the menu", 5)
			await sec(0.4)
			await shot("tut_pause")
			await _tap(KEY_ESCAPE)
		"tools":
			await _tap(KEY_TAB)
		"tools_walk":
			await sec(0.4)
			await shot("tut_toolbox")
			var from := p.global_position
			for way: Vector2 in [Vector2.DOWN, Vector2.LEFT, Vector2.RIGHT, Vector2.UP]:
				stick(JOY_AXIS_LEFT_X, way.x)
				stick(JOY_AXIS_LEFT_Y, way.y)
				await sec(1.0)
				still()
				if t().id != "tools_walk" or t()._tick > 0.0:
					break
			ok(has("toolbox") and p.global_position.distance_to(from) > 0.4 or t().id != step, "you walk with the tools open (%.1f m)" % p.global_position.distance_to(from))
		"magnet":
			if has("toolbox"):
				await _tap(KEY_TAB)
				await sec(0.3)
			await take("magnet")
		"empty":
			await take("hand")
		"torch":
			await _tap(KEY_L)
		"computer":
			await go_use("computer")
		"ad":
			await sec(0.8)
			var other: Dictionary = g.listings.filter(func(x: Dictionary) -> bool: return not x.get("starter", false))[0]
			await main._on_action("computer", "visit", {"id": other.id})
			ok(main.trip == null and t()._wrong != "", "another car is refused, with a reason: %s" % t()._wrong)
			var l: Dictionary = g.listings.filter(func(x: Dictionary) -> bool: return x.get("starter", false))[0]
			await choose("ad " + l.id)
			await until(func() -> bool: return main.trip != null and free_hands(), "arriving at the seller's", 40)
		"panels":
			await _look(car, "body", Vector3(-2.2, 0, 0.6), Vector3(-0.7, 0.75, 0.9), "panels")
		"hood":
			await _look(car, "engine", before_the_engine(car), car.spots.engine, "hood")
		"wheels":
			await _look(car, "wheel_fl", Vector3(-1.45, 0, car.spots.wheel_fl.z), car.spots.wheel_fl, "wheels")
		"card":
			await walk(car.to_global(Vector3(-1.6, 0, 0.6)), 0.5)
			await _tap(KEY_N)
			await until(func() -> bool: return has("clipboard"), "the clipboard", 5)
			await sec(0.4)
			await shot("tut_card")
		"talk":
			if has("clipboard"):
				await choose("talk")
			else:
				await go_use("person")
			await until(func() -> bool: return has("negotiation"), "talking money", 10)
		"argue":
			await sec(0.8)
			var cards: Array = SimPlay.cards(g, v.l.car)
			ok(not cards.is_empty(), "there is something to say: %s" % [cards.map(func(c: Dictionary) -> String: return c.label)])
			await choose("card " + cards[0].id)
		"offer", "deal":
			var h: Dictionary = v.talk.h
			for n in 14:
				if h.over or n > 0 and step == "offer":
					break
				var goal: float = SimPlay.first_offer(h) * 1.15 if step == "offer" else float(h.theirs)
				await to("price")
				for k in 90:
					var at: float = main.stack.top().find_children("*", "PriceScale", true, false)[0].value
					if absf(at - goal) < 26.0:
						break
					await press(JOY_BUTTON_DPAD_RIGHT if at < goal else JOY_BUTTON_DPAD_LEFT)
				if step == "deal" and main.stack.top().find_children("*", "PriceScale", true, false)[0].value < h.theirs:
					await press(JOY_BUTTON_DPAD_RIGHT)
				await choose("offer")
				await sec(0.5)
			if h.over:
				ok(h.over == "deal", "you agree (%s at %s)" % [h.over, h.get("price")])
		"pay":
			await sec(0.5)
			if has("negotiation"):
				await choose("done")
			await until(func() -> bool: return asked() != null, "the sum before paying", 8)
			await sec(0.4)
			await shot("tut_slip")
			var cash: float = g.cash
			await choose("no")
			await until(free_hands, "not yet", 8)
			ok(g.cash == cash and g.cars.is_empty(), "nothing is paid before you say so")
			await go_use("person")
			await until(func() -> bool: return asked() != null, "the sum again", 8)
			await sec(0.4)
			await choose("yes")
			await until(func() -> bool: return not g.cars.is_empty(), "the car is yours", 8)
			ok(absf(cash - g.cash - g.cars[0].paid) < 0.01, "paid what was agreed: %d" % g.cars[0].paid)
		"home":
			await until(func() -> bool: return main.trip == null and (free_hands() or asked() != null), "home", 40)
			if asked():
				await sec(0.4)
				await shot("tut_receipt")
				await choose("yes")
			await until(free_hands, "hands free at home", 10)
		"work":
			await go_car(car, "engine", before_the_engine(car), car.spots.engine)
			await until(func() -> bool: return main.shop.repair.work.active, "bending over the engine", 10)
		"repair":
			w = main.shop.repair.work
			await sec(1.4)
			if w.simple():
				await _as_clicked(car, opts.has("clumsy"))
			else:
				await _as_guided()
		"test":
			w = main.shop.repair.work
			await _out()
			await sec(0.4)
			await go_car(car, "cabin", Vector3(-1.45, 0, car.spots.eye.z + 0.25), Vector3(-0.35, 0.6, car.spots.eye.z))
			if not seated():
				await until(func() -> bool: return car.car.known.checks.has("cabin") and free_hands(), "looking round inside", 20)
				await go_car(car, "cabin", Vector3(-1.45, 0, car.spots.eye.z + 0.25), Vector3(-0.35, 0.6, car.spots.eye.z))
			await until(func() -> bool: return seated() and not main.shop.busy, "in the seat", 20)
			for i in 4:
				if not car.engine_on:
					await press(JOY_BUTTON_Y)
					await sec(3.5)
			await sec(3.5)
		"out":
			await press(JOY_BUTTON_A)
			if not await until(free_hands, "getting out", 20):
				var d: Driver = main.shop.driver
				print("      seated %s, shop busy %s, speed %.2f, on top %s, hears keys %s, paused %s, may leave %s, step %s" % [seated(), main.shop.busy, car.speed, main.stack.top(), d.is_processing_unhandled_input(), get_tree().paused, d.may_leave, t().id])
		"wash": await _paint(car, "wash", "dirt")
		"grind": await _paint(car, "grind", "rust")
		"fill": await _paint(car, "fill", "")
		"sand": await _paint(car, "sand", "")
		"prime": await _paint(car, "prime", "bare")
		"spray": await _paint(car, "spray", "primer")
		"box":
			await take("hand")
			var lid := t()._lid(car)
			var at: Vector3 = car.to_local(car.hinges[lid].shut_box(car).get_center())
			at = car.hinges[lid].shut_box(car).get_center()
			await walk(car.to_global(Vector3(0.2, 0, car.size.z * 0.5 + 0.9)), 0.35)
			await aim(car.to_global(at))
			ok(p.looking_at != null and p.looking_at.get_meta("kind", "") == "hinge", "the %s can be reached (%s)" % [lid, p.looking_at])
			await press(JOY_BUTTON_A)
		"sign":
			await take("hand")
			await go_car(car, "body", Vector3(-1.9, 0, 0.6), Vector3(-0.7, 0.75, 0.9))
			await until(func() -> bool: return has("clipboard"), "the clipboard", 5)
			await sec(0.3)
			await choose("sell")
			await until(func() -> bool: return has("sell"), "the sign for the window", 5)
		"list":
			await sec(0.5)
			await shot("tut_sell")
			await choose("list")
			await until(free_hands, "moving it out on the row", 30)
		"night":
			await go_use("personnel_door")
			await until(func() -> bool: return asked() != null or free_hands(), "closing up", 10)
			if asked():
				await sec(0.3)
				await choose("yes")
			await until(func() -> bool: return g.day > 1 and free_hands(), "the next morning", 40)
		"meet":
			ok(not g.visits.is_empty(), "somebody came")
			await go_use("person")
			await until(func() -> bool: return has("negotiation"), "the buyer has looked around", 60)
		"sell":
			var h: Dictionary = main.shop.people.talk.h
			for n in 16:
				if h.over:
					break
				if h.raised or main.stack.top() and main.stack.top().find_children("*", "PriceScale", true, false).is_empty(): # what is on the screen counts
					await choose("own")
				else:
					await to("price")
					for k in 80:
						if main.stack.top().find_children("*", "PriceScale", true, false)[0].value <= h.theirs:
							break
						await press(JOY_BUTTON_DPAD_LEFT)
					await choose("offer")
				await sec(0.5)
			ok(h.over == "deal", "sold (%s for %s)" % [h.over, h.get("price")])
			await sec(0.4)
			await choose("done")
			await until(func() -> bool: return has("sale_summary"), "the summary", 40)
		"sum":
			await sec(1.0)
			await shot("tut_summary")
			var d: Dictionary = main.stack.top().data
			var sum := 0.0
			for l: Array in d.lines:
				sum += float(l[1])
			ok(absf(d.revenue + sum - d.profit) < 1.0, "the lines add up to the profit: %s, %s, %s" % [d.revenue, d.lines, d.profit])
			await choose("done")
		"catalog":
			await _in()
			await go_use("filing_cabinet")
			await until(func() -> bool: return has("upgrades"), "the catalog", 5)
			await sec(0.5)
			await shot("tut_catalog")
			await _tap(KEY_ESCAPE)

## The engine, exactly as the guide says it.
func _as_guided() -> void:
	var asm := w.asm
	var again := 0
	var was := ""
	for i in 200:
		var n: Dictionary = main.shop.next_step()
		var said := Guide.words(n.say + " " + n.get("how", ""))
		if not n.do in Guide.HANDS:
			ok(asm.part_ids.all(func(q: String) -> bool: return asm.is_on(q) or asm.ps(q).get("gone", false)), "the guide is done with the engine and nothing is left over: %s" % said)
			return
		var now := "%s %s %s %d" % [n.do, n.get("part", ""), n.get("tool", ""), n.get("bolts", []).size()]
		if now != was:
			print("      guide: [%s] %s" % [n.do, said])
			await shot("guide_%02d_%s_%s" % [i, n.do, n.get("part", "")])
		again = again + 1 if now == was else 0
		was = now
		if again > 2:
			ok(false, "getting on with: %s" % said)
			return
		match n.do:
			"tool":
				ok(await take("work:" + n.tool), "the %s from the tools" % n.tool)
				await sec(0.3)
				await _want(n.tool, n.socket)
				ok(w.tool == n.tool, "and it is in your hand")
			"loosen", "blocked":
				if not await _undo(n.part):
					return
			"pull":
				if not await _off(n.part):
					return
			"fill":
				ok(await take("fluid:" + n.fluid), "the %s from the tools" % n.fluid)
			"drop":
				await press(JOY_BUTTON_A)
				await sec(0.6)
			"buy_part":
				ok(n.part == "valve_cover_gasket", "it is the gasket that has to be bought: %s" % n.part)
				var cash: float = game.g.cash
				await _tap(KEY_N)
				await until(func() -> bool: return has("parts_catalog"), "the store, from the engine", 5)
				await sec(0.4)
				await shot("guide_store")
				await _pick_part("part part:" + n.part)
				await choose("buy new")
				await sec(0.4)
				ok(game.g.cash < cash, "bought for %.0f" % (cash - game.g.cash))
				await _tap(KEY_ESCAPE)
				await sec(0.5)
				ok(w.active and w.is_processing(), "and back at the engine")
			"take", "fit", "tighten":
				if not await _on(n.part):
					return
			_:
				ok(false, "no idea how to do: %s" % said)
				return
	ok(false, "done in 200 steps")

## Works on the paint until the lesson is content.
func _paint(car: Car, tool: String, what: String) -> void:
	await walk(car.to_global(Vector3(-1.6, 0, 0.3)), 0.4)
	if Guide.simple() and tool != "wash":
		await until(func() -> bool: return main.shop.bodywork.tool == tool, "the %s comes by itself" % tool, 5)
	else:
		ok(await take("body:" + tool), "the %s is in the tools" % tool)
	await sec(0.3)
	ok(main.shop.bodywork.tool == tool, "and in your hand")
	await press(JOY_BUTTON_DPAD_UP)
	await sec(0.4)
	if has("toolbox"):
		ok(main.stack.top().data.tools.size() <= 2, "nothing else is offered: %s" % [main.stack.top().data.tools.map(func(x: Dictionary) -> String: return x.id)])
		await _tap(KEY_ESCAPE)
		await sec(0.3)
	var until_ := Time.get_ticks_msec() + 200000
	var k := 0
	while t().id == tool and t()._tick <= 0.0 and Time.get_ticks_msec() < until_:
		var at: Vector3 = main.shop.bodywork.spot
		if not at.is_finite(): # nothing is shown: along the side of the car, a little higher every time round
			at = car.to_global(Vector3(-0.75, 0.35 + fposmod(floorf(k * 0.07) * 0.13, 0.55), lerpf(-1.3, 1.3, fposmod(k * 0.07, 1.0))))
		var l := car.to_local(at)
		var side := Vector3(l.x, 0, l.z)
		var half: Vector3 = car.size * 0.5
		var out: Vector3 = car.global_basis.inverse() * main.shop.bodywork.spot_out
		if absf(out.x) > absf(out.z) if Vector2(out.x, out.z).length() > 0.5 else half.x - absf(l.x) < half.z - absf(l.z):
			side = Vector3((half.x + 0.75) * (-1.0 if l.x < 0.0 else 1.0), 0, clampf(l.z, -half.z, half.z))
		else:
			side = Vector3(clampf(l.x, -half.x, half.x), 0, (half.z + 0.75) * (-1.0 if l.z < 0.0 else 1.0))
		await walk(car.to_global(side), 0.4)
		await aim(at, 0.02, 1.0)
		if k % 5 == 0 and what:
			var cam: Camera3D = main.player.cam
			var h: Dictionary = car.surface.hit(cam.global_position, -cam.global_basis.z, 3.0)
			print("      aim off by %s, the eye at %s, the ray meets %s, normal %s, far %.2f" % [off(at), car.to_local(cam.global_position).snapped(Vector3.ONE * 0.01), car.to_local(h.position).snapped(Vector3.ONE * 0.01) if h else "nothing", h.normal.snapped(Vector3.ONE * 0.1) if h else "", cam.global_position.distance_to(h.position) if h else 0.0])
		stick(JOY_AXIS_TRIGGER_RIGHT, 1.0)
		for j in 18:
			turn_to(Vector2(0.09 if j % 6 < 3 else -0.09, 0.02 if j < 9 else -0.02))
			await sec(0.05)
		if k % 5 == 0 and what:
			print("      %s %d: %s %.4f, spot %s looks %s, I stand at %s, rubbed %.2f, given up %d" % [tool, k, what, car.car.body.metrics.get(what, 0.0), l.snapped(Vector3.ONE * 0.01), main.shop.bodywork.spot_out.snapped(Vector3.ONE * 0.1), car.to_local(main.player.global_position).snapped(Vector3.ONE * 0.01), main.shop.bodywork._rubbed, car.surface.given_up.get(tool, []).size()])
		still()
		await sec(0.25)
		k += 1
	print("      %s: %d strokes, %s left %.3f" % [tool, k, what, car.car.body.metrics.get(what, 0.0) if what else 0.0])

## Free play: the money bought a tool, and everything is still there after loading.
func _after() -> void:
	print("- after the first flip")
	var g: Dictionary = game.g
	ok(g.stats.sold == 1 and main.tutorial != null and not main.tutorial.on, "one car sold, the lesson is over")
	await _tap(KEY_H)
	await sec(0.4)
	await shot("after_hint")
	await _in()
	await go_use("filing_cabinet")
	await until(func() -> bool: return has("upgrades"), "the catalog", 5)
	await sec(0.4)
	var cash: float = g.cash
	await choose("body:dent")
	await sec(0.6)
	ok(Toolkit.has("dent") and g.cash == cash - 85, "a dent puller for 85")
	ok(has("handbook"), "with a page on how to use it")
	await shot("after_lesson")
	await _tap(KEY_ESCAPE)
	await sec(0.4)
	if has("upgrades"):
		await _tap(KEY_ESCAPE)
	await until(free_hands, "hands free again", 5)
	ok(absf(game.extra.book.rows[-1].balance - g.cash) < 0.01 and game.extra.book.rows[-1].amount == -85.0, "the books have it: %s" % game.extra.book.rows[-1])
	var sum := 1500.0
	for r: Dictionary in game.extra.book.rows:
		sum += float(r.amount)
	ok(absf(sum - g.cash) < 0.01, "every line since the first day adds up to what you have (%.2f, %.2f)" % [sum, g.cash])
	main.shop.remember()
	ok(game.save(), "saved")
	var id: String = game.id
	var now: float = g.cash
	await main._start(func() -> bool: return game.load_career(id))
	await until(free_hands, "loaded", 40)
	# The engine reads one number in eight back with its last digit changed. That is a trillionth of a dollar, and it does not add up.
	ok(absf(game.g.cash - now) < 0.0001, "the money is as it was (%s, %s)" % [game.g.cash, now])
	ok(Toolkit.has("dent") and game.g.stats.sold == 1, "and so are tools and sales: %s, %s sold" % [Toolkit.body(), game.g.stats.sold])
	ok(main.tutorial == null, "and the first flip does not begin again")

## From the pause menu once more, in a practice garage. Your own is not touched.
func _practice() -> void:
	print("- the first flip again, from the pause menu")
	var id: String = game.id
	var cash: float = game.g.cash
	var saves: int = get_node("/root/Saves").list().size()
	await _tap(KEY_ESCAPE)
	await until(func() -> bool: return has("pause"), "the menu", 5)
	await sec(0.4)
	await choose("tutorial")
	await until(func() -> bool: return asked() != null, "are you sure", 5)
	await sec(0.3)
	await choose("yes")
	await until(func() -> bool: return game.practice != "" and free_hands(), "the practice garage", 40)
	ok(t() != null and t().on and t().id == "look" and game.g.cash == 1500.0 and game.g.cars.is_empty(), "a garage of its own, from the first step")
	game.g.cash = 3.0
	game.save()
	ok(get_node("/root/Saves").list().size() == saves, "and nothing of it is saved")
	await _tap(KEY_ESCAPE)
	await until(func() -> bool: return has("pause"), "the menu", 5)
	await sec(0.4)
	await shot("practice_pause")
	await choose("tutorial")
	await until(func() -> bool: return asked() != null, "back?", 5)
	await sec(0.3)
	await choose("yes")
	await until(func() -> bool: return game.practice == "" and main.tutorial == null and free_hands(), "home again", 40)
	ok(game.id == id and game.g.cash == cash, "your own garage, with what you had: %.0f" % game.g.cash)
	# left in the middle and loaded again
	await main._start(func() -> bool:
		game.new_career("Halfway", {"tutorial": true})
		return true)
	await until(free_hands, "a new garage", 40)
	t()._go("tools")
	game.save()
	id = game.id
	await main._start(func() -> bool: return game.load_career(id))
	await until(free_hands, "loaded", 40)
	ok(t() != null and t().on and t().id == "tools", "a lesson left in the middle goes on where it was: %s" % [t().id if t() else "gone"])
