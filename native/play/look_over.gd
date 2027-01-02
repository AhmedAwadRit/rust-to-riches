class_name LookOver
extends Node3D
## Looking something over: your eyes go to the right place, your hands do the right thing, and then the rules say what you saw.
## The rules never hear about the camera; `run` only shows. A click or a key skips ahead.

signal passed_key_moment(check: String)

## How much of the time each move was made for it takes. Nobody wants to wait for their own eyes: two to three seconds for each place.
const PACE := {"panels": 0.55, "hood": 0.55, "wheels": 0.4, "cabin": 0.55, "under": 0.5, "ramps": 0.5}

var camera := Camera3D.new()
var busy := false
var _skip := false
var _pace := 1.0
var _car: Car
var _tool: Node3D
var enough := false ## Escape was pressed: no further look after this one
var people: Array = [] ## who stands around: nobody wants to see the world from inside a sweater
var _door := Transform3D.IDENTITY ## the last place outside, before the eyes went into the car: that is the way out again

func _init() -> void:
	camera.fov = 48.0
	camera.near = 0.03
	add_child(camera)

func _ready() -> void: # not in _init, see mech/hands_on.gd
	set_process_unhandled_input(false)

func _unhandled_input(e: InputEvent) -> void:
	if e.is_action_pressed("use") or e.is_action_pressed("interact") or e.is_action_pressed("cancel"):
		_skip = true
		enough = enough or e.is_action_pressed("cancel")
		get_viewport().set_input_as_handled()

## Shows check `id` on this car, starting from where the player's eyes are and going back there.
func run(car: Car, id: String, from: Camera3D) -> void:
	if _car != car or from != camera:
		_door = from.global_transform
	_car = car
	busy = true
	_skip = false
	set_process_unhandled_input(true)
	camera.global_transform = from.global_transform
	camera.fov = from.fov
	camera.make_current()
	_pace = PACE.get(id, 1.0)
	match id:
		"panels": await _panels()
		"hood": await _hood()
		"wheels": await _wheels()
		"cabin": await _cabin()
		"start": await _start()
		"under": await _under(0.0)
		"ramps": await _under(0.55)
		_: await _instrument(id)
	_pace = 1.0
	set_process_unhandled_input(false)
	busy = false

## Back to the player's own eyes.
func done(to: Camera3D) -> void:
	await _go(to.global_transform, 0.5, to.fov)
	to.make_current()

# ---------- moves ----------

func _pose(at: Vector3, look: Vector3) -> Transform3D:
	var a := _car.to_global(at)
	var b := _car.to_global(look)
	var up := Vector3.UP if absf((b - a).normalized().y) < 0.98 else _car.global_basis.z
	return Transform3D(Basis.looking_at(b - a, up), a)

func _go(to: Transform3D, sec: float, fov := 48.0, leaving := false) -> void:
	var here := _car.to_local(camera.global_position)
	var there := _car.to_local(to.origin)
	var half := Vector2(_car.size.x, _car.size.z) * 0.5
	if _in_car(here) and not _in_car(there) and not leaving and not _in_car(_car.to_local(_door.origin)):
		await _go(_door, 0.4, camera.fov, true)
		here = _car.to_local(camera.global_position)
	elif not _in_car(here) and _in_car(there):
		_door = camera.global_transform
	sec *= _pace
	var from := camera.global_transform
	var path: Curve3D = null
	if not _in_car(here) and not _in_car(there):
		var near := people.filter(func(n: Variant) -> bool: return is_instance_valid(n)).map(func(n: Node3D) -> Vector2:
			var p := _car.to_local(n.global_position)
			return Vector2(p.x, p.z))
		var way := around(Vector2(here.x, here.z), Vector2(there.x, there.z), half, near)
		if way.size() > 2:
			path = Curve3D.new()
			for i in way.size():
				var hand := (way[mini(i + 1, way.size() - 1)] - way[maxi(i - 1, 0)]).normalized() * 0.3 if i > 0 and i < way.size() - 1 else Vector2.ZERO
				path.add_point(_car.to_global(Vector3(way[i].x, lerpf(here.y, there.y, i / (way.size() - 1.0)), way[i].y)), _car.global_basis * Vector3(-hand.x, 0, -hand.y), _car.global_basis * Vector3(hand.x, 0, hand.y))
			sec = maxf(sec, path.get_baked_length() / 5.0)
	if Settings.get_value("gameplay", "reduced_motion", false):
		sec = 0.0
	var f0 := camera.fov
	var t := 0.0
	while t < sec and not _skip:
		await get_tree().process_frame
		t += get_process_delta_time()
		var k := smoothstep(0.0, 1.0, clampf(t / sec, 0.0, 1.0))
		camera.global_transform = from.interpolate_with(to, k)
		if path: # round the car, with your eyes on it
			camera.global_position = path.sample_baked(k * path.get_baked_length(), true)
			var at_it := camera.global_transform.looking_at(_car.to_global(Vector3(0, 0.7, 0)))
			camera.global_basis = Basis(camera.global_basis.get_rotation_quaternion().slerp(at_it.basis.get_rotation_quaternion(), sin(PI * k) * 0.85))
		camera.fov = lerpf(f0, fov, k)
	camera.global_transform = to
	camera.fov = fov

func _in_car(p: Vector3) -> bool:
	return absf(p.x) < _car.size.x * 0.5 - 0.05 and absf(p.z) < _car.size.z * 0.5 - 0.05

## The shortest way from a to b that goes round a car (x to the right, y to the back, `half` its size) and not through somebody who stands there.
static func around(a: Vector2, b: Vector2, half: Vector2, near: Array = []) -> PackedVector2Array:
	var corners: Array[Vector2] = []
	for c: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
		corners.append(c * (half + Vector2(0.6, 0.6)))
	var ways: Array = [[]]
	for i in 4:
		ways.append([corners[i]])
		ways.append([corners[i], corners[(i + 1) % 4]])
		ways.append([corners[(i + 1) % 4], corners[i]])
		ways.append([corners[i], corners[(i + 1) % 4], corners[(i + 2) % 4]])
		ways.append([corners[(i + 2) % 4], corners[(i + 1) % 4], corners[i]])
	var best := PackedVector2Array([a, b])
	var least := INF
	var metal := Rect2(-half + Vector2(0.05, 0.05), half * 2.0 - Vector2(0.1, 0.1))
	for w: Array in ways:
		var way := PackedVector2Array([a] + w + [b])
		var cost := 0.0
		for i in way.size() - 1:
			cost += way[i].distance_to(way[i + 1])
			if _crosses(metal, way[i], way[i + 1]):
				cost += 1000.0
			for p: Vector2 in near:
				if Geometry2D.get_closest_point_to_segment(p, way[i], way[i + 1]).distance_to(p) < 0.6:
					cost += 20.0
		if cost < least:
			least = cost
			best = way
	return best

static func _crosses(r: Rect2, a: Vector2, b: Vector2) -> bool:
	if r.has_point(a) or r.has_point(b):
		return true
	var c := [r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)]
	for i in 4:
		if Geometry2D.segment_intersects_segment(a, b, c[i], c[(i + 1) % 4]) != null:
			return true
	return false

func _wait(sec: float) -> void:
	sec *= _pace
	var t := 0.0
	while t < sec and not _skip:
		await get_tree().process_frame
		t += get_process_delta_time()

func _panels() -> void:
	var w := _car.size.x * 0.5
	var l := _car.size.z * 0.5
	# Sight along the side, close to the metal: that is how you see a wavy door. On the side where nobody stands in the way.
	var s := 1.0
	for n: Variant in people:
		if is_instance_valid(n):
			var p := _car.to_local((n as Node3D).global_position)
			if p.x > 0.3 and p.x < w + 1.9 and absf(p.z) < l + 1.7:
				s = -1.0
	await _go(_pose(Vector3(s * (w + 0.5), 1.05, -l - 0.9), Vector3(s * (w - 0.05), 0.85, l * 0.4)), 0.9, 40.0)
	await _go(_pose(Vector3(s * (w + 1.0), 1.15, 0.3), Vector3(s * w * 0.4, 0.8, 0.5)), 1.5, 46.0)
	await _go(_pose(Vector3(s * (w + 0.6), 1.25, l + 0.8), Vector3(-s * w * 0.3, 0.9, l * 0.6)), 1.3, 46.0)

func _hood() -> void:
	var e: Vector3 = _car.spots.engine
	var s := signf(e.z)
	var was := _car.is_open(_car.engine_lid())
	await _go(_pose(Vector3(0.1, 1.45, s * (_car.size.z * 0.5 + 0.75)), Vector3(0, 0.9, e.z)), 0.7)
	if not was:
		_car.set_open(_car.engine_lid(), true)
		await _wait(0.75)
	_car.add_engine()
	await _go(_pose(Vector3(0.25, 1.32, e.z + s * 0.62), e + Vector3(0, 0.22, 0)), 0.8, 44.0)
	await _go(_pose(Vector3(-0.3, 1.25, e.z + s * 0.55), e + Vector3(-0.1, 0.18, 0)), 1.5, 40.0)

func _wheels() -> void:
	var f: Vector3 = _car.spots.wheel_fr
	var r: Vector3 = _car.spots.wheel_rl
	await _go(_pose(f + Vector3(0.85, 0.25, -0.35), f), 0.8, 40.0)
	await _wait(0.7)
	await _go(_pose(f + Vector3(0.55, 0.1, 0.15), f + Vector3(-0.1, 0.02, 0)), 0.8, 36.0)
	# The tread shows from low in front of it: one worn edge is bad alignment.
	await _go(_pose(Vector3(f.x + 0.1, 0.1, f.z - 0.95), Vector3(f.x, f.y * 0.55, f.z - 0.1)), 0.8, 26.0)
	await _wait(0.6)
	await _go(_pose(r + Vector3(-0.95, 0.35, 0.4), r), 1.1, 40.0)
	await _wait(0.4)
	await _go(_pose(Vector3(r.x - 0.1, 0.1, r.z + 0.95), Vector3(r.x, r.y * 0.55, r.z + 0.1)), 0.8, 26.0)
	await _wait(0.6)

func _cabin() -> void:
	_car.set_open("door_l", true)
	var e: Vector3 = _car.spots.eye
	await _go(_pose(Vector3(-_car.size.x * 0.5 - 0.55, 1.2, e.z - 0.15), Vector3(-0.1, 0.65, e.z - 0.4)), 0.8)
	await _go(_pose(e, Vector3(e.x * 0.4, 0.75, _car.spots.dash.z - 0.3)), 0.9, 58.0)
	await _go(_pose(e + Vector3(0.05, 0.02, 0.0), Vector3(e.x, 0.25, _car.spots.dash.z - 0.15)), 1.0, 50.0)

func _start() -> void:
	var e: Vector3 = _car.spots.eye
	if not _in_car(_car.to_local(camera.global_position)): # in by the door
		_car.set_open("door_l", true)
		await _go(_pose(Vector3(-_car.size.x * 0.5 - 0.55, 1.2, e.z - 0.15), Vector3(-0.1, 0.65, e.z - 0.4)), 0.7)
	await _go(_pose(e, _car.spots.dash + Vector3(0, 0.05, -0.1)), 0.6, 52.0)
	if not _car.engine_on:
		_sound("ignition_key")
		await _wait(_car.crank())
		_car.start_engine()
	await _wait(1.0)
	_car.throttle = 0.75
	await _wait(0.7)
	_car.throttle = 0.0
	var x: Vector3 = _car.spots.exhaust
	await _go(_pose(x + Vector3(0.9, 0.75, 1.9), x + Vector3(0, 0.25, 0.4)), 0.01, 46.0)
	_car.throttle = 0.6
	await _wait(0.8)
	_car.throttle = 0.0
	await _wait(1.6)

func _under(lift: float) -> void:
	_car.add_engine()
	_car.from_below = true
	var home := _car.global_position
	if lift > 0.0:
		await _go(_pose(Vector3(-_car.size.x * 0.5 - 1.3, 0.9, -0.6), Vector3(0, 0.4, 0)), 0.6)
		_sound("jack_pump")
		var t := 0.0
		while t < 0.8 and not _skip:
			await get_tree().process_frame
			t += get_process_delta_time()
			_car.global_position.y = home.y + lift * smoothstep(0.0, 1.0, t / 0.8)
		_car.global_position.y = home.y + lift
		await _go(_pose(Vector3(-0.35, -lift + 0.28, -1.75), Vector3(0.05, 0.32, -0.8)), 0.8, 60.0)
		await _go(_pose(Vector3(0.3, -lift + 0.24, 0.4), Vector3(0, 0.3, 1.2)), 2.2, 60.0)
	else:
		var side := -_car.size.x * 0.5 - 0.42
		await _go(_pose(Vector3(side, 0.17, -0.9), Vector3(0.1, 0.2, -0.8)), 0.9, 58.0)
		var rail := _car.model.find_child("part_rail_l", true, false) as MeshInstance3D
		if rail: # past the sill at the frame, where it rots first
			var box := _car.global_transform.affine_inverse() * rail.global_transform * rail.get_aabb()
			await _go(_pose(Vector3(side + 0.17, 0.08, 0.36), Vector3(box.position.x, box.position.y + 0.02, 0.36)), 1.3, 40.0)
			await _wait(0.6)
		await _go(_pose(Vector3(side, 0.15, 0.7), Vector3(0.2, 0.22, 0.9)), 1.2, 58.0)
	if lift > 0.0:
		_car.global_position = home
	_car.from_below = false

func _instrument(id: String) -> void:
	var at: Vector3 = _car.spots.battery if id == "multimeter" else _car.spots.dash if id == "scanner" else _car.spots.engine + Vector3(0, 0.2, 0)
	if id == "scanner":
		await _go(_pose(_car.spots.eye, at + Vector3(0.05, -0.12, -0.05)), 0.8, 44.0)
	else:
		_car.set_open(_car.engine_lid(), true)
		_car.add_engine()
		await _go(_pose(at + Vector3(0.18, 0.55, signf(at.z) * 0.5), at), 0.9, 40.0)
	if id == "stethoscope" and not _car.engine_on:
		_car.start_engine()
	for i in 3:
		await _wait(0.55)
		_sound("tool_ratchet" if id == "compression" else "switch")
	await _wait(0.6)

func _sound(id: String) -> void:
	var s := get_node_or_null("/root/Sfx")
	if s:
		s.call("play", id, camera.global_position)
