class_name Guide
## What to do next, and why something does not work. The only place that decides this: the hint key, the words beside a bolt,
## the lights on the parts and the first flip all ask here. It looks at the real state of the car every time and keeps no list of its own.
## An answer: {do, say (one sentence), how, part, bolts, bolt, tool, socket, buy (id of a tool to buy), fault, done}
## `do`: what the work mode knows (fit, take, tighten, loosen, pull, blocked, reach) or tool, buy_tool, buy_part, look, check, try, body, sell, ads, meet, none

const CHECK_SAY := {
	"panels": "Walk round the %s and look at the body.", "hood": "Look at the engine: open the hood of the %s.", "wheels": "Check the wheels of the %s.",
	"cabin": "Sit in the %s and look around inside.", "start": "Start the engine of the %s and listen.", "under": "Look underneath the %s.",
	"compression": "Take the compression tester to the %s.", "stethoscope": "Listen to the %s with the stethoscope.", "multimeter": "Measure the %s with the multimeter.",
	"ramps": "Get the %s up and look at it from below.", "scanner": "Plug the analyser into the %s."}
const DRIVE := "Take the %s for a test drive: some faults only show on the road."
const LOOKS: Array[String] = ["panels", "hood", "wheels", "cabin", "start", "under"]
## Names for work on the body, in the order it is done.
const BODY_SAY := {"wash": "Wash the %s. Dirt hides rust.", "grind": "Grind the rust off the %s until you see bright metal.", "dent": "Pull the dents out of the %s.",
	"prime": "Spray primer on the bare metal of the %s, or the rust comes back.", "spray": "Paint the primed spots of the %s."}

## Work with your own hands that no part in a box does for you, by `Repair.BY_HAND`.
const HAND_SAY := {"panel": "Hang it straight again.", "align": "Set the wheels straight.", "weld": "Weld a plate over it.", "pull": "Pull it straight."}

## Steps that want your hands on the engine, or a part or a tool for it. Anything else means that you are done there.
const HANDS: Array[String] = ["fit", "take", "drop", "tighten", "loosen", "pull", "blocked", "reach", "tool", "buy_tool", "buy_part", "again", "fill", "hoist_out", "hoist_in"]

## One button for everything, see mech/simple_hands.gd. The words are as short as the work then.
static func simple() -> bool:
	return Settings.get_value("gameplay", "wrench", "simple") == "simple"

static func level() -> String:
	return Settings.get_value("gameplay", "assist", "guided")

## "Press {key:interact}" with the key the player has for it.
static func words(text: String) -> String:
	for m in RegEx.create_from_string("\\{key:(\\w+)\\}").search_all(text):
		text = text.replace(m.get_string(), Controls.words(m.get_string(1), Settings.pad))
	return text

# ---------- the engine ----------

## The next step on the car that is being worked on. `goal`: a fault to stay with, whatever else is wrong (the first flip).
static func engine(repair: Repair, goal := "") -> Dictionary:
	var work := repair.work
	var asm := work.asm
	var c := repair.car.car
	var shelf: Array = (Game.extra_of(c).get("shelf", []) as Array).map(func(x: Dictionary) -> String: return x.part)
	var held: String = work.view.held
	if held != "" and not asm.ps(held).get("fresh", false) and asm.parts[held].get("cures", []).any(func(f: String) -> bool: return c.known.proven.has(f) and SimCar.has_fault(c, f)):
		return {"do": "drop", "part": held, "say": asm.about(held, "This {name} {is} the bad one. Put {it} down."), "how": "Press {key:interact}."}
	if goal != "" and SimCar.has_fault(c, goal) and not c.known.proven.has(goal):
		work.make_for(asm.cure_parts(goal)[0])
	var n := work.what_next()
	var busy: bool = n and n.do in ["fit", "tighten", "pull", "loosen", "blocked", "reach"]
	if busy:
		return _worded(repair, n)
	var bad: Array = [goal] if goal != "" else (c.known.proven as Array).filter(func(f: String) -> bool: return not SimFaults.FAULTS[f].benign)
	# Something is off and the fault is still there: the new part comes before everything goes back on.
	for f: String in bad:
		var want := asm.cure_parts(f).filter(func(p: String) -> bool: return not asm.ps(p).get("fresh", false) and not shelf.has(p))
		if want.is_empty() or not SimCar.has_fault(c, f) or (goal != "" and not c.known.proven.has(f)):
			continue
		var off := want.filter(func(p: String) -> bool: return not asm.is_on(p))
		if goal == "" and simple() and put_off(c, f):
			continue # it stays as it is
		var need := Toolkit.needs(asm, work.tools, f)
		# What is in the way is off already: now or never, or the lid would go on and come off again.
		var open: bool = goal == "" and simple() and off.is_empty() and need.is_empty() and pays(c, f) and SimCar.part_cost(c, f) * 1.5 < Game.g.cash and asm.before(want[0]).any(func(q: String) -> bool: return not asm.is_on(q))
		if off or n.is_empty() or open:
			var p: String = off[0] if off else want[0]
			var price := Assembly.price_of(asm.parts[p], "new", SimModels.MODELS[c.model].parts)
			if goal == "" and simple() and price > Game.g.cash:
				continue # no money for it: the old one goes back on
			if need and off.is_empty() and simple():
				return {"do": "buy_tool", "part": p, "buy": need[0], "fault": f, "price": Toolkit.item(need[0]).price, "say": "The %s is bad. To change it you need %s." % [asm.name_of(p), Toolkit.priced([need[0]])], "how": "Click to buy it."}
			if simple(): # all of them at once: nobody wants to open an engine four times for four pistons
				var all: Array = [p] if f in asm.data.get("cure_any", []) else want
				var sum := 0
				for q: String in all:
					sum += Assembly.price_of(asm.parts[q], "new", SimModels.MODELS[c.model].parts)
				if sum > Game.g.cash:
					all = [p]
					sum = price
				var many: bool = all.size() > 1 or asm.name_of(p).ends_with("s")
				return {"do": "buy_part", "part": p, "parts": all, "fault": f, "price": sum, "say": "The old %s %s bad. %s %s." % [asm.set_name_of(all), "are" if many else "is", "New ones cost" if many else "A new one costs", Facts.money(sum)], "how": "Click to buy %s." % ("them" if many else "it")}
			if need and off.is_empty():
				return {"do": "buy_tool", "part": p, "buy": need[0], "fault": f, "say": "The %s is bad, but you need %s to get at it." % [asm.name_of(p), Toolkit.priced(need)], "how": "The tool catalog is in the office."}
			return {"do": "buy_part", "part": p, "fault": f, "say": asm.about(p, "The old {name} {is} bad. Order a new one for %s.") % Facts.money(price), "how": "Press {key:notebook} to call the parts store from here."}
	if n:
		return _worded(repair, n)
	var dry := _dry(repair.car, true)
	if dry:
		return dry
	var maybe := _suspect(repair) if goal == "" else {}
	return maybe if maybe else after(repair.car, true)

## The words for a step of the hands, and what stands in its way: the wrong tool, or none at all.
static func _worded(repair: Repair, n: Dictionary) -> Dictionary:
	if simple():
		return _plainly(repair, n)
	var work := repair.work
	var asm := work.asm
	var name_ := asm.name_of(n.part)
	match n.do:
		"loosen", "tighten":
			var f: Dictionary = asm.fasteners[n.bolt]
			var s := asm.fs(n.bolt)
			if n.tool == "":
				var buy := Toolkit.lacks(work.tools, f, s)
				n.do = "buy_tool"
				n.buy = buy
				n.say = "This needs a %s, and you have none." % Toolkit.wants(f, s) if buy else n.tool_why
				n.how = "%s: %s in the tool catalog in the office." % [Toolkit.item(buy).name, Facts.money(Toolkit.item(buy).price)] if buy else "Try another tool on it, or look for another way in."
				return n
			var t := MechTools.tool_data(n.tool)
			if not n.have:
				n.next = n.do
				n.do = "tool"
				n.say = "Take the %s." % (Toolkit.wants(f, s) if n.socket > 0.0 and t.get("group", "") == "socket" and f.get("head", "") == "hex" and t.id == "ratchet" else MechTools.lower(t.name))
				if n.tool == "hand":
					n.say = "Put the %s away. This comes off with bare hands." % MechTools.lower(MechTools.tool_data(work.tool).name) if work.tool != "hand" else "Use your bare hands."
				n.how = n.tool_why if n.tool_why else "Press {key:tool_wheel} to pick it. It is marked."
				return n
			if t.kind == "treat":
				n.say = "Hold {key:use} on the bolt with the %s." % MechTools.lower(t.name)
				n.how = n.tool_why
				return n
			var many: String = " and ".join(Array(asm.count_text(n.bolts).split(" and ")).map(func(x: String) -> String: return x.trim_prefix("1 ")))
			n.say = ("Undo the %s of the %s." if n.do == "loosen" else "Do up the %s of the %s until %s.") % ([many, name_] if n.do == "loosen" else [many, name_, "they are tight" if n.bolts.size() > 1 else "it is tight"])
			if n.do == "loosen" and asm.holds_wet(n.part) and not asm.state.pan:
				n.how = "It is full of %s. Put the drain pan under the car first: press {key:tool_wheel}." % asm.wet(n.part)
				return n
			n.how = "Point at a lit one, hold {key:use} and %s." % ("move %s in the direction it turns" % ("the right stick" if Settings.pad else "the mouse") if work.manual() else "keep it down")
		"pull":
			n.say = asm.about(n.part, "The {name} {is} free. Take {it} out.")
			n.how = "Point at it and hold {key:use}, then pull it out."
		"fit":
			var c := asm.can_fit(n.part)
			n.how = "Point at the lit place and press {key:use}." if c.ok or c.soft else "Put it down with {key:interact} first."
			if not c.ok and "dirty" in c.why:
				n.say = asm.about(n.part, "The {name} {is} dirty. That would spoil the seal.")
				n.how = "Look at it closely with {key:inspect} and brush it clean with {key:use}."
			elif not c.ok and c.soft and float(asm.ps(n.part).get("face", 0.0)) > Assembly.STUCK:
				n.how = "Put it down, then rub the old rests off with the gasket scraper."
		"take":
			var c := asm.can_fit(n.part)
			n.say = asm.about(n.part, "The {name} go{es} back on now.") if c.ok or c.soft else c.why
			n.how = "Press {key:interact} to take it in your hand."
			if float(asm.ps(n.part).get("face", 0.0)) > Assembly.STUCK:
				n.say = "The old %s still sticks to the metal. Scrape it clean first." % name_
				n.how = "Take the gasket scraper and rub over the lit face with {key:use}."
		"blocked", "reach":
			n.say = asm.can_remove(n.part).why
			if n.do == "reach":
				n.how = _raise_how(work, asm, n.part)
				if n.how.begins_with("You need"):
					n.do = "buy_tool"
	return n

## The same step for the one button: which part, on or off. The rest happens by itself.
static func _plainly(repair: Repair, n: Dictionary) -> Dictionary:
	var work := repair.work
	var asm := work.asm
	n = _round_the_hoist(work, n)
	var p: String = n.part
	if n.do == "blocked":
		n = work._in_detail({"part": asm.path_to(p)[0], "say": ""})
		p = n.part
	n.how = "Click it. It glows."
	if n.do in ["hoist_out", "hoist_in"]:
		var out_: bool = n.do == "hoist_out"
		n.say = "The engine has to come out for the %s." % asm.name_of(p) if out_ else "That was everything. The engine goes back into the car."
		if out_ and not work.tools.owns("engine_hoist"):
			return _buy_first(n, "engine_hoist", "The engine has to come out. For that you need %s.")
		n.how = "Click to lift it out." if out_ else "Click to lower it in."
		return n
	if n.do == "reach":
		if not ["jack_stands", "lift"].any(work.tools.owns):
			return _buy_first(n, "ramps", "The car has to go up. For that you need %s.")
		n.say = asm.about(p, "The car has to go up for the {name}.")
		n.how = "Click to raise it."
		return n
	for fid: String in asm.ps(p).fasteners:
		var buy := Toolkit.lacks(work.tools, asm.fasteners[fid])
		if buy:
			return _buy_first(n, buy, asm.about(p, "For the {name} you need") + " %s.")
	if SimpleHands.kind_of(p) != "": # one click does all of them
		var all: Array = asm.part_ids.filter(func(q: String) -> bool: return SimpleHands.kind_of(q) == SimpleHands.kind_of(p))
		var name_ := asm.set_name_of(all)
		if all.size() > 1 and not "," in name_ and not " and " in name_:
			n.say = "Take out the %s." % name_ if n.do in ["loosen", "pull"] else "Tighten the %s." % name_ if n.do == "tighten" else ("Put in the new %s." if asm.ps(p).get("fresh", false) else "Put the %s back in.") % name_
			n.how = "Click. They glow one after the other."
			return n
	match n.do:
		"loosen", "pull":
			n.say = asm.about(p, "Take off the {name}.")
		"tighten":
			n.say = asm.about(p, "Tighten the {name}.")
		_:
			n.say = asm.about(p, "Put in the new {name}." if asm.ps(p).get("fresh", false) else "Put the {name} back on.")
			n.how = "Click where it glows."
	return n

static func _buy_first(n: Dictionary, tool: String, text: String) -> Dictionary:
	n.do = "buy_tool"
	n.buy = tool
	n.price = Toolkit.item(tool).price
	n.say = text % Toolkit.priced([tool])
	n.how = "Click to buy it."
	return n

## An engine that has to come out, or is out: what ties it to the car comes off before that, and goes on again after it is back.
static func _round_the_hoist(work: WorkMode, n: Dictionary) -> Dictionary:
	var asm := work.asm
	var ties: Array = asm.data.get("hoist", {}).get("off", [])
	if n.do == "reach" and not asm.state.engine_out and asm.path_to(n.part).any(func(q: String) -> bool: return asm.parts[q].get("where", "bay") == "stand"):
		var left: Array = asm.can_hoist().parts
		if left.is_empty():
			n.do = "hoist_out"
			return n
		return work._in_detail({"part": asm.path_to(left[0])[0], "say": ""})
	if asm.state.engine_out and n.do in ["take", "fit"] and (ties.has(n.part) or asm.stays(n.part) or not asm.can_fit(n.part).ok and not asm.can_fit(n.part).soft):
		var wait: Array = asm.part_ids.filter(func(q: String) -> bool: return ties.has(q) or asm.stays(q))
		for i in asm.part_ids.size():
			var next := asm.next_on(wait)
			if next == "":
				n.do = "hoist_in"
				return n
			var c := asm.can_fit(next)
			if c.ok or c.soft and not c.parts.any(func(q: String) -> bool: return wait.has(q)):
				return work._in_detail({"part": next, "say": ""})
			wait.append(next)
	return n

static func _raise_how(work: WorkMode, asm: Assembly, part: String) -> String:
	var where: String = asm.parts[part].get("where", "bay")
	if where == "stand" and not work.tools.owns("engine_hoist"):
		return "You need %s from the tool catalog in the office." % Toolkit.priced(["engine_hoist"])
	if where != "stand" and not ["floor_jack", "jack_stands", "lift"].any(work.tools.owns):
		return "You need %s from the tool catalog in the office." % Toolkit.priced(["ramps"])
	return "Step back with {key:cancel}, press {key:tool_wheel} and choose the %s." % ("engine hoist" if where == "stand" else "jack and stands")

static func _take_apart(repair: Repair, part: String, why := "") -> Dictionary:
	var asm := repair.work.asm
	var first: String = asm.path_to(part)[0]
	var n := repair.work._in_detail({"part": first, "say": ""})
	n = _worded(repair, n)
	n.say = why + n.say
	return n

## A sign without a cause: the part to take off that would settle it, when it is near and the hands can do it.
static func _suspect(repair: Repair) -> Dictionary:
	var c := repair.car.car
	var asm := repair.work.asm
	var best := ""
	var why := ""
	var far := 7 # not half the engine for a look
	for s: Dictionary in SimCar.suspicions(c):
		for f: String in s.causes:
			if c.known.cleared.has(f):
				continue
			for p: String in asm.part_ids:
				if asm.is_on(p) and f in asm.parts[p].get("shows", []) and asm.reach(p).ok and asm.path_to(p).size() < far and Toolkit.needs(asm, repair.work.tools, f).is_empty():
					far = asm.path_to(p).size()
					best = p
					why = "%s. The %s could be the cause: take it off and look. " % [SimFaults.SYMPTOMS[s.symptom].name, asm.name_of(p)]
	if best == "":
		return {}
	repair.work.make_for(best)
	var n := _take_apart(repair, best, why)
	n.look = best
	return n

## Everything is closed up again and something is missing that ran out.
static func _dry(car: Car, at_engine := false) -> Dictionary:
	for f: String in car.asm.state.fluids:
		if car.asm.can_fill(f).ok:
			if simple() and at_engine:
				return {"do": "fill", "fluid": f, "say": "There is no %s in the %s." % [f, Facts.short_name(car.car)], "how": "Click to put back what was caught." if car.asm.has_caught(f) else "Click to fill it up for %s." % Facts.money(Shop.FLUIDS[f][2])}
			return {"do": "fill", "fluid": f, "say": "There is no %s in the %s. Fill it up." % [f, Facts.short_name(car.car)], "how": "Press {key:tool_wheel} and choose it. What you caught in the pan goes back in." if car.asm.has_caught(f) else "Press {key:tool_wheel} and choose it."}
	return {}

# ---------- the car as a whole ----------

## Does this repair bring more than it costs? Somebody who waits for the car wants it right, whatever that costs.
static func pays(c: Dictionary, f: String) -> bool:
	return SimCar.part_cost(c, f) <= SimPlay.worth(Game.g, c, f).gain or not ordered(c).is_empty()

static var _later := {}

## The new part is there already.
static func _on_shelf(car: Car, f: String) -> bool:
	var want: Array = car.asm.cure_parts(f) if car.asm else []
	return (Game.extra_of(car.car).get("shelf", []) as Array).any(func(x: Dictionary) -> bool: return want.has(x.part))

## "Not now": the hint does not ask for the same thing again today. `thing`: a fault or a tool.
static func not_now(c: Dictionary, thing: String) -> void:
	_later["%s/%s/%s" % [Game.id, c.id, thing]] = int(Game.g.day)

static func put_off(c: Dictionary, thing: String) -> bool:
	return _later.get("%s/%s/%s" % [Game.id, c.id, thing], -1) == int(Game.g.day)

## What a car of yours still wants once the wrenches are down. `at_engine`: you stand with your head under the hood.
static func after(car: Car, at_engine := false) -> Dictionary:
	var c := car.car
	var name_ := Facts.short_name(c)
	var k: Dictionary = c.known
	var step_back := "Step back with {key:cancel} first." if at_engine else ""
	if car.asm:
		for r: Dictionary in car.asm.risks():
			if r.chance >= 0.25:
				return {"do": "again", "part": r.part, "say": r.why + " It would work loose on the road.", "how": "Click it. It glows." if at_engine and simple() else "Undo its bolts and do them up again, one after the other." if at_engine else "Go back to the engine: look at it and press {key:interact}."}
		if not at_engine and (car.asm.state.get("engine_out", false) or car.asm.part_ids.any(func(p: String) -> bool: return not car.asm.is_on(p) and not car.asm.ps(p).get("gone", false) and not car.asm.parts[p].get("optional", false))):
			return {"do": "engine", "say": "The %s is still in pieces. Go back to it and put it together." % name_, "how": "Look at the engine and press {key:interact}."}
		var dry := _dry(car, at_engine)
		if dry:
			return dry
	# What you mended you have to see for yourself. Once at the end is enough for all of it.
	var later := {}
	for f: String in k.fitted:
		if not k.proven.has(f) and not k.cleared.has(f):
			var id: Variant = SimNotebook.next_check(Game.g, c, f)
			if id != null and simple() and SimFaults.CHECKS[id].get("drive", false) and k.checks.any(func(x: String) -> bool: return SimMath.overlap(SimFaults.CHECKS[x].get("shows", []), SimFaults.FAULTS[f].signs.keys())):
				continue # one look at it is enough, nobody has to go out on the road as well
			if id != null and (later.is_empty() or SimFaults.CHECKS[later.check].get("drive", false)): # on the road last
				later = {"do": "try", "check": id, "fault": f, "say": "See if the repair worked. " + (DRIVE if SimFaults.CHECKS[id].get("drive", false) else CHECK_SAY[id]) % name_, "how": step_back}
	var open := false # something stays as it is
	var poor := false # because there is no money for it
	for f: String in k.proven:
		var x: Dictionary = SimFaults.FAULTS[f]
		if x.benign or not x.fixable or not SimCar.has_fault(c, f):
			continue
		if put_off(c, f) or not pays(c, f): # cheaper to say so
			open = true
			continue
		if simple() and SimCar.part_cost(c, f) > Game.g.cash and not _on_shelf(car, f):
			open = true
			poor = true
			continue
		var cost := Facts.money(SimCar.part_cost(c, f))
		var hands: bool = car.asm != null and not car.asm.cure_parts(f).is_empty()
		var need: Array = Toolkit.needs(car.asm, Repair.toolbox(), f) if hands else []
		if need and put_off(c, need[0]):
			open = true
			continue
		if need and simple() and Toolkit.item(need[0]).price > Game.g.cash:
			open = true
			poor = true
			continue
		if need and later:
			return later
		if need:
			return {"do": "buy_tool", "buy": need[0], "fault": f, "say": "%s: for this you need %s." % [x.name, Toolkit.priced(need)], "how": "The tool catalog is in the office. You can also sell the car with this fault and say so."}
		if hands and at_engine:
			continue # the engine's own part has said what there was to say
		if hands:
			return {"do": "engine", "fault": f}.merged(_way_to(car, f, x.name))
		if Repair.BY_HAND.has(f):
			return {"do": "buy_part", "fault": f, "say": "%s. %s" % [x.name, HAND_SAY[Repair.BY_HAND[f]]], "how": ("Stand next to the car and press {key:next_job}. What you need for it costs %s, and you start right away." if simple() else "Choose it in the parts store on the computer. What you need for it costs %s, and you start right away.") % cost}
		return {"do": "buy_part", "fault": f, "say": "%s. Order the part for %s and it is fitted right away." % [x.name, cost], "how": "Stand next to the car and press {key:next_job}." if simple() else "Parts are on the computer in the office."}
	if later:
		return later
	for s: Dictionary in SimCar.suspicions(c):
		for f: String in s.causes:
			var id: Variant = null if k.cleared.has(f) else SimNotebook.next_check(Game.g, c, f)
			if id != null:
				var drive: bool = SimFaults.CHECKS[id].get("drive", false)
				if drive and simple() and LOOKS.any(func(x: String) -> bool: return not k.checks.has(x)):
					continue # what you can see standing still comes first
				return {"do": "check", "check": id, "say": "%s: you do not know why yet. %s" % [SimFaults.SYMPTOMS[s.symptom].name, (DRIVE if drive else CHECK_SAY[id]) % name_], "how": step_back}
	for id in LOOKS:
		if not k.checks.has(id):
			return {"do": "check", "check": id, "say": "You have not looked everywhere. " + CHECK_SAY[id] % name_, "how": step_back}
	var b := body_step(car)
	if b:
		b.say = ("The engine is in order as far as you know. " if at_engine else "") + b.say
		b.how = step_back if step_back else b.how
		return b
	var why := _find_out(c)
	if why:
		why.how = step_back if step_back else why.how
		return why
	if SimCar.suspicions(c):
		var s: Dictionary = SimCar.suspicions(c)[0]
		for id: String in SimFaults.CHECKS:
			var x: Dictionary = SimFaults.CHECKS[id]
			if x.has("tool") and not Game.g.tools.has(x.tool) and SimMath.overlap(x.settles, s.causes):
				return {"do": "sell", "done": true, "say": "%s: %s would tell you why." % [SimFaults.SYMPTOMS[s.symptom].name, Toolkit.priced([x.tool])], "how": "Or put the car up for sale and say what you know."}
	return {"do": "sell", "done": true, "say": ("You have no money for the rest. Put the %s up for sale, and say what is still wrong with it." if poor else "That is enough for the %s. Put it up for sale, and say what is still wrong with it." if open else "Nothing you know of is left to do on the %s. Put it up for sale.") % name_, "how": "Look at the body and press {key:interact}, then choose \"Put it up for sale\"." if not at_engine else step_back}

## A sign without a cause makes people pay less than most causes would. Is there a tool that pays for itself with this one car?
static func _find_out(c: Dictionary) -> Dictionary:
	var best := {}
	var most := 0.0
	for s: Dictionary in SimCar.suspicions(c):
		for id: String in SimFaults.CHECKS:
			var x: Dictionary = SimFaults.CHECKS[id]
			if not x.has("tool") or Game.g.tools.has(x.tool) or put_off(c, x.tool) or c.known.checks.has(id) or not s.causes.all(func(f: String) -> bool: return c.known.cleared.has(f) or f in x.settles):
				continue
			var price: float = SimFaults.TOOLS[x.tool].cost
			var gain := SimPlay.known_gain(Game.g, c, s.causes)
			if gain > price * 1.25 and Game.g.cash > price * 1.5 and gain - price > most:
				most = gain - price
				best = {"do": "buy_tool", "buy": x.tool, "say": "%s, and you do not know why. With %s you find out, and people pay about %s more when you can tell them." % [SimFaults.SYMPTOMS[s.symptom].name, Toolkit.priced([x.tool]), Facts.money(SimCar.round_money(gain))],
					"how": "The tool catalog is in the office."}
	return best

## Where on the car a repair begins. Not every part is under the hood.
static func _way_to(car: Car, f: String, name_: String) -> Dictionary:
	var p: String = car.asm.cure_parts(f)[0]
	var up: bool = car.asm.state.get("raised", "") != ""
	match car.asm.parts[p].get("where", "bay"):
		"wheel", "under":
			var wheel: bool = car.asm.parts[p].get("where", "") == "wheel"
			if not up:
				return {"say": "%s. First the %s has to go up on stands." % [name_, Facts.short_name(car.car)], "how": "Press {key:tool_wheel} and choose the jack and stands.", "zone": "wheel_fl"}
			return {"say": "%s. %s" % [name_, "Work on it at the wheel." if wheel else "Work on it from below."], "how": "Look at %s and press {key:interact}." % ("a wheel" if wheel else "the underside"), "zone": "wheel_fl" if wheel else "under"}
		"cabin":
			return {"say": "%s. That is inside the car." % name_, "how": "Look at the engine and press {key:interact}. There {key:hint} takes you to it."}
	return {"say": "%s. Open the hood and work on it." % name_, "how": "Look at the engine and press {key:interact}."}

# ---------- the business ----------

## The order you took that this car would do for, or {}.
static func ordered(c: Dictionary) -> Dictionary:
	for o: Dictionary in SimOrders.taken(Game.g):
		if SimOrders.fits(o, c):
			return o
	return {}

## The car is ready. Is it for somebody who is waiting for it?
static func _hand_over(car: Car) -> Dictionary:
	var c := car.car
	var o := ordered(c)
	if o.is_empty():
		return {}
	var who := Facts.first(o.name)
	var rows: Array = SimOrders.needs(o, c).filter(func(n: Dictionary) -> bool: return n.state != "ok")
	for row: Dictionary in rows:
		var n := _settle(c, row)
		if n:
			n.say = "%s asked for this: %s. You do not know yet. %s" % [who, String(row.name).to_lower(), n.say]
			return n
	for row: Dictionary in rows:
		if row.state == "bad": # they will find it, and you knew
			var n := _put_right(car, row)
			if n:
				n.say = "%s asked for this: %s. %s" % [who, String(row.name).to_lower(), n.say]
				return n
			return {"do": "sell", "done": true, "say": "%s would send this one back: %s. Put it up for sale for somebody else." % [who, String(row.why).to_lower()], "how": "Look at the body and press {key:interact}, then choose \"Put it up for sale\"."}
	if Game.hours_left() < SimOrders.ORDER_HOURS:
		return {"do": "night", "done": true, "say": "The %s is for %s. It is too late to hand it over today." % [Facts.short_name(c), who], "how": "Close up for the night at the side door."}
	var open: Array = rows.map(func(n: Dictionary) -> String: return String(n.name).to_lower())
	return {"do": "deliver", "order": o.id, "done": true, "say": "%s ordered a car like this one and pays %s. %s" % [who, Facts.money(o.pay), "Everything on the list is right." if open.is_empty() else "You are not sure about this: %s. They may send it back." % Facts.listed(open)], "how": "Pick up the phone in the office to hand it over."}

## What to do about the looks of a car when somebody asked for them, or {} when your hands cannot change it.
static func _put_right(car: Car, row: Dictionary) -> Dictionary:
	var name_ := Facts.short_name(car.car)
	var how := "Press {key:tool_wheel} to take the tool, then hold {key:use} on the car."
	if row.id == "paint":
		return {"do": "body", "tool": "grind", "hidden": true, "say": "There is rust under the paint of the %s. Grind where the magnet falls off, until you see bright metal." % name_, "how": how}
	if row.id != "looks":
		return {}
	match SimOrders._low_body(car.car)[0].id:
		"dents":
			if Game.g.cash >= Toolkit.item("dent").price:
				return {"do": "buy_tool", "buy": "dent", "say": "For the dents in the %s you need %s." % [name_, Toolkit.priced(["dent"])], "how": "The tool catalog is in the office."}
		"mismatch":
			return {"do": "body", "tool": "spray", "say": "One panel of the %s has another color. Paint it." % name_, "how": how}
		"patchy":
			return {"do": "body", "tool": "spray", "all": true, "say": "Old and new paint show side by side on the %s. Paint all of it." % name_, "how": how}
	return {}

## How to find out about one line on the list of an order, or {} when you know or cannot pay for the tool.
static func _settle(c: Dictionary, row: Dictionary) -> Dictionary:
	var name_ := Facts.short_name(c)
	if row.id == "paint" and row.state == "unknown":
		return {"do": "magnet", "say": "Go over the paint of the %s with the magnet." % name_, "how": "Press {key:tool_wheel} to take it."}
	var ids: Array = row.checks.duplicate()
	if row.state == "doubt":
		for s: Dictionary in SimCar.suspicions(c):
			for f: String in s.causes:
				if SimOrders._of_area(row.id).any(func(x: Dictionary) -> bool: return x.id == f) and not c.known.cleared.has(f):
					ids.append_array(SimFaults.CHECKS.keys().filter(func(i: String) -> bool: return SimFaults.CHECKS[i].get("settles", []).has(f) and not c.known.checks.has(i)))
	for id: String in ids:
		if SimGame.can_check(Game.g, id):
			return {"do": "check", "check": id, "say": (DRIVE if SimFaults.CHECKS[id].get("drive", false) else CHECK_SAY[id]) % name_, "how": ""}
	for id: String in ids:
		var tool: String = SimFaults.CHECKS[id].get("tool", "")
		if tool != "" and not Game.g.tools.has(tool) and Game.g.cash >= SimFaults.TOOLS[tool].cost:
			return {"do": "buy_tool", "buy": tool, "say": "To find out you need %s." % Toolkit.priced([tool]), "how": "The tool catalog is in the office. You can also hand the car over as it is, but they may send it back."}
	return {}

## Nothing is left to do on the cars at home. What is there to do with the rest of the day?
static func day(shop: Shop) -> Dictionary:
	var g := Game.g
	var left: float = Game.hours_left()
	var room := SimGame.has_room(g)
	var sale: int = g.cars.size()
	var begin := "You have no car." if sale == 0 else "Your %s is up for sale, and you have room for another car." % Facts.short_name(g.cars[0]) if sale == 1 else "Your cars are up for sale, and you have room for another one."
	if Game.free: # no business here: any car is one click away
		return {"do": "pick", "say": "There is no car here. Pick one to work on.", "how": "Press {key:next_job} and choose."} if sale == 0 else {"do": "night", "say": "%s up for sale. Buyers come in the morning." % ("Your %s is" % Facts.short_name(g.cars[0]) if sale == 1 else "Your cars are"),
			"how": "Close up for the night at the side door. For one more car to work on, press {key:cancel} and choose \"Another car\"."}
	var heard: Array = Game.extra.get("heard", [])
	if SimOrders.offers(g).any(func(o: Dictionary) -> bool: return not heard.has(o.id)):
		return {"do": "order", "say": "Somebody is looking for a certain car. Hear what they pay for it.", "how": "Pick up the phone in the office."}
	if room and left >= SimGame.VISIT_HOURS:
		for o: Dictionary in SimOrders.taken(g):
			for l: Dictionary in g.listings:
				if SimOrders.fits(o, l.car) and l.ask * 0.8 <= minf(g.cash, o.pay * 0.7) and not l.get("seen", false): # the work on it has to fit in as well
					return {"do": "ads", "ad": l.id, "say": "%s pays %s for a %s, and there is one in the paper for %s." % [Facts.first(o.name), Facts.money(o.pay), SimModels.MODELS[o.model].name, Facts.money(l.ask)], "how": "Look at the ads on the computer in the office."}
	if room and g.auction and g.cash >= 1500.0 and (g.auction.entered or left >= SimGame.AUCTION_HOURS) and g.auction.lots.any(func(l: Dictionary) -> bool: return not l.done):
		return {"do": "auction", "say": begin + " There is a car auction today.", "how": "The computer in the office takes you there. You can look at every car before you bid."}
	var near: Array = g.listings.filter(func(l: Dictionary) -> bool: return l.ask * 0.8 <= g.cash and not l.get("seen", false))
	if room and near and left >= SimGame.VISIT_HOURS:
		return {"do": "ads", "say": begin + " Look at the ads on the computer in the office.", "how": "You have %s, and %s in the paper within your reach." % [Facts.money(g.cash), "one car is" if near.size() == 1 else "%d cars are" % near.size()]}
	var out := {"do": "night", "how": "Close up for the night at the side door."}
	if sale:
		out.say = "Your car is up for sale. Buyers come in the morning." if sale == 1 else "Your cars are up for sale. Buyers come in the morning."
		var c: Dictionary = g.cars[0]
		if sale == 1 and c.get("listedDay", g.day) < g.day: # it stood outside last night as well
			var fair := SimPlay.fetch(g, c)
			out.say = "The %s is not sold yet. %s" % [Facts.short_name(c), "Your sign says %s, and people pay about %s. Ask for less, or wait another night." % [Facts.money(c.price), Facts.money(SimCar.round_money(fair))] if c.price > fair * 1.12 else "Somebody else may come tomorrow."]
	elif near.is_empty():
		out.say = "No car in the paper is within your reach today. " + ("Something will turn up in the morning." if Lifeline.on() and sale == 0 else "New ads come in the morning.")
	else:
		out.say = "It is too late to go and see a car today."
	var rent: float = 0.0 if g.ownsLot or Game.free else SimGame.bay_info(g).rent
	var next: int = int(g.bay) + 1
	if Lifeline.owed() > 0.0:
		out.how += " You still owe the landlord %s. It comes off your next sale." % Facts.money(Lifeline.owed())
		if g.cash < rent and Facts.rent_days(g) <= 2 and g.cars:
			out.how += " The next rent, %s, is due %s. Sell a car before that, or the landlord takes one." % [Facts.money(rent), Facts.in_days(Facts.rent_days(g))]
	elif g.cash < rent and Facts.rent_days(g) <= 2:
		out.how += " Mind the rent: %s is due %s, and you have %s." % [Facts.money(rent), Facts.in_days(Facts.rent_days(g)), Facts.money(g.cash)]
		if Lifeline.on():
			out.how += " If it is not enough, the landlord waits once."
	elif not room and next < SimGame.BAYS.size() and g.cash >= SimGame.BAYS[next].price * 1.5:
		out.how += " You could also rent one more bay for %s and work on more cars at once. That is in the catalog in the office." % Facts.money(SimGame.BAYS[next].price)
	return out

## The next job on the paint, by what the body still wants.
static func body_step(car: Car) -> Dictionary:
	var m: Dictionary = car.car.body.metrics
	var next := ""
	var over: Dictionary = car.surface.cleared if car.surface else {} # what is left there no hand can get at
	var dents: bool = car.car.body.dents.any(func(d: Dictionary) -> bool: return d["out"] < 1)
	if m.dirt > 0.05 and not over.has("wash"):
		next = "wash"
	elif m.rust > 0.004 and not over.has("grind"):
		next = "grind"
	elif dents and Toolkit.has("dent"):
		next = "dent"
	elif m.bare > 0.004 and not over.has("prime"):
		next = "prime"
	elif m.primer > 0.004 and not over.has("spray"):
		next = "spray"
	if next == "" and dents and not put_off(car.car, "dent"):
		var t := Toolkit.item("dent")
		var gain := 0.0
		for l: Dictionary in SimPlay.work_left(Game.g, car.car).lines:
			gain += l.gain if l.id == "dents" else 0.0
		if gain > t.price * 1.25 and Game.g.cash > t.price * 1.5:
			return {"do": "buy_tool", "buy": "dent", "say": "The dents take about %s off the %s. To pull them out you need a %s." % [Facts.money(SimCar.round_money(gain)), Facts.short_name(car.car), Toolkit.priced(["dent"])], "how": "The tool catalog is in the office."}
	if next == "":
		return {}
	if next in ["grind", "prime", "spray"] and simple() and Game.g.cash < 20.0: # paint costs money, and bare metal is worse than old paint
		return {}
	if not Toolkit.has(next):
		return {}
	return {"do": "body", "tool": next, "say": BODY_SAY[next] % Facts.short_name(car.car), "how": "Press {key:tool_wheel} to take the tool, then hold {key:use} on the car."}

## The next step for somebody who stands around at home.
static func home(shop: Shop) -> Dictionary:
	var g := Game.g
	if shop.repair.work.active:
		return engine(shop.repair)
	if g.visits and Game.hours_left() >= SimGame.BUYER_HOURS:
		var who: String = g.visits[0].name
		return {"do": "meet", "say": "%s %s here about a car. Go and talk to them." % [who, "are" if " and " in who else "is"], "how": "They stand next to it, outside."}
	if g.mail:
		return {"do": "letter", "say": "%s is not happy with the %s you sold. There is a letter about it." % [Facts.first(g.mail[0].name), g.mail[0].car], "how": "Read your mail on the computer in the office and answer it."}
	var near := shop.nearest()
	var here: Array = shop.cars.values().filter(func(c: Car) -> bool: return c.car.get("status", "bay") == "bay")
	if near and near.car.get("status", "bay") == "bay":
		here.erase(near)
		here.push_front(near)
	var rest := {}
	for c: Car in here:
		var n := _for(c, after(c))
		if n.do != "night" and (not n.get("done", false) or c == near):
			return n
		if rest.is_empty() or rest.do == "night": # a car that waits for the morning. Another one may still need you
			rest = n
	return rest if rest else day(shop)

static func _for(c: Car, n: Dictionary) -> Dictionary:
	if n.get("done", false):
		var o := _hand_over(c)
		if o:
			n = o
	n.car = c
	return n

## At a seller's place.
static func visit(v: Visit) -> Dictionary:
	var k: Dictionary = v.car.car.known
	for id: String in LOOKS:
		if not k.checks.has(id) and v.refusal(v.car, id) == "":
			return {"do": "check", "check": id, "say": CHECK_SAY[id] % Facts.short_name(v.car.car), "how": "What you find now is a reason to pay less."}
	var most := SimPlay.break_even(Game.g, v.car.car)
	if most < v.l.ask * HOPELESS and not v.agreed():
		return {"do": "leave", "say": "Leave this one. %s" % ("It is worth %s to you at most, and they want %s." % [Facts.money(SimCar.round_money(most)), Facts.money(v.l.ask)] if most > 0.0 else "It would cost more to put right than it brings."),
			"how": "There are other cars in the paper. Your moped takes you home."}
	return {"do": "talk", "say": "Talk to %s about the price." % Facts.first(v.l.sellerName), "how": "Everything you found is on your side."}

## Nobody comes down further than this, whatever you have found.
const HOPELESS := 0.35

## On a test drive: one thing after the other, until the list is done. `stood`: it has not been out of the garage yet.
static func drive(d: Driver, stood: bool) -> Dictionary:
	var c := d.car
	if not c.engine_on:
		if d.cranking > 0.0:
			return {}
		if d.wont() != "":
			return {"say": "It does not start. Get out and see why.", "how": "Press {key:interact}."}
		return {"say": "Start the engine.", "how": "Press {key:inspect}."}
	var left: Array = SimFaults.CHECKS.keys().filter(func(id: String) -> bool: return SimFaults.CHECKS[id].get("drive", false) and not c.car.known.checks.has(id))
	if left.is_empty():
		return {"say": "That was all of it. Stop and get out.", "how": "Hold {key:brake}, then press {key:interact}. The car is back in its place by itself."}
	if stood:
		return {"say": "Drive out on the road.", "how": "{key:gas} goes, {key:brake} stops and backs up, {key:steer_left} and {key:steer_right} steer."}
	for id: String in ROAD:
		if id in left:
			if not d.fast_enough(id):
				return {"say": "Go a little faster.", "how": "%s Keep {key:gas} down." % ROAD[id][2]}
			return {"say": ROAD[id][0], "how": ROAD[id][1], "part": d.part_of(id)}
	return {}

const ROAD := {"gears": ["Speed up until it is in third gear.", "Keep {key:gas} down."], "floorIt": ["Press the gas all the way.", "Keep {key:gas} down for three seconds."],
	"brakeHard": ["Now brake hard.", "Hold {key:brake} until it stands.", "Next you brake hard."], "handsOff": ["Let go of the wheel.", "Do not steer for three seconds, and see if it stays straight.", "Next you let go of the wheel, on a straight road."],
	"potholes": ["Drive over something rough.", "Potholes, a curb or the grass. Three good bumps."]}

# ---------- what the words beside a part say ----------

## Adds `lines` and `next` to what the work mode tells about the thing under the pointer.
static func explain(repair: Repair, i: Dictionary) -> Dictionary:
	if i.get("kind", "") == "" or i.kind == "fit" or level() == "expert" or simple() or repair.work.asm == null:
		return i
	var out := i.duplicate()
	var asm := repair.work.asm
	var lines: Array = []
	var next: Array = []
	if i.kind == "fastener":
		var f: Dictionary = asm.fasteners[i.id]
		var s := asm.fs(i.id)
		var kind: String = {"hex": "%s %s" % [i.size, i.type]}.get(f.get("head", "hex"), "%s %s" % [String(i.size).capitalize() if f.head in ["slotted"] else i.size, i.type]) if f.get("head", "") != "hand" else String(i.type).capitalize()
		lines.append(["Fastener", kind, ""])
		lines.append(["Tightness", _tightness(s), "bad" if s.state in ["seized", "snapped", "rounded", "stripped", "missing"] else ""])
		var buy := Toolkit.lacks(repair.work.tools, f, s)
		lines.append(["Needs", Facts.up(Toolkit.wants(f, s)), "bad" if buy else ""])
		if buy:
			out.why = "You have none of these. %s, %s, is in the tool catalog." % [Toolkit.item(buy).name, Facts.money(Toolkit.item(buy).price)]
		else:
			_in_hand(repair, lines, next, i.get("tool_ok", true) and i.get("tool_why", "") == "")
	elif i.kind == "part":
		var cond := condition(repair, i.id)
		lines.append(["Condition", cond[0], cond[1]])
		out.broken = cond[1] == "bad" and asm.is_on(i.id)
		if i.on:
			var bolts: Array = i.bolts if i.get("bolts", []) else asm.bolts_in(i.id)
			lines.append(["Fasteners left", str(bolts.size()), "" if bolts else "good"])
			if i.get("blockers", []):
				lines.append(["First take off", Facts.up(asm.list_text(i.blockers).trim_prefix("the ")), "warn"])
			elif bolts and i.verb != "Clean":
				var f: Dictionary = asm.fasteners[bolts[0]]
				lines.append(["Needs", Facts.up(Toolkit.wants(f, asm.fs(bolts[0]))), "bad" if Toolkit.lacks(repair.work.tools, f, asm.fs(bolts[0])) else ""])
				_in_hand(repair, lines, next, MechTools.accepts(MechTools.tool_data(repair.work.tool), f, asm.fs(bolts[0]), true).ok and (f.get("head", "") != "hex" or MechTools.tool_data(repair.work.tool).get("group", "") != "socket" or absf(repair.work.socket - float(f.size)) < 0.3))
	next.append(["next_job", "Show the next step"])
	out.lines = lines
	out.next = next
	return out

static func _in_hand(repair: Repair, lines: Array, next: Array, ok: bool) -> void:
	var t := MechTools.tool_data(repair.work.tool)
	lines.append(["In your hand", "%s%s" % [t.name, ", %s mm" % MechTools.num(repair.work.socket) if t.get("group", "") == "socket" else ""], "good" if ok else "warn"])
	if not ok:
		next.append(["tool_wheel", "Pick the right tool"])

static func _tightness(s: Dictionary) -> String:
	match s.state:
		"seized": return "Rusted solid"
		"snapped": return "Snapped off"
		"rounded": return "Corners gone"
		"missing": return "Missing"
		"stripped": return "Thread stripped"
	var t := Assembly.total(s)
	return "Tight" if t >= Assembly.SNUG else "Hand tight" if t > 0.02 else "Loose, still screwed in" if s.turn > 0.2 else "Out"

## What you know about a part, and no more: [words, state]. A fault nobody has found yet is not given away here.
static func condition(repair: Repair, part: String) -> Array:
	var asm := repair.work.asm
	var k: Dictionary = repair.car.car.known
	var s := asm.ps(part)
	if not s.on or s.get("fresh", false):
		var w: String = asm.describe(part).word
		return ["New" if s.get("fresh", false) else w if w else "Fine", "good" if s.get("fresh", false) or s.cond >= 0.45 else "bad"]
	var cures: Array = asm.parts[part].get("cures", [])
	if cures.any(func(f: String) -> bool: return k.proven.has(f)):
		return ["Broken", "bad"]
	if SimCar.suspicions(repair.car.car).any(func(x: Dictionary) -> bool: return x.causes.any(func(f: String) -> bool: return cures.has(f) and not k.cleared.has(f))):
		return ["Under suspicion", "warn"]
	if cures and cures.all(func(f: String) -> bool: return k.cleared.has(f)):
		return ["Fine", "good"]
	return ["Not known", ""] if cures else ["Looks all right", ""]

## What to light up for a step: {id or "bolt:"+id: kind}
static func lights(asm: Assembly, n: Dictionary, goal := false) -> Dictionary:
	var out := {}
	var color := "goal" if goal else "ready"
	for b: String in n.get("bolts", []):
		out["bolt:" + b] = color
	var p: String = n.get("part", "")
	if simple():
		if p != "" and asm.parts.has(p) and n.do in HANDS:
			out[p] = "click"
			for b: String in asm.ps(p).fasteners if asm.is_on(p) else []:
				out["bolt:" + b] = "click"
		return out
	if p != "" and asm.parts.has(p) and n.do in ["pull", "take", "fit", "drop", "reach", "blocked", "buy_part"]:
		out[p] = "stop" if n.do in ["reach", "blocked"] else color
	return out
