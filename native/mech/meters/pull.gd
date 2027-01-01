class_name Pull
extends "res://mech/meters/ramps.gd"
## A bent frame. A clamp on the rail, a chain to a tower on the floor, and a hand pump that takes it back the way it came. Steel is a spring: let
## go, and it returns to where it was, unless you strike the crease while the chain is tight. Every blow takes a share of the tension out and leaves
## that much of the pull in the metal. So: past zero, hammer until the chain has little left to hold, let go, read. Too far is wrong as well, and
## without the chain a blow brings it back a little.

const SPAN := 12.0
const GOOD := 1.5         ## millimeters, as on the gauge
const MOST := 14.0        ## more the chain does not take, millimeters of pull
const TONS := 0.7         ## for each millimeter
const PUMP := 4.6         ## millimeters a second
const LET := 14.0
const BLOW := 0.30        ## the share of the pull that one blow leaves in the metal
const PAUSE := 0.42       ## seconds from one blow to the next
const PLAIN := 1 << 14    ## the crease is projected, and must not land on the clamp
const LINK := 0.0238

enum Stage { READ, CLAMP, WORK }

var stage := Stage.READ
var bent := false
var perm := 0.0           ## how far out it stays when nothing pulls
var pull := 0.0           ## how far the chain holds it from there
var pulls := 0            ## how often you let go
var blows := 0
var _tight := 0.0
var _look := {}
var _at := {}             ## crease, nut, hook (car's space); lever, valve, pulley (world); head: how high the ram stands
var _dial: HandDial
var _grip: Grip
var _clamp: Node3D
var _nut: Node3D
var _tower: Node3D
var _head: Node3D
var _lever: Node3D
var _valve: Node3D
var _hammer: Node3D
var _links: MultiMesh
var _marks: Array[Decal] = []
var _phase := 0.0
var _blow := 0.0          ## seconds since the hammer started
var _hit := true
var _jolt := 0.0
var _told := {}
var _quiet := 0.0
var _stand_on := -1.0         ## the side of the tower you stand on
var clear_way := true     ## nothing of the car is in the way of the chain. For the tests

static func refusal(c: Car) -> String:
	c.add_engine()
	if c.asm and c.asm.state.get("raised", "") != "":
		return "It has to stand on its wheels for that. Let it down first."
	if c.asm and Lifting.missing(c):
		return "It is missing a wheel."
	return "" if c.find("part_rail_r") is MeshInstance3D else "You cannot get at its rails."

func begin() -> void:
	places = ["crease", "tower"]
	bent = r.has("bentFrame")
	perm = r.bend()
	_grip = Grip.new(m)
	add(_grip.tool)
	_grip.tool.hold("ratchet", 17.0)
	_dial = HandDial.new(self, "frame", SPAN)
	_light.light_cull_mask = 0xFFFFF & ~HandDial.OWN
	await super()

# ---------- where it all goes ----------

func _find(_place_: String) -> void:
	points = {"crease": [], "tower": []}
	var rail := car.find("part_rail_r") as MeshInstance3D
	var to := car._to_model(rail)
	var box := to * rail.get_aabb()
	var z := clampf(-1.42 * float(car.spots.wheel_fl.z) / -1.18, box.position.z + 0.14, box.end.z - 0.2)
	var a := _cut_at(rail, to, z)
	var b := _cut_at(rail, to, z - 0.085)
	_at.crease = Vector3((a[0] + a[1]) * 0.5, a[2], z)
	_at.hook = Vector3((b[0] + b[1]) * 0.5, b[2] - 0.030, z - 0.085 - 0.045)
	_at.nut = Vector3((b[0] + b[1]) * 0.5, b[2] - 0.020, z - 0.085)
	var metal := Grip.around(car, car.global_transform * AABB(Vector3(-0.2, -0.6, -Lifting.size_of(car).z * 0.5 - 0.2), Vector3(1.2, 1.4, Lifting.size_of(car).z * 0.5 + 0.8)), _ramps)
	_make_marks()
	_make_clamp(b)
	_make_tower(metal)
	_make_hammer()
	_look.crease = _eye_below(metal)
	_dial.node.visible = true
	stage = Stage.READ
	_pause = 0.0

static func _cut_at(rail: MeshInstance3D, to: Transform3D, z: float) -> PackedFloat32Array:
	for dz: float in [0.0, 0.02, 0.05, -0.03, 0.09]:
		var c := VisibleSigns._under_edge(rail.mesh, to, z + dz)
		if c.size() == 3:
			return c
	var b := to * rail.get_aabb()
	return PackedFloat32Array([b.position.x, b.end.x, b.position.y])

func _crease() -> Vector3:
	return car.to_global(_at.crease)

func _eye_below(metal: Array) -> Transform3D:
	var c: Vector3 = (_at.crease as Vector3) + Vector3(0, 0, -0.03)
	var eyes: Array[Vector3] = []
	for far: float in [0.42, 0.52, 0.62]:
		for x: float in [-1.0, -0.65, -0.35]:
			for z: float in [0.9, 0.5, 0.15, -0.3]:
				var e := c + Vector3(x, -1.0, z).normalized() * far
				if e.y > 0.16 - HIGH:
					eyes.append(car.to_global(e))
	if eyes.is_empty():
		eyes.append(car.to_global(Vector3(0, 0.17 - HIGH, c.z + 0.3)))
	var see := []
	for p: Array in [[_at.crease, 1.5], [_at.nut, 1.5], [_at.crease + Vector3(0, 0, 0.05), 1.0], [_at.hook, 1.0]]:
		see.append([car.to_global((p[0] as Vector3) + Vector3(0, -0.02, 0)), p[1]])
	var eye := Grip.best_eye(metal, eyes, see, func(e: Vector3) -> float: return absf(e.distance_to(car.to_global(c)) - 0.52) * 1.5)
	return Transform3D(Basis.looking_at(car.to_global(c) - eye, Vector3.UP), eye)

# ---------- what stands there ----------

func _make_marks() -> void:
	for k in 2 if bent else 0:
		var t := MechMarks.textures("crack", int(r.roll("mark:rail") * 4.0) + k)
		var d := Decal.new()
		d.texture_albedo = t.albedo
		d.texture_orm = t.orm
		d.size = Vector3(0.15, 0.12, 0.15)
		d.cull_mask = 0xFFFFF & ~PLAIN & ~HandDial.OWN
		d.upper_fade = 0.2
		d.lower_fade = 0.2
		add(d, car)
		var y := Vector3(-0.55 if k == 0 else 0.1, -0.8, 0.1).normalized()
		var x := y.cross(Vector3.FORWARD).normalized()
		d.transform = Transform3D(Basis(x, y, x.cross(y)), (_at.crease as Vector3) + Vector3(0, 0, 0.018 * k))
		_marks.append(d)

## Two jaws round the rail, a plate under it and one big nut.
func _make_clamp(b: PackedFloat32Array) -> void:
	_clamp = add(Node3D.new(), car) as Node3D
	_clamp.position = Vector3((b[0] + b[1]) * 0.5, b[2], _at.nut.z)
	var w: float = b[1] - b[0]
	var s := MechShapes.new()
	s.to(Vector3(0, -0.014, 0)).block(Vector3(w + 0.034, 0.012, 0.070), 0.0015, 0.006)
	for side: float in [-1.0, 1.0]:
		s.to(Vector3(side * (w * 0.5 + 0.010), -0.014, 0)).block(Vector3(0.012, 0.050, 0.070), 0.0015, 0.004)
	s.to(Vector3(0, -0.026, -0.046)).block(Vector3(0.024, 0.024, 0.040), 0.002, 0.004)
	shape(_clamp, s, mat("b3541e", 0.3, 0.45))
	_nut = Node3D.new()
	_clamp.add_child(_nut)
	_nut.position.y = -0.014
	var h := MechShapes.new()
	h.lathe([Vector2(0.016, -0.0025), Vector2(0.016, 0.0)], 24)
	h.lathe([Vector2(0.0098, -0.0125), Vector2(0.0098, -0.0025)], 6, true)
	shape(_nut, h, mat("c9c4b4", 1.0, 0.3))
	_plain(_clamp)
	_clamp.visible = false

func _plain(n: Node) -> void:
	for i: GeometryInstance3D in n.find_children("*", "GeometryInstance3D", true, false):
		i.layers = PLAIN

func _make_tower(metal: Array) -> void:
	var nose := -Lifting.size_of(car).z * 0.5
	var x: float = _at.hook.x
	var foot := Vector3(x, 0, nose - 0.80)
	var tall := 0.24
	clear_way = false
	for h: float in [0.24, 0.16, 0.34]:
		var end_ := _home * (foot + Vector3(0, h, 0.06))
		if Grip.hit(metal, car.to_global((_at.hook as Vector3) + Vector3(0, -0.012, -0.02)), end_).is_empty():
			tall = h
			clear_way = true
			break
	# Where you stand: on the side with more room.
	var most := -1.0
	var eye := Vector3.ZERO
	for s: float in [-1.0, 1.0]:
		for p: Vector3 in [Vector3(1.30, 1.05, -0.95), Vector3(1.45, 0.98, -0.55), Vector3(1.00, 1.12, -1.30)]:
			var e := _home * (foot + Vector3(p.x * s, p.y, p.z))
			var free := _free(e, [_home * (foot + Vector3(0, 0.5, 0)), _home * Vector3(x, 0.6, nose), _home * (foot + Vector3(s * 0.45, 0.1, -0.1))])
			if free > most + 0.01:
				most = free
				eye = e
				_stand_on = s
	var at := _home * (foot + Vector3(_stand_on * 0.12, 0.24, 0.46))
	_look.tower = Transform3D(Basis.looking_at(at - eye, Vector3.UP), eye)
	_tower = add(Node3D.new()) as Node3D
	_tower.global_transform = _home * Transform3D(Basis.IDENTITY, foot)
	var blue := mat("2f4f6b", 0.2, 0.5)
	var dark := mat("23272a", 0.5, 0.5)
	var post := MechShapes.new()
	post.to(Vector3(0, 0, -0.05)).block(Vector3(0.34, 0.014, 0.40), 0.002, 0.02)
	post.to(Vector3(0, 0.014, -0.02)).block(Vector3(0.085, 1.02, 0.085), 0.003, 0.012)
	post.to(Vector3(0, 0.014, -0.235), Vector3(18, 0, 0)).block(Vector3(0.05, 0.66, 0.05), 0.002, 0.008) # leans against the pull
	for side: float in [-1.0, 1.0]:
		post.to(Vector3(side * 0.024, tall - 0.045, 0.055)).block(Vector3(0.008, 0.09, 0.085), 0.001, 0.02)
	shape(_tower, post, blue)
	var bits := MechShapes.new()
	bits.to(Vector3(0, tall, 0.062), Vector3(0, 0, 90)).lathe([Vector2(0.030, -0.017), Vector2(0.034, -0.015), Vector2(0.024, -0.004), Vector2(0.024, 0.004), Vector2(0.034, 0.015), Vector2(0.030, 0.017)], 26)
	for q: Vector2 in [Vector2(-0.13, 0.10), Vector2(0.13, 0.10), Vector2(-0.13, -0.20), Vector2(0.13, -0.20)]: # bolted to the floor
		bits.to(Vector3(q.x, 0.014, q.y)).lathe([Vector2(0.014, 0), Vector2(0.014, 0.012), Vector2(0, 0.012)], 6, true)
	bits.to(Vector3(0, tall + 0.10, 0.052)).lathe([Vector2(0.0, 0.0), Vector2(0.030, 0.0), Vector2(0.030, 0.24), Vector2(0.024, 0.25), Vector2(0, 0.25)], 26)
	shape(_tower, bits, dark)
	_head = Node3D.new()
	_tower.add_child(_head)
	var rod := MechShapes.new()
	rod.lathe([Vector2(0.013, -0.20), Vector2(0.013, 0.02), Vector2(0, 0.02)], 20)
	rod.to(Vector3(0, 0.018, 0.018)).block(Vector3(0.050, 0.020, 0.080), 0.002, 0.006)
	shape(_head, rod, mat("c6cacc", 1.0, 0.2))
	_at.head = tall + 0.36
	_head.position = Vector3(0, _at.head, 0.052)
	_at.pulley = _tower.global_transform * Vector3(0, tall - 0.026, 0.066)
	_make_pump(tall)
	_make_chain()

func _make_pump(tall: float) -> void:
	var pump := Node3D.new()
	_tower.add_child(pump)
	pump.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(-70.0 * _stand_on)), Vector3(_stand_on * 0.40, 0, 0.06)) # its lever toward you
	var red := MechShapes.new()
	red.to(Vector3(0, 0.022, 0)).block(Vector3(0.085, 0.075, 0.34), 0.006, 0.02)
	shape(pump, red, mat("a3261c", 0.1, 0.4))
	var steel := MechShapes.new()
	steel.to(Vector3(0, 0, 0)).block(Vector3(0.13, 0.022, 0.40), 0.002, 0.01)
	steel.to(Vector3(0, 0.095, 0.10)).block(Vector3(0.040, 0.045, 0.050), 0.002, 0.004)
	shape(pump, steel, mat("4a4f53", 0.8, 0.45))
	_lever = Node3D.new()
	pump.add_child(_lever)
	_lever.position = Vector3(0, 0.125, 0.10)
	var bar := MechShapes.new()
	bar.pipe([Vector3(0, 0, 0.02), Vector3(0, 0, -0.20), Vector3(0, 0.0, -0.44)], 0.0095, 14)
	shape(_lever, bar, mat("b6babc", 1.0, 0.3))
	var knob := MechShapes.new()
	knob.pipe([Vector3(0, 0, -0.34), Vector3(0, 0, -0.45)], 0.0155, 16)
	shape(_lever, knob, mat("1d1f21", 0.0, 0.7))
	_lever.rotation.x = 0.55
	_valve = Node3D.new()
	pump.add_child(_valve)
	_valve.position = Vector3(0, 0.060, 0.19)
	var wheel := MechShapes.new()
	wheel.to(Vector3.ZERO, Vector3(90, 0, 0)).lathe([Vector2(0.007, -0.02), Vector2(0.007, 0.012), Vector2(0.026, 0.012), Vector2(0.026, 0.024), Vector2(0, 0.024)], 8, true)
	shape(_valve, wheel, mat("d8b13a", 0.2, 0.45))
	var hose := MechShapes.new()
	var from := pump.transform * Vector3(0.0, 0.05, 0.17)
	hose.pipe(MechShapes.curve([from, from + pump.transform.basis * Vector3(0.05, -0.03, 0.14), Vector3(_stand_on * 0.20, 0.02, 0.12), Vector3(_stand_on * 0.075, tall + 0.02, 0.065), Vector3(_stand_on * 0.028, tall + 0.13, 0.055)]), 0.0065, 10)
	shape(_tower, hose, mat("17191b", 0.0, 0.7))
	_at.lever = _lever.global_transform * Vector3(0, 0, -0.40)
	_at.valve = _valve.global_position

func _make_chain() -> void:
	var s := MechShapes.new()
	var ring := []
	for k in 9:
		var a := TAU * k / 8
		ring.append(Vector3(sin(a) * 0.0078, cos(a) * 0.0145, 0))
	s.pipe(ring, 0.0026, 6)
	_links = MultiMesh.new()
	_links.transform_format = MultiMesh.TRANSFORM_3D
	_links.mesh = s.commit(MechShapes.material(Color("8d9297"), 0.95, 0.35))
	var long := car.to_global(_at.hook).distance_to(_at.pulley) + 0.6
	_links.instance_count = ceili(long / LINK)
	_links.visible_instance_count = 0
	var n := MultiMeshInstance3D.new()
	n.multimesh = _links
	n.layers = PLAIN
	n.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	n.custom_aabb = AABB(Vector3(-20, -20, -20), Vector3(40, 40, 40))
	add(n)

## From the clamp to the pulley, sagging while it is slack, and up to the head of the ram.
func _show_chain() -> void:
	if not _clamp.visible or _tight < 1.0:
		_links.visible_instance_count = 0
		return
	var a := _clamp.global_transform * Vector3(0, -0.018, -0.070)
	var b: Vector3 = _at.pulley
	var c := _head.global_transform * Vector3(0, 0.02, 0.040)
	var sag := a.distance_to(b) * 0.085 * exp(-pull * 1.3)
	var l1 := a.distance_to(b)
	var n := _links.instance_count
	var shown := 0
	var last := a
	for i in n:
		var d := (i + 0.5) * LINK
		var p: Vector3
		if d < l1:
			var t := d / l1
			p = a.lerp(b, t) + Vector3.DOWN * sag * 4.0 * t * (1.0 - t)
			p += Vector3(0, sin(t * PI * 3.0) * _jolt * 0.006, 0)
		elif d < l1 + b.distance_to(c):
			p = b.lerp(c, (d - l1) / b.distance_to(c))
		else:
			break
		var y := (p - last).normalized() if i > 0 else (b - a).normalized()
		var x := y.cross(Vector3.RIGHT if absf(y.x) < 0.9 else Vector3.UP).normalized()
		var basis := Basis(x, y, x.cross(y))
		_links.set_instance_transform(i, Transform3D(basis * Basis(Vector3.UP, PI * 0.5 * (i % 2)), p))
		last = p
		shown = i + 1
	_links.visible_instance_count = shown

func _make_hammer() -> void:
	_hammer = add(Node3D.new()) as Node3D
	var h := MechShapes.new() # +Y out of the metal: it strikes with the end at 0
	h.lathe([Vector2(0.0, 0.0), Vector2(0.017, 0.0), Vector2(0.019, 0.004), Vector2(0.019, 0.022), Vector2(0.015, 0.027), Vector2(0.015, 0.066), Vector2(0.019, 0.071), Vector2(0.019, 0.090), Vector2(0.017, 0.094), Vector2(0, 0.094)], 28)
	shape(_hammer, h, mat("6d7174", 1.0, 0.36))
	var w := MechShapes.new()
	w.pipe([Vector3(-0.012, 0.047, 0), Vector3(0.10, 0.047, 0), Vector3(0.20, 0.050, 0), Vector3(0.31, 0.055, 0)], 0.0112, 14)
	shape(_hammer, w, mat("9b6a3c", 0.0, 0.6))
	MyHands.mine(_hammer)
	_hammer.visible = false

# ---------- what there is to do ----------

func shown() -> float:
	return perm - pull

func _straight() -> bool:
	return absf(perm) <= GOOD

## What a careful hand would do now, by what the gauge and the pump say: clamp, pump, hit, valve, tap, or "" while there is nothing to do.
func _todo() -> String:
	match stage:
		Stage.CLAMP: return "clamp"
		Stage.WORK:
			if pull <= 0.0:
				return "pump" if perm > GOOD else "tap" if perm < -GOOD else "pump" if pulls == 0 else ""
			if perm <= 1.0:
				return "valve"
			return "pump" if shown() > -0.6 and pull < MOST - 0.05 else "hit"
	return ""

func _spot(what: String) -> int: ## the place where you do that
	return 1 if what in ["pump", "valve"] else 0

func next() -> Dictionary:
	if up < 1.0:
		return super()
	if _settle > 0 or m.walking() or done():
		return {}
	var what := _todo()
	if what == "":
		return {}
	if _spot(what) != here:
		return {"id": "go", "hold": {"interact": "tap"}, "prompt": {"action": "interact", "how": ""}}
	match what:
		"clamp":
			if not _clamp.visible:
				return {"id": "clamp", "at": _seat().origin, "hold": {"use": "tap"}, "prompt": {"action": "use", "how": "Put the clamp round the rail"}}
			return {"id": "clamp", "at": _seat().origin, "hold": {"use": true}, "prompt": {"action": "use", "verb": "Tighten", "name": "the clamp", "hold": 1.0}}
		"pump":
			return {"id": "pump", "at": _at.lever, "hold": {"use": true}, "prompt": {"action": "use", "verb": "Pump", "name": "until the needle is a little past zero", "hold": 1.0}}
		"valve":
			return {"id": "valve", "at": _at.valve, "hold": {"use": true}, "prompt": {"action": "use", "verb": "Open", "name": "the valve and read what is left", "hold": 1.0}}
		"hit":
			return {"id": "hit", "at": _crease(), "hold": {"use": "tap"}, "prompt": {"action": "use", "how": "Strike the crease until little pull is left"}}
		"tap":
			return {"id": "hit", "at": _crease(), "hold": {"use": "tap"}, "prompt": {"action": "use", "how": "Too far. A blow without the chain brings it back"}}
	return {}

func _seat() -> Transform3D:
	var at := _nut.global_transform * Vector3(0, -0.0125 - (1.0 - _tight) * 0.004, 0)
	return Grip.seat(at, -car.global_basis.y, (_look.crease as Transform3D).origin - at + m.camera.global_basis.x * 0.2)

func tick(dt: float) -> void:
	if up < 1.0 or _settle > 0:
		super(dt)
		return
	_light.light_energy = move_toward(_light.light_energy, 2.2 if here == 0 else 0.0, dt * 8.0)
	points[_place()] = [{"id": "crease", "at": _crease()}] if here == 0 else [{"id": "pump", "at": _at.lever}]
	if here == 0:
		_shine(dt)
	_jolt = move_toward(_jolt, 0.0, dt * 3.0)
	_dial.show_value(dt, shown())
	_move_car()
	_show_chain()
	for d in _marks:
		d.modulate.a = clampf(absf(perm) / 8.0, 0.0, 1.0) * 0.9 + 0.1
	_head.position.y = float(_at.head) + pull * 0.007
	_hammer.visible = here == 0 and stage == Stage.WORK and not m.walking() and not done()
	if m.walking() or done():
		_grip.put_down()
		return
	match stage:
		Stage.READ:
			_pause += dt
			if _pause > (1.2 if bent else 1.0):
				if bent:
					stage = Stage.CLAMP
					m.read_off.emit("frame:before", "Frame: %.1f mm out" % perm)
				else:
					result = "fine"
					m.say("Both rails stand the same to a millimeter. This frame is straight.", "good")
		Stage.CLAMP: _clamp_on(dt)
		Stage.WORK: _work(dt)

func _clamp_on(dt: float) -> void:
	var on := m.reach([{"id": "nut", "at": _seat().origin}], "nut" if _grip.tool.visible else "") == "nut"
	if not _clamp.visible:
		if on and m.pressed("use"):
			_clamp.visible = true
			m.sound("part_seat", _seat().origin)
			_quiet = 0.25
		return
	_quiet -= dt
	_tight = _grip.nut(dt, _seat(), on and _quiet < 0.0, _tight, 1.0)
	_nut.rotation.y = _tight * TAU * Grip.TURNS
	if _tight >= 1.0:
		_grip.put_down()
		stage = Stage.WORK
		m.sound("hoist_stop", _seat().origin)

func _work(dt: float) -> void:
	if m.pressed("interact"):
		here = 1 - here
		m.sound("tool_put", m.camera.global_position, -14.0, 0.6)
		return
	if here == 1:
		_at_the_pump(dt)
	else:
		_at_the_crease(dt)
	if pull <= 0.0 and _straight() and pulls > 0:
		_quiet += dt
		if _quiet > 0.7:
			result = "right"
			m.sound("ui_notify", Vector3.INF, -10.0)
			m.read_off.emit("frame:after", "Frame: %.1f mm. Straight" % absf(perm))
	else:
		_quiet = 0.0

func _at_the_pump(dt: float) -> void:
	var on := m.reach([{"id": "pump", "at": _at.lever}, {"id": "valve", "at": _at.valve}])
	var push := m.squeeze("use")
	if on == "pump" and push > 0.05:
		var was := _phase
		_phase += dt * push * 1.7
		if int(was) != int(_phase):
			m.sound("jack_pump", _at.lever)
			if pull > 6.0:
				m.sound("breaker_creak", _crease(), -8.0, 0.55)
		if pull >= MOST:
			_tell_once("most", "The chain does not take more than that. Strike the crease, or let go.")
		pull = minf(MOST, pull + PUMP * push * dt)
	elif on == "valve" and push > 0.05 and pull > 0.0:
		_valve.rotation.z += dt * push * 5.0
		var was := pull
		pull = maxf(0.0, pull - LET * push * dt)
		if was > 0.0 and pull == 0.0:
			pulls += 1
			m.sound("jack_lower", _at.valve)
			m.sound("clonk", _crease(), -8.0, 0.8)
			_jolt = 0.6
			if perm > GOOD:
				_tell_once("spring", "It sprang back to %.1f mm. Steel does that. Strike the crease while the chain is tight, then it stays." % perm if blows == 0 else "")
	var a := 0.55 - 0.42 * (0.5 - 0.5 * cos(_phase * TAU))
	_lever.rotation.x = lerpf(_lever.rotation.x, a, 1.0 - exp(-20.0 * dt))

func _at_the_crease(dt: float) -> void:
	var at := _crease()
	var on := m.reach([{"id": "crease", "at": at}], "crease" if _blow > 0.0 else "") == "crease"
	if on and m.pressed("use") and _blow <= 0.0:
		_blow = PAUSE
		_hit = false
	_blow = maxf(0.0, _blow - dt)
	var t := PAUSE - _blow
	if not _hit and t > 0.09:
		_hit = true
		_strike(at)
	# Back, up against the rail, and slowly back again.
	var gap := 0.085
	if _blow > 0.0:
		gap = lerpf(0.11, 0.0, clampf(t / 0.09, 0.0, 1.0)) if t < 0.09 else lerpf(0.0, 0.085, smoothstep(0.0, 1.0, (t - 0.09) / 0.26))
	var hand := m.camera.project_position(m.cursor, maxf(0.12, -(m.camera.global_transform.affine_inverse() * at).z))
	var c := m.camera.global_basis
	var place_ := at if on or _blow > 0.0 else hand
	_hammer.global_transform = Grip.seat(place_ - car.global_basis.y * (gap + 0.002), -car.global_basis.y, c.x * 0.9 + c.z * 0.5 - c.y * 0.2)

func _strike(at: Vector3) -> void:
	blows += 1
	_jolt = 1.0 if pull > 0.3 else 0.3
	m.sound("tool_impact", at, 0.0, 0.62)
	if pull > 0.3:
		var d := pull * BLOW
		if pull - d < 0.3: # that was the last of it: the chain just hangs there
			d = pull
			pulls += 1
		perm -= d
		pull -= d
		m.sound("dent_pull", at, -6.0, 0.7)
	elif perm < -GOOD:
		perm = minf(0.0, perm + 1.0)
		pulls = maxi(1, pulls)
	else:
		_tell_once("slack", "It rings and stays as it is. The chain has to be tight first.")

func _tell_once(id: String, text: String) -> void:
	if text and not _told.has(id):
		_told[id] = true
		m.say(text, "warn")

## The whole car leans into the chain, and jumps a little under the hammer.
func _move_car() -> void:
	var x := pull * 0.0011
	var j := _jolt * _jolt * 0.0016 * sin(_jolt * 40.0)
	car.global_transform = Transform3D(_home.basis * Basis(Vector3.RIGHT, -x * 0.35), _home.origin + _home.basis * Vector3(0, j, -x) + Vector3.UP * HIGH)

# ---------- what you are told ----------

## Each thing the hands do there is a click of its own: one for all of it would be half a minute of watching.
func beat(step: Dictionary) -> String:
	var p: Dictionary = step.get("prompt", {})
	return line() + p.get("verb", "") + p.get("how", "")

func items() -> Array:
	var out := [{"text": "Up on the ramps", "done": up >= 1.0, "now": up < 1.0}]
	if up < 1.0 or _settle > 0:
		return out
	if stage == Stage.READ:
		out.append({"text": "Compare both rails" if result == "" else "The frame is straight", "done": result != "", "now": result == ""})
		return out
	out.append({"text": "Clamp on the rail", "done": stage == Stage.WORK, "now": stage == Stage.CLAMP})
	var what := _todo()
	out.append({"text": "Frame: %.1f mm %s" % [absf(shown()), "out" if shown() >= 0.0 else "past zero"], "done": result != "", "now": false})
	if stage != Stage.WORK or result != "":
		return out
	var there := _spot(what) == here and what != ""
	out.append({"text": "Pull: %.1f tons" % (pull * TONS), "done": false, "now": what == "pump" and there or what == "valve" and there})
	out.append({"text": "Hammer the crease while the chain is tight", "done": false, "now": what in ["hit", "tap"] and there})
	out.append({"text": "Under the car" if here == 1 else "Out to the pump", "done": false, "now": not there and what != "", "how": m._words({"action": "interact", "verb": "", "name": "get under it with the hammer" if here == 1 else "get up to the pump"})})
	return out

func tags() -> Array:
	if up < 1.0 or _settle > 0 or m.walking() or _clamp == null:
		return []
	if here == 1:
		return [{"world": _at.lever, "text": "%.1f t" % (pull * TONS), "state": "now" if _todo() == "pump" else "good"}, {"world": _at.valve, "text": "Valve", "state": "now" if _todo() == "valve" else "good"}] if not done() else []
	if stage == Stage.CLAMP:
		return [{"world": _seat().origin, "text": "Clamp", "state": "now"}]
	return [{"world": _crease(), "text": "%.1f mm" % shown(), "state": "good" if _straight() and pull <= 0.0 else "now"}]

func done() -> bool:
	return result != "" and up >= 1.0

func care() -> float:
	return clampf(1.0 - absf(perm) * 0.25 - maxi(0, pulls - 2) * 0.1, 0.2, 1.0)

func view() -> Transform3D:
	return _watch if up < 1.0 or _look.is_empty() else _look[_place()]

## Out from under the bumper and back in, never through it.
func via() -> Vector3:
	if up >= 1.0 and stage != Stage.WORK and stage != Stage.READ:
		return Vector3.INF
	return _home * Vector3(0.12 * _stand_on, 0.27, -Lifting.size_of(car).z * 0.5 - 0.9)

func sway() -> float:
	return 0.45

func end() -> void:
	_grip.put_down()
	_dial.node.visible = false
	if _clamp:
		for n: Node3D in [_clamp, _hammer, _tower]:
			n.visible = false
		_links.visible_instance_count = 0
		for d in _marks:
			d.visible = false
	await super()
