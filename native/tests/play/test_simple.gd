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
const HANDS_ON: Array[String] = ["loosen", "pull", "blocked", "take", "fit", "tighten"]
var shown := [0]   ## how often something glowed
var dim := []      ## and where hardly any of it could be seen when the eyes had got there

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
			await _tree().physics_frame # the car may just have gone up, and rays ask where it was
			w.focus_part(p)
			w._way.clear()
			w._blend = 1.0
			w._now = {"focus": w._focus, "yaw": w._yaw, "pitch": w._pitch, "dist": w._dist}
			w._place_camera(0.0)
			w.cursor = w.camera.unproject_position(h.place(p))
			if h.n.do in HANDS_ON:
				var open_ := h._open(p, w.camera.global_position)
				shown[0] += 1
				if open_ < 0.12:
					dim.append("%s: %s %s, %d%%, %s" % [what, h.n.do, p, open_ * 100.0, w.asm.state.raised])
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
	_in_sight(model)

func _in_sight(model: String) -> void:
	T.check(dim.size() <= shown[0] * 0.06, "%s: %d of %d that glow are hidden from where you look: %s" % [model, dim.size(), shown[0], dim])
	dim.clear()
	shown[0] = 0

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
	_in_sight("cuneo")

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

## Measuring, welding, setting the wheels: it waits for a click, does one thing, and waits again. Nobody has to aim or to know how.
func test_measuring_and_hand_jobs_take_a_click_a_step() -> void:
	for job: Array in [["compression", "headGasket", 8], ["align", "alignment", 8], ["panel", "sloppyFit", 4]]:
		await _begin("pico", [job[1]])
		var m := Meters.new()
		_tree().root.add_child(m)
		var told := {"pointer": {}, "prompt": {}}
		m.hud.connect(func(method: String, args: Array) -> void:
			if told.has(method):
				told[method] = args[0])
		var went := {"ended": false, "fine": false}
		var go := func() -> void:
			went.fine = await m.run(job[0], car, player.cam)
			went.ended = true
		go.call()
		var clicks := 0
		var waited := 0.0
		var list := ""
		Engine.time_scale = 6.0
		while not went.ended and waited < 300.0:
			await _tree().process_frame
			waited += m.get_process_delta_time()
			if not m._asking:
				continue
			T.check(told.pointer or told.prompt, "%s: it says where to click" % job[0])
			if clicks == 1: # hands off, and nothing moves on
				list = str(m.job.items())
				await _tree().create_timer(3.0).timeout
				T.check(str(m.job.items()) == list, "%s waits for you" % job[0])
			var e := InputEventAction.new()
			e.action = "use"
			e.pressed = true
			m._input(e)
			clicks += 1
			await _wait(3)
		Engine.time_scale = 1.0
		T.check(went.fine, "%s: done with %d clicks" % [job[0], clicks])
		T.check(clicks >= 2 and clicks <= job[2], "%s: %d clicks" % [job[0], clicks])
		T.check(told.pointer.is_empty() and told.prompt.is_empty(), "%s: nothing is left on the screen" % job[0])
		await m.done(player.cam)
		m.free()
		await _end()

## You take a lid off to look, and there is the fault. The new part comes before the lid goes back on, not after it.
func test_what_you_find_under_a_lid_is_mended_while_it_is_open() -> void:
	for f: String in ["airFilter", "heatShield"]:
		await _begin("pico", [f])
		car.car.known.proven = []
		car.car.known.seen = SimFaults.FAULTS[f].signs.keys()
		T.check(not SimCar.suspicions(car.car).is_empty(), "%s: a sign and no cause" % f)
		var n := await _clicks("pico, looking for the %s" % f)
		T.check(SimFaults.FAULTS[f].benign or not SimCar.has_fault(car.car, f), "%s: mended in %d clicks" % [f, n])
		T.check(SimCar.suspicions(car.car).is_empty(), "%s: and nobody wonders any more: %s" % [f, SimCar.suspicions(car.car)]) # a loose heat shield only rattles
		await _end()

func test_eyes_walk_round_the_car_and_past_people() -> void:
	var half := Vector2(0.8, 1.9)
	var metal := Rect2(-half + Vector2(0.06, 0.06), half * 2.0 - Vector2(0.12, 0.12))
	var spots := [Vector2(-2.0, -5.2), Vector2(1.3, -2.8), Vector2(1.8, 0.3), Vector2(1.4, 2.7), Vector2(-1.4, 0.0), Vector2(0.1, -2.65), Vector2(-1.6, 1.6), Vector2(0.9, 2.4)]
	var seller := Vector2(1.25, -2.45)
	for a: Vector2 in spots:
		for b: Vector2 in spots:
			if a == b:
				continue
			var way := LookOver.around(a, b, half)
			var dry := true
			for i in way.size() - 1:
				dry = dry and not LookOver._crosses(metal, way[i], way[i + 1])
			T.check(dry and way[0] == a and way[-1] == b, "from %s to %s not through the car: %s" % [a, b, way])
			if a.distance_to(seller) > 0.7 and b.distance_to(seller) > 0.7:
				way = LookOver.around(a, b, half, [seller])
				var clear := INF
				for i in way.size() - 1:
					clear = minf(clear, Geometry2D.get_closest_point_to_segment(seller, way[i], way[i + 1]).distance_to(seller))
				T.check(clear > 0.55, "from %s to %s past the seller at %.2f m" % [a, b, clear])

## All the looks of a car one after the other, in and out by the door, with somebody beside it. It ends where the player stands.
func test_every_look_comes_to_an_end() -> void:
	var tree := Engine.get_main_loop() as SceneTree
	var c := Car.make(SimCar.create(SimRng.make(4), "pico", "look1", 0.5))
	tree.root.add_child(c)
	c.park(true)
	var me := Camera3D.new()
	tree.root.add_child(me)
	me.global_position = Vector3(-2.0, 1.65, -5.0)
	me.look_at(Vector3(0, 0.9, 0))
	var seller := Node3D.new()
	tree.root.add_child(seller)
	seller.global_position = Vector3(1.25, 0, -c.size.z * 0.5 - 0.55)
	var eyes := LookOver.new()
	tree.root.add_child(eyes)
	eyes.people = [seller]
	var half := Vector2(c.size.x, c.size.z) * 0.5
	var metal := Rect2(-half * 0.9, half * 1.8)
	var through := []
	var near := [9.0]
	var was := [Vector3.INF]
	var watch := func() -> void:
		var p := c.to_local(eyes.camera.global_position)
		near[0] = minf(near[0], Vector2(p.x - 1.25, p.z + c.size.z * 0.5 + 0.55).length() if eyes.busy else 9.0)
		if was[0] != Vector3.INF and not eyes._in_car(was[0]) and not eyes._in_car(p) and LookOver._crosses(metal, Vector2(was[0].x, was[0].z), Vector2(p.x, p.z)):
			through.append([was[0], p])
		was[0] = p
	tree.process_frame.connect(watch)
	for id: String in Guide.LOOKS:
		was[0] = Vector3.INF
		await eyes.run(c, id, eyes.camera if eyes.camera.current else me)
		T.check(not eyes.busy, "%s ends" % id)
	await eyes.done(me)
	tree.process_frame.disconnect(watch)
	T.check(me.current, "back in your own head")
	T.check(through.is_empty(), "never straight through the car: %s" % [through])
	T.check(near[0] > 0.4, "and not through the seller: %.2f m" % near[0])
	for n: Node in [eyes, me, seller, c]:
		n.free()
