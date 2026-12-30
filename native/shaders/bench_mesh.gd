class_name BenchMesh
extends RefCounted
## A door, the fender in front of it and a bonnet, generated: curved, with a body line, folded edges and a UV2 atlas whose islands
## lie close together. Something to rust and spray on until there are cars, and small enough for tests to know every number.

const ATLAS := {"door": Rect2(0.004, 0.004, 0.60, 0.40), "fender": Rect2(0.608, 0.004, 0.388, 0.40), "bonnet": Rect2(0.004, 0.408, 0.62, 0.55)}

## A car-like root: right side facing +X, nose towards -Z, everything at the height it has on a car.
static func car(only := []) -> Node3D:
	var root := Node3D.new()
	root.name = "bench_car"
	var side := func(u: float, v: float, z0: float, z1: float) -> Vector3:
		var y := lerpf(0.26, 0.93, v)
		var belly := 0.045 * sin(clampf(v, 0.0, 1.0) * PI * 0.92) + 0.010 * smoothstep(0.60, 0.66, v) - 0.05 * v * v
		return Vector3(0.74 + belly - 0.02 * pow(u - 0.5, 2.0), y, lerpf(z0, z1, u))
	for id: String in ATLAS:
		if only and not id in only:
			continue
		var f: Callable
		match id:
			"door": f = func(u: float, v: float) -> Vector3: return side.call(u, v, -0.55, 0.50)
			"fender": f = func(u: float, v: float) -> Vector3: return side.call(u, v, -1.20, -0.555)
			"bonnet": f = func(u: float, v: float) -> Vector3: return Vector3(lerpf(-0.60, 0.60, u), 0.93 + 0.05 * sin(u * PI) - 0.07 * v * v, lerpf(-0.60, -1.55, v))
		var mi := MeshInstance3D.new()
		mi.name = "panel_" + id
		mi.mesh = _panel(f, ATLAS[id], 40 if id != "fender" else 26, 30)
		root.add_child(mi)
	return root

static func paint_name() -> Material:
	var m := StandardMaterial3D.new()
	m.resource_name = "paint_body"
	return m

## A flat board for tests: `w` x `h` meters, facing +X, standing on y = 0.2, one UV2 island with a known area.
static func board(w: float, h: float, rect := Rect2(0.02, 0.02, 0.96, 0.96), steps := 8) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.name = "panel_board"
	mi.mesh = _grid(func(i: int, j: int) -> Array: return [Vector3(0.8, 0.2 + h * j / steps, w * (0.5 - float(i) / steps)), Vector3.RIGHT, Vector2(float(i) / steps, float(j) / steps)], steps + 1, steps + 1, rect)
	return mi

static func _panel(f: Callable, rect: Rect2, nu: int, nv: int) -> ArrayMesh:
	# Outside the panel the sheet folds back: three steps around a 3 mm bend, then a 14 mm flange.
	var fold := [[0.35, 0.0], [0.75, 0.0], [1.0, 0.0], [1.0, 0.014]]
	var k := fold.size()
	var base := func(u: float, v: float) -> Array:
		var e := 0.002
		var p: Vector3 = f.call(u, v)
		var du: Vector3 = (f.call(u + e, v) - f.call(u - e, v)) / (2.0 * e)
		var dv: Vector3 = (f.call(u, v + e) - f.call(u, v - e)) / (2.0 * e)
		return [p, du, dv]
	var lu: float = ((f.call(1, 0.5) - f.call(0, 0.5)) as Vector3).length()
	var lv: float = ((f.call(0.5, 1) - f.call(0.5, 0)) as Vector3).length()
	var out_sign := 1.0
	var b0: Array = base.call(0.5, 0.5)
	if (b0[1] as Vector3).cross(b0[2]).dot(Vector3(1, 1, 0)) < 0.0:
		out_sign = -1.0
	var bend := 0.003
	var width := bend * 1.57 + 0.014
	var at := func(i: int, n: int) -> Array:       # [place along the panel 0..1, step of the fold or -1, side, distance around the fold]
		if i < k:
			return [0.0, k - 1 - i, -1.0]
		if i > n + k:
			return [1.0, i - n - k - 1, 1.0]
		return [float(i - k) / n, -1, 0.0]
	return _grid(func(i: int, j: int) -> Array:
		var a: Array = at.call(i, nu)
		var c: Array = at.call(j, nv)
		var b: Array = base.call(a[0], c[0])
		var n: Vector3 = (b[1] as Vector3).cross(b[2]).normalized() * out_sign
		var p: Vector3 = b[0]
		var m := n
		var uv := Vector2(a[0], c[0])
		for q in 2:
			var s: Array = [a, c][q]
			if s[1] < 0:
				continue
			var t: Vector3 = (b[1 + q] as Vector3).normalized() * float(s[2])
			var w: float = fold[s[1]][0] * PI * 0.5
			var deep: float = fold[s[1]][1]
			p += t * sin(w) * bend - n * ((1.0 - cos(w)) * bend + deep)
			m = (m + t * tan(minf(w, 1.45))).normalized()
			uv[q] += float(s[2]) * (w * bend + deep) / [lu, lv][q]
		var pad := Vector2(width / lu, width / lv)
		return [p, m, (uv + pad) / (Vector2.ONE + pad * 2.0)], nu + 1 + 2 * k, nv + 1 + 2 * k, rect)

static func _grid(f: Callable, nu: int, nv: int, rect: Rect2) -> ArrayMesh:
	var P := PackedVector3Array()
	var N := PackedVector3Array()
	var U := PackedVector2Array()
	var V := PackedVector2Array()
	var T := PackedFloat32Array()
	var I := PackedInt32Array()
	for j in nv:
		for i in nu:
			var r: Array = f.call(i, j)
			P.append(r[0])
			N.append(r[1])
			U.append(Vector2((r[0] as Vector3).z, (r[0] as Vector3).y))
			V.append(rect.position + rect.size * (r[2] as Vector2))
			T.append_array([0, 0, 1, 1])
	var mid := (nv / 2) * nu + nu / 2
	var flip := (P[mid + 1] - P[mid]).cross(P[mid + nu] - P[mid]).dot(N[mid]) > 0.0     # Godot's front faces are wound clockwise
	for j in nv - 1:
		for i in nu - 1:
			var a := j * nu + i
			var q := [a, a + 1, a + nu + 1, a, a + nu + 1, a + nu]
			if flip:
				q.reverse()
			I.append_array(q)
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = P
	arr[Mesh.ARRAY_NORMAL] = N
	arr[Mesh.ARRAY_TANGENT] = T
	arr[Mesh.ARRAY_TEX_UV] = U
	arr[Mesh.ARRAY_TEX_UV2] = V
	arr[Mesh.ARRAY_INDEX] = I
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	m.surface_set_material(0, paint_name())
	return m
