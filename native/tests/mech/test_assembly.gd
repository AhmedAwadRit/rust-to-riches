extends "res://tests/mech/base.gd"
## The rules of taking things apart, without a single node.

var data := Assembly.load_data("res://tests/mech/fixture.json")

func _new(car := {}) -> Assembly:
	var c := {"seed": 11, "rust": 0.0, "dirt": 0.3, "trueMiles": 90000, "signs": []}
	c.merge(car, true)
	return Assembly.create(data, c)

## Undoes everything on a part and takes it off. Returns the events.
func _off(a: Assembly, part: String) -> Array:
	var ev := []
	for p in a.path_to(part):
		for f in a.bolts_in(p):
			for t in ["ratchet", "hand", "screwdriver_slotted", "breaker_bar"]:
				if a.turn(f, t, -30000.0).ok and a.fs(f).turn == 0.0:
					break
				a.relax(f)
		var r := a.remove(p)
		ok(r.ok, "%s comes off: %s" % [p, r.why])
		ev.append_array(r.events)
	return ev

func _on(a: Assembly, part: String, tool := "torque_wrench") -> Array:
	var r := a.fit(part)
	ok(r.ok, "%s goes on: %s" % [part, r.why])
	var ev: Array = r.events
	for i in 80:
		var n := a.next_to_tighten(part)
		if n.is_empty():
			break
		var f: Dictionary = a.fasteners[n.id]
		var t := "hand" if f.head == "hand" else "screwdriver_slotted" if f.head == "slotted" else tool
		ev.append_array(a.turn(n.id, t, 30000.0, {"stop": n.stop}).events)
	return ev

## Runs a bolt down to its seat, and some degrees further.
func _run_down(a: Assembly, f: String, tool: String, further: float) -> void:
	a.turn(f, tool, (1.0 - a.fs(f).turn) * Assembly.revs(a.fasteners[f]) * 360.0 + further)

func _types(ev: Array) -> Array:
	return ev.map(func(e: Dictionary) -> String: return e.type)

func _find(ev: Array, type: String) -> Dictionary:
	for e: Dictionary in ev:
		if e.type == type:
			return e
	return {}

# ---------- what is in the way ----------

func test_says_what_is_in_the_way() -> void:
	var a := _new()
	eq(a.can_remove("valve_cover").why, "The air box is in the way.", "blocked")
	_off(a, "air_box")
	eq(a.can_remove("valve_cover").why, "6 bolts still in.", "bolts")
	eq(a.can_remove("thermostat_housing").why, "2 bolts and 1 clamp still in.", "two kinds")
	eq(a.can_turn("head_1").why, "The valve cover, the valve cover gasket, the exhaust manifold and the thermostat housing are in the way.", "a tool does not reach through")
	a.turn("valve_cover_1", "ratchet", -30000.0)
	eq(a.bolts_in("valve_cover").size(), 5, "one out")
	ok(not a.can_remove("valve_cover").ok, "five still hold it")

func test_path_to_the_head_gasket() -> void:
	var a := _new()
	var p := a.path_to("head_gasket")
	eq(p[-1], "head_gasket", "it comes last")
	eq(p[-2], "cylinder_head", "the head just before")
	ok(p.find("air_box") < p.find("valve_cover"), "air box before cover")
	ok(not "oil_filter" in p, "nothing that is not in the way")

func test_below_and_on_the_stand() -> void:
	var d := data.duplicate(true)
	d.parts[-1].where = "under"
	d.parts[-2].where = "stand"
	var a := Assembly.create(d, {"seed": 1})
	ok(not a.can_turn("oil_filter_thread").ok, "not from above")
	a.raise("floor_jack")
	eq(a.can_turn("oil_filter_thread").why, "Not under a car on a jack alone. Put it on stands.", "a jack is not enough")
	a.raise("jack_stands")
	ok(a.can_turn("oil_filter_thread").ok, "stands are")
	eq(a.reach("head_gasket").why, "The engine has to come out for the head gasket.", "stand")
	ok(a.hoist(true).ok, "out")
	ok(a.reach("head_gasket").ok, "now it can")

func test_one_part_can_be_many() -> void:
	var d := data.duplicate(true)
	d.parts[0].name = "Ignition leads"
	var a := Assembly.create(d, {"seed": 1})
	eq(a._in_the_way(["air_box"]), "The ignition leads are in the way.", "leads are, not is")

func test_heavy_things_need_the_hoist() -> void:
	var d := data.duplicate(true)
	d.parts[0].kg = 90
	var a := Assembly.create(d, {"seed": 1})
	for f in a.bolts_in("air_box"):
		a.turn(f, "hand", -9999.0)
	eq(a.can_remove("air_box").why, "90 kg. Nobody lifts that out by hand.", "too heavy")
	a.state.engine_out = true
	ok(a.can_remove("air_box").ok, "it hangs on the hoist")
	a.state.engine_out = false
	a.parts.air_box["where"] = "under"
	a.raise("jack_stands")
	ok(a.can_remove("air_box").ok and a.jacked_down("air_box"), "from below, the jack takes it")

## The V8's gearbox weighs 41 kg. For a while nothing in the game could get it out, and with it went every clutch.
func test_every_repair_is_possible_with_the_car_on_stands_or_the_engine_out() -> void:
	for f in DirAccess.get_files_at("res://vehicles/data"):
		if f.get_extension() != "json":
			continue
		var car: Node3D = load("res://play/car.gd").make(SimCar.create(SimRng.make(7), f.get_basename(), "bench", 0.8), {})
		tree().root.add_child(car)
		car.add_engine()
		var a: Assembly = car.asm
		a.raise("jack_stands")
		var stuck := []
		for last: bool in [false, true]:
			a.state.engine_out = last
			var moved := true
			while moved:
				moved = false
				for id: String in a.part_ids:
					if not a.is_on(id) or not a.blockers(id).is_empty() or not a.reach(id).ok:
						continue
					for fid: String in a.ps(id).fasteners:
						a.fs(fid).merge({"turn": 0.0, "tight": 0.0, "state": "ok"}, true)
					var r := a.remove(id)
					if r.ok:
						moved = true
					elif last or not a.parts[id].get("cures", []).is_empty() or a.parts[id].get("where", "bay") == "under":
						stuck.append("%s: %s" % [id, r.why])
			if not stuck.is_empty():
				break
		var left := a.part_ids.filter(func(id: String) -> bool: return a.is_on(id))
		ok(stuck.is_empty() and left.is_empty(), "%s comes apart without a trick: %s %s" % [f.get_basename(), stuck, left])
		car.free()

# ---------- one fastener ----------

func test_a_bolt_cracks_then_spins_then_comes_out() -> void:
	var a := _new()
	_off(a, "air_box")
	var r := a.turn("valve_cover_1", "ratchet", -4.0)
	ok(r.ok and r.moved == 0.0 and r.resist > 0.1, "leaning on it moves nothing yet")
	r = a.turn("valve_cover_1", "ratchet", -15.0)
	ok("crack" in r.marks, "then it lets go: %s" % [r.marks])
	ok(a.fs("valve_cover_1").tight == 0.0 and a.fs("valve_cover_1").turn > 0.99, "loose, still in")
	r = a.turn("valve_cover_1", "ratchet", -360.0 * 11)
	ok(absf(a.fs("valve_cover_1").turn - 0.5) < 0.01, "22 mm at 1 mm a turn: 11 turns is halfway, %.3f" % a.fs("valve_cover_1").turn)
	r = a.turn("valve_cover_1", "ratchet", -360.0 * 12)
	ok("out" in r.marks, "out")

func test_letting_go_loses_the_strain() -> void:
	var a := _new()
	_off(a, "air_box")
	for i in 20:
		var r := a.turn("valve_cover_1", "ratchet", -5.0)
		ok(not "crack" in r.marks, "never enough at once")
		a.relax("valve_cover_1")

func test_tightening_seats_and_clicks() -> void:
	var a := _new()
	_off(a, "valve_cover")
	a.fit("valve_cover")
	var r := a.turn("valve_cover_1", "torque_wrench", 360.0 * 25)
	ok("seated" in r.marks and "click" in r.marks, "seats and clicks: %s" % [r.marks])
	eq(a.fs("valve_cover_1").tight, 1.0, "exactly right")
	ok(not a.fs("valve_cover_1").has("over"), "and not a hair more")
	r = a.turn("valve_cover_1", "torque_wrench", 90.0)
	eq(r.moved, 0.0, "the wrench stops for you")
	_run_down(a, "valve_cover_2", "ratchet", 40.0)
	ok(absf(a.fs("valve_cover_2").tight - 40.0 / 60.0) < 0.001, "a ratchet leaves it to you")
	a.turn("valve_cover_2", "ratchet", 90.0)
	eq(a.fs("valve_cover_2").state, "stripped", "and strips it")
	eq(a.turn("valve_cover_2", "ratchet", 90.0).marks, ["spins"] as Array[String], "now it spins for ever")

func test_the_wrong_socket_rounds_a_bolt() -> void:
	var a := _new()
	_off(a, "air_box")
	a.fs("valve_cover_1").tight = 1.0
	var r := a.turn("valve_cover_1", "ratchet", -90.0, {"socket": 11})
	ok("slip" in r.marks, "slips first: %s" % [r.marks])
	r = a.turn("valve_cover_1", "ratchet", -90.0, {"socket": 11})
	eq(a.fs("valve_cover_1").state, "rounded", "then it is gone")
	ok(not a.turn("valve_cover_1", "ratchet", -90.0).ok, "the right socket is too late")
	ok(not a.turn("valve_cover_2", "ratchet", -90.0, {"socket": 9}).ok, "a small one does not go on")
	ok(a.turn("valve_cover_1", "pliers", -90.0).ok, "pliers hold a small one")
	a.relax("valve_cover_1")
	r = a.turn("valve_cover_1", "extractor_set", -30000.0)
	eq(a.fs("valve_cover_1").turn, 0.0, "the extractor gets it out")

func test_a_rusted_nut_snaps_or_yields_to_oil() -> void:
	var a := _new()
	var s := a.fs("exhaust_nut_1")
	s.rust = 0.7
	s.tight = 1.0
	s.state = "seized"
	eq(a.predict("exhaust_nut_1", "ratchet").end, "snaps", "you can see it coming")
	var warned := false
	var r := {}
	for i in 40:
		r = a.turn("exhaust_nut_1", "ratchet", -1.0)
		warned = warned or "creak" in r.marks
		if "snap" in r.marks:
			break
	ok(warned, "it creaks before it goes")
	eq(a.fs("exhaust_nut_1").state, "snapped", "then it snaps")
	s = a.fs("exhaust_nut_2")
	s.rust = 0.7
	s.tight = 1.0
	s.state = "seized"
	ok(a.treat("exhaust_nut_2", "penetrating_oil").ok, "oil")
	eq(a.predict("exhaust_nut_2", "ratchet").end, "snaps", "not straight away")
	a.advance(10.0)
	eq(a.predict("exhaust_nut_2", "ratchet").end, "moves", "after ten minutes")
	r = a.turn("exhaust_nut_2", "ratchet", -60.0)
	ok("crack" in r.marks and a.fs("exhaust_nut_2").state == "ok", "it lets go")

func test_the_worst_ones_want_heat_too() -> void:
	var a := _new()
	var s := a.fs("exhaust_nut_3")
	s.rust = 0.95
	s.tight = 1.0
	a.treat("exhaust_nut_3", "penetrating_oil")
	a.advance(10.0)
	eq(a.predict("exhaust_nut_3", "ratchet").end, "snaps", "oil is not enough")
	a.treat("exhaust_nut_3", "torch")
	eq(a.predict("exhaust_nut_3", "ratchet").end, "moves", "heat is")
	a.advance(12.0)
	eq(a.predict("exhaust_nut_3", "ratchet").end, "snaps", "until it cools")
	ok(not a.treat("air_box_nut", "torch").ok, "not next to fuel")

## "Your first flip": whoever learns on this car has a ratchet, two screwdrivers and two hands, and turns too far.
func test_a_lesson_cannot_be_broken() -> void:
	for seed_ in range(1, 30):
		var a := _new({"seed": seed_, "rust": 1.0})
		for id: String in ["valve_cover_1", "valve_cover_2"]: # somebody had begun, and it went wrong
			a.fs(id).state = "snapped" if seed_ % 2 else "stripped"
		a.make_easy()
		for p: String in a.path_to("valve_cover"):
			for f: String in a.bolts_in(p):
				for t: String in ["ratchet", "hand", "screwdriver_slotted"]:
					if a.turn(f, t, -30000.0, {"socket": float(a.fasteners[f].get("size", 0)) + 1.0}).ok and a.fs(f).turn == 0.0:
						break
			ok(a.remove(p).ok, "car %d: %s comes off" % [seed_, p])
		var back: Array = a.path_to("valve_cover")
		back.reverse()
		for p: String in a.part_ids.filter(func(x: String) -> bool: return not a.is_on(x)):
			a.ps(p)["face"] = 0.0
		for i in 12:
			var next := a.next_on()
			if next == "":
				break
			ok(a.fit(next, true).ok, "car %d: %s goes on" % [seed_, next])
			for f: String in a.ps(next).fasteners:
				for t: String in ["ratchet", "hand", "screwdriver_slotted"]:
					if a.turn(f, t, 90000.0).ok:
						break
				ok(a.fs(f).state == "ok" and Assembly.total(a.fs(f)) > 0.9, "car %d: %s is tight and whole: %s" % [seed_, f, a.fs(f)])

func test_big_bolts_need_a_longer_bar() -> void:
	var a := _new()
	_off(a, "valve_cover")
	_off(a, "exhaust_manifold")
	_off(a, "thermostat_housing")
	_off(a, "valve_cover_gasket")
	a.fs("head_1").rust = 0.45
	a.fs("head_1").tight = 1.0
	var r := a.turn("head_1", "ratchet", -90.0)
	eq(r.marks, ["stuck"] as Array[String], "stuck")
	eq(r.why, "The socket ratchet will not shift it. It wants a longer bar.", "and says why")
	a.relax("head_1")
	ok("crack" in a.turn("head_1", "breaker_bar", -90.0).marks, "the bar does it")

func test_a_snapped_stud() -> void:
	var a := _new()
	a.fs("exhaust_nut_1").state = "snapped"
	a.fs("exhaust_nut_1").tight = 0.0
	ok(not a.turn("exhaust_nut_1", "extractor_set", -90.0).ok, "not while the part is on")
	_off(a, "exhaust_manifold")
	eq(a.stubs("exhaust_manifold").size(), 1, "one stub")
	ok(not a.turn("exhaust_nut_1", "ratchet", -90.0).ok, "a socket has nothing to hold")
	eq(a.can_fit("exhaust_manifold").why, "There is still a snapped bolt in its hole.", "warned")
	var b := Assembly.restore(data, a.to_dict())
	ok(b.fit("exhaust_manifold", true).ok, "you can live with it")
	for i in 3:
		b.turn("exhaust_nut_%d" % (i + 2), "torque_wrench", 30000.0)
	ok(b.settled("exhaust_manifold"), "three nuts hold it")
	ok(b.quality("exhaust_manifold") < 0.8, "not well")
	ok(b.risks().any(func(x: Dictionary) -> bool: return x.part == "exhaust_manifold" and x.fault == "manifold"), "and it will blow")
	a.turn("exhaust_nut_1", "extractor_set", -1440.0)
	eq(a.fs("exhaust_nut_1").state, "missing", "the hole is clean")
	var r := a.fit("exhaust_manifold")
	eq(_find(r.events, "hardware").get("count", 0), 1, "one new nut")

# ---------- order ----------

func test_head_bolts_in_order() -> void:
	var a := _new()
	_off(a, "head_gasket")
	a.scrape("head_gasket", 1.0)
	a.clean("cylinder_head", 1.0)
	a.swap("head_gasket", "new")
	_on(a, "head_gasket")
	_on(a, "cylinder_head")
	eq(a.order_quality("cylinder_head"), 1.0, "by the book")
	ok(a.settled("cylinder_head") and a.quality("cylinder_head") > 0.99, "perfect")
	var b := _new()
	_off(b, "cylinder_head")
	b.fit("cylinder_head", true)
	for i in 8:
		b.turn("head_%d" % (i + 1), "torque_wrench", 30000.0)
	ok(b.order_quality("cylinder_head") < 0.6, "left to right in one go: %.2f" % b.order_quality("cylinder_head"))
	ok(b.risks().any(func(x: Dictionary) -> bool: return x.fault == "headGasket"), "the gasket will not forgive that")
	for i in 8:
		b.turn("head_%d" % (i + 1), "breaker_bar", -60.0)
	eq(b.order_quality("cylinder_head"), 1.0, "loosen them all and start over")

# ---------- faults ----------

func test_off_proves_and_clears() -> void:
	var a := _new({"signs": ["headGasket", "plugs"]})
	var ev := _off(a, "cylinder_head")
	eq(_find(ev, "proved").get("faults", []), ["headGasket"], "you can see it")
	var cleared := []
	for e: Dictionary in ev:
		if e.type == "cleared":
			cleared.append_array(e.faults)
	ok("tappets" in cleared and "burntValve" in cleared, "and what it is not: %s" % [cleared])
	ok(not "plugs" in cleared, "nothing about what you did not look at")
	ok("spill" in _types(ev), "coolant on the floor without a pan")

func test_new_gasket_cures_when_the_head_is_down() -> void:
	var a := _new({"signs": {"headGasket": ["whiteSmoke"]}})
	_off(a, "head_gasket")
	a.scrape("head_gasket", 1.0)
	a.clean("cylinder_head", 1.0)
	a.swap("head_gasket", "oem")
	var ev := _on(a, "head_gasket")
	ok(not "cured" in _types(ev), "not yet")
	ev = _on(a, "cylinder_head")
	var c := _find(ev, "cured")
	eq(c.get("faults", []), ["headGasket"], "now")
	eq(c.get("grade", ""), "oem", "grade")
	ok(c.get("care", 0.0) > 0.98, "by the book: %s" % c.get("care", 0))
	eq(a.state.faults, [], "gone")

func test_a_new_gasket_wants_a_clean_face() -> void:
	var good := 0.0
	var chance := {}
	for scraped: bool in [true, false]:
		var a := _new({"signs": {"headGasket": ["whiteSmoke"]}, "dirt": 0.0})
		_off(a, "head_gasket")
		ok(a.ps("head_gasket").face > 0.5, "the old one stays behind in pieces")
		eq(a.faces(), ["valve_cover_gasket", "head_gasket"] as Array[String], "two faces to scrape")
		a.scrape("valve_cover_gasket", 1.0)
		a.swap("head_gasket", "new")
		ok("Scrape it" in a.can_fit("head_gasket").why and a.can_fit("head_gasket").soft, "you are told: %s" % a.can_fit("head_gasket").why)
		if scraped:
			var n := 0
			while a.scrape("head_gasket", 0.1).left > 0.0 and n < 20:
				n += 1
			ok(n >= 5 and n < 12, "%d strokes" % n)
			ok(a.can_fit("head_gasket").ok, "now it can go in")
			eq(a.faces(), [] as Array[String], "nothing left to scrape")
		ok(a.fit("head_gasket", true).ok, "in it goes")
		var c := _find(_on(a, "cylinder_head"), "cured")
		var r := a.risks().filter(func(x: Dictionary) -> bool: return x.part == "head_gasket")
		chance[scraped] = 0.0 if r.is_empty() else r[0].chance
		if scraped:
			good = c.care
		else:
			ok(c.care < good - 0.2, "worse work: %.2f against %.2f" % [c.care, good])
			eq(r[0].fault, "headGasket", "and it will blow again")
			ok("dirty face" in r[0].why, r[0].why)
	eq(chance[true], 0.0, "no risk on bare metal")
	ok(chance[false] > 0.3, "%.2f on the old one" % chance[false])

func test_dirt_under_the_cover() -> void:
	var a := _new({"dirt": 1.0})
	_off(a, "valve_cover_gasket")
	a.scrape("valve_cover_gasket", 1.0)
	a.swap("valve_cover_gasket", "new")
	a.fit("valve_cover_gasket")
	var b := Assembly.restore(data, a.to_dict())
	a.ps("valve_cover").dirt = 0.9
	b.clean("valve_cover", 1.0)
	ok(a.can_fit("valve_cover").soft and "brush" in a.can_fit("valve_cover").why, "it says so before the harm is done")
	a.fit("valve_cover", true)
	b.fit("valve_cover")
	ok(a.ps("valve_cover_gasket").get("soil", 0.0) > 0.3, "grit under the gasket")
	ok(not b.ps("valve_cover_gasket").has("soil"), "not after brushing it")
	ok(b.state.minutes > a.state.minutes, "which took a while")

func test_the_old_gasket_does_not_cure() -> void:
	var a := _new({"signs": ["headGasket"]})
	_off(a, "head_gasket")
	a.scrape("head_gasket", 1.0)
	eq(a.can_fit("head_gasket").why, "This head gasket has been squashed once already. A new one is the right way.", "warned")
	ok(a.can_fit("head_gasket").soft, "but it is your garage")
	a.fit("head_gasket", true)
	var ev := _on(a, "cylinder_head")
	ok(not "cured" in _types(ev), "no")
	ok("headGasket" in a.state.faults, "still blown")

func test_plugs_are_a_set() -> void:
	var a := _new({"signs": ["plugs"]})
	var ev := []
	for i in 4:
		var id := "spark_plug_%d" % (i + 1)
		_off(a, id)
		a.swap(id, "new")
		ev = _on(a, id)
		eq("cured" in _types(ev), i == 3, "plug %d" % (i + 1))

func test_renewing_what_was_fine() -> void:
	var a := _new()
	_off(a, "thermostat_housing")
	a.swap("thermostat_housing", "new")
	var ev := _on(a, "thermostat_housing")
	eq(_find(ev, "renewed").get("faults", []), ["thermostat"], "a receipt is a receipt")

func test_a_dud_comes_back() -> void:
	var a := _new({"signs": ["thermostat"]})
	_off(a, "thermostat_housing")
	a.swap("thermostat_housing", "scrap")
	ok("cured" in _types(_on(a, "thermostat_housing")), "looks cured")
	a.set_faults(["thermostat"])
	ok(a.ps("thermostat_housing").cond < 0.2, "the rules say it was as bad as yours")
	ok("proved" in _types(_off(a, "thermostat_housing")), "and you can see it")
	a.swap("thermostat_housing", "new")
	ok("cured" in _types(_on(a, "thermostat_housing")), "second time lucky")

# ---------- putting back ----------

func test_first_things_first() -> void:
	var a := _new()
	_off(a, "valve_cover_gasket")
	eq(a.can_fit("valve_cover").why, "The valve cover gasket goes in first.", "the gasket")
	var r := a.fit("valve_cover", true)
	ok(r.ok, "you can leave it out")
	for i in 6:
		a.turn("valve_cover_%d" % (i + 1), "torque_wrench", 30000.0)
	var x := a.risks().filter(func(k: Dictionary) -> bool: return k.part == "valve_cover")
	eq(x.size(), 1, "one risk")
	eq(x[0].fault, "rockerGasket", "it leaks")
	ok(x[0].chance > 0.9, "for sure")
	ok("rockerGasket" in a.come_undone(30) or a.roll("valve_cover:luck") >= 0.95, "within a month")
	eq(a.come_undone(30), a.come_undone(30), "the same every time")

func test_loose_bolts_come_back() -> void:
	var a := _new()
	_off(a, "valve_cover")
	a.ps("valve_cover_gasket").erase("squashed")
	a.fit("valve_cover", true)
	for i in 6:
		_run_down(a, "valve_cover_%d" % (i + 1), "ratchet", 10.0)
	ok(not a.settled("valve_cover"), "seated is not tight")
	eq(a.bolt_trouble("valve_cover_1"), "Loose.", "says so")
	ok(a.risks().any(func(r: Dictionary) -> bool: return r.part == "valve_cover" and r.chance > 0.9), "all six loose")
	_off(a, "air_box") if a.is_on("air_box") else null
	eq(a.can_fit("air_box").why, "The valve cover is not tight yet, and you will not reach it after this.", "warned")

func test_a_loose_cover_is_a_fault_one_morning_and_right_again_when_tight() -> void:
	var a := _new({"seed": 3})
	_off(a, "valve_cover")
	a.ps("valve_cover_gasket").erase("squashed")
	a.fit("valve_cover", true)
	for i in 6:
		_run_down(a, "valve_cover_%d" % (i + 1), "ratchet", 10.0)
	var list: Array[Dictionary] = []
	var nights := 0
	while list.is_empty() and nights < 14:
		nights += 1
		list = a.night()
	ok(list.any(func(r: Dictionary) -> bool: return r.fault == "rockerGasket"), "it leaks within two weeks, got %s" % [list])
	ok("rockerGasket" in a.state.faults, "the car has it")
	ok(a.night().is_empty(), "and it happens once")
	var types: Array = []
	for i in 6:
		types.append_array(_types(a.turn("valve_cover_%d" % (i + 1), "torque_wrench", 30000.0).get("events", [])))
	ok("set_right" in types, "tight, it holds: %s" % [types])
	ok(not "rockerGasket" in a.state.faults, "and the leak is gone")
	ok(not a.night().any(func(r: Dictionary) -> bool: return r.part == "valve_cover"), "for good")

func test_untouched_parts_are_not_your_fault() -> void:
	var a := _new({"rust": 0.9, "seed": 5})
	eq(a.risks(), [] as Array[Dictionary], "nothing touched, nothing to blame")

func test_what_rides_on_the_head_comes_along() -> void:
	var a := _new()
	_off(a, "cylinder_head")
	ok(a.is_on("spark_plug_1"), "still in the head")
	eq(a.host_off("spark_plug_1"), "cylinder_head", "which is on the bench")
	ok(a.can_turn("spark_plug_1_thread").ok, "you can reach it there")
	var r := a.swap("cylinder_head", "new")
	eq(r.loose.size(), 4, "a new head comes without plugs")
	ok(not a.is_on("spark_plug_1"), "they are on the bench")
	ok(a.fit("spark_plug_1").ok, "and go into the new one there")

func test_ready_to_run() -> void:
	var a := _new()
	ok(a.ready().ok, "whole")
	_off(a, "oil_filter")
	eq(a.ready().why, "The oil filter is still off.", "part")
	_on(a, "oil_filter")
	eq(a.ready().why, "There is no oil in it.", "it ran out")
	a.fill("oil")
	ok(a.ready().ok, "whole again")

func test_the_key_tells_what_is_missing() -> void:
	var a := _new()
	eq(a.key().how, "", "whole: it starts")
	_off(a, "air_box")
	eq(a.key().how, "", "it runs without an air filter")
	ok(not a.ready().ok, "but nobody would drive it like that")
	_on(a, "air_box")
	_off(a, "spark_plug_1")
	eq(a.key().how, "crank", "no spark: it turns over")
	ok("spark plug" in a.key().why, "and says why: %s" % a.key().why)
	_on(a, "spark_plug_1")
	_off(a, "oil_filter")
	_on(a, "oil_filter")
	eq(a.key().how, "stop", "no oil: nobody turns the key")
	a.fill("oil")
	eq(a.key().how, "", "full again")

func test_the_pan_keeps_what_runs_out() -> void:
	var a := _new()
	a.pan_under(true)
	_off(a, "oil_filter")
	ok(a.has_caught("oil"), "it is in the pan")
	ok(not a.can_fill("oil").ok, "not while it would run out again: %s" % a.can_fill("oil").why)
	_on(a, "oil_filter")
	ok(a.can_fill("oil").ok, "now it can go in")
	a.fill("oil")
	ok(not a.has_caught("oil") and not a.can_fill("oil").ok, "once")
	a.pan_under(false)
	_off(a, "oil_filter")
	ok(not a.has_caught("oil"), "without the pan it is on the floor")

func test_old_saves_are_full_again() -> void:
	var a := _new()
	_off(a, "oil_filter")
	_on(a, "oil_filter")
	var d := a.to_dict()
	eq(Assembly.restore(data, d).state.fluids.oil, 0.0, "a new save keeps what you left empty")
	d.erase("caught")
	eq(Assembly.restore(data, d).state.fluids.oil, 1.0, "up to 0.2.7 nobody could fill it up")

# ---------- the same car, the same bolts ----------

func test_saves_in_the_middle_of_a_job() -> void:
	var a := _new({"signs": ["headGasket"], "rust": 0.6})
	a.pan_under(true)
	_off(a, "air_box")
	a.turn("valve_cover_1", "ratchet", -1000.0)
	a.turn("valve_cover_2", "ratchet", -100.0)
	a.treat("exhaust_nut_1", "penetrating_oil")
	a.advance(3.0)
	var b := Assembly.restore(data, JSON.parse_string(JSON.stringify(a.to_dict(), "", true, true)))
	ok(_same(a.to_dict(), b.to_dict()), "nothing lost")
	ok(b.fs("valve_cover_1").turn < 0.9 and is_equal_approx(b.fs("valve_cover_1").turn, a.fs("valve_cover_1").turn), "the bolt is where you left it")
	for x: Assembly in [a, b]:
		x.turn("valve_cover_1", "ratchet", -99999.0)
		x.turn("exhaust_nut_1", "ratchet", -30.0)
	ok(_same(a.to_dict(), b.to_dict()), "and they go on the same way")

## Godot's JSON reader loses the last digit of a double, so numbers are compared the way a bolt would.
func _same(x: Variant, y: Variant) -> bool:
	if x is Dictionary and y is Dictionary:
		return x.size() == y.size() and x.keys().all(func(k: Variant) -> bool: return y.has(k) and _same(x[k], y[k]))
	if x is Array and y is Array:
		return x.size() == y.size() and range(x.size()).all(func(i: int) -> bool: return _same(x[i], y[i]))
	if (x is float or x is int) and (y is float or y is int):
		return absf(x - y) < 1e-9
	return x == y

func test_a_save_from_before_a_part_existed() -> void:
	var a := _new()
	var d := a.to_dict()
	d.parts.erase("oil_filter")
	d.parts.valve_cover.fasteners.erase("valve_cover_6")
	d.parts["flux_capacitor"] = {"on": true, "fasteners": {}}
	var b := Assembly.restore(data, d)
	ok(b.is_on("oil_filter"), "it is there")
	eq(b.bolts_in("valve_cover").size(), 6, "all six")

func test_the_same_seed_gives_the_same_engine() -> void:
	var car := {"seed": 99, "signs": {"manifold": ["tick"]}, "trueMiles": 120000, "body": {"rustLevel": 0.7, "dirt": 0.5}}
	eq(Assembly.create(data, car).to_dict(), Assembly.create(data, car).to_dict(), "same")
	car.seed = 100
	var a := Assembly.create(data, car)
	ok(a.to_dict() != Assembly.create(data, {"seed": 99}).to_dict(), "another seed, another engine")
	ok(a.ps("exhaust_manifold").cond < 0.2, "the broken one looks broken")
	ok(a.ps("valve_cover").cond > 0.2, "the others do not")

func test_rust_makes_trouble_but_not_always() -> void:
	var rough := 0
	var tidy := 0
	for i in 60:
		var a := Assembly.create(data, {"seed": i * 7919 + 3, "rust": 0.85})
		var b := Assembly.create(data, {"seed": i * 7919 + 3, "rust": 0.2})
		for f: String in a.fasteners:
			rough += int(a.fs(f).state != "ok")
			tidy += int(b.fs(f).state != "ok")
	print("       stubborn or broken fasteners per engine: %.1f on a rough car, %.1f on a tidy one" % [rough / 60.0, tidy / 60.0])
	ok(rough / 60.0 > 1.0 and rough / 60.0 < 6.0, "a rough car has a few")
	ok(tidy / 60.0 < 0.3, "a tidy one hardly any")

func test_it_counts_the_minutes() -> void:
	var a := _new()
	_off(a, "valve_cover")
	var m := a.take_minutes()
	ok(m > 4.0 and m < 40.0, "valve cover off: %.1f minutes" % m)
	eq(a.take_minutes(), 0.0, "counted once")

func test_what_goes_on_next() -> void:
	var a := _new()
	_off(a, "head_gasket")
	eq(a.next_on(), "head_gasket", "the last one off is the first one on")
	eq(a.next_on(["head_gasket"]), "cylinder_head", "unless it has to wait")
	ok("valve_cover" in a.before("head_gasket") and "air_box" in a.before("head_gasket"), "everything before it, though it is off by now: %s" % [a.before("head_gasket")])
	# a valve goes into the head while that lies on the bench
	var pico := Assembly.create(Assembly.load_data("res://mech/data/engines/i4.json"), {"seed": 4, "rust": 0.0, "dirt": 0.0, "signs": []})
	pico.state.raised = "stands"
	var valve: String = pico.part_ids.filter(func(id: String) -> bool: return id == "valve_5")[0]
	_off(pico, valve)
	ok(pico.host_off(valve) != "", "the head is off with it")
	pico.swap(valve, "new")
	eq(pico.next_on(), valve, "the valve goes in before the head goes on")
