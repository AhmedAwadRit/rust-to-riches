extends "res://tests/play/pad_steps.gd"
## What happens between the repairs, with nothing but keys, or a controller: somebody orders a car, the auction, angry letters, nights, Rico across the road,
## the engine out on the hoist, and coming back to a saved career. Only what the days would bring by themselves is put there by hand.

func todo() -> Array:
	return ["order", "auction", "rico", "letters", "nights", "hoist", "paint", "saves", "closed"]

func _menus() -> void:
	await press(JOY_BUTTON_A if main.stack.top().data.get("intro", false) else JOY_BUTTON_DPAD_DOWN)
	await sec(0.8)
	get_node("/root/Settings").set_value("gameplay", "taught", true) # the first flip has its own run, first_flip.gd
	await choose("new_career")
	await until(func() -> bool: return has("new_career"), "the new career", 5)
	await sec(0.5)
	await choose("suggest")
	await choose("start")
	await until(free_hands, "walking in the garage", 60)

func _empty() -> void:
	for c: Dictionary in game.g.cars.duplicate():
		game.g.cars.erase(c)
	main.shop.place_cars()

## Into the office, or out of it.
func _door() -> void:
	if absf(thing("door").rotation.y) < 1.0:
		await go_use("door")
		await sec(1.5)

## Bed, or home: the day is over. Letters are answered with `letter`.
func _sleep(letter := "refuse") -> void:
	var day: int = game.g.day
	if not await go_use("personnel_door"):
		return
	await until(func() -> bool: return asked() != null or game.g.day > day, "closing up", 10)
	if asked():
		await sec(0.4)
		await choose("yes")
	await until(func() -> bool: return game.g.day > day and (free_hands() or has("letter") or has("game_over")), "the next morning", 40)
	for i in 6:
		if not has("letter"):
			break
		await sec(0.5)
		await choose(letter if game.g.mail else "done")
		await sec(0.5)

func _order() -> void:
	print("- an order")
	var g: Dictionary = game.g
	g.cash += 5000
	var o: Variant
	for i in 40:
		o = SimGame.with_rng(g, func(r: SimRng) -> Variant: return SimOrders.new_order(g, r))
		if o:
			break
	if not g.orders.has(o):
		g.orders.append(o)
	await _door()
	if not await go_use("phone") or not await until(func() -> bool: return has("orders"), "the orders on the phone", 5):
		return
	await all_in_reach()
	await shot("days_orders")
	await choose("take " + o.id)
	await sec(0.4)
	ok(o.taken, "the order is taken")
	await all_in_reach("an order you took")
	await press(JOY_BUTTON_B)
	await until(free_hands, "putting the phone down", 5)
	_empty()
	var c := _give(o.model, 1.0, 21)
	g.used = 0.0
	await go_use("phone")
	await until(func() -> bool: return has("orders"), "the orders again", 5)
	await sec(0.4)
	await choose("deliver %s %s" % [o.id, c.id])
	if await until(func() -> bool: return asked() != null, "are you sure", 5):
		await sec(0.4)
		await choose("yes")
	await until(func() -> bool: return has("sale_summary") or asked() != null, "what they say", 60)
	await sec(0.5)
	await shot("days_delivered")
	await all_in_reach("what they say to the car")
	await choose("done" if has("sale_summary") and asked() == null else "yes")
	await until(free_hands, "hands free after the order", 30)
	ok(not g.orders.has(o) or not has("orders"), "the order is dealt with")

func _auction() -> void:
	print("- the auction")
	var g: Dictionary = game.g
	_empty()
	g.cash = 30000.0
	for i in 14:
		if g.auction:
			break
		await main.shop.end_day()
		while has("letter"):
			await act("letter", "later")
		await until(free_hands, "the morning", 20)
	if g.auction == null:
		ok(false, "an auction within two weeks")
		return
	await _door()
	if not await go_use("computer"):
		return
	await until(func() -> bool: return has("computer"), "the computer", 5)
	await all_in_reach("the computer on the day of an auction")
	await shot("days_computer")
	await choose("auction")
	if not await until(func() -> bool: return main.trip != null and has("auction"), "the auction yard", 40):
		return
	await all_in_reach("looking at the lots")
	await shot("days_yard")
	var day: Node = main.trip
	await choose("inspect " + g.auction.lots[0].id)
	if Guide.simple(): # one click, and it is looked over
		var c: Car = day.cars[0]
		await sec(5.0)
		await shot("days_looking")
		ok(await until(func() -> bool: return has("auction"), "the list again", 40), "back at the list")
		ok(Guide.LOOKS.all(func(x: String) -> bool: return c.car.known.checks.has(x)), "all of it looked at: %s" % [c.car.known.checks])
		await sec(0.5)
		await shot("days_looked")
		# Enough of the next one halfway, and then the hint key goes on with it.
		c = day.cars[1]
		await choose("inspect " + g.auction.lots[1].id)
		await sec(4.0)
		key(KEY_ESCAPE, true)
		await frames(3)
		key(KEY_ESCAPE, false)
		if await until(free_hands, "walking round the yard", 8):
			ok(day.nearest() == c, "still beside it")
			key(KEY_H, true)
			await frames(3)
			key(KEY_H, false)
			ok(await until(func() -> bool: return has("auction"), "the list after the hint key", 45), "back at the list")
			ok(Guide.LOOKS.all(func(x: String) -> bool: return c.car.known.checks.has(x)), "the hint key looks at all of it: %s" % [c.car.known.checks])
		for i in [2, 3]:
			await choose("inspect " + g.auction.lots[i].id)
			await sec(1.0)
			ok(await until(func() -> bool: return has("auction"), "the list again", 40), "back at the list")
		await sec(0.5)
		await shot("days_looked_all")
	elif await until(free_hands, "walking round the yard", 5):
		var car: Car = day.cars[0]
		var left: float = g.auction.left
		await _look(car, "engine", before_the_engine(car), car.spots.engine, "hood")
		ok(g.auction.left == left, "a look costs no minutes")
		await _look(car, "wheel_fl", Vector3(-1.45, 0, car.spots.wheel_fl.z), car.spots.wheel_fl, "wheels")
		await go_use_node(day.caller)
		await until(func() -> bool: return has("auction"), "the list again, from the one who sells", 5)
	var lots: Array = g.auction.lots.duplicate()
	lots.sort_custom(func(x: Dictionary, y: Dictionary) -> bool: return x.start < y.start)
	for i in 4:
		var id: String = lots[i].id
		await choose("start " + id)
		if not await until(func() -> bool: return not day.a.is_empty(), "lot %d on the block" % (i + 1), 10):
			return
		if i == 0:
			await all_in_reach("bidding")
			await shot("days_bidding")
		var mine := 0
		var stays := true
		var t := Time.get_ticks_msec()
		while day.over.is_empty() and Time.get_ticks_msec() - t < 240000:
			if i == 0 and day.a.get("high") != "you" and SimAuction.next_price(day.a) < 25000 and SimGame.has_room(g):
				var price: float = day.a.price
				await choose("bid")
				await frames(3)
				if day.a.get("high") == "you" or day.a.get("price", 0.0) > price:
					mine += 1
				await sec(0.3)
				if not keys and day.over.is_empty() and day.a.get("high") == "you":
					stays = stays and key_of(lit()) == "bid"
			elif i > 0 and not day.a.get("pass", false):
				await choose("pass")
				await sec(0.3)
				ok(day.a.get("pass", false) or not day.over.is_empty(), "letting it go")
			await sec(0.2)
		ok(not day.over.is_empty(), "lot %d went for %s to %s, %d bids of yours arrived" % [i + 1, day.over.get("price"), day.over.get("to"), mine])
		if i == 0:
			ok(mine > 0, "bidding works")
			ok(stays, "and the light stays on the bid while you have it")
		await sec(0.4)
		await shot("days_hammer_%d" % (i + 1))
		if i == 0:
			await all_in_reach("after the hammer")
		await choose("next")
		await sec(0.6)
	await until(func() -> bool: return main.trip == null and free_hands(), "home from the auction", 40)
	ok(main.shop.cars.size() == g.cars.size() and g.cars.size() > 0, "what you won is at home (%d)" % g.cars.size())

## The same as go_use, for one of several people.
func go_use_node(n: Node3D) -> bool:
	var p := middle(n)
	await walk(p, 1.6, n)
	for i in 14:
		if await aim(p + [Vector3.ZERO, Vector3.UP * 0.15, Vector3.DOWN * 0.2, Vector3.UP * 0.3][i % 4]) and main.player.looking_at == n:
			await press(JOY_BUTTON_A)
			return true
		stick(JOY_AXIS_LEFT_X, 1.0 if i % 2 else -1.0)
		await sec(0.12 * (i + 1))
		still()
	ok(false, "getting %s in view, looking at %s" % [n.get_meta("label", n.name), main.player.looking_at])
	return false

func _rico() -> void:
	print("- Rico's lot")
	var g: Dictionary = game.g
	_empty()
	g.cash = 20000.0
	g.used = 0.0
	SimGame.with_rng(g, func(r: SimRng) -> void: SimRival.take_in(g, r, SimCar.create(SimRng.make(8), "sedan", "rico_a", 0.6), 900, false))
	main.shop.rico.refresh()
	var l: Dictionary = g.rival.lot[-1]
	await _door()
	if not await go_use("computer"):
		return
	await until(func() -> bool: return has("computer"), "the computer", 5)
	await sec(0.4)
	await choose("ad " + l.id)
	if not await until(func() -> bool: return main.trip != null and free_hands(), "across the road", 40):
		return
	await shot("days_rico")
	var v: Node = main.trip
	if await go_use("ride") and await until(func() -> bool: return asked() != null, "going home without a word", 5):
		await all_in_reach("going home")
		await choose("no")
		await until(free_hands, "staying", 5)
	await go_use_node(v.who)
	if not await until(func() -> bool: return has("negotiation"), "talking to Rico", 10):
		return
	await all_in_reach("talking to Rico")
	await shot("days_rico_talk")
	var h: Dictionary = v.talk.h
	var said: String = h.line
	await choose("silence")
	await sec(2.0)
	ok(h.over != null or h.line != said, "silence gets an answer: %s" % h.line)
	if h.over == null:
		await choose("walk")
		await until(func() -> bool: return h.over != null, "walking away", 5)
	await sec(0.6)
	await shot("days_rico_left")
	await choose("done")
	await until(func() -> bool: return main.trip == null and free_hands(), "home from Rico", 40)
	ok(g.cars.is_empty(), "you walked away, and nothing was bought")

func _letters() -> void:
	print("- letters")
	var g: Dictionary = game.g
	g.cash = 5000.0
	for a: Array in [["k98", "Ada Finch", "pay"], ["k99", "Bo Lund", "refuse"]]:
		g.mail.append({"id": a[0], "day": g.day, "name": a[1], "car": "test car", "fault": "knock", "label": "Knocking from below", "knew": true, "refund": 400})
	var day: int = g.day
	await go_use("personnel_door")
	await until(func() -> bool: return asked() != null or g.day > day, "closing up", 10)
	if asked():
		await sec(0.4)
		await choose("yes")
	if not await until(func() -> bool: return has("letter"), "a letter in the morning", 40):
		return
	await all_in_reach("an angry letter")
	await shot("days_letter")
	await press(JOY_BUTTON_B)
	await sec(0.4)
	await until(free_hands, "a letter can wait", 5)
	await _door()
	await go_use("computer")
	await until(func() -> bool: return has("computer"), "the computer", 5)
	await sec(0.4)
	await choose("tab mail")
	await sec(0.5)
	await all_in_reach("the messages")
	await shot("days_mail")
	var cash: float = g.cash
	await choose("mail k98")
	await sec(0.3)
	await choose("refund k98")
	await sec(0.6)
	ok(g.cash < cash and not g.mail.any(func(m: Dictionary) -> bool: return m.id == "k98"), "one gets the money back")
	var rep: float = g.rep
	await choose("mail k99")
	await sec(0.3)
	await choose("refuse k99")
	await sec(0.8)
	ok(g.rep < rep and not g.mail.any(func(m: Dictionary) -> bool: return m.id == "k99"), "the other one does not, and that costs your name")
	for i in 4:
		if has("letter"):
			await shot("days_court")
			await choose("done")
			await sec(0.5)
	if has("computer"):
		await press(JOY_BUTTON_B)
	await until(free_hands, "hands free after the mail", 10)

func _nights() -> void:
	print("- three nights")
	var g: Dictionary = game.g
	if g.cars.is_empty():
		_give("pico", 0.5, 33)
	var d: int = g.day
	for i in 3:
		await _sleep()
	ok(g.day == d + 3 and free_hands(), "day %d" % g.day)

func _hoist() -> void:
	print("- the engine on the hoist")
	_empty()
	_give("pico", 0.9)
	await sec(0.5)
	var car: Car = await _equipped()
	car.add_engine()
	car.asm.state.raised = "jack_stands"
	for i in 60: # whoever wants it out has taken all this off before
		var left: Array = car.asm.can_hoist().parts
		if left.is_empty():
			break
		for p: String in left:
			for q: String in car.asm.before(p) + [p]:
				for f: String in car.asm.bolts_in(q):
					car.asm.fs(f).merge({"turn": 0.0, "tight": 0.0}, true)
				if car.asm.can_remove(q).ok:
					car.asm.remove(q)
	car.asm.state.raised = ""
	ok(car.asm.can_hoist().ok, "nothing holds the engine any more: %s" % car.asm.can_hoist().why)
	var l: Lifting = main.shop.lifting
	for way_: String in ["out", "in"]:
		await walk(car.to_global(Vector3(-1.7, 0, -0.6)), 0.5)
		if not await take("lift:" + way_):
			return
		if not await until(func() -> bool: return l.doing != Lifting.Doing.NOTHING, "the hoist rolls up", 10):
			return
		await sec(1.5)
		var half := [false]
		await follow(l, l._hoist_next, func() -> bool:
			if not half[0] and l._hooked and l._path > 0.4:
				half[0] = true
				shot("days_hoist_" + way_)
			return l.doing == Lifting.Doing.NOTHING, 120)
		await until(free_hands, "hands free after the hoist", 15)
		ok(car.asm.state.get("engine_out", false) == (way_ == "out"), "the engine is %s" % ("on its stand" if way_ == "out" else "back between its mounts"))
		await sec(0.5)
		await shot("days_engine_" + way_)

## From rust to paint on one side of a car. The graphics card works this out, so without a window there is nothing to do.
func _paint() -> void:
	if DisplayServer.get_name() == "headless":
		return
	print("- the bodywork")
	Toolkit.give(["polish"]) # a new garage has none
	game.g.cash = 5000.0
	game.g.used = 0.0
	_empty()
	_give("sedan", 0.1, 12)
	await sec(1.0)
	var car := first_car()
	await walk(car.to_global(Vector3(-1.6, 0, 0.3)), 0.4)
	for t: String in ["wash", "grind", "fill", "sand", "prime", "spray", "polish"]:
		if not await take("body:" + t):
			continue
		ok(main.shop.bodywork.tool == t, "%s in your hand, not %s" % [t, main.shop.bodywork.tool])
		await aim(car.to_global(Vector3(-0.8, 0.55, 0.3)))
		var before: float = car.surface.left(t)
		var bare: float = car.surface.left("prime")
		var gloss: float = car.surface.finish_quality().gloss
		var on := false
		stick(JOY_AXIS_TRIGGER_RIGHT, 1.0)
		for k in 10:
			for j in 24:
				var way_ := Vector2(1.0 if k % 2 else -1.0, 0.0 if j else (0.8 if k % 4 < 2 else -0.8))
				if keys:
					move_mouse(Vector2(get_tree().root.size) * 0.5, way_ * Vector2(8, 40))
				else:
					stick(JOY_AXIS_RIGHT_X, way_.x * 0.5)
					stick(JOY_AXIS_RIGHT_Y, way_.y)
				await sec(0.05)
				on = on or main.shop.bodywork._on
				if k == 1 and j == 12:
					await shot("days_paint_%s_at_it" % t)
		still()
		await sec(0.6)
		var after: float = car.surface.left(t)
		ok(on and not main.shop.bodywork._on, "%s works while you hold it" % t)
		if t == "grind": # there is no rust on this door, but where the paint is gone now the metal wants primer
			ok(car.surface.left("prime") > bare, "bare metal: %.1f %%, it was %.1f %%" % [car.surface.left("prime"), bare])
		elif t in ["wash", "prime", "spray"]:
			ok(after < before, "%s: %.1f %% was left to do, now %.1f %%" % [t, before, after])
		elif t == "polish":
			ok(car.surface.finish_quality().gloss > gloss, "it shines more (%.3f to %.3f)" % [gloss, car.surface.finish_quality().gloss])
		await shot("days_paint_" + t)
	await press(JOY_BUTTON_DPAD_UP)
	await sec(0.4)
	await press(JOY_BUTTON_B)
	await sec(0.3)

func _saves() -> void:
	print("- saving and loading")
	var g: Dictionary = game.g
	await press(JOY_BUTTON_START)
	if not await until(func() -> bool: return has("pause"), "the break", 5):
		return
	await sec(0.4)
	await choose("save")
	await sec(0.5)
	var id: String = game.id
	await choose("title")
	await until(func() -> bool: return main.mode == 1, "back at the title", 40)
	await sec(1.0)
	var file: Dictionary = get_node("/root/Saves").list()[0]
	ok(not file.is_empty(), "there is a career to go on with")
	await choose("continue")
	if not await until(func() -> bool: return main.mode == 2 and free_hands(), "the career again", 40):
		return
	ok(game.id == id and game.g.day == g.day and is_equal_approx(game.g.cash, g.cash) and game.g.cars.size() == g.cars.size(), "the same career, day, money and cars: %s" % [[id, game.id, g.day, game.g.day, g.cash, game.g.cash, g.cars.size(), game.g.cars.size()]])
	await sec(0.5)
	await press(JOY_BUTTON_START)
	await until(func() -> bool: return has("pause"), "the break again", 5)
	await sec(0.4)
	await choose("load_career")
	await until(func() -> bool: return has("load_career"), "the careers", 5)
	await all_in_reach("the careers")
	await shot("days_careers")
	await press(JOY_BUTTON_B)
	await sec(0.4)
	ok(has("pause"), "and back")
	await press(JOY_BUTTON_B)
	await until(free_hands, "on with it", 5)
	get_node("/root/Saves").remove(id)

## The hard way: no helping hand, no money, no car. It ends, and with the hand turned on the same garage opens again.
func _closed() -> void:
	print("- the locks are changed")
	var s: Node = get_node("/root/Settings")
	s.set_value("gameplay", "helping_hand", false)
	_empty()
	var g: Dictionary = game.g
	g.day = SimGame.RENT_EVERY * 3
	g.cash = 5.0
	g.mail = []
	g.orders = []
	g.visits = []
	await _sleep()
	ok(has("game_over"), "the landlord changed the locks")
	if not has("game_over"):
		return
	await sec(0.6)
	await shot("days_closed")
	var id: String = game.id
	await choose("title")
	await until(func() -> bool: return main.mode == 1, "back at the title", 40)
	s.set_value("gameplay", "helping_hand", true)
	await sec(1.0)
	await choose("continue")
	if not await until(func() -> bool: return main.mode == 2 and asked() != null, "somebody left a car", 60):
		await shot("days_closed_stuck")
		return
	await sec(0.6)
	await shot("days_open_again")
	await choose("yes")
	await until(free_hands, "on with it", 10)
	ok(game.id == id and game.g.over == null and game.g.cars.size() == 1 and main.shop.cars.size() == 1 and game.g.cash >= Lifeline.UNDER_THE_SEAT, "the same garage, with a car in it and %d in cash" % game.g.cash)
	await sec(1.0)
	await shot("days_open_hands")
	get_node("/root/Saves").remove(id)
