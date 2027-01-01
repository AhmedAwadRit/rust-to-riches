class_name MeterJob
extends RefCounted
## One instrument at work. Meters owns the camera, the hand and the keys; a job owns the thing itself and knows what comes next.

var m: Meters
var car: Car
var r: Readings
var ready := false
var made: Array[Node] = [] ## nodes to clear away
var _drones := {}         ## sound that goes on: {h: its handle, left: seconds}
var result := ""          ## of work that sets something right: what came of it

func begin() -> void:
	ready = true

## What to do now: {id, at (world), hold: {action: true or 0..1} for the assist, prompt: {action, verb, name, detail}}. {} when nothing is left.
func next() -> Dictionary:
	return {}

## With one button for everything: what one click does. As long as this stays the same the hands go on by themselves.
func beat(_step: Dictionary) -> String:
	return line()

## The line of the list that is being worked on, without its numbers.
func line() -> String:
	for it: Dictionary in items():
		if it.get("now", false):
			return String(it.text).get_slice(":", 0)
	return ""

func tick(_dt: float) -> void:
	pass

## [{text, done, now, how}] for the list at the side.
func items() -> Array:
	return []

func tags() -> Array:
	return []

func done() -> bool:
	return false

func end() -> void:
	pass

## 0 to 1: how well it was done, for work that sets something right.
func care() -> float:
	return 0.6

## A camera of its own, or IDENTITY for the usual look over the engine.
func view() -> Transform3D:
	return Transform3D.IDENTITY

## On the way to a new view of its own: a point (world) to swing round by, so that you do not go through the car. INF: straight there.
func via() -> Vector3:
	return Vector3.INF

## How far a stick moves the hand, 1 as always. Less for work that needs an even pace.
func calm() -> float:
	return 1.0

func turns() -> bool:
	return true

func sway() -> float:
	return 1.0

func add(n: Node, to: Node = null) -> Node:
	(to if to else m).add_child(n)
	made.append(n)
	return n

## A sound that goes on as long as `on` is true, every frame. It takes a moment to die down, so that a hand that slips for a blink is not heard.
func drone(id: String, at: Vector3, on: bool, dt: float) -> void:
	var s := m.get_node_or_null("/root/Sfx")
	if s == null:
		return
	var l: Dictionary = _drones.get_or_add(id, {"h": 0, "left": 0.0})
	l.left = 0.25 if on else l.left - dt
	if l.left > 0.0 and l.h == 0:
		l.h = s.call("loop", id, at)
	elif l.left <= 0.0 and l.h != 0:
		s.call("stop", l.h)
		l.h = 0
	elif l.h != 0:
		s.call("move", l.h, at)

func hush() -> void:
	for id: String in _drones:
		if _drones[id].h != 0:
			m.get_node("/root/Sfx").call("stop", _drones[id].h)
	_drones.clear()

func clear() -> void:
	hush()
	for n in made:
		if is_instance_valid(n):
			n.queue_free()
	made.clear()

# ---------- things most of them need ----------

## The lid over the engine up, engine there, two physics frames so that rays find it.
func open_up() -> void:
	car.add_engine()
	car.set_open(car.engine_lid(), true)
	for i in 2:
		await m.get_tree().physics_frame

## The spot on a part of the engine where you can put something, and how to look at it. Of a part that is there twice, the first you can see.
func place(part: String, yaw := 0.0, pitch := 52.0, d := 0.8, up := 0.0) -> Dictionary:
	var first := {}
	for id: String in car.asm.both(part) if car.asm else []:
		var p := _place_on(id, yaw, pitch, d, up)
		if p.clear and p.there:
			return p
		if first.is_empty() or p.there and not first.there:
			first = p
	return _place_on(part, yaw, pitch, d, up) if first.is_empty() else first

func _place_on(part: String, yaw: float, pitch: float, d: float, up: float) -> Dictionary:
	var at := car.to_global(car.spots.engine + Vector3(0, 0.3, 0))
	var on := car.engine != null and car.engine.part_nodes.has(part) and car.asm.is_on(part)
	if on:
		at = car.engine.part_center(part) + Vector3.UP * up
	var want := _side(at, yaw) if on else _turned(yaw)
	var s := m.sight(at, part if on else "", want, pitch, d)
	if on and not s.clear: # something lies on its middle: an air cleaner, a lead. Another spot of it will do
		var box: AABB = car.engine._box[part]
		var spots_: Array[Vector3] = []
		for i in 8:
			spots_.append(car.engine.part_nodes[part].global_transform * (box.get_center() + (box.get_endpoint(i) - box.get_center()) * 0.7))
		for i in 6:
			spots_.append(car.engine.part_nodes[part].global_transform * (box.get_center() + box.size * 0.45 * [Vector3.RIGHT, Vector3.LEFT, Vector3.UP, Vector3.DOWN, Vector3.BACK, Vector3.FORWARD][i]))
		spots_.sort_custom(func(a: Vector3, b: Vector3) -> bool: return a.y > b.y)
		for q in spots_:
			var t := m.sight(q, part, want, pitch, d)
			if t.clear:
				s = t
				break
	return {"at": s.at, "yaw": s.yaw, "pitch": s.pitch, "dist": d, "clear": s.clear, "part": part, "there": on}

## An engine with two banks has a left and a right side. What sits well off its middle is seen from the side it is on.
func _side(at: Vector3, yaw: float) -> float:
	var off := car.to_local(at).x - (car.spots.engine as Vector3).x
	if car.asm.both("cylinder_head").size() == 2 and absf(car.engine_turn.x.z) > 0.7 and absf(off) > 0.10:
		return signf(off) * 75.0
	return _turned(yaw)

## The yaws in here are for an engine that lies across the front. One that lies lengthwise shows the same side somewhere else.
func _turned(yaw: float) -> float:
	var a := deg_to_rad(yaw)
	var d := car.engine_turn * Vector3(sin(a), 0, -cos(a))
	var to := rad_to_deg(atan2(d.x, d.z * m._front()))
	return to if absf(to) <= 91.0 else yaw

## A node of the car itself, seen from above.
func node_place(name: String, fallback: Vector3, yaw := 0.0, pitch := 52.0, d := 0.8) -> Dictionary:
	var n := car.find(name)
	var at := n.global_position if n else car.to_global(fallback)
	return {"at": at, "yaw": yaw, "pitch": minf(pitch, 22.0) if m._low(car.to_local(at)) else pitch, "dist": d, "clear": true}

## A thing at the other end of the car than the engine: a battery under the hood with the engine in the tail.
func elsewhere(at: Vector3) -> bool:
	return car.to_local(at).distance_to(m._middle()) > Meters.APART

## Opens what is over a place that is not under the engine's lid.
func open_over(at: Vector3) -> void:
	if elsewhere(at):
		for id: String in ["hood"] if car.to_local(at).z < 0.0 else ["engine", "trunk", "hatch", "tailgate"]:
			if car.hinges.has(id):
				car.set_open(id, true)
				return

func look(p: Dictionary) -> void:
	if m.following():
		m.focus = m.aim_at(p.at, 0.3)
		m.yaw = p.yaw
		m.pitch = p.pitch
		m.dist = p.dist

func voice() -> Node:
	car._make_voice()
	return car.voice

static func mat(color: String, metal := 0.0, rough := 0.5) -> StandardMaterial3D:
	var m := MechShapes.material(Color(color), metal, rough)
	if metal < 0.05: # plastic, held right under the lamp: no glare
		m.metallic_specular = 0.22
	return m

static func shape(to: Node3D, s: MechShapes, material: Material) -> MeshInstance3D:
	var i := MechShapes.instance(s.commit(material))
	to.add_child(i)
	return i

## A stick you hold: its tip at `tip`, coming from the lower right of the screen like a hand does.
func hold_stick(n: Node3D, tip: Vector3, side := 1.0, steep := 0.75) -> void:
	var c := m.camera.global_basis
	var back := (c.z * steep + c.x * 0.42 * side + c.y * 0.32).normalized()
	var x := back.cross(c.y).normalized()
	n.global_transform = Transform3D(Basis(x, back, x.cross(back)), tip)
