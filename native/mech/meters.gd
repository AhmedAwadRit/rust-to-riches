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
const SETTING := ["panel", "align", "weld", "pull"] ## not to measure with: work that sets something right, step by step in the same way
const TITLES := {"panel": "Hang the panel", "align": "Wheel alignment", "weld": "Plate the rail", "pull": "Pull the frame straight", "multimeter": "Multimeter", "compression": "Compression test", "stethoscope": "Stethoscope", "scanner": "Engine analyser", "ramps": "On the ramps"}
const SMALL := 0.4 ## what you hold is this much smaller and nearer, so that it does not stick into a fender
const APART := 1.2 ## meters from the engine: a place this far off is at the other end of the car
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
var stepped := false         ## one click for each step, and the hands know how
var _beat := "-"             ## the step that had its click
var _clicked := -9999        ## when the last click was, in case the eyes were still on the way
var _asking := false         ## waits for a click
var result := ""             ## what came of the last work that sets something right, "" if it was put away early
var care := 0.0              ## and how well it was done, 0 to 1
var _pose := {}
var _patience := 0.0
var _taps := 0.0
var _goal := Transform3D.IDENTITY ## where the eyes should be, without the sway
var _own := false            ## the last view was the job's own
var _leg := {}               ## on the way to a view somewhere else: {from, by, t}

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
		"panel": return preload("res://mech/meters/panel.gd").new()
		"align": return preload("res://mech/meters/align.gd").new()
		"weld": return preload("res://mech/meters/weld.gd").new()
		"pull": return preload("res://mech/meters/pull.gd").new()
	return null

## Why this cannot be measured on this car now, or "". Ask before you take the player's hands off.
func refusal(k: String, c: Car) -> String:
	if not k in KINDS and not k in SETTING:
		return "There is no such instrument."
	if k == "panel":
		return preload("res://mech/meters/panel.gd").refusal(c)
	if k == "align":
		return preload("res://mech/meters/align.gd").refusal(c)
	if k == "weld":
		return preload("res://mech/meters/weld.gd").refusal(c)
	if k == "pull":
		return preload("res://mech/meters/pull.gd").refusal(c)
	if k == "ramps":
		return "It is up on stands already." if c.asm and c.asm.state.get("raised", "") != "" else ""
	c.add_engine()
	if c.asm == null:
		return "You cannot get at the engine."
	if c.asm.state.get("engine_out", false):
		return "The engine is not in the car."
	var need: Dictionary = {"compression": ["cylinder_head", "starter"], "multimeter": ["starter", "alternator"], "stethoscope": ["ignition_leads", "starter"], "scanner": ["ignition_leads", "starter"]}
	for what: String in need[k]:
		for id in c.asm.both(what):
			if not c.asm.is_on(id):
				return c.asm.about(id, "Not while the {name} {is} off.")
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
	stepped = auto and not always_assist
	_beat = "-"
	_clicked = -9999
	_asking = false
	cursor = _screen() * 0.5
	held.position = Vector3(0, -0.12, 0)
	_leg = {}
	_own = false
	_goal = Transform3D.IDENTITY
	job = _job(k)
	job.m = self
	job.car = car
	job.r = r
	set_process(true)
	set_process_input(true)
	await job.begin()
	MyHands.mine(held)
	lamp.visible = true
	var alone := auto or k in SETTING # an instrument you put away yourself, when you have read it. Work that is finished is finished
	while not _away and not (alone and job.done()):
		await get_tree().process_frame
		if not is_instance_valid(car) or not car.is_inside_tree():
			_away = true
	if alone and job.done():
		await wait(1.6)
	var ok := job.done()
	result = job.result if ok else ""
	care = job.care()
	hud.emit("tags", [[]])
	hud.emit("checklist", [[], ""])
	_ask({})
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
		elif ["use", "interact", "inspect", "rotate_part"].any(func(a: String) -> bool: return e.is_action(a)):
			if e.is_pressed() and not e.is_echo():
				_clicked = Time.get_ticks_msec()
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
	pitch = clampf(pitch + d.y, _pitches().x, _pitches().y)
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
	focus = aim_at(at, 0.25)
	yaw = v.yaw
	pitch = v.pitch
	dist = d

func _middle() -> Vector3:
	return car.spots.engine + Vector3(0, 0.25, 0.1 * _front())

## A place is looked at a little towards the middle of the engine, unless it is at the other end of the car.
func aim_at(at: Vector3, share: float) -> Vector3:
	var here := car.to_local(at)
	return here.lerp(_middle(), share) if here.distance_to(_middle()) <= APART else here

## -1 with the engine in front, 1 with the engine in the back.
func _front() -> float:
	return -1.0 if car.spots.engine.z <= 0.0 else 1.0

## The end of the car you stand at to look at this place (in the car's space): the engine's, or the other one.
func _end(at: Vector3) -> float:
	return _front() if at.distance_to(_middle()) <= APART or _front() < 0.0 else signf(at.z + 0.001)

## The engine sits under the rear body: you look in from behind, not from above.
func _low(at: Vector3) -> bool:
	return car.info.get("engine_out", "") == "back" and _end(at) == _front()

func _pitches() -> Vector2:
	return Vector2(4.0, 48.0) if _low(focus) else Vector2(24.0, 82.0)

func eye(y: float, p: float, d: float, at: Vector3) -> Vector3:
	var a := deg_to_rad(y)
	var b := deg_to_rad(p)
	var s := _end(at)
	return at + Vector3(sin(a) * cos(b), sin(b), cos(a) * cos(b) * s) * d

## {yaw, pitch, at (world, on the metal), clear}
func sight(at: Vector3, part := "", want_yaw := 0.0, want_pitch := 52.0, d := 0.8) -> Dictionary:
	var here := car.to_local(at)
	var best := {"yaw": want_yaw, "pitch": want_pitch, "at": at, "clear": false}
	var score := INF
	var end := _end(here)
	var low := _low(here)
	if low:
		want_pitch = minf(want_pitch, 24.0)
	var rim_z := absf((car.spots.radiator as Vector3).z) if car.spots.radiator.z * end > 0.0 else Lifting.size_of(car).z * 0.44
	var rim_x := Lifting.size_of(car).x * 0.37
	for yi in range(-9, 10):
		for pi: int in range(0, 5) if low else range(3, 9):
			var y := yi * 10.0
			var p := pi * 10.0
			var cost := absf(y - want_yaw) * 0.6 + absf(p - want_pitch)
			if cost >= score:
				continue
			var e := eye(y, p, d, here)
			var way := e - here
			if e.y < 0.95 and not low: # below the rim of the fenders
				continue
			if low and (e.y < 0.25 or e.z * end < Lifting.size_of(car).z * 0.5):
				continue
			var blocked := false
			for wall: Array in [[2, rim_z * end], [0, rim_x * signf(way.x)]]:
				if low and wall[0] == 2: # that is where the lid is
					continue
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
	var far: bool = focus.distance_to(_pose.focus) > APART
	if far: # to the other end of the car: round it
		_pose = {"focus": focus, "yaw": yaw, "pitch": pitch, "dist": dist}
		var side := -1.0 if car.to_local(camera.global_position).x < 0.0 else 1.0
		if _blend >= 1.0 and not still:
			_leg = {"from": camera.global_transform, "by": car.to_global(Vector3(side * (Lifting.size_of(car).x * 0.5 + 1.9), 1.5, 0.0)), "past": car.to_global(Vector3(0, 0.8, 0)), "t": 0.0}
	_pose.focus = (_pose.focus as Vector3).lerp(focus, k)
	for n: String in ["yaw", "pitch", "dist"]:
		_pose[n] = lerpf(_pose[n], get(n), k)
	var goal := job.view()
	var own := goal != Transform3D.IDENTITY
	if not own:
		var e := car.to_global(eye(_pose.yaw, _pose.pitch, _pose.dist, _pose.focus))
		goal = Transform3D(Basis.looking_at(car.to_global(_pose.focus) - e, Vector3.UP), e)
	# A view somewhere else is walked to, not cut to.
	var jump := own != _own or own and (goal.origin.distance_to(_goal.origin) > 0.12 or goal.basis.get_rotation_quaternion().angle_to(_goal.basis.get_rotation_quaternion()) > 0.04)
	_own = own
	if jump and _blend >= 1.0 and not still:
		_leg = {"from": camera.global_transform, "by": job.via(), "t": 0.0}
	_goal = goal
	if _leg:
		_leg.t += dt / (2.2 if _leg.has("past") else 1.5 if _leg.by != Vector3.INF else 1.0)
		var x := smoothstep(0.0, 1.0, _leg.t)
		var from: Transform3D = _leg.from
		var on := from.interpolate_with(goal, x)
		if _leg.by != Vector3.INF:
			on.origin = from.origin.lerp(_leg.by, x).lerp((_leg.by as Vector3).lerp(goal.origin, x), x)
		if _leg.has("past"): # and the car stays in sight: turning on the spot would show you the floor
			var ahead := from.origin - from.basis.z * dist
			var there := goal.origin - goal.basis.z * dist
			var look := ahead.lerp(_leg.past, x).lerp((_leg.past as Vector3).lerp(there, x), x)
			on.basis = Basis.looking_at(look - on.origin, Vector3.UP)
		goal = on
		if _leg.t >= 1.0:
			_leg = {}
	var c := cursor / _screen() - Vector2(0.5, 0.5)
	goal.basis = goal.basis * Basis.from_euler(Vector3(-c.y * 0.07, -c.x * 0.09, 0) * job.sway())
	_fly(goal, fov, dt)

## The eyes are on their way: nothing under the hand counts as looked at.
func walking() -> bool:
	return not _leg.is_empty()

# ---------- every frame ----------

func _process(dt: float) -> void:
	if job == null or not is_instance_valid(car):
		return
	dt = minf(dt, 0.1) # a hitch is not a jump. Down to 10 frames a second it still keeps real time
	var step := job.next() if job.ready else {}
	if auto:
		_ghost.clear()
		if step and _may(step):
			_play(step, dt)
	else:
		_sticks(step, dt)
	if job.ready:
		job.tick(dt)
	_look(dt)
	held.position = held.position.lerp(Vector3.ZERO if job.ready else Vector3(0, -0.12, 0), 1.0 - exp(-9.0 * dt))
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
			_move_hand(v * v.length() * 900.0 * job.calm() * u * dt)
	elif step.has("at") and not step.get("drag", false) and not camera.is_position_behind(step.at) and _setting_pad():
		var to := camera.unproject_position(step.at) # a stick lets go a little beside the place: the hand finds it
		if cursor.distance_to(to) < NEAR * 2.2 * u:
			cursor = cursor.lerp(to, 1.0 - exp(-6.0 * dt))
	if job.turns(): # the edge of the screen looks further round
		var c := cursor / _screen()
		var e := Vector2(maxf(0.0, c.x - 0.93) - maxf(0.0, 0.07 - c.x), maxf(0.0, c.y - 0.93) - maxf(0.0, 0.07 - c.y))
		if e != Vector2.ZERO:
			if steer and step.has("at") and _beyond(step.at, e):
				_patience = 0.0 # whoever pushes at the edge the next place lies behind is taken there
			else: # the same way round as with the other hand held down
				yaw = clampf(yaw - e.x * 900.0 * dt, -100.0, 100.0)
				pitch = clampf(pitch + e.y * 700.0 * dt, _pitches().x, _pitches().y)
				_patience = 2.0

## Is this out of the picture on the side the hand pushes at, or behind the eyes?
func _beyond(at: Vector3, e: Vector2) -> bool:
	if camera.is_position_behind(at):
		return true
	var p := camera.unproject_position(at) / _screen()
	return e.x < 0.0 and p.x < 0.02 or e.x > 0.0 and p.x > 0.98 or e.y < 0.0 and p.y < 0.02 or e.y > 0.0 and p.y > 0.98

## The hands do what `next` says. "sweep": the button stays down on the way to the next place. "drag": and the hand has hold of something.
func _play(step: Dictionary, dt: float) -> void:
	if step.has("at"):
		if camera.is_position_behind(step.at):
			return
		var to := camera.unproject_position(step.at)
		var u := _screen().y / 1080.0
		cursor = cursor.lerp(to, 1.0 - exp(-7.0 * dt)).move_toward(to, 240.0 * u * dt).clamp(Vector2(30, 30), _screen() - Vector2(30, 30)) # no further than your own hand
		if cursor.distance_to(to) > 24.0 * u and not step.get("drag", false) and not step.get("sweep", false) or _blend < 1.0 or walking():
			return
	_taps += dt
	for a: String in step.get("hold", {}): # "tap": a press, and another one if the first came to nothing
		_ghost[a] = fmod(_taps, 0.45) > 0.12 if step.hold[a] is String else step.hold[a]

## Has this step had its click? Whoever keeps the button down goes straight on. What needs no hand needs no click.
func _may(step: Dictionary) -> bool:
	if not stepped:
		return true
	var hold: Dictionary = step.get("hold", {})
	if hold.is_empty() and not step.has("at") or step.id == "go":
		_ask({})
		return true
	var now := job.beat(step)
	if now != _beat:
		if _blend < 1.0 or walking():
			_ask({})
			return false
		if Time.get_ticks_msec() - _clicked > 1500 and not Input.is_action_pressed("use"):
			_ask(step)
			return false
		_beat = now
		_clicked = -9999
		sound("ui_move")
	_ask({})
	return true

## "Click here", at the place itself, or in the middle when it is about no place.
func _ask(step: Dictionary) -> void:
	if step.is_empty():
		if _asking:
			_asking = false
			hud.emit("pointer", [{}])
			hud.emit("prompt", [{}])
			hud.emit("crosshair", ["none"])
		return
	_asking = true
	if step.has("at"):
		hud.emit("pointer", [{"world": step.at, "text": "Click here", "color": "blue"}])
	else:
		var p: Dictionary = step.get("prompt", {})
		hud.emit("prompt", [{"action": "use", "verb": Facts.up(p.get("verb", "Go on")), "name": p.get("name", "")}])

func following() -> bool:
	return auto or (steer and _patience <= 0.0)

func _tell(step: Dictionary) -> void:
	var list := job.items()
	var p: Dictionary = step.get("prompt", {})
	if job.done() and not kind in SETTING:
		list.append({"text": "Put it away", "done": false, "now": step.is_empty(), "how": _words({"action": "cancel", "name": "that is all of it"})})
	for it: Dictionary in list:
		if it.get("now", false) and p and not it.has("how"):
			it.how = p.how if p.has("how") else _words(p)
	_list(list, TITLES[kind])
	hud.emit("tags", [job.tags().filter(func(t: Dictionary) -> bool: return not _asking or not step.has("at") or (t.world as Vector3).distance_to(step.at) > 0.05)])
