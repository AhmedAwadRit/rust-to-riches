class_name Hinge
extends StaticBody3D
## A hood, a hatch, a door, a drawer: anything that swings or slides when you use it.
## It rides on the node it moves, so what you see and what your hand hits are the same thing.

signal moved(hinge: Hinge)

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

func interact(_player: Node) -> void:
	set_open(not open)

func set_open(v: bool, now := false) -> void:
	if open == v and not now:
		return
	open = v
	if now:
		at = 1.0 if v else 0.0
		_place()
	else:
		_sound(sound_open if v else "")
		set_process(true)
	moved.emit(self)

func _ready() -> void:
	set_process(false)

func _process(dt: float) -> void:
	var goal := 1.0 if open else 0.0
	at = move_toward(at, goal, dt / time)
	_place()
	if at == goal:
		set_process(false)
		if not open:
			_sound(sound_shut)

func _place() -> void:
	# Starts slow, ends soft; a lid falls the last bit.
	var k := ease(at, -1.9) if open else at * at * (3.0 - 2.0 * at)
	if slides:
		node.transform = _home.translated_local(axis * limit * k)
	else:
		node.transform = _home * Transform3D(Basis(axis, limit * k), Vector3.ZERO)

func _sound(s: String) -> void:
	var x := get_node_or_null("/root/Sfx")
	if x and s:
		x.call("play", s, global_position)
