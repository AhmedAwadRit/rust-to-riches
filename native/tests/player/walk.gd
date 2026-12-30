extends SceneTree
## Walks the player through a small obstacle course with real physics: gd.sh --headless -s res://tests/player/walk.gd

var fails := 0
var passes := 0
var p: CharacterBody3D # not `Player`: a script run with -s compiles before the autoloads exist

func _init() -> void:
	_go.call_deferred()

func check(ok: bool, what: String) -> void:
	if ok:
		passes += 1
	else:
		fails += 1
		print("FAIL ", what)

func box(size: Vector3, at: Vector3, layer := 1) -> StaticBody3D:
	var b := StaticBody3D.new()
	var c := CollisionShape3D.new()
	var s := BoxShape3D.new()
	s.size = size
	c.shape = s
	b.add_child(c)
	b.collision_layer = layer
	root.add_child(b)
	b.global_position = at
	return b

func hold(action: String, frames: int) -> void:
	Input.action_press(action)
	for i in frames:
		await physics_frame
	Input.action_release(action)

func rest(frames: int) -> void:
	for i in frames:
		await physics_frame

func _go() -> void:
	box(Vector3(60, 1, 60), Vector3(0, -0.5, 0))
	p = load("res://player/player.tscn").instantiate()
	root.add_child(p)
	p.place(Transform3D(Basis.IDENTITY, Vector3(0, 0.05, 0)))
	await rest(20)
	check(p.is_on_floor(), "stands on the floor")

	await hold("move_forward", 60)
	var d: float = -p.global_position.z
	check(d > 2.2 and d < 2.75, "walks about 2.6 m in a second, got %.2f" % d)
	await rest(20)
	check(Vector2(p.velocity.x, p.velocity.z).length() < 0.05, "stops when you let go")

	# A 17 cm step, then a second one: a curb and a stair.
	box(Vector3(4, 0.17, 6), Vector3(0, 0.085, -7.5))
	box(Vector3(4, 0.34, 4), Vector3(0, 0.17, -8.0))
	await hold("move_forward", 130)
	check(absf(p.global_position.y - 0.34) < 0.03, "climbs two steps, at height %.2f" % p.global_position.y)
	box(Vector3(4, 3, 0.3), Vector3(0, 1.5, -9.6))
	await hold("move_forward", 90)
	check(p.global_position.z > -9.2, "a wall stops you, at %.2f" % p.global_position.z)

	# A beam at 1.3 m: too low to walk under, fine when crouching, and you cannot stand up below it.
	p.place(Transform3D(Basis.IDENTITY, Vector3(10, 0.02, 0)))
	box(Vector3(4, 0.3, 3), Vector3(10, 1.45, -3))
	await rest(10)
	await hold("move_forward", 80)
	check(p.global_position.z > -1.4, "a low beam stops you standing, at %.2f" % p.global_position.z)
	p.crouching = true
	await rest(30)
	await hold("move_forward", 80)
	check(p.global_position.z < -2.0, "you get under it crouching, at %.2f" % p.global_position.z)
	p.crouching = false
	await rest(40)
	check(p.crouching and p._height < 1.25, "you cannot stand up under it")

	# Pick up a part, carry it, put it down.
	p.place(Transform3D(Basis.IDENTITY, Vector3(-10, 0.02, 0)))
	p.crouching = false
	var r := RigidBody3D.new()
	var c := CollisionShape3D.new()
	var s := BoxShape3D.new()
	s.size = Vector3(0.25, 0.2, 0.25)
	c.shape = s
	r.add_child(c)
	r.mass = 5.0
	r.collision_layer = 8
	r.add_to_group("carry")
	r.set_meta("label", "Alternator")
	root.add_child(r)
	box(Vector3(1.4, 0.9, 0.6), Vector3(-10, 0.45, -1.1))
	r.global_position = Vector3(-10, 1.05, -1.0)
	await rest(60)
	check(absf(r.global_position.y - 1.0) < 0.03, "the part rests on the bench, at %.2f" % r.global_position.y)
	p.face(r.global_position)
	await rest(5)
	check(p.looking_at == r, "looking at the part finds it")
	p._use()
	check(p.held == r, "picks it up")
	p.face(p.cam.global_position + Vector3(1, 0.05, 0))
	await rest(60)
	var goal: Vector3 = p.cam.global_position - p.cam.global_basis.z * 0.75
	check(r.global_position.distance_to(goal) < 0.3, "it follows the hands, %.2f m off" % r.global_position.distance_to(goal))
	check(r.linear_velocity.length() < 0.5, "and hangs still, %.2f m/s" % r.linear_velocity.length())
	p.drop()
	await rest(90)
	check(p.held == null and r.global_position.y < 0.3, "falls when you let go, at %.2f" % r.global_position.y)
	r.mass = 80.0
	p.take(r)
	check(p.held == null, "an 80 kg gearbox stays on the floor")
	print("pass %d fail %d" % [passes, fails])
	quit(1 if fails else 0)
