extends "res://mech/meters/ramps.gd"
## Four-wheel alignment, the way it is done without a lift: up on the ramps, the gauge against the wheel, and you on your back at the tie rod.
## Free the lock nut, roll the rod until the needle stands in the green, lock it, then the other side.
## A frame that is bent has pulled one wheel so far that the thread ends before the needle gets there, and that says so.

const SPAN := 12.0        ## the gauge goes this far to either side, millimeters
const STUCK := 1.2        ## seconds you push against the end of the thread before you believe it
const SHOWN := 2.0        ## the wheel turns this much further than it should, or nobody would see it
const OWN := 1 << 15      ## the layer of what you hold in your hand here
const BESIDE := [0.30, -0.30, 0.42, -0.42, 0.55, -0.55, 0.70, -0.70, 0.85, -0.85]

var toe := {}             ## wheel: millimeters, in front narrower than behind
var end_at := {}          ## wheel: where the thread ends, or INF
var tight := {}           ## wheel: its lock nut, 1 is tight
var set_ := {}            ## wheel: finished
var turning := false
var worst := 0.0
var _swing := 0.0
var _swing_v := 0.0
var _held_at_end := 0.0
var _look := {}           ## wheel: the view of its tie rod
var _rod := {}            ## wheel: {at, along (world), r}
var _sleeve := {}
var _nut := {}
var _read_for := 0.0
var _grip: Grip
var _spanner: Node3D
var _gauge: Node3D
var _needle: Node3D
var _was_turning := false

## Why this car cannot be set now, or "".
static func refusal(c: Car) -> String:
	c.add_engine()
	if c.asm == null:
		return "You cannot get at its wheels."
	if c.asm.state.get("raised", "") != "":
		return "It has to stand on its wheels for that. Let it down first."
	if Lifting.missing(c):
		return "It is missing a wheel."
	for id: String in ["fl", "fr"]:
		if c.asm.parts.has("tie_rod_" + id) and not c.asm.is_on("tie_rod_" + id):
			return "Not while a tie rod is off."
	return ""

func begin() -> void:
	places = ["fl", "fr"]
	_grip = Grip.new(m)
	for w: String in places:
		toe[w] = r.toe(w)
		end_at[w] = r.thread(w)
		tight[w] = 1.0
		set_[w] = false
	add(_grip.tool)
	_grip.tool.hold("ratchet", 19.0, "hex", -1.0) # no room for a socket under there: a ring spanner
	_build()
	await super()

func _build() -> void:
	_gauge = add(Node3D.new(), m.held) as Node3D
	_gauge.position = Vector3(0.205, -0.075, -0.40)
	_gauge.rotation_degrees = Vector3(6, -14, 0)
	var ring := MechShapes.new()
	ring.to(Vector3.ZERO, Vector3(90, 0, 0)).lathe([Vector2(0, -0.022), Vector2(0.050, -0.022), Vector2(0.054, -0.018), Vector2(0.054, 0.002), Vector2(0.052, 0.005), Vector2(0.0485, 0.005), Vector2(0.0475, 0.001)], 48)
	ring.to(Vector3(0, -0.066, -0.010)).block(Vector3(0.020, 0.034, 0.010), 0.001, 0.002)
	shape(_gauge, ring, mat("3f5f78", 0.2, 0.42))
	var face := add(GaugeFace.panel("toe", Vector2i(640, 640), Vector2(0.095, 0.095)), _gauge) as Node3D
	face.position.z = 0.0012
	_needle = add(Node3D.new(), _gauge) as Node3D
	_needle.position.z = 0.0034
	var s := MechShapes.new()
	s.to(Vector3.ZERO, Vector3(90, 0, 0)).prism([Vector2(-0.0016, 0.012), Vector2(0.0016, 0.012), Vector2(0.0005, -0.036), Vector2(-0.0005, -0.036)], -0.0004, 0.0004, 0.0001)
	s.to(Vector3.ZERO, Vector3(90, 0, 0)).lathe([Vector2(0.0042, -0.0006), Vector2(0.0042, 0.0012), Vector2(0, 0.0018)], 20)
	shape(_needle, s, mat("b3271e", 0.0, 0.4))
	_gauge.visible = false
	for i: GeometryInstance3D in _gauge.find_children("*", "GeometryInstance3D", true, false):
		i.layers = OWN # the lamp on the rod is right behind it, and burned it white
	_light.light_cull_mask = 0xFFFFF & ~OWN
	_spanner = add(Node3D.new()) as Node3D
	var o := MechShapes.new() # an open-ended spanner on the flats of the sleeve
	o.to(Vector3(0, 0, 0.115), Vector3(0, 0, 0)).block(Vector3(0.018, 0.005, 0.165), 0.0012, 0.003)
	for x: float in [-0.0145, 0.0145]:
		o.to(Vector3(x, 0, 0.012), Vector3(0, 0, 0)).block(Vector3(0.0085, 0.0065, 0.046), 0.0012, 0.003)
	shape(_spanner, o, mat("b9bec2", 1.0, 0.28))
	_spanner.visible = false

# ---------- where the rods are ----------

## Called by the ramps once the car stands on top.
func _find(_place_: String) -> void:
	if _rod.is_empty():
		var metal := Grip.around(car, car.global_transform * AABB(Vector3(-1.0, -0.6, car.spots.wheel_fr.z - 1.3), Vector3(2.0, 1.5, 2.6)), _ramps)
		for w: String in ["fl", "fr"]:
			_find_rod(w)
			_look[w] = _best_eye(w, metal)
	points[_place()] = [{"id": "rod", "at": _rod[_place()].at}]
	_gauge.visible = true
	_read_for = 0.0

## The straight middle of the rod, cut out of its own mesh.
func _find_rod(w: String) -> void:
	var n := car.find("part_tie_rod_" + w)
	var side := -1.0 if w == "fl" else 1.0
	var g := car.global_transform
	var a := Vector3(side * 0.44, 0.30, car.spots["wheel_" + w].z + 0.15)
	var b := a + Vector3(side * 0.1, 0.0, 0.0)
	var thick := 0.008
	var skins: Array[MeshInstance3D] = Hinge.meshes_of(n) if n else []
	if skins:
		var skin := skins[0]
		var to := g.affine_inverse() * skin.global_transform
		var box := to * skin.get_aabb()
		var cuts := []
		for share: float in [0.40, 0.62]:
			cuts.append(_cut(skin.mesh, to, box.position.x + box.size.x * share))
		if cuts[0] and cuts[1]:
			a = cuts[0].at
			b = cuts[1].at
			thick = clampf(minf(cuts[0].r, cuts[1].r), 0.005, 0.016)
	if (b.x - a.x) * side < 0.0:
		var c := a
		a = b
		b = c
	var along := (g.basis * (b - a)).normalized()
	var at: Vector3 = g * ((a + b) * 0.5)
	_rod[w] = {"at": at, "along": along, "r": thick}
	var y := (Vector3.UP - along * along.dot(Vector3.UP)).normalized()
	var root := add(Node3D.new()) as Node3D
	root.global_transform = Transform3D(Basis(y.cross(along).normalized(), along, y.cross(along).normalized().cross(along)), at) # +Y along the rod, outward
	var sleeve := Node3D.new()
	root.add_child(sleeve)
	var s := MechShapes.new()
	s.lathe([Vector2(thick, -0.030), Vector2(thick * 1.62, -0.029), Vector2(thick * 1.62, 0.029), Vector2(thick, 0.030)], 6, true)
	shape(sleeve, s, mat("9a9d9c", 1.0, 0.38))
	_sleeve[w] = sleeve
	var nut := Node3D.new()
	root.add_child(nut)
	nut.position.y = 0.040
	var h := MechShapes.new()
	h.lathe([Vector2(thick, -0.0055), Vector2(thick * 1.75, -0.005), Vector2(thick * 1.75, 0.005), Vector2(thick, 0.0055)], 6, true)
	shape(nut, h, mat("b59a56", 1.0, 0.34))
	_nut[w] = nut

## Where this mesh goes through the plane x = `x` in the car's own space: {at: the middle of the cut, r}, or {}.
static func _cut(mesh: Mesh, to: Transform3D, x: float) -> Dictionary:
	var lo := Vector2.INF
	var hi := -Vector2.INF
	var f := mesh.get_faces()
	for i in range(0, f.size(), 3):
		for k in 3:
			var p := to * f[i + k]
			var q := to * f[i + (k + 1) % 3]
			if (p.x - x) * (q.x - x) < 0.0:
				var c := p.lerp(q, (x - p.x) / (q.x - p.x))
				lo = lo.min(Vector2(c.y, c.z))
				hi = hi.max(Vector2(c.y, c.z))
	if lo == Vector2.INF:
		return {}
	var mid := (lo + hi) * 0.5
	return {"at": Vector3(x, mid.x, mid.y), "r": minf(hi.x - lo.x, hi.y - lo.y) * 0.5}

## On your back between the wheels: from where the whole sleeve can be seen, near enough to work on it, with the wheel behind it.
func _best_eye(w: String, metal: Array) -> Transform3D:
	var side := -1.0 if w == "fl" else 1.0
	var at: Vector3 = _rod[w].at
	var along: Vector3 = _rod[w].along
	var here_ := car.to_local(at)
	var r_: float = _rod[w].r
	var eyes: Array[Vector3] = []
	for dz: float in BESIDE:
		for x: float in [0.0, 0.12, 0.26, 0.36]:
			for y: float in [0.13, 0.19, 0.26]:
				eyes.append(car.to_global(Vector3(side * x, here_.y - y, here_.z + dz)))
	var see := []
	for p: Array in [[at, 1.0], [at + along * 0.045, 1.0], [at - along * 0.03, 1.0], [car.to_global(Vector3(car.spots["wheel_" + w].x - side * 0.11, here_.y - 0.02, here_.z)), 0.4]]:
		see.append([(p[0] as Vector3) + Vector3.DOWN * r_ * 2.4, p[1]])
	var eye := Grip.best_eye(metal, eyes, see, func(e: Vector3) -> float: return absf(e.distance_to(at) - 0.42) * 1.5)
	return Transform3D(Basis.looking_at(at + along * 0.04 - eye, Vector3.UP), eye)

# ---------- the work ----------

func _good(w: String) -> bool:
	return toe[w] >= Readings.GOOD.toe[0] and toe[w] <= Readings.GOOD.toe[1]

func _middle_toe() -> float:
	return (Readings.GOOD.toe[0] + Readings.GOOD.toe[1]) * 0.5

func _nut_seat(w: String) -> Transform3D:
	var n: Node3D = _nut[w]
	var out: Vector3 = _rod[w].along
	var to := ((_look[w] as Transform3D).origin - n.global_position).normalized()
	return Grip.seat(n.global_position, out, to + out.cross(to) * 0.8) # the handle comes toward you, clear of the arm behind it

## Which way a hand goes over the rod to make the wheel turn in: across the rod, upward on the screen.
func _way(w: String) -> Vector2:
	var rod: Dictionary = _rod[w]
	var d := _grip.across(rod.at, rod.along)
	var over := Vector2(d.y, -d.x)
	return over if over.y < 0.0 else -over

func next() -> Dictionary:
	if up < 1.0:
		return super()
	if _settle > 0 or m.walking() or done():
		return {}
	var w := _place()
	var rod: Dictionary = _rod[w]
	if set_[w] or _read_for < 0.6:
		return {}
	if tight[w] > 0.0 and not _good(w) or tight[w] < 1.0 and _good(w) and not turning or tight[w] > 0.0 and tight[w] < 1.0:
		var undo := not _good(w)
		return {"id": "nut", "at": _nut_seat(w).origin, "hold": {"use": true}, "prompt": {"action": "use", "verb": "Free" if undo else "Tighten", "name": "the lock nut", "hold": 1.0}}
	var p := {"action": "use", "verb": "roll", "name": "the rod until the needle is in the green", "hold": 1.0}
	if not turning: # a new press: the one that freed the nut does not count
		return {"id": "rod", "at": rod.at, "hold": {"use": "tap"}, "prompt": p}
	var goal: float = _middle_toe() if end_at[w] == INF else end_at[w] - signf(end_at[w] - _middle_toe()) * 2.0
	if absf(toe[w] - _middle_toe()) < 0.3:
		return {"id": "rod", "at": rod.at, "hold": {}, "prompt": p}
	var to := _grip.hand_to(rod.at, _way(w), clampf(goal - toe[w], -9.0, 9.0))
	return {"id": "rod", "at": rod.at if to == Vector3.INF else to, "hold": {} if to == Vector3.INF else {"use": true}, "drag": to != Vector3.INF, "prompt": p}

func tick(dt: float) -> void:
	if up < 1.0 or _settle > 0:
		super(dt)
		return
	_light.light_energy = move_toward(_light.light_energy, 7.0, dt * 14.0)
	var w := _place()
	points[w] = [{"id": "rod", "at": _rod[w].at}]
	_shine(dt)
	_dial(dt, toe[w])
	_steer(w)
	if done() or m.walking():
		_grip.put_down()
		_spanner.visible = false
		return
	_read_for += dt
	if set_[w]:
		_pause -= dt
		if _pause < 0.0 and here < places.size() - 1:
			here += 1
			_find(_place())
			m.sound("tool_put", m.camera.global_position, -14.0, 0.6)
		return
	if _read_for < 0.6:
		return
	if _good(w) and tight[w] >= 1.0: # nothing to do on this side
		_finish(w)
		return
	var free: bool = tight[w] <= 0.0
	if free and (turning or not _good(w)):
		_grip.put_down()
		_roll_rod(w, dt)
		return
	_spanner.visible = false
	var on := m.reach([{"id": "nut", "at": _nut_seat(w).origin}, {"id": "rod", "at": _rod[w].at}], "nut" if _grip.tool.visible else "") != ""
	if on and free and _good(w) and m.pressed("use") and m.reach([{"id": "nut", "at": _nut_seat(w).origin}, {"id": "rod", "at": _rod[w].at}]) == "rod":
		_roll_rod(w, dt) # a little more: you are not happy with it yet
		return
	tight[w] = _grip.nut(dt, _nut_seat(w), on, tight[w], 1.0 if _good(w) else -1.0)
	(_nut[w] as Node3D).rotation.y = -tight[w] * TAU * Grip.TURNS
	if tight[w] >= 1.0 and _good(w):
		worst = maxf(worst, absf(toe[w] - _middle_toe()))
		_finish(w)

func _finish(w: String) -> void:
	set_[w] = true
	_pause = 0.8
	_grip.put_down()
	_spanner.visible = false
	m.sound("ui_notify", Vector3.INF, -10.0)
	m.read_off.emit("align:" + w, "%s wheel: %.1f mm toe-in" % ["Left" if w == "fl" else "Right", toe[w]])
	if places.all(func(x: String) -> bool: return set_[x]):
		result = "right" if r.has("alignment") else "fine"

func _roll_rod(w: String, dt: float) -> void:
	var rod: Dictionary = _rod[w]
	if not turning:
		var on := m.reach([{"id": "rod", "at": rod.at}], "rod" if _spanner.visible else "") == "rod"
		_spanner_at(w, on)
		if on and m.pressed("use"):
			turning = true
			_grip.take()
			m.sound("clip", rod.at, -8.0)
		return
	_spanner_at(w, true)
	if not m.held_down("use"):
		turning = false
		return
	var was: float = toe[w]
	var mm := _grip.moved(_way(w))
	toe[w] = clampf(was + mm, -SPAN, SPAN)
	if end_at[w] != INF:
		var beyond: bool = (toe[w] < end_at[w]) == (end_at[w] > _middle_toe())
		if beyond:
			toe[w] = end_at[w]
			_held_at_end += dt
			if _held_at_end > STUCK:
				_thread_ends(w)
	(_sleeve[w] as Node3D).rotation.y += (toe[w] - was) * 2.1 # three millimeters a turn
	if floorf(toe[w]) != floorf(was):
		m.sound("ratchet_back", rod.at, -16.0, 1.3)

func _thread_ends(w: String) -> void:
	turning = false
	result = "frame"
	_spanner.visible = false
	m.sound("clonk", _rod[w].at, -4.0, 0.7)
	m.say("The thread ends here, and the wheel still stands %d mm out. No tie rod is that wrong: the frame is bent." % roundi(absf(toe[w] - _middle_toe())), "bad")
	m.read_off.emit("align:" + w, "The thread ends %d mm short: the frame is bent" % roundi(absf(toe[w] - _middle_toe())))

## The spanner leans the way your hand is.
func _spanner_at(w: String, on: bool) -> void:
	_spanner.visible = on
	if not on:
		return
	var rod: Dictionary = _rod[w]
	var hand := m.camera.project_position(m.cursor, maxf(0.1, -(m.camera.global_transform.affine_inverse() * (rod.at as Vector3)).z - 0.05))
	var along: Vector3 = rod.along
	var out: Vector3 = hand - rod.at
	out -= along * along.dot(out)
	var low := m.camera.global_basis.z * 0.10 - m.camera.global_basis.y * 0.02 # and it comes from where you lie
	out = (out + low - along * along.dot(low)).normalized()
	_spanner.global_transform = Transform3D(Basis(along.cross(out).normalized(), along, out), rod.at)
	if (_spanner.global_basis.determinant()) < 0.0:
		_spanner.global_transform.basis.x = -_spanner.global_transform.basis.x

## The needle hangs on a spring.
func _dial(dt: float, to: float) -> void:
	_swing_v += ((to - _swing) * 240.0 - _swing_v * 19.0) * minf(dt, 0.03)
	_swing += _swing_v * minf(dt, 0.03)
	_needle.rotation.z = GaugeFace.needle_angle(clampf((_swing + SPAN) / (SPAN * 2.0), 0.0, 1.0))

## The wheel itself: toe-in turns its front edge toward the middle.
func _steer(w: String) -> void:
	var n: Node3D = car.wheels[w].node
	if n:
		var a: float = asin(clampf((toe[w] - _middle_toe()) * 0.001 / (2.0 * float(car.spec.radius)), -0.2, 0.2)) * SHOWN
		n.basis = Basis(Vector3.UP, a * (-1.0 if w == "fl" else 1.0))

func items() -> Array:
	var out := [{"text": "Up on the ramps", "done": up >= 1.0, "now": up < 1.0}]
	for i in places.size():
		var w: String = places[i]
		var seen_: bool = up >= 1.0 and (i < here or i == here and _read_for > 0.3)
		out.append({"text": ("Left wheel" if w == "fl" else "Right wheel") + (": %.1f mm" % toe[w] if seen_ else ""), "done": set_[w], "now": up >= 1.0 and i == here and not set_[w] and result != "frame"})
	if result == "frame":
		out.append({"text": "The thread ends. The frame is bent", "done": true})
	return out

func tags() -> Array:
	if up < 1.0 or _settle > 0 or m.walking() or _rod.is_empty() or _read_for < 0.3:
		return []
	var w := _place()
	var free: bool = tight[w] <= 0.0
	if free or set_[w] or result == "frame":
		return [{"world": _rod[w].at, "text": "%.1f mm" % toe[w], "state": "good" if _good(w) else "now" if result != "frame" else "bad"}]
	return [{"world": _nut_seat(w).origin, "text": "Lock nut", "state": "now"}]

func done() -> bool:
	return result != "" and up >= 1.0

func care() -> float:
	return clampf(1.0 - worst * 0.5, 0.0, 1.0)

func view() -> Transform3D:
	if up < 1.0 or _look.is_empty():
		return _watch
	return _look[_place()]

func via() -> Vector3:
	return super() if here == 0 and not set_["fl"] else Vector3.INF

func sway() -> float:
	return 0.45

func end() -> void:
	_grip.put_down()
	_spanner.visible = false
	_gauge.visible = false
	for w: String in ["fl", "fr"]:
		if _sleeve.has(w):
			(_sleeve[w] as Node3D).get_parent_node_3d().visible = false
	await super()
	for w: String in ["fl", "fr"]:
		var n: Node3D = car.wheels[w].node
		if n:
			n.basis = Basis.IDENTITY
			_rest(w)
