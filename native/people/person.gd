class_name Person
extends CharacterBody3D
## Somebody. set_person(name, look) always makes the same person from the same name; everything else is what they do.
##   pose("crossed")   mood("annoyed")   say(2.5)   look_at_point(p)   watch(node)
##   await walk_to(point, 1.4)   await act("nod")   await look_over("wheel", point)   await stand_up()
## The node itself carries the collision on layer 7: the player looks at it to talk.

signal arrived

const LIST := "res://assets/people/cast.json"   ## {"who": {name: id}, "kin": {look: [id, ...]}}

static var _list := {}

var person_name := ""
var id := ""
var body: Actor
var friend: Node3D            ## the second one, when two come together
var _way: Variant = null
var _pace := 1.4
var _fast := 0.0
var _stuck := 0.0
var _heading: Variant = null  ## which way to turn, radians
var _spin := 0.0
var _seen: Node3D             ## who the eyes follow
var _seen_t := 0.0
var _fresh := true
var _head := Vector3(0, 1.62, 0)
var _wait := 0.0
var _skip := 0

func set_person(name_: String, look: Dictionary) -> void:
	person_name = name_
	name = name_.validate_node_name()
	collision_layer = 1 << 6
	collision_mask = 1
	motion_mode = CharacterBody3D.MOTION_MODE_FLOATING
	var two := name_.split(" and ")
	id = who(two[0], look, two.size() > 1)
	body = Actor.new()
	body.name = "body"
	add_child(body)
	body.bring(id)
	_head = body.face_rest()
	if is_inside_tree():
		body.settle(global_transform)
	var cs := CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = 0.24
	cap.height = clampf(_head.y + 0.12, 1.0, 2.1)
	cs.shape = cap
	cs.position.y = cap.height * 0.5
	add_child(cs)
	if two.size() > 1:
		friend = (get_script() as GDScript).new()
		friend.set_person(two[1], look)
		friend.position = Vector3(-0.68, 0, 0.26)
		friend.rotation.y = deg_to_rad(-16.0)
		add_child(friend)

## The id of the figure that belongs to a name. A name nobody knows gets somebody who fits the look.
static func who(name_: String, look: Dictionary, _two := false) -> String:
	if _list.is_empty():
		_list = JSON.parse_string(FileAccess.get_file_as_string(LIST))
	if _made(_list.who.get(name_, "")):
		return _list.who[name_]
	var some: Array = _list.kin.get(String(look.get("hair", "")), []).filter(_made)
	if some.is_empty():
		some = _list.kin.any.filter(_made)
	return some[absi(hash(name_)) % some.size()] if not some.is_empty() else "rico_valdane"

static func _made(i: String) -> bool:
	return i != "" and ResourceLoader.exists("res://assets/people/cast/%s.res" % i)

func pose(p: String, blend := -1.0) -> void:
	body.pose(p, blend)
	if friend:
		friend.pose({"crossed": "hips", "hips": "crossed", "handshake": "neutral", "pointing": "neutral", "open": "neutral", "neutral": "pockets", "thinking": "crossed"}.get(p, p), blend)

func mood(m: String) -> void:
	body.mood(m)
	if friend:
		friend.mood(m)

func say(sec: float, line := "") -> void:
	body.say(sec)
	if is_inside_tree() and has_node("/root/Sfx"): get_node("/root/Sfx").call("speak", self, sec, line) # a murmur, as long as the mouth moves

func act(what: String, sec := 1.1) -> void:
	await body.act(what, sec)

## Eyes, in the world. Steady: it does not bob with every breath.
func head_point() -> Vector3:
	return global_transform * _head

## Turns to a point and keeps looking at it. The point where the player's eyes are means the player.
func look_at_point(p: Vector3) -> void:
	_seen = null
	body.gaze = p
	var cam := get_viewport().get_camera_3d() if is_inside_tree() else null
	if cam and cam.global_position.distance_to(p) < 0.4:
		_seen = cam
	_turn_to(p)
	if friend:
		friend.look_at_point(p)

## Keeps looking at something that moves; null looks at nothing in particular.
func watch(n: Node3D) -> void:
	_seen = n
	if n == null:
		body.gaze = null

func _turn_to(p: Vector3) -> void:
	var here := global_position if is_inside_tree() else position
	var d := p - here
	if Vector2(d.x, d.z).length() < 0.05:
		return
	var a := atan2(-d.x, -d.z)
	if _fresh:
		if is_inside_tree():
			global_rotation.y = a
		else:
			rotation.y = a
		_heading = null
	else:
		_heading = a

func walk_to(p: Vector3, speed := 1.4) -> void:
	_way = p
	_pace = maxf(speed, 0.2)
	_stuck = 0.0
	if not (body.pose_now in ["neutral", "phone"]):
		body.pose("neutral")
	if friend and friend.body.pose_now != "neutral":
		friend.body.pose("neutral")
	await arrived

func _physics_process(dt: float) -> void:
	if _fresh:
		_fresh = false
		reset_physics_interpolation()
		return
	if _way != null:
		var d: Vector3 = _way - global_position
		var h := Vector3(d.x, 0, d.z)
		var far := h.length()
		if far < 0.025:
			global_position = _way
			_way = null
			_fast = 0.0
			velocity = Vector3.ZERO
			collision_mask = 1
			arrived.emit()
		else:
			var a := atan2(-h.x, -h.z)
			var off := absf(angle_difference(global_rotation.y, a))
			if far > 0.3:
				_heading = a
			var want := minf(_pace, sqrt(2.0 * 1.7 * far) + 0.05) * (clampf(1.15 - off * 0.9, 0.0, 1.0) if far > 0.3 else 1.0)
			_fast = move_toward(_fast, want, dt * (2.2 if want > _fast else 5.0))
			velocity = h / far * minf(_fast, far / dt)
			velocity.y = clampf(d.y / maxf(far, 0.05) * _fast, -2.0, 2.0)
			var was := global_position
			move_and_slide()
			# Something in the way: slide along it for a moment, then go through rather than stand there for ever.
			_stuck = _stuck + dt if was.distance_to(global_position) < _fast * dt * 0.3 and _fast > 0.2 else maxf(0.0, _stuck - dt)
			if _stuck > 1.0:
				collision_mask = 0
	elif _seen and is_instance_valid(_seen):
		# Whoever they talk to walks around: turn along once the neck gets stiff.
		var d := _seen.global_position - global_position
		var off := absf(angle_difference(global_rotation.y, atan2(-d.x, -d.z)))
		_seen_t = _seen_t + dt if off > 0.75 and Vector2(d.x, d.z).length() < 6.0 else 0.0
		if _seen_t > 0.5:
			_turn_to(_seen.global_position)
	if _heading != null:
		var off := angle_difference(global_rotation.y, _heading)
		_spin = move_toward(_spin, clampf(off * 4.5, -3.2, 3.2), dt * 14.0)
		if absf(off) < 0.01 and absf(_spin) < 0.1:
			_heading = null
			_spin = 0.0
		else:
			global_rotation.y += _spin * dt

## Nobody is ever seen with the arms spread, not even when the game stands still while they come.
func _ready() -> void:
	if body:
		body.settle(global_transform)

func _process(dt: float) -> void:
	if body == null:
		return
	var cam := get_viewport().get_camera_3d()
	var far := cam.global_position.distance_to(global_position) if cam else 5.0
	var back := cam != null and (global_position - cam.global_position).dot(-cam.global_basis.z) < -1.0
	var every := 1 if far < 9.0 else (2 if far < 20.0 else 4)
	if back and far > 3.0:
		every = 8
	body.detail = 1.0 if far < 9.0 else 0.0
	body.shadow_from(far)
	_wait += dt
	_skip += 1
	if _skip < every and not _fresh:   # whoever has just come gets a pose at once
		return
	if _seen and is_instance_valid(_seen):
		body.gaze = _seen.global_position
	var at := global_transform if _fresh else get_global_transform_interpolated()
	body.live(_wait, at)
	_wait = 0.0
	_skip = 0
	var h := global_transform.affine_inverse() * body.face_point()
	_head = _head.lerp(h, 1.0 - exp(-dt * every * 5.0))

## From down by a wheel or off a chair back to standing.
func stand_up() -> void:
	body.pose("neutral")
	await get_tree().create_timer(1.2).timeout

## Looks a car over where it stands: "wheel" goes down to it, "window" bends to look in, "panel" knocks on it, anything else just looks.
func look_over(what: String, p: Vector3, sec := 2.2) -> void:
	look_at_point(p)
	var g := get_tree()
	await g.create_timer(0.5).timeout
	match what:
		"wheel":
			body.pose("crouch")
		"window":
			body.pose("bend")
		"panel":
			# What is lower than the hand of a standing person needs a bent back.
			body.pose("bend" if p.y - global_position.y < _head.y * 0.56 else "knock")
			body.touch = p
			await g.create_timer(0.9).timeout
			body.act("knock", 0.9)
		_:
			body.pose("thinking")
	await g.create_timer(sec).timeout
	if what in ["wheel", "window"]:
		await stand_up()
	else:
		body.touch = null
		await stand_up()

## Where this person's hand is, to put something in it or to shake it.
func palm(side := "r") -> Transform3D:
	return body.palm(side)
