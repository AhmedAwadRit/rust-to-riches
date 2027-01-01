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

## Steps that want your hands on the engine, or a part or a tool for it. Anything else means that you are done there.
const HANDS: Array[String] = ["fit", "take", "drop", "tighten", "loosen", "pull", "blocked", "reach", "tool", "buy_tool", "buy_part", "again", "fill"]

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
		if off or n.is_empty():
			var p: String = off[0] if off else want[0]
			var price := Assembly.price_of(asm.parts[p], "new", SimModels.MODELS[c.model].parts)
			var need := Toolkit.needs(asm, work.tools, f)
			if need and off.is_empty():
				return {"do": "buy_tool", "part": p, "buy": need[0], "fault": f, "say": "The %s is bad, but you need %s to get at it." % [asm.name_of(p), Toolkit.priced(need)], "how": "The tool catalog is in the office."}
			return {"do": "buy_part", "part": p, "fault": f, "say": asm.about(p, "The old {name} {is} bad. Order a new one for %s.") % Facts.money(price), "how": "Press {key:notebook} to call the parts store from here."}
	if n:
		return _worded(repair, n)
	var dry := _dry(repair.car)
	if dry:
		return dry
	var maybe := _suspect(repair) if goal == "" else {}
	return maybe if maybe else after(repair.car, true)

## The words for a step of the hands, and what stands in its way: the wrong tool, or none at all.
static func _worded(repair: Repair, n: Dictionary) -> Dictionary:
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
static func _dry(car: Car) -> Dictionary:
	for f: String in car.asm.state.fluids:
		if car.asm.can_fill(f).ok:
			return {"do": "fill", "fluid": f, "say": "There is no %s in the %s. Fill it up." % [f, Facts.short_name(car.car)], "how": "Press {key:tool_wheel} and choose it. What you caught in the pan goes back in." if car.asm.has_caught(f) else "Press {key:tool_wheel} and choose it."}
	return {}

# ---------- the car as a whole ----------

## What a car of yours still wants once the wrenches are down. `at_engine`: you stand with your head under the hood.
static func after(car: Car, at_engine := false) -> Dictionary:
	var c := car.car
	var name_ := Facts.short_name(c)
	var k: Dictionary = c.known
	var step_back := "Step back with {key:cancel} first." if at_engine else ""
	if car.asm:
		for r: Dictionary in car.asm.risks():
			if r.chance >= 0.25:
				return {"do": "again", "part": r.part, "say": r.why + " It would work loose on the road.", "how": "Undo its bolts and do them up again, one after the other." if at_engine else "Go back to the engine: look at it and press {key:interact}."}
		if not at_engine and (car.asm.state.get("engine_out", false) or car.asm.part_ids.any(func(p: String) -> bool: return not car.asm.is_on(p) and not car.asm.ps(p).get("gone", false) and not car.asm.parts[p].get("optional", false))):
			return {"do": "engine", "say": "The %s is still in pieces. Go back to it and put it together." % name_, "how": "Look at the engine and press {key:interact}."}
		var dry := _dry(car)
		if dry:
			return dry
	# What you mended you have to see for yourself.
	for f: String in k.fitted:
		if not k.proven.has(f) and not k.cleared.has(f):
			var id: Variant = SimNotebook.next_check(Game.g, c, f)
			if id != null:
				var drive: bool = SimFaults.CHECKS[id].get("drive", false)
				return {"do": "try", "check": id, "fault": f, "say": "See if the repair worked. " + (DRIVE if drive else CHECK_SAY[id]) % name_, "how": step_back}
	for f: String in k.proven:
		var x: Dictionary = SimFaults.FAULTS[f]
		if x.benign or not x.fixable or not SimCar.has_fault(c, f):
			continue
		var hands: bool = car.asm != null and not car.asm.cure_parts(f).is_empty()
		var need: Array = Toolkit.needs(car.asm, Repair.toolbox(), f) if hands else []
		if need:
			return {"do": "buy_tool", "buy": need[0], "fault": f, "say": "%s: for this you need %s." % [x.name, Toolkit.priced(need)], "how": "The tool catalog is in the office. You can also sell the car with this fault and say so."}
		if hands and at_engine:
			continue # the engine's own part has said what there was to say
		return {"do": "engine" if hands else "buy_part", "fault": f, "say": "%s. %s" % [x.name, "Open the hood and work on it." if hands else "Order the part and it is fitted right away."],
			"how": "Look at the engine and press {key:interact}." if hands else "Parts are on the computer in the office."}
	for s: Dictionary in SimCar.suspicions(c):
		for f: String in s.causes:
			var id: Variant = null if k.cleared.has(f) else SimNotebook.next_check(Game.g, c, f)
			if id != null:
				var drive: bool = SimFaults.CHECKS[id].get("drive", false)
				return {"do": "check", "check": id, "say": "%s: you do not know why yet. %s" % [SimFaults.SYMPTOMS[s.symptom].name, (DRIVE if drive else CHECK_SAY[id]) % name_], "how": step_back}
	for id in LOOKS:
		if not k.checks.has(id):
			return {"do": "check", "check": id, "say": "You have not looked everywhere. " + CHECK_SAY[id] % name_, "how": step_back}
	var b := body_step(car)
	if b:
		b.say = ("The engine is in order as far as you know. " if at_engine else "") + b.say
		b.how = step_back if step_back else b.how
		return b
	if SimCar.suspicions(c):
		var s: Dictionary = SimCar.suspicions(c)[0]
		for id: String in SimFaults.CHECKS:
			var x: Dictionary = SimFaults.CHECKS[id]
			if x.has("tool") and not Game.g.tools.has(x.tool) and SimMath.overlap(x.settles, s.causes):
				return {"do": "sell", "done": true, "say": "%s: %s would tell you why." % [SimFaults.SYMPTOMS[s.symptom].name, Toolkit.priced([x.tool])], "how": "Or put the car up for sale and say what you know."}
	return {"do": "sell", "done": true, "say": "Nothing you know of is left to do on the %s. Put it up for sale." % name_, "how": "Look at the body and press {key:interact}, then choose Sell." if not at_engine else step_back}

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
	if next == "":
		return {}
	if not Toolkit.has(next):
		return {}
	return {"do": "body", "tool": next, "say": BODY_SAY[next] % Facts.short_name(car.car), "how": "Press {key:tool_wheel} to take the tool, then hold {key:use} on the car."}

## The next step for somebody who stands around at home.
static func home(shop: Shop) -> Dictionary:
	var g := Game.g
	if shop.repair.work.active:
		return engine(shop.repair)
	if g.visits:
		return {"do": "meet", "say": "%s is here about a car. Go and talk to them." % g.visits[0].name, "how": "They stand next to it, outside."}
	var near := shop.nearest()
	var here: Array = shop.cars.values().filter(func(c: Car) -> bool: return c.car.get("status", "bay") == "bay")
	if near and near.car.get("status", "bay") == "bay":
		here.erase(near)
		here.push_front(near)
	for c: Car in here:
		var n := after(c)
		if not n.get("done", false) or c == near:
			n.car = c
			return n
	if here:
		var n := after(here[0])
		n.car = here[0]
		return n
	if g.cars:
		return {"do": "night", "say": "Your car is up for sale. Buyers come in the morning.", "how": "Close up for the night at the side door."}
	return {"do": "ads", "say": "You have no car. Look at the ads on the computer in the office.", "how": ""}

## At a seller's place.
static func visit(v: Visit) -> Dictionary:
	var k: Dictionary = v.car.car.known
	for id: String in LOOKS:
		if not k.checks.has(id) and id != "start" and v.refusal(v.car, id) == "":
			return {"do": "check", "check": id, "say": CHECK_SAY[id] % Facts.short_name(v.car.car), "how": "What you find now is a reason to pay less."}
	return {"do": "talk", "say": "Talk to %s about the price." % Facts.first(v.l.sellerName), "how": "Everything you found is on your side."}

# ---------- what the words beside a part say ----------

## Adds `lines` and `next` to what the work mode tells about the thing under the pointer.
static func explain(repair: Repair, i: Dictionary) -> Dictionary:
	if i.get("kind", "") == "" or i.kind == "fit" or level() == "expert" or repair.work.asm == null:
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
	if p != "" and asm.parts.has(p) and n.do in ["pull", "take", "fit", "drop", "reach", "blocked", "buy_part"]:
		out[p] = "stop" if n.do in ["reach", "blocked"] else color
	return out
