class_name Meters
extends HandsOn
## Measuring by hand. One call does it all and answers true when everything was measured, false when the player put the instrument away early:
##
##   var meters := Meters.new(); add_child(meters)
##   meters.hud.connect(main.hud_call)
##   if await meters.run("multimeter", car, player.cam): the rules may speak
##   meters.done(player.cam)     glides back to the player's eyes
##
## The instrument shows the car's true faults through Readings. Nothing here judges: a job (mech/meters/*.gd) knows what to put where, what the
## needle does and what comes next. The same `next()` that tells a player what to do moves the hands when gameplay/assist is on.
##
## Mouse or either stick moves the hand, `use` puts the thing on (hold), `interact` is the key and the remote starter, `alt` is the other hand,
## `alt` drag or the edge of the screen looks round, `cancel` puts the instrument away.

signal read_off(id: String, text: String) ## a value you have read, for the notebook

const KINDS := ["multimeter", "compression", "stethoscope", "scanner", "ramps"]
const TITLES := {"multimeter": "Multimeter", "compression": "Compression test", "stethoscope": "Stethoscope", "scanner": "Engine analyser", "ramps": "On the ramps"}
const SMALL := 0.4 ## what you hold is this much smaller and nearer, so that it does not stick into a fender
const NEAR := 58.0 ## pixels at 1080p from which the hand finds a place by itself

var held := Node3D.new()     ## what is in your other hand, fixed to your eyes
var car: Car
var r: Readings
var job: MeterJob
var kind := ""
var cursor := Vector2.ZERO   ## where the hand is on the screen, in pixels
var focus := Vector3.ZERO    ## what you look at, in the car's own space
var yaw := 0.0               ## 0 stands in front of the car, degrees, positive on its right
var pitch := 50.0
var dist := 0.85
var fov := 44.0
var steer := true            ## the view follows the next step
var _pose := {}
var _patience := 0.0
var _taps := 0.0

func _init() -> void:
	super()
	camera.add_child(held)
	held.scale = Vector3.ONE * SMALL

static func _job(k: String) -> MeterJob:
	match k:
		"multimeter": return preload("res://mech/meters/multimeter.gd").new()
		"compression": return preload("res://mech/meters/compression.gd").new()
		"stethoscope": return preload("res://mech/meters/stethoscope.gd").new()
		"scanner": return preload("res://mech/meters/analyser.gd").new()
		"ramps": return preload("res://mech/meters/ramps.gd").new()
	return null

## Why this cannot be measured on this car now, or "". Ask before you take the player's hands off.
func refusal(k: String, c: Car) -> String:
	if not k in KINDS:
		return "There is no such instrument."
	if k == "ramps":
		return "It is up on stands already." if c.asm and c.asm.state.get("raised", "") != "" else ""
	c.add_engine()
	if c.asm == null:
		return "You cannot get at the engine."
	if c.asm.state.get("engine_out", false):
		return "The engine is not in the car."
	var need: Dictionary = {"compression": ["cylinder_head", "starter"], "multimeter": ["starter", "alternator"], "stethoscope": ["ignition_leads", "starter"], "scanner": ["ignition_leads", "starter"]}
	for id: String in need[k]:
		if c.asm.parts.has(id) and not c.asm.is_on(id):
			return "Not while the %s is off." % c.asm.name_of(id)
	return ""

func run(k: String, c: Car, from_cam: Camera3D) -> bool:
	if busy:
		return false
	var why := refusal(k, c)
	if why:
		say(why, "warn")
		return false
	kind = k
	car = c
	r = Readings.of(car.car)
	_take_over(from_cam)
	cursor = _screen() * 0.5
	held.position = Vector3(0, -0.35, 0)
	job = _job(k)
	job.m = self
	job.car = car
	job.r = r
	set_process(true)
	set_process_input(true)
	await job.begin()
	lamp.visible = true
	while not _away and not (auto and job.done()):
		await get_tree().process_frame
		if not is_instance_valid(car) or not car.is_inside_tree():
			_away = true
	if auto and job.done():
		await wait(1.4)
	var ok := job.done()
	hud.emit("tags", [[]])
	hud.emit("checklist", [[], ""])
	set_process_input(false)
	if is_instance_valid(car):
		await job.end()
	job.clear()
	set_process(false)
	_hand_back()
	job = null
	return ok

# ---------- hands ----------

func _input(e: InputEvent) -> void:
	if auto:
		if e.is_action_pressed("cancel"):
			_away = true
			get_viewport().set_input_as_handled()
		return
	var mm := e as InputEventMouseMotion
	if mm:
		var d := mm.relative * _screen().y / maxf(1.0, float(get_window().size.y))
		if held_down("alt") and job.turns():
			_turn(d * 0.22)
		else:
			_move_hand(d)
	elif e.is_action_pressed("cancel") or (e is InputEventJoypadButton and (e as InputEventJoypadButton).button_index == JOY_BUTTON_B and e.is_pressed()):
		_away = true
		get_viewport().set_input_as_handled()
	elif e.is_action("use") or e.is_action("alt") or e.is_action("interact") or e.is_action("inspect"):
		get_viewport().set_input_as_handled()

func _move_hand(d: Vector2) -> void:
	if d.length() > 0.5:
		_patience = 1.0
	cursor = (cursor + d).clamp(Vector2(30, 30), _screen() - Vector2(30, 30))

func _turn(d: Vector2) -> void:
	yaw = clampf(yaw - d.x, -100.0, 100.0)
	pitch = clampf(pitch + d.y, 24.0, 82.0)
	_patience = 3.0

## The place the hand is at, out of [{id, at (world)}], or "". Leaves the last one only when you clearly move away.
func reach(list: Array, last := "") -> String:
	var best := ""
	var score := INF
	var u := _screen().y / 1080.0
	for p: Dictionary in list:
		if camera.is_position_behind(p.at):
			continue
		var d := camera.unproject_position(p.at).distance_to(cursor)
		if d < (NEAR * 1.7 if p.id == last else NEAR) * u and d * (0.6 if p.id == last else 1.0) < score:
			score = d
			best = p.id
	return best

## Where the thing in your hand is in the world: over the nearest place, or as deep as the places around it.
func hand_at(list: Array, over := 0.05) -> Vector3:
	var sum := 0.0
	var all := 0.0
	for p: Dictionary in list:
		if camera.is_position_behind(p.at):
			continue
		var d := camera.unproject_position(p.at).distance_squared_to(cursor) + 900.0
		var deep: float = -(camera.global_transform.affine_inverse() * (p.at as Vector3)).z
		sum += deep / (d * d)
		all += 1.0 / (d * d)
	return camera.project_position(cursor, maxf(0.12, (sum / all if all > 0.0 else 0.7) - over))

# ---------- the view ----------

## Looks at a place (world) from where it can be seen: over the front panel and the fenders, with nothing of the engine before it.
func look_at_place(at: Vector3, part := "", want_yaw := 0.0, want_pitch := 52.0, d := 0.8) -> void:
	var v := sight(at, part, want_yaw, want_pitch, d)
	focus = car.to_local(at).lerp(_middle(), 0.25)
	yaw = v.yaw
	pitch = v.pitch
	dist = d

func _middle() -> Vector3:
	return car.spots.engine + Vector3(0, 0.25, 0.1 * _front())

## -1 with the engine in front, 1 with the engine in the back.
func _front() -> float:
	return -1.0 if car.spots.engine.z <= 0.0 else 1.0

func eye(y: float, p: float, d: float, at: Vector3) -> Vector3:
	var a := deg_to_rad(y)
	var b := deg_to_rad(p)
	var s := _front()
	return at + Vector3(sin(a) * cos(b), sin(b), cos(a) * cos(b) * s) * d

## {yaw, pitch, at (world, on the metal), clear}
func sight(at: Vector3, part := "", want_yaw := 0.0, want_pitch := 52.0, d := 0.8) -> Dictionary:
	var here := car.to_local(at)
	var best := {"yaw": want_yaw, "pitch": want_pitch, "at": at, "clear": false}
	var score := INF
	var rim_z := absf((car.spots.radiator as Vector3).z) if car.spots.radiator.z * _front() > 0.0 else car.size.z * 0.44
	var rim_x := car.size.x * 0.37
	for yi in range(-9, 10):
		for pi in range(3, 9):
			var y := yi * 10.0
			var p := pi * 10.0
			var cost := absf(y - want_yaw) * 0.6 + absf(p - want_pitch)
			if cost >= score:
				continue
			var e := eye(y, p, d, here)
			var way := e - here
			if e.y < 0.95: # below the rim of the fenders
				continue
			var blocked := false
			for wall: Array in [[2, rim_z * _front()], [0, rim_x * signf(way.x)]]:
				var i: int = wall[0]
				if absf(way[i]) > 0.001:
					var t: float = (wall[1] - here[i]) / way[i]
					if t > 0.0 and t < 1.0 and (here + way * t).y < 0.78:
						blocked = true
			if blocked:
				continue
			var hit_at := at
			if car.engine:
				var hit := car.engine._ray(car.to_global(e), at + (at - car.to_global(e)).normalized() * 0.02)
				if hit:
					if part == "" and hit.position.distance_to(at) > 0.03 or part != "" and hit.collider.get_meta("part", "") != part:
						continue
					hit_at = hit.position
				elif part != "":
					continue
			score = cost
			best = {"yaw": y, "pitch": p, "at": hit_at, "clear": true}
	return best

func _look(dt: float) -> void:
	var still: bool = _setting("reduced_motion", false)
	if _pose.is_empty() or _blend == 0.0:
		_pose = {"focus": focus, "yaw": yaw, "pitch": pitch, "dist": dist}
	var k := 1.0 if still else 1.0 - exp(-5.0 * dt)
	_pose.focus = (_pose.focus as Vector3).lerp(focus, k)
	for n: String in ["yaw", "pitch", "dist"]:
		_pose[n] = lerpf(_pose[n], get(n), k)
	var goal := job.view()
	if goal == Transform3D.IDENTITY:
		var e := car.to_global(eye(_pose.yaw, _pose.pitch, _pose.dist, _pose.focus))
		goal = Transform3D(Basis.looking_at(car.to_global(_pose.focus) - e, Vector3.UP), e)
	var c := cursor / _screen() - Vector2(0.5, 0.5)
	goal.basis = goal.basis * Basis.from_euler(Vector3(-c.y * 0.07, -c.x * 0.09, 0) * job.sway())
	_fly(goal, fov, dt)

# ---------- every frame ----------

func _process(dt: float) -> void:
	if job == null or not is_instance_valid(car):
		return
	dt = minf(dt, 0.05) # a hitch is not a jump
	var step := job.next() if job.ready else {}
	if auto:
		_ghost.clear()
		if step:
			_play(step, dt)
	else:
		_sticks(step, dt)
	if job.ready:
		job.tick(dt)
	_look(dt)
	held.position = held.position.lerp(Vector3.ZERO if job.ready else Vector3(0, -0.35, 0), 1.0 - exp(-7.0 * dt))
	_remember_keys()
	if job.ready:
		_tell(step)

func _sticks(step: Dictionary, dt: float) -> void:
	_patience = maxf(0.0, _patience - dt)
	var v := Input.get_vector("look_left", "look_right", "look_up", "look_down")
	v += Input.get_vector("move_left", "move_right", "move_forward", "move_back")
	var u := _screen().y / 1080.0
	if v.length() > 0.05:
		if held_down("alt") and job.turns():
			_turn(v * dt * 90.0)
		else:
			_move_hand(v * v.length() * 900.0 * u * dt)
	elif step.has("at") and not camera.is_position_behind(step.at) and _setting_pad():
		var to := camera.unproject_position(step.at) # a stick lets go a little beside the place: the hand finds it
		if cursor.distance_to(to) < NEAR * 2.2 * u:
			cursor = cursor.lerp(to, 1.0 - exp(-6.0 * dt))
	if job.turns(): # the edge of the screen looks further round
		var c := cursor / _screen()
		var e := Vector2(maxf(0.0, c.x - 0.93) - maxf(0.0, 0.07 - c.x), maxf(0.0, c.y - 0.93) - maxf(0.0, 0.07 - c.y))
		if e != Vector2.ZERO:
			yaw = clampf(yaw - e.x * 900.0 * dt, -100.0, 100.0)
			pitch = clampf(pitch - e.y * 700.0 * dt, 24.0, 82.0)
			_patience = 2.0

## The hands do what `next` says.
func _play(step: Dictionary, dt: float) -> void:
	if step.has("at"):
		if camera.is_position_behind(step.at):
			return
		var to := camera.unproject_position(step.at)
		var u := _screen().y / 1080.0
		cursor = cursor.lerp(to, 1.0 - exp(-7.0 * dt)).move_toward(to, 240.0 * u * dt)
		if cursor.distance_to(to) > 24.0 * u or _blend < 1.0:
			return
	_taps += dt
	for a: String in step.get("hold", {}): # "tap": a press, and another one if the first came to nothing
		_ghost[a] = fmod(_taps, 0.45) > 0.12 if step.hold[a] is String else step.hold[a]

func following() -> bool:
	return auto or (steer and _patience <= 0.0)

func _tell(step: Dictionary) -> void:
	var list := job.items()
	var p: Dictionary = step.get("prompt", {})
	if job.done():
		list.append({"text": "Put it away", "done": false, "now": step.is_empty(), "how": _words({"action": "cancel", "name": "that is all of it"})})
	for it: Dictionary in list:
		if it.get("now", false) and p and not it.has("how"):
			it.how = p.how if p.has("how") else _words(p)
	_list(list, TITLES[kind])
	hud.emit("tags", [job.tags()])
