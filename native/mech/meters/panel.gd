extends MeterJob
## A hood or a fender that somebody hung in a hurry. Undo its two bolts, shut the hood, lever the panel until its gap is even from end to end, do the
## bolts up. When one end moves, the other one gives a little, so you go back and forth.
## On a bent frame it springs back, however often you try. That is not a trick to get round: it is how you find out that the frame is bent.

const TOL := 0.5         ## millimeters that nobody sees
const GIVE := 0.22       ## how much the other end moves the other way
const MOST := 9.0        ## there is no more slack in the holes
const BACK := 0.8        ## a bent frame takes this share of it back
const TRIES := 3         ## and after so many times you believe it
const HEAD := 0.0085     ## how far the bolt's head stands out

enum Stage { UNDO, SHUT, HANG, LIFT, DO_UP, DROP, LOOK }

var stage := Stage.UNDO
var bent := false
var hood := false        ## the hood hangs crooked, or else the right front fender
var off := Vector2.ZERO  ## how far out it is, in front and at the back, millimeters
var tight := [1.0, 1.0]
var grab := -1           ## the end you have hold of
var tries := 0
var worst := 0.0         ## what was left when the bolts were done up
var _start := Vector2.ZERO
var _ends := [Vector3.ZERO, Vector3.ZERO] ## the seam in front and at the back, in the car's own space
var _ways := [Vector3.UP, Vector3.UP]     ## which way it is out there
var _was := Transform3D.IDENTITY          ## how it hung, in the car's own space
var _rest := Transform3D.IDENTITY         ## what two points cannot say about that
var _space := Transform3D.IDENTITY        ## the panel's parent, in the car's own space
var _before := Transform3D.IDENTITY       ## how it hung, for VisibleSigns
var _hood_up := false
var _bolts: Array[Node3D] = []
var _view_bolts := Transform3D.IDENTITY
var _view_gap := Transform3D.IDENTITY
var _lever: Node3D
var _tip := Vector3.ZERO
var _over := ""
var _grip: Grip
var _wait := 0.0

## Why there is nothing to do here, or "".
static func refusal(c: Car) -> String:
	if c.visible_signs._crooked.is_empty():
		return "Every panel hangs straight. There is nothing to hang."
	return "" if c.hinges.has("hood") and c.find("fender_r") else "You cannot get at its bolts."

func begin() -> void:
	_grip = Grip.new(m)
	bent = r.has("bentFrame")
	_hood_up = car.is_open("hood")
	var k: Dictionary = car.visible_signs._crooked
	hood = k.hinge != null
	var n: Node3D = k.node
	var into := car.global_transform.affine_inverse()
	_space = into * (n.get_parent() as Node3D).global_transform
	_before = ((k.hinge as Hinge)._home if hood else n.transform) * (k.home as Transform3D).affine_inverse()
	_was = _space * _before * _space.affine_inverse()
	_find_seam(k)
	_find_bolts(n)
	add(_grip.tool)
	_grip.tool.hold("ratchet", 13.0)
	_make_lever()
	car.set_open("hood", true)
	while _moving() and not m._away:
		await m.get_tree().process_frame
	_look_at_bolts()
	ready = true

func _moving() -> bool:
	var h: Hinge = car.hinges.hood
	return h.at != (1.0 if h.open else 0.0)

# ---------- where the seam and the bolts are ----------

## The seam between hood and right fender, on the metal itself, as it is with the hood shut and everything straight.
func _find_seam(k: Dictionary) -> void:
	var lid := (car.hinges.hood as Hinge).node
	var wing := car.find("fender_r")
	var lid_home: Transform3D = k.home if hood else (car.hinges.hood as Hinge)._home
	var wing_home: Transform3D = wing.transform if hood else k.home
	var lids := _at_home(lid, lid_home)
	var wings := _at_home(wing, wing_home)
	var a := _box(lids)
	var b := _box(wings)
	var z0 := maxf(a.position.z, b.position.z)
	var z1 := minf(a.end.z, b.end.z)
	var at := []
	for i in 2:
		var p := Vector3.INF
		for inward: float in [0.09, 0.14, 0.20, 0.27]: # a rounded corner has no edge there
			var z := z0 + (z1 - z0) * inward if i == 0 else z1 - (z1 - z0) * inward
			p = _edge(lids, wings, a, z)
			if p != Vector3.INF:
				break
		at.append(p if p != Vector3.INF else Vector3(a.end.x, a.end.y - 0.02, lerpf(z0, z1, 0.12 + 0.76 * i)))
	_ends = at
	for i in 2:
		var d: Vector3 = (_was * (at[i] as Vector3) - at[i]) * Vector3(1, 1, 0) # along the seam nobody sees it: that comes right with the rest
		_start[i] = d.length() * 1000.0
		_ways[i] = d.normalized() if d.length() > 0.0003 else Vector3.ZERO
	for i in 2:
		if _ways[i] == Vector3.ZERO:
			_ways[i] = _ways[1 - i] if _ways[1 - i] != Vector3.ZERO else Vector3.UP
	off = _start
	_rest = _by_ends(_start).affine_inverse() * _was

## The panel's meshes as they lie when it hangs straight, in the car's own space.
func _at_home(n: Node3D, home: Transform3D) -> Array:
	var space := car.global_transform.affine_inverse() * (n.get_parent() as Node3D).global_transform
	return Grip.sheet(Hinge.meshes_of(n), space * home * n.global_transform.affine_inverse())

static func _box(metal: Array) -> AABB:
	var b: AABB = metal[0][2] if metal else AABB()
	for s: Array in metal:
		b = b.merge(s[2])
	return b

## The outer edge of the hood at this z, or the edge of the fender next to it if that is what hangs crooked.
func _edge(lids: Array, wings: Array, box: AABB, z: float) -> Vector3:
	var x := box.end.x + 0.006
	while x > box.end.x - 0.30:
		var h := Grip.hit(lids, Vector3(x, box.end.y + 0.05, z), Vector3(x, box.position.y - 0.02, z))
		if h:
			if hood:
				return h.position
			for i in 24:
				var f := Grip.hit(wings, Vector3(x + 0.002 + i * 0.004, box.end.y + 0.05, z), Vector3(x + 0.002 + i * 0.004, box.position.y - 0.25, z))
				if f:
					return f.position
			return Vector3.INF
		x -= 0.004
	return Vector3.INF

## Two bolts: through the hood's right hinge, or down into the gutter that the hood covers.
func _find_bolts(n: Node3D) -> void:
	var lid := (car.hinges.hood as Hinge).node
	var lids := _at_home(lid, (car.hinges.hood as Hinge)._home)
	var box := _box(lids)
	var to_node := (_space * (n.transform if not hood else (car.hinges.hood as Hinge)._home)).affine_inverse()
	var rest := []
	if not hood:
		rest = Grip.sheet(Hinge.meshes_of(car.model).filter(func(i: MeshInstance3D) -> bool: return not lid.is_ancestor_of(i) and i != lid and not String(i.name).begins_with("part_")), car.global_transform.affine_inverse())
	var spots: Array[Vector3] = []
	var ways: Array[Vector3] = []
	for i in 2:
		if hood:
			var q := Vector3(minf(_ends[1].x, box.end.x) - 0.085, 0, box.end.z - 0.055 - 0.075 * i)
			var h := {}
			for step in 8: # the rear edge of a hood may be curved
				h = Grip.hit(lids, Vector3(q.x, box.position.y - 0.05, q.z), Vector3(q.x, box.end.y + 0.02, q.z))
				if h:
					break
				q.z -= 0.02
			spots.append(h.position if h else Vector3(q.x, box.end.y - 0.03, q.z))
			ways.append(h.normal if h else Vector3.DOWN)
		else:
			var e: Vector3 = (_ends[0] as Vector3).lerp(_ends[1], 0.25 + 0.5 * i)
			var found := {}
			for dx: float in [-0.030, -0.022, -0.014, -0.006, 0.004, 0.014, 0.026]:
				var h := Grip.hit(rest, e + Vector3(dx, 0.04, 0), e + Vector3(dx, -0.07, 0))
				if h and (h.normal as Vector3).y > 0.75:
					found = h
					break
			spots.append(found.position if found else e + Vector3(0, 0.001, 0))
			ways.append(found.normal if found else Vector3.UP)
	for i in 2:
		var b := add(Node3D.new(), n if hood else car.model) as Node3D
		var s := Grip.seat(spots[i], ways[i], Vector3(-0.7, 0, -1) if hood else Vector3(1, 0, -0.5)) # the handle toward you, and never through the hood
		b.transform = to_node * s if hood else (car.model as Node3D).global_transform.affine_inverse() * car.global_transform * s
		b.set_meta("home", b.transform)
		var plate := MechShapes.new()
		if i == 0:
			var way := b.transform.basis.inverse() * (to_node.basis * (spots[1] - spots[0]) if hood else spots[1] - spots[0])
			if way.length() < 0.2: # one plate under both, turned the way they lie
				plate.to(way * 0.5, Vector3(0, rad_to_deg(atan2(way.x, way.z)), 0)).block(Vector3(0.034, 0.004, way.length() + 0.040), 0.0008, 0.006)
			else:
				plate.to(Vector3.ZERO).block(Vector3(0.030, 0.003, 0.034), 0.0006, 0.005)
		elif (spots[1] - spots[0]).length() >= 0.2:
			plate.to(Vector3.ZERO).block(Vector3(0.030, 0.003, 0.034), 0.0006, 0.005)
		if i == 0 or (spots[1] - spots[0]).length() >= 0.2:
			shape(b, plate, mat("5d6266", 0.9, 0.5))
		var head := MechShapes.new()
		head.lathe([Vector2(0.0105, 0.002), Vector2(0.0105, 0.0036), Vector2(0, 0.0036)], 28)
		head.lathe([Vector2(0.00745, 0.0036), Vector2(0.00745, HEAD), Vector2(0, HEAD)], 6, true)
		var it := shape(b, head, mat("a9a27c", 1.0, 0.36))
		b.set_meta("head", it)
		_bolts.append(b)
	_find_views(spots, box)

func _find_views(spots: Array[Vector3], box: AABB) -> void:
	var mid := (spots[0] + spots[1]) * 0.5
	var g := car.global_transform
	if hood: # from beside the front wheel, in under the open hood
		var h: Hinge = car.hinges.hood
		var up := _space * h._home * Transform3D(Basis(h.axis, h.limit), Vector3.ZERO) * h._home.affine_inverse() * _space.affine_inverse()
		mid = up * mid
		_view_bolts = _from(g * (mid + Vector3(0.34, 0.20, -0.62)), g * mid)
	else:
		_view_bolts = _from(g * (mid + Vector3(0.50, 0.58, -0.16)), g * mid)
	var seam: Vector3 = ((_ends[0] as Vector3) + _ends[1]) * 0.5
	var s := m._screen()
	var wide := tan(deg_to_rad(m.fov) * 0.5) * s.x / s.y * 0.62 # both ends well inside the picture, however narrow the window is
	var d := clampf((_ends[0] as Vector3).distance_to(_ends[1]) * 0.5 / wide, 0.85, 2.4)
	_view_gap = _from(g * (seam + Vector3(0.74, 0.66, -0.14) * d), g * seam)

## With the hood open: from where both bolts and the tool on them can be seen.
func _look_at_bolts() -> void:
	var g := car.global_transform
	var tops: Array[Vector3] = []
	var see := []
	for b in _bolts:
		var t := b.global_transform.orthonormalized()
		tops.append(t.origin)
		see.append([t * Vector3(0, 0.03, 0), 1.0])
		see.append([t * Vector3(0.10, 0.06, 0), 0.6])
	var mid := (tops[0] + tops[1]) * 0.5
	var out := (_bolts[0].global_basis.y + _bolts[1].global_basis.y).normalized()
	var from := out if hood else (out + g.basis.x * 0.8 - g.basis.z * 0.3).normalized() # onto a fender you look from beside the car
	var apart := tops[0].distance_to(tops[1])
	var far := maxf(0.62, apart * 1.7)
	var eyes: Array[Vector3] = []
	for x: float in [-0.5, -0.2, 0.0, 0.25, 0.5, 0.8]:
		for y: float in [-0.2, 0.0, 0.2, 0.45, 0.8]:
			for z: float in [-1.0, -0.6, -0.25, 0.2]:
				eyes.append(mid + g.basis * (Vector3(x, y, z).normalized() * far))
	var metal := Grip.around(car, AABB(mid, Vector3.ZERO).grow(far + 0.2))
	var eye := Grip.best_eye(metal, eyes, see, func(e: Vector3) -> float:
		var d := (e - mid).normalized()
		return (1.0 - d.dot(from)) * 1.2 + maxf(0.0, 0.55 - car.to_local(e).y) * 2.0 + absf(d.dot(g.basis.x) - 0.25) * 0.4)
	_view_bolts = _from(eye, mid)

static func _from(eye: Vector3, at: Vector3) -> Transform3D:
	return Transform3D(Basis.looking_at(at - eye, Vector3.UP), eye)

func _make_lever() -> void:
	_lever = add(Node3D.new()) as Node3D
	var s := MechShapes.new()
	s.to(Vector3.ZERO, Vector3(0, 0, 0)).lathe([Vector2(0.0, 0.055), Vector2(0.0080, 0.057), Vector2(0.0095, 0.070), Vector2(0.0095, 0.165), Vector2(0.0070, 0.172), Vector2(0, 0.172)], 22)
	shape(_lever, s, mat("22272b", 0.0, 0.55))
	var b := MechShapes.new()
	b.to(Vector3(0, 0.030, 0)).block(Vector3(0.017, 0.060, 0.0024), 0.0006, 0.0008)
	shape(_lever, b, mat("c8763a", 0.0, 0.5))
	_lever.visible = false

# ---------- how it hangs ----------

## The panel moved so that its two ends are this far out, in the car's own space.
func _by_ends(o: Vector2) -> Transform3D:
	var a: Vector3 = _ends[0] + _ways[0] * o.x * 0.001
	var b: Vector3 = _ends[1] + _ways[1] * o.y * 0.001
	var turn := Basis(Quaternion(((_ends[1] as Vector3) - _ends[0]).normalized(), (b - a).normalized()))
	return Transform3D(turn, (a + b) * 0.5 - turn * (((_ends[0] as Vector3) + _ends[1]) * 0.5))

func _hang() -> void:
	var share := clampf(maxf(absf(off.x) / maxf(_start.x, 0.1), absf(off.y) / maxf(_start.y, 0.1)), 0.0, 1.0)
	var t := _by_ends(off) * Transform3D.IDENTITY.interpolate_with(_rest, share)
	car.visible_signs._hang(_space.affine_inverse() * t * _space)

func _end_at(i: int) -> Vector3:
	return car.global_transform * ((_ends[i] as Vector3) + (_ways[i] as Vector3) * off[i] * 0.001)

func _even() -> bool:
	return absf(off.x) <= TOL and absf(off.y) <= TOL

func _word(i: int) -> String:
	if absf(off[i]) <= TOL:
		return "Even"
	var d: Vector3 = _ways[i]
	if absf(d.y) >= absf(d.x):
		return "%.1f mm too %s" % [absf(off[i]), "high" if (d.y > 0.0) == (off[i] > 0.0) else "low"]
	var right := (d.x > 0.0) == (off[i] > 0.0)
	return "%.1f mm too %s" % [absf(off[i]), "wide" if right != hood else "tight"]

# ---------- the work ----------

func _nut() -> int:
	var goal := 0.0 if stage == Stage.UNDO else 1.0
	return 0 if tight[0] != goal else 1 if tight[1] != goal else -1

func _seat(i: int) -> Transform3D:
	var t := _bolts[i].global_transform.orthonormalized()
	return t.translated_local(Vector3(0, HEAD + (1.0 - tight[i]) * 0.005, 0))

func next() -> Dictionary:
	if _moving() or m.walking():
		return {}
	match stage:
		Stage.UNDO, Stage.DO_UP:
			var i := _nut()
			if i >= 0:
				return {"id": "bolt_%d" % i, "at": _seat(i).origin, "hold": {"use": true}, "prompt": {"action": "use", "verb": "Undo" if stage == Stage.UNDO else "Do up", "name": "this bolt", "hold": 1.0}}
		Stage.HANG:
			var p := {"action": "use", "verb": "lever", "name": "the edge until both ends are even", "hold": 1.0}
			if grab < 0 and _even() and not bent:
				return {}
			if grab < 0:
				var i := 0 if absf(off.x) > absf(off.y) else 1
				return {"id": str(i), "at": _end_at(i), "hold": {"use": "tap"}, "prompt": p}
			if absf(off[grab]) < TOL * 0.5:
				return {"id": str(grab), "at": _end_at(grab), "hold": {}, "prompt": p}
			var to := _grip.hand_to(_end_at(grab), _way(grab), -off[grab])
			return {"id": str(grab), "at": _end_at(grab) if to == Vector3.INF else to, "hold": {} if to == Vector3.INF else {"use": true}, "drag": to != Vector3.INF, "prompt": p}
	return {}

func _way(i: int) -> Vector2:
	return _grip.across(_end_at(i), car.global_basis * (_ways[i] as Vector3))

func tick(dt: float) -> void:
	for b in _bolts: # some hoods lie closer on the gutter than a bolt is high
		b.visible = hood or (car.hinges.hood as Hinge).at > 0.15
	_lever.visible = stage == Stage.HANG
	if stage == Stage.HANG:
		_lever_at(dt)
	if _moving() or m.walking():
		return
	match stage:
		Stage.UNDO, Stage.DO_UP:
			var i := _nut()
			if i < 0:
				_grip.put_down()
				_then(Stage.SHUT if stage == Stage.UNDO else Stage.DROP, false)
				return
			var on := m.reach([{"id": "nut", "at": _seat(i).origin}], "nut" if _grip.tool.visible else "") == "nut"
			tight[i] = _grip.nut(dt, _seat(i), on, tight[i], -1.0 if stage == Stage.UNDO else 1.0)
			_show_bolt(i)
			if stage == Stage.DO_UP:
				worst = maxf(absf(off.x), absf(off.y))
		Stage.SHUT:
			stage = Stage.HANG
		Stage.HANG:
			_lever_on()
			if grab < 0 and _even() and not bent:
				_wait += dt
				if _wait > 0.7:
					_then(Stage.LIFT, true)
			else:
				_wait = 0.0
		Stage.LIFT:
			stage = Stage.DO_UP
		Stage.DROP:
			stage = Stage.LOOK
			result = "right"
			m.sound("ui_confirm")
			m.read_off.emit("panel", "%s: even from end to end" % ("Hood" if hood else "Fender"))

func _then(s: Stage, open: bool) -> void:
	stage = s
	_wait = 0.0
	car.set_open("hood", open)

func _show_bolt(i: int) -> void:
	var it: Node3D = _bolts[i].get_meta("head")
	it.transform = Transform3D(Basis(Vector3.UP, -tight[i] * TAU * Grip.TURNS), Vector3.UP * (1.0 - tight[i]) * 0.005)

func _list() -> Array:
	return [{"id": "0", "at": _end_at(0)}, {"id": "1", "at": _end_at(1)}]

func _lever_on() -> void:
	if grab < 0:
		_over = m.reach(_list(), _over)
		if _over and m.pressed("use"):
			grab = int(_over)
			_grip.take()
			m.sound("clip", _end_at(grab), -8.0)
		return
	if not m.held_down("use"):
		_let_go()
		return
	var was := off
	var mm := _grip.moved(_way(grab))
	off[grab] = clampf(off[grab] + mm, -MOST, MOST)
	off[1 - grab] = clampf(off[1 - grab] - (off[grab] - was[grab]) * GIVE, -MOST, MOST)
	if off != was:
		_hang()
		if fmod(absf(off[grab]), 1.0) > fmod(absf(was[grab]), 1.0) + 0.5: # past a whole millimeter
			m.sound("clonk", _end_at(grab), -20.0, 1.5)

func _let_go() -> void:
	var at := _end_at(grab)
	grab = -1
	if not bent or (off - _start).length() < 1.0:
		return
	tries += 1
	off = off.lerp(_start, BACK)
	_hang()
	m.sound("clonk", at, -6.0, 0.8)
	if tries >= TRIES:
		stage = Stage.LOOK
		result = "frame"
		m.say("It springs back every time. The panel is fine. What it is bolted to is not.", "bad")
		m.read_off.emit("panel", "Will not come right: the frame under it is bent")
	else:
		m.say("It springs back when you let go.", "warn")

func _lever_at(dt: float) -> void:
	var goal := _end_at(grab) if grab >= 0 else m.hand_at(_list(), 0.03)
	_tip = goal if _tip == Vector3.ZERO else _tip.lerp(goal, 1.0 - exp(-(30.0 if grab >= 0 else 16.0) * dt))
	hold_stick(_lever, _tip, 1.0, 0.55)

# ---------- what you see of it ----------

func items() -> Array:
	var name_ := "hood" if hood else "fender"
	var now := stage
	var out := [{"text": "Undo the two bolts of the %s" % name_, "done": now > Stage.UNDO, "now": now == Stage.UNDO},
		{"text": "Lever it until the gap is even", "done": now > Stage.HANG and result != "frame", "now": now == Stage.SHUT or now == Stage.HANG}]
	if result == "frame":
		out.append({"text": "It springs back. The frame is bent", "done": true})
	else:
		out.append({"text": "Do the bolts up", "done": now > Stage.DO_UP, "now": now == Stage.LIFT or now == Stage.DO_UP})
	return out

func tags() -> Array:
	if _moving() or m.walking() or not stage in [Stage.HANG, Stage.LOOK]:
		return []
	var out := []
	for i in 2:
		out.append({"world": _end_at(i), "text": _word(i), "state": "good" if absf(off[i]) <= TOL else "bad" if grab != i else "now"})
	return out

func done() -> bool:
	return stage == Stage.LOOK

## 0 to 1: how even it is.
func care() -> float:
	return clampf(1.0 - worst / TOL * 0.6, 0.0, 1.0)

func view() -> Transform3D:
	return _view_bolts if stage in [Stage.UNDO, Stage.LIFT, Stage.DO_UP] else _view_gap

func turns() -> bool:
	return false

func sway() -> float:
	return 0.5

func end() -> void:
	_lever.visible = false
	_grip.put_down()
	if result == "right":
		car.visible_signs._hang(Transform3D.IDENTITY)
	else:
		car.visible_signs._hang(_before)
	car.set_open("hood", _hood_up)
	m.sound("tool_put")
