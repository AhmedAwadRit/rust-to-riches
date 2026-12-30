class_name MechDataCheck
extends RefCounted
## Reads an engine or system file and says what is wrong with it, before a player finds out.
## `run(data)` returns {errors: [text], warnings: [text], cures: {fault: [parts]}}.

const TYPES := ["bolt", "nut", "screw", "clamp", "clip", "connector", "plug", "filter"]
const HEADS := ["hex", "slotted", "phillips", "torx", "allen", "hand"]
const WHERE := ["bay", "under", "stand", "wheel", "cabin", "boot"]

static func run(d: Dictionary, known_faults: Array = []) -> Dictionary:
	var r := {"errors": [] as Array[String], "warnings": [] as Array[String], "cures": {}}
	var e: Array[String] = r.errors
	var w: Array[String] = r.warnings
	if d.is_empty():
		e.append("not a JSON object")
		return r
	for k in ["id", "name", "model", "parts"]:
		if not d.has(k):
			e.append("no `%s`" % k)
	var ids := {}
	var fids := {}
	for p: Dictionary in d.get("parts", []):
		var id: String = p.get("id", "")
		if id == "":
			e.append("a part without an id")
			continue
		if ids.has(id):
			e.append("part id %s is used twice" % id)
		ids[id] = p
		for k in ["name", "sys", "slide", "travel"]:
			if not p.has(k):
				e.append("%s has no `%s`" % [id, k])
		var slide: Array = p.get("slide", [0, 1, 0])
		if slide.size() != 3 or Vector3(slide[0], slide[1], slide[2]).length() < 0.5:
			e.append("%s: `slide` is not a direction" % id)
		if not p.get("where", "bay") in WHERE:
			e.append("%s: `where` is %s" % [id, p.where])
		if not Assembly.PLACE_RUST.has(p.get("sys", "engine")):
			w.append("%s: no such system, %s" % [id, p.sys])
		for f: Dictionary in p.get("fasteners", []):
			var fid: String = f.get("id", "")
			if fid == "" or fids.has(fid):
				e.append("%s: fastener id '%s' is missing or used twice" % [id, fid])
			fids[fid] = true
			if not f.get("type", "") in TYPES:
				e.append("%s: type %s" % [fid, f.get("type", "none")])
			if not f.get("head", "") in HEADS:
				e.append("%s: head %s" % [fid, f.get("head", "none")])
			if f.get("head", "") == "hex" and not f.get("size", 0) in [8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 8.0, 9.0, 10.0, 11.0, 12.0, 13.0, 14.0, 15.0, 16.0, 17.0, 18.0, 19.0, 20.0, 21.0, 22.0]:
				e.append("%s: nobody sells a %s mm socket" % [fid, f.get("size", "?")])
			if f.get("type", "") in ["bolt", "nut", "screw", "plug"] and (not f.has("torque") or not f.has("thread")):
				w.append("%s has no torque or no thread length" % fid)
	for id: String in ids:
		var p: Dictionary = ids[id]
		for k in ["blocked_by", "holds"]:
			for o: String in p.get(k, []):
				if not ids.has(o):
					e.append("%s: `%s` names %s, which does not exist" % [id, k, o])
				elif o == id:
					e.append("%s is in its own way" % id)
		if p.has("rides_on") and not ids.has(p.rides_on):
			e.append("%s rides on %s, which does not exist" % [id, p.rides_on])
		var order: Array = p.get("order", [])
		if not order.is_empty():
			var mine: Array = p.get("fasteners", []).map(func(f: Dictionary) -> String: return f.id)
			var a := order.duplicate()
			a.sort()
			mine.sort()
			if a != mine:
				e.append("%s: `order` does not list its fasteners once each" % id)
		elif p.get("fasteners", []).size() >= 8 and p.fasteners.all(func(f: Dictionary) -> bool: return float(f.get("torque", 0)) >= 40):
			w.append("%s has %d big bolts and no `order`" % [id, p.fasteners.size()])
		for f: String in p.get("cures", []):
			Assembly._push(r.cures, f, id)
			if not known_faults.is_empty() and not f in known_faults:
				e.append("%s cures %s, and there is no such fault" % [id, f])
		for f: String in p.get("shows", []):
			if not known_faults.is_empty() and not f in known_faults:
				e.append("%s shows %s, and there is no such fault" % [id, f])
	if not e.is_empty():
		return r
	var ring := _ring(ids)
	if not ring.is_empty():
		e.append("going round in circles: " + " > ".join(ring))
		return r
	for f: String in r.cures:
		if not ids.values().any(func(p: Dictionary) -> bool: return f in p.get("shows", [])):
			w.append("nothing shows %s, so you can only find it by replacing the part" % f)
	_apart_and_back(d, r)
	return r

## Parts that wait for each other: [a, b, a], or nothing.
static func _ring(ids: Dictionary) -> Array[String]:
	var first := {} # id: what has to be off before it
	for id: String in ids:
		for b: String in ids[id].get("blocked_by", []):
			Assembly._push(first, id, b)
		for h: String in ids[id].get("holds", []):
			Assembly._push(first, h, id)
	var done := {}
	for id: String in ids:
		var trail: Array[String] = []
		if _walk(id, first, done, trail):
			return trail
	return []

static func _walk(id: String, first: Dictionary, done: Dictionary, trail: Array[String]) -> bool:
	if trail.has(id):
		while trail[0] != id:
			trail.pop_front()
		trail.append(id)
		return true
	if done.has(id):
		return false
	trail.append(id)
	for b: String in first.get(id, []):
		if _walk(b, first, done, trail):
			return true
	trail.pop_back()
	done[id] = true
	return false

## Takes the whole thing apart with real tools and puts it back.
static func _apart_and_back(d: Dictionary, r: Dictionary) -> void:
	var a := Assembly.create(d, {"seed": 7, "rust": 0.1, "signs": r.cures.keys()})
	var box := MechTools.fresh(true)
	a.state.engine_out = true
	a.state.hoist = true
	a.state.pan = true
	var order: Array[String] = []
	var moved := true
	while moved:
		moved = false
		for id in a.part_ids:
			if not a.is_on(id) or not a.blockers(id).is_empty():
				continue
			for fid: String in a.ps(id).fasteners:
				if not undo(a, box, fid):
					r.errors.append("no tool undoes %s: %s" % [fid, a.can_turn(fid).why])
					return
			var out := a.remove(id)
			if not out.ok:
				r.errors.append("%s does not come off: %s" % [id, out.why])
				return
			order.append(id)
			moved = true
	var stuck := a.part_ids.filter(func(id: String) -> bool: return a.is_on(id))
	if not stuck.is_empty():
		r.errors.append("going round in circles: %s" % ", ".join(stuck))
		return
	order.reverse()
	for id in order: # all of them first: a new head comes without its valves
		a.swap(id, "oem")
		a.scrape(id, 1.0)
	for id in order:
		var back := a.fit(id)
		if not back.ok:
			r.errors.append("%s does not go back: %s" % [id, back.why])
			return
		if not do_up(a, box, id):
			r.errors.append("%s cannot be done up to its torque" % id)
	for id in a.part_ids:
		if not a.settled(id):
			r.errors.append("%s is not tight when everything is back" % id)
		elif a.quality(id) < 0.95:
			r.errors.append("%s ends up at quality %.2f when done by the book" % [id, a.quality(id)])
	if not a.state.faults.is_empty():
		r.errors.append("all new parts, and still broken: %s" % ", ".join(a.state.faults))

## The tool a sensible person picks to undo it. Empty when nothing in the box will do.
static func undo(a: Assembly, box: MechTools, fid: String) -> bool:
	if a.fs(fid).state in ["snapped", "missing"]:
		return true
	for id in box.owned:
		var t := MechTools.tool_data(id)
		if t.kind != "driver" or t.get("hammer", false) or not box.fits(id, a.fasteners[fid], a.fs(fid), true).ok:
			continue
		for i in 4:
			a.turn(fid, id, -40000.0)
			if a.fs(fid).turn <= 0.0:
				return true
		a.relax(fid)
	return false

static func do_up(a: Assembly, box: MechTools, part: String) -> bool:
	for guard in 200:
		var n := a.next_to_tighten(part)
		if n.is_empty():
			break
		var done := false
		for id in ["torque_wrench", "screwdriver_slotted", "screwdriver_phillips", "hand", "filter_wrench", "ratchet", "pliers"]:
			if box.fits(id, a.fasteners[n.id], a.fs(n.id), false).ok:
				a.turn(n.id, id, 40000.0, {"stop": n.stop})
				if Assembly.total(a.fs(n.id)) >= n.stop * 0.9:
					done = true
					break
		if not done:
			return false
	return a._is_settled(part) or a.ps(part).fasteners.is_empty()
