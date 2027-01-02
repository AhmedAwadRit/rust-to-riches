class_name AuctionDay
extends Viewing
## The auction yard: four cars, one clock, and a crowd that knows things you do not.

signal ended

const CALLER := {"name": "Gus Ferrante", "look": {"top": "#4b1f19", "hair": "cap", "bag": false}}
const PLACE := [Vector3(-3.7, 0, 5.2), Vector3(-1.6, 0, 5.8), Vector3(0.6, 0, 5.4)]
## What they say when they stop bidding. `early` means they saw something you may have missed.
const LINES := {
	"engines": {"early": ["I listened to it earlier. No.", "Too much wrong with how it runs.", "That is a bill, not a car."], "out": ["That is my number.", "Fair car. Not at that price."]},
	"panels": {"early": ["Knock on it. No thanks.", "I would be welding until spring.", "That body is worse than it looks."], "out": ["Too rich for me.", "Straight enough. You have it."]},
	"dealer": {"out": ["Over the list price. Out.", "My sheet says stop."]},
	"rival": {"out": ["You want it that badly? Take it.", "Enjoy it. Really.", "I hope it rusts on you."]},
	"heart": {"out": ["I am going to dream about that one.", "I cannot. I want to, but I cannot."]},
}
const WAIT := {"bid": 1.25, "out": 1.15, "once": 2.2, "twice": 4.2}

var cars: Array[Car] = []
var crowd := {}
var caller: Node3D
var a := {}                    ## the bidding on one lot, as the rules keep it
var line := ""
var over := {}
var camera := Camera3D.new()
var _hold := 0.0
var _block := Transform3D.IDENTITY

func open() -> void:
	var g := Game.g
	camera.fov = 46.0
	add_child(camera)
	await get_tree().physics_frame
	for i in g.auction.lots.size():
		var lot: Dictionary = g.auction.lots[i]
		var c := Car.make(lot.car, {})
		main.add_child(c)
		c.park(true)
		c.add_engine()
		c.ask = _car_prompt
		c.act = _car_use
		lot.car.body.metrics = c.surface.measure()
		cars.append(c)
	Where.ground_if_missing(self, main.get_world_3d(), Where.spot("auction_block") if Where.has("auction_block") else Transform3D(Basis.IDENTITY, Vector3(60, 0, 60)))
	await get_tree().physics_frame
	_block = Where.grounded(main.get_world_3d(), Where.spot("auction_block") if Where.has("auction_block") else Transform3D(Basis(Vector3.UP, 1.2), Vector3(60, 0, 60)))
	_line_up()
	caller = StandIn.somebody(CALLER.name, CALLER.look)
	main.add_child(caller)
	caller.global_position = _on(_block * Vector3(2.4, 0, -1.6))
	Interact.mark(caller, "person", CALLER.name, "Talk to")
	caller.set_meta("ask", func(_p: Node) -> Dictionary: return {"detail": "The bidding starts when you say so" if g.auction.left > 0 else "The next car is waiting"})
	caller.set_meta("act", yard)
	for i in g.auction.crowd.size():
		var id: String = g.auction.crowd[i]
		var b: Dictionary = SimAuction.BIDDERS[id]
		var p := StandIn.somebody(b.name, b.look)
		main.add_child(p)
		p.global_position = _on(_block * PLACE[i])
		p.call("look_at_point", _block.origin + Vector3.UP * 1.2)
		Interact.mark(p, "person", b.name, "Look at")
		p.set_meta("ask", func(_q: Node) -> Dictionary: return {"detail": b.title})
		p.set_meta("act", func() -> void: main.hud_call("say", [b.name, b.tell]))
		crowd[id] = p
	main.player.place(Transform3D(Basis.IDENTITY, _on(_block * Vector3(-5.5, 0, 9.0)) + Vector3.UP * 0.05))
	main.player.face(_block.origin + Vector3.UP)

func _on(p: Vector3) -> Vector3:
	return Where.grounded(main.get_world_3d(), Transform3D(Basis.IDENTITY, p)).origin

func _line_up(out := -1) -> void:
	for i in cars.size():
		var at := Where.spot("auction_%d" % (i + 1)) if Where.has("auction_1") else Transform3D(Basis(Vector3.UP, PI), Vector3(48 + i * 5.0, 0, 52))
		cars[i].global_transform = _block if i == out else Where.grounded(main.get_world_3d(), at)
		cars[i].visible = i == out or not Game.g.auction.lots[i].done
		cars[i].shut_all(true)
		cars[i].reset_physics_interpolation()

func close() -> void:
	for c: Node in cars + crowd.values() + [caller]:
		if is_instance_valid(c):
			c.queue_free()
	queue_free()

# ---------- before the bidding ----------

func all_cars() -> Array:
	return cars.filter(func(c: Car) -> bool: return c.visible)

func bystanders() -> Array:
	return crowd.values() + [caller]

func _lot_of(c: Car) -> Dictionary:
	return Game.g.auction.lots[cars.find(c)]

func ask_rules(c: Car, id: String) -> Dictionary:
	return Game.unhurried(Game.g.auction, func() -> Dictionary: return SimGame.check_lot(Game.g, _lot_of(c), id)) if Game.g.auction.left > 0 else {"ok": false, "why": "The bidding has begun. No more looking today."}

func refusal(_c: Car, id: String) -> String:
	if SimFaults.CHECKS[id].get("drive", false):
		return "You cannot drive it here"
	return "The bidding has begun. No more looking today" if Game.g.auction.left <= 0 else ""

func take_magnet() -> void:
	var c := nearest()
	if c == null:
		Game.tell("Stand next to a car first.", "warn")
		return
	var r: Dictionary = Game.unhurried(Game.g.auction, func() -> Dictionary: return SimPlay.magnet_out(Game.g, _lot_of(c))) if Game.g.auction.left > 0 else {"ok": false, "why": "The bidding has begun. No more looking today."}
	if r.ok:
		super()
	else:
		Game.tell(r.why, "warn")

## The next look at this car. {} when there is nothing left to see here.
func _to_look(c: Car) -> Dictionary:
	for id: String in Guide.LOOKS:
		if not c.car.known.checks.has(id) and refusal(c, id) == "":
			return {"do": "check", "check": id, "car": c}
	return {}

## The same as at a seller's: one press looks at all of the car you stand at. Then it is back to the list.
func hint() -> void:
	main.hud_call("hush", [])
	var c := nearest()
	if c == null or _to_look(c).is_empty():
		yard()
	elif await look_on(c, _to_look.bind(c)) and main.stack.top() == null:
		yard()

func yard() -> void:
	tip("auction", "Look at all four cars first, for as long as you like. The bidding starts when you are ready. Watch who gives up early: they are telling you something.")
	_show("auction", Facts.auction_look(Game.g))

# ---------- the bidding ----------

func _start(id: String) -> void:
	var g := Game.g
	var lot: Dictionary = SimMath.by_id(g.auction.lots, id)
	if lot == null or lot.done:
		return
	busy = true
	magnet.on = false
	main.hands(false)
	await main.fade(true, 0.3)
	a = SimPlay.start_lot(g, lot)
	over = {}
	var i: int = g.auction.lots.find(lot)
	_line_up(i)
	cars[i].set_lights(true)
	var eye := _on(_block * Vector3(-3.2, 0, 7.6)) + Vector3.UP * 1.62
	camera.global_position = eye
	camera.look_at(_block.origin + Vector3(0, 0.35, 0))
	camera.make_current()
	for p: Node3D in crowd.values():
		p.call("mood", "neutral")
		p.call("pose", "neutral")
	line = "Next up, the %s. Who will give me %s?" % [SimModels.label(lot.car), Facts.money(lot.start)]
	caller.call("say", 2.4, line)
	_hold = 2.3
	main.stack.refresh("auction", Facts.auction_bid(g, a, line))
	Game.save()
	await main.fade(false, 0.4)
	Sfx.ambience("crowd")

func _process(dt: float) -> void:
	super(dt)
	Sfx.chant(caller, not (a.is_empty() or a.over or over))
	if a.is_empty() or a.over or over:
		return
	_hold -= dt * (4.0 if a.get("pass", false) else 1.0)
	if _hold > 0.0:
		return
	var e := SimPlay.beat(Game.g, a)
	_heard(e)
	var idle: bool = a.high == "you" or not SimGame.has_room(Game.g) or SimAuction.next_price(a) > Game.g.cash
	_hold = {"once": 1.4, "twice": 1.6}.get(e.type, WAIT.get(e.type, 0.7)) if idle else WAIT.get(e.type, 0.7)
	if a.over:
		_hammer()
	else:
		main.stack.refresh("auction", Facts.auction_bid(Game.g, a, line))

func _heard(e: Dictionary) -> void:
	match e.type:
		"bid":
			var p: Node3D = crowd[e.who]
			var cross: bool = e.who == "rival" and e.price > a.limits.rival
			p.call("pose", "pointing")
			p.call("mood", "angry" if cross else "neutral")
			p.call("say", 0.9, Facts.money(e.price) + ("! You are not having it." if cross else ""))
			main.hud_call("say", [Facts.bidder(e.who), "%s! You are not having it." % Facts.money(e.price) if cross else Facts.money(e.price), 1.8])
			line = "%s, from %s." % [Facts.money(e.price), Facts.first(Facts.bidder(e.who))]
			Sfx.play("crowd_react", p.global_position)
		"out":
			var p: Node3D = crowd[e.who]
			var early: bool = e.get("early", false)
			p.call("pose", "crossed")
			p.call("mood", "annoyed" if early else "neutral")
			p.call("say", 1.4)
			var words: Array = LINES[e.who].early if early and LINES[e.who].has("early") else LINES[e.who].out
			main.hud_call("say", [Facts.bidder(e.who), words[randi() % words.size()], 3.4])
		"once", "twice":
			line = "%s, anybody?" % Facts.money(a.price) if a.high == null else "Going %s, at %s." % [e.type, Facts.money(a.price)]
			caller.call("say", 1.2, line)

func _hammer() -> void:
	var g := Game.g
	var car: Dictionary = a.lot.car
	var c := cars[g.auction.lots.find(a.lot)]
	Sfx.play("hammer", caller.global_position)
	var r := SimPlay.hammer(g, a)
	if r.won:
		Game.extra_of(car).merge(c.remember(), true)
		car.body.map = "native"
		Goals.count("auction")
		line = "It is on the trailer. You find out the rest in your own bay."
	elif r.to == "rival":
		line = "Rico paid more than it is worth, to stop you having it." if r.spite else "You will see it again across the road, with fresh paint."
	c.set_lights(false)
	over = {"phase": "over", "cash": g.cash, "title": SimModels.label(car), "won": r.won, "to": Facts.bidder(r.to) if r.to else "", "price": r.price, "had": r.had, "line": line}
	main.stack.refresh("auction", over)
	Game.save()

func on_screen(screen: String, id: String, d: Dictionary) -> void:
	if screen != "auction":
		await super(screen, id, d)
		return
	var g := Game.g
	match id:
		"inspect":
			var i: int = g.auction.lots.find(SimMath.by_id(g.auction.lots, d.id))
			main.stack.close_top()
			main.player.place(Transform3D(Basis.IDENTITY, _on(cars[i].to_global(Vector3(2.0, 0, -2.2))) + Vector3.UP * 0.05))
			main.player.face(cars[i].global_position + Vector3.UP * 0.8)
			main.hands(true)
			if Guide.simple() and await look_on(cars[i], _to_look.bind(cars[i])) and main.stack.top() == null:
				yard() # and the list says what it is worth
		"start":
			await _start(d.id)
		"bid", "jump":
			var r := SimPlay.bid(g, a, id == "jump")
			if not r.ok:
				Game.tell(r.why, "warn")
				return
			_hold = 1.9 if id == "jump" else 1.3
			line = "%s! Somebody came to buy." % Facts.money(r.price) if id == "jump" else "%s, from the garage." % Facts.money(r.price)
			if id == "jump":
				for who: String in crowd:
					if not a.out.has(who):
						crowd[who].call("mood", "angry" if who in ["heart", "rival"] else "shocked")
			main.stack.refresh("auction", Facts.auction_bid(g, a, line))
		"pass":
			a["pass"] = true
			main.stack.refresh("auction", Facts.auction_bid(g, a, line))
		"tell":
			_tell_room(d.id)
		"next":
			await _next()
		"back", "close":
			if a.is_empty():
				back_to_hands()
		"leave":
			main.stack.close_top()
			busy = true
			ended.emit()

func _tell_room(id: String) -> void:
	for c: Dictionary in SimHaggle.evidence_cards(a.lot.car):
		if c.id == id:
			var r := SimAuction.tell(a, c)
			if not r.ok:
				Game.tell(r.why, "warn")
				return
			_hold = maxf(_hold, 2.0)
			line = "Thank you. Bids only, please."
			for who: String in r.moved:
				crowd[who].call("mood", "shocked")
				crowd[who].call("pose", "thinking")
			Game.tell("%s did not know that." % Facts.listed(r.moved.map(func(w: String) -> String: return Facts.first(Facts.bidder(w)))) if r.moved else "Everybody left already knew.", "good" if r.moved else "info")
	main.stack.refresh("auction", Facts.auction_bid(Game.g, a, line))

func _next() -> void:
	a = {}
	over = {}
	busy = false
	if Game.g.auction.lots.all(func(l: Dictionary) -> bool: return l.done != null):
		main.stack.close_top()
		ended.emit()
		return
	_line_up()
	main.stack.refresh("auction", Facts.auction_look(Game.g))

func may_pause() -> bool:
	return super() and a.is_empty()
