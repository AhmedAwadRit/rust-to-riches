class_name VisibleSigns
extends RefCounted
## What you can see on the car itself of what the rules say is wrong with it, instead of only reading it:
##   mayoCap     take the oil filler cap off: creamy sludge under it and in the neck. A sound engine has a thin film of clear oil there.
##   lowCoolant  the coolant stands near the bottom of its tank.
##   oilyBlock   fresh oil below the place it comes from. Which place that is, the fault says, and the player has to find out.
##   tornSeats   a seam of the driver's seat has opened, and one more place on one of the front seats. Every car has its own.
##   wornPedals  clutch and brake trodden smooth, bare steel at one corner.
##   dampCarpet  a wet patch in one front footwell: at the bulkhead if the heater leaks, at the pillar if the windshield does.
##   panelGap    the hood or the right front fender hangs crooked, so its gap runs from narrow to wide.
##   unevenTire  one edge of the tread is gone on the axle the fault is about. baldTires: all of it, on all four.
##   scoredDisc  grooves and a rusty lip on the front rotors, on the car and in your hand.
##   rottenRail  two holes in the left chassis rail. Somebody who has welded plates over them has left those there: `plated` in the car's extra.
## The rules decide what a car shows, `follow` makes it look like that. Call it when the signs or the parts have changed; it does only what is new.
##
## What it costs: whatever is painted on is projected (decals), so it takes the shape of what is there and is no draw call. Coolant and tires are
## the model's own meshes with other points in them, and a crooked panel is the same panel. The sludge is one small mesh under the cap and one in
## the neck, and only while the cap is off. Where it sits, the meshes of the car say themselves: there is no list with places for every car.

const NEAR := 7.0                  ## meters. From farther away nobody sees any of it
const LOW := 0.095                 ## how full the tank is with lowCoolant, as a share of its height
const PICTURE := "res://assets/engines/%s%s.png"
const TANK := "part_coolant_tank"
const PLASTIC := Color(0.76, 0.76, 0.70, 0.30) ## of the tank: thin enough to see the liquid stand in it
const COOLANT := Color(0.0, 0.42, 0.11)
const CAP := "oil_cap"

## The filler hole: radius of the plug under the cap, how far it reaches down, radius of the neck, how deep its wall goes. Millimeters.
const NECKS := {"v8": [18.8, 8.0, 19.0, 17.0], "": [16.6, 10.0, 17.5, 17.0]}

## Where it leaks, in the engine's own axes (+X the belt end, Y up): middle of the joint, way out of the metal, width, height, picture.
## A run hangs from its joint; a pool lies round its point and looks down.
const LEAKS := {
	"i4": {
		"rockerGasket": [[Vector3(-0.03, 0.318, -0.050), Vector3(0, 0.6, -1), 0.30, 0.25, "oil_run", 0.16], [Vector3(0.0, 0.318, 0.050), Vector3(0, 0.6, 1), 0.28, 0.25, "oil_run", 0.16]],
		"rearMain": [[Vector3(-0.185, -0.11, 0.0), Vector3.DOWN, 0.26, 0.22, "oil_pool", 0.14], [Vector3(-0.20, 0.02, -0.11), Vector3(0, 0.35, -1), 0.16, 0.17, "oil_run", 0.12]],
	},
	"i6": {
		"rockerGasket": [[Vector3(0.06, 0.373, -0.050), Vector3(0, 0.6, -1), 0.40, 0.27, "oil_run", 0.16], [Vector3(0.05, 0.373, 0.050), Vector3(0, 0.6, 1), 0.38, 0.27, "oil_run", 0.16]],
		"rearMain": [[Vector3(-0.30, -0.13, 0.0), Vector3.DOWN, 0.28, 0.24, "oil_pool", 0.20], [Vector3(-0.31, 0.02, -0.14), Vector3(0, 0.35, -1), 0.17, 0.19, "oil_run", 0.14]],
	},
	"v8": {
		"rockerGasket": [[Vector3(0.226, 0.262, 0.215), Vector3(1, 0.25, 0), 0.17, 0.22, "oil_run", 0.08], [Vector3(-0.227, 0.262, -0.215), Vector3(-1, 0.25, 0), 0.17, 0.22, "oil_run", 0.08],
			 [Vector3(0.0, 0.192, 0.278), Vector3(0, 0.6, 1), 0.36, 0.25, "oil_run", 0.16], [Vector3(0.02, 0.192, -0.278), Vector3(0, 0.6, -1), 0.36, 0.25, "oil_run", 0.16]],
		"rearMain": [[Vector3(-0.26, -0.13, 0.0), Vector3.DOWN, 0.28, 0.24, "oil_pool", 0.20], [Vector3(-0.27, 0.02, -0.14), Vector3(0, 0.35, -1), 0.17, 0.19, "oil_run", 0.14]],
	},
	"i2": {
		"rockerGasket": [[Vector3(0.01, 0.318, -0.050), Vector3(0, 0.6, -1), 0.20, 0.25, "oil_run", 0.16], [Vector3(0.085, 0.318, 0.050), Vector3(0, 0.6, 1), 0.24, 0.30, "oil_run", 0.18]],
		"rearMain": [[Vector3(-0.105, -0.11, 0.0), Vector3.DOWN, 0.24, 0.22, "oil_pool", 0.14], [Vector3(-0.12, 0.02, -0.11), Vector3(0, 0.35, -1), 0.16, 0.17, "oil_run", 0.12]],
	},
}

var shown := {}                    ## what can be seen now: sign or fault that leaks -> true. For tests and for whoever wants to know
var car: Car
var _oil := {}                     ## fault: its Decals
var _prints := {}                  ## sign, or fault with its place: its Decals
var _tires := {}                   ## wheel: [its tire, the mesh it came with]
var _crooked := {}                 ## the panel that hangs crooked: {"node", "home"}
var _door := INF                   ## where the opening of the driver's door ends, once seats are torn
var _full: Mesh                    ## the tank as it came, filled
var _in_cap: MeshInstance3D
var _in_neck: MeshInstance3D
var _look := ""                    ## what lies in the neck now: "", "oil", "mayo"

func _init(of: Car) -> void:
	car = of

func follow() -> void:
	var signs := car.signs()
	_coolant("lowCoolant" in signs)
	_print_on("tornSeats", "tornSeats" in signs, _tears)
	_print_on("wornPedals", "wornPedals" in signs, _pads)
	_print_on("scoredDisc", "scoredDisc" in signs, _rotors)
	_print_on("rottenRail", "rottenRail" in signs, _rot)
	_print_on("plated", car.extra.has("plated"), _plates)
	for fault: String in ["heaterCore", "screenSeal"]:
		_print_on(fault, _shows(fault, "dampCarpet"), _wet.bind(fault))
	_tell("dampCarpet", _prints.has("heaterCore") or _prints.has("screenSeal"))
	_tread(signs)
	_panel("panelGap" in signs)
	if car.engine == null:
		return
	if not car.engine.part_moved.is_connected(_moved):
		car.engine.part_moved.connect(_moved)
	_leaks()
	_neck("mayoCap" in signs)

func _moved(part: String, _to: String) -> void:
	if part == CAP or part.begins_with("valve_cover"):
		_neck("mayoCap" in car.signs())

## Does this fault, and not another one, make the car show this sign?
func _shows(fault: String, sign_: String) -> bool:
	return sign_ in car.car.get("signs", {}).get(fault, []) and sign_ in car.signs()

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
				d.free()
			_oil.erase(fault)
		_tell(fault, on)
	_tell("oilyBlock", not _oil.is_empty())

func _patch(p: Array) -> Decal:
	var out: Vector3 = p[1].normalized()
	var hangs: bool = p[4] == "oil_run"
	var down := (Vector3.DOWN - out * out.dot(Vector3.DOWN)).normalized() if hangs else Vector3.BACK # the picture's own "down", along the metal
	var d := _decal(p[4], Transform3D(Basis(out.cross(down), out, down), p[0] + (down * float(p[3]) * 0.5 if hangs else Vector3.ZERO)), Vector3(p[2], p[5], p[3]))
	d.cull_mask = Car.SMALL        # the engine and what is bolted to it; not the floor, not the body
	d.normal_fade = 0.18           # less on faces that look away from the leak. More than this, and bare metal shines through the oil
	car.engine_model.add_child(d)
	return d

## `at`: the picture's right, the way out of the surface, and the picture's down.
func _decal(picture: String, at: Transform3D, size: Vector3) -> Decal:
	var d := Decal.new()
	d.name = picture
	d.texture_albedo = load(PICTURE % [picture, ""])
	d.texture_orm = load(PICTURE % [picture, "_orm"])
	d.texture_normal = load(PICTURE % [picture, "_normal"])
	d.transform = at
	d.size = size
	d.cull_mask = 1 | Car.SMALL
	d.upper_fade = 0.05
	d.lower_fade = 0.05
	d.distance_fade_enabled = true
	d.distance_fade_begin = NEAR
	d.distance_fade_length = 2.0
	return d

# ---------- seats, pedals, carpet, rotors, rail ----------

func _print_on(what: String, on: bool, make: Callable) -> void:
	if on == _prints.has(what):
		return
	if on:
		_prints[what] = make.call()
	else:
		for d: Variant in _prints[what]:
			if is_instance_valid(d):       # it goes with the part, and a part may be sold
				d.free()
		_prints.erase(what)
	if not what in ["heaterCore", "screenSeal"]:
		_tell(what, on)

func _dice(salt: int) -> RandomNumberGenerator:
	var r := RandomNumberGenerator.new()
	r.seed = int(car.car.get("seed", 1)) * 7919 + salt
	return r

## The triangles of a mesh that wear one of these materials: three points each, in the mesh's own space.
static func _faces(mesh: Mesh, stuff: Array) -> PackedVector3Array:
	var out := PackedVector3Array()
	for k in mesh.get_surface_count():
		var m := mesh.surface_get_material(k)
		if m == null or not m.resource_name in stuff:
			continue
		var a := mesh.surface_get_arrays(k)
		var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
		for i: int in a[Mesh.ARRAY_INDEX]:
			out.append(v[i])
	return out

static func _normal(f: PackedVector3Array, i: int) -> Vector3:
	return (f[i + 2] - f[i]).cross(f[i + 1] - f[i])     # as long as twice the area; Godot's front is the clockwise side

## Where cloth meets vinyl on a seat, a place every centimeter and a half: [point, along the seam, way out]. The edge of the cloth is the seam.
static func _seams(seat: Mesh) -> Array:
	var f := _faces(seat, ["fabric_seat"])
	var edges := {}
	for i in range(0, f.size(), 3):
		for k in 3:
			var a := f[i + k]
			var b := f[i + (k + 1) % 3]
			var ka := Vector3i((a * 5000.0).round())
			var kb := Vector3i((b * 5000.0).round())
			var key := [ka, kb] if ka < kb else [kb, ka]
			edges[key] = null if edges.has(key) else [a, b, _normal(f, i).normalized()]
	var out: Array = []
	for e: Variant in edges.values():
		if e == null:
			continue
		var l: float = e[0].distance_to(e[1])
		for k in maxi(1, int(l / 0.015)):
			out.append([e[0].lerp(e[1], (k + 0.5) / maxi(1, int(l / 0.015))), (e[1] - e[0]) / maxf(l, 1e-6), e[2]])
	return out

## Is this place on a seat, facing this way, well in the picture when you look in at the open driver's door? play/look_over.gd stands there.
func _from_the_door(seat: Transform3D, at: Vector3, out: Vector3, steep: float) -> bool:
	var eye := Vector3(-car.size.x * 0.5 - 0.55, 1.2, car.spots.eye.z - 0.15)
	var look := Basis.looking_at(Vector3(-0.1, 0.65, car.spots.eye.z - 0.4) - eye)
	var p := seat * at - eye
	var q := look.inverse() * p
	if eye.z + p.z * (0.55 + 0.08) / maxf(p.x, 0.1) > _door - 0.06: # past the rear edge of the door you look at the pillar
		return false
	return q.z < 0.0 and absf(q.x) < 0.56 * -q.z and absf(q.y) < 0.36 * -q.z and (seat.basis * out).dot(-p.normalized()) > steep

## Where the opening of the driver's door ends toward the rear.
func _door_end() -> float:
	var h: Hinge = car.hinges.get("door_l")
	var n := car.find("hinge_door_l")
	if h == null or n == null:
		return INF
	var end := -INF
	for m in Hinge.meshes_of(n):
		end = maxf(end, ((h._home * Hinge._seen_from(m, n)) * m.get_aabb()).end.z)
	return end if end > -INF else INF

## Nothing of the two seats is in the way of it from there. The cloth of a cushion goes on under the backrest.
func _in_sight(seat: Transform3D, at: Vector3, along: Vector3, out: Vector3) -> bool:
	var eye := Vector3(-car.size.x * 0.5 - 0.55, 1.2, car.spots.eye.z - 0.15)
	for id: String in ["part_seat_l", "part_seat_r"]:
		var n := car.find(id) as MeshInstance3D
		if n == null:
			continue
		var back := car._to_model(n).affine_inverse()
		var solid := n.mesh.generate_triangle_mesh()
		for way: float in [-0.045, 0.0, 0.045]:
			if not solid.intersect_segment(back * eye, back * (seat * (at + along * way + out * 0.012))).is_empty():
				return false
	return true

## One of these places, by chance, that you really see: [point, along, way out].
func _pick(seat: Transform3D, good: Array, r: RandomNumberGenerator) -> Array:
	while not good.is_empty():
		var i := r.randi() % good.size()
		if _in_sight(seat, good[i][0], good[i][1], good[i][2]):
			return good[i]
		good.remove_at(i)
	return []

func _tears() -> Array:
	var r := _dice(11)
	var out: Array = []
	_door = _door_end()
	var mine := car.find("part_seat_l") as MeshInstance3D
	var other := car.find("part_seat_r") as MeshInstance3D
	var first := _tear(mine, r)
	out.append(first)
	var second := _tear(other, r) if r.randf() < 0.5 else null
	if second == null:
		second = _split(mine, r)
	if second == null:                         # little skin beside the cloth: the other seat, or another seam of this one
		second = _tear(other, r)
	if second == null and first:
		second = _tear(mine, r, first.position)
	out.append(second)
	return out.filter(func(d: Decal) -> bool: return d != null)

func _tear(seat: MeshInstance3D, r: RandomNumberGenerator, not_at := Vector3.INF) -> Decal:
	if seat == null:
		return null
	var to := car._to_model(seat)
	var all := _seams(seat.mesh)
	var good := all.filter(func(s: Array) -> bool:
		if not _from_the_door(to, s[0], s[2], 0.45) or not_at.distance_to(s[0]) < 0.17:
			return false
		for way: float in [-0.055, 0.055]: # it has to run straight for the length of the tear
			var q: Vector3 = s[0] + s[1] * way
			if not all.any(func(o: Array) -> bool: return o[0].distance_to(q) < 0.013 and absf(o[1].dot(s[1])) > 0.9 and o[2].dot(s[2]) > 0.75):
				return false
		return true)
	var s := _pick(to, good, r)
	return _on_seat(seat, "sign_tear", s[0], s[1], s[2], r) if s else null

## The skin beside the seam, where you slide in and out.
func _split(seat: MeshInstance3D, r: RandomNumberGenerator) -> Decal:
	var f := _faces(seat.mesh, ["vinyl"])
	var to := car._to_model(seat)
	var box := seat.get_aabb()
	var good: Array = []
	for i in range(0, f.size(), 3):
		var n := _normal(f, i)
		var p := (f[i] + f[i + 1] + f[i + 2]) / 3.0
		var out := n.normalized()
		if n.length() > 0.0008 and p.x < box.position.x + box.size.x * 0.24 and _from_the_door(to, p, out, 0.5) and p.y > box.position.y + box.size.y * 0.16:
			good.append([p, Vector3.BACK if absf(out.z) < 0.6 else Vector3.UP, out])
	var s := _pick(to, good, r)
	return _on_seat(seat, "sign_split", s[0], s[1], s[2], r) if s else null

func _on_seat(seat: Node3D, picture: String, at: Vector3, along: Vector3, out: Vector3, r: RandomNumberGenerator) -> Decal:
	var x := (along - out * along.dot(out)).normalized()
	if x.cross(out).y > 0.0:           # the lip that throws the shadow is the upper one
		x = -x
	var size := r.randf_range(1.15, 1.45)
	var d := _decal(picture, Transform3D(Basis(x, out, x.cross(out)), at), Vector3(0.16 * size, 0.07, 0.08 * size))
	d.normal_fade = 0.12
	seat.add_child(d)
	return d

func _pads() -> Array:
	var out: Array = []
	for id: String in ["pedal_brake", "pedal_clutch"]:
		var p := car.find(id) as MeshInstance3D
		if p == null:
			continue
		var f := _faces(p.mesh, ["rubber_pedal"])
		var n := Vector3.ZERO
		for i in range(0, f.size(), 3):    # its face looks at the sole of your shoe
			var a := _normal(f, i)
			if a.normalized().dot(Vector3(0, 0.5, 0.85)) > 0.6:
				n += a
		if n == Vector3.ZERO:
			continue
		n = n.normalized()
		var x := (Vector3.RIGHT - n * n.x).normalized()
		var b := Basis(x, n, x.cross(n))
		var box := AABB(b.inverse() * f[0], Vector3.ZERO)
		for v in f:
			box = box.expand(b.inverse() * v)
		var top := box.end.y
		var c := box.get_center()
		var d := _decal("sign_pedal", Transform3D(b, b * Vector3(c.x, top - 0.004, c.z)), Vector3(box.size.x, 0.022, box.size.z))
		d.normal_fade = 0.3
		p.add_child(d)
		out.append(d)
	return out

func _wet(fault: String) -> Array:
	var floor_ := car.find("carpet") as MeshInstance3D
	var brake := car.find("pedal_brake")
	if floor_ == null:
		return []
	var to := car._to_model(floor_)
	var r := _dice(23)
	var side := 1.0 if fault == "heaterCore" or r.randf() < 0.5 else -1.0      # the heater sits on the passenger's side
	var wide := absf(car.spots.eye.x)
	var x := side * (wide - 0.02 if fault == "heaterCore" else wide + 0.10)
	var z: float = (car.here(brake).z if brake else car.spots.dash.z - 0.3) + (0.17 if fault == "heaterCore" else 0.20)
	var best := -1.0
	var stuff := ""
	for k: String in ["carpet", "rubber_mat"]:
		var f := _faces(floor_.mesh, [k])
		for i in range(0, f.size(), 3):    # straight down onto it
			var hit: Variant = Geometry3D.ray_intersects_triangle(to.affine_inverse() * Vector3(x, car.spots.eye.y, z), Vector3.DOWN, f[i], f[i + 1], f[i + 2])
			if hit != null and (to * (hit as Vector3)).y > best:
				best = (to * (hit as Vector3)).y
				stuff = k
	if best < 0.0:
		return []
	var out := Vector3(-0.18 * side if fault == "screenSeal" else 0.0, 0.86, 0.5).normalized()    # floor and toe board both
	var right := (Vector3.RIGHT - out * out.x).normalized()
	var d := _decal("sign_damp", Transform3D(Basis(right, out, right.cross(out)).rotated(out, r.randf_range(-0.5, 0.5)), Vector3(x, best + 0.02, z)), Vector3(0.48, 0.24, 0.48))
	d.normal_fade = 0.25
	if stuff == "rubber_mat":              # no pile: the ribs of the mat stay what they are
		d.texture_normal = null
	car.model.add_child(d)
	return [d]

func _rotors() -> Array:
	var out: Array = []
	for id: String in ["fl", "fr"]:
		var disc := car.find("part_disc_" + id) as MeshInstance3D
		if disc == null:
			continue
		var f := _faces(disc.mesh, ["steel_disc"])
		if f.is_empty():
			continue
		var rim := 0.0
		for v in f:
			rim = maxf(rim, Vector2(v.y, v.z).length())
		var way := Vector3(-1.0 if id == "fl" else 1.0, 0, 0)
		var d := _decal("sign_rotor", Transform3D(Basis(Vector3.UP.cross(way), way, Vector3.UP), Vector3(f[0].x - way.x * 0.0055, 0, 0)), Vector3(rim * 2.0, 0.017, rim * 2.0))
		d.normal_fade = 0.0                # both sides, for when you hold it
		disc.add_child(d)
		out.append(d)
	return out

## Two places on the left rail: its lower outer edge behind the middle, where you see it from beside the car, and its underside farther forward,
## where you see it from below with the car up. Rust like this never comes alone.
func _rot() -> Array:
	var rail := car.find("part_rail_l") as MeshInstance3D
	if rail == null:
		return []
	var to := car._to_model(rail)
	var out: Array = []
	for row: Array in rot_places():
		var z: float = row[0]
		var way: Vector3 = row[1]
		var low := _under_edge(rail.mesh, to, z)
		var at := Vector3(low[0] + 0.012, low[2] + 0.012, z) if way.x < 0.0 else Vector3((low[0] + low[1]) * 0.5, low[2], z)
		var d := _decal("sign_rot", to.affine_inverse() * Transform3D(Basis(Vector3.BACK.cross(way).cross(way) * -1.0, way, Vector3.BACK.cross(way)), at), Vector3(0.22, 0.10 if way.x < 0.0 else 0.05, 0.11))
		d.normal_fade = 0.0
		rail.add_child(d)
		out.append(d)
	return out

## [[z, which way it looks]], in the order of `_rot`. Whoever welds a plate on asks here too.
func rot_places() -> Array:
	var rail := car.find("part_rail_l") as MeshInstance3D
	if rail == null:
		return []
	var r := _dice(31)
	var to := car._to_model(rail)
	var box := to * rail.get_aabb()
	var out := [[r.randf_range(0.28, 0.46), Vector3(-0.74, -0.67, 0).normalized()], [maxf(r.randf_range(-0.62, -0.46), box.position.z + 0.12), Vector3.DOWN]]
	return out.filter(func(row: Array) -> bool: return _under_edge(rail.mesh, to, row[0]).size() == 3)

## Plates over those places, once somebody has welded them on. How well it was done shows in the bead.
func _plates() -> Array:
	var out := []
	for row: Array in rot_places():
		out.append(RailPatch.finished(car, row[0], row[1], float(car.extra.get("plated", 1.0)), _dice(37)).root)
	return out

## The rail cut across at `z`: its left side, its right side, its lowest point. Empty where there is no rail.
static func _under_edge(rail: Mesh, to: Transform3D, z: float) -> PackedFloat32Array:
	var f := _faces(rail, ["paint_under", "steel_black"])
	var out := PackedFloat32Array()
	for i in range(0, f.size(), 3):
		var q := [to * f[i], to * f[i + 1], to * f[i + 2]]
		if minf(q[0].z, minf(q[1].z, q[2].z)) < z and maxf(q[0].z, maxf(q[1].z, q[2].z)) > z:
			for p: Vector3 in q:
				if out.is_empty():
					out = PackedFloat32Array([p.x, p.x, p.y])
				out[0] = minf(out[0], p.x)
				out[1] = maxf(out[1], p.x)
				out[2] = minf(out[2], p.y)
	return out

# ---------- tires ----------

## fault: the axle it wears
const AXLE := {"alignment": "f", "bentFrame": "f", "shocks": "r"}

func _tread(signs: Array) -> void:
	var look := {}                     ## wheel: "bald", or the side of the tire that is gone: -1.0, 1.0 along the axle
	if "unevenTire" in signs:
		for fault: String in AXLE:
			if _shows(fault, "unevenTire"):
				for side: String in ["l", "r"]: # both lost their outer edge, or the car would not have gone straight for so long
					look[AXLE[fault] + side] = 1.0
	if "baldTires" in signs:
		for id: String in Car.IDS:
			look[id] = "bald"
	for id: String in Car.IDS:
		if not _tires.has(id):
			if not look.has(id):
				continue
			var t := car.find("tire_" + id) as MeshInstance3D
			if t == null:
				continue
			_tires[id] = [t, t.mesh]
		var had: Array = _tires[id]
		if not is_instance_valid(had[0]):
			continue
		(had[0] as MeshInstance3D).mesh = _worn(had[1], look[id]) if look.has(id) else had[1]
	_tell("unevenTire", look.values().any(func(x: Variant) -> bool: return x is float))
	_tell("baldTires", look.values().any(func(x: Variant) -> bool: return x is String))

static var _worn_ones := {}        ## [mesh, how]: the same, worn. Tires of a kind share it

## The same tire with less tread. Bald: the grooves are nearly gone, the tire is as big as before. Otherwise one edge is down to the bottom of the
## grooves, up to the groove nearest to a third of its width, and there the good part begins with a sharp step.
static func _worn(tire: Mesh, how: Variant) -> Mesh:
	var key := "%d/%s" % [tire.get_instance_id(), how]
	var old: Variant = _worn_ones.get(key)
	if old is WeakRef and (old as WeakRef).get_ref():
		return (old as WeakRef).get_ref()
	var m := ArrayMesh.new()
	for k in tire.get_surface_count():
		var a := tire.surface_get_arrays(k)
		var look := tire.surface_get_material(k)
		if look and look.resource_name == "tire_tread":
			var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
			var n: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
			var full := 0.0
			var half := 0.0
			for p in v:
				full = maxf(full, Vector2(p.y, p.z).length())
			var ground := full             # the bottom of the grooves
			for p in v:
				var r := Vector2(p.y, p.z).length()
				if r > full - 0.002:
					half = maxf(half, absf(p.x))
				if absf(p.x) < 0.036:
					ground = minf(ground, r)
			var from := 0.012 if absf(half - 0.012 - half / 1.5) < absf(half - 0.033 - half / 1.5) else 0.033 # it has a groove there
			for i in v.size():
				var r := Vector2(v[i].y, v[i].z).length()
				var to := r
				if how is String:
					if r > ground - 0.0015 and r < full - 0.0008:
						to = full - 0.0008
				elif v[i].x * float(how) > from:
					to = minf(r, ground + 0.0004)
				if to != r:                # the walls of the cuts lie flat now, so they face outward like the rest
					v[i] = Vector3(v[i].x, v[i].y * to / r, v[i].z * to / r)
					n[i] = Vector3(0, v[i].y, v[i].z) / to
			a[Mesh.ARRAY_VERTEX] = v
			a[Mesh.ARRAY_NORMAL] = n
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
		m.surface_set_material(k, look)
	_worn_ones[key] = weakref(m)
	if tire.has_meta(&"shape_exact"):
		m.set_meta(&"shape_exact", tire.get_meta(&"shape_exact")) # for the hand it is still the same tire (Shapes.made)
	return m

# ---------- a panel that hangs crooked ----------

func _panel(on: bool) -> void:
	if on == not _crooked.is_empty():
		return
	if on:
		var r := _dice(47)
		var hood := r.randf() < 0.5
		var n := car.find("hinge_hood" if hood else "fender_r")
		if n == null:
			hood = not hood
			n = car.find("hinge_hood" if hood else "fender_r")
		if n == null:
			return
		var h: Hinge = car.hinges.get("hood") if hood else null
		var home: Transform3D = h._home if h else n.transform
		var box := AABB()
		for m in Hinge.meshes_of(n):
			var b := (home * Hinge._seen_from(m, n)) * m.get_aabb()
			box = b if box.size == Vector3.ZERO else box.merge(b)
		_crooked = {"node": n, "home": home, "hinge": h, "box": box}
		_hang(_off(box, hood, r))
	else:
		_hang(Transform3D.IDENTITY)
		_crooked.clear()
	_tell("panelGap", on)

## How it hangs. The hood sits up in front, as after a bump, and is turned a little, so the gap you see from the passenger's side is narrow at the
## windshield and wide at the lamps. The fender stands off at its upper rear corner, so its gap to the hood opens toward the windshield.
## 3 to 6 mm and 0.3 to 0.6 degrees. The gaps are 4 to 6 mm: turned as far as that allows, lifted and pushed out as far as it still looks like a car.
static func _off(box: AABB, hood: bool, r: RandomNumberGenerator) -> Transform3D:
	var turn: Basis
	var about: Vector3
	var push := Vector3.ZERO
	if hood:
		var half := box.size * 0.5
		var flat := clampf(minf(0.0038 / half.z, 0.0046 / half.x), deg_to_rad(0.29), deg_to_rad(0.35)) * r.randf_range(0.92, 1.0)
		turn = Basis(Vector3.UP, -flat)
		about = box.get_center()
		push.z = maxf(0.0, flat * half.x - 0.0038)      # a wide one would touch its lamps with one corner
		var up := minf(r.randf_range(0.0048, 0.0056) / box.size.z, 0.0085)
		var hinge := Vector3(0, box.position.y, box.end.z)
		var lift := Basis(Vector3.RIGHT, up)
		return Transform3D(lift, hinge - lift * hinge) * Transform3D(turn, about - turn * about + push)
	var roll := deg_to_rad(r.randf_range(0.29, 0.31))
	turn = Basis(Vector3.BACK, -roll) * Basis(Vector3.UP, minf(clampf(0.0058 - roll * box.size.y, 0.0, 0.0030) / box.size.z, 0.0032))
	about = Vector3(box.get_center().x, box.position.y, box.position.z)
	return Transform3D(turn, about - turn * about)

func _hang(off: Transform3D) -> void:
	if not is_instance_valid(_crooked.node):
		return
	if _crooked.hinge:
		_crooked.hinge._home = off * (_crooked.home as Transform3D)
		_crooked.hinge._place()
	else:
		(_crooked.node as Node3D).transform = off * (_crooked.home as Transform3D)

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
			m.free()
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
				var c := Color("b5a283").lerp(Color("8f7855"), clampf(0.40 - n2 * 1.3, 0.0, 1.0)).lerp(Color("4c3926"), clampf(0.62 - thick * 1.1, 0.0, 0.85))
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
