extends "res://tests/play/pad_steps.gd"
## A repair from the catalog to the last bolt, with nothing but keys, or a controller. It knows what a player knows: what was found to be wrong, and what
## can be seen. A bolt that no view shows, a part nobody can point at, is a fault of the game.

const FIXES := ["thermostat", "airFilter", "battery", "plugs", "waterPump", "discs", "rockerGasket"]
const PER := 0.0055          ## radians of view for a pixel, as in work_mode.gd
var w: WorkMode
var _eye := Camera3D.new()   ## tries out views without moving anything
var _tries := {}
var _asks := 0               ## how often that took the key that shows what comes next
var _did := []               ## what the clumsy one did last
var _looks := 0              ## how often the view had to be turned

func todo() -> Array:
	return ["fix"]

func _menus() -> void:
	await press(JOY_BUTTON_A if main.stack.top().data.get("intro", false) else JOY_BUTTON_DPAD_DOWN)
	await sec(0.8)
	get_node("/root/Settings").set_value("gameplay", "taught", true) # the first flip has its own run, first_flip.gd
	await choose("new_career")
	await until(func() -> bool: return has("new_career"), "the new career", 5)
	await sec(0.5)
	await choose("suggest") # nobody starts without a name
	await choose("start")
	await until(free_hands, "walking in the garage", 60)

func _fix() -> void:
	if main.shop == null:
		ok(false, "in the garage")
		return
	_eye.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF # or it is still where it was a moment ago
	main.add_child(_eye)
	for m: String in (opts.get("car", "pico") as String).split(","):
		await _all_of(m)

func _all_of(model: String) -> void:
	for f: String in (opts.fix as String).split(",") if opts.has("fix") else FIXES:
		var began := Time.get_ticks_msec()
		_looks = 0
		_asks = 0
		var was := bad.size()
		if f == "paint":
			await _paint_by_hint(model)
		elif f == "hints":
			await _all_by_hint(model)
		elif how() == "simple" and f in Meters.KINDS:
			await _measure_by_clicking(model, f)
		elif how() == "simple" and Repair.BY_HAND.has(f.get_slice(">", f.count(">"))):
			await _job_by_clicking(model, f.get_slice(">", 0), f.get_slice(">", f.count(">")))
		elif how() == "simple":
			await _cure_by_clicking(model, f)
		else:
			await _cure(model, f)
		print("    %s %s: %.0f s, %d times another view, asked %d times, %s" % [model, f, (Time.get_ticks_msec() - began) / 1000.0, _looks, _asks, "good" if bad.size() == was else "BAD"])
		if w and w.active:
			w.leave()
		main.stack.close_all()
		main.hands(true)
		await sec(0.5)

## A car that has this fault, and you have already found it out.
func _with(model: String, f: String) -> Car:
	for c: Dictionary in game.g.cars.duplicate():
		game.g.cars.erase(c)
	main.shop.place_cars()
	game.g.cash = 5000.0
	for i in 4000:
		var c: Dictionary = SimCar.create(SimRng.make(i), model, "fix%d" % i, 0.45)
		if c.signs.has(f) and (f == "bentFrame" or SimCar.true_worth(c).value > SimCar.scrap_value(c) * 1.3): # a wreck is worth its weight, whatever you repair
			SimGame.buy(game.g, {"car": c, "sellerName": "a test"}, 100)
			SimPlay.take_slot(game.g, c)
			c.known.checks.append_array(["hood", "cabin", "wheels", "under", "panels", "start"])
			c.known.proven.append(f)
			if opts.has("seed"): # 2 hangs one of hood and fender crooked, 4 the other
				c.seed = int(opts.seed)
			break
	main.shop.place_cars()
	await sec(0.6)
	return first_car()

## A whole car by one key and one button: what it needs, it asks for, and nothing has to be looked up anywhere.
func _all_by_hint(model: String) -> void:
	print("- %s, everything by the hint key" % model)
	var car: Car = await _with(model, "frameRot")
	car.car.signs = {}
	for f: String in ["frameRot", "tires", "thermostat"]:
		car.car.signs[f] = SimFaults.FAULTS[f].signs.keys()
	car.car.known.proven = ["frameRot", "tires", "thermostat"]
	car.car.known.checks = ["panels"]
	Toolkit.give(Toolkit.KIT)
	w = main.shop.repair.work
	var b: Bodywork = main.shop.bodywork
	var shop: Shop = main.shop
	var did := {}
	for i in 40:
		if not await until(func() -> bool: return free_hands() and not shop.busy and shop.nearest() != null or b.tool != "", "free hands", 30):
			return
		await sec(0.6)
		if shop.nearest() != car:
			await walk(car.to_global(Vector3(-1.7, 0, 0.3)), 0.4)
		if b.tool != "":
			var t := b.tool
			car.surface.finish(t, 100.0)
			car.surface.measure_later()
			await until(func() -> bool: return b.tool != t, "something else after the %s" % t, 8)
			continue
		var n := Guide.home(shop)
		var what := "%s %s %s" % [n.do, n.get("fault", n.get("check", "")), n.get("tool", n.get("buy", ""))]
		print("      H: %s | %s" % [what, n.say])
		did[what] = did.get(what, 0) + 1
		ok(did[what] < 3, "not again and again: %s" % what)
		if did[what] > 2 or n.do in ["sell", "night"]:
			break
		var road: bool = n.do in ["check", "try"] and SimFaults.CHECKS[n.check].get("drive", false)
		key(KEY_H, true)
		await frames(3)
		key(KEY_H, false)
		await until(func() -> bool: return asked() != null or shop.busy or w.active or b.tool != "", "something begins: %s" % what, 6)
		await sec(0.9)
		if road: # the drive itself has its own test
			await until(func() -> bool: return shop.driver.active, "sitting at the wheel", 8)
			await sec(0.8)
			await shot("hint_%02d_%s" % [i, what.strip_edges().replace(" ", "_")])
			game.untimed(func() -> Dictionary: return SimGame.check_own(game.g, car.car, n.check))
			shop.driver.leave()
			continue
		await shot("hint_%02d_%s" % [i, what.strip_edges().replace(" ", "_")])
		if asked():
			await choose("yes")
			await sec(0.8)
		await until(func() -> bool: return shop.meters.job != null or w.active or not shop.busy, "getting at it", 60)
		if shop.meters.job != null:
			await _click_through(shop.meters, "hint_%02d_job" % i)
		elif w.active:
			for k in 5: # what you see while your eyes go there
				await shot("hint_%02d_eyes_%d" % [i, k])
				await sec(0.35)
			await _as_clicked(car)
	ok(car.car.signs.is_empty(), "nothing is wrong with it any more: %s" % [car.car.signs.keys()])
	ok(shop.grounded_by(car) == "", "and it stands on its wheels %s" % shop.grounded_by(car))
	ok(Guide.home(shop).do == "sell", "all that is left is to sell it")
	await shot("hint_end")

## One key on a dirty, rusty car: the right tool is in your hand, and the next one after it, until they are empty. The strokes themselves have their own test.
func _paint_by_hint(model: String) -> void:
	print("- %s, washed and painted by the hint key" % model)
	var car: Car = await _with(model, "tires")
	car.car.signs = {}
	car.car.known.proven = []
	Toolkit.give(Toolkit.KIT)
	var b: Bodywork = main.shop.bodywork
	await walk(car.to_global(Vector3(-1.7, 0, 0.3)), 0.4)
	await aim(car.to_global(Vector3(-0.7, 0.75, 0.6)))
	await shot("paint_before")
	ok(b.tool == "", "nothing in your hand")
	key(KEY_H, true)
	await frames(3)
	key(KEY_H, false)
	await until(func() -> bool: return b.tool != "", "a tool after the hint key", 5)
	var had: Array = []
	for i in 6:
		var t := b.tool
		if t == "":
			break
		had.append(t)
		ok(Guide.body_step(car).get("tool", "") == t, "the %s is what it needs" % t)
		await sec(1.2)
		await shot("paint_%d_%s" % [i, t])
		if t == "dent":
			for d: Dictionary in car.car.body.dents:
				d["out"] = 1
		else:
			ok(b.spot.is_finite() and main.shop._spotting, "and a mark where the %s has something to do" % t)
			stick(JOY_AXIS_TRIGGER_RIGHT, 1.0)
			var seen := [0, 0, 0] # frames at work, with something written there, and how many of those in the first quarter of a second
			var since := 0
			for k in 60:
				await get_tree().process_frame
				if b._on:
					since = since if since else Time.get_ticks_msec()
					seen[0] += 1
					if main.hud.get("_prompt").visible:
						seen[1] += 1
						seen[2] += 1 if Time.get_ticks_msec() - since < 250 else 0
			ok(seen[0] > 5 and seen[1] == seen[2], "nothing is written over the place you work on: %s" % [seen])
			still()
			car.surface.finish(t, 100.0)
			car.surface.measure_later()
		await until(func() -> bool: return b.tool != t, "something else after the %s" % t, 8)
	await shot("paint_after")
	ok(not main.shop._spotting, "the mark is gone")
	ok(b.tool == "" and had.size() >= 3 and had[0] == "wash" and had[-1] == "spray", "one after the other, and then empty hands: %s" % [had])

## Clicks whenever the hands wait for one, and for nothing else. How many that took.
func _click_through(m: Meters, name_: String) -> int:
	var n := 0
	var idle := 0.0
	var began := Time.get_ticks_msec()
	while m.job and Time.get_ticks_msec() - began < 400000:
		if m._asking and m.job.ready:
			idle = 0.0
			await sec(0.35)
			if not m._asking or m.job == null:
				continue
			n += 1
			var what: String = m.job.beat(m.job.next())
			print("      click %d: %s" % [n, what])
			await shot("%s_%02d" % [name_, n])
			hand("use", 1.0)
			await frames(3)
			hand("use", 0.0)
			await sec(0.9)
			await shot("%s_%02d_then" % [name_, n])
			if n > 40:
				break
		else:
			idle += get_process_delta_time()
			await get_tree().process_frame
	ok(m.job == null, "%s: done with %d clicks in %.0f s" % [name_, n, (Time.get_ticks_msec() - began) / 1000.0])
	return n

func _job_by_clicking(model: String, has_: String, f: String) -> void:
	print("- %s has a %s, %s, by clicking" % [model, has_, SimFaults.FAULTS[f].part])
	var car: Car = await _with(model, has_)
	if has_ != f:
		car.car.known.proven.erase(has_)
		car.car.known.proven.append(f)
	var cash: float = game.g.cash
	await walk(car.to_global(Vector3(-1.7, 0, -0.3)), 0.4)
	if SimFaults.FAULTS[f].get("benign", false): # nothing the guide would send you to: you picked it in the parts store
		main.shop.set_right(car, f)
	else:
		key(KEY_H, true)
		await frames(3)
		key(KEY_H, false)
		if not await until(func() -> bool: return asked() != null, "the hint key offers to do it", 5):
			return
		await sec(0.3)
		await shot("%s_ask" % f)
		await choose("yes")
	var m: Meters = main.shop.meters
	if not await until(func() -> bool: return m.job != null and m.job.ready, "getting at it", 20):
		return
	ok(game.g.cash == cash, "nothing is paid before it is done")
	await _click_through(m, "%s_%s" % [model, f])
	await until(free_hands, "hands free after it", 20)
	await sec(0.8)
	await shot("%s_after" % f)
	if has_ == f:
		ok(not car.car.signs.has(f) and car.car.known.cleared.has(f), "%s: cured" % SimFaults.FAULTS[f].name)
		ok(game.g.cash < cash, "for %d" % (cash - game.g.cash))
	else:
		ok(game.g.cash == cash and car.car.known.proven.has(has_), "nothing to pay, and you know now: %s" % SimFaults.FAULTS[has_].name)

func _measure_by_clicking(model: String, kind: String) -> void:
	print("- %s: %s, by clicking" % [model, kind])
	var car: Car = await _with(model, {"multimeter": "alternator", "compression": "headGasket", "stethoscope": "bearing", "scanner": "fuelling", "ramps": "exhaust"}[kind])
	car.car.known.checks.erase(kind)
	await walk(car.to_global(Vector3(-1.7, 0, -0.3)), 0.4)
	main.shop.check(car, kind)
	var m: Meters = main.shop.meters
	if not await until(func() -> bool: return m.job != null and m.job.ready, "getting at it", 20):
		return
	await _click_through(m, "%s_%s" % [model, kind])
	await until(free_hands, "hands free after it", 20)
	ok(car.car.known.checks.has(kind), "and it counts as measured")

## Work without a part in a box. "bentFrame>alignment": the car has a bent frame, you do not know, and you try the alignment.
func _by_hand(model: String, has_: String, f: String) -> void:
	print("- %s has a %s, %s" % [model, has_, SimFaults.FAULTS[f].part])
	var g: Dictionary = game.g
	var car: Car = await _with(model, has_)
	if has_ != f:
		car.car.known.proven.erase(has_)
	var worth: float = SimCar.true_worth(car.car).value
	await walk(car.to_global(Vector3(-1.6, 0, -0.3)), 0.4)
	await press(JOY_BUTTON_DPAD_LEFT)
	await until(func() -> bool: return has("clipboard"), "the clipboard", 5)
	await sec(0.3)
	await choose("parts")
	if not await until(func() -> bool: return has("parts_catalog"), "the catalog", 5):
		return
	await sec(0.3)
	var cash: float = g.cash
	var used: float = g.used
	await _pick_part("part job:" + f)
	await shot("%s_catalog_%s" % [model, f])
	await choose("buy new")
	var m: Meters = main.shop.meters
	if not await until(func() -> bool: return m.job != null and m.job.ready, "getting at it", 20):
		return
	ok(g.cash == cash, "nothing is paid before it is done")
	var stage := {"was": null, "n": 0, "film": 0, "t": Time.get_ticks_msec()}
	var over := func() -> bool:
		var now: Array = m.job.items().map(func(x: Dictionary) -> String: return "%s%s" % [x.text.get_slice(":", 0), x.get("done", false)]) if m.job else []
		var said: String = str(now)
		if said != stage.was:
			stage.was = said
			stage.n += 1
			_picture.call_deferred("%s_%s_%s_%d" % [model, has_, f, stage.n])
		if Time.get_ticks_msec() - stage.t > 5000: # and in the middle of things
			stage.t = Time.get_ticks_msec()
			stage.film += 1
			shot.call_deferred("%s_%s_%s_film%02d" % [model, has_, f, stage.film])
		return m.job == null or m.job.done()
	ok(await follow(m, func() -> Dictionary: return m.job.next() if m.job else {}, over, 400), "the work is done")
	await shot("%s_%s_%s_end" % [model, has_, f])
	await until(free_hands, "hands free after it", 20)
	await sec(1.2)
	await shot("%s_%s_%s_after" % [model, has_, f])
	ok(is_equal_approx(g.used, used), "the work costs nothing of the day")
	if has_ == f:
		ok(not car.car.signs.has(f) and car.car.known.cleared.has(f), "%s: cured" % SimFaults.FAULTS[f].name)
		ok(g.cash < cash, "for %d" % (cash - g.cash))
		var now: float = SimCar.true_worth(car.car).value
		ok(now >= worth, "the car is worth %d, it was %d" % [now, worth])
	else:
		ok(g.cash == cash, "nothing came right, nothing is paid")
		ok(car.car.known.proven.has(has_), "but now you know: %s" % SimFaults.FAULTS[has_].name)
	await _legs()

func _picture(name_: String) -> void:
	await sec(0.7)
	await shot(name_)

## You can walk away from it.
func _legs() -> void:
	var from: Vector3 = main.player.global_position
	await walk(from + Vector3(0, 0, -0.9), 0.3)
	ok(main.player.global_position.distance_to(from) > 0.3, "and you can walk away")

func _cure(model: String, f: String) -> void:
	if f.get_slice(">", f.count(">")) in Repair.BY_HAND:
		await _by_hand(model, f.get_slice(">", 0), f.get_slice(">", f.count(">")))
		return
	print("- %s, %s" % [model, SimFaults.FAULTS[f].name])
	var g: Dictionary = game.g
	var car: Car = await _with(model, f)
	var all := MechTools.fresh(true)
	game.extra.toolbox = {"owned": all.owned.duplicate(), "sets": all.sets.duplicate(), "uses": all.uses.duplicate()}
	w = main.shop.repair.work
	car.add_engine()
	var asm: Assembly = car.asm
	var need: Array = asm.cure_parts(f)
	if need.is_empty():
		ok(false, "there is a part to touch for it")
		return
	if f in asm.data.get("cure_any", []):
		need = need.slice(0, 1)
	var worth: float = SimCar.true_worth(car.car).value
	var seals: Array = [] # a gasket is squashed once. The game says so, and whoever listens buys a new one
	for p: String in need:
		for q: String in asm.path_to(p):
			if asm.is_gasket(q) and not need.has(q) and not seals.has(q):
				seals.append(q)
	# the catalog, from the clipboard beside the car
	await walk(car.to_global(Vector3(-1.6, 0, -0.3)), 0.4)
	await press(JOY_BUTTON_DPAD_LEFT)
	await until(func() -> bool: return has("clipboard"), "the clipboard", 5)
	await sec(0.3)
	await choose("parts")
	if not await until(func() -> bool: return has("parts_catalog"), "the catalog", 5):
		return
	await sec(0.3)
	for p: String in need + seals:
		var cash: float = g.cash
		await _pick_part("part part:" + p)
		await choose("buy new")
		await sec(0.3)
		ok(g.cash < cash and (game.extra_of(car.car).get("shelf", []) as Array).any(func(x: Dictionary) -> bool: return x.part == p), "bought: %s for %d" % [asm.name_of(p), cash - g.cash])
	await shot("fix_catalog")
	await press(JOY_BUTTON_B)
	await until(free_hands, "hands free after the catalog", 5)
	if need.any(func(p: String) -> bool: return asm.path_to(p).any(func(q: String) -> bool: return asm.parts[q].get("where", "bay") in ["under", "wheel"])):
		if not await _raise(car):
			return
		var where: String = asm.parts[need[0]].get("where", "bay")
		if where in ["under", "wheel"]:
			await _begin_there(car, "under" if where == "under" else "wheel_fl")
	var pan := f == "thermostat" # one of them as it should be done, the others over the floor
	if pan:
		ok(await take("pan:in") and asm.state.pan, "the drain pan goes under it")
		await sec(0.5)
	for p: String in need:
		if not (game.extra_of(car.car).get("shelf", []) as Array).any(func(x: Dictionary) -> bool: return x.part == p):
			continue # it went in with another one
		if not await _from_the_shelf(car, p):
			return
		if not await _as_told():
			return
		await shot("%s_done_%s" % [car.car.model, f])
		await _out()
	ok(not car.car.signs.has(f), "%s: cured" % SimFaults.FAULTS[f].name)
	var now: float = SimCar.true_worth(car.car).value
	ok(now > worth or now == worth and SimFaults.FAULTS[f].get("benign", false), "the car is worth %d, it was %d" % [now, worth])
	var left: Array = asm.risks().map(func(r: Dictionary) -> String: return r.why)
	ok(left.is_empty(), "and nothing will come undone %s" % [left])
	for x: String in asm.state.fluids:
		if asm.state.fluids[x] > 0.5:
			continue
		var had: float = g.cash
		ok(await take("fluid:" + x), "the %s is in the tools" % x)
		await sec(0.5)
		ok(asm.state.fluids[x] > 0.5 and (g.cash == had) == pan, "full of %s again, for %d" % [x, had - g.cash])
	ok(asm.ready().ok and asm.key().how == "", "it starts and can be sold %s%s" % [asm.ready().why, asm.key().why])

## With one button: nothing is bought before, nothing is known. Whatever it takes, the game asks for it.
func _cure_by_clicking(model: String, f: String) -> void:
	print("- %s, %s, by clicking" % [model, SimFaults.FAULTS[f].name])
	var g: Dictionary = game.g
	var car: Car = await _with(model, f)
	if car == null or f in Repair.BY_HAND:
		ok(car != null, "such a car")
		return
	car.add_engine()
	w = main.shop.repair.work
	if car.asm.cure_parts(f).is_empty():
		print("      no part to touch for it")
		return
	main.shop.work_on(car)
	if not await until(func() -> bool: return w.active, "bending over the engine", 10):
		return
	await sec(0.8)
	await _as_clicked(car, opts.has("clumsy"))
	ok(not car.car.signs.has(f), "%s: cured" % SimFaults.FAULTS[f].name)
	ok(car.asm.ready().ok, "it starts and can be sold %s" % [car.asm.ready().why])
	ok(main.shop.grounded_by(car) == "", "and it stands on its wheels %s" % main.shop.grounded_by(car))
	ok(car.asm.risks().is_empty(), "nothing will come undone %s" % [car.asm.risks()])

## Clicks what glows until the game says that nothing is left. Never should it ask for the same thing twice. `clumsy`: like somebody who has never played.
func _as_clicked(car: Car, clumsy := false) -> void:
	var asm := car.asm
	var had := {}
	var clicks := 0
	var fumbled := ""
	var lifted := 0.0
	var began := Time.get_ticks_msec()
	var idle := 0
	var r := RandomNumberGenerator.new()
	r.seed = int(opts.get("clumsy", 7))
	for i in 6000:
		if main.shop.lifting.doing != Lifting.Doing.NOTHING:
			lifted += get_process_delta_time()
			await get_tree().process_frame
			continue
		if not w.active or main.shop.busy or shown() or w.hands.at_work():
			if asked():
				await sec(0.25)
				await shot("click_%02d_ask" % clicks)
				await choose("yes")
			await sec(0.1)
			idle = idle + 1 if not w.active and not main.shop.busy else 0
			if idle > 12: # stepped back: all done
				break
			continue
		idle = 0
		await sec(0.3) # until it is known what comes next
		if not clumsy and not opts.has("hasty"): # and your eyes are there
			await until(func() -> bool: return not w.active or w._way.is_empty() and w._blend >= 1.0, "the view comes to rest", 6)
			await sec(0.1)
		if not w.active or w.hands.at_work():
			continue
		var n: Dictionary = w.hands.n
		var said := Guide.words(str(n.get("say", "")))
		var at := w.hands.place()
		var now := "%s %s%s" % [{"loosen": "off", "pull": "off", "blocked": "off", "take": "on", "fit": "on", "tighten": "on"}.get(n.get("do", ""), n.get("do", "")), n.get("part", n.get("fluid", "")), n.get("buy", "")]
		if had.has(now):
			ok(false, "it asks for the same thing again: %s (%s)" % [now, said])
			if had[now] > 2:
				return
		if clumsy and fumbled != now: # and then look again what the game says
			fumbled = now
			var t0 := Time.get_ticks_msec()
			await _fumble(r)
			print("      fumbled at [%s] for %.0f s: %s" % [now, (Time.get_ticks_msec() - t0) / 1000.0, _did])
			if not w.active and asm.part_ids.any(func(q: String) -> bool: return not asm.is_on(q) and not asm.ps(q).get("gone", false)):
				await go_car(car, "engine", before_the_engine(car), car.spots.engine)
				if not await until(func() -> bool: return w.active, "back at the engine", 10):
					return
				await sec(1.0)
			had.erase(now)
			continue
		had[now] = had.get(now, 0) + 1
		print("      %2d [%s] %s" % [clicks, now, said])
		await shot("click_%02d_%s" % [clicks, now.replace(" ", "_")])
		if not at.is_finite() and n.get("do", "") in SimpleHands.HANDS:
			ok(false, "a place to click for: %s" % said)
			return
		var p := Vector2(960, 540)
		if at.is_finite():
			if not w.hands._seen(w.hands.lit()) and not n.do in SimpleHands.ASK:
				print("        it is not to be seen from here, the game turns the view")
				await press(JOY_BUTTON_RIGHT_STICK)
				await sec(1.2)
				at = w.hands.place()
			p = w.camera.unproject_position(at) + Vector2(r.randf_range(-30, 30), r.randf_range(-30, 30))
		hover(p)
		await frames(3)
		if at.is_finite() and not n.do in SimpleHands.ASK:
			ok(w.hands.aim.get("lit", false), "what glows is what the mouse means: %s, %s" % [n.part, w.hands.aim])
		clicks += 1
		var was := Time.get_ticks_msec()
		mouse(MOUSE_BUTTON_LEFT, true, p)
		await frames(2)
		mouse(MOUSE_BUTTON_LEFT, false, p)
		if clicks in [1, 4, 6] and opts.has("film"):
			for k in 14:
				await sec(0.12)
				await shot("film_%02d_%02d" % [clicks, k])
		await frames(3)
		if not w.hands.at_work() and not shown() and w.active and not main.shop.busy and n.get("do", "") != "fill":
			await sec(0.5)
			if w.active and not w.hands.at_work() and not shown() and not main.shop.busy:
				ok(false, "the click does something: %s" % said)
				if Time.get_ticks_msec() - was > 20000:
					return
	print("      %d clicks, %.0f s%s" % [clicks, (Time.get_ticks_msec() - began) / 1000.0, ", %.0f s of them at the jack" % lifted if lifted else ""])
	ok(asm.part_ids.all(func(q: String) -> bool: return asm.is_on(q) or asm.ps(q).get("gone", false)), "and nothing is left over")

## Somebody who has never played: beside it, other keys, circles with the mouse, the wheel, and once in a while away and back again.
func _fumble(r: RandomNumberGenerator) -> void:
	_did = []
	for i in r.randi_range(1, 3):
		_did.append(r.randi_range(0, 6))
		match _did[-1]:
			0, 1:
				var p := Vector2(r.randf_range(300, 1600), r.randf_range(200, 900))
				hover(p)
				await frames(2)
				mouse(MOUSE_BUTTON_LEFT, true, p)
				await sec(0.1)
				mouse(MOUSE_BUTTON_LEFT, false, p)
				await sec(0.3)
			2:
				for k in 20:
					hover(Vector2(960, 540) + Vector2.from_angle(k * 0.6) * 120.0, Vector2.from_angle(k * 0.6 + PI * 0.5) * 60.0)
					await frames(1)
			3:
				for k: int in [KEY_R, KEY_TAB, KEY_Z, KEY_X]:
					key(k, true)
					await frames(2)
					key(k, false)
					await frames(2)
			4:
				var wheel := MOUSE_BUTTON_WHEEL_UP if r.randf() < 0.5 else MOUSE_BUTTON_WHEEL_DOWN
				mouse(wheel, true)
				mouse(wheel, false)
				await frames(2)
			5:
				if r.randf() < 0.4 and w.active:
					await press(JOY_BUTTON_START)
					await until(free_hands, "walking away from it", 10)
					return
			6:
				key(KEY_E, true)
				await sec(0.1)
				key(KEY_E, false)
				await sec(0.3)
		while w.active and w.hands.at_work():
			await sec(0.1)
		if shown() and not asked():
			main.stack.close_all()

## Does what the game says comes next, until it says that nothing is left.
func _as_told() -> bool:
	var asm := w.asm
	var again := 0
	var was := ""
	for i in 400:
		var n := w.what_next()
		if n.is_empty():
			await press(JOY_BUTTON_RIGHT_STICK)
			ok(asm.part_ids.all(func(q: String) -> bool: return asm.is_on(q) or asm.ps(q).get("gone", false)), "the game says it is done, and nothing is left over")
			return true
		var now := "%s %s %d" % [n.part, asm.is_on(n.part), asm.bolts_in(n.part).size()]
		again = again + 1 if now == was else 0
		was = now
		if again > 2:
			ok(false, "getting on with the %s: %s" % [asm.name_of(n.part), n.say])
			return false
		var out_: bool = asm.is_on(n.part) and asm.ps(n.part).get("job", "") != "up"
		if again > 0 or OS.has_environment("PAD_TRACE"):
			print("      it says: %s (%s, %s)" % [n.say, "on" if asm.is_on(n.part) else "off", asm.ps(n.part).get("job", "")])
		if not (await _off(n.part) if out_ else await _on(n.part)):
			return false
	ok(false, "done in 400 steps")
	return false

func _pick_part(k: String) -> void:
	if keys:
		await choose(k)
	else:
		await to(k)

func _raise(car: Car) -> bool:
	if car.asm.state.get("raised", "") != "":
		return true
	await walk(car.to_global(Vector3(-1.7, 0, 0.0)), 0.4)
	var l: Lifting = main.shop.lifting

	if not await take("lift:up") or not await until(func() -> bool: return l.doing != Lifting.Doing.NOTHING, "kneeling at the car", 10):
		return false
	await sec(1.2)
	await follow(l, l.next, func() -> bool: return l.doing == Lifting.Doing.NOTHING, 150)
	await until(free_hands, "hands free after the jack", 15)
	return car.asm.state.get("raised", "") != ""

## On stands you begin where you look: at a wheel, or from below. You see the place, and the hint key names a step there.
func _begin_there(car: Car, zone: String) -> void:
	var at: Vector3 = car.spots[zone]
	var side := signf(at.x) if at.x else -1.0
	if zone == "under":
		await press(JOY_BUTTON_B) # crouch
	if not await go_car(car, zone, Vector3(side * (car.size.x * 0.5 + 0.7), 0, at.z), at):
		return
	if not await until(func() -> bool: return w.active, "working there", 10):
		return
	await sec(1.3)
	var eye_ := w.camera.global_position.distance_to(car.at_spot(zone))
	ok(eye_ < (2.2 if zone != "under" else car.size.z * 0.5 + 1.0), "begun at the %s, with your eyes %.1f m away" % [zone, eye_])
	var n := Guide.engine(main.shop.repair)
	ok(n.get("do", "") in Guide.HANDS and n.say != "", "and the hint key knows the place: %s %s" % [n.say, n.get("how", "")])
	await shot("begin_%s_%s" % [car.car.model, zone])
	await _out()
	if zone == "under":
		await press(JOY_BUTTON_B)

func _from_the_shelf(car: Car, p: String) -> bool:
	if not await go_use("shelf"):
		return false
	await until(func() -> bool: return has("parts_shelf"), "the shelf", 5)
	await sec(0.3)
	await choose("take %s|%s" % [car.car.id, p])
	if not await until(func() -> bool: return w.active, "bending over the %s" % car.asm.name_of(p), 10):
		return false
	await sec(1.2)
	await _settled("part", p)
	await shot("%s_begin_%s" % [car.car.model, p])
	var first: Array = w.asm.path_to(p).filter(func(q: String) -> bool: return w.asm.blockers(q).is_empty())
	var seen := first.filter(func(q: String) -> bool: return _shown(w.camera, "part", q).is_finite() or w.asm.bolts_in(q).any(func(b: String) -> bool: return _shown(w.camera, "fastener", b).is_finite()))
	ok(not seen.is_empty(), "the first look shows where to begin: %s of %s" % [seen, first])
	return true

## Out of the work, with everything put down.
func _out() -> void:
	for i in 4:
		if not w.active:
			break
		await press(JOY_BUTTON_START)
		await sec(0.3)
	await until(free_hands, "done at the engine", 10)

# ---------- seeing ----------

func _view(yaw: float, pitch: float, dist: float) -> void:
	var d := Vector3(sin(yaw) * cos(pitch), sin(pitch), cos(yaw) * cos(pitch))
	_eye.fov = 46.0
	_eye.near = 0.015
	_eye.global_transform = Transform3D(Basis.IDENTITY, w._focus + d * dist).looking_at(w._focus, Vector3.UP)

func _spots(kind: String, id: String) -> Array:
	if kind == "fastener":
		return [w.view.seat_of(id).origin]
	if kind == "ghost":
		return [w.view.ghost_center()]
	var skin: Array = [w.view.part_center(id)] if kind == "part" and id == w._loose else [] # it is under your fingers
	for m: MeshInstance3D in w.view._own.get(id, []) if kind == "part" else w.view._faces[id].find_children("*", "MeshInstance3D", true, false) if kind == "face" and w.view._faces.has(id) else []:
		var f := m.mesh.get_faces()
		for i in range(0, f.size() - 2, maxi(3, f.size() / 90 * 3)):
			skin.append(m.global_transform * ((f[i] + f[i + 1] + f[i + 2]) / 3.0))
	if skin:
		return skin
	var box := w.view.face_bounds(id) if kind == "face" else AABB(w.view.part_center(id) - Vector3.ONE * w.view.part_radius(id) * 0.5, Vector3.ONE * w.view.part_radius(id))
	var out_: Array = [box.get_center()]
	for i in 40:
		out_.append(box.position + box.size * Vector3(fposmod(i * 0.618, 1.0), fposmod(i * 0.414, 1.0), fposmod(i * 0.732, 1.0)))
	return out_

## Where on the picture of this camera the thing can be pointed at, or INF.
func _shown(cam: Camera3D, kind: String, id: String) -> Vector2:
	var full := cam.get_viewport().get_visible_rect().size
	for at: Vector3 in _spots(kind, id):
		if cam.is_position_behind(at):
			continue
		var p := cam.unproject_position(at)
		if not Rect2(Vector2(40, 40), full - Vector2(80, 80)).has_point(p):
			continue
		if kind == "ghost":
			return p
		var got := w.view.pick(cam, p)
		if kind == "part" and id == w._loose and at == w.view.part_center(id) and w.asm.can_remove(id).ok and (got.kind != "fastener" or not w.asm.can_turn(got.id).ok or w.view.touch(cam, p).id == id):
			return p # as in WorkMode._point: only a bolt that turns is in front of it
		if got.kind == kind and got.id == id:
			return p
	return Vector2.INF

## Turns the view with the other hand until the thing can be pointed at, and points at it.
func see(kind: String, id: String, again := 0) -> bool:
	var there := await _settled(kind, id)
	if there.is_finite() and await _on_it(kind, id, there):
		return true
	if there.is_finite():
		if again > 1:
			return false
		again = 2 # too thin to be hit from here: then closer
	var best := []
	var least := INF
	for dist: float in [w._dist, 0.45, 0.3, 0.7, 1.0, 1.4, 2.0] if again < 2 else [0.45, 0.3, 0.23, 0.7]:
		for pitch: float in [0.1, 0.35, 0.6, 0.85, 1.1, 1.35, -0.2, -0.5, -0.9]:
			for i in 24:
				var yaw := w._yaw + TAU * i / 24.0
				var cost := absf(angle_difference(yaw, w._yaw)) + absf(pitch - w._pitch) + absf(log(dist / w._dist)) * 0.7
				if cost >= least:
					continue
				_view(yaw, pitch, dist)
				if _through_a_wall() or not _shown(_eye, kind, id).is_finite():
					continue
				for d: Vector2 in [Vector2(0.06, 0), Vector2(-0.06, 0), Vector2(0, 0.06), Vector2(0, -0.06)]: # nobody holds a view to the degree
					_view(yaw + d.x, pitch + d.y, dist)
					cost += 0.0 if _shown(_eye, kind, id).is_finite() else 1.5
				if cost >= least:
					continue
				least = cost
				best = [yaw, pitch, dist]
	if best.is_empty() and again == 0:
		await _ask(id)
		return await see(kind, id, 1)
	if best.is_empty() and again == 1:
		await _over_to(_spots(kind, id)[0])
		return await see(kind, id, 2)
	if best.is_empty():
		_why_not(kind, id)
		return false
	_looks += 1
	await _turn_view(best[0], best[1], best[2])
	there = await _settled(kind, id)
	if not there.is_finite():
		print("      wanted to look at %s %s from %s, got yaw %.2f pitch %.2f dist %.2f, eye %.2f %.2f %.2f, focus %s, looking %s" % [kind, id, best, w._yaw, w._pitch, w._dist, w._now.yaw, w._now.pitch, w._now.dist, w._focus, w._look])
		if again < 2: # it was hardly to be seen from there. Then another view
			await _ask(id)
			return await see(kind, id, again + 1)
	return there.is_finite() and await _on_it(kind, id, there)

## "What comes next?" The game turns the view there, and your fingers find what is hidden.
func _ask(id: String) -> void:
	_looks += 1
	_asks += 1
	var part: String = w.asm.fasteners[id].part if w.asm.fasteners.has(id) else id
	await press(JOY_BUTTON_RIGHT_STICK)
	await sec(0.5)
	if w.view.feel != part and w.view.held == "":
		print("      asked what comes next for the %s, the game says the %s" % [w.asm.name_of(part) if w.asm.parts.has(part) else id, w.asm.name_of(w.view.feel) if w.asm.parts.has(w.view.feel) else "nothing"])

## Along the car with the walking keys, until the place is in the middle.
func _over_to(at: Vector3) -> void:
	_looks += 1
	var t := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t < 6000:
		var off := at - w._focus
		var v := Vector2(off.dot(w.camera.global_basis.x), off.dot(w.camera.global_basis.y))
		if v.length() < 0.05:
			break
		var s := v.limit_length(0.3) / 0.3
		if keys:
			s = Vector2(signf(v.x) if absf(v.x) > 0.03 else 0.0, signf(v.y) if absf(v.y) > 0.03 else 0.0)
		stick(JOY_AXIS_LEFT_X, s.x)
		stick(JOY_AXIS_LEFT_Y, -s.y)
		await get_tree().process_frame
	stick(JOY_AXIS_LEFT_X, 0.0)
	stick(JOY_AXIS_LEFT_Y, 0.0)

## What is there instead, from every side, for whoever has to find out why.
func _why_not(kind: String, id: String) -> void:
	var full := _eye.get_viewport().get_visible_rect().size
	var got := {}
	for dist: float in [0.45, 0.8, 1.4]:
		for pitch: float in [0.1, 0.35, 0.6, 0.85, 1.1, 1.35]:
			for i in 24:
				_view(TAU * i / 24.0, pitch, dist)
				var at: Vector3 = _spots(kind, id)[0]
				var p := _eye.unproject_position(at)
				var what := "behind" if _eye.is_position_behind(at) else "outside" if not Rect2(Vector2(40, 40), full - Vector2(80, 80)).has_point(p) else ""
				if what == "":
					var o := w.view.pick(_eye, p)
					what = "%s %s" % [o.kind, o.id]
					if o.kind == "":
						var hit: Dictionary = w.view._ray(_eye.global_position, at)
						what = "through " + str(hit.collider.get_path()).get_slice("Main/", 1) if hit else "nothing"
				got[what] = got.get(what, 0) + 1
	print("      no view of %s %s in a picture of %s, can turn: %s, instead: %s" % [kind, id, full, w.asm.can_turn(id) if kind == "fastener" else w.asm.is_on(id), got])

## From inside the floor or behind a wall nobody looks.
func _through_a_wall() -> bool:
	return _eye.global_position.y < main.player.global_position.y + 0.04

func _settled(kind: String, id: String) -> Vector2:
	for i in 200: # the ride there takes up to 1.6 s
		await frames(2)
		if (w._way.is_empty() or w._gone >= 1.0) and absf(angle_difference(w._now.yaw, w._yaw)) < 0.004 and absf(w._now.pitch - w._pitch) < 0.004 and absf(w._now.dist - w._dist) < 0.004 and w._now.focus.distance_to(w._focus) < 0.003 and w._blend >= 1.0:
			break
	return _shown(w.camera, kind, id)

func _on_it(kind: String, id: String, p: Vector2) -> bool:
	for i in 12:
		await point(w, p + Vector2.from_angle(i * 2.4) * i * 1.5)
		await frames(3)
		if kind == "ghost" or w.target.kind == kind and w.target.id == id:
			return true
	print("      pointing at %s %s, at %s of %s, but the hand is on %s, tool %s, held %s, doing %s, view %.2f %.2f %.2f, wanted %.2f %.2f %.2f" % [kind, id, w.cursor, p, w.target, w.tool, w.view.held, w.doing, w._now.yaw, w._now.pitch, w._now.dist, w._yaw, w._pitch, w._dist])
	return false

func _turn_view(yaw: float, pitch: float, dist: float) -> void:
	hand("alt", 1.0)
	await frames(3)
	var t := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t < 9000:
		var d := Vector2(-angle_difference(w._yaw, yaw), pitch - w._pitch) / PER
		if d.length() < 3.0:
			break
		if keys:
			hover(w.cursor, d.limit_length(70.0))
		else:
			var v := d.normalized() * clampf(0.27 + d.length() / 500.0, 0.0, 1.0)
			stick(JOY_AXIS_RIGHT_X, v.x)
			stick(JOY_AXIS_RIGHT_Y, v.y)
		await get_tree().process_frame
	still_eyes()
	for i in 24:
		if absf(log(dist / w._dist)) < 0.07:
			break
		await _wheel(1 if dist < w._dist else -1)
	hand("alt", 0.0)
	await frames(3)

func still_eyes() -> void:
	if not keys:
		stick(JOY_AXIS_RIGHT_X, 0.0)
		stick(JOY_AXIS_RIGHT_Y, 0.0)

func _wheel(up: int) -> void:
	if keys:
		var b := MOUSE_BUTTON_WHEEL_UP if up > 0 else MOUSE_BUTTON_WHEEL_DOWN
		mouse(b, true, w.cursor)
		await frames(1)
		mouse(b, false, w.cursor)
		await frames(1)
	else:
		await press(JOY_BUTTON_RIGHT_SHOULDER if up > 0 else JOY_BUTTON_LEFT_SHOULDER)

# ---------- tools ----------

func _want(tool: String, socket: float) -> bool:
	var wrench: bool = MechTools.tool_data(tool).get("group", "") == "socket" and socket > 0.0
	for i in 40:
		if w.tool == tool:
			break
		await _wheel(1)
	for i in 40:
		if not wrench or absf(w.socket - socket) < 0.05:
			break
		await press(JOY_BUTTON_DPAD_RIGHT if w.socket < socket else JOY_BUTTON_DPAD_DOWN)
	return w.tool == tool and (not wrench or absf(w.socket - socket) < 0.05)

## Holds the button and pushes the handle round until the bolts are done or something stops it.
func _push_on(over: Callable, most := 20.0) -> void:
	hand("use", 1.0)
	await frames(3)
	var t := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t < most * 1000.0 and not over.call() and not w._halt and w.doing in [WorkMode.Doing.TURNING, WorkMode.Doing.TREATING]:
		if w._bolt and w.doing == WorkMode.Doing.TURNING:
			var a := w._round().normalized() * (1.0 if w.loosen else -1.0)
			if keys:
				hover(w.cursor, a * 14.0)
			else:
				stick(JOY_AXIS_RIGHT_X, a.x)
				stick(JOY_AXIS_RIGHT_Y, a.y)
		await get_tree().process_frame
	still_eyes()
	hand("use", 0.0)
	await frames(3)

func _undo(q: String) -> bool:
	var asm := w.asm
	var t := Time.get_ticks_msec()
	while not asm.bolts_in(q).is_empty():
		if Time.get_ticks_msec() - t > 150000:
			ok(false, "undoing the %s in time, left: %s" % [asm.name_of(q), asm.bolts_in(q)])
			return false
		var fid := ""
		for b: String in asm.bolts_in(q):
			if await see("fastener", b):
				fid = b
				break
		if fid == "":
			ok(false, "a view shows %s on the %s, focus %.2f m away" % [asm.bolts_in(q), asm.name_of(q), w._focus.distance_to(w.view.part_center(q))])
			await shot("%s_lost_%s" % [game.g.cars[0].model, q])
			return false
		if not w.loosen:
			await press(JOY_BUTTON_X)
		var b := w.best_tool(fid)
		if b.tool == "":
			ok(false, "something undoes %s: %s" % [fid, b.why])
			return false
		if not await _want(b.tool, b.socket):
			ok(false, "%s %s for %s, it is %s %s" % [b.tool, b.socket, fid, w.tool, w.socket])
			return false
		var before: Dictionary = asm.fs(fid).duplicate()
		var tries: int = _tries.get(fid, 0) + 1
		_tries[fid] = tries
		await _push_on(func() -> bool: return asm.bolts_in(q).is_empty())
		if tries > 3 and tries < 9:
			print("      try %d at %s with %s %s: %s -> %s, the hand is on %s, %s" % [tries, fid, b.tool, b.socket, before, asm.fs(fid), w.target, b.why])
		if MechTools.tool_data(b.tool).kind == "treat" and b.tool == "penetrating_oil":
			await sec(10.5)
	return true

func _off(q: String) -> bool:
	var asm := w.asm
	if not asm.is_on(q):
		return true
	if not asm.bolts_in(q).is_empty() and await see("fastener", asm.bolts_in(q)[0]):
		await shot("%s_bolt_%s" % [game.g.cars[0].model, q])
	if not await _undo(q):
		return false
	if not await see("part", q):
		ok(false, "a view shows the %s to pull it out" % asm.name_of(q))
		await shot("%s_lost_%s" % [game.g.cars[0].model, q])
		return false
	ok(_drawn(q), "it is there to see: %s" % asm.name_of(q)) # and not only to be felt
	hand("use", 1.0)
	var t := Time.get_ticks_msec()
	while asm.is_on(q) and Time.get_ticks_msec() - t < 3000:
		await get_tree().process_frame
	hand("use", 0.0)
	await sec(0.6)
	ok(not asm.is_on(q), "off: %s%s" % [asm.name_of(q), "" if not asm.is_on(q) else ", " + asm.can_remove(q).why])
	if w.view.held != "":
		await press(JOY_BUTTON_A)
		await sec(0.6)
	for s: String in asm.stubs(q):
		if not await see("fastener", s) or not await _want("extractor_set", 0.0):
			ok(false, "getting at the rest of a snapped bolt, %s" % s)
			return false
		await _push_on(func() -> bool: return asm.stubs(q).find(s) < 0)
		ok(asm.stubs(q).find(s) < 0, "the rest of a snapped bolt is out: %s" % asm.fastener_name(s))
	return not asm.is_on(q)

## Under a shut hood nothing is drawn. The first pictures of this run showed an empty car, while every step of it was good.
func _drawn(q: String) -> bool:
	return w.view._own[q].any(func(m: MeshInstance3D) -> bool: return m.is_visible_in_tree() and m.layers & w.camera.cull_mask != 0)

func _scrape(q: String) -> bool:
	var asm := w.asm
	if float(asm.ps(q).get("face", 0.0)) <= 0.0:
		return true
	if w.view.held != "":
		await press(JOY_BUTTON_A)
		await sec(0.5)
	var t := Time.get_ticks_msec()
	while float(asm.ps(q).get("face", 0.0)) > 0.0 and Time.get_ticks_msec() - t < 150000:
		var looking := Time.get_ticks_msec()
		if not await see("face", q):
			ok(false, "a view shows what is left of the %s" % asm.name_of(q))
			return false
		t += Time.get_ticks_msec() - looking # finding a view is not scraping
		hand("use", 1.0)
		await frames(3)
		var mid := w.cursor
		var s := Time.get_ticks_msec()
		while w.doing == WorkMode.Doing.CLEANING and not w._halt and Time.get_ticks_msec() - s < 6000:
			var k := (Time.get_ticks_msec() - s) / 1000.0
			var to_ := mid + Vector2(sin(k * 9.0) * 70.0, sin(k * 1.7) * 40.0)
			if keys:
				hover(to_, to_ - w.cursor)
			else:
				var v := (to_ - w.cursor).limit_length(60.0) / 60.0
				stick(JOY_AXIS_RIGHT_X, v.x)
				stick(JOY_AXIS_RIGHT_Y, v.y)
			await get_tree().process_frame
		still_eyes()
		hand("use", 0.0)
		await frames(3)
		if OS.has_environment("PAD_TRACE"):
			print("      scraping the %s: %.2f left after %.1f s, %d pictures a second" % [q, asm.ps(q).get("face", 0.0), (Time.get_ticks_msec() - t) / 1000.0, Engine.get_frames_per_second()])
	ok(float(asm.ps(q).get("face", 0.0)) <= 0.0, "scraped: %s" % asm.name_of(q))
	return true

## Turns the part in your hand before your eyes and brushes it, because the game says that its dirt would spoil the gasket under it.
func _brush_off(q: String) -> bool:
	await press(JOY_BUTTON_Y)
	await sec(0.8)
	if w.tool != "parts_brush":
		ok(false, "the brush in your hand, it is the %s" % w.tool)
		return false
	await shot("%s_dirty_%s" % [game.g.cars[0].model, q])
	var mid := w.camera.unproject_position(w.view.part_center(q))
	var t := Time.get_ticks_msec()
	while float(w.asm.ps(q).dirt) > 0.0 and Time.get_ticks_msec() - t < 45000:
		await point(w, mid)
		hand("use", 1.0)
		await frames(3)
		var s := Time.get_ticks_msec()
		while w.doing == WorkMode.Doing.CLEANING and not w._halt and Time.get_ticks_msec() - s < 6000:
			var k := (Time.get_ticks_msec() - s) / 1000.0
			var to_ := mid + Vector2(sin(k * 9.0) * 70.0, sin(k * 1.7) * 40.0)
			if keys:
				hover(to_, to_ - w.cursor)
			else:
				var v := (to_ - w.cursor).limit_length(60.0) / 60.0
				stick(JOY_AXIS_RIGHT_X, v.x)
				stick(JOY_AXIS_RIGHT_Y, v.y)
			await get_tree().process_frame
		still_eyes()
		hand("use", 0.0)
		await frames(6)
		if w.doing == WorkMode.Doing.NOTHING and s + 100 > Time.get_ticks_msec(): # beside it
			mid += Vector2(randf_range(-60, 60), randf_range(-60, 60))
	await press(JOY_BUTTON_Y)
	await sec(0.5)
	ok(float(w.asm.ps(q).dirt) <= 0.0, "brushed clean: %s, %.2f left after %.0f s, %d pictures a second" % [w.asm.name_of(q), w.asm.ps(q).dirt, (Time.get_ticks_msec() - t) / 1000.0, Engine.get_frames_per_second()])
	return float(w.asm.ps(q).dirt) <= 0.0

func _on(q: String) -> bool:
	var asm := w.asm
	if asm.is_on(q) and asm.settled(q) and asm.next_to_tighten(q).is_empty():
		return true
	if not await _scrape(q):
		return false
	if not asm.is_on(q) and not await _put_in(q):
		return false
	await until_quiet()
	var t := Time.get_ticks_msec()
	var loose := func() -> Array:
		if asm.ordered(q):
			var next := asm.next_to_tighten(q)
			return [next.id] if next else []
		return asm.ps(q).fasteners.keys().filter(func(b: String) -> bool: return Assembly.total(asm.fs(b)) < 0.88)
	while (not asm.settled(q) or loose.call()) and Time.get_ticks_msec() - t < 150000:
		var open: Array = loose.call()
		if open.is_empty():
			break
		var fid := ""
		for b: String in open:
			if await see("fastener", b):
				fid = b
				break
		if fid == "":
			ok(false, "a view shows %s on the %s" % [open, asm.name_of(q)])
			await shot("%s_lost_%s" % [game.g.cars[0].model, q])
			return false
		for i in 3: # a press while the part still slides into place is not heard
			if w.loosen:
				await press(JOY_BUTTON_X)
				await sec(0.25)
		var b := w.best_tool(fid)
		if b.tool == "" or not await _want(b.tool, b.socket):
			ok(false, "something does up %s: %s %s, it is %s %s. %s" % [fid, b.tool, b.socket, w.tool, w.socket, b.why])
			return false
		var clicks: bool = MechTools.tool_data(w.tool).get("clicks", false)
		await _push_on(func() -> bool: return loose.call().is_empty() if clicks else Assembly.total(asm.fs(fid)) > 0.93)
	if asm.ps(q).fasteners.is_empty(): # what goes over it holds it
		ok(asm.is_on(q), "in its place: %s" % asm.name_of(q))
		return asm.is_on(q)
	ok(asm.settled(q), "on and tight: %s" % asm.name_of(q))
	return asm.settled(q)

func _put_in(q: String) -> bool:
	var asm := w.asm
	for i in 9: # the hand finds what goes on next, and another one after that
		if w.view.held == q:
			break
		await press(JOY_BUTTON_A)
		await sec(0.6)
	if w.view.held != q:
		ok(false, "taking the %s from the bench, in the hand: %s" % [asm.name_of(q), w.view.held])
		return false
	if "dirty" in asm.can_fit(q).why and not await _brush_off(q):
		return false
	await shot("%s_held_%s" % [game.g.cars[0].model, q])
	if not await see("ghost", q):
		ok(false, "a view shows where the %s goes" % asm.name_of(q))
		return false
	for i in 2: # once more when it is only a warning
		hand("use", 1.0)
		await frames(3)
		hand("use", 0.0)
		await frames(6)
		if asm.is_on(q):
			break
		print("      ", asm.can_fit(q).why)
	if not asm.is_on(q):
		ok(false, "it goes on: %s" % asm.can_fit(q).why)
	return asm.is_on(q)

func until_quiet() -> void:
	for i in 200:
		await get_tree().process_frame
		if not w.view.busy():
			break
	await sec(0.2)
