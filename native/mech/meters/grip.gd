class_name Grip
extends RefCounted
## What hanging a panel and turning a tie rod share: a tool on a nut that goes round while you hold the button, metal that follows your hand by the
## millimeter, and rays that find the sheet metal you see instead of the simple shapes the physics knows.

const PER := 40.0        ## pixels at 1080p for one millimeter
const NUT := 0.9         ## seconds to undo one, or to do it up
const TURNS := 2.0
const ARC := 1.0         ## radians the handle goes back and forth, so it needs no room all the way round
const EDGE := 34.0       ## the hand stops this far from the edge of the picture

var m: Meters
var tool := HandTool.new()
var _last := Vector2.ZERO
var _off := 1.0          ## 0 the tool sits on the nut, 1 it is away
var _click := 0.0

func _init(of: Meters) -> void:
	m = of

# ---------- a nut ----------

## Turns while `use` is held on it. `tight` goes in and comes out, 1 is tight. `way` -1 undoes it, 1 does it up.
func nut(dt: float, seat: Transform3D, on: bool, tight: float, way: float) -> float:
	var push := m.squeeze("use") if on else 0.0
	_off = move_toward(_off, 0.0 if on else 1.0, dt * 6.0)
	if push > 0.05 and _off <= 0.0:
		var was := tight
		tight = clampf(tight + way * push * dt / NUT, 0.0, 1.0)
		tool.socket_spin = -tight * TAU * TURNS
		var stroke := fposmod(tight * way * TURNS * TAU / ARC, 1.0)
		tool.spin = -way * ARC * ((stroke / 0.7 if stroke < 0.7 else (1.0 - stroke) / 0.3) - 0.5)
		_click -= absf(tight - was)
		if _click <= 0.0:
			_click = 0.11
			m.sound("tool_ratchet", seat.origin, -8.0)
		if tight == (1.0 if way > 0.0 else 0.0) and tight != was:
			m.sound("bolt_seat" if way > 0.0 else "bolt_spin", seat.origin, -4.0)
	tool.visible = _off < 1.0
	tool.place(seat, _off)
	return tight

func put_down() -> void:
	tool.visible = false
	_off = 1.0

# ---------- metal in your hand ----------

func take() -> void:
	_last = m.cursor

## Where on the screen the metal goes when it moves along `way` (world) at `at` (world). Straight up when it comes right at you.
func across(at: Vector3, way: Vector3) -> Vector2:
	if m.camera.is_position_behind(at):
		return Vector2.UP
	var d := m.camera.unproject_position(at + way * 0.02) - m.camera.unproject_position(at)
	return d.normalized() if d.length() > 2.0 else Vector2.UP

## Millimeters your hand has moved along that direction since the last frame.
func moved(dir: Vector2) -> float:
	var d := (m.cursor - _last).dot(dir) / _per()
	_last = m.cursor
	return d

func _per() -> float:
	return PER * m._screen().y / 1080.0

## Where your hand has to go for `mm` more along `dir`, as a point in the world as deep as `at`. INF: it is as far as it goes. Let go and take it again.
func hand_to(at: Vector3, dir: Vector2, mm: float) -> Vector3:
	var room := Rect2(Vector2.ZERO, m._screen()).grow(-EDGE)
	var want := m.cursor + dir * mm * _per()
	var there := want.clamp(room.position, room.end)
	if there.distance_to(want) > 3.0 and m.cursor.distance_to(there) < 12.0:
		return Vector3.INF
	return m.camera.project_position(there, maxf(0.1, -(m.camera.global_transform.affine_inverse() * at).z))

# ---------- the metal you see ----------

## The meshes under this node with where they are, for `hit`: [[TriangleMesh, Transform3D, AABB in the world]]. `moved` puts them somewhere else first.
static func sheet(list: Array, moved_by := Transform3D.IDENTITY) -> Array:
	var out := []
	for i: MeshInstance3D in list:
		if i.mesh == null or not i.is_visible_in_tree():
			continue
		var t := i.mesh.generate_triangle_mesh()
		if t:
			var at := moved_by * i.global_transform
			out.append([t, at, at * i.get_aabb()])
	return out

## The first metal between two points (world): {position, normal}, or {}.
static func hit(metal: Array, from: Vector3, to: Vector3) -> Dictionary:
	var best := {}
	var near := INF
	for s: Array in metal:
		if not (s[2] as AABB).grow(0.001).intersects_segment(from, to):
			continue
		var back := (s[1] as Transform3D).affine_inverse()
		var h: Dictionary = (s[0] as TriangleMesh).intersect_segment(back * from, back * to)
		if h.is_empty():
			continue
		var p: Vector3 = s[1] * (h.position as Vector3)
		var d := p.distance_to(from)
		if d < near:
			near = d
			var n: Vector3 = ((s[1] as Transform3D).basis.inverse().transposed() * (h.normal as Vector3)).normalized()
			best = {"position": p, "normal": n if n.dot(from - to) > 0.0 else -n}
	return best

## Everything of the car that can be in the way in this box (world).
static func around(car: Car, near: AABB, more: Array = []) -> Array:
	var list := Hinge.meshes_of(car.model)
	if car.engine:
		list.append_array(car.engine.find_children("*", "MeshInstance3D", true, false).filter(func(i: MeshInstance3D) -> bool: return not i in list))
	for n: Node in more:
		list.append_array(Hinge.meshes_of(n))
	return sheet(list.filter(func(i: MeshInstance3D) -> bool: return i.layers != 0 and near.intersects(i.global_transform * i.get_aabb())))

## The one of these eyes that sees most: see = [[point, how much it counts]], and `like` takes something off for what is not to our taste.
static func best_eye(metal: Array, eyes: Array[Vector3], see: Array, like: Callable) -> Vector3:
	var best := eyes[0]
	var most := -INF
	for eye in eyes:
		var n: float = -like.call(eye)
		for s: Array in see:
			var to: Vector3 = s[0]
			n += s[1] if hit(metal, eye, to).is_empty() else 0.0
		if n > most:
			most = n
			best = eye
	return best

## A seat for a tool: +Y out of the metal, +X as near as it gets to `along`.
static func seat(at: Vector3, out: Vector3, along: Vector3) -> Transform3D:
	var y := out.normalized()
	var x := (along - y * along.dot(y)).normalized()
	if x.length() < 0.5:
		x = y.cross(Vector3.RIGHT if absf(y.x) < 0.9 else Vector3.UP).normalized()
	return Transform3D(Basis(x, y, x.cross(y)), at)
