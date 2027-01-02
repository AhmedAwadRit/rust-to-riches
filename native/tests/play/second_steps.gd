extends "res://tests/play/fix_steps.gd"
## Somebody who has had the lesson and has sold one car. They press the hint key, read it, and do that, with real keys: the ad, the looks, the price,
## the repair, the paint, the sale. Every step is a picture, to be looked at with the eyes of somebody who has never played.
## Only the road and the strokes of the paint are short here, they have runs of their own (pad.gd, first_flip.gd).

var _i := 0
var _done := {}

func todo() -> Array:
	return ["second"]

func how() -> String:
	return opts.get("how", "simple")

func _menus() -> void:
	get_node("/root/Settings").set_value("gameplay", "taught", true)
	if opts.get("start", "") == "free": # any car, from the page with the pictures
		await sec(1.0)
		if main.stack.top().data.get("intro", false): # "Press any key"
			await key_tap(KEY_SPACE)
			await sec(2.0)
		await choose("workshop")
		await until(func() -> bool: return has("pick_car"), "the page with the cars", 5)
		await sec(0.6)
		await shot("s00_pick")
		if opts.has("state"):
			await act("pick_car", "take", {"model": opts.get("ad", "pico"), "state": opts.state})
		else:
			await choose("car " + opts.get("ad", "pico"))
		await until(free_hands, "standing in the workshop", 60)
		await sec(1.2)
		await shot("s00_there")
		return
	await act("title", "new_career")
	await act("new_career", "start", {"name": "Second car", "seed": int(opts.get("seed", 7)), "tutorial": false})
	await until(free_hands, "walking in the garage", 60)

func _second() -> void:
	var g: Dictionary = game.g
	var any: bool = opts.get("start", "") == "free"
	if not any:
		g.day = 2
		g.cash = 2297.0
	var broke: bool = opts.get("start", "") == "broke" # no car, no money, and the rent is due tonight
	if broke:
		g.day = SimGame.RENT_EVERY
		g.cash = 12.0
	g.stats.sold = 1
	Toolkit.give(Toolkit.KIT)
	w = main.shop.repair.work
	_eye.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	main.add_child(_eye)
	var shop: Shop = main.shop
	for k in 70:
		if g.stats.sold > 1 or g.over:
			break
		if main.trip:
			if not await _there(main.trip as Visit):
				break
			continue
		if not await until(func() -> bool: return free_hands() and not shop.busy or shop.bodywork.tool != "", "free hands", 40):
			await shot("stuck")
			break
		await sec(0.6)
		if not await _here(shop):
			break
	ok(g.stats.sold > 1, "the second car is sold: day %d, %d in cash" % [g.day, g.cash])
	if any:
		await _one_more(shop)
	elif g.stats.sold > 1:
		await _goal(shop)
	if broke:
		ok(Lifeline.owed() == 0.0 and g.cash > 0.0, "the landlord has the rent, and something is left")
	await shot("second_end")

## The third car is sold: the goal says so, pays, and leaves the list. The page with all of them is in the pause menu.
func _goal(shop: Shop) -> void:
	await until(free_hands, "hands free after the sale", 20)
	ok(not Goals.next().is_empty(), "something to go for: %s" % [Goals.next().map(func(x: Dictionary) -> String: return x.text)])
	await sec(0.6)
	var cash: float = g_().cash
	g_().stats.sold = 3
	await until(func() -> bool: return Goals.done("three"), "three cars", 5)
	ok(g_().cash == cash + 150.0, "and it pays")
	await sec(0.5)
	await shot("s97_goal")
	await key_tap(KEY_ESCAPE)
	await until(func() -> bool: return has("pause"), "the pause menu", 5)
	await sec(0.4)
	await choose("goals")
	await until(func() -> bool: return has("goals"), "the goals", 5)
	await sec(0.5)
	await shot("s98_goals")
	await key_tap(KEY_ESCAPE)
	await until(func() -> bool: return not has("goals") and has("pause"), "back in the pause menu", 5)
	await key_tap(KEY_ESCAPE)
	await until(func() -> bool: return free_hands() and not shop.busy, "and back to work", 5)

func g_() -> Dictionary:
	return game.g

## The car is sold and the workshop empty: the hint key brings the page again, and so does the pause menu.
func _one_more(shop: Shop) -> void:
	await until(free_hands, "hands free after the sale", 20)
	await _inside()
	ok(Guide.home(shop).do == "pick", "an empty workshop: %s" % Guide.home(shop).say)
	await _hint()
	await until(func() -> bool: return has("pick_car"), "the page again", 5)
	await sec(0.5)
	await choose("car any")
	await until(func() -> bool: return shop.cars.size() == 1 and free_hands(), "a surprise", 40)
	await sec(0.8)
	await shot("s98_surprise")
	await key_tap(KEY_ESCAPE)
	await until(func() -> bool: return has("pause"), "the pause menu", 5)
	await sec(0.4)
	await choose("another")
	await until(func() -> bool: return has("pick_car"), "the page from the pause menu", 5)
	await sec(0.5)
	await choose("car cuneo")
	await until(func() -> bool: return shop.cars.size() == 2 and free_hands(), "two cars", 40)
	await sec(0.8)
	await shot("s99_two")

func _say(what: String, n: Dictionary) -> String:
	_i += 1
	print("      %02d day %d %s $%d  %s: %s | %s" % [_i, game.g.day, Facts.clock_text(game.g), game.g.cash, what, n.say, n.get("how", "")])
	_done[what] = _done.get(what, 0) + 1
	ok(_done[what] < 4, "not again and again: %s" % what)
	return "s%02d_%s" % [_i, what.strip_edges().replace(" ", "_").replace(":", "_")]

func _hint() -> void:
	key(KEY_H, true)
	await frames(3)
	key(KEY_H, false)
	await frames(3)

func key_tap(k: int) -> void:
	key(k, true)
	await frames(3)
	key(k, false)
	await frames(3)

func _tap_away(what: String) -> void:
	if has(what):
		await key_tap(KEY_ESCAPE)
		await until(func() -> bool: return not has(what), "closing the %s" % what, 5)
		await sec(0.3)

func _inside() -> void:
	if main.player.global_position.z > 0.0:
		for at: Vector3 in [Vector3(6.0, 0, 6.5), Vector3(-3.0, 0, 5.0), Vector3(-3.4, 0, -2.0)]:
			await walk(at, 0.6)
	if absf(thing("door").rotation.y) < 1.0:
		await go_use("door")
		await sec(1.5)

# ---------- at the seller's ----------

func _there(v: Visit) -> bool:
	if not await until(free_hands, "arriving", 60):
		return false
	var car := v.car
	var n := Guide.visit(v)
	var name_ := _say("visit %s %s" % [n.do, n.get("check", "")], n)
	if _done.values().max() > 3:
		return false
	if n.do == "check":
		if flat(main.player.global_position, car.global_position) > 4.5:
			await walk(car.to_global(Vector3(-2.2, 0, 0.6)), 0.5)
			await aim(car.to_global(Vector3(-0.7, 0.75, 0.9)))
		await _hint()
		await sec(0.9)
		await shot(name_)
		for k in 7: # what stands on the screen while the eyes go round
			await sec(2.0)
			if has("clipboard"):
				break
			await shot("%s_%d" % [name_, k])
		await until(func() -> bool: return has("clipboard"), "one page with all of it", 40)
		ok(Guide.visit(v).do != "check", "one key looked everywhere")
		await sec(0.6)
		await shot("%s_card" % name_)
		await _tap_away("clipboard")
		return await until(free_hands, "free hands after the looks", 10)
	await _hint()
	await sec(0.5)
	await shot(name_)
	if n.do == "leave":
		await go_use("ride")
		await until(func() -> bool: return asked() != null, "going home", 8)
		await sec(0.4)
		await shot("%s_sure" % name_)
		await choose("yes")
		return await until(func() -> bool: return main.trip == null and free_hands(), "home without it", 60)
	if not has("negotiation"):
		await go_use("person")
	if not await until(func() -> bool: return has("negotiation"), "talking money", 12):
		return false
	await sec(0.6)
	await shot("%s_money" % name_)
	var h: Dictionary = v.talk.h
	for c: Dictionary in SimPlay.cards(game.g, v.l.car):
		if h.over or c.kind == "habit":
			continue
		await choose("card " + c.id)
		await sec(0.4)
	await shot("%s_told" % name_)
	for k in 4:
		if h.over:
			break
		await choose("offer")
		await sec(0.6)
	if not h.over:
		await choose("take")
		await sec(0.6)
	await shot("%s_over" % name_)
	ok(h.over == "deal", "you agree (%s for %s)" % [h.over, h.get("price")])
	await choose("done")
	if h.over != "deal":
		await until(free_hands, "and now", 10)
		return false
	await until(func() -> bool: return asked() != null, "the sum before paying", 8)
	await sec(0.4)
	await shot("%s_slip" % name_)
	await choose("yes")
	await until(func() -> bool: return main.trip == null and (free_hands() or asked() != null), "home", 60)
	if asked():
		await sec(0.4)
		await shot("%s_receipt" % name_)
		await choose("yes")
	return true

# ---------- at home ----------

func _here(shop: Shop) -> bool:
	var g: Dictionary = game.g
	var b := shop.bodywork
	var mine: Array = shop.cars.values().filter(func(c: Car) -> bool: return c.car.get("status", "bay") == "bay")
	var car: Car = mine[0] if mine else null
	if b.tool != "":
		var t := b.tool
		await sec(0.8)
		await shot("s%02d_tool_%s" % [_i, t])
		if t == "dent":
			for d: Dictionary in car.car.body.dents:
				d["out"] = 1
		car.surface.finish(t, 100.0)
		car.surface.measure_later()
		return await until(func() -> bool: return b.tool != t, "something else after the %s" % t, 8)
	if car and shop.nearest() != car:
		await walk(car.to_global(Vector3(-1.7, 0, 0.3)), 0.4)
	var n := Guide.home(shop)
	var name_ := _say("%s %s %s" % [n.do, n.get("fault", n.get("check", "")), n.get("tool", n.get("buy", ""))], n)
	if _done.values().max() > 3:
		await shot("circle")
		return false
	await _hint()
	match n.do:
		"ads":
			await sec(0.5)
			await shot(name_)
			await _inside()
			await go_use("computer")
			await until(func() -> bool: return has("computer"), "the computer", 8)
			await sec(0.8)
			await shot("%s_paper" % name_)
			var near: Array = g.listings.filter(func(l: Dictionary) -> bool: return l.ask <= g.cash and not l.get("seen", false) and (not opts.has("ad") or l.car.model == opts.ad))
			near.sort_custom(func(x: Dictionary, y: Dictionary) -> bool: return x.ask < y.ask)
			if near.is_empty():
				ok(false, "an ad you can pay for")
				return false
			await choose("ad " + near[0].id)
			return await until(func() -> bool: return main.trip != null and free_hands(), "arriving at the seller's", 60)
		"order":
			await sec(0.5)
			await shot(name_)
			await _inside()
			await go_use("phone")
			await until(func() -> bool: return shown() != null, "the phone", 8)
			await sec(0.8)
			await shot("%s_phone" % name_)
			await press(JOY_BUTTON_B)
			return await until(free_hands, "putting the phone down", 8)
		"sell":
			await sec(0.5)
			await shot(name_)
			await _tap_away("sell")
			await key_tap(KEY_N)
			await until(func() -> bool: return has("clipboard"), "the clipboard", 5)
			await sec(0.4)
			await shot("%s_card" % name_)
			await _tap_away("clipboard")
			await _hint()
			await until(func() -> bool: return has("sell"), "the sign for the window", 5)
			await sec(0.4)
			await shot("%s_sign" % name_)
			await choose("list")
			return await until(free_hands, "moving it out on the row", 30)
		"night":
			await sec(0.5)
			await shot(name_)
			var day: int = g.day
			await go_use("personnel_door")
			await until(func() -> bool: return asked() != null or free_hands(), "closing up", 10)
			if asked():
				await sec(0.3)
				await shot("%s_sure" % name_)
				await choose("yes")
			if not await until(func() -> bool: return g.day > day and (free_hands() or has("letter") or asked() != null), "the next morning", 60):
				return false
			if asked():
				await sec(0.5)
				await shot("%s_morning" % name_)
				await choose("yes")
				return await until(free_hands, "hands free with the new car", 10)
			return true
		"meet":
			await sec(0.5)
			await shot(name_)
			await go_use("person")
			await until(func() -> bool: return has("negotiation"), "the buyer has looked around", 60)
			await sec(0.6)
			await shot("%s_talk" % name_)
			var h: Dictionary = shop.people.talk.h
			for k in 12:
				if h.over:
					break
				var there: Array = main.stack.top().find_children("*", "Button", true, false).filter(func(b: Button) -> bool: return b.is_visible_in_tree() and not b.disabled).map(key_of)
				await choose("own" if "own" in there else "take" if "take" in there else "offer") # what is on the screen counts
				await sec(0.6)
				await shot("%s_talk_%d" % [name_, k])
			ok(h.over == "deal", "sold (%s for %s)" % [h.over, h.get("price")])
			await choose("done")
			if h.over == "deal":
				await until(func() -> bool: return has("sale_summary"), "the summary", 40)
				await sec(0.8)
				await shot("%s_sum" % name_)
				await choose("done")
			return true
	# all the rest is at the car, and the hint key begins it
	var road: bool = n.do in ["check", "try"] and SimFaults.CHECKS[n.check].get("drive", false)
	if not await until(func() -> bool: return asked() != null or shop.busy or w.active or b.tool != "", "something begins: %s" % n.do, 6):
		await shot("%s_nothing" % name_)
		return false
	await sec(0.9)
	if road:
		await until(func() -> bool: return shop.driver.active, "sitting at the wheel", 8)
		await sec(0.8)
		await shot(name_)
		game.untimed(func() -> Dictionary: return SimGame.check_own(g, car.car, n.check))
		shop.driver.leave()
		return true
	await shot(name_)
	if asked():
		await choose("yes")
		await sec(0.8)
	await until(func() -> bool: return shop.meters.job != null or w.active or not shop.busy, "getting at it", 60)
	if shop.meters.job != null:
		await _click_through(shop.meters, "%s_job" % name_)
	elif w.active:
		await _as_clicked(car)
	return true
