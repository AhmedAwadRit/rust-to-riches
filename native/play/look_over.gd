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

func _go(to: Transform3D, sec: float, fov := 48.0) -> void:
	sec *= _pace
	if Settings.get_value("gameplay", "reduced_motion", false):
		sec = 0.0
	var from := camera.global_transform
	var f0 := camera.fov
	var t := 0.0
	while t < sec and not _skip:
		await get_tree().process_frame
		t += get_process_delta_time()
		var k := smoothstep(0.0, 1.0, clampf(t / sec, 0.0, 1.0))
		camera.global_transform = from.interpolate_with(to, k)
		camera.fov = lerpf(f0, fov, k)
	camera.global_transform = to
	camera.fov = fov

func _wait(sec: float) -> void:
	sec *= _pace
	var t := 0.0
	while t < sec and not _skip:
		await get_tree().process_frame
		t += get_process_delta_time()

func _panels() -> void:
	var w := _car.size.x * 0.5
	var l := _car.size.z * 0.5
	# Sight along the side, close to the metal: that is how you see a wavy door.
	await _go(_pose(Vector3(w + 0.5, 1.05, -l - 0.9), Vector3(w - 0.05, 0.85, l * 0.4)), 0.9, 40.0)
	await _go(_pose(Vector3(w + 1.0, 1.15, 0.3), Vector3(w * 0.4, 0.8, 0.5)), 1.5, 46.0)
	await _go(_pose(Vector3(w + 0.6, 1.25, l + 0.8), Vector3(-w * 0.3, 0.9, l * 0.6)), 1.3, 46.0)

func _hood() -> void:
	var e: Vector3 = _car.spots.engine
	var s := signf(e.z)
	var was := _car.is_open(_car.engine_lid())
	if not was:
		await _go(_pose(Vector3(0.1, 1.45, s * (_car.size.z * 0.5 + 0.75)), Vector3(0, 0.9, e.z)), 0.7)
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
