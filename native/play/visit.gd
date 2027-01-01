class_name Visit
extends Viewing
## Going to see a car. Everything you look at costs the seller patience, and what you find is what you argue with.

signal ended(bought: bool)

var l := {}
var car: Car
var who: Node3D
var talk := Bargain.new()
var _home := Transform3D.IDENTITY
var _met := false

func open(listing: Dictionary) -> void:
	l = listing
	talk.main = main
	add_child(talk)
	talk.over.connect(_talked)
	var id := Where.spot_of(Game.g, l)
	_home = Where.spot(id) if Where.has(id) else main.spot("customer_spot", Transform3D(Basis(Vector3.UP, 2.4), Vector3(60, 0, 40)))
	await get_tree().physics_frame
	Where.ground_if_missing(self, main.get_world_3d(), _home)
	await get_tree().physics_frame
	_home = Where.grounded(main.get_world_3d(), _home)
	if l.get("rico", false) and main.lot_car(l):
		car = main.lot_car(l)
	else:
		car = Car.make(l.car, Game.extra.cars.get(l.car.id, {}))
		main.add_child(car)
		car.global_transform = _home
	car.ask = _car_prompt
	car.act = _car_use
	car.park(true)
	car.drip(3.0) # it has stood there a while
	car.reset_physics_interpolation()
	car.add_engine() # half a second, and this is still behind the picture of the road
	if not l.car.body.get("map"):
		l.car.body.metrics = car.surface.measure()
	var p := SimPeople.SELLERS[l.seller] as Dictionary
	who = StandIn.somebody(l.sellerName, p.look)
	main.add_child(who)
	var side := _home.basis.x
	var nose := -_home.basis.z
	who.global_position = _ground(_home.origin + nose * (car.size.z * 0.5 + 0.55) + side * 1.25)
	if main.town and not l.get("rico", false) and Where.seller(l.sellerName).get("spot", "") == id:
		var place: Dictionary = main.town.seller(l.sellerName)
		if place.has("stand"):
			who.global_position = _ground(place.stand.origin)
	Interact.mark(who, "person", l.sellerName, "Talk to")
	who.set_meta("ask", func(_p: Node) -> Dictionary: return {"detail": "%s left" % _minutes(l.left)})
	who.set_meta("act", _talk)
	main.player.place(Transform3D(Basis.IDENTITY, _ground(_home.origin + nose * (car.size.z * 0.5 + 3.4) - side * 2.0) + Vector3.UP * 0.05))
	main.player.face(car.global_position + Vector3.UP * 0.9)
	who.call("look_at_point", main.player.cam.global_position)

func _ground(p: Vector3) -> Vector3:
	return Where.grounded(main.get_world_3d(), Transform3D(Basis.IDENTITY, p)).origin

## Once the picture is there: they say hello.
func greet() -> void:
	var p := SimPeople.SELLERS[l.seller] as Dictionary
	var line: String = p.hello[int(l.car.seed) % p.hello.size()]
	if l.get("rico", false) and l.get("before"):
		line = "Remember this one? Look what a bit of paint does." if l.car.get("paid", 0) > 0 else "You again. It looks better now, no?"
	who.call("say", minf(2.6, line.length() * 0.05), line)
	main.hud_call("say", [l.sellerName, line])
	tip("view", "Look at the engine, the wheels, the cabin or the body and press %s. Every look costs %s patience, and everything you find is a reason to pay less." % [key("interact"), Facts.first(l.sellerName)])

static func _minutes(n: float) -> String:
	return "%d minute%s" % [int(n), "" if int(n) == 1 else "s"]

# ---------- looking ----------

func all_cars() -> Array:
	return [car] if car else []

func ask_rules(_c: Car, id: String) -> Dictionary:
	return SimGame.check_listing(Game.g, l, id)

func hint() -> void:
	var n := Guide.visit(self)
	show_hint(n, who.global_position + Vector3.UP * 1.9 if n.do == "talk" else car.at_spot({"hood": "engine", "wheels": "wheel_fl", "under": "under", "cabin": "cabin"}.get(n.get("check", ""), "body")))

func cost(_c: Car, id: String) -> String:
	return "Takes %s. %s has %s for you." % [_minutes(SimNotebook.minutes(Game.g, l.car, id)), Facts.first(l.sellerName), _minutes(l.left)]

func refusal(_c: Car, id: String) -> String:
	return "%s is out of patience for that" % Facts.first(l.sellerName) if l.left < SimNotebook.minutes(Game.g, l.car, id) else ""

func may_test_drive(_c: Car) -> bool:
	return main.has_town()

func clipboard_options(_c: Car) -> Dictionary:
	return {"listing": l, "can_talk": true}

func take_magnet() -> void:
	var r := SimPlay.magnet_out(Game.g, l)
	if r.ok:
		super()
	else:
		Game.tell(r.why, "warn")

func _after_drive(_c: Car) -> void:
	var line := "So? Goes well, does it not." if SimPeople.SELLERS[l.seller].honest < 0.5 else "Well? Anything I should know about?"
	who.call("say", 1.7, line)
	main.hud_call("say", [l.sellerName, line])

# ---------- talking ----------

func _talk() -> void:
	if busy or talk.active:
		return
	focus = car
	magnet.on = false
	main.hud_call("tool", [{}])
	if not _agreed.is_empty():
		_talked(true, _agreed)
		return
	tip("talk", "Silence is free. Say what you found, wait, and let them name the next number.")
	talk.open(SimPlay.open_buy(Game.g, l), car, who)

func on_screen(screen: String, id: String, d: Dictionary) -> void:
	match screen:
		"negotiation":
			if id != "walk" or not main.refused("walk"):
				await talk.act(id, d)
		"clipboard":
			main.stack.close_top()
			if id == "talk":
				_talk()
			else:
				main.hands(true)
		_:
			await super(screen, id, d)

var _agreed := {}              ## you shook hands and have not paid yet

## Everything it will cost, before a dollar moves.
func _pay(h: Dictionary) -> bool:
	var g := Game.g
	var known: Array = l.car.known.proven.filter(func(f: String) -> bool: return not SimFaults.FAULTS[f].benign)
	var need: Array[String] = []
	for f: String in known:
		for id in Toolkit.needs(car.asm, Repair.toolbox(), f):
			if not need.has(id):
				need.append(id)
	var about := "Proven faults: %s." % Facts.listed(known.map(Facts.low)) if known else "No proven faults. What you did not look at, you do not know."
	if need:
		about += " To mend them yourself you would also need %s." % Toolkit.priced(need)
	elif known:
		about += " You have the tools for them."
	main.hands(false)
	return await main.stack.ask_with("slip", {"title": "Buy the %s?" % Facts.short_name(l.car), "about": about, "rows": [["Price you agreed on", h.price], ["Getting it home: you drive it", 0]],
		"before": g.cash, "total": h.price, "after": g.cash - h.price, "yes": "Pay %s" % Facts.money(h.price), "no": "Not yet"})

func _talked(deal: bool, h: Dictionary) -> void:
	busy = true
	var g := Game.g
	if deal and not await _pay(h):
		_agreed = h
		busy = false
		main.player.cam.make_current()
		main.hands(true)
		Game.tell("You have not paid yet. %s keeps the car for you at %s while you are here." % [Facts.first(l.sellerName), Facts.money(h.price)], "info")
		return
	var r := SimPlay.settle_buy(g, l, h)
	if deal and r.ok:
		var off: float = l.ask - h.price
		Game.tell("Bought for %s.%s" % [Facts.money(h.price), " You talked them down %s." % Facts.money(off) if off > 0 else ""], "good")
		if r.get("snatched", false):
			Game.tell("Rico wanted that one, and will remember.", "warn")
		Game.extra_of(l.car).merge(car.remember(), true)
		l.car.body.map = "native"
	elif h.line:
		who.call("walk_to", _ground(who.global_position + _home.basis.x * 5.0), 1.6)
	Game.save()
	await get_tree().create_timer(1.1).timeout
	ended.emit(deal and r.get("ok", false))

## Leaving without a word. The ad stays in the paper.
func leave() -> void:
	busy = true
	ended.emit(false)

func close() -> void:
	if who:
		who.queue_free()
	if car and not main.lot_car(l):
		car.queue_free()
	elif car:
		car.ask = Callable()
	queue_free()
