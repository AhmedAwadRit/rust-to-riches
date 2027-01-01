extends RefCounted
## Working on a car with one button: every repair there is, on every engine, by nothing but clicking what glows. It never asks for the same thing twice, and
## at the end the car is whole. What the garage does for it (buying, the jack, the hoist) is done here in one line each.

const T := preload("res://tests/t.gd")

var game: Node
var repair: Repair
var player: Player
var car: Car
var over := false
var said := []
var asked := []
var seconds := 0.0 ## of watching the hands at work

func _tree() -> SceneTree:
	return Engine.get_main_loop() as SceneTree

func _wait(n := 2) -> void:
	for i in n:
		await _tree().process_frame

func _begin(model: String, faults: Array, seed_ := 3) -> void:
	game = _tree().root.get_node("Game")
	_tree().root.get_node("Settings").values.gameplay.wrench = "simple"
	game.new_career("Test", {"seed": 5, "tutorial": false})
	game.g.cash = 50000.0
	var c := SimCar.create(SimRng.make(seed_), model, "s1", 0.5)
	c.signs = {}
	for f: String in faults:
		c.signs[f] = SimFaults.FAULTS[f].signs.duplicate()
	c.known = {"checks": Guide.LOOKS.duplicate(), "seen": [], "proven": faults.duplicate(), "cleared": [], "fitted": {}, "magnet": false}
	c.status = "bay"
	c.spent = 0
	c.hours = 0
	game.g.cars = [c]
	car = Car.make(c, game.extra_of(c))
	_tree().root.add_child(car)
	car.add_engine()
	player = (load("res://player/player.tscn") as PackedScene).instantiate()
	_tree().root.add_child(player)
	repair = Repair.new()
	_tree().root.add_child(repair)
	var all := MechTools.fresh(true)
	game.extra.toolbox = {"owned": all.owned.duplicate(), "sets": all.sets.duplicate(), "uses": all.uses.duplicate()}
	var w := repair.work
	w.advisor = func() -> Dictionary: return Guide.engine(repair)
	w.hands.asked.connect(_asked)
	w.hands.lacks = func(fid: String) -> String: return Toolkit.lacks(w.tools, w.asm.fasteners[fid])
	w.message.connect(func(t: String, k: String) -> void: said.append([k, t]))
	over = false
	said = []
	asked = []
	repair.begin(car, player)
	w.set_process(false)
	await _wait()

func _end() -> void:
	if repair.work.active:
		repair.work.leave()
	repair.free()
	player.free()
	car.free()
	game.close()
	await _wait()

## The garage.
func _asked(n: Dictionary) -> void:
	var w := repair.work
	asked.append(n.do)
	match n.do:
		"pan": w.asm.pan_under(true)
		"fill": w.asm.fill(n.fluid)
		"buy_part":
			for p: String in n.parts:
				T.check(repair.buy(car, p, "new").ok, "bought: %s" % p)
			if not w.asm.is_on(n.part):
				w.hands.start(n.part, false)
		"buy_tool": T.check(false, "every tool is there, and it asks for %s" % n.buy)
		"reach":
			w.asm.raise("lift")
		"hoist_out":
			w.asm.raise("")
			T.check(w.asm.hoist(true).ok, "the engine comes out")
		"hoist_in":
			w.asm.raise("")
			T.check(w.asm.hoist(false).ok, "the engine goes back in")
		"done": over = true

## Clicks on what glows until the work is over. Returns how many clicks that took.
func _clicks(what: String, most := 400) -> int:
	var w := repair.work
	var h := w.hands
	var clicks := 0
	var had := {}
	var ticks := 0
	seconds = 0.0
	while not over and ticks < 20000:
		ticks += 1
		if h.at_work():
			w.tick(0.1)
			seconds += 0.1
			if h._stage == "land" or h.at_work() and w.view.flying(h.part):
				await _wait(1)
			continue
		h.look()
		var p := h.lit()
		var now := "%s %s" % [{"loosen": "off", "pull": "off", "blocked": "off", "take": "on", "fit": "on", "tighten": "on"}.get(h.n.get("do", ""), h.n.get("do", "")), p if p else h.n.get("fluid", "")]
		had[now] = had.get(now, 0) + 1
		if not T.check(had[now] <= 1 or h.n.do == "reach" and had[now] <= 3, "%s: it asks for the same thing again: %s (%s), before that %s" % [what, now, h.n.get("say", ""), had.keys().slice(-6)]):
			return clicks
		if p == "" and h.n.get("do", "") != "fill" and not T.check(false, "%s: nothing glows, and it is not over: %s" % [what, h.n]):
			return clicks
		w._way.clear()
		w._blend = 1.0
		w.cursor = Vector2(-5000, -5000)
		if p != "":
			w.focus_part(p)
			w._way.clear()
			w._blend = 1.0
			w._now = {"focus": w._focus, "yaw": w._yaw, "pitch": w._pitch, "dist": w._dist}
			w._place_camera(0.0)
			w.cursor = w.camera.unproject_position(h.place(p))
		clicks += 1
		var were := asked.size()
		h.press()
		h.release()
		if not T.check(h.at_work() or asked.size() > were, "%s: a click does something: %s %s, aim %s" % [what, now, said.slice(-1), h.aim]):
			return clicks
	T.check(over, "%s: it comes to an end" % what)
	return clicks

func _repair_it(model: String, f: String, seed_ := 3) -> void:
	await _begin(model, [f], seed_)
	var what := "%s %s" % [model, f]
	if not car.asm.cure_parts(f).is_empty():
		var n := await _clicks(what)
		var asm := car.asm
		var off: Array = asm.part_ids.filter(func(p: String) -> bool: return not asm.is_on(p) and not asm.ps(p).get("gone", false))
		T.check(off.is_empty(), "%s: everything is back on, without %s" % [what, off])
		T.check(not SimCar.has_fault(car.car, f), "%s: cured" % what)
		T.check(asm.risks().is_empty(), "%s: nothing will come undone: %s" % [what, asm.risks()])
		T.check(asm.state.fluids.values().all(func(x: float) -> bool: return x > 0.5), "%s: nothing is missing in it: %s" % [what, asm.state.fluids])
		T.check(not said.any(func(s: Array) -> bool: return s[0] == "warn"), "%s: no warnings: %s" % [what, said.filter(func(s: Array) -> bool: return s[0] == "warn")])
		print("    %s: %d clicks, %d s%s" % [what, n, seconds, ", raised" if asked.has("reach") else ""] + (", engine out" if asked.has("hoist_out") else ""))
	await _end()

func _all(model: String) -> void:
	Engine.time_scale = 20.0 # what flies from the bench and back is not waited for
	for f: String in SimFaults.FAULTS:
		if SimFaults.FAULTS[f].fixable and not SimFaults.FAULTS[f].benign and not f in Repair.BY_HAND:
			await _repair_it(model, f)
	Engine.time_scale = 1.0

func test_four_cylinders() -> void:
	await _all("pico")

func test_eight_cylinders() -> void:
	await _all("brute")

func test_six_cylinders() -> void:
	await _all("goshawk")

func test_two_cylinders() -> void:
	await _all("nonna")

func test_engine_behind_the_seats() -> void:
	for f: String in ["clutch", "waterPump", "headGasket", "discs", "exhaust"]:
		await _repair_it("cuneo", f)

## Wherever you stand when you bend over it: what glows is there to be seen and not behind a fender.
func test_the_first_look_shows_what_glows() -> void:
	for model: String in ["pico", "brute", "goshawk", "nonna", "cuneo"]:
		await _begin(model, ["rockerGasket"])
		var w := repair.work
		repair.buy(car, car.asm.cure_parts("rockerGasket")[0], "new")
		w.leave()
		var e: Vector3 = car.spots.engine
		for at: Vector3 in [Vector3(0, 0, e.z + signf(e.z) * 1.5), Vector3(-1.5, 0, e.z), Vector3(1.5, 0, e.z), Vector3(-1.4, 0, e.z + signf(e.z) * 1.0), Vector3(1.6, 0, e.z - signf(e.z) * 0.6)]:
			player.global_position = car.to_global(at)
			player.look_at(car.to_global(Vector3(e.x, 0, e.z)) * Vector3(1, 0, 1) + Vector3.UP * player.global_position.y)
			await _wait()
			repair.begin(car, player)
			w.set_process(false)
			w.hands.look()
			var p := w.hands.lit()
			var seen := w.hands._open(p, w._eye(w._focus, w._yaw, w._pitch, w._dist))
			T.check(p != "" and seen > 0.2, "%s from %s: %d%% of the %s can be seen" % [model, at, seen * 100.0, p])
			w.leave()
		await _end()
