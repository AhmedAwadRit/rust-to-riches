extends "res://tests/play/career_steps.gd"
## Plays a career with no idea of its own: it asks what to do next (Guide.home, the H key) and does that. Where the hint leaves something open it does
## what a beginner would: the cheapest ad it can pay for. Repairs are done in one go, `fix.gd` does them by hand.
## It ends with what such a player has after so many days, which hints cost money, and where they went round in circles.

var days := 20
var seed_ := 7
var _said := {}
var _circles: Array[String] = []
var _bad_work: Array[String] = []

func _go() -> void:
	for x: String in OS.get_cmdline_user_args():
		if x.begins_with("days="):
			days = int(x.trim_prefix("days="))
		elif x.begins_with("seed="):
			seed_ = int(x.trim_prefix("seed="))
	Engine.time_scale = 6.0
	get_node("/root/Saves").set("folder", "user://test_saves_told_%d" % OS.get_process_id())
	main = (load(MAIN) as PackedScene).instantiate()
	get_tree().root.add_child(main)
	get_tree().current_scene = main
	game = get_node("/root/Game")
	await until(func() -> bool: return main.mode == 1, "the title", 240)
	await act("title", "new_career")
	await act("new_career", "start", {"name": "As told", "seed": seed_, "tutorial": false})
	await until(free_hands, "walking in the garage", 60)
	Toolkit.give(Toolkit.KIT)
	await _live()
	var g: Dictionary = game.g
	print("told: day %d, cash %d, worth %d, sold %d, profit %d, name %d, %s" % [g.day, g.cash, SimGame.net_worth(g), g.stats.sold, g.stats.profit, g.rep, "BROKE" if g.over else "in business"])
	ok(g.over != "broke", "a beginner who does what H says is still in business after %d days" % days)
	ok(_circles.is_empty(), "no hint leads round in circles %s" % [_circles])
	ok(_bad_work.is_empty(), "no hint asks for work that costs more than it brings %s" % [_bad_work])
	print("career: %d good, %d bad" % [good, bad.size()])
	get_tree().quit(1 if bad else 0)

func _live() -> void:
	var g: Dictionary = game.g
	var n_ := 0
	while g.day <= days and not g.over and n_ < days * 40:
		n_ += 1
		await until(func() -> bool: return free_hands() and not main.shop.busy, "free hands", 60)
		var n := Guide.home(main.shop)
		var c: Car = n.get("car")
		var key := "%d %s %s %s %s" % [g.day, n.do, n.say, n.get("fault", ""), c.car.id if c else ""]
		_said[key] = _said.get(key, 0) + 1
		print("  day %d %s  $%d  [%s] %s | %s" % [g.day, Facts.clock_text(g), g.cash, n.do, n.say, n.get("how", "")])
		if _said[key] > 3:
			_circles.append(n.say)
			await _sleep()
			continue
		await _do(n, c)

func _do(n: Dictionary, c: Car) -> void:
	var g: Dictionary = game.g
	match n.do:
		"meet": await _meet(n)
		"ads": await _buy(n)
		"night":
			if "one more bay" in n.how and g.cash > SimGame.BAYS[g.bay + 1].price * 2.5:
				use("catalog")
				await act("upgrades", "bay")
				main.stack.close_all()
				main.hands(true)
			else:
				await _sleep()
		"sell": await _list(c)
		"check", "try":
			game.untimed(func() -> Dictionary: return SimGame.check_own(g, c.car, n.check))
		"body":
			var l := _line(c, ["wash"] if n.tool == "wash" else ["dents"] if n.tool == "dent" else ["body"])
			_judge(n, c, l)
			if n.tool == "dent":
				c.car.body.dents = []
			else:
				main.shop.bodywork._take(c)
				if n.has("hidden"):
					_bare(c.surface.maps)
				c.surface.finish(n.tool, 100.0, n.tool != "spray" or n.has("all"))
				c.car.body.metrics = c.surface.measure()
		"buy_tool":
			var t := Toolkit.item(n.buy)
			if g.cash >= t.price * 1.5:
				use("catalog")
				var id: String = n.buy if SimFaults.TOOLS.has(n.buy) else "body:" + n.buy if Toolkit.BUY.has(n.buy) else "hand:" + n.buy
				await act("upgrades", "buy", {"id": id})
				main.stack.close_all()
				main.hands(true)
			else:
				await _list(c)
		"buy_part", "engine":
			if n.get("fault", "") == "":
				ok(false, "knowing what to do with: " + n.say)
				await _sleep()
				return
			_judge(n, c, _line(c, [n.fault]))
			var cost := SimCar.part_cost(c.car, n.fault, "new")
			if cost > g.cash:
				print("       cannot pay %d for it" % cost)
				await _list(c)
				return
			main.shop.repair.job(c, n.fault, "new")
		"deliver": await _hand_over(n)
		"magnet": SimPlay.magnet_done(c.car)
		"order":
			use("phone")
			for o: Dictionary in SimOrders.offers(g):
				await act("orders", "take", {"id": o.id})
				print("       took the order of %s for a %s" % [o.name, o.model])
			main.stack.close_all()
			main.hands(true)
		"letter":
			SimGame.answer_comeback(g, g.mail[0].id, true)
		"auction": await _bid()
		_: ok(false, "a hint nobody can follow: %s" % n)

func _line(c: Car, ids: Array) -> Dictionary:
	for l: Dictionary in SimPlay.work_left(game.g, c.car).lines:
		if l.id in ids:
			return l
	return {}

## Work that costs more than a buyer gives for it.
func _judge(n: Dictionary, c: Car, l: Dictionary) -> void:
	var cost: float = l.get("cost", SimCar.part_cost(c.car, n.fault, "new") if n.has("fault") else 0.0)
	var gain: float = SimPlay.worth(game.g, c.car, n.fault).gain if n.has("fault") else l.get("gain", 0.0)
	if cost > gain + 1.0:
		_bad_work.append("%s %s: %d for %d" % [Facts.short_name(c.car), n.get("fault", n.get("tool", "")), cost, gain])

func _sleep() -> void:
	await main.shop.end_day()
	while has("letter"):
		await act("letter", "later", {"id": main.stack.find_screen("letter").data.get("id", "")})
		main.stack.close_all()
		main.hands(true)

func _list(c: Car) -> void:
	main.shop.focus = c
	var s := Facts.sell(c.car)
	main.shop.clipboard(c)
	await act("clipboard", "sell")
	await act("sell", "list", {"price": s.price, "told": s.told})
	if asked():
		answer(true)
	await until(free_hands, "moving it outside")

func _meet(_n: Dictionary) -> void:
	var g: Dictionary = game.g
	main.shop.people.meet(g.visits[0].id)
	if not await until(func() -> bool: return has("negotiation"), "the buyer has looked around", 90):
		return
	var h: Dictionary = main.shop.people.talk.h
	var car: Dictionary = SimMath.by_id(g.cars, h.get("carId", "")) if h.get("carId") else {}
	var i := 0
	while not h.over and i < 14:
		if h.raised:
			await act("negotiation", "reply", {"how": "own"})
		else:
			await act("negotiation", "offer", {"price": h.theirs if i > 2 else h.sticker})
		i += 1
	await act("negotiation", "done")
	if h.over == "deal":
		await until(func() -> bool: return has("sale_summary"), "the summary", 60)
		var d: Dictionary = main.stack.find_screen("sale_summary").data
		print("       SOLD %s for %d: paid %d, spent %d, profit %d" % [d.car, d.price, d.paid, d.parts, d.profit])
		await act("sale_summary", "done")

func _buy(n: Dictionary) -> void:
	var g: Dictionary = game.g
	var can: Array = Facts.ads(g).filter(func(a: Dictionary) -> bool: return a.why == "" and not a.rico and a.ask * 0.85 <= g.cash and not _said.has("gone " + a.id))
	if n.has("ad"):
		can = can.filter(func(a: Dictionary) -> bool: return a.id == n.ad)
	if can.is_empty():
		print("       nothing to go and see")
		await _sleep()
		return
	can.sort_custom(func(x: Dictionary, y: Dictionary) -> bool: return x.ask < y.ask)
	_said["gone " + can[0].id] = true
	use("computer")
	await act("computer", "visit", {"id": can[0].id})
	if not await until(func() -> bool: return main.trip != null and free_hands(), "arriving at the seller's", 60):
		return
	var v: Node = main.trip
	for i in 12:
		var q := Guide.visit(v)
		if q.do != "check":
			break
		SimGame.check_listing(g, v.l, q.check)
	if Guide.visit(v).do == "leave":
		print("       %s, asked %d: left it there, worth %d at most" % [SimModels.label(v.l.car), v.l.ask, SimPlay.break_even(g, v.l.car)])
		v.leave()
		await until(func() -> bool: return main.trip == null and free_hands(), "driving home without it", 60)
		return
	v.clipboard(v.car)
	await act("clipboard", "talk")
	var h: Dictionary = v.talk.h
	for c: Dictionary in SimPlay.cards(g, v.car.car).slice(0, 2):
		if not h.over:
			await act("negotiation", "card", {"id": c.id})
	if not h.over:
		await act("negotiation", "silence")
	var i := 0
	while not h.over and i < 12:
		await act("negotiation", "offer", {"price": minf(h.theirs, g.cash) if i > 1 else SimPlay.first_offer(h) * 1.15})
		i += 1
	print("       %s, asked %d: %s %s" % [SimModels.label(v.l.car), v.l.ask, h.over, h.get("price", "")])
	await act("negotiation", "done")
	await until(func() -> bool:
		if asked():
			asked().do("yes")
		return main.trip == null and free_hands() and asked() == null, "driving home", 60)

## The grinder goes through the paint wherever there is rust under it.
func _bare(m: BodyCpu) -> void:
	for i in m.at.size():
		if m.ch[BodyCpu.RUST][i] > BodyCpu.SHOW and m.covered(i):
			m._give(i, {BodyCpu.OLD: 0.0, BodyCpu.COAT: 0.0, BodyCpu.PRIMER: 0.0, BodyCpu.FILLER: 0.0})

## To the auction: a look at every car there, and bids up to half of what such a car is worth in good order.
func _bid() -> void:
	var g: Dictionary = game.g
	use("computer")
	await act("computer", "auction")
	if not await until(func() -> bool: return main.trip != null and has("auction"), "the auction yard", 60):
		return
	var day_: Node = main.trip
	for lot: Dictionary in g.auction.lots:
		if not SimGame.has_room(g):
			break
		var most: float = minf(g.cash * 0.8, SimCar.clean_value(lot.car) * 0.5)
		await act("auction", "start", {"id": lot.id})
		var t := Time.get_ticks_msec()
		while not day_.over and Time.get_ticks_msec() - t < 60000:
			if day_.a and day_.a.high != "you" and SimAuction.next_price(day_.a) < most:
				await act("auction", "bid")
			elif day_.a and day_.a.high != "you" and not day_.a.get("pass", false):
				await act("auction", "pass")
			await sec(0.3)
		print("       %s went for %s to %s" % [SimModels.label(lot.car), day_.over.get("price"), day_.over.get("to")])
		await act("auction", "next")
	if main.trip:
		await act("auction", "leave")
	await until(func() -> bool:
		if asked():
			asked().do("yes")
		return main.trip == null and free_hands() and asked() == null, "back home", 60)

func _hand_over(n: Dictionary) -> void:
	main._on_action("orders", "deliver", {"id": n.order, "car": n.car.car.id})
	await sec(0.3)
	if asked():
		answer(true)
	await until(func() -> bool: return has("sale_summary") or asked() != null, "their answer", 60)
	if has("sale_summary"):
		var d: Dictionary = main.stack.find_screen("sale_summary").data
		print("       DELIVERED %s for %d: profit %d" % [d.car, d.price, d.profit])
		await act("sale_summary", "done")
	elif asked():
		print("       sent back: ", asked().data.get("text", ""))
		answer(true)
