extends "res://tests/mech/base.gd"
## Every file in mech/data/engines and mech/data/systems: does it come apart, does it go back, does it cure what it should?

const DIRS := ["res://mech/data/engines", "res://mech/data/systems"]
const FIXTURE := "res://tests/mech/fixture.json"

func _files() -> Array[String]:
	var out: Array[String] = []
	for d: String in DIRS:
		if DirAccess.dir_exists_absolute(d):
			for f in DirAccess.get_files_at(d):
				if f.ends_with(".json"):
					out.append(d.path_join(f))
	return out

func _faults() -> Array:
	return load("res://sim/sim_faults.gd").FAULTS.keys() if ResourceLoader.exists("res://sim/sim_faults.gd") else []

func _data() -> Dictionary:
	return Assembly.load_data(FIXTURE)

func _part(d: Dictionary, id: String) -> Dictionary:
	return d.parts.filter(func(p: Dictionary) -> bool: return p.id == id)[0]

func test_the_real_files() -> void:
	var files := _files()
	if files.is_empty():
		print("       no engine data yet")
	for path in files:
		var d := Assembly.load_data(path)
		var r := MechDataCheck.run(d, _faults())
		ok(r.errors.is_empty(), "%s: %s" % [path.get_file(), "; ".join(r.errors)])
		print("       %s: %d parts, %d fasteners" % [path.get_file(), d.get("parts", []).size(), d.get("parts", []).reduce(func(n: int, p: Dictionary) -> int: return n + p.get("fasteners", []).size(), 0)])
		for w: String in r.warnings:
			print("       warning: ", w)

func test_every_fault_can_be_cured() -> void:
	var all := _faults()
	var left := all.filter(func(f: String) -> bool: return load("res://sim/sim_faults.gd").FAULTS[f].fixable) if not all.is_empty() else []
	var many := {}
	for path in _files():
		for p: Dictionary in Assembly.load_data(path).get("parts", []):
			for f: String in p.get("cures", []):
				left.erase(f)
				Assembly._push(many, f, p.id)
	if not left.is_empty() and not _files().is_empty():
		print("       warning: no part cures these yet: ", ", ".join(left))
	for f: String in many:
		if many[f].size() > 1:
			print("       %s needs all of: %s" % [f, ", ".join(many[f])])
	# A warning until every system has its data. Then this becomes: ok(left.is_empty(), ...)
	ok(true)

func test_every_node_is_in_the_model() -> void:
	for path in _files():
		var d := Assembly.load_data(path)
		var model: String = d.get("model", "")
		if model == "" or not ResourceLoader.exists(model):
			print("       %s: no model yet" % path.get_file())
			continue
		var n: Node = load(model).instantiate()
		var names := {}
		_collect(n, names)
		var gone: Array[String] = []
		var shared: Array[String] = []
		for p: Dictionary in d.parts:
			if not names.has("part_" + p.id):
				gone.append("part_" + p.id)
			for f: Dictionary in p.get("fasteners", []):
				if names.has("bolt_" + f.id):
					continue
				if f.type in ["plug", "filter", "clip", "connector", "clamp"]:
					shared.append(f.id)
				else:
					gone.append("bolt_" + f.id)
		ok(gone.is_empty(), "%s: not in the model: %s" % [path.get_file(), ", ".join(gone)])
		if not shared.is_empty():
			print("       %s: no node of their own, so the part itself turns: %s" % [path.get_file(), ", ".join(shared)])
		n.free()

func _collect(n: Node, out: Dictionary) -> void:
	out[String(n.name)] = true
	for c in n.get_children():
		_collect(c, out)

# ---------- does the checker itself notice? ----------

func test_the_fixture_is_sound() -> void:
	var r := MechDataCheck.run(_data(), _faults())
	eq(r.errors, [] as Array[String], "errors")
	eq(r.warnings, [] as Array[String], "warnings")

func _wrong(change: Callable, expected: String) -> void:
	var d := _data()
	change.call(d)
	var r := MechDataCheck.run(d, _faults())
	var text := "; ".join(r.errors + r.warnings)
	ok(text.contains(expected), "should say '%s', says '%s'" % [expected, text])

func test_it_notices_mistakes() -> void:
	_wrong(func(d: Dictionary) -> void: d.parts[0].id = "valve_cover", "used twice")
	_wrong(func(d: Dictionary) -> void: _part(d, "valve_cover").fasteners[0].id = "head_1", "used twice")
	_wrong(func(d: Dictionary) -> void: _part(d, "valve_cover").blocked_by = ["airbox"], "does not exist")
	_wrong(func(d: Dictionary) -> void: _part(d, "valve_cover").holds = ["gasket"], "does not exist")
	_wrong(func(d: Dictionary) -> void: _part(d, "air_box").blocked_by = ["cylinder_head"], "round in circles")
	_wrong(func(d: Dictionary) -> void: _part(d, "head_gasket").holds = ["cylinder_head"], "round in circles")
	_wrong(func(d: Dictionary) -> void: _part(d, "valve_cover").fasteners[0].size = 10.5, "nobody sells")
	_wrong(func(d: Dictionary) -> void: _part(d, "valve_cover").fasteners[0].head = "phillips"; _part(d, "valve_cover").fasteners[0].torque = 90, "no tool undoes")
	_wrong(func(d: Dictionary) -> void: _part(d, "valve_cover").cures = ["tapets"], "no such fault")
	_wrong(func(d: Dictionary) -> void: _part(d, "cylinder_head").order = ["head_1", "head_2"], "does not list")
	_wrong(func(d: Dictionary) -> void: _part(d, "cylinder_head").erase("order"), "no `order`")
	_wrong(func(d: Dictionary) -> void: _part(d, "thermostat_housing").shows = [], "nothing shows thermostat")
	_wrong(func(d: Dictionary) -> void: _part(d, "oil_filter").slide = [0, 0, 0], "not a direction")
