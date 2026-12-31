@tool
class_name Shapes
extends RefCounted
## What the hand and the eye can hit: collision shapes worked out from a mesh. That takes two seconds for a car with its engine, and the
## answer is always the same, so it stays on the mesh. vehicles/model_import.gd does it while importing, then nobody waits for it in the game.

## Every triangle.
static func exact(m: Mesh) -> Shape3D:
	return _kept(m, &"shape_exact", func() -> Shape3D: return m.create_trimesh_shape())

## Wrapped, with few corners. While importing, the engine leaves corners out by itself. Its shapes are one to three centimeters too big all around,
## and that is welcome: they close the gaps between the panels, so nobody looks past the edge of a hood. In the running game that way breaks off
## when the mesh it gets is nonsense (see `made`), so there the corners are picked here.
static func hull(m: Mesh) -> Shape3D:
	return _kept(m, &"shape_hull", func() -> Shape3D:
		if Engine.is_editor_hint():
			return m.create_convex_shape(true, true)
		var s := m.create_convex_shape(true, false)
		if s: s.points = outermost(s.points)
		return s)

## The points that stick out furthest, looking from `sides` directions spread evenly all around.
static func outermost(points: PackedVector3Array, sides := 64) -> PackedVector3Array:
	if points.size() <= sides:
		return points
	var kept := {}
	for i in sides:
		var y := 1.0 - (i + 0.5) * 2.0 / sides
		var d := Vector3(sqrt(1.0 - y * y) * cos(i * 2.399963), y, sqrt(1.0 - y * y) * sin(i * 2.399963))
		var best := points[0]
		var most := d.dot(best)
		for p in points:
			var far := d.dot(p)
			if far > most:
				most = far
				best = p
		kept[best] = true
	return PackedVector3Array(kept.keys())

## Shrink-wrapped, with all its corners. For helper meshes that have few to begin with.
static func full_hull(m: Mesh) -> Shape3D:
	return _kept(m, &"shape_full_hull", func() -> Shape3D: return m.create_convex_shape())

## How many shapes had to be worked out in the running game. It should stay 0 for cars and engines (tests/play/test_shapes_ready.gd): the engine
## asks the graphics card for the mesh, and while the first shaders are being made a card can be too busy to answer in time. On a Mac the engine
## then went on with an unfinished copy ("timeout waiting for fence"), asked for minus four bytes of memory, and the game was gone.
static var made := 0

static func _kept(m: Mesh, key: StringName, make: Callable) -> Shape3D:
	if m.has_meta(key):
		return m.get_meta(key)
	made += 1
	var s: Shape3D = make.call()
	m.set_meta(key, s)
	return s
