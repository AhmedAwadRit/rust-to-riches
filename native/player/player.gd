class_name Player
extends CharacterBody3D
## First person: walking, running, crouching, steps, looking, reaching, carrying.

signal prompt_changed(info: Dictionary)
signal picked_up(body: RigidBody3D)
signal put_down(body: RigidBody3D)
signal stepped(surface: String, pace: float)

const WALK := 2.6
const RUN := 4.6
const SNEAK := 1.35
const ACCEL := 14.0
const AIR := 3.0
const GRAVITY := 9.81
const STAND := 1.76
const DUCK := 1.02
const EYE := 0.09 # below the top of the head
const STEP := 0.32
const CARRY_MAX := 32.0 # kg, more needs a hoist

@onready var head: Node3D = $Head
@onready var cam: Camera3D = $Head/Camera
@onready var shape: CollisionShape3D = $Shape
@onready var ray: RayCast3D = $Head/Camera/Reach
@onready var hold_at: Marker3D = $Head/Camera/Hold
@onready var torch: SpotLight3D = $Head/Camera/Torch

var enabled := true: set = set_enabled ## false while a screen, the work camera or a car has control
var menu_open := false: ## the toolbox is open: you walk, but you do not look round, use or pick up anything
	set(v):
		menu_open = v
		if v:
			_say({})
var crouching := false
var _run := false ## pressed once. Until you stop
var running := false
var held: RigidBody3D
var looking_at: Node
var hands := MyHands.new()
var _held_basis := Basis.IDENTITY
var _held_layers := [0, 0]
var _height := STAND
var _walked := 0.0
var _stride := 0.0
var _bob := 0.0
var _smooth_y := 0.0
var _last := {}

func _ready() -> void:
	add_to_group("player")
	floor_snap_length = 0.3
	floor_max_angle = deg_to_rad(48)
	cam.fov = Settings.get_value("display", "fov", 60.0)
	Settings.changed.connect(func(s: String, k: String) -> void:
		if s == "display" and (k == "fov" or k == ""):
			cam.fov = Settings.get_value("display", "fov", 60.0))
	ray.target_position = Vector3(0, 0, -Interact.REACH)
	ray.collision_mask = Interact.MASK
	ray.add_exception(self)
	torch.visible = false
	hands.to(cam)

func set_enabled(v: bool) -> void:
	enabled = v
	if not v:
		_say({})
		velocity = Vector3.ZERO

func look(delta: Vector2) -> void:
	rotate_y(-delta.x)
	head.rotation.x = clampf(head.rotation.x - delta.y, deg_to_rad(-86), deg_to_rad(86))

func face(point: Vector3) -> void:
	var d := point - cam.global_position
	rotation.y = atan2(-d.x, -d.z)
	head.rotation.x = clampf(atan2(d.y, Vector2(d.x, d.z).length()), deg_to_rad(-86), deg_to_rad(86))

func place(at: Transform3D) -> void:
	global_position = at.origin
	rotation = Vector3(0, at.basis.get_euler().y, 0)
	head.rotation.x = 0
	velocity = Vector3.ZERO
	reset_physics_interpolation()

func _unhandled_input(e: InputEvent) -> void:
	if not enabled:
		return
	if menu_open and not (e.is_action("crouch") or e.is_action("sprint")):
		return
	if e is InputEventMouseMotion and Controls.mouse == Input.MOUSE_MODE_CAPTURED:
		if held and Input.is_action_pressed("rotate_part"):
			_turn_held(e.relative * 0.008)
			return
		var s: float = 0.0021 * Settings.get_value("controls", "sensitivity", 1.0)
		look(Vector2(e.relative.x, e.relative.y * (-1.0 if Settings.get_value("controls", "invert_y", false) else 1.0)) * s)
	elif e.is_action_pressed("crouch"):
		if Settings.get_value("controls", "crouch_toggle", true):
			crouching = not crouching
	elif e.is_action_pressed("sprint"):
		if e is InputEventJoypadButton or Settings.get_value("controls", "sprint_toggle", false): # nobody keeps a stick pressed in while walking with it
			_run = not _run
	elif e.is_action_pressed("interact"):
		_use()
	elif e.is_action_pressed("alt") and held:
		drop(4.5)
	elif e.is_action_pressed("flashlight"):
		torch.visible = not torch.visible
		_sound("switch")

## As you see it: sideways turns it round, up and down tips it, whichever way you are facing.
func _turn_held(by: Vector2) -> void:
	_held_basis = Basis(Vector3.UP, by.x) * Basis(Vector3.RIGHT, by.y) * _held_basis

func _process(dt: float) -> void:
	if enabled and not menu_open:
		var p := Input.get_vector("look_left", "look_right", "look_up", "look_down")
		if p.length() > 0.01:
			var s: float = 2.7 * dt * Settings.get_value("controls", "pad_sensitivity", 1.0)
			if held and Input.is_action_pressed("rotate_part"):
				_turn_held(p * s)
			else:
				look(Vector2(p.x * absf(p.x) + p.x * 0.35, (p.y * absf(p.y) + p.y * 0.35) * (-1.0 if Settings.get_value("controls", "invert_y", false) else 1.0)) * s)
	# The body steps up in one physics frame. The eyes should not.
	_smooth_y = lerpf(_smooth_y, 0.0, 1.0 - exp(-14.0 * dt))
	var speed := Vector2(velocity.x, velocity.z).length()
	hands.walking = speed / WALK if enabled and is_on_floor() and held == null else 0.0
	_bob = lerpf(_bob, clampf(speed / WALK, 0.0, 1.4) if is_on_floor() else 0.0, 1.0 - exp(-8.0 * dt))
	var amount: float = Settings.get_value("gameplay", "head_bob", 0.5) * _bob
	if Settings.get_value("gameplay", "reduced_motion", false):
		amount = 0.0
	head.position.y = _height - EYE + _smooth_y + sin(_walked * TAU / 1.45) * 0.017 * amount
	cam.position.x = cos(_walked * PI / 1.45) * 0.011 * amount
	cam.rotation.z = lerpf(cam.rotation.z, -Input.get_axis("move_left", "move_right") * 0.004 * amount if enabled else 0.0, 1.0 - exp(-6.0 * dt))

func _physics_process(dt: float) -> void:
	_stand(dt)
	var want := Vector3.ZERO
	if enabled:
		var i := Input.get_vector("move_left", "move_right", "move_forward", "move_back")
		want = (global_basis * Vector3(i.x, 0, i.y)).limit_length(1.0)
		if i.y > -0.3:
			_run = false
		running = (_run or Input.is_action_pressed("sprint")) and not crouching and i.y < -0.3 and (held == null or held.mass < 8.0)
	var pace := SNEAK if crouching else RUN if running else WALK
	if held:
		pace *= clampf(1.0 - held.mass / 60.0, 0.45, 1.0)
	var flat := Vector3(velocity.x, 0, velocity.z).lerp(want * pace, 1.0 - exp(-(ACCEL if is_on_floor() else AIR) * dt))
	velocity = Vector3(flat.x, velocity.y - GRAVITY * dt if not is_on_floor() else -0.1, flat.z)
	var before := global_position
	if not _climb(flat * dt):
		move_and_slide()
	_push()
	_feet(Vector2(global_position.x - before.x, global_position.z - before.z).length())
	_carry(dt)
	_reach()

## Curbs, thresholds, stairs: lift, go forward, set down, if there is something to stand on.
func _climb(motion: Vector3) -> bool:
	if not is_on_floor() or motion.length() < 0.0005 or not test_move(global_transform, motion):
		return false
	var up := KinematicCollision3D.new()
	var lift := Vector3.UP * STEP
	if test_move(global_transform, lift, up):
		lift = up.get_travel()
	var raised := global_transform.translated(lift)
	var ahead := motion.normalized() * maxf(motion.length(), 0.09)
	if test_move(raised, ahead):
		return false
	var down := KinematicCollision3D.new()
	if not test_move(raised.translated(ahead), Vector3.DOWN * (lift.y + 0.02), down) or down.get_normal().angle_to(Vector3.UP) > floor_max_angle:
		return false
	var rise := lift.y - down.get_travel().length()
	if rise < 0.015:
		return false
	global_position += lift + motion + down.get_travel()
	_smooth_y -= rise
	return true

func _stand(dt: float) -> void:
	if enabled and not Settings.get_value("controls", "crouch_toggle", true):
		crouching = Input.is_action_pressed("crouch")
	var goal := DUCK if crouching else STAND
	if goal > _height + 0.01 and test_move(global_transform, Vector3.UP * (goal - _height)):
		goal = _height # something is above you
		crouching = true
	_height = lerpf(_height, goal, 1.0 - exp(-11.0 * dt))
	var c := shape.shape as CapsuleShape3D
	c.height = _height
	shape.position.y = _height / 2.0

func _push() -> void:
	for i in get_slide_collision_count():
		var c := get_slide_collision(i)
		var b := c.get_collider() as RigidBody3D
		if b and b != held:
			b.apply_impulse(-c.get_normal() * minf(2.2, 14.0 / maxf(b.mass, 1.0)) * 0.35, c.get_position() - b.global_position)

func _feet(moved: float) -> void:
	if not is_on_floor() or moved < 0.0005:
		return
	_walked += moved
	_stride += moved
	if _stride > (0.62 if crouching else 1.05 if running else 0.74):
		_stride = 0.0
		var surface := "concrete"
		var q := PhysicsRayQueryParameters3D.create(global_position + Vector3.UP * 0.2, global_position + Vector3.DOWN * 0.3, 1)
		var hit := get_world_3d().direct_space_state.intersect_ray(q)
		if hit:
			surface = hit.collider.get_meta("surface", "concrete")
		var pace := 0.3 if crouching else 1.0 if running else 0.6
		stepped.emit(surface, pace)
		var s := get_node_or_null("/root/Sfx")
		if s:
			s.call("footstep", surface, pace)

# ---------- hands ----------

func _reach() -> void:
	if not enabled or menu_open:
		return
	ray.force_raycast_update()
	var hit := ray.get_collider() as Node
	var n: Node = Interact.owner_of(hit) if hit else null
	looking_at = n
	if held:
		_say({"verb": "Put down", "name": held.get_meta("label", ""), "action": "interact", "detail": "", "hold": 0.0, "blocked": "", "also": [["rotate_part", "Turn it"], ["alt", "Throw"]]})
	elif n:
		var p := Interact.prompt_for(n, self)
		_say({} if p.get("quiet", false) else p) # quiet: it can be used, but there is something better to look at
	elif hit is RigidBody3D and hit.is_in_group("carry"):
		looking_at = hit
		_say({"verb": "Pick up", "name": hit.get_meta("label", ""), "action": "interact", "detail": "", "hold": 0.0, "blocked": "Too heavy to lift" if hit.mass > CARRY_MAX else ""})
	else:
		_say({})

func _say(info: Dictionary) -> void:
	if info.hash() != _last.hash():
		_last = info
		prompt_changed.emit(info)

func _use() -> void:
	if held:
		drop()
	elif looking_at is RigidBody3D and looking_at.is_in_group("carry"):
		take(looking_at)
	elif looking_at:
		if _last.get("blocked", "") != "":
			_sound("ui_refuse")
			return
		hands.act("door" if looking_at is Hinge or "door" in String(looking_at.get_meta("kind", "")) else "press")
		if looking_at.has_meta("act"):
			looking_at.get_meta("act").call()
		elif looking_at.has_method("interact"):
			looking_at.call("interact", self)
		else:
			var g := get_node_or_null("/root/Game")
			if g:
				g.call("used", looking_at, self)

func take(b: RigidBody3D) -> void:
	if held or b.mass > CARRY_MAX:
		return
	held = b
	_held_basis = cam.global_basis.inverse() * b.global_basis
	_held_layers = [b.collision_layer, b.collision_mask]
	b.collision_mask = 0b0010001
	b.gravity_scale = 0.0
	b.angular_damp = 8.0
	b.linear_damp = 4.0
	b.sleeping = false
	add_collision_exception_with(b)
	picked_up.emit(b)
	_sound("part_off", b.global_position)

func drop(speed := 0.0) -> void:
	if held == null:
		return
	var b := held
	held = null
	b.collision_layer = _held_layers[0]
	b.collision_mask = _held_layers[1]
	b.gravity_scale = 1.0
	b.angular_damp = 0.0
	b.linear_damp = 0.0
	b.linear_velocity = velocity * 0.6 - cam.global_basis.z * speed / maxf(1.0, b.mass * 0.35)
	put_down.emit(b)
	get_tree().create_timer(0.4).timeout.connect(func() -> void:
		if is_instance_valid(b):
			remove_collision_exception_with(b))

## A held part is pulled toward the hands, not glued to them, so it bumps into things.
func _carry(dt: float) -> void:
	if held == null:
		return
	if not is_instance_valid(held):
		held = null
		return
	var far := clampf(held.get_meta("reach", 0.75), 0.45, 1.2)
	var goal := cam.global_position - cam.global_basis.z * far - cam.global_basis.y * 0.16
	var gap := goal - held.global_position
	if gap.length() > 1.6:
		drop()
		return
	held.linear_velocity = (gap / dt * 0.22).limit_length(9.0)
	var turn := (cam.global_basis * _held_basis).orthonormalized() * held.global_basis.orthonormalized().inverse()
	var q := turn.get_rotation_quaternion()
	var angle := wrapf(q.get_angle(), -PI, PI)
	held.angular_velocity = (q.get_axis() * angle / dt * 0.2).limit_length(14.0) if absf(angle) > 0.002 else Vector3.ZERO

func _sound(id: String, at := Vector3.INF) -> void:
	var s := get_node_or_null("/root/Sfx")
	if s:
		s.call("play", id, at)
