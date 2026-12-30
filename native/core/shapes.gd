@tool
class_name Shapes
extends RefCounted
## What the hand and the eye can hit: collision shapes worked out from a mesh. That takes two seconds for a car with its engine, and the
## answer is always the same, so it stays on the mesh. vehicles/model_import.gd does it while importing, then nobody waits for it in the game.

## Every triangle.
static func exact(m: Mesh) -> Shape3D:
	return _kept(m, &"shape_exact", func() -> Shape3D: return m.create_trimesh_shape())

## Shrink-wrapped, with few corners.
static func hull(m: Mesh) -> Shape3D:
	return _kept(m, &"shape_hull", func() -> Shape3D: return m.create_convex_shape(true, true))

## Shrink-wrapped, with all its corners. For helper meshes that have few to begin with.
static func full_hull(m: Mesh) -> Shape3D:
	return _kept(m, &"shape_full_hull", func() -> Shape3D: return m.create_convex_shape())

static func _kept(m: Mesh, key: StringName, make: Callable) -> Shape3D:
	if m.has_meta(key):
		return m.get_meta(key)
	var s: Shape3D = make.call()
	m.set_meta(key, s)
	return s
