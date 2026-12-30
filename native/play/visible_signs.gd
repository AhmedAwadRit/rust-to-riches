class_name VisibleSigns
extends RefCounted
## Three symptoms of the hood check that you see on the car itself, not only read:
##   mayoCap     take the oil filler cap off: creamy sludge under it and in the neck. A sound engine has a thin film of clear oil there.
##   lowCoolant  the coolant stands near the bottom of its tank.
##   oilyBlock   fresh oil below the place it comes from. Which place that is, the fault says, and the player has to find out.
## The rules decide what a car shows, `follow` makes it look like that. Call it when the signs or the parts have changed; it does only what is new.
##
## What it costs: the oil is projected (decals), so it takes the shape of whatever is there and is no draw call. The low coolant is the tank's own
## mesh with less in it. The sludge is one small mesh under the cap and one in the neck, and only while the cap is off.

const NEAR := 7.0                  ## meters. From farther away nobody sees any of it
const LOW := 0.095                 ## how full the tank is with lowCoolant, as a share of its height
const OIL := "res://assets/engines/%s%s.png"
const TANK := "part_coolant_tank"
const PLASTIC := Color(0.76, 0.76, 0.70, 0.24) ## of the tank: thin enough to see the liquid stand in it
const COOLANT := Color(0.0, 0.42, 0.11)
const CAP := "oil_cap"

## The filler hole: radius of the plug under the cap, how far it reaches down, radius of the neck, how deep its wall goes. Millimeters.
const NECKS := {"v8": [18.8, 8.0, 19.0, 17.0], "": [16.6, 10.0, 17.5, 17.0]}

## Where it leaks, in the engine's own axes (+X the belt end, Y up): middle of the joint, way out of the metal, width, height, picture.
## A run hangs from its joint; a pool lies round its point and looks down.
const LEAKS := {
	"i4": {
		"rockerGasket": [[Vector3(-0.03, 0.316, -0.062), Vector3(0, 0.6, -1), 0.30, 0.24, "oil_run", 0.16], [Vector3(0.0, 0.316, 0.062), Vector3(0, 0.6, 1), 0.28, 0.24, "oil_run", 0.16]],
		"rearMain": [[Vector3(-0.185, -0.11, 0.0), Vector3.DOWN, 0.26, 0.22, "oil_pool", 0.14], [Vector3(-0.20, 0.02, -0.11), Vector3(0, 0.35, -1), 0.16, 0.17, "oil_run", 0.12]],
	},
	"i6": {
		"rockerGasket": [[Vector3(0.06, 0.371, -0.062), Vector3(0, 0.6, -1), 0.40, 0.26, "oil_run", 0.16], [Vector3(0.05, 0.371, 0.062), Vector3(0, 0.6, 1), 0.38, 0.26, "oil_run", 0.16]],
		"rearMain": [[Vector3(-0.30, -0.13, 0.0), Vector3.DOWN, 0.28, 0.24, "oil_pool", 0.20], [Vector3(-0.31, 0.02, -0.14), Vector3(0, 0.35, -1), 0.17, 0.19, "oil_run", 0.14]],
	},
	"v8": {
		"rockerGasket": [[Vector3(0.02, 0.188, -0.285), Vector3(0, 0.6, -1), 0.36, 0.24, "oil_run", 0.16], [Vector3(0.0, 0.188, 0.285), Vector3(0, 0.6, 1), 0.34, 0.24, "oil_run", 0.16], [Vector3(0.245, 0.235, -0.225), Vector3(1, 0.3, 0), 0.15, 0.22, "oil_run", 0.07]],
		"rearMain": [[Vector3(-0.26, -0.13, 0.0), Vector3.DOWN, 0.28, 0.24, "oil_pool", 0.20], [Vector3(-0.27, 0.02, -0.14), Vector3(0, 0.35, -1), 0.17, 0.19, "oil_run", 0.14]],
	},
	"i2": {
		"rockerGasket": [[Vector3(0.0, 0.316, -0.062), Vector3(0, 0.6, -1), 0.19, 0.24, "oil_run", 0.16], [Vector3(0.0, 0.316, 0.062), Vector3(0, 0.6, 1), 0.19, 0.24, "oil_run", 0.16]],
		"rearMain": [[Vector3(-0.105, -0.11, 0.0), Vector3.DOWN, 0.24, 0.22, "oil_pool", 0.14], [Vector3(-0.12, 0.02, -0.11), Vector3(0, 0.35, -1), 0.16, 0.17, "oil_run", 0.12]],
	},
}

var shown := {}                    ## what can be seen now: sign or fault that leaks -> true. For tests and for whoever wants to know
var car: Car
var _oil := {}                     ## fault: its Decals
var _full: Mesh                    ## the tank as it came, filled
var _in_cap: MeshInstance3D
var _in_neck: MeshInstance3D
var _look := ""                    ## what lies in the neck now: "", "oil", "mayo"

func _init(of: Car) -> void:
	car = of

func follow() -> void:
	var signs := car.signs()
	_coolant("lowCoolant" in signs)
	if car.engine == null:
		return
	if not car.engine.part_moved.is_connected(_moved):
		car.engine.part_moved.connect(_moved)
	_leaks()
	_neck("mayoCap" in signs)

func _moved(part: String, _to: String) -> void:
	if part == CAP or part.begins_with("valve_cover"):
		_neck("mayoCap" in car.signs())

func _tell(what: String, on: bool) -> void:
	if on:
		shown[what] = true
	else:
		shown.erase(what)

# ---------- coolant ----------

func _coolant(low: bool) -> void:
	var tank := car.find(TANK) as MeshInstance3D
	if tank == null or (_full and low == shown.has("lowCoolant")):
		return
	if _full == null:
		_full = tank.mesh
		for k in _full.get_surface_count():
			var was := _full.surface_get_material(k) as StandardMaterial3D
			if was and was.resource_name in ["plastic_milk", "coolant"]:
				tank.set_surface_override_material(k, _clear(was))
	tank.mesh = _poured(_full, LOW) if low else _full
	_tell("lowCoolant", low)

static var _seen_through := {}
## The model's own material with another color, so it needs no draw program of its own.
static func _clear(was: StandardMaterial3D) -> StandardMaterial3D:
	if not _seen_through.has(was.resource_name):
		var m := was.duplicate() as StandardMaterial3D
		m.albedo_color = COOLANT if was.resource_name == "coolant" else PLASTIC
		_seen_through[was.resource_name] = m
	return _seen_through[was.resource_name]

static var _low := {}              ## mesh: the same with less in it. Cars of a kind share it

## The same tank with its liquid at `share` of the height. What stood higher comes down to the new surface, so it stays a closed body.
static func _poured(tank: Mesh, share: float) -> Mesh:
	var old: Variant = _low.get(tank)
	if old is WeakRef and (old as WeakRef).get_ref():
		return (old as WeakRef).get_ref()
	var box := tank.get_aabb()
	var top := box.position.y + box.size.y * share
	var m := ArrayMesh.new()
	for k in tank.get_surface_count():
		var a := tank.surface_get_arrays(k)
		var look := tank.surface_get_material(k)
		if look and look.resource_name == "coolant":
			var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
			var n: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
			for i in v.size():
				if v[i].y > top:
					v[i].y = top
					if n[i].y > 0.3:
						n[i] = Vector3.UP
			a[Mesh.ARRAY_VERTEX] = v
			a[Mesh.ARRAY_NORMAL] = n
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
		m.surface_set_material(k, look)
	_low[tank] = weakref(m)
	return m

# ---------- oil ----------

func _leaks() -> void:
	var at: Dictionary = LEAKS.get(String(car.asm.data.get("id", "")), {})
	var now: Dictionary = car.car.get("signs", {})
	for fault: String in at:
		var on: bool = "oilyBlock" in now.get(fault, [])
		if on == _oil.has(fault):
			continue
		if on:
			_oil[fault] = at[fault].map(_patch)
		else:
			for d: Decal in _oil[fault]:
				d.queue_free()
			_oil.erase(fault)
		_tell(fault, on)
	_tell("oilyBlock", not _oil.is_empty())

func _patch(p: Array) -> Decal:
	var d := Decal.new()
	d.name = p[4]
	d.texture_albedo = load(OIL % [p[4], ""])
	d.texture_orm = load(OIL % [p[4], "_orm"])
	d.texture_normal = load(OIL % [p[4], "_normal"])
	var out: Vector3 = p[1].normalized()
	var hangs: bool = p[4] == "oil_run"
	var down := (Vector3.DOWN - out * out.dot(Vector3.DOWN)).normalized() if hangs else Vector3.BACK # the picture's own "down", along the metal
	d.basis = Basis(out.cross(down), out, down)
	d.size = Vector3(p[2], p[5] if p.size() > 5 else 0.10, p[3])
	d.position = p[0] + (down * float(p[3]) * 0.5 if hangs else Vector3.ZERO)
	d.cull_mask = Car.SMALL        # the engine and what is bolted to it; not the floor, not the body
	d.upper_fade = 0.05
	d.lower_fade = 0.05
	d.normal_fade = 0.35           # not on faces that look away from the leak
	d.distance_fade_enabled = true
	d.distance_fade_begin = NEAR
	d.distance_fade_length = 2.0
	car.engine_model.add_child(d)
	return d

# ---------- under the filler cap ----------

func _neck(mayo: bool) -> void:
	var open: bool = car.engine.part_nodes.has(CAP) and not car.asm.is_on(CAP)
	var look := "" if not open else "mayo" if mayo else "oil"
	_tell("mayoCap", look == "mayo")
	if look == _look:
		return
	_look = look
	for m: MeshInstance3D in [_in_cap, _in_neck]:
		if m:
			m.queue_free()
	_in_cap = null
	_in_neck = null
	if look == "":
		return
	var cap: Node3D = car.engine.part_nodes[CAP]
	var host: Node3D = car.engine._up[CAP]
	var n: Array = NECKS.get(String(car.asm.data.get("id", "")), NECKS[""])
	var seed_ := int(car.car.get("seed", 1))
	var s: Array = car.asm.parts[CAP].get("slide", [0, 1, 0])
	var up := Vector3(s[0], s[1], s[2]).normalized()   # out of the hole, in the engine's axes, which a cap's node shares
	var stand := Transform3D(Basis(Quaternion(Vector3.UP, up)), Vector3.ZERO)
	_in_cap = _dab(coat(PackedVector2Array([Vector2(0.01, -n[1]), Vector2(n[0] - 2.4, -n[1]), Vector2(n[0], -n[1] + 1.1), Vector2(n[0], -2.0)]), look, seed_), look)
	cap.add_child(_in_cap)
	_in_cap.transform = stand
	_in_neck = _dab(coat(PackedVector2Array([Vector2(n[2] + 2.2, 0.0), Vector2(n[2] + 0.5, 0.0), Vector2(n[2], -0.6), Vector2(n[2], -n[3])]), look, seed_ + 5), look)
	host.add_child(_in_neck)
	_in_neck.transform = (car.engine._home[CAP] as Transform3D) * stand

func _dab(mesh: Mesh, look: String) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.name = "in_the_neck"
	m.mesh = mesh
	m.material_override = _stuff(look)
	m.layers = Car.SMALL
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.visibility_range_end = 3.0
	return m

static var _stuffs := {}
static func _stuff(look: String) -> StandardMaterial3D:
	if not _stuffs.has(look):
		var m := StandardMaterial3D.new()
		m.vertex_color_use_as_albedo = true
		m.vertex_color_is_srgb = true
		if look == "mayo":         # oil and water beaten to a cream: wet, but not a mirror
			m.roughness = 0.34
			m.metallic_specular = 0.45
		else:
			m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			m.roughness = 0.07
			m.metallic_specular = 0.6
		_stuffs[look] = m
	return _stuffs[look]

const ROUND := 48
const STEP := 1.15                 ## millimeters between two rows

## A coat on a turned shape. `profile` goes from its middle or its top to its lower edge: (radius, height) in millimeters, metal on the left hand
## of the way. How thick it lies, noise decides; where that comes out below nothing, the metal shows.
static func coat(profile: PackedVector2Array, look: String, seed_: int) -> ArrayMesh:
	var line := PackedVector2Array()
	var side := PackedVector2Array()
	for i in profile.size() - 1:
		var a := profile[i]
		var b := profile[i + 1]
		var steps := maxi(1, roundi(a.distance_to(b) / STEP))
		var t := (b - a).normalized()
		for k in steps + (1 if i == profile.size() - 2 else 0):
			line.append(a.lerp(b, float(k) / steps))
			side.append(Vector2(t.y, -t.x))
	for i in range(1, side.size() - 1): # round the corners
		side[i] = (side[i - 1] + side[i] * 2.0 + side[i + 1]).normalized()
	var lump := FastNoiseLite.new()
	lump.seed = seed_
	lump.frequency = 0.075
	lump.fractal_octaves = 3
	lump.fractal_gain = 0.38
	var fine := FastNoiseLite.new()
	fine.seed = seed_ + 2
	fine.frequency = 0.24
	var swirl := FastNoiseLite.new()
	swirl.seed = seed_ + 1
	swirl.frequency = 0.07
	swirl.domain_warp_enabled = true
	swirl.domain_warp_amplitude = 14.0
	swirl.domain_warp_frequency = 0.05
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_ * 7 + 3
	var peaks: Array[Vector3] = []     # where the cap was pulled out of it, or where a drop hangs: angle, row, size
	for i in 9:
		peaks.append(Vector3(rng.randf() * TAU, rng.randf() * line.size(), rng.randf_range(1.1, 2.6)))
	var mayo := look == "mayo"
	var rows := line.size()
	var at := PackedVector3Array()
	var tint := PackedColorArray()
	for i in rows:
		var last := smoothstep(0.0, 2.5, float(mini(rows - 1 - i, i if line[0].x > 1.0 else 99)))
		for k in ROUND:
			var w := TAU * k / ROUND
			var dir := Vector3(cos(w), 0, sin(w))
			var p := dir * line[i].x + Vector3.UP * line[i].y
			var n1 := lump.get_noise_3dv(p)
			var n2 := swirl.get_noise_3dv(p)
			var bump := 0.0
			for q in peaks:
				var d := p.distance_to(Vector3(cos(q.x), 0, sin(q.x)) * line[int(q.y)].x + Vector3.UP * line[int(q.y)].y) / q.z
				bump = maxf(bump, exp(-d * d * 1.4) * q.z)
			var thick := 0.0
			if mayo:
				thick = (0.46 + 1.7 * n1 + 0.4 * maxf(0.0, n2) + 0.30 * fine.get_noise_3dv(p) + bump * 0.36) * last - 0.10
				var c := Color("a88a5e").lerp(Color("805e36"), clampf(0.40 - n2 * 1.3, 0.0, 1.0)).lerp(Color("4a301a"), clampf(0.62 - thick * 1.1, 0.0, 0.85))
				tint.append(c)
			else:
				thick = 0.10 + 0.10 * n1 + (bump * 0.34 if bump > 0.6 else 0.0)
				var c := Color("8a5418").lerp(Color("5a3209"), clampf(0.5 + n2, 0.0, 1.0))
				c.a = clampf((0.42 + 0.5 * n1 + bump * 0.18) * last, 0.0, 0.8)
				tint.append(c)
			at.append((p + (dir * side[i].x + Vector3.UP * side[i].y) * thick) * 0.001)
	var index := PackedInt32Array()
	var normal := PackedVector3Array()
	normal.resize(at.size())
	for i in rows - 1:
		for k in ROUND:
			var a := i * ROUND + k
			var b := i * ROUND + (k + 1) % ROUND
			for t: Array in [[a, b, a + ROUND], [b, b + ROUND, a + ROUND]]:
				var f := (at[t[2]] - at[t[0]]).cross(at[t[1]] - at[t[0]]) # Godot's front is the clockwise side
				for v: int in t:
					index.append(v)
					normal[v] += f
	for i in normal.size():
		normal[i] = normal[i].normalized() if normal[i].length_squared() > 1e-20 else Vector3.UP
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = at
	arrays[Mesh.ARRAY_NORMAL] = normal
	arrays[Mesh.ARRAY_COLOR] = tint
	arrays[Mesh.ARRAY_INDEX] = index
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return m
