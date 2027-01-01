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
