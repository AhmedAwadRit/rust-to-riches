class_name Hinge
extends StaticBody3D
## A hood, a hatch, a door, a drawer: anything that swings or slides when you use it.
## It rides on the node it moves, so what you see and what your hand hits are the same thing.
## While it moves, your hand leaves it alone: `interact` does nothing until it has come to rest. Code may set it at any time, `set_open` always wins.

signal moved(hinge: Hinge)

enum State { CLOSED, OPENING, OPEN, CLOSING, BLOCKED } ## BLOCKED: you stand in its way and cannot step aside. It goes on when you do, or back if you use it

const BODY := 0.3          ## around you it keeps this much room
const STEP_ASIDE := 1.7     ## meters a second out of the way of a door that swings past you
const STEP_BACK := 3.0     ## meters a second: how fast a door may move you

var node: Node3D
var id := ""
var axis := Vector3.RIGHT
var limit := 1.0      ## radians, or meters when `slides`
var slides := false
var open := false
var at := 0.0         ## 0 shut .. 1 open
var time := 0.7       ## seconds from shut to open
var sound_open := "door_open"
var sound_shut := "door_close"
var blocked := Callable() ## () -> String: why it cannot move now
var state := State.CLOSED
var _wait := 0.0          ## until the hand has got hold of it
var _loud := false        ## the sound of opening is still to come
var _stuck := 0.0          ## seconds since it last got any farther
var _room := AABB()       ## what it takes up, in its own space
var _shut := AABB()
var _home := Transform3D.IDENTITY

static func make(n: Node3D, id_: String, label: String, axis_: Vector3, limit_: float, shapes: Array = []) -> Hinge:
	var h := Hinge.new()
	h.name = "Hinge"
	h.node = n
	h.id = id_
	h.axis = axis_
	h.limit = limit_
	h._home = n.transform
	h.collision_layer = 0b10
	h.collision_mask = 0
	Interact.mark(h, "hinge", label, "Open")
	n.add_child(h)
	if shapes.is_empty():
		for m in meshes_of(n):
			var c := CollisionShape3D.new()
			c.shape = Shapes.hull(m.mesh)
			h.add_child(c)
			c.transform = _seen_from(m, n)
	for s: CollisionShape3D in shapes:
		var t := _seen_from(s, n)
		if s.get_parent():
			s.get_parent().remove_child(s)
		h.add_child(s)
		s.transform = t
	return h

## Where `x` is as `n` sees it. The car is not in the tree yet when its lids are made, so global transforms do not exist.
static func _seen_from(x: Node3D, n: Node3D) -> Transform3D:
	var up := func(k: Node3D) -> Array:
		var a: Array = []
		var p: Node = k
		while p is Node3D:
			a.append(p)
			p = p.get_parent()
		return a
	var above: Array = up.call(n)
	var t := Transform3D.IDENTITY
	var p: Node = x
	while p is Node3D and not above.has(p):
		t = p.transform * t
		p = p.get_parent()
	var down := Transform3D.IDENTITY
	for k: Node3D in above:
		if k == p:
			break
		down = k.transform * down
	return down.affine_inverse() * t

## The meshes that belong to this node, without those of parts that hang on it and can come off.
static func meshes_of(n: Node) -> Array[MeshInstance3D]:
	var out: Array[MeshInstance3D] = []
	if n is MeshInstance3D and n.mesh:
		out.append(n)
	for k in n.get_children():
		if not (k is Hinge) and not k.name.begins_with("col_"):
			out.append_array(meshes_of(k))
	return out

## The room it takes when it is shut, in the space of `car`, also while it is open.
func shut_box(car: Node3D) -> AABB:
	if not _shut.has_volume():
		var back := car.global_transform.affine_inverse() * (node.get_parent() as Node3D).global_transform * _home * node.global_transform.affine_inverse()
		for m in meshes_of(node):
			var b := back * m.global_transform * m.get_aabb()
			_shut = _shut.merge(b) if _shut.has_volume() else b
	return _shut

func prompt(_player: Node) -> Dictionary:
	return {"verb": "Close" if open else "Open", "blocked": blocked.call() if blocked.is_valid() else ""}

func interact(player: Node) -> void:
	if moving():
		return
	var hands: Variant = player.get("hands") if player else null
	var wait := 0.0
	if hands is MyHands:
		wait = (hands as MyHands).work(node, grip(player.get("cam"), not open), func() -> float: return _done() if moving() else 1.0)
	set_open(not open, false, wait)

## It is on its way and nobody can use it.
func moving() -> bool:
	return state == State.OPENING or state == State.CLOSING

func set_open(v: bool, now := false, wait := 0.0) -> void:
	if open == v and not now:
		return
	if now:
		open = v
		at = 1.0 if v else 0.0
		state = State.OPEN if v else State.CLOSED
		_loud = false
		set_process(false)
		_place()
		_smooth(true)
	else:
		if at > 0.0 and at < 1.0: # turned round half way: the other movement goes on from the same place
			at = _same(at, open, v)
		open = v
		state = State.OPENING if v else State.CLOSING
		_wait = wait
		_loud = v
		if wait <= 0.0:
			_starts()
		_smooth(false)
		set_process(true)
	moved.emit(self)

## While it moves it is drawn where it is, not a tick later: a hand is on it. At rest it goes with the car, which is smoothed.
func _smooth(on: bool) -> void:
	var how := PHYSICS_INTERPOLATION_MODE_INHERIT if on else PHYSICS_INTERPOLATION_MODE_OFF
	if node.physics_interpolation_mode != how:
		node.physics_interpolation_mode = how

func _starts() -> void:
	_wait = 0.0
	if _loud:
		_loud = false
		_sound(sound_open)

func _ready() -> void:
	if state == State.CLOSED or state == State.OPEN:
		set_process(false)

func _process(dt: float) -> void:
	if _wait > 0.0:
		_wait -= dt
		if _wait > 0.0:
			return
		_starts()
	var goal := 1.0 if open else 0.0
	var next := move_toward(at, goal, dt / time)
	if not make_way(node, box(), _pose(next), get_tree().get_first_node_in_group("player") as CharacterBody3D, dt, _pose(goal)):
		_stuck += dt
		if _stuck > 0.15: # not just the moment in which you step back
			state = State.BLOCKED
		return
	_stuck = 0.0
	state = State.OPENING if open else State.CLOSING
	at = next
	_place()
	if at == goal:
		set_process(false)
		_smooth(true)
		state = State.OPEN if open else State.CLOSED
		if not open:
			_sound(sound_shut)

## How far the movement has come, 0 to 1.
func _done() -> float:
	return at if open else 1.0 - at

## Starts slow, ends soft; a lid falls the last bit.
func _curve(x: float, opens: bool) -> float:
	return ease(x, -1.9) if opens else x * x * (3.0 - 2.0 * x)

func _same(x: float, was: bool, is_: bool) -> float:
	var want := _curve(x, was)
	var lo := 0.0
	var hi := 1.0
	for i in 16:
		var m := (lo + hi) * 0.5
		if _curve(m, is_) < want:
			lo = m
		else:
			hi = m
	return (lo + hi) * 0.5

func _pose(x: float) -> Transform3D:
	var k := _curve(x, open)
	return _home.translated_local(axis * limit * k) if slides else _home * Transform3D(Basis(axis, limit * k), Vector3.ZERO)

func _place() -> void:
	node.transform = _pose(at)

# ---------- you and it ----------

## What it takes up, in its own space: its shapes for the hand, which have no mirrors on them.
func box() -> AABB:
	if not _room.has_volume():
		for c in get_children():
			var s: ConvexPolygonShape3D = c.shape as ConvexPolygonShape3D if c is CollisionShape3D else null
			if s and s.points:
				var b := AABB(c.transform * s.points[0], Vector3.ZERO)
				for p in s.points:
					b = b.expand(c.transform * p)
				_room = _room.merge(b) if _room.has_volume() else b
	return _room

## Moves `n` out of your body before it gets there: you are pushed back gently, as far as walls allow. False: no room, it has to wait.
## `b` is what it takes up in its own space, `to` where it goes next and `last` where it ends, seen from its parent.
## A door that will swing through where you stand passes in front of you: you step out round its free edge, so you are not behind it when it is open.
static func make_way(n: Node3D, b: AABB, to: Transform3D, who: CharacterBody3D, dt: float, last := Transform3D()) -> bool:
	if who == null or not b.has_volume() or not who.is_inside_tree() or not who.visible or not who.get("enabled"):
		return true
	var world := (n.get_parent() as Node3D).global_transform
	var was := (world * n.transform).affine_inverse()
	var next := world * to
	var will := next.affine_inverse()
	var tall := 1.7
	for c in who.get_children():
		if c is CollisionShape3D and c.shape is CapsuleShape3D:
			tall = (c.shape as CapsuleShape3D).height
	var push := Vector3.ZERO
	for i in 6:
		var p := who.global_position + Vector3.UP * lerpf(BODY, tall - BODY * 0.5, i / 5.0)
		var q := will * p
		var near := q.clamp(b.position, b.end)
		var far := q.distance_to(near)
		var before := was * p
		if far >= BODY or before.distance_to(before.clamp(b.position, b.end)) <= far + 0.0001:
			continue # not there, or going away from you
		var out := next.basis * (q - near).normalized() * (BODY - far) if far > 0.001 else next * before - p
		var goes := next * near - world * n.transform * near
		if absf(out.y) > out.length() * 0.7 and absf(goes.y) < goes.length() * 0.3:
			continue # a door that passes under your chin
		var deep := out.length()
		out.y = 0.0
		if out.length() < deep * 0.2: # it comes down on your head
			return false
		if out.length() > push.length():
			push = out
	if last != Transform3D() and _step_aside(world * n.transform, world * last, b, who, dt):
		return push == Vector3.ZERO # it waits for you, if it is that far
	if push == Vector3.ZERO:
		return true
	var most := STEP_BACK * dt + 0.004
	var part := push.limit_length(most)
	var hit := who.move_and_collide(part, true)
	if hit and hit.get_travel().length() < part.length() * 0.6:
		return false
	who.global_position += part
	return push.length() <= most * 1.6

## One step toward the place where the door swings past you. False if there is no need or no room for it.
static func _step_aside(from: Transform3D, end: Transform3D, b: AABB, who: CharacterBody3D, dt: float) -> bool:
	var turn := (end.basis * from.basis.inverse()).orthonormalized().get_rotation_quaternion()
	if absf(turn.get_axis().y) < 0.9 or turn.get_angle() < 0.05: # a lid, or it has arrived
		return false
	var sweep := turn.get_angle() * signf(turn.get_axis().y)
	var edge := Vector3.ZERO # the corner that is farthest from the pin
	for i in 4:
		var c := b.position + b.size * Vector3(i & 1, 0.5, i >> 1)
		c.y = 0.0
		if c.length() > edge.length():
			edge = c
	var leaf := from.basis * edge
	leaf.y = 0.0
	var you := who.global_position - from.origin
	you.y = 0.0
	var free := leaf.length() + BODY + 0.02
	var r := you.length()
	if r >= free or r < 0.3:
		return false
	var ahead := leaf.signed_angle_to(you, Vector3.UP) * signf(sweep) # how far it has to turn until it is where you are
	var wide := asin(minf(BODY / r, 1.0))
	if ahead < 0.0 or ahead > absf(sweep) + wide: # past you already, or it does not come that far
		return false
	# Out from the pin, and a little toward where the door comes from: that is where it leaves room.
	var out := you / r
	var way := (out + out.cross(Vector3.UP) * signf(sweep) * 0.6).normalized()
	for w: Vector3 in [way, out]:
		var along := out.dot(w) * r
		var need := sqrt(along * along + free * free - r * r) - along
		if need > 0.8:
			continue
		var whole := who.move_and_collide(w * need, true)
		if whole and whole.get_travel().length() < need - 0.03:
			continue
		who.global_position += w * minf(need, STEP_ASIDE * dt)
		return true
	return false

## How your hand takes it: {way, at, back, along, flap}, all in the world. `way` is push, pull, lift or lower; `at` the place on it that you touch,
## `back` where the back of your hand looks, `along` which way the fingers point (zero: whatever is easiest), `flap` the part of the handle that moves.
func grip(eyes: Node3D, opens: bool) -> Dictionary:
	return hold_of(node, box(), axis, limit * (1.0 if opens else -1.0), slides, eyes.global_transform)

static func hold_of(n: Node3D, b: AABB, axis_: Vector3, turn: float, slides_: bool, eyes: Transform3D, handle := Vector3.INF) -> Dictionary:
	var t := n.global_transform
	var eye := eyes.origin
	var pin := (t.basis * axis_).normalized()
	var flap: Node3D
	for h in n.get_children():
		if handle == Vector3.INF and String(h.name).begins_with("handle") and h is MeshInstance3D and h.mesh:
			handle = (h.transform * (h as MeshInstance3D).get_aabb()).get_center()
			if not String(h.name).begins_with("handle_flap"):
				continue
		if String(h.name).begins_with("handle_flap"):
			flap = h
	# Where it would be touched: at the handle, or at the edge that moves most, where you stand.
	var mine := t.affine_inverse() * eye
	var lies := absf(pin.y) < 0.6 # a lid, not a door
	var c := b.get_center()
	var free := c
	if slides_:
		free = mine.clamp(b.position, b.end)
	elif lies:
		var side := 0 if absf(axis_.x) > 0.6 else 2
		var reach := 2 - side
		free[reach] = b.position[reach] if absf(b.position[reach]) > absf(b.end[reach]) else b.end[reach]
		free[side] = clampf(mine[side], b.position[side] + b.size[side] * 0.2, b.end[side] - b.size[side] * 0.2)
		if b.size.y > b.size[reach]: # a tailgate stands
			free.y = b.end.y
			free[reach] = c[reach]
	else:
		var wide := 0 if b.size.x > b.size.z else 2
		var out := b.position[wide] if absf(b.position[wide]) > absf(b.end[wide]) else b.end[wide]
		free[wide] = out - signf(out) * minf(0.08, b.size[wide] * 0.2)
		free.y = clampf((t.affine_inverse() * (eye + Vector3.DOWN * 0.52)).y, b.position.y + b.size.y * 0.2, b.end.y - b.size.y * 0.15)
	var p := handle if handle.is_finite() else free
	var way := (pin * signf(turn) if slides_ else pin.cross(t * p - t.origin) * signf(turn)).normalized()
	var to_you := eye - t * p
	var out := {"flap": null, "along": Vector3.ZERO}
	if absf(way.y) > 0.5 and lies:
		p = free
		out.way = "lift" if way.y > 0.0 else "lower"
		out.at = t * p
		out.back = -way
		var ahead := -Vector3(to_you.x, 0, to_you.z).normalized()
		out.along = ahead
		if out.way == "lower" and out.at.y > eye.y - 0.55: # too high for the palm: the fingers go over the edge
			out.back = -ahead
			out.along = Vector3.UP
	elif way.dot(to_you) > 0.0:
		out.way = "pull"
		if handle.is_finite() and (t.basis * (handle - c)).dot(way) < 0.0:
			p = free # the handle is on the other side
		else:
			out.flap = flap
		out.back = way
		out.at = t * p
		if out.at == t * free and not lies: # no handle on this side: the edge itself, fingers round it
			out.along = (t.basis * (free - Vector3(0, free.y, 0))).normalized()
		else:
			out.along = Vector3.UP
	else:
		out.way = "push"
		out.back = -way
		out.along = Vector3.UP - eyes.basis.x * 0.3
		if not lies and not slides_: # beside the handle, not on it
			var wide := 0 if b.size.x > b.size.z else 2
			p[wide] -= signf(p[wide]) * minf(0.13, b.size[wide] * 0.2)
			p.y = maxf(p.y, minf((t.affine_inverse() * (eye + Vector3.DOWN * 0.5)).y, p.y + 0.14))
		out.at = t * p
	if out.way == "push" or out.way == "lower" and out.along != Vector3.UP or out.at == t * free:
		out.at = _skin(n, out.at, out.back)
	return out

## The point of its surface under `p`, coming from the side `from`.
static func _skin(n: Node3D, p: Vector3, from: Vector3) -> Vector3:
	var not_: Array[RID] = []
	for i in 5:
		var q := PhysicsRayQueryParameters3D.create(p + from * 0.45, p - from * 0.3, 0b11, not_)
		var hit := n.get_world_3d().direct_space_state.intersect_ray(q)
		if hit.is_empty():
			break
		if n.is_ancestor_of(hit.collider):
			return hit.position
		not_.append(hit.rid)
	return p

func _sound(s: String) -> void:
	var x := get_node_or_null("/root/Sfx")
	if x and s:
		x.call("play", s, global_position)
