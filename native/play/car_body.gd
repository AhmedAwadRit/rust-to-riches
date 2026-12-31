class_name CarBody
extends RigidBody3D
## A car that drives: four wheels on springs, tires that slip, an engine, a clutch and a gearbox.
## What is wrong with the car is felt here. `feel` turns the symptoms from the rules into forces.

signal gear_changed(gear: int, crunch: bool)
signal bumped(strength: float, wheel: String)

const IDS := ["fl", "fr", "rl", "rr"]
const AIR := 1.2

## Defaults describe a small front-wheel-drive hatch. `setup` overwrites them from the car's data file.
var spec := {
	"mass": 780.0, "power_kw": 36.0, "peak_rpm": 5400.0, "torque_nm": 78.0, "torque_rpm": 3000.0, "idle": 850.0, "redline": 6000.0,
	"gears": [3.9, 2.05, 1.35, 0.97, 0.77], "reverse": 3.8, "final": 3.9, "drive": "fwd", "drag_area": 0.66, "com": Vector3(0, 0.42, -0.22),
	"radius": 0.27, "travel": 0.17, "spring_hz": 1.45, "damping": 0.38, "grip": 0.98, "steer": 34.0, "brake_g": 0.92,
	"wheels": {"fl": Vector3(-0.66, 0.27, -1.18), "fr": Vector3(0.66, 0.27, -1.18), "rl": Vector3(-0.66, 0.27, 1.18), "rr": Vector3(0.66, 0.27, 1.18)},
}
## 0 is healthy, 1 is as bad as it gets.
var feel := {"power": 0.0, "slip": 0.0, "crunch": 0.0, "judder": 0.0, "pull": 0.0, "pull_side": 1.0, "drift": 0.0, "drift_side": 1.0, "bounce": 0.0, "clonk": 0.0, "hum": 0.0, "hot": 0.0, "bald": 0.0, "misfire": 0.0}

var throttle := 0.0
var brake := 0.0
var steer := 0.0       ## -1 left .. 1 right
var handbrake := 0.0
var engine_on := false
var gear := 0          ## -1 reverse, 0 neutral, 1..n
var rpm := 0.0
var effort := 0.0
var temp := 0.35       ## 0 cold, 0.5 normal, 1 boiling
var speed := 0.0       ## m/s along the car
var shake := 0.0       ## how much the steering wheel trembles right now
var wheels := {}       ## id: {pos, node, press, spin, turn, ground, slip}
var ignore: Array[RID] = []

var _shift := 0.0
var _next := 0
var _clock := 0.0
var _steer := 0.0
var _phase := 0.0
var _still := 0.0      ## seconds it has stood where it stands
var _still_at := Vector3.ZERO
var _still_steer := 0.0

func _init() -> void:
	can_sleep = false
	collision_layer = 0b0010000
	collision_mask = 0b0011001
	center_of_mass_mode = RigidBody3D.CENTER_OF_MASS_MODE_CUSTOM
	for id: String in IDS:
		wheels[id] = {"press": 0.0, "last": 0.0, "spin": 0.0, "turn": 0.0, "ground": false, "slip": 0.0, "node": null}

func setup(data: Dictionary) -> void:
	for k: String in data:
		if spec.has(k):
			spec[k] = data[k]
	mass = spec.mass
	center_of_mass = spec.com
	# Air and tires do the slowing down. Replace, or Godot adds its own default on top.
	linear_damp_mode = RigidBody3D.DAMP_MODE_REPLACE
	angular_damp_mode = RigidBody3D.DAMP_MODE_REPLACE
	linear_damp = 0.0
	angular_damp = 0.05
	for id: String in IDS:
		wheels[id].pos = spec.wheels[id]
	ignore = [get_rid()]

## Symptoms and faults from the rules, as things you can feel. Deterministic: the same car always pulls to the same side.
func set_condition(signs: Array, seed_value: int) -> void:
	var side := 1.0 if seed_value % 2 == 0 else -1.0
	feel.pull_side = side
	feel.drift_side = -side if seed_value % 3 == 0 else side
	for pair: Array in [["power", "downOnPower", 0.4], ["slip", "clutchSlip", 0.65], ["crunch", "crunch", 1.0], ["judder", "judder", 1.0], ["pull", "brakePull", 0.75],
			["drift", "drifts", 1.0], ["bounce", "bouncy", 1.0], ["clonk", "clonk", 1.0], ["hum", "hum", 1.0], ["hot", "hotGauge", 1.0], ["bald", "baldTires", 0.4], ["misfire", "roughIdle", 1.0]]:
		feel[pair[0]] = pair[2] if pair[1] in signs else 0.0

func park(on: bool) -> void:
	freeze_mode = RigidBody3D.FREEZE_MODE_STATIC
	freeze = on
	if on:
		throttle = 0.0
		brake = 0.0
		gear = 0 # left in first, its engine would never get past 2,100
		_next = 0
		_shift = 0.0
		linear_velocity = Vector3.ZERO
		angular_velocity = Vector3.ZERO
		speed = 0.0

func start_engine() -> void:
	engine_on = true
	rpm = spec.idle * 1.3

func stop_engine() -> void:
	engine_on = false

func torque_at(r: float) -> float:
	var t: float = spec.torque_nm
	var peak: float = spec.power_kw * 9549.0 / spec.peak_rpm
	if r < spec.torque_rpm:
		return t * lerpf(0.62, 1.0, clampf(r / spec.torque_rpm, 0.0, 1.0))
	if r < spec.peak_rpm:
		return lerpf(t, peak, (r - spec.torque_rpm) / (spec.peak_rpm - spec.torque_rpm))
	return peak * clampf(1.0 - (r - spec.peak_rpm) / (spec.redline * 1.08 - spec.peak_rpm), 0.0, 1.0)

func ratio(g: int) -> float:
	return 0.0 if g == 0 else -spec.reverse * spec.final if g < 0 else spec.gears[g - 1] * spec.final

func shift_to(g: int) -> void:
	if g == gear or _shift > 0.0:
		return
	_next = clampi(g, -1, spec.gears.size())
	_shift = 0.34

func _physics_process(dt: float) -> void:
	_steer = move_toward(_steer, steer * lerpf(1.0, 0.32, clampf(absf(speed) / 28.0, 0.0, 1.0)), dt * 2.6)
	_engine(dt)
	if freeze:
		return
	if _still > 1.0:
		if sleeping and _held() and absf(_steer - _still_steer) < 0.004 and global_position.distance_squared_to(_still_at) < 0.0001:
			return
		_still = 0.0
		can_sleep = false
		sleeping = false
	_clock += dt
	var fwd := -global_basis.z
	speed = linear_velocity.dot(fwd)
	apply_central_force(-linear_velocity * linear_velocity.length() * 0.5 * AIR * spec.drag_area)
	var grounded := 0
	for id: String in IDS:
		if _wheel(id, dt):
			grounded += 1
	shake = lerpf(shake, clampf(feel.judder * brake * clampf(absf(speed) / 12.0, 0.0, 1.0), 0.0, 1.0), 1.0 - exp(-10.0 * dt))
	if grounded > 0 and absf(speed) < 0.35 and _held():
		linear_velocity = linear_velocity.lerp(Vector3(0, linear_velocity.y, 0), 0.3)
		angular_velocity *= 0.7
	# A car on its springs always moves by a hair, and then every lamp near it draws its shadows again in every picture. So one that stands comes to rest.
	var rests := grounded > 2 and _held() and linear_velocity.length() < 0.03 and angular_velocity.length() < 0.03 and absf(_steer - _still_steer) < 0.0005
	_still = _still + dt if rests else 0.0
	_still_steer = _steer
	if _still > 1.0:
		_still_at = global_position
		speed = 0.0
		can_sleep = true
		sleeping = true

## Nothing asks it to move.
func _held() -> bool:
	return throttle < 0.02 and (brake > 0.05 or handbrake > 0.05 or gear == 0)

func _engine(dt: float) -> void:
	if _shift > 0.0:
		_shift -= dt
		if _shift <= 0.17 and gear != _next:
			var bad: bool = feel.crunch > 0.0 and _next == 2
			gear = _next
			gear_changed.emit(gear, bad)
	var turning: float = absf(speed) / spec.radius * absf(ratio(gear)) * 60.0 / TAU
	if not engine_on:
		rpm = move_toward(rpm, 0.0, dt * 2600.0)
		effort = 0.0
		return
	var rough: float = feel.misfire * sin(_clock * 31.0) * sin(_clock * 12.7) * 90.0
	var free := lerpf(spec.idle + rough, spec.redline * 0.94, throttle)
	if gear == 0 or _shift > 0.0:
		rpm = lerpf(rpm, free if _shift <= 0.0 else maxf(turning, spec.idle), 1.0 - exp(-4.5 * dt))
	else:
		# The clutch slips while pulling away, and all the time when it is worn and you ask for power.
		var bite := maxf(turning, lerpf(spec.idle, 2100.0, throttle))
		if feel.slip > 0.0 and throttle > 0.55:
			bite = maxf(bite, lerpf(turning, minf(turning * 1.7 + 900.0, spec.redline), feel.slip * (throttle - 0.55) / 0.45))
		rpm = lerpf(rpm, bite + rough, 1.0 - exp(-14.0 * dt))
	effort = throttle * (1.0 - _shift)
	temp = move_toward(temp, lerpf(0.5, 1.0, feel.hot * clampf(0.35 + effort, 0.0, 1.0)), dt * (0.012 + 0.05 * feel.hot * (0.3 + effort)))
	if _shift <= 0.0 and gear > 0:
		var top: int = spec.gears.size()
		# In shares of what this engine turns, not in rpm: a V8 is done where a small four has only woken up.
		var peak: float = spec.peak_rpm
		if rpm > peak * lerpf(0.48, 0.99, throttle) and gear < top and turning > peak * 0.31:
			shift_to(gear + 1)
		elif gear > 1 and turning * spec.gears[gear - 2] / spec.gears[gear - 1] < peak * lerpf(0.4, 0.86, throttle): # only if the lower gear has room above
			shift_to(gear - 1)

func _wheel(id: String, dt: float) -> bool:
	var w: Dictionary = wheels[id]
	var front := id.begins_with("f")
	var left := id.ends_with("l")
	var up := global_basis.y
	var rest: float = spec.travel
	var top: Vector3 = global_transform * (w.pos + Vector3.UP * (rest * 0.5))
	var q := PhysicsRayQueryParameters3D.create(top + up * 0.12, top - up * (rest + spec.radius), 0b1001, ignore)
	var hit := get_world_3d().direct_space_state.intersect_ray(q)
	if hit.is_empty():
		w.ground = false
		w.press = move_toward(w.press, 0.0, dt * 2.0)
		w.spin = lerpf(w.spin, speed / spec.radius, dt)
		_show(id, dt)
		return false
	var press := clampf(rest - ((top - hit.position).dot(up) - spec.radius), 0.0, rest + 0.05)
	var corner: float = spec.mass * 0.25
	var k: float = corner * pow(TAU * spec.spring_hz, 2.0)
	var c: float = 2.0 * spec.damping * sqrt(k * corner) * lerpf(1.0, 0.12, feel.bounce)
	var rate: float = (press - w.press) / dt if w.ground else 0.0
	var anti: float = (press - wheels[id.left(1) + ("r" if left else "l")].press) * k * 0.35
	# Sag puts the car at its drawn height when it stands still.
	var force := maxf(0.0, k * (press - rest * 0.5) + corner * 9.81 + c * rate + anti)
	if press > rest:
		force += (press - rest) * k * 12.0
	if absf(rate) > 0.75:
		bumped.emit(clampf(absf(rate) / 3.0, 0.0, 1.0), id)
	w.press = press
	w.ground = true

	var n: Vector3 = hit.normal
	var angle: float = -_steer * deg_to_rad(spec.steer) if front else 0.0
	if front:
		angle += -feel.drift * feel.drift_side * 0.004
		angle += feel.judder * brake * clampf(speed / 15.0, 0.0, 1.0) * sin(_clock * 74.0) * 0.012
	var dir := (global_basis * Basis(Vector3.UP, angle)) * Vector3.FORWARD
	dir = (dir - n * dir.dot(n)).normalized()
	var side := dir.cross(n).normalized()
	var at: Vector3 = hit.position - global_position
	var v := linear_velocity + angular_velocity.cross(at - global_basis * center_of_mass)
	var along := v.dot(dir)
	var across := v.dot(side)

	var driven: bool = spec.drive == "awd" or (spec.drive == "fwd") == front
	var push := 0.0
	if engine_on and driven and gear != 0 and _shift <= 0.0:
		var t: float = torque_at(rpm) * throttle * (1.0 - feel.power) * (1.0 - feel.slip * 0.55 * throttle)
		if feel.misfire > 0.0 and sin(_clock * 23.0) > 0.7:
			t *= 0.5
		t -= (1.0 - throttle) * spec.torque_nm * 0.22 * clampf(rpm / spec.redline, 0.0, 1.0) * signf(speed)
		var pulling := 4.0 if spec.drive == "awd" else 2.0
		push = t * ratio(gear) * 0.9 / spec.radius / pulling
		# Engine, gears and wheels have to be spun up as well. In first gear that is as if the car weighed half as much again; at a steady speed it is nothing.
		var air: float = 0.5 * AIR * spec.drag_area * speed * speed / pulling
		if absf(push) > air:
			push = signf(push) * (air + (absf(push) - air) / (1.04 + 0.0025 * ratio(gear) * ratio(gear)))
	var stop: float = brake * spec.brake_g * spec.mass * 9.81 * (0.33 if front else 0.17)
	if front and feel.pull > 0.0:
		stop *= 1.0 + feel.pull * 0.45 * (1.0 if left == (feel.pull_side < 0.0) else -1.0)
	if not front:
		stop += handbrake * spec.mass * 9.81 * 0.24
	stop += force * 0.013 # rolling resistance
	push -= stop * clampf(along / 0.4, -1.0, 1.0)

	var grip: float = spec.grip * lerpf(1.0, 0.62, feel.bald) * force * float(hit.collider.get_meta("grip", 1.0))
	var slide := atan2(across, maxf(absf(along), 1.2))
	var hold := -grip * sin(1.45 * atan(9.5 * slide))
	# Never more than stops the sideways motion in one step, or a standing car shakes itself apart.
	hold = clampf(hold, -absf(across) * corner * 0.45 / dt, absf(across) * corner * 0.45 / dt)
	var total := Vector2(push, hold)
	w.slip = clampf(total.length() / maxf(grip, 1.0) - 0.92, 0.0, 1.0)
	total = total.limit_length(grip)
	apply_force(n * force + dir * total.x + side * total.y, at)
	w.spin = along / spec.radius if stop < grip or absf(along) < 0.5 else along / spec.radius * 0.15
	_show(id, dt)
	return true

func _show(id: String, dt: float) -> void:
	var w: Dictionary = wheels[id]
	w.turn = fmod(w.turn + w.spin * dt, TAU)
	if w.node:
		var n: Node3D = w.node
		n.position = w.pos + Vector3.UP * (w.press - spec.travel * 0.5)
		n.basis = Basis(Vector3.UP, -_steer * deg_to_rad(spec.steer) if id.begins_with("f") else 0.0) * Basis(Vector3.RIGHT, -w.turn)
