extends RefCounted
## What the hand can hit has few corners, and still wraps the whole part.

const T := preload("res://tests/t.gd")

func test_few_corners_and_nothing_sticks_out() -> void:
	var ball := SphereMesh.new()
	ball.radius = 0.5
	ball.height = 1.0
	var s := Shapes.hull(ball) as ConvexPolygonShape3D
	T.check(s.points.size() <= 64 and s.points.size() > 30, "a ball keeps %d corners" % s.points.size())
	var all: PackedVector3Array = ball.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	var worst := 0.0
	for i in 40:
		var d := Vector3(sin(i * 1.7), cos(i * 2.3), sin(i * 0.9 + 1.0)).normalized()
		var most := func(m: float, p: Vector3) -> float: return maxf(m, d.dot(p))
		worst = maxf(worst, Array(all).reduce(most, -INF) - Array(s.points).reduce(most, -INF))
	T.check(worst < 0.03, "at most 3 cm of a ball one meter wide stick out, got %.3f" % worst)

func test_a_box_stays_a_box() -> void:
	var box := BoxMesh.new()
	box.size = Vector3(0.36, 0.09, 0.0) # the lid of a glovebox can be as flat as paper
	var s := Shapes.hull(box) as ConvexPolygonShape3D
	T.check(s != null and s.points.size() >= 4, "a flat lid can be touched")
	for p in s.points:
		T.check(absf(absf(p.x) - 0.18) < 0.001 and absf(absf(p.y) - 0.045) < 0.001, "corner %s" % p)
