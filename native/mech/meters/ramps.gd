extends MeterJob
## Four ramps, the car rolled up on them, and you on the creeper with a flashlight. Four places, a handful of things to put the light on.
## You see what is wrong and what is sound; both are worth the ride.

const HIGH := 0.50
const RUN := 1.30       ## how far back the car starts
const SOLID := 1 | 1 << 1 | 1 << 4 ## walls, things to use, other cars
const LOOK := 0.42      ## seconds of light until you have seen a thing
const LIST := 450.0     ## of the picture's 1920, from the right: the HUD's checklist and a little air

## place: [eye, target] in the car's own space, eye heights over the floor. In front you look across to the right side, where rail, arm and fender
## of Readings.UNDER are: from there one look takes in all four.
const POSES := {"front": [Vector3(-0.30, 0.19, -0.62), Vector3(0.02, 0.36, -1.42)], "engine": [Vector3(-0.42, 0.19, -0.42), Vector3(-0.02, 0.30, -1.22)],
	"middle": [Vector3(0.36, 0.19, 0.95), Vector3(-0.08, 0.20, 0.10)], "rear": [Vector3(0.10, 0.20, 0.42), Vector3(-0.42, 0.42, 1.22)]}

var places: Array = Readings.UNDER.keys()
var here := 0
var _leaving := false      ## it comes down again: a button that is still held must not send it back up
var _settle := 0
var up := 0.0           ## 0 on the floor behind the ramps, 1 on top
var points := {}        ## place: [{id, at, kind, text, faults}]
var seen := {}          ## "place/id": true
var on := ""
var _t := 0.0
var _pause := 0.0
var _home := Transform3D.IDENTITY
var _ramps: Array[Node3D] = []
var _light := SpotLight3D.new()
var _beam := Vector3.ZERO
var _rolled := 0.0
var _presses := {}
var _creak := 0.0
var _below_was := false
var _last_view := Transform3D.IDENTITY
var _back := 0.0        ## you lie this much further away than POSES say
var _watch := Transform3D.IDENTITY ## where you stand while it rolls up

func begin() -> void:
	_home = car.global_transform
	_watch = _from_the_side()
	car.add_engine()
	_below_was = car.from_below
	car.from_below = true # or the engine is not drawn: the hood is shut
	for id: String in CarBody.IDS:
		_presses[id] = [car.wheels[id].press, car.wheels[id].turn]
		car.wheels[id].press = car.spec.travel * 0.5
	_make_ramps()
	_light.light_energy = 0.0
	_light.light_color = Color("fff3dc")
	_light.spot_range = 4.5
	_light.spot_angle = 24.0
	_light.spot_angle_attenuation = 0.8
	_light.spot_attenuation = 1.2
	_light.shadow_enabled = true
	_light.shadow_bias = 0.02
	add(_light)
	# Back it off first, then push the ramps under where it stood.
	await _roll(0.0, RUN, 0.9)
	m.sound("part_down_heavy", car.global_position)
	var t := 0.0
	while t < 0.45 and not m._away:
		await m.get_tree().process_frame
		t += m.get_process_delta_time()
		for n in _ramps:
			n.position.x = lerpf(n.get_meta("x") + signf(n.get_meta("x")) * 0.7, n.get_meta("x"), smoothstep(0.0, 1.0, t / 0.45))
	for n in _ramps:
		n.position.x = n.get_meta("x")
	for p: String in places:
		points[p] = []
	ready = true

func _roll(from: float, to: float, sec: float) -> void:
	var t := 0.0
	while t < sec and not m._away:
		await m.get_tree().process_frame
		t += m.get_process_delta_time()
		_stand(lerpf(from, to, smoothstep(0.0, 1.0, t / sec)), 0.0)

## Puts the car `back` meters behind its place, at the height the ramps give it there.
func _stand(back: float, high: float) -> void:
	var d := _rolled - back
	_rolled = back
	car.global_transform = Transform3D(_home.basis, _home.origin + _home.basis.z * back + Vector3.UP * high)
	for id: String in CarBody.IDS:
		car.wheels[id].turn += d / car.spec.radius
		car._show(id, 0.0)

func _make_ramps() -> void:
	var root := add(Node3D.new()) as Node3D
	root.global_transform = _home
	var steel := mat("c2902b", 0.35, 0.5)
	var dark := mat("2b2f33", 0.6, 0.5)
	for id: String in CarBody.IDS:
		var w: Vector3 = car.spots["wheel_" + id]
		var n := Node3D.new()
		root.add_child(n)
		n.position = Vector3(w.x + signf(w.x) * 0.7, 0, w.z)
		n.set_meta("x", w.x)
		_ramps.append(n)
		var a := 0.20
		var foot := RUN - 0.12
		var b := MechShapes.new()
		var d := MechShapes.new()
		for x: float in [-0.125, 0.125]: # two side plates and what the tire runs on
			b.to(Vector3(x, 0, 0), Vector3(0, 0, 90)).prism([Vector2(0, -a - 0.10), Vector2(HIGH + 0.05, -a - 0.08), Vector2(HIGH + 0.05, -a - 0.03), Vector2(HIGH, -a), Vector2(HIGH, a), Vector2(0.012, foot), Vector2(0, foot)], -0.004, 0.004, 0.001)
			for z: float in [-0.22, 0.10]:
				d.to(Vector3(x * 0.88, 0.0, z)).block(Vector3(0.03, HIGH - 0.02, 0.03), 0.002, 0.003)
		var slope := Vector2(foot - a, -HIGH + 0.012)
		var steps := 12
		for i in steps:
			var t := (i + 0.5) / steps
			d.to(Vector3(0, HIGH - 0.010 + slope.y * t, a + slope.x * t), Vector3(rad_to_deg(-atan2(slope.y, slope.x)), 0, 0)).block(Vector3(0.245, 0.010, slope.length() / steps * 0.62), 0.0015, 0.002)
		for i in 4:
			d.to(Vector3(0, HIGH - 0.010, -a + 0.05 + i * 0.10)).block(Vector3(0.245, 0.010, 0.062), 0.0015, 0.002)
		shape(n, b, steel)
		shape(n, d, dark)

## The height of the ramp under a wheel that is `back` meters short of its place. Rounded at both ends, as a tire rounds it.
static func height(back: float) -> float:
	return HIGH * smoothstep(1.24, 0.16, back)

func _place() -> String:
	return places[here]

## Finds the things to put the light on. POSES fit the Pico: where they do not all come into the picture, you lie further back, up to an arm's length or two.
func _find(place: String) -> void:
	for step: float in [0.0, 0.15, 0.3, 0.45, 0.6, 0.75, 0.9, 0.0]:
		_back = step
		points[place] = _look_for(place)
		var p := _pose(place)
		if _facing(Transform3D(Basis.looking_at(car.to_global(p[1]) - _eye(place), Vector3.UP), _eye(place)), points[place])[1]:
			break
	for p: Dictionary in points[place]:
		if p.kind:
			_mark(p)

func _look_for(place: String) -> Array:
	var out := []
	for p in r.under(place):
		p.node = _there(p.nodes)
		var n: Node3D = car.find(p.node) if p.node else null
		var at := car.to_global(_pose(place)[1])
		if n is MeshInstance3D:
			var b := n.global_transform * (n as MeshInstance3D).get_aabb()
			# A long rail is looked at where you are, not in its middle.
			var to := at
			at = b.get_center()
			for i: int in [0, 2]:
				if b.size[i] > 0.5:
					at[i] = clampf(to[i], b.position[i] + 0.08, b.end[i] - 0.08)
			at.y = b.position.y + 0.004
		elif car.engine and car.engine.part_nodes.has(p.node) and car.asm.is_on(p.node):
			at = _skin(p.node, _eye(place))
		p.at = at
		out.append(p)
	return out

## The first of these things that this car or its engine has. "": none of them.
func _there(names: Array) -> String:
	for id: String in names:
		if car.find(id) is MeshInstance3D or car.engine and car.engine.part_nodes.has(id) and car.asm.is_on(id):
			return id
	return ""

## POSES were measured on the Pico. Another car has its axles somewhere else, and maybe its engine at the back.
func _pose(place: String) -> Array:
	var p := _usual_pose(place)
	return [p[0] - Vector3(0, 0, signf(p[1].z - p[0].z) * _back), p[1]]

func _usual_pose(place: String) -> Array:
	var p: Array = POSES[place]
	if place == "engine" and m._front() > 0.0:
		var z: float = car.spots.engine.z
		return [Vector3(p[0].x, p[0].y, z - 0.80), Vector3(p[1].x, p[1].y, z)]
	var far: float = car.spots.wheel_fl.z / -1.18 if place in ["front", "engine"] else car.spots.wheel_rl.z / 1.18
	if place == "middle": # with the engine in the tail the exhaust hangs behind where you lie: then you look in under the rear bumper
		var pipe := car.find("part_exhaust_mid") as MeshInstance3D
		var box: AABB = car.global_transform.affine_inverse() * pipe.global_transform * pipe.get_aabb() if pipe else AABB()
		if pipe and box.get_center().z > p[0].z * far:
			return [Vector3(p[0].x, p[0].y, maxf(box.end.z, Lifting.size_of(car).z * 0.5) + 0.45), Vector3(lerpf(p[1].x, box.get_center().x, 0.5), box.position.y, box.get_center().z)]
	return [Vector3(p[0].x, p[0].y, p[0].z * far), Vector3(p[1].x, p[1].y, p[1].z * far)]

func _eye(place: String) -> Vector3:
	return car.to_global(_pose(place)[0] - Vector3(0, HIGH, 0))

## A place on the metal you can see of an engine part from where you lie. For one that sits inside (the clutch), what covers it.
func _skin(part: String, eye: Vector3) -> Vector3:
	var v := car.engine
	var mid := v.part_center(part)
	var box: AABB = v._box[part]
	var spots := [mid]
	for i in 8:
		spots.append(v.part_nodes[part].global_transform * (box.get_center() + (box.get_endpoint(i) - box.get_center()) * 0.55))
	var cover := mid - Vector3.UP * v.part_radius(part) * 0.35
	for i in spots.size():
		var hit := v._ray(eye, (spots[i] as Vector3) + ((spots[i] as Vector3) - eye).normalized() * 0.25)
		if hit.is_empty():
			continue
		if hit.collider.get_meta("part", "") == part:
			return hit.position
		if i == 0 and (hit.position as Vector3).distance_to(mid) < 0.25:
			cover = hit.position
	return cover

func _mark(p: Dictionary) -> void:
	var t := MechMarks.textures(p.kind, int(r.roll("mark:" + p.id) * 4.0))
	var d := Decal.new()
	d.texture_albedo = t.albedo
	d.texture_orm = t.orm
	d.size = Vector3(0.17, 0.16, 0.17)
	d.upper_fade = 0.2
	d.lower_fade = 0.2
	add(d)
	# It is thrown up from below and from where you lie.
	var e := _eye(_place())
	var y := (e - (p.at as Vector3)).normalized()
	var x := y.cross(Vector3.FORWARD).normalized()
	d.global_transform = Transform3D(Basis(x, y, x.cross(y)), p.at)

func _open() -> Array:
	return points.get(_place(), []).filter(func(p: Dictionary) -> bool: return not seen.has(_place() + "/" + p.id))

func next() -> Dictionary:
	if _leaving:
		return {}
	if up < 1.0:
		return {"id": "roll", "hold": {"use": true}, "prompt": {"action": "use", "verb": "roll", "name": "it up the ramps", "hold": 1.0}}
	var o := _open()
	if o:
		var v := view()
		var near := o.filter(func(p: Dictionary) -> bool: return _in_picture(v, p))
		o = near if near else o
		return {"id": o[0].id, "at": o[0].at, "hold": {}, "prompt": {"action": "use", "how": "Put the light on it"}}
	return {}

func tick(dt: float) -> void:
	if _leaving:
		return
	if _settle > 0:
		_settle -= 1
		if _settle == 0:
			_find(_place())
			m.sound("switch")
		return
	if up < 1.0:
		var go := maxf(m.squeeze("use"), Input.get_action_strength("move_forward") if not m.auto else 0.0)
		up = minf(1.0, up + dt * go / 2.0)
		_stand(RUN * (1.0 - up), height(RUN * (1.0 - up)))
		_creak -= dt * go
		if _creak < 0.0 and go > 0.0:
			_creak = 0.55
			m.sound("breaker_creak", car.global_position, -12.0, 0.6)
		if up >= 1.0:
			m.sound("handbrake")
			_settle = 3 # the new height has to reach every node before asking where things are
		return
	_light.light_energy = move_toward(_light.light_energy, 7.0, dt * 14.0)
	if m.walking(): # on your back, on the way to the next place
		on = ""
		_t = 0.0
		_shine(dt)
		return
	var o := _open()
	var was := on
	on = m.reach(points[_place()], on)
	_t = _t + dt if on == was and on != "" else 0.0
	var key := _place() + "/" + on
	if on and _t > LOOK and not seen.has(key):
		seen[key] = true
		for p: Dictionary in points[_place()]:
			if p.id == on:
				m.sound("ui_notify" if p.faults else "ui_move", Vector3.INF, -10.0)
				m.read_off.emit("ramps:" + on, p.text)
		_pause = 0.7
	elif o.is_empty() and here < places.size() - 1:
		_pause -= dt
		if _pause < 0.0:
			here += 1
			_last_view = Transform3D.IDENTITY
			_back = 0.0
			on = ""
			_t = 0.0
			_find(_place())
			m.sound("tool_put", m.camera.global_position, -14.0, 0.6)
	_shine(dt)

func _shine(dt: float) -> void:
	var at := m.hand_at(points[_place()], 0.0)
	_beam = at if _beam == Vector3.ZERO else _beam.lerp(at, 1.0 - exp(-14.0 * dt))
	var from := m.camera.global_transform * Vector3(0.10, -0.06, 0.06)
	if from.distance_to(_beam) > 0.05:
		_light.look_at_from_position(from, _beam, Vector3.UP if absf((_beam - from).normalized().y) < 0.97 else Vector3.RIGHT)

func items() -> Array:
	var out := [{"text": "Up on the ramps", "done": up >= 1.0, "now": up < 1.0}]
	for i in places.size():
		var bad := []
		for p: Dictionary in points.get(places[i], []):
			if seen.has(places[i] + "/" + p.id) and p.faults:
				bad.append(p.text)
		out.append({"text": Readings.UNDER[places[i]].name + (": " + ". ".join(bad) if bad else ""), "done": i < here or i == here and up >= 1.0 and points[places[i]] and _open().is_empty(), "now": i == here and up >= 1.0 and not _open().is_empty()})
	return out

func tags() -> Array:
	if up < 1.0:
		return []
	var out := []
	for p: Dictionary in points[_place()]:
		if seen.has(_place() + "/" + p.id):
			out.append({"world": p.at, "text": p.text, "state": "bad" if p.faults else "good"})
		else:
			out.append({"world": p.at, "text": "?", "state": "now"})
	return out

func done() -> bool:
	return up >= 1.0 and here == places.size() - 1 and not points[_place()].is_empty() and _open().is_empty()

## Low beside the front bumper, so that both front wheels come up the ramps towards you. On the side you stand on, unless something is in the way there.
func _from_the_side() -> Transform3D:
	var nose := -Lifting.size_of(car).z * 0.5
	var axle: float = car.spots.wheel_fl.z
	var side := -1.0 if (_home.affine_inverse() * m._from.origin).x < 0.0 else 1.0
	var best := Transform3D.IDENTITY
	var most := -1.0
	for p: Vector3 in [Vector3(1.75, 0.46, nose - 0.95), Vector3(1.55, 0.46, nose - 0.60), Vector3(1.9, 0.55, nose - 0.1), Vector3(1.35, 0.46, nose - 0.35)]:
		for s: float in [side, -side]:
			var eye := _home * Vector3(p.x * s, p.y, p.z)
			var at := _home * Vector3(s * 0.12, 0.44, axle + 0.10)
			var free := _free(eye, [_home * Vector3(s * Lifting.size_of(car).x * 0.5, 0.6, axle), _home * Vector3(0, 0.45, nose - 0.05), _home * Vector3(s * Lifting.size_of(car).x * 0.5, 0.9, 0.4)])
			if free > most + 0.01:
				most = free
				best = Transform3D(Basis.looking_at(at - eye, Vector3.UP), eye)
	return best

## 1: nothing stands between this eye and these points, and nothing is close around it. 0: in the middle of something.
func _free(eye: Vector3, points: Array) -> float:
	var space := m.get_world_3d().direct_space_state
	var ball := PhysicsShapeQueryParameters3D.new()
	ball.shape = SphereShape3D.new()
	(ball.shape as SphereShape3D).radius = 0.28
	ball.transform.origin = eye
	ball.collision_mask = SOLID
	for h: Dictionary in space.intersect_shape(ball, 8):
		if not (h.collider == car or car.is_ancestor_of(h.collider)):
			return 0.0
	var n := 0
	for p: Vector3 in points:
		var q := PhysicsRayQueryParameters3D.create(p, eye, SOLID)
		var out: Array[RID] = []
		var ok := true
		for i in 6: # through what belongs to the car itself
			q.exclude = out
			var h := space.intersect_ray(q)
			if h.is_empty():
				break
			if h.collider == car or car.is_ancestor_of(h.collider):
				out.append(h.rid)
				continue
			ok = false
			break
		n += int(ok)
	return 0.2 + 0.8 * n / points.size()

func via() -> Vector3: # round the bumper and in between the ramps
	if up >= 1.0 and (here > 0 or not seen.is_empty()): # you are under it already
		return Vector3.INF
	return _home * Vector3(0.15 * signf((_home.affine_inverse() * _watch.origin).x), 0.26, -Lifting.size_of(car).z * 0.5 - 0.75)

func view() -> Transform3D:
	if up < 1.0:
		return _watch
	var p := _pose(_place())
	var e := _eye(_place())
	var usual := Transform3D(Basis.looking_at(car.to_global(p[1]) - e, Vector3.UP), e)
	var list: Array = points.get(_place(), [])
	if list.is_empty():
		return usual
	var all := _facing(usual, list)
	if all[1]:
		return all[0]
	# They lie too far apart for one look: stay while something you have not seen is in the picture, then turn to the rest.
	if _last_view == Transform3D.IDENTITY:
		_last_view = usual
	var open := _open()
	if open and not open.any(func(q: Dictionary) -> bool: return _in_picture(_last_view, q)):
		var rest := _facing(usual, open)
		_last_view = rest[0] if rest[1] else _facing(usual, [open[0]])[0]
	return _last_view

## From `from`, turned to where the head has to be so that all these are in the picture. The second value says whether they are.
func _facing(from: Transform3D, these: Array) -> Array:
	var room := _room()
	for i in 12:
		var lo := Vector2.INF
		var hi := -Vector2.INF
		for p: Dictionary in these:
			var a := _aside(from, p.at)
			lo = lo.min(a)
			hi = hi.max(a)
		if room.has_point(lo) and room.has_point(hi):
			return [from, true]
		var mid := (lo + hi) * 0.5 - room.get_center()
		from.basis = Basis.looking_at(from.basis * Basis(Vector3.UP, -mid.x) * Basis(Vector3.RIGHT, mid.y) * Vector3.FORWARD, Vector3.UP)
	return [from, false]

## How far right and up of the middle of the picture a place is, as angles.
static func _aside(from: Transform3D, at: Vector3) -> Vector2:
	var q := from.affine_inverse() * at
	return Vector2(atan2(q.x, -q.z), atan2(q.y, Vector2(q.x, q.z).length()))

## The angles at which the hand still gets there and the eye still sees it: the picture without its margins, and without the strip on the right
## where the checklist hangs.
func _room() -> Rect2:
	var s := m._screen()
	var tall := tan(deg_to_rad(m.fov) * 0.5)
	var wide := tall * s.x / s.y
	var lo := Vector2(-atan(wide * 0.88), -atan(tall * 0.88))
	return Rect2(lo, Vector2(atan(wide * minf(0.88, 1.0 - 2.0 * LIST / s.x)), -lo.y) - lo)

func _in_picture(from: Transform3D, p: Dictionary) -> bool:
	return _room().grow(0.012).has_point(_aside(from, p.at))

func turns() -> bool:
	return false

func end() -> void:
	_leaving = true
	if up >= 1.0 and not m._setting("reduced_motion", false): # out from under it first, then it comes down
		up = 0.999
		var t := 0.0
		while t < 0.1 or m.walking() and t < 2.5:
			await m.get_tree().process_frame
			t += m.get_process_delta_time()
	_light.visible = false
	car.from_below = _below_was
	if not m._setting("reduced_motion", false) and up > 0.0:
		var t := 0.0
		var from := up
		while t < 1.0:
			await m.get_tree().process_frame
			t = minf(1.0, t + m.get_process_delta_time() / 0.9)
			up = 0.999
			_stand(RUN * (1.0 - from * (1.0 - t)), height(RUN * (1.0 - from * (1.0 - t))))
	for n in _ramps:
		n.visible = false
	_stand(0.0, 0.0)
	car.global_transform = _home
	for id: String in _presses:
		car.wheels[id].press = _presses[id][0]
		car.wheels[id].turn = 0.0
		_rest(id)
	m.sound("part_down_medium", car.global_position)

## A car that was only parked has its wheels where the model put them.
func _rest(id: String) -> void:
	var w: Dictionary = car.wheels[id]
	var p: float = w.press
	w.press = car.spec.travel * 0.5
	car._show(id, 0.0)
	w.press = p
