class_name Assembly
extends RefCounted
## What is bolted to what, and what your hands are doing to it. No nodes, no randf(): the same car gives the same bolts.
## The numbers and the way they fit together are explained in docs/MECHANICAL_SYSTEMS.md.
##
## Everything that changes something returns {ok, why, ...} and a list of `events` for the rules:
##   {type: "part_off", part}  {type: "part_on", part, grade}  {type: "secured", part, quality}
##   {type: "proved", faults, part}  {type: "cleared", faults, part}
##   {type: "cured", faults, parts, care, grade}  {type: "renewed", ...same, when nothing was wrong}
##   {type: "hardware", part, count, price}  {type: "spill", fluid}  {type: "drained", fluid}  {type: "soiled", part, soil}

const SNUG := 0.6 ## share of its torque from which a fastener holds
const SEAT_DEG := 60.0 ## degrees from touching to full torque
const STRIP := 1.6 ## times its torque, and the thread goes
const PRELOAD := 0.9 ## share of the tightening torque it takes to undo it again
const LOCK := 2.8 ## how much full rust adds, in times its torque
const SNAP := 2.6 ## times its torque, and a clean bolt breaks
const SNAP_RUST := 0.45 ## a rusted bolt breaks this much sooner
const GRIP := {"hex": 4.0, "torx": 3.4, "allen": 3.0, "phillips": 1.9, "slotted": 2.6, "hand": 9.0}
const LOOSE_SOCKET := 0.8 ## a socket one size up holds this many times the torque
const STRAIN := 0.08 ## winding up against a stuck bolt: share of its torque per degree
const WARN := 0.78 ## share of the breaking point where it starts to creak
const SOAK_MIN := 3.5 ## minutes for penetrating oil to creep in: as many seconds in your hands, because nobody likes to stand and wait
const COOL_MIN := 12.0
const HAND_LIFT := 40.0 ## kg
const PLACE_RUST := {"engine": 0.42, "ignition": 0.4, "fuel": 0.42, "electric": 0.5, "cooling": 0.75, "exhaust": 1.35, "brakes": 1.2, "chassis": 1.2,
	"drivetrain": 0.9, "cabin": 0.25, "structure": 1.3}
const GRADES := {"scrap": {"name": "Junkyard", "price": 0.4}, "new": {"name": "Aftermarket", "price": 1.0}, "oem": {"name": "Factory part", "price": 1.65}}
const STAGES := [0.5, 1.0]
const SOIL := 0.12 ## with more dirt than this under it, a gasket will not seal. Everybody who says so uses this one number
const STUCK := 0.15 ## share of an old gasket that may stay on a face without spoiling the new one
const TIES := ["battery_lead_neg", "hose_top", "hose_bottom", "exhaust_front", "loom"] ## parts of a car that hold on to its engine

var data := {}
var state := {}
var parts := {} ## id: part data
var part_ids: Array[String] = []
var fasteners := {} ## id: fastener data, with `part`
var _behind := {} ## id: parts that cannot come off, or go in, until this one is off
var _held_by := {} ## id: parts that clamp this one
var _strain := {} ## N m wound up in a bolt that has not moved yet. Not saved: let go and it is gone.

static var _texts := {}

# ---------- making one ----------

static func load_data(path: String) -> Dictionary:
	if not FileAccess.file_exists(path):
		return {}
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	return d if d is Dictionary else {}

## The same engine without some of its parts: the Cuneo's V8 has no belt fan, because it sits behind the seats. Nothing may wait for them either.
static func leave_out(d: Dictionary, ids: Array) -> Dictionary:
	if ids.is_empty():
		return d
	d.parts = d.parts.filter(func(p: Dictionary) -> bool: return p.id not in ids)
	for p: Dictionary in d.parts:
		for k: String in ["blocked_by", "holds"]:
			if p.has(k):
				p[k] = p[k].filter(func(x: String) -> bool: return x not in ids)
	return d

## Puts several files together into one car: first the engine, then what stays behind when the engine comes out.
static func merge(files: Array) -> Dictionary:
	var out: Dictionary = files[0].duplicate(true)
	for f: Dictionary in files.slice(1):
		var list: Array = f.get("parts", []).duplicate(true)
		for p: Dictionary in list:
			p["of"] = "car"
			if p.id in TIES or p.id in f.get("engine_ties", []):
				tie(out, p.id)
		out.parts.append_array(list)
		out["cure_any"] = out.get("cure_any", []) + f.get("cure_any", [])
	return out

## One more thing that has to be off before the engine comes out: something every car has, or a panel this one has in the way.
static func tie(d: Dictionary, id: String) -> void:
	if d.has("hoist") and not id in d.hoist.get("off", []):
		d.hoist.off = d.hoist.get("off", []) + [id]

## `car` is the dictionary of the simulation: seed, signs, miles, trueMiles, body.rustLevel, body.dirt. Missing things get middling values.
static func create(d: Dictionary, car := {}) -> Assembly:
	var a := Assembly.new()
	a._index(d)
	a._birth(car)
	return a

## A saved state on top of today's data. Parts the save has never heard of start as they would have been.
static func restore(d: Dictionary, saved: Dictionary) -> Assembly:
	var a := Assembly.new()
	a._index(d)
	a._birth(saved.get("born", {}))
	for k: String in saved:
		if k != "parts" and k != "id": # the car may have been given another engine since
			a.state[k] = saved[k].duplicate(true) if saved[k] is Dictionary or saved[k] is Array else saved[k]
	for k in ["v", "seed", "units"]: # JSON only knows floats
		if a.state.has(k):
			a.state[k] = int(a.state[k])
	for id: String in saved.get("parts", {}):
		if not a.parts.has(id):
			continue
		var fresh: Dictionary = a.state.parts[id].fasteners
		a.state.parts[id] = saved.parts[id].duplicate(true)
		for fid: String in fresh:
			if not a.state.parts[id].fasteners.has(fid):
				a.state.parts[id].fasteners[fid] = fresh[fid]
	if not saved.has("caught"): # up to 0.2.7 nobody could fill it up again
		for f: String in a.state.fluids:
			if a.open_to(f).is_empty():
				a.state.fluids[f] = 1.0
	return a

func to_dict() -> Dictionary:
	return state.duplicate(true)

func _index(d: Dictionary) -> void:
	data = d
	for p: Dictionary in d.get("parts", []):
		parts[p.id] = p
		part_ids.append(p.id)
		for f: Dictionary in p.get("fasteners", []):
			var g := f.duplicate()
			g["part"] = p.id
			fasteners[f.id] = g
	for id in part_ids:
		for b: String in parts[id].get("blocked_by", []):
			_push(_behind, b, id)
		for h: String in parts[id].get("holds", []):
			_push(_behind, id, h)
			_push(_held_by, h, id)

static func _push(d: Dictionary, key: String, v: String) -> void:
	if not d.has(key):
		d[key] = []
	if not d[key].has(v):
		d[key].append(v)

## A number from 0 to 1 that depends on the car and a word, and on nothing else.
func roll(key: String) -> float:
	var h := 2166136261
	for b in key.to_utf8_buffer():
		h = ((h ^ b) * 16777619) & 0xffffffff
	h = (h ^ int(state.get("seed", 1))) & 0xffffffff
	h = (h + 0x6d2b79f5) & 0xffffffff
	h = ((h ^ (h >> 15)) * (h | 1)) & 0xffffffff
	h = (h ^ (h + (((h ^ (h >> 7)) * (h | 61)) & 0xffffffff))) & 0xffffffff
	return float((h ^ (h >> 14)) & 0xffffffff) / 4294967296.0

func _birth(car: Dictionary) -> void:
	var body: Dictionary = car.get("body", {})
	var rust := float(car.get("rust", body.get("rustLevel", 0.3)))
	var dirt := float(car.get("dirt", body.get("dirt", 0.4)))
	var miles := float(car.get("trueMiles", car.get("miles", 90000)))
	var faults: Array = car.get("signs", {}).keys() if car.get("signs", {}) is Dictionary else car.get("signs", [])
	state = {"v": 1, "id": data.get("id", ""), "seed": int(car.get("seed", 1)), "faults": faults.duplicate(), "raised": "", "engine_out": false, "pan": false,
		"fluids": {"oil": 1.0, "coolant": 1.0}, "caught": {"oil": 0.0, "coolant": 0.0}, "minutes": 0.0, "parts": {},
		"born": {"seed": int(car.get("seed", 1)), "rust": rust, "dirt": dirt, "trueMiles": miles, "signs": faults.duplicate()}}
	var age := clampf(miles / 180000.0, 0.0, 1.0)
	for id in part_ids:
		var p: Dictionary = parts[id]
		var bad: bool = p.get("cures", []).any(func(f: String) -> bool: return f in faults)
		var wear := age * (0.75 if p.get("consumable", false) else 0.5) + roll(id + ":wear") * 0.25
		var s := {"on": true, "cond": 0.04 + 0.12 * roll(id + ":bad") if bad else clampf(1.0 - wear, 0.22, 0.95), "grade": "used",
			"dirt": clampf(dirt * (0.6 + 0.7 * roll(id + ":dirt")) * (0.3 if p.get("where", "bay") == "stand" else 1.0), 0.0, 1.0), "fasteners": {}}
		for f: Dictionary in p.get("fasteners", []):
			s.fasteners[f.id] = _old_bolt(p, f, rust)
		state.parts[id] = s
	for id in part_ids:
		state.parts[id]["settled"] = _is_settled(id)
		state.parts[id]["pressed"] = true

func _old_bolt(p: Dictionary, f: Dictionary, level: float) -> Dictionary:
	var s := {"turn": 1.0, "tight": 1.0, "rust": 0.0, "state": "ok"}
	if f.type in ["clip", "connector"]:
		return s
	var place := float(PLACE_RUST.get(p.get("sys", "engine"), 0.6)) * (1.25 if p.get("where", "bay") == "under" else 1.0) * (0.25 if p.get("where", "bay") == "stand" else 1.0)
	if p.get("oily", false):
		place *= 0.15
	var h := roll(f.id + ":rust")
	s.rust = clampf(level * place * (0.25 + 1.35 * h * h), 0.0, 1.0)
	s.tight = 1.0 if s.rust > 0.45 else 0.82 + 0.18 * roll(f.id + ":tight")
	# Somebody has been here before you.
	if level > 0.5 and p.get("fasteners", []).size() >= 4 and f.type in ["bolt", "nut", "screw"]:
		var luck := roll(f.id + ":past")
		if luck < 0.03:
			s.state = "missing"
			s.turn = 0.0
			s.tight = 0.0
		elif luck < 0.06:
			s.state = "rounded"
			s["dmg"] = 1.0
	if s.state == "ok":
		var x := _strength(f, s, false, 1.0)
		if x.need > x.snap:
			s.state = "seized"
	return s

# ---------- looking ----------

func ps(part: String) -> Dictionary:
	return state.parts[part]

func fs(fid: String) -> Dictionary:
	return state.parts[fasteners[fid].part].fasteners[fid]

func is_on(part: String) -> bool:
	return state.parts.has(part) and state.parts[part].on

## What answers to this name on this engine: the part itself, and its twins on an engine with two banks. An inline engine has one valve_cover,
## a V8 has valve_cover_l and valve_cover_r, and its ignition_leads have a second set, ignition_leads_l. Empty: there is no such thing.
func both(part: String) -> Array[String]:
	var out: Array[String] = []
	for id: String in [part, part + "_l", part + "_r"]:
		if parts.has(id):
			out.append(id)
	return out

func name_of(part: String) -> String:
	return MechTools.lower(parts[part].get("name", part.replace("_", " ")))

## A sentence about a part that is right for "the wishbones" too: about("arm_fl", "The {name} {is} loose. Pull {it} out.")
func about(part: String, text: String) -> String:
	var n := name_of(part)
	var many := n.ends_with("s") and not n.ends_with("ss")
	return text.format({"name": n, "is": "are" if many else "is", "was": "were" if many else "was", "it": "them" if many else "it", "they": "they" if many else "it", "It": "They" if many else "It", "s": "" if many else "s", "es": "" if many else "es"})

## "Valve cover bolt"
func fastener_name(fid: String) -> String:
	var f: Dictionary = fasteners[fid]
	if f.has("name"):
		return f.name
	var p: String = parts[f.part].get("name", f.part)
	if f.type in ["plug", "filter"]:
		return p
	return "%s %s" % [p, {"clamp": "clamp", "clip": "clip", "connector": "plug"}.get(f.type, f.type)]

static func torque_of(f: Dictionary) -> float:
	return maxf(float(f.get("torque", {"clamp": 4, "clip": 1, "connector": 1, "filter": 14, "plug": 25, "screw": 4}.get(f.get("type", "bolt"), 10))), 0.5)

## Full turns from first thread to seat.
static func revs(f: Dictionary) -> float:
	match f.get("type", "bolt"):
		"clip", "connector":
			return 0.25
		"filter":
			return 3.0
		"clamp":
			return 4.0
	return clampf(float(f.get("thread", 20)) / maxf(float(f.get("pitch", 1.25)), 0.4), 2.0, 60.0)

static func total(s: Dictionary) -> float:
	return float(s.tight) + float(s.get("over", 0.0))

## A fastener that still stops the part from coming off.
func _in(fid: String) -> bool:
	var s := fs(fid)
	return s.turn > 0.0 and not s.state in ["snapped", "missing"]

func bolts_in(part: String) -> Array[String]:
	var out: Array[String] = []
	for fid: String in ps(part).fasteners:
		if _in(fid):
			out.append(fid)
	return out

## Snapped shanks waiting in their holes.
func stubs(part: String) -> Array[String]:
	var out: Array[String] = []
	for fid: String in ps(part).fasteners:
		if fs(fid).state == "snapped":
			out.append(fid)
	return out

## The part this one travels with, if that part is off the car now.
func host_off(part: String) -> String:
	var h: String = parts[part].get("rides_on", "")
	while h != "" and parts.has(h):
		if not is_on(h):
			return h
		h = parts[h].get("rides_on", "")
	return ""

## Parts bolted to this one that come along when it goes.
func riders(part: String) -> Array[String]:
	var out: Array[String] = []
	for id in part_ids:
		if parts[id].get("rides_on", "") == part and is_on(id):
			out.append(id)
	return out

## Parts that are on, and in the way of this one.
func blockers(part: String) -> Array[String]:
	var out: Array[String] = []
	var host := host_off(part)
	for b: String in parts[part].get("blocked_by", []) + _held_by.get(part, []):
		if is_on(b) and not out.has(b) and (host == "" or host_off(b) == host) and not (state.engine_out and stays(b) != stays(part)):
			out.append(b)
	return out

## Does this part stay in the car when the engine comes out?
func stays(part: String) -> bool:
	return parts[part].get("of", "") == "car"

## Everything between you and a part, in the order it has to come off, that part last.
func path_to(part: String) -> Array[String]:
	var out: Array[String] = []
	_dig(part, out, {})
	return out

## Everything that has to be off before this part can come off, whether it is off by now or not.
func before(part: String) -> Array[String]:
	var out: Array[String] = []
	var line: Array = [part]
	while line:
		var p: String = line.pop_back()
		for b: String in parts[p].get("blocked_by", []) + _held_by.get(p, []):
			if not out.has(b):
				out.append(b)
				line.append(b)
	return out

func _dig(part: String, out: Array[String], seen: Dictionary) -> void:
	if seen.has(part) or not is_on(part):
		return
	seen[part] = true
	for b in blockers(part):
		_dig(b, out, seen)
	out.append(part)

## Can you get at it where the car stands now?
func reach(part: String) -> Dictionary:
	if (state.engine_out and not stays(part)) or host_off(part) != "":
		return {"ok": true, "why": ""}
	match parts[part].get("where", "bay"):
		"under":
			if state.raised == "floor_jack":
				return {"ok": false, "why": "Not under a car on a jack alone. Put it on stands."}
			if state.raised == "":
				return {"ok": false, "why": "You can only get at the %s from below. Raise the car." % name_of(part)}
		"stand":
			return {"ok": false, "why": "The engine has to come out for the %s." % name_of(part)}
		"wheel":
			if state.raised == "":
				return {"ok": false, "why": "The weight is still on that wheel. Raise the car."}
	return {"ok": true, "why": ""}

## {ok, why, blockers, bolts}. `why` is the sentence to show.
func can_remove(part: String) -> Dictionary:
	var r := {"ok": false, "why": "", "blockers": [], "bolts": []}
	if not is_on(part):
		r.why = about(part, "The {name} {is} already off.")
		return r
	var at := reach(part)
	if not at.ok:
		r.why = at.why
		return r
	r.blockers = blockers(part)
	if not r.blockers.is_empty():
		r.why = _in_the_way(r.blockers)
		return r
	r.bolts = bolts_in(part)
	if not r.bolts.is_empty():
		r.why = "%s still in." % count_text(r.bolts)
		return r
	if too_heavy(part) and not state.engine_out and not jacked_down(part):
		r.why = "%d kg. Nobody lifts that out by hand." % int(parts[part].kg)
		return r
	r.ok = true
	return r

func too_heavy(part: String) -> bool:
	return float(parts[part].get("kg", 1)) > HAND_LIFT and not state.get("easy", false)

## With the car on stands the floor jack is free, and lets the gearbox of a V8 down.
func jacked_down(part: String) -> bool:
	return too_heavy(part) and not state.engine_out and parts[part].get("where", "bay") == "under" and state.raised in ["jack_stands", "lift"]

func removable() -> Array[String]:
	var out: Array[String] = []
	for id in part_ids:
		if is_on(id) and can_remove(id).ok:
			out.append(id)
	return out

## Can a tool get to this fastener? Tools do not reach through other parts.
func can_turn(fid: String) -> Dictionary:
	var part: String = fasteners[fid].part
	var s := fs(fid)
	if not is_on(part):
		if s.state in ["snapped", "stripped"]:
			var there := reach(part)
			return there if not there.ok else {"ok": true, "why": ""}
		return {"ok": false, "why": about(part, "The {name} {is} off.")}
	var at := reach(part)
	if not at.ok:
		return at
	var b := blockers(part)
	if not b.is_empty():
		return {"ok": false, "why": _in_the_way(b)}
	if s.state == "snapped":
		return {"ok": false, "why": "Snapped off flush. Take the %s off and you can get at what is left." % name_of(part)}
	if s.state == "missing":
		return {"ok": false, "why": "There is no %s in this hole." % fasteners[fid].type}
	return {"ok": true, "why": ""}

func _in_the_way(ids: Array) -> String:
	return about(ids[0], "The {name} {is} in the way.") if ids.size() == 1 else _cap("%s are in the way." % list_text(ids))

func list_text(ids: Array) -> String:
	var n := PackedStringArray()
	for id: String in ids:
		n.append("the " + name_of(id))
	if n.size() < 2:
		return "".join(n)
	return ", ".join(n.slice(0, -1)) + " and " + n[-1]

## Several of a kind in one word: "spark plugs", "pistons", "brake discs".
func set_name_of(ids: Array) -> String:
	var words := PackedStringArray()
	for id: String in ids:
		var w := name_of(id).get_slice(",", 0).get_slice(" and ", 0).split(" ")
		if w[-1].is_valid_int():
			w.remove_at(w.size() - 1)
		if words.is_empty():
			words = w
		var same := PackedStringArray() # what the names have in common at their end
		for i in mini(w.size(), words.size()):
			if w[-1 - i] != words[-1 - i]:
				break
			same.insert(0, w[-1 - i])
		words = same
	if ids.size() < 2 or words.is_empty():
		return list_text(ids).trim_prefix("the ")
	var out := " ".join(words)
	return out if out.ends_with("s") else out + "s"

## "4 bolts", "2 nuts and 1 clip"
func count_text(fids: Array) -> String:
	var n := {}
	for fid: String in fids:
		var t: String = {"plug": "thread", "filter": "thread", "connector": "plug"}.get(fasteners[fid].type, fasteners[fid].type)
		n[t] = n.get(t, 0) + 1
	var out := PackedStringArray()
	for t: String in n:
		out.append("%d %s%s" % [n[t], t, "" if n[t] == 1 else "s"])
	return " and ".join(out)

static func _cap(s: String) -> String:
	return s.left(1).to_upper() + s.substr(1)

# ---------- the car itself ----------

## `how` is "", "floor_jack", "jack_stands" or "lift".
func raise(how: String) -> void:
	state.raised = how

## The engine comes out when everything in the data's `hoist.off` is off.
func can_hoist() -> Dictionary:
	var left: Array[String] = []
	for id: String in data.get("hoist", {}).get("off", []):
		if is_on(id):
			left.append(id)
	if left.is_empty():
		return {"ok": true, "why": "", "parts": left}
	return {"ok": false, "why": about(left[0], "The {name} {is} still connected to the car.") if left.size() == 1 else _cap("%s are still connected to the car." % list_text(left)), "parts": left}

func hoist(out: bool) -> Dictionary:
	var r := can_hoist()
	if r.ok:
		state.engine_out = out
		state.minutes += 45.0
	return r

func pan_under(v: bool) -> void:
	state.pan = v

## The parts that keep this fluid in and are not on.
func open_to(fluid: String) -> Array[String]:
	return part_ids.filter(func(id: String) -> bool: return not is_on(id) and wet(id) == fluid)

## {ok, why}: can this go in now, and would it stay in?
func can_fill(fluid: String) -> Dictionary:
	var off := open_to(fluid)
	var why := ""
	if state.engine_out:
		why = "The engine goes back in first."
	elif float(state.fluids.get(fluid, 0.0)) > 0.5:
		why = "There is enough %s in it." % fluid
	elif off:
		why = about(off[0], "The {name} {is} still off. It would all run out again.")
	return {"ok": why == "", "why": why}

## Was it caught in the pan? Then it costs nothing.
func has_caught(fluid: String) -> bool:
	return float(state.caught.get(fluid, 0.0)) > 0.5

func fill(fluid: String) -> void:
	state.fluids[fluid] = 1.0
	state.caught[fluid] = 0.0
	state.minutes += 3.0

## The car somebody learns on: no bolt of it breaks, rounds off or strips, and what was broken already is good again.
func make_easy(on := true) -> void:
	if not on:
		state.erase("easy")
		return
	if state.get("easy", false):
		return
	state["easy"] = true
	for id in part_ids:
		for s: Dictionary in state.parts[id].fasteners.values():
			if s.state == "missing" and is_on(id):
				s.turn = 1.0
				s.tight = 1.0
			elif s.state in ["snapped", "stripped"]:
				s.turn = 0.0
				s.tight = 0.0
			s.state = "ok"
			s.rust = minf(float(s.rust), 0.35)
			s.erase("dmg")
			s.erase("over")

## The simple way: how far in a fastener is. 0 is out, 1 is home and exactly as tight as it should be. No tool, no torque, and nothing breaks.
## Returns the events, as `turn` does.
func drive(fid: String, k: float) -> Array:
	var s := fs(fid)
	var part: String = fasteners[fid].part
	var events: Array = []
	s.state = "ok"
	for x: String in ["over", "dmg", "fix", "heat"]:
		s.erase(x)
	s["broke"] = true
	s.turn = clampf(k, 0.0, 1.0)
	s.tight = 1.0 if k >= 1.0 else 0.0
	_strain.erase(fid)
	ps(part)["touched"] = true
	ps(part).erase("order_err")
	if k <= 0.0 or k >= 1.0:
		state.minutes += 0.3
		_settle(part, events)
	return events

## The simple way: this one and what it clamps are ready to go in, whatever they looked like.
func make_clean(part: String) -> void:
	for id: String in [part] + parts[part].get("holds", []):
		for x: String in ["face", "squashed", "soil"]:
			ps(id).erase(x)
	ps(part).dirt = 0.0

## The simple way: nothing about it counts as done badly any more.
func make_right(part: String) -> void:
	make_clean(part)
	ps(part).erase("order_err")
	for fid: String in ps(part).fasteners:
		if fs(fid).state != "ok":
			fs(fid).state = "ok"
			fs(fid).turn = 1.0

## Time passes: oil creeps in, hot metal cools.
func advance(minutes: float) -> void:
	for id in part_ids:
		var all: Dictionary = state.parts[id].fasteners
		for fid: String in all:
			var s: Dictionary = all[fid]
			if s.has("oil"):
				s["soak"] = move_toward(float(s.get("soak", 0.0)), float(s.oil), minutes / SOAK_MIN)
			if s.has("heat"):
				s["heat"] = maxf(0.0, float(s.heat) - minutes / COOL_MIN)
				if s.heat <= 0.0:
					s.erase("heat")

## Minutes of work since you last asked.
func take_minutes() -> float:
	var m: float = state.minutes
	state.minutes = 0.0
	return m

# ---------- turning ----------

## N m: what it takes to start it moving, and what gives first.
func _strength(f: Dictionary, s: Dictionary, hammer: bool, grip: float) -> Dictionary:
	var spec := torque_of(f)
	var rust := float(s.rust)
	var lock := 0.0
	if not s.get("broke", false):
		lock = LOCK * pow(rust, 1.5) * (1.0 - 0.55 * float(s.get("soak", 0.0))) * (1.0 - 0.6 * float(s.get("heat", 0.0))) * (0.65 if hammer else 1.0)
	if state.get("easy", false):
		return {"need": spec * minf(PRELOAD * total(s) + lock, 1.3), "snap": spec * 99.0, "round": spec * 99.0, "lock": minf(lock, spec)}
	return {"need": spec * (PRELOAD * total(s) + lock), "snap": spec * SNAP * (1.0 - SNAP_RUST * rust), "round": spec * grip * (1.0 - 0.5 * float(s.get("dmg", 0.0))) * (1.0 - 0.25 * rust), "lock": lock}

func _grip(f: Dictionary, s: Dictionary, t: Dictionary, socket: float) -> float:
	if s.state == "rounded":
		return float(t.get("rounded", 0.0))
	if t.get("group", "") == "socket" and f.head == "hex":
		var gap := socket - float(f.size)
		return GRIP.hex if gap < 0.3 else LOOSE_SOCKET if gap < 1.3 else 0.2
	if t.id == "pliers" and f.head != "hand":
		return 1.6
	return float(GRIP.get(f.get("head", "hex"), 3.0))

## What would happen if you leaned on it: {end: "moves"|"stuck"|"slips"|"snaps"|"no", need, at, why}. For hints, and for the easy mode.
func predict(fid: String, tool: String, socket := 0.0) -> Dictionary:
	var f: Dictionary = fasteners[fid]
	var s := fs(fid)
	var t := MechTools.tool_data(tool)
	var ok := MechTools.accepts(t, f, s, true)
	if not ok.ok:
		return {"end": "no", "need": 0.0, "at": 0.0, "why": ok.why}
	var x := _strength(f, s, t.get("hammer", false), _grip(f, s, t, socket if socket > 0.0 else float(f.get("size", 0))))
	var cap := float(t.max)
	var first := minf(minf(x.need, x.snap), minf(x.round, cap))
	var end := "moves" if first == x.need else "stuck" if first == cap else "snaps" if first == x.snap else "slips"
	return {"end": end, "need": x.need, "at": first, "why": ""}

## Turns a fastener by hand. Plus is clockwise: tighter. Minus is undoing it.
## opts: socket (mm on the tool, default the right one), force (push a torque wrench past its click), stop (share of its torque to stop at)
## Returns {ok, why, moved (degrees), resist 0..1, torque (N m), marks: [what you feel], events: [for the rules]}.
func turn(fid: String, tool: String, degrees: float, opts := {}) -> Dictionary:
	var r := {"ok": false, "why": "", "moved": 0.0, "resist": 0.0, "torque": 0.0, "marks": [] as Array[String], "events": []}
	var at := can_turn(fid)
	if not at.ok:
		r.why = at.why
		return r
	var f: Dictionary = fasteners[fid]
	var s := fs(fid)
	var t := MechTools.tool_data(tool)
	var fits := MechTools.accepts(t, f, s, degrees < 0.0)
	if not fits.ok:
		r.why = fits.why
		return r
	var socket := float(opts.get("socket", f.get("size", 0)))
	if t.get("group", "") == "socket" and f.head == "hex" and s.state != "rounded" and socket < float(f.size) - 0.01:
		r.why = "A %s mm socket does not go over a %s mm head." % [MechTools.num(socket), MechTools.num(f.size)]
		return r
	r.ok = true
	ps(f.part)["touched"] = true
	if s.state in ["snapped", "stripped"] and (t.get("stub", false) or t.get("thread", false)) and not (s.state == "stripped" and degrees < 0.0 and s.turn > 0.0):
		_rescue(fid, absf(degrees), r)
	elif degrees < 0.0:
		_undo(fid, t, -degrees, socket, r)
	elif degrees > 0.0:
		_do_up(fid, t, degrees, socket, opts, r)
	state.minutes += (absf(r.moved) / 360.0) / maxf(float(t.get("speed", 1.0)), 0.2) * 0.1 + (0.3 if r.marks.has("crack") or r.marks.has("snug") else 0.0)
	_settle(f.part, r.events)
	return r

## Let go of the tool: what was wound up is gone.
func relax(fid: String) -> void:
	_strain.erase(fid)

func _undo(fid: String, t: Dictionary, deg: float, socket: float, r: Dictionary) -> void:
	var f: Dictionary = fasteners[fid]
	var s := fs(fid)
	if s.turn <= 0.0:
		r.ok = false
		r.why = "It is already out."
		return
	if f.type in ["clip", "connector"]:
		s.tight = 0.0
		var step := minf(deg, s.turn * 90.0)
		s.turn = maxf(0.0, s.turn - step / 90.0)
		r.moved = -step
		r.resist = 0.4
		if s.turn <= 0.001:
			s.turn = 0.0
			r.marks.append("out")
		return
	var spec := torque_of(f)
	if s.tight > 0.0 or (s.rust > 0.2 and not s.get("broke", false)):
		var x := _strength(f, s, t.get("hammer", false), _grip(f, s, t, socket))
		var cap := float(t.max)
		var was := float(_strain.get(fid, 0.0))
		var limit := minf(minf(x.need, x.snap), minf(x.round, cap))
		var now := minf(limit, was + deg * spec * STRAIN * (6.0 if t.get("hammer", false) else 1.0))
		_strain[fid] = now
		r.torque = now
		r.resist = clampf(now / maxf(x.need, 0.01), 0.0, 1.0)
		var weak := minf(x.snap, x.round)
		if weak < x.need and weak < cap and was < weak * WARN and now >= weak * WARN and now < limit:
			r.marks.append("creak")
			r.why = "It is not turning. Something else is." if x.snap < x.round else "It is starting to slip."
		if now < limit:
			return
		if limit == x.need:
			var used := (now - was) / (spec * STRAIN)
			s.tight = 0.0
			s.erase("over")
			s["broke"] = true
			_strain.erase(fid)
			if s.state == "seized":
				s.state = "ok"
			r.marks.append("crack")
			deg = maxf(deg - used, 4.0)
			_forget_order(f.part)
		elif limit == cap:
			r.marks.append("stuck")
			r.why = "The %s will not shift it. It wants a longer bar." % MechTools.lower(t.name) if x.need <= 340.0 and cap < 300.0 and x.need < x.snap else "It will not move. Oil it, and give it ten minutes."
			return
		elif limit == x.snap:
			_snap(fid, r)
			return
		else:
			_slip(fid, r)
			return
	r.resist = maxf(r.resist if r.marks.has("crack") else 0.0, float(s.rust) * 0.35)
	var full := revs(f) * 360.0
	var step := minf(deg, s.turn * full)
	s.turn = maxf(0.0, s.turn - step / full)
	r.moved = -step
	if s.turn <= 0.0005:
		s.turn = 0.0
		r.marks.append("out")

func _do_up(fid: String, t: Dictionary, deg: float, socket: float, opts: Dictionary, r: Dictionary) -> void:
	var f: Dictionary = fasteners[fid]
	var s := fs(fid)
	if f.type in ["clip", "connector"]:
		var push := minf(deg, (1.0 - s.turn) * 90.0)
		s.turn = minf(1.0, s.turn + push / 90.0)
		r.moved = push
		if s.turn >= 0.999 and s.tight < 1.0:
			s.turn = 1.0
			s.tight = 1.0
			r.marks.append_array(["seated", "snug", "torque"])
		return
	var full := revs(f) * 360.0
	if s.turn < 1.0:
		var step := minf(deg, (1.0 - s.turn) * full)
		s.turn = minf(1.0, s.turn + step / full)
		r.moved += step
		deg -= step
		if s.turn < 0.9995:
			r.resist = float(s.rust) * 0.2
			return
		s.turn = 1.0
		r.marks.append("seated")
	if s.state == "stripped":
		s.tight = 0.35
		r.moved += deg
		r.resist = 0.15
		r.marks.append("spins")
		r.why = "It turns and turns. The thread is gone."
		return
	var spec := torque_of(f)
	var was := total(s)
	var goal := was + deg / SEAT_DEG
	var cap := float(t.max) / spec
	if t.get("clicks", false) and not opts.get("force", false):
		cap = minf(cap, 1.0)
	if opts.has("stop"):
		cap = minf(cap, float(opts.stop))
	if state.get("easy", false):
		cap = minf(cap, 1.1) # tight, and no further
	var grip := 99.0 if state.get("easy", false) else _grip(f, s, t, socket) * (1.0 - 0.5 * float(s.get("dmg", 0.0)))
	var breaks := STRIP if f.type != "filter" else 4.0
	var now := maxf(was, minf(goal, minf(cap, minf(grip, breaks))))
	s.tight = minf(now, 1.0)
	if now > 1.0:
		s["over"] = now - 1.0
	r.moved += (now - was) * SEAT_DEG
	r.torque = now * spec
	r.resist = clampf(now / breaks, 0.0, 1.0)
	for m: Array in [["snug", SNUG], ["torque", 0.995], ["over", 1.15]]:
		if was < m[1] and now >= m[1]:
			r.marks.append(m[0])
	_note_order(f.part, fid, was, now)
	if now >= breaks and goal >= breaks:
		if s.rust > 0.5:
			_snap(fid, r)
		else:
			s.state = "stripped"
			s.tight = 0.35
			s.erase("over")
			r.marks.append("strip")
			r.why = "The thread let go. It will never hold now."
	elif goal > now and now >= grip:
		_slip(fid, r)
	elif t.get("clicks", false) and now >= minf(1.0, cap) - 0.001 and cap <= 1.0:
		r.marks.append("click")
	elif goal > now and now >= float(t.max) / spec - 0.001:
		r.marks.append("stuck")
		r.why = "That is all the %s has. It wants %d N·m." % [MechTools.lower(t.name), int(spec)]
	elif state.get("easy", false) and now >= cap - 0.001 and goal > now:
		r.marks.append("stuck")
		r.why = "That is tight. More would only hurt the thread."

func _snap(fid: String, r: Dictionary) -> void:
	var s := fs(fid)
	s.state = "snapped"
	s.tight = 0.0
	s.erase("over")
	_strain.erase(fid)
	r.marks.append("snap")
	r.why = "It snapped. The head is in your socket and the rest is in the hole."

func _slip(fid: String, r: Dictionary) -> void:
	var s := fs(fid)
	_strain.erase(fid)
	s["dmg"] = minf(1.0, float(s.get("dmg", 0.0)) + 0.5)
	if s.dmg >= 1.0:
		s.state = "rounded"
		r.marks.append("round")
		r.why = "Rounded off. No socket will hold that again."
	else:
		r.marks.append("slip")
		r.why = "It slipped. The corners are going."

## The extractor set: drills out what is left of a snapped bolt, or cuts a new thread.
func _rescue(fid: String, deg: float, r: Dictionary) -> void:
	var s := fs(fid)
	var ease := 1.0 + float(s.get("soak", 0.0))
	s["fix"] = float(s.get("fix", 0.0)) + deg * ease / 1440.0
	r.moved = -deg
	r.resist = 0.55
	r.marks.append("drill")
	if s.fix >= 1.0:
		s.erase("fix")
		r.marks.append("stub_out" if s.state == "snapped" else "thread_cut")
		r.why = "Out it comes. The hole is good as new." if s.state == "snapped" else "A new thread. It will hold."
		s.state = "missing"
		s.turn = 0.0
		s.tight = 0.0

## Oil or heat on a stubborn fastener. `amount` 1 is a proper dose: one spray, or three seconds of flame.
func treat(fid: String, tool: String, amount := 1.0) -> Dictionary:
	var r := {"ok": false, "why": "", "marks": [] as Array[String], "events": []}
	var t := MechTools.tool_data(tool)
	var f: Dictionary = fasteners[fid]
	var at := can_turn(fid)
	if t.get("kind", "") != "treat":
		r.why = "That does nothing to a bolt."
	elif not at.ok and fs(fid).state != "snapped":
		r.why = at.why
	elif f.type in ["clip", "connector"]:
		r.why = "That is plastic."
	elif t.treats == "heat" and parts[f.part].get("sys", "") == "fuel":
		r.why = "Not next to fuel."
	else:
		var s := fs(fid)
		r.ok = true
		ps(f.part)["touched"] = true
		if t.treats == "oil":
			s["oil"] = 1.0
			s["soak"] = maxf(float(s.get("soak", 0.0)), 0.25)
			r.marks.append("oiled")
			state.minutes += 0.3
		else:
			var was := float(s.get("heat", 0.0))
			s["heat"] = minf(1.0, was + amount)
			state.minutes += amount * 0.5
			if was < 1.0 and s.heat >= 1.0:
				r.marks.append("hot")
	return r

# ---------- order, for the parts that care ----------

func ordered(part: String) -> bool:
	return parts[part].get("order", []).size() > 1

func stages(part: String) -> Array:
	return parts[part].get("stages", STAGES)

## For a model that has bolts in a pattern but data without an order. The view works it out from where they are.
func set_order(part: String, order: Array) -> void:
	if not ordered(part):
		parts[part]["order"] = order

func _note_order(part: String, fid: String, was: float, now: float) -> void:
	if not ordered(part):
		return
	var order: Array = parts[part].order
	var here := order.find(fid)
	var list := stages(part)
	var s := ps(part)
	for k in list.size():
		var mark := float(list[k]) * 0.92
		if was >= mark or now < mark:
			continue
		for i in order.size():
			if i < here and total(fs(order[i])) < mark and not fs(order[i]).state in ["snapped", "stripped"]:
				s["order_err"] = float(s.get("order_err", 0.0)) + 1.0
				break
		if k > 0:
			for o: String in order:
				if o != fid and total(fs(o)) < float(list[k - 1]) * 0.92 and not fs(o).state in ["snapped", "stripped"]:
					s["order_err"] = float(s.get("order_err", 0.0)) + 0.5
					break

func _forget_order(part: String) -> void:
	if ordered(part) and parts[part].order.all(func(o: String) -> bool: return total(fs(o)) < 0.3):
		ps(part).erase("order_err")

## 1 is by the book, 0 is any old how.
func order_quality(part: String) -> float:
	if not ordered(part):
		return 1.0
	return clampf(1.0 - float(ps(part).get("order_err", 0.0)) / float(parts[part].order.size() * stages(part).size()), 0.0, 1.0)

## What to do up next, and how far: {id, stop}. Follows the order and the stages where there are any.
func next_to_tighten(part: String) -> Dictionary:
	var list: Array = parts[part].order if ordered(part) else ps(part).fasteners.keys()
	for stop: float in (stages(part) if ordered(part) else [1.0]):
		for fid: String in list:
			var s := fs(fid)
			if s.state in ["snapped", "missing"] or (s.state == "stripped" and s.turn >= 1.0):
				continue
			if total(s) < stop * (0.92 if ordered(part) else SNUG / maxf(stop, 0.01)):
				return {"id": fid, "stop": stop}
	return {}

func next_to_loosen(part: String) -> String:
	for fid: String in ps(part).fasteners:
		if _in(fid):
			return fid
	return ""

# ---------- taking off and putting on ----------

func remove(part: String) -> Dictionary:
	var r := can_remove(part)
	r["events"] = []
	if not r.ok:
		return r
	var p: Dictionary = parts[part]
	var s := ps(part)
	if s.get("pressed", false) and p.get("crush", part.contains("gasket") or part.contains("seal")):
		s["squashed"] = true
		if is_gasket(part): # it does not come off in one piece
			s["face"] = maxf(float(s.get("face", 0.0)), 0.35 if s.get("fresh", false) else 0.55 + 0.4 * roll(part + ":face"))
	s.erase("soil")
	s.on = false
	s.settled = false
	s["touched"] = true
	s.erase("order_err")
	_line_up(part, true)
	state.minutes += 1.0 + float(p.get("kg", 1)) * 0.15
	r.events.append({"type": "part_off", "part": part})
	for h: String in p.get("holds", []):
		ps(h).settled = false
	var fluid := wet(part)
	if holds_wet(part):
		if state.pan:
			state.caught[fluid] = state.fluids[fluid]
		state.fluids[fluid] = 0.0
		r.events.append({"type": "drained" if state.pan else "spill", "fluid": fluid, "part": part})
	var seen: Array = p.get("shows", [])
	var bad := seen.filter(func(x: String) -> bool: return x in state.faults and not s.get("fresh", false))
	var good := seen.filter(func(x: String) -> bool: return not x in state.faults)
	if not bad.is_empty():
		r.events.append({"type": "proved", "faults": bad, "part": part})
	if not good.is_empty():
		r.events.append({"type": "cleared", "faults": good, "part": part})
	return r

## Keeps what is off in the order it came off, because it goes back on the other way round.
func _line_up(part: String, off: bool) -> void:
	var line: Array = state.get("off", [])
	line.erase(part)
	if off:
		line.append(part)
	state["off"] = line

## The part that goes back on next: the last one off that can go on now. Those in `not_these` wait until there is no other. "" when nothing is off.
func next_on(not_these: Array = []) -> String:
	var line: Array = part_ids.filter(func(id: String) -> bool: return not is_on(id) and not ps(id).get("gone", false))
	var order: Array = state.get("off", [])
	line.sort_custom(func(a: String, b: String) -> bool: return order.find(a) > order.find(b))
	for soft: bool in [false, true]:
		for id: String in line:
			var c := can_fit(id)
			if not not_these.has(id) and (c.ok or soft and c.soft):
				return id
	for id: String in line:
		if not not_these.has(id):
			return id
	return ""

## What runs out when this comes off: "oil", "coolant" or nothing.
func wet(part: String) -> String:
	var p: Dictionary = parts[part]
	if p.has("wet"):
		return p.wet
	if part.contains("oil_pan") or part.contains("sump") or part.contains("drain_plug"):
		return "oil"
	if p.get("sys", "") == "cooling" and not (part.contains("fan") or part.contains("belt") or part.contains("cap")):
		return "coolant"
	return ""

## Something runs out when this comes off.
func holds_wet(part: String) -> bool:
	var fluid := wet(part)
	return fluid != "" and float(state.fluids.get(fluid, 0.0)) > 0.05

## {ok, why, soft}. `soft` means it is a bad idea, not an impossible one: `fit(part, true)` does it anyway.
func can_fit(part: String) -> Dictionary:
	var r := {"ok": false, "why": "", "soft": false, "parts": []}
	var s := ps(part)
	if s.on:
		r.why = about(part, "The {name} {is} on.")
		return r
	if s.get("gone", false):
		r.why = about(part, "You have no {name} to fit.")
		return r
	var at := reach(part)
	if not at.ok:
		r.why = at.why
		return r
	r.parts = blockers(part)
	if not r.parts.is_empty():
		r.why = _in_the_way(r.parts)
		return r
	r.soft = true
	var first: Array[String] = []
	var loose: Array[String] = []
	for id: String in _behind.get(part, []):
		if not is_on(id):
			if not parts[id].get("optional", false):
				first.append(id)
		elif _left_loose(id, part):
			loose.append(id)
	if not first.is_empty():
		r.parts = first
		r.why = _cap("%s %s in first." % [list_text(first), "goes" if first.size() == 1 else "go"])
	elif not loose.is_empty():
		r.parts = loose
		r.why = about(loose[0], "The {name} {is} not tight yet, and you will not reach {it} after this.") if loose.size() == 1 else _cap("%s are not tight yet, and you will not reach them after this." % list_text(loose))
	elif not stubs(part).is_empty():
		r.why = "There is still a snapped bolt in its hole."
	elif float(s.get("face", 0.0)) > STUCK:
		r.why = "The old one is still stuck to the face. On top of that a new %s leaks. Scrape it clean." % name_of(part)
	elif s.get("squashed", false):
		r.why = "This %s has been squashed once already. A new one is %s." % [name_of(part), "cheap" if float(parts[part].get("price", 0)) < 40 else "the right way"]
	elif not would_soil(part).is_empty():
		r.why = about(part, "The {name} {is} dirty, and would press that into the new %s. Look at {it} closely and brush {it} off first.") % name_of(would_soil(part)[0])
	else:
		r.ok = true
		r.soft = false
	return r

## Clean gaskets that the dirt on this part would spoil, as `fit` would find out.
func would_soil(part: String) -> Array:
	return parts[part].get("holds", []).filter(func(id: String) -> bool: return is_gasket(id) and is_on(id) and float(ps(id).get("soil", 0.0)) <= SOIL and soil_of(id, part) > SOIL)

## Puts it back in place with every fastener started by hand.
func fit(part: String, anyway := false) -> Dictionary:
	var r := can_fit(part)
	r["events"] = []
	if not r.ok and not (anyway and r.soft):
		return r
	r.ok = true
	var s := ps(part)
	s.on = true
	_line_up(part, false)
	s["touched"] = true
	s.erase("order_err")
	state.minutes += 1.0 + float(parts[part].get("kg", 1)) * 0.15
	var bought := 0
	var price := 0.0
	for fid: String in s.fasteners:
		var b: Dictionary = s.fasteners[fid]
		if b.state == "snapped":
			continue
		if b.state in ["rounded", "missing"]:
			bought += 1
			price += 0.6 + torque_of(fasteners[fid]) * 0.02
			s.fasteners[fid] = {"turn": 0.0, "tight": 0.0, "rust": 0.0, "state": "ok", "broke": true}
			b = s.fasteners[fid]
		b.turn = 0.12
		b.tight = 0.0
		b.erase("over")
		b.erase("heat")
	r.events.append({"type": "part_on", "part": part, "grade": s.grade})
	for id: String in [part] + parts[part].get("holds", []):
		if is_gasket(id) and is_on(id) and (id == part or float(ps(part).dirt) > 0.0):
			var soil := maxf(float(ps(id).get("soil", 0.0)), soil_of(id, part))
			if soil > 0.05:
				ps(id)["soil"] = soil
				r.events.append({"type": "soiled", "part": id, "soil": soil})
	if bought > 0:
		r.events.append({"type": "hardware", "part": part, "count": bought, "price": snappedf(price, 0.01)})
	_settle(part, r.events)
	return r

## Another part in place of the one you took off. `grade`: scrap, new, oem.
## Returns {ok, why, old: {part, grade, cond}, loose: parts that were bolted to the old one and are now on the bench}.
func swap(part: String, grade: String) -> Dictionary:
	var s := ps(part)
	if s.on:
		return {"ok": false, "why": "Take the old one off first.", "old": {}, "loose": []}
	var old := {"part": part, "grade": s.grade, "cond": s.cond, "gone": s.get("gone", false)}
	var off := riders(part)
	for id in off:
		ps(id).on = false
		ps(id).settled = false
		for fid: String in ps(id).fasteners:
			if not fs(fid).state in ["snapped", "missing"]:
				fs(fid).turn = 0.0
				fs(fid).tight = 0.0
	state["units"] = int(state.get("units", 0)) + 1
	s.grade = grade
	s.cond = 0.45 + 0.35 * roll("%s:unit%d" % [part, state.units]) if grade == "scrap" else 1.0
	s.dirt = 0.35 if grade == "scrap" else 0.0
	s["fresh"] = true
	for k in ["squashed", "pressed", "gone", "credited"]:
		s.erase(k)
	return {"ok": true, "why": "", "old": old, "loose": off}

## Sold it, lost it, threw it away.
func discard(part: String) -> void:
	if not ps(part).on:
		ps(part)["gone"] = true

# ---------- clean faces ----------

func is_gasket(part: String) -> bool:
	return parts[part].get("gasket", part.contains("gasket"))

## Brush and degreaser. `amount` 1 takes all the dirt off.
func clean(part: String, amount: float) -> void:
	var was := float(ps(part).dirt)
	ps(part).dirt = clampf(was - amount, 0.0, 1.0)
	state.minutes += (was - float(ps(part).dirt)) * 6.0

## Faces with an old gasket on them that a scraper can get at now.
func faces() -> Array[String]:
	var out: Array[String] = []
	for id in part_ids:
		if float(ps(id).get("face", 0.0)) > 0.0 and can_scrape(id).ok:
			out.append(id)
	return out

func can_scrape(part: String) -> Dictionary:
	if is_on(part) or float(ps(part).get("face", 0.0)) <= 0.0:
		return {"ok": false, "why": "There is nothing to scrape off."}
	var at := reach(part)
	if not at.ok:
		return at
	var b := blockers(part)
	if not b.is_empty():
		return {"ok": false, "why": _in_the_way(b)}
	return {"ok": true, "why": ""}

## Takes some of the old gasket off its face. Returns {ok, why, left}.
func scrape(part: String, amount: float) -> Dictionary:
	var r := can_scrape(part)
	r["left"] = float(ps(part).get("face", 0.0))
	if r.ok:
		var now := maxf(0.0, r.left - amount)
		state.minutes += (r.left - now) * 9.0
		if now < 0.02:
			now = 0.0
		ps(part)["face"] = now
		r.left = now
	return r

## What a gasket would sit on, 0 clean to 1 hopeless: leftovers of the old one, and dirt on what clamps it.
func soil_of(part: String, by := "") -> float:
	var dirt := 0.0
	for h: String in _held_by.get(part, []):
		if h == by or (by == "" and not is_on(h)):
			dirt = maxf(dirt, float(ps(h).dirt))
	return clampf(float(ps(part).get("face", 0.0)) + maxf(0.0, dirt - 0.25) * 0.6, 0.0, 1.0)

static func price_of(p: Dictionary, grade: String, car_parts := 1.0) -> int:
	return maxi(1, roundi(float(p.get("price", 10)) * car_parts * float(GRADES.get(grade, GRADES.new).price)))

# ---------- is it done? ----------

func _is_settled(part: String) -> bool:
	if not ps(part).on or not _own_tight(part):
		return false
	var by: Array = _held_by.get(part, [])
	return by.is_empty() or by.any(func(h: String) -> bool: return _is_settled(h))

## Would this one stay loose for good once `cover` is on? A piston under the head gasket still gets its cap from below.
func _left_loose(part: String, cover: String) -> bool:
	if _is_settled(part) or _held_by.get(part, []).has(cover):
		return false
	return not _own_tight(part) or _held_by.get(part, []).all(func(h: String) -> bool: return _behind.get(cover, []).has(h))

func _own_tight(part: String) -> bool:
	var s := ps(part)
	for fid: String in s.fasteners:
		var b: Dictionary = s.fasteners[fid]
		if b.state in ["snapped", "missing"]:
			continue
		if b.state == "stripped":
			if b.turn < 1.0:
				return false
		elif total(b) < SNUG:
			return false
	return true

func settled(part: String) -> bool:
	return ps(part).settled

func _settle(part: String, events: Array) -> void:
	for id: String in [part] + parts[part].get("holds", []):
		var s := ps(id)
		var now := _is_settled(id)
		if now and not s.settled:
			s.settled = true
			s["pressed"] = true
			events.append({"type": "secured", "part": id, "quality": quality(id)})
			for f: String in parts[id].get("cures", []):
				_credit(f, events)
		elif not now:
			s.settled = false
		if now and s.get("undone", []) and not risks().any(func(r: Dictionary) -> bool: return r.part == id):
			var right: Array = s.undone
			s.erase("undone")
			for f: String in right:
				state.faults.erase(f)
			events.append({"type": "set_right", "part": id, "faults": right})

func cure_parts(fault: String) -> Array[String]:
	var out: Array[String] = []
	for id in part_ids:
		if fault in parts[id].get("cures", []):
			out.append(id)
	return out

## A fault is gone when every part that causes it is new and done up. With `cure_any` in the data, one of them is enough.
func _credit(fault: String, events: Array) -> void:
	var all := cure_parts(fault)
	var done: Array[String] = []
	for id in all:
		if ps(id).get("fresh", false) and _is_settled(id):
			done.append(id)
	if done.is_empty() or (done.size() < all.size() and not fault in data.get("cure_any", [])):
		return
	if done.all(func(id: String) -> bool: return fault in ps(id).get("credited", [])):
		return
	var grades := done.map(func(id: String) -> String: return ps(id).grade)
	for id in done:
		ps(id)["credited"] = ps(id).get("credited", []) + [fault]
	var was: bool = fault in state.faults
	state.faults.erase(fault)
	for id in part_ids:
		if fault in ps(id).get("undone", []):
			ps(id).undone.erase(fault)
	events.append({"type": "cured" if was else "renewed", "faults": [fault], "parts": done, "care": care(done), "grade": "scrap" if "scrap" in grades else "new" if "new" in grades else "oem"})

## The rules decide what is really wrong (a junkyard part can be as bad as yours). Call it after they have.
func set_faults(list: Array) -> void:
	for f: String in list:
		if not f in state.faults:
			for id in cure_parts(f):
				var s := ps(id)
				if s.get("fresh", false):
					s.cond = 0.08 + 0.1 * roll(id + ":dud")
				s.erase("fresh")
				s.erase("credited")
	state.faults = list.duplicate()

## How well it is done up, 0 to 1.
func quality(part: String) -> float:
	var s := ps(part)
	var n := 0
	var sum := 0.0
	for fid: String in s.fasteners:
		n += 1
		sum += bolt_quality(fid)
	var q := sum / n if n > 0 else 1.0
	q *= 0.4 + 0.6 * order_quality(part)
	if s.get("squashed", false) and s.on:
		q *= 0.4
	if s.on:
		q *= 1.0 - 0.55 * float(s.get("soil", 0.0))
	return q

func bolt_quality(fid: String) -> float:
	var s := fs(fid)
	if s.state in ["snapped", "missing"]:
		return 0.0
	if s.state == "stripped":
		return 0.2
	var x := total(s)
	if x < SNUG:
		return x * 0.6
	return clampf(1.0 - maxf(0.0, 1.0 - x) * 0.9 - maxf(0.0, x - 1.05) * 1.4, 0.0, 1.0)

## 0 to 1 for `fitPart(..., care)`: how well these parts, and whatever clamps them, are done up.
func care(list: Array) -> float:
	var n := 0
	var sum := 0.0
	for id: String in list:
		var q := quality(id)
		for h: String in _held_by.get(id, []):
			if is_on(h):
				q *= quality(h)
		n += 1
		sum += q
	return sum / maxi(n, 1)

# ---------- what comes back later ----------

## Every way your own work can turn into a fault: [{part, fault, chance, days, why}]. Only parts you have touched.
func risks() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for id in part_ids:
		var s := ps(id)
		if not s.on or not s.get("touched", false):
			continue
		var loose: Array = s.fasteners.keys().filter(func(fid: String) -> bool: return fs(fid).state in ["snapped", "missing", "stripped"] or total(fs(fid)) < SNUG)
		var bad := loose.size()
		var chance := 0.0
		var why := ""
		if bad > 0:
			chance = 0.25 + 0.75 * float(bad) / s.fasteners.size()
			why = "%s on the %s %s." % [_cap(count_text(loose)), name_of(id), "does not hold" if bad == 1 else "do not hold"]
		elif order_quality(id) < 0.75:
			chance = 0.2 + (0.75 - order_quality(id)) * 1.1
			why = about(id, "The {name} {was} pulled down unevenly.")
		elif quality(id) < 0.8 and not s.fasteners.is_empty():
			chance = (0.8 - quality(id)) * 0.7
			why = about(id, "The {name} {is} not at the right torque.")
		if s.get("squashed", false) and chance < 0.65:
			chance = 0.65
			why = about(id, "The {name} had been squashed before.")
		if float(s.get("soil", 0.0)) > SOIL and chance < 0.6 * float(s.soil):
			chance = 0.6 * float(s.soil)
			why = about(id, "The {name} went onto a dirty face.")
		for h: String in parts[id].get("holds", []):
			if not is_on(h) and not parts[h].get("optional", false):
				chance = 0.95
				why = "There is no %s under the %s." % [name_of(h), name_of(id)]
		if chance > 0.02:
			var luck := roll(id + ":when")
			out.append({"part": id, "fault": loose_fault(id), "chance": minf(chance, 0.97), "days": 1 + int(luck * (2.0 + 8.0 * (1.0 - chance))), "why": why})
	return out

## The faults your work has turned into after so many days. The same answer every time you ask.
func come_undone(days: int) -> Array[String]:
	var out: Array[String] = []
	for r in risks():
		if r.fault != "" and days >= r.days and roll(r.part + ":luck") < r.chance and not out.has(r.fault) and not r.fault in state.faults:
			out.append(r.fault)
	return out

## A night over your own work. What was not done well enough holds for a while and then turns into a fault: [{part, fault, why}].
## Do the work again properly and it is gone ("set_right"). No new part is needed for that, unless the old one was squashed.
func night() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	var doubtful := {}
	for r in risks():
		var s := ps(r.part)
		doubtful[r.part] = true
		s["nights"] = int(s.get("nights", 0)) + 1
		if r.fault == "" or r.fault in state.faults or s.nights < r.days or roll(r.part + ":luck") >= r.chance:
			continue
		state.faults.append(r.fault)
		s["undone"] = s.get("undone", []) + [r.fault]
		for id in cure_parts(r.fault):
			ps(id).erase("credited")
		out.append(r)
	for id in part_ids:
		if not doubtful.has(id):
			ps(id).erase("nights")
	return out

## Which fault of the rules this part turns into when it is badly fitted.
func loose_fault(part: String) -> String:
	var p: Dictionary = parts[part]
	if p.has("loose"):
		return p.loose
	for h: String in p.get("holds", []):
		if not parts[h].get("cures", []).is_empty():
			return parts[h].cures[0]
	if not p.get("cures", []).is_empty():
		return p.cures[0]
	return texts().loose.get(p.get("sys", ""), "")

## What an engine can do without for a while, by system and by name. It is loud, hot or dirty then, but it runs.
const LUXURY_SYS: Array[String] = ["exhaust", "brakes", "chassis", "cabin", "cooling", "body"]
const LUXURY: Array[String] = ["air_box_lid", "air_filter", "air_box", "oil_cap", "dipstick", "breather", "fan_belt", "alternator", "alternator_strap", "clutch_cable", "gearbox_cover", "synchro_set"]

## What the key does: {how, why}. "" it starts, "stop" nobody would turn it, "click" not even the starter turns, "crank" it turns over and does not catch.
func key() -> Dictionary:
	if state.engine_out:
		return {"how": "click", "why": "Nothing happens. The engine is not in it."}
	var off := part_ids.filter(func(id: String) -> bool: return not is_on(id) and not parts[id].get("optional", false) and not parts[id].get("sys", "") in LUXURY_SYS and not id in LUXURY)
	for id: String in ["battery", "starter"]:
		if id in off:
			return {"how": "click", "why": about(id, "Only a click. The {name} {is} not in it.")}
	for id: String in off:
		if id.begins_with("battery"): # a lead or a clamp
			return {"how": "click", "why": about(id, "Only a click. The {name} {is} off.")}
	if off:
		return {"how": "crank", "why": "It turns over and does not catch. " + (about(off[0], "The {name} {is} still off.") if off.size() == 1 else "%d parts are still off, the %s for one." % [off.size(), name_of(off[0])])}
	if float(state.fluids.get("oil", 1.0)) < 0.5:
		return {"how": "stop", "why": "There is no oil in it. One minute like this and the engine is scrap."}
	return {"how": "", "why": ""}

## Can it run? {ok, why, parts, fluids}
func ready() -> Dictionary:
	var off: Array[String] = []
	for id in part_ids:
		if not is_on(id) and not parts[id].get("optional", false):
			off.append(id)
	var dry: Array[String] = []
	for f: String in state.fluids:
		if state.fluids[f] < 0.5:
			dry.append(f)
	var why := ""
	if state.engine_out:
		why = "The engine is on the stand."
	elif off.size() > 3:
		why = "%d parts are still off." % off.size()
	elif not off.is_empty():
		why = about(off[0], "The {name} {is} still off.") if off.size() == 1 else _cap("%s are still off." % list_text(off))
	elif not dry.is_empty():
		why = "There is no %s in it." % " or ".join(dry)
	return {"ok": why == "", "why": why, "parts": off, "fluids": dry}

# ---------- words ----------

static func texts() -> Dictionary:
	if _texts.is_empty():
		_texts = load_data("res://mech/data/damage.json")
	return _texts

## What you see when you turn it over in your hands: {name, about, grade, cond, word, text, kg, price, marks: [{kind, text, fault, seed}]}
func describe(part: String) -> Dictionary:
	var p: Dictionary = parts[part]
	var s := ps(part)
	var word := {}
	for c: Dictionary in texts().conditions:
		if s.cond >= c.from:
			word = c
	var marks: Array[Dictionary] = []
	if not s.on and not s.get("fresh", false):
		for f: String in p.get("shows", []):
			if f in state.faults:
				var m: Dictionary = texts().faults.get(f, {})
				marks.append({"kind": m.get("mark", "crack"), "text": m.get("text", "Something is wrong here."), "fault": f, "seed": int(roll(part + f) * 1e6)})
	if s.get("squashed", false):
		marks.append({"kind": "crack", "text": "Squashed flat. It sealed once.", "fault": "", "seed": int(roll(part + "sq") * 1e6)})
	elif s.cond < 0.45 and marks.is_empty():
		var kind := "rust" if p.get("sys", "") in ["exhaust", "cooling", "brakes", "chassis"] else "score"
		marks.append({"kind": kind, "text": word.get("text", ""), "fault": "", "seed": int(roll(part + "w") * 1e6)})
	return {"part": part, "name": p.get("name", part), "about": p.get("about", ""), "grade": s.grade, "cond": s.cond, "word": word.get("word", ""), "text": word.get("text", ""),
		"kg": p.get("kg", 0), "price": p.get("price", 0), "marks": marks}

## One line about a fastener: what is wrong with it, or nothing.
func bolt_trouble(fid: String) -> String:
	var s := fs(fid)
	match s.state:
		"snapped": return "Snapped off in the hole."
		"rounded": return "The corners are gone."
		"missing": return "Missing."
		"stripped": return "The thread is stripped."
		"seized":
			if s.get("soak", 0.0) >= 0.95:
				return "Soaked through. It may let go now."
			return "Oil is creeping in." if s.has("oil") else "Rusted solid."
	if s.get("dmg", 0.0) > 0.0:
		return "The corners are going."
	if s.rust > 0.35 and not s.get("broke", false):
		return "Rusty."
	if s.turn >= 1.0 and total(s) < SNUG:
		return "Loose."
	return "Too tight." if s.get("over", 0.0) > 0.25 else ""
