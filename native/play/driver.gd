class_name Driver
extends Node3D
## You, in the driver's seat: pedals, wheel, key, and eyes that can look round.
## It also notices what you put the car through, because that is how a test drive finds things.

signal left(car: Car)
signal did(check: String)        ## floorIt, gears, brakeHard, handsOff, potholes
signal key_turned(on: bool)
signal prompt(info: Dictionary)   ## what the thing you look at does. {}: nothing

const EFFORT := {"floorIt": 3.0, "handsOff": 2.4}

var car: Car
var camera := Camera3D.new()
var mirrors := Mirrors.new()
var controls: SeatControls       ## turn signals, wipers, window. It belongs to the car
var active := false
var may_drive := true            ## false: only sitting in it
var may_leave := Callable()      ## () -> String: why you cannot get out here
var cranking := 0.0
var _yaw := 0.0
var _pitch := 0.0
var _steer := 0.0
var _gas := 0.0
var _brake := 0.0
var _sway := Vector3.ZERO
var _last_v := Vector3.ZERO
var _held := {"floorIt": 0.0, "handsOff": 0.0}
var _gears := 0
var _fast := 0.0
var _bumps := 0
var _bump_clock := 0.0
var _done := {}
var _wheel: Node3D
var _wheel_home := Transform3D.IDENTITY
var _wheel_axis := Vector3.BACK
var _start_after := 0.0
var _catches := true
var _wont := ""                   ## why it does not
var _pulled := false              ## the handbrake, by hand
var _back_from := Transform3D.IDENTITY

func _init() -> void:
	camera.near = 0.04
	camera.far = 1200.0
	add_child(camera)
	add_child(mirrors)
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_INHERIT

func _ready() -> void: # not in _init, see mech/hands_on.gd
	set_process(false)
	set_physics_process(false)
	set_process_unhandled_input(false)

func enter(c: Car) -> void:
	car = c
	if get_parent():
		get_parent().remove_child(self)
	car.add_child(self)
	_ears(car)
	position = car.spots.eye
	rotation = Vector3.ZERO
	_yaw = 0.0
	_pitch = -0.08
	_steer = 0.0
	_done = {}
	_gears = 0
	_bumps = 0
	_held = {"floorIt": 0.0, "handsOff": 0.0}
	camera.fov = Settings.get_value("display", "fov", 60.0)
	camera.make_current()
	active = true
	if not car.bumped.is_connected(_bump):
		car.bumped.connect(_bump)
		car.gear_changed.connect(_gear)
	_find_wheel()
	car._warn_lamps()
	car.from_seat(true)
	controls = SeatControls.on(car)
	controls.enter(self)
	controls.prompt.connect(prompt.emit)
	if Mirrors.wanted():
		mirrors.open(car)
	set_process(true)
	set_physics_process(true)
	set_process_unhandled_input(true)
	if may_drive:
		car.park(false)

func leave() -> void:
	if not active:
		return
	active = false
	if may_drive and not _pulled:
		_sound("handbrake")
	_pulled = false
	set_process(false)
	set_physics_process(false)
	set_process_unhandled_input(false)
	car.throttle = 0.0
	car.brake = 0.0
	car.steer = 0.0
	car.handbrake = 1.0
	car.from_seat(false)
	controls.leave()
	controls.prompt.disconnect(prompt.emit)
	mirrors.shut()
	if _wheel:
		_wheel.transform = _wheel_home
	_ears(null)
	left.emit(car)

## Next to the driver's door, facing the car.
func beside() -> Transform3D:
	var side: Vector3 = car.to_global(Vector3(-car.size.x * 0.5 - 0.62, 0.05, car.spots.eye.z))
	return Transform3D(Basis(Vector3.UP, car.global_rotation.y - PI / 2.0), Vector3(side.x, car.global_position.y + 0.05, side.z))

func wheel_axis() -> Vector3:
	return _wheel_axis

func _find_wheel() -> void:
	_wheel = car.find("part_steering_wheel")
	if _wheel == null:
		return
	_wheel_home = _wheel.transform
	var a: Variant = car.info.get("steering_axis")
	if a is Array:
		_wheel_axis = Vector3(a[0], a[1], a[2]).normalized()
		return
	# The rim is flat: it turns about its thinnest direction.
	var b := AABB()
	for m in Hinge.meshes_of(_wheel):
		b = m.get_aabb() if b.size == Vector3.ZERO else b.merge(m.get_aabb())
	_wheel_axis = Vector3.RIGHT if b.size.x < minf(b.size.y, b.size.z) else Vector3.UP if b.size.y < b.size.z else Vector3.BACK

# ---------- the key ----------

func turn_key() -> void:
	if cranking > 0.0:
		return
	if car.engine_on:
		car.stop_engine()
		key_turned.emit(false)
		return
	var k := car.key()
	_wont = k.why
	_catches = k.how == ""
	if k.how == "stop":
		_tell_why()
		return
	_sound("ignition_key")
	if k.how == "click":
		car.click()
		_tell_why()
		return
	_start_after = car.crank(_catches)
	cranking = 0.001

## Why the engine did not start the last time, or "".
func wont() -> String:
	return _wont

var _ready_for := {}

## Some checks only count from a certain speed on. A little over it to begin with, so that the words do not change back and forth.
func fast_enough(id: String) -> bool:
	var least: float = {"brakeHard": 10.0, "handsOff": 8.5}.get(id, 0.0)
	var v := maxf(absf(car.speed), _fast if id == "brakeHard" and _brake >= 0.7 else 0.0)
	_ready_for[id] = v >= least + (0.0 if _ready_for.get(id, false) else 1.0) if least > 0.0 else true
	return _ready_for[id]

## How far you are with it, 0 to 1.
func part_of(id: String) -> float:
	if _held.has(id):
		return clampf(_held[id] / EFFORT[id], 0.0, 1.0)
	return clampf(_bumps / 3.0, 0.0, 1.0) if id == "potholes" else clampf(_gears / 3.0, 0.0, 1.0) if id == "gears" else 0.0

func _tell_why() -> void:
	var g := get_node_or_null("/root/Game")
	if g:
		g.call("tell", _wont, "bad")

func _bump(strength: float, _w: String) -> void:
	if car.speed > 4.0 and strength > 0.28 and _bump_clock <= 0.0:
		_bumps += 1
		_bump_clock = 0.22
		if "clonk" in car.signs():
			_sound("clonk")
		if _bumps >= 3:
			_tick("potholes")

func _gear(g: int, bad: bool) -> void:
	_sound("gear_crunch" if bad else "gear_shift")
	if g == _gears + 1:
		_gears = g
		if g >= 3:
			_tick("gears")

func _tick(id: String) -> void:
	if not _done.has(id):
		_done[id] = true
		did.emit(id)

func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion and Controls.mouse == Input.MOUSE_MODE_CAPTURED:
		var s: float = 0.0019 * Settings.get_value("controls", "sensitivity", 1.0)
		var up := -1.0 if Settings.get_value("controls", "invert_y", false) else 1.0
		_yaw = clampf(_yaw - e.relative.x * s, -2.5, 2.5)
		_pitch = clampf(_pitch - e.relative.y * s * up, -1.1, 0.8)
	elif e.is_action_pressed("inspect"):
		turn_key()
	elif e.is_action_pressed("flashlight"):
		car.set_lights(not car.lit)
		_sound("switch")
	elif e.is_action_pressed("horn"):
		_sound("horn")
	elif e.is_action_pressed("interact"):
		var why: String = may_leave.call() if may_leave.is_valid() else ""
		if absf(car.speed) > 1.0:
			why = "Stop first"
		if why == "":
			get_viewport().set_input_as_handled() # or you stand at the door, hear the same key and sit down again
			leave()
		else:
			_sound("ui_refuse")
			var g := get_node_or_null("/root/Game")
			if g:
				g.call("tell", why, "warn")

func _physics_process(dt: float) -> void:
	if cranking > 0.0:
		cranking += dt
		car.rpm = 190.0 + sin(cranking * 40.0) * 60.0
		if cranking > _start_after:
			cranking = 0.0
			if _catches:
				car.start_engine()
				key_turned.emit(true)
			else:
				if car.voice:
					car.voice.turn_off()
				car.rpm = 0.0
				_tell_why()
	if not may_drive:
		_gas = move_toward(_gas, Input.get_action_strength("gas"), dt * 3.0)
		car.throttle = _gas
		car.steer = move_toward(car.steer, Input.get_axis("steer_left", "steer_right"), dt * 1.6) # you can turn the wheel standing still
		return
	var on := Input.get_action_strength("gas")
	var off := Input.get_action_strength("brake")
	# Pull back from standing still means reverse, forward means first again.
	if absf(car.speed) < 0.6:
		if off > 0.3 and car.gear >= 0 and _brake < 0.05:
			car.shift_to(-1)
		elif on > 0.2 and car.gear < 1:
			car.shift_to(1)
	if car.gear < 0:
		var t := on
		on = off
		off = t
	_gas = move_toward(_gas, on, dt * (2.4 if on > _gas else 6.0))
	_brake = move_toward(_brake, off, dt * (3.2 if off > _brake else 7.0))
	var want := Input.get_axis("steer_left", "steer_right")
	var quick := lerpf(2.6, 1.3, clampf(absf(car.speed) / 25.0, 0.0, 1.0))
	_steer = move_toward(_steer, want, dt * (quick if absf(want) > absf(_steer) else quick * 1.5))
	car.throttle = _gas
	car.brake = _brake
	car.steer = _steer
	car.handbrake = Input.get_action_strength("handbrake")
	if (car.handbrake > 0.3) != _pulled:
		_pulled = not _pulled
		_sound("handbrake" if _pulled else "handbrake_off")
	_watch(dt, want)

## Did you floor it, brake hard, let go of the wheel?
func _watch(dt: float, want: float) -> void:
	_bump_clock -= dt
	var v := absf(car.speed)
	_held.floorIt = _held.floorIt + dt if _gas > 0.92 and v > 3.0 else 0.0
	if _held.floorIt > EFFORT.floorIt:
		_tick("floorIt")
	_held.handsOff = _held.handsOff + dt if absf(want) < 0.02 and absf(_steer) < 0.03 and v > 8.5 and _brake < 0.05 else 0.0
	if _held.handsOff > EFFORT.handsOff:
		_tick("handsOff")
	if _brake < 0.7:
		_fast = v
	elif _fast > 10.0 and v < 3.5:
		_tick("brakeHard")
		_fast = 0.0

func _process(dt: float) -> void:
	var p := Input.get_vector("look_left", "look_right", "look_up", "look_down")
	if p.length() > 0.01:
		_yaw = clampf(_yaw - p.x * dt * 2.4, -2.5, 2.5)
		_pitch = clampf(_pitch - p.y * dt * 1.8, -1.1, 0.8)
	var calm: bool = Settings.get_value("gameplay", "reduced_motion", false)
	var v := car.linear_velocity
	var g := car.global_basis.inverse() * ((v - _last_v) / maxf(dt, 0.001))
	_last_v = v
	_sway = _sway.lerp((-g * 0.0045).limit_length(0.05), 1.0 - exp(-7.0 * dt))
	var tremble := Vector3.ZERO
	if not calm:
		tremble = Vector3(sin(Time.get_ticks_msec() * 0.09), cos(Time.get_ticks_msec() * 0.071), 0) * car.shake * 0.004
	# Lean toward the window when you look back.
	var lean := smoothstep(1.2, 2.4, absf(_yaw)) * 0.12
	camera.position = (Vector3.ZERO if calm else _sway + tremble) + Vector3(-signf(_yaw) * -lean, 0, 0)
	camera.rotation = Vector3(_pitch, _yaw, 0)
	if _wheel:
		var lock := deg_to_rad(car.info.get("lock_turns", 1.6) * 360.0)
		_wheel.transform = _wheel_home * Transform3D(Basis(_wheel_axis, -car._steer * lock * _wheel_way() + sin(Time.get_ticks_msec() * 0.07) * car.shake * 0.05), Vector3.ZERO)

## Clockwise as the driver sees it, whichever way the axis happens to point.
func _wheel_way() -> float:
	var axis := (_wheel_home.basis * _wheel_axis).normalized()
	return 1.0 if axis.dot(Vector3.BACK) >= 0.0 else -1.0

## The doors of the car you sit in keep the world out.
func _ears(c: Car) -> void:
	var s := get_node_or_null("/root/Sfx") if is_inside_tree() else null
	if s:
		s.call("sit_in", c)

func _sound(id: String) -> void:
	var s := get_node_or_null("/root/Sfx") if is_inside_tree() else null
	if s:
		s.call("play", id, camera.global_position)
