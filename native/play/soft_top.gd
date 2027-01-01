class_name SoftTop
extends Hinge
## A cloth roof. It cannot swing: the frame leans back and folds together, and at the halfway point the raised roof gives way to the folded
## one behind the seats. `open` means folded. The car's data file names both: "soft_top": {"up": [nodes], "down": [nodes]}.

var _up: Array[Node3D] = []        ## the roof itself first, then what only makes sense with it (raised door glasses)
var _down: Array[Node3D] = []
var _down_home := Transform3D.IDENTITY
var _glass: Array[Transform3D] = [] ## where the raised door glasses stand
var _rear := Vector3.ZERO          ## where the frame is bolted on, in the roof's own space
var _floor := Vector3.ZERO         ## what the folded roof lies on
var _cloth: Array[Array] = [[], []] ## collision shapes: raised, folded

static func build(up: Array[Node3D], down: Array[Node3D]) -> SoftTop:
	var t := SoftTop.new()
	t.name = "SoftTop"
	t.node = up[0]
	t.id = "top"
	t.time = 2.2
	t.sound_open = "latch"
	t.sound_shut = "latch"
	t._up = up
	t._down = down
	t._home = up[0].transform
	t._down_home = down[0].transform
	for n: Node3D in up.slice(1):
		t._glass.append(n.transform)
	t.collision_layer = 0b10
	t.collision_mask = 0
	Interact.mark(t, "hinge", "soft top", "Fold down")
	up[0].add_sibling(t)
	t.transform = Transform3D.IDENTITY
	for i in 2:
		var n: Node3D = [up[0], down[0]][i]
		for m in meshes_of(n):
			var c := CollisionShape3D.new()
			c.shape = Shapes.hull(m.mesh)
			t.add_child(c)
			c.transform = n.transform * _seen_from(m, n)
			t._cloth[i].append(c)
	var a := _box(up[0])
	t._rear = Vector3(0, a.position.y, a.end.z)
	var b := _box(down[0])
	t._floor = Vector3(0, b.position.y, b.end.z)
	t._place()
	return t

static func _box(n: Node3D) -> AABB:
	var out := AABB()
	for m in meshes_of(n):
		var b := _seen_from(m, n) * m.mesh.get_aabb()
		out = b if out.size == Vector3.ZERO else out.merge(b)
	return out

func prompt(_player: Node) -> Dictionary:
	return {"verb": "Put up" if open else "Fold down", "blocked": blocked.call() if blocked.is_valid() else ""}

func _curve(x: float, _opens: bool) -> float:
	return x

func _pose(_x: float) -> Transform3D:
	return node.transform

## Nobody is in its way: it folds over the seats.
func box() -> AABB:
	return AABB()

## A palm on the cloth, on your side of the car, for as long as it is the same cloth.
func grip(eyes: Node3D, opens: bool) -> Dictionary:
	var n: Node3D = _up[0] if opens else _down[0]
	var b := _box(n)
	var p := (n.global_transform.affine_inverse() * eyes.global_position).clamp(b.position + b.size * Vector3(0.12, 0.7, 0.15), b.end - b.size * Vector3(0.12, 0.0, 0.3))
	return {"way": "push", "on": n, "at": _skin(n, n.global_transform * p, Vector3.UP), "back": Vector3.UP, "along": Vector3.ZERO, "flap": null, "until": 0.22}

func _place() -> void:
	var folded := at >= 0.5
	for i in 2:
		for n: Node3D in [_up, _down][i]:
			n.visible = folded == (i == 1)
		for c: CollisionShape3D in _cloth[i]:
			c.disabled = folded != (i == 1)
	# The glasses go down into the doors first, or they would stand alone in the air.
	var low := smoothstep(0.0, 0.3, at)
	for i in _glass.size():
		_up[i + 1].visible = low < 1.0
		_up[i + 1].transform = _glass[i].translated(Vector3.DOWN * 0.4 * low)
	# Both roofs are 1.12 m high at the change, so nothing jumps.
	var k := smoothstep(0.0, 1.0, at * 2.0)
	node.transform = _home * _about(_rear, Basis(Vector3.RIGHT, deg_to_rad(28.0) * k) * Basis.from_scale(Vector3(1.0, 1.0 - 0.65 * k, 1.0 - 0.6 * k)))
	var d := smoothstep(0.0, 1.0, at * 2.0 - 1.0)
	_down[0].transform = _down_home * _about(_floor, Basis.from_scale(Vector3(1.0, 2.5 - 1.5 * d, 1.0)))

static func _about(p: Vector3, b: Basis) -> Transform3D:
	return Transform3D(b, p - b * p)
