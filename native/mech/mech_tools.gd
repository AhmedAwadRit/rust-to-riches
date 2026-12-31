class_name MechTools
extends RefCounted
## The toolbox: what every tool can do (from data/tools.json) and which ones you own.
## The catalogue is static, so the assembly can ask about a tool without having a toolbox.

const PATH := "res://mech/data/tools.json"

static var _all := {}
static var _order: Array[String] = []
static var _sets := {}

var owned: Array[String] = []
var sets: Array[String] = []
var uses := {} ## what is left in a can: {penetrating_oil: 40}

# ---------- the catalogue ----------

static func _load() -> void:
	if not _all.is_empty():
		return
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(PATH))
	for t: Dictionary in d.tools:
		_all[t.id] = t
		_order.append(t.id)
	for s: Dictionary in d.sockets:
		_sets[s.id] = s

static func tool_data(id: String) -> Dictionary:
	_load()
	return _all.get(id, {})

## A set of sockets or bits: {id, name, about, price, sizes or heads}
static func set_data(id: String) -> Dictionary:
	_load()
	return _sets.get(id, {})

static func set_ids() -> Array:
	_load()
	return _sets.keys()

static func ids() -> Array[String]:
	_load()
	return _order

static func socket_sets() -> Dictionary:
	_load()
	return _sets

## "a 12 mm socket", "a T30 bit"
static func size_text(f: Dictionary) -> String:
	var n := num(f.get("size", 0))
	match f.get("head", "hex"):
		"hex": return n + " mm"
		"torx": return "T" + n
		"allen": return n + " mm Allen"
		"slotted": return "slotted"
		"phillips": return "Phillips"
	return "by hand"

static func num(v: Variant) -> String:
	var x := float(v)
	return str(int(x)) if is_equal_approx(x, roundf(x)) else str(snappedf(x, 0.1))

# ---------- yours ----------

## A new toolbox holds the things marked `start`. With `everything` it is a full workshop.
static func fresh(everything := false) -> MechTools:
	_load()
	var m := MechTools.new()
	for id in _order:
		if everything or _all[id].get("start", false):
			m.own(id)
	for id: String in _sets:
		if everything or _sets[id].get("start", false):
			m.own(id)
	return m

func own(id: String) -> void:
	_load()
	if _sets.has(id):
		if not sets.has(id):
			sets.append(id)
	elif _all.has(id):
		if not owned.has(id):
			owned.append(id)
		if _all[id].has("uses"):
			uses[id] = float(uses.get(id, 0)) + float(_all[id].uses)

func owns(id: String) -> bool:
	return owned.has(id) or sets.has(id)

## Can you buy it? {ok, why, price}. `needs` keeps you from standing a car on air.
func quote(id: String) -> Dictionary:
	_load()
	var t: Dictionary = _all.get(id, _sets.get(id, {}))
	if t.is_empty():
		return {"ok": false, "why": "No such tool.", "price": 0}
	if owns(id) and not t.has("uses"):
		return {"ok": false, "why": "You own one.", "price": t.price}
	for n: String in t.get("needs", []):
		if not owns(n):
			return {"ok": false, "why": "It needs the %s first." % lower(_all[n].name), "price": t.price}
	return {"ok": true, "why": "", "price": t.price}

## Tool ids of the browser game, so its checks and its repair times keep working.
func sim_tools() -> Array[String]:
	var out: Array[String] = ["magnet"]
	for id in owned:
		var s: String = _all[id].get("sim", "")
		if s != "" and not out.has(s) and (s != "ramps" or id == "lift" or owns("floor_jack")):
			out.append(s)
	return out

## Adds what a browser save already paid for.
func from_sim(list: Array) -> void:
	for s: String in list:
		match s:
			"ramps":
				own("floor_jack")
				own("jack_stands")
			"airTools": own("impact_wrench")
			"scanner": own("analyser")
			"compression": own("compression_tester")
			"multimeter", "stethoscope": own(s)

func sizes() -> Array[float]:
	var out: Array[float] = []
	for id in sets:
		for n: Variant in _sets[id].get("sizes", []):
			if not out.has(float(n)):
				out.append(float(n))
	out.sort()
	return out

func has_bits(head: String) -> bool:
	return sets.any(func(id: String) -> bool: return head in _sets[id].get("heads", []))

## The socket you would reach for: the right one, or the next size up. 0 when nothing goes on.
func socket_for(f: Dictionary) -> float:
	var want := float(f.get("size", 0))
	for n in sizes():
		if n >= want and n <= want + 1.01:
			return n
	return 0.0

## Can this tool of yours do something with this fastener now? {ok, why, socket, exact}
func fits(id: String, f: Dictionary, s: Dictionary, loosen: bool) -> Dictionary:
	if not owns(id):
		return {"ok": false, "why": "You do not own one.", "socket": 0.0, "exact": false}
	var socket := float(f.get("size", 0))
	var t := tool_data(id)
	if t.get("group", "") == "socket" and not s.get("state", "ok") in ["rounded", "snapped"]:
		if f.head == "hex":
			socket = socket_for(f)
			if socket == 0.0:
				return {"ok": false, "why": "You have no %s mm socket." % num(f.size), "socket": 0.0, "exact": false}
		elif f.head in ["torx", "allen"] and not has_bits(f.head):
			return {"ok": false, "why": "You have no %s bit." % size_text(f), "socket": 0.0, "exact": false}
	var r := accepts(t, f, s, loosen)
	return {"ok": r.ok, "why": r.why, "socket": socket, "exact": is_equal_approx(socket, float(f.get("size", 0)))}

## Can a tool like this turn a fastener like that? Says why not.
static func accepts(t: Dictionary, f: Dictionary, s: Dictionary, loosen: bool) -> Dictionary:
	var name: String = lower(t.get("name", "tool"))
	if t.is_empty() or t.kind != "driver":
		return _no("The %s does not turn anything." % name)
	match s.get("state", "ok"):
		"snapped":
			return _yes() if t.get("stub", false) else _no("The head is gone and the rest is still in the hole. That wants an extractor.")
		"rounded":
			if loosen and t.has("rounded") and float(f.get("size", 0)) <= float(t.get("max_size", 99)):
				return _yes()
			return _no("The corners are gone. Nothing normal will hold it.")
		"stripped":
			if t.get("thread", false):
				return _yes()
	if t.get("tighten_only", false) and loosen and s.get("tight", 0.0) > 0.0:
		return _no("That is a measuring tool. Break bolts with something you do not like.")
	var ok: bool = f.head in t.get("heads", []) or f.type in t.get("types", [])
	if ok and f.head == "hex" and float(f.size) < float(t.get("min_size", 0)):
		return _no("The %s would twist a bolt that small in half." % name)
	if ok:
		return _yes()
	return _no("The %s %s not fit %s." % [name, "do" if name.ends_with("s") else "does", HEADS.get(f.head, "that")])

const HEADS := {"hex": "a hex head", "slotted": "a slot", "phillips": "a cross", "torx": "a Torx head", "allen": "an Allen head", "hand": "that"}

static func _yes() -> Dictionary:
	return {"ok": true, "why": ""}

static func _no(why: String) -> Dictionary:
	return {"ok": false, "why": why}

## A name in the middle of a sentence. Proper names keep their capitals.
static func lower(s: String) -> String:
	for w in ["Phillips", "Torx", "Allen", "EGR", "PCV"]:
		if s.begins_with(w):
			return s
	return s.left(1).to_lower() + s.substr(1)

# ---------- saving ----------

func to_dict() -> Dictionary:
	return {"owned": owned.duplicate(), "sets": sets.duplicate(), "uses": uses.duplicate()}

static func restore(d: Dictionary) -> MechTools:
	var m := MechTools.new()
	for id: String in d.get("owned", []):
		if not tool_data(id).is_empty():
			m.owned.append(id)
	for id: String in d.get("sets", []):
		if socket_sets().has(id):
			m.sets.append(id)
	for id: String in d.get("uses", {}):
		m.uses[id] = float(d.uses[id])
	return m
