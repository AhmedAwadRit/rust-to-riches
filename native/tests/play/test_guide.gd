extends RefCounted
## The hint key: it looks at the real car, names the next step and what is in its way, never says that nothing is left while something is,
## and does not give away a fault nobody has found.

const T := preload("res://tests/t.gd")
const HAND_MADE := ["sloppyFit", "alignment", "frameRot", "bentFrame"]

var game: Node
var repair: Repair
var player: Player
var car: Car

func _root() -> Node:
	return (Engine.get_main_loop() as SceneTree).root

func _wait(n := 2) -> void:
	for i in n:
		await (Engine.get_main_loop() as SceneTree).process_frame

func _begin(model := "pico", signs := {}, state := 0.6) -> void:
	game = _root().get_node("Game")
	game.new_career("Test", {"seed": 5, "tutorial": false})
	var c := SimCar.create(SimRng.make(9), model, "g1", state)
	c.signs = signs
	c.known = {"checks": Guide.LOOKS.duplicate(), "seen": [], "proven": [], "cleared": [], "fitted": {}, "magnet": false}.merged(c.known if c.get("known") is Dictionary and false else {})
	c.body.metrics.merge({"dirt": 0.0, "rust": 0.0, "bare": 0.0, "primer": 0.0}, true)
	c.body.dents = []
	c.status = "bay"
	c.spent = 0
	c.hours = 0
	game.g.cars = [c]
	car = Car.make(c, game.extra_of(c))
	_root().add_child(car)
	car.add_engine()
	player = (load("res://player/player.tscn") as PackedScene).instantiate()
	_root().add_child(player)
	repair = Repair.new()
	_root().add_child(repair)
	await _wait()

func _end() -> void:
	if repair.work.active:
		repair.work.leave()
	repair.free()
	player.free()
	car.free()
	game.close()
	await _wait()

func test_what_is_left_is_said() -> void:
	await _begin()
	T.check(Guide.after(car).get("done", false), "a car in order is done: %s" % Guide.after(car).say)
	car.car.body.metrics.dirt = 0.4
	T.check(Guide.after(car).do == "body" and Guide.after(car).tool == "wash", "dirt: wash it. %s" % Guide.after(car).say)
	car.car.body.metrics.dirt = 0.0
	car.car.body.metrics.bare = 0.05
	T.check(Guide.after(car).get("tool", "") == "prime", "bare metal: prime it. %s" % Guide.after(car).say)
	car.car.body.metrics.bare = 0.0
	car.car.known.checks = ["panels"]
	T.check(Guide.after(car).do == "check", "not looked everywhere: %s" % Guide.after(car).say)
	await _end()

func test_a_sign_without_a_cause_asks_for_a_look() -> void:
	await _begin("pico", {"rockerGasket": ["oilyBlock"]})
	car.car.known.seen = ["oilyBlock"]
	var n := Guide.after(car)
	T.check(not n.say.to_lower().contains("valve cover"), "the hidden fault is not given away: %s" % n.say)
	T.check(not (n.do == "sell" and n.say.begins_with("Nothing")), "and there is something to do: %s" % n.say)
	T.check(repair.begin(car, player), "bending over it")
	await _wait(4)
	n = Guide.engine(repair)
	T.check(n.do in Guide.HANDS, "at the engine it names a part to take off, or a place to look: [%s] %s" % [n.do, n.say])
	var part: String = car.asm.cure_parts("rockerGasket")[0]
	T.check(Guide.condition(repair, part)[0] in ["Under suspicion", "Not known"], "the gasket is not called broken yet: %s" % [Guide.condition(repair, part)])
	car.car.known.seen = []
	T.check(Guide.condition(repair, part)[0] == "Not known", "without a sign nothing is known about it: %s" % [Guide.condition(repair, part)])
	await _end()

func test_a_proven_fault_wants_its_part_then_its_bolts() -> void:
	await _begin("pico", {"rockerGasket": ["oilyBlock"]})
	car.car.known.proven = ["rockerGasket"]
	T.check(Guide.after(car).do == "engine", "from outside: go to the engine. %s" % Guide.after(car).say)
	repair.begin(car, player)
	await _wait(4)
	var part: String = car.asm.cure_parts("rockerGasket")[0]
	var n := Guide.engine(repair)
	T.check(n.do == "buy_part" and n.part == part, "first the new part: [%s] %s" % [n.do, n.say])
	T.check(Guide.condition(repair, part) == ["Broken", "bad"], "proven is broken")
	T.check(repair.buy(car, part, "new").ok, "bought")
	n = Guide.engine(repair)
	T.check(n.do in ["tool", "loosen", "pull"], "then what is in its way comes off: [%s] %s" % [n.do, n.say])
	T.check(n.bolts.size() > 0 or n.do == "pull", "with the bolts to undo: %s" % [n.bolts])
	T.check(not Guide.lights(car.asm, n).is_empty(), "and they light up")
	if n.do == "tool":
		repair.work.choose_tool(n.tool)
		if n.socket > 0.0:
			repair.work.choose_socket(n.socket)
		var m := Guide.engine(repair)
		T.check(m.do == "loosen" and m.bolt == n.bolt, "with the right tool in the hand: undo them. [%s] %s" % [m.do, m.say])
	await _end()

## A bolt of a size the starter tin does not have, a jack nobody bought: say what, how much and where.
func test_a_tool_you_do_not_own_is_named_with_its_price() -> void:
	await _begin("pico")
	var box := Repair.toolbox()
	var odd := ""
	for f: String in car.asm.fasteners:
		if car.asm.fasteners[f].get("head", "hex") == "hex" and not box.sizes().has(float(car.asm.fasteners[f].size)):
			odd = f
	T.check(odd != "", "the car has a size the first set lacks")
	if odd:
		T.check(Toolkit.lacks(box, car.asm.fasteners[odd]) == "sockets_full", "the bigger set is what you lack for %s" % car.asm.fasteners[odd].size)
	for f: String in SimFaults.FAULTS:
		if f in HAND_MADE or car.asm.cure_parts(f).is_empty():
			continue
		for id: String in Toolkit.needs(car.asm, box, f):
			T.check(Toolkit.item(id).price > 0 and Toolkit.item(id).name != "", "%s needs %s, and that is for sale" % [f, id])
	await _end()

## Whatever is proven and can be mended, the hint never says that nothing is left.
func test_never_nothing_while_something_is_wrong() -> void:
	for f: String in SimFaults.FAULTS:
		var x: Dictionary = SimFaults.FAULTS[f]
		if x.benign or not x.fixable:
			continue
		await _begin("pico", {f: x.signs.keys().slice(0, 1)})
		car.car.known.proven = [f]
		var n := Guide.after(car)
		T.check(not n.get("done", false) and n.say != "", "%s: [%s] %s" % [f, n.do, n.say])
		if not car.asm.cure_parts(f).is_empty():
			repair.begin(car, player)
			await _wait(2)
			var m := Guide.engine(repair)
			T.check(not m.is_empty() and not m.get("done", false), "%s, at the engine: [%s] %s" % [f, m.get("do", ""), m.get("say", "")])
		await _end()

func test_after_the_cure_you_try_it() -> void:
	await _begin("pico", {})
	car.car.known.fitted = {"plugs": {"source": "new"}}
	car.car.known.checks = Guide.LOOKS.filter(func(c: String) -> bool: return c != "start")
	var n := Guide.after(car)
	T.check(n.do == "try", "see if the repair worked: [%s] %s" % [n.do, n.say])
	await _end()

## Where a repair begins: not every part is under the hood.
func test_it_sends_you_to_the_right_place() -> void:
	await _begin("pico", {"tires": []})
	car.car.known.proven = ["tires"]
	car.asm.set_faults(["tires"])
	game.g.tools = ["ramps"]
	var n := Guide.after(car)
	T.check(n.do == "engine" and "stands" in n.say and not "hood" in n.say, "bald tires: up on stands. %s %s" % [n.say, n.how])
	car.asm.state.raised = "stands"
	n = Guide.after(car)
	T.check("wheel" in n.say and n.zone == "wheel_fl", "then to the wheel. %s %s" % [n.say, n.how])
	car.asm.state.raised = ""
	_end()

## A car with many faults is worth next to nothing, and one repair alone does not change that. The list for the seller still has to say what it brings in the end.
func test_every_repair_pays() -> void:
	await _begin("pico", {"frameRot": []})
	car.car.known.proven = ["frameRot"]
	T.check(not "fitted right away" in Guide.after(car).say and "$" in Guide.after(car).how, "a rail is welded, not ordered: %s" % Guide.after(car).say)
	for f: String in ["frameRot", "headGasket", "rings", "bentFrame", "waterPump"]:
		car.car.signs[f] = []
		if f != "frameRot":
			car.car.known.proven.append(f)
	for l: Dictionary in Facts.sell(car.car).work:
		T.check(l.gain > l.cost, "%s: %d for %d" % [l.name, l.gain, l.cost])
	_end()

## Two repairs, one drive at the end.
func test_one_drive_for_all_of_it() -> void:
	await _begin("pico", {"battery": []})
	var k: Dictionary = car.car.known
	k.checks = Guide.LOOKS.duplicate()
	k.fitted = {"bushes": {}} # they only clonk on the road
	k.proven = ["battery"]
	var n := Guide.after(car)
	T.check(n.do == "engine" and n.fault == "battery", "first the other repair: %s" % n.say)
	car.car.signs = {}
	k.proven = []
	n = Guide.after(car)
	T.check(n.do == "try", "then see if it worked: %s" % n.say)
	k.fitted = {"alignment": {}} # the tires say so as well, and somebody has looked at them since
	n = Guide.after(car)
	T.check(n.do != "try", "one look at it is enough: %s" % n.say)
	_end()

## The finished car goes to whoever ordered it.
func test_the_car_somebody_ordered() -> void:
	await _begin()
	var o := {"id": "o1", "client": "nurse", "name": "Danielle Ruiz", "model": "pico", "miles": null, "needs": ["looks"], "pay": 3000, "deposit": 300, "until": 9, "days": 9, "due": 12, "taken": true, "asked": false, "tries": 0}
	game.g.orders = [o]
	car.car.body.mismatch = null
	var n := Guide._for(car, Guide.after(car))
	T.check(n.do == "deliver" and n.order == "o1" and "Danielle" in n.say, "hand it over: %s %s" % [n.say, n.how])
	o.needs = ["brakes", "paint"]
	n = Guide._for(car, Guide.after(car))
	T.check(n.do in ["check", "buy_tool"] and "brakes" in n.say, "first find out about the brakes: %s %s" % [n.say, n.how])
	car.car.known.checks = SimFaults.CHECKS.keys()
	n = Guide._for(car, Guide.after(car))
	T.check(n.do == "magnet", "then the paint: %s %s" % [n.say, n.how])
	car.car.known.magnet = true
	n = Guide._for(car, Guide.after(car))
	T.check(n.do == "deliver" and "right" in n.say, "and off it goes: %s" % n.say)
	game.g.used = 10.0
	n = Guide._for(car, Guide.after(car))
	T.check(n.do == "night" and "Danielle" in n.say, "not in the evening: %s" % n.say)
	game.g.used = 0.0
	car.car.body.metrics.hidden = 0.1
	n = Guide._for(car, Guide.after(car))
	T.check(n.do == "body" and n.tool == "grind" and "under the paint" in n.say, "rust under the paint comes out first: %s" % n.say)
	car.car.body.metrics.hidden = 0.0
	o.needs = ["looks"]
	car.car.body.dents = [{"out": 0, "size": 1.0}, {"out": 0, "size": 1.0}]
	n = Guide._for(car, Guide.after(car))
	T.check(n.do == "buy_tool" and n.buy == "dent", "a tool for the dents: %s" % n.say)
	game.g.cash = 10.0
	n = Guide._for(car, Guide.after(car))
	T.check(n.do == "sell" and "send this one back" in n.say, "never off to be sent back: %s %s" % [n.say, n.how])
	game.g.cash = 5000.0
	car.car.body.dents = []
	o.model = "brute"
	n = Guide._for(car, Guide.after(car))
	T.check(n.do == "sell", "another car is for sale: %s" % n.say)
	_end()

## The rest of the day, when nothing is left to do on a car.
func test_the_rest_of_the_day() -> void:
	await _begin()
	var g: Dictionary = game.g
	var shop: Shop = null
	g.cars = []
	g.visits = []
	g.mail = []
	g.orders = []
	g.auction = null
	g.used = 0.0
	g.cash = 1500.0
	var n := Guide.day(shop)
	T.check(n.do == "ads" and "$1,500" in n.how, "no car: %s %s" % [n.say, n.how])
	g.used = 9.5
	n = Guide.day(shop)
	T.check(n.do == "night" and "late" in n.say, "too late: %s" % n.say)
	g.used = 0.0
	g.cash = 90.0
	g.day = 7
	n = Guide.day(shop)
	T.check(n.do == "night" and "reach" in n.say and "rent" in n.how, "no money: %s %s" % [n.say, n.how])
	g.cars = [car.car]
	car.car.status = "sale"
	game.extra.owed = 100.0
	n = Guide.day(shop)
	T.check("takes one" in n.how, "the landlord does not wait again: %s" % n.how)
	game.extra.owed = 0.0
	g.cash = 9000.0
	g.cars = [car.car]
	car.car.status = "sale"
	n = Guide.day(shop)
	T.check(n.do == "night" and "bay" in n.how, "one bay and money for two: %s %s" % [n.say, n.how])
	g.bay = 1
	n = Guide.day(shop)
	T.check(n.do == "ads" and "room" in n.say, "time and room for another: %s" % n.say)
	g.orders = [{"id": "o7", "client": "nurse", "name": "Danielle Ruiz", "model": g.listings[0].car.model, "miles": null, "needs": ["looks"], "pay": 3000, "deposit": 300, "until": 29, "days": 9, "due": 19, "taken": false, "asked": false, "tries": 0}]
	T.check(Guide.day(shop).do == "order", "somebody calls: %s" % Guide.day(shop).say)
	game.extra.heard = ["o7"]
	T.check(Guide.day(shop).do == "ads", "once you know, it does not ask again")
	g.orders[0].taken = true
	for l: Dictionary in g.listings:
		if l.car.model == g.orders[0].model:
			l.ask = 5000
	T.check(Guide.day(shop).get("ad", "") == "", "not when it costs more than they pay")
	g.listings[0].ask = 900
	n = Guide.day(shop)
	T.check(n.get("ad", "") == g.listings[0].id and "Danielle" in n.say, "the car they want is in the paper: %s" % n.say)
	_end()

func test_no_money_is_not_the_end_of_the_hints() -> void:
	await _begin("pico", {"rockerGasket": ["oilyBlock"]})
	car.car.known.proven = ["rockerGasket"]
	game.g.cash = 300.0
	T.check(Guide.after(car).do != "sell", "with money: %s" % Guide.after(car).say)
	game.g.cash = 3.0
	var n := Guide.after(car)
	T.check(n.do == "sell" and "no money" in n.say, "without: %s" % n.say)
	# The lid is off already when the money is gone: it goes back on, and nothing is asked of you that you cannot pay.
	repair.begin(car, player)
	await _wait(3)
	var asm := car.asm
	for p: String in asm.cure_parts("rockerGasket"):
		for q: String in asm.before(p) + [p]:
			if asm.is_on(q):
				for id: String in asm.parts[q].get("bolts", []):
					asm.state.bolts[id] = {"state": "out", "turn": 1.0}
				asm.ps(q).on = false
	n = Guide.engine(repair)
	T.check(n.do != "buy_part", "nothing to buy: %s" % n.get("say", n))
	car.car.body.metrics.bare = 0.05
	T.check(Guide.body_step(car).is_empty(), "no paint without money")
	await _end()
