class_name MechShapes
extends RefCounted
## Builds small machined-looking meshes in code: turned parts, bars with chamfered edges, pipes.
## Used for the stand-in tools, snapped studs and the test engine. Real models replace them.

var st := SurfaceTool.new()
var at := Transform3D.IDENTITY ## where the next shape goes

func _init() -> void:
	st.begin(Mesh.PRIMITIVE_TRIANGLES)

func to(p: Vector3, euler_deg := Vector3.ZERO) -> MechShapes:
	at = Transform3D(Basis.from_euler(euler_deg * PI / 180.0), p)
	return self

## One triangle facing the way its normals say.
func _tri(a: Vector3, b: Vector3, c: Vector3, na: Vector3, nb: Vector3, nc: Vector3) -> void:
	var face := (b - a).cross(c - a)
	if face.length_squared() < 1e-20:
		return
	var list := [[a, na], [b, nb], [c, nc]] if face.dot(na + nb + nc) < 0.0 else [[a, na], [c, nc], [b, nb]]
	for v: Array in list:
		st.set_normal((at.basis * (v[1] as Vector3)).normalized())
		st.set_uv(Vector2(v[0].x + v[0].z, v[0].y) * 4.0)
		st.add_vertex(at * (v[0] as Vector3))

func _quad(a: Vector3, b: Vector3, c: Vector3, d: Vector3, n: Vector3) -> void:
	_tri(a, b, c, n, n, n)
	_tri(a, c, d, n, n, n)

## Turned on a lathe around Y. The profile is Vector2(radius, height), from bottom to top along the outside. Six flat sides make a hex.
func lathe(profile: Array, sides := 24, flat := false, phase := 0.0) -> MechShapes:
	for i in profile.size() - 1:
		var p: Vector2 = profile[i]
		var q: Vector2 = profile[i + 1]
		var d := (q - p).normalized()
		for k in sides:
			var a0 := phase + TAU * k / sides
			var a1 := phase + TAU * (k + 1) / sides
			var e0 := Vector3(cos(a0), 0, sin(a0))
			var e1 := Vector3(cos(a1), 0, sin(a1))
			var em := (e0 + e1).normalized()
			var n0 := (em if flat else e0) * d.y - Vector3.UP * d.x
			var n1 := (em if flat else e1) * d.y - Vector3.UP * d.x
			var a := e0 * p.x + Vector3.UP * p.y
			var b := e1 * p.x + Vector3.UP * p.y
			var c := e1 * q.x + Vector3.UP * q.y
			var e := e0 * q.x + Vector3.UP * q.y
			_tri(a, b, c, n0, n1, n1)
			_tri(a, c, e, n0, n1, n0)
	return self

## A flat outline in (x, z), raised from y0 to y1, with a chamfer round both faces.
func prism(outline: Array, y0: float, y1: float, bevel := 0.001) -> MechShapes:
	var o := outline.duplicate()
	var area := 0.0
	for i in o.size():
		area += (o[i] as Vector2).cross(o[(i + 1) % o.size()])
	if area < 0.0:
		o.reverse()
	var n := o.size()
	var inner := []
	var out: Array[Vector2] = []
	for i in n:
		var e := ((o[(i + 1) % n] as Vector2) - (o[i] as Vector2)).normalized()
		out.append(Vector2(e.y, -e.x))
	for i in n:
		var m := (out[i] + out[(i + n - 1) % n]).normalized()
		inner.append((o[i] as Vector2) - m * bevel / maxf(m.dot(out[i]), 0.4))
	for i in n:
		var j := (i + 1) % n
		var side := _v(out[i], 0.0)
		_quad(_v(o[i], y0 + bevel), _v(o[j], y0 + bevel), _v(o[j], y1 - bevel), _v(o[i], y1 - bevel), side)
		_quad(_v(o[i], y1 - bevel), _v(o[j], y1 - bevel), _v(inner[j], y1), _v(inner[i], y1), (side + Vector3.UP).normalized())
		_quad(_v(o[i], y0 + bevel), _v(o[j], y0 + bevel), _v(inner[j], y0), _v(inner[i], y0), (side + Vector3.DOWN).normalized())
	var tri := Geometry2D.triangulate_polygon(PackedVector2Array(inner))
	for t in range(0, tri.size(), 3):
		for face: Array in [[y1, Vector3.UP], [y0, Vector3.DOWN]]:
			_tri(_v(inner[tri[t]], face[0]), _v(inner[tri[t + 1]], face[0]), _v(inner[tri[t + 2]], face[0]), face[1], face[1], face[1])
	return self

static func _v(p: Vector2, y: float) -> Vector3:
	return Vector3(p.x, y, p.y)

## A block with chamfered edges, its corners cut by `corner`. Centered on x and z, standing on y 0.
func block(size: Vector3, bevel := 0.0015, corner := 0.0) -> MechShapes:
	return prism(round_rect(size.x, size.z, maxf(corner, bevel)), 0.0, size.y, bevel)

static func round_rect(w: float, d: float, r: float, steps := 3) -> Array:
	var out := []
	var c := Vector2(w / 2.0 - r, d / 2.0 - r)
	for q: Array in [[Vector2(1, 1), 0.0], [Vector2(-1, 1), 90.0], [Vector2(-1, -1), 180.0], [Vector2(1, -1), 270.0]]:
		for i in steps + 1:
			var a := deg_to_rad(q[1] + 90.0 * i / steps)
			out.append(c * q[0] + Vector2(cos(a), sin(a)) * r)
	return out

static func circle(r: float, sides: int, center := Vector2.ZERO) -> Array:
	var out := []
	for i in sides:
		out.append(center + Vector2.from_angle(TAU * i / sides) * r)
	return out

## A round pipe through a list of points.
func pipe(points: Array, r: float, sides := 12) -> MechShapes:
	var rings := []
	var side := Vector3.RIGHT
	for i in points.size():
		var dir := ((points[mini(i + 1, points.size() - 1)] as Vector3) - (points[maxi(i - 1, 0)] as Vector3)).normalized()
		if i == 0:
			side = dir.cross(Vector3.UP if absf(dir.y) < 0.9 else Vector3.RIGHT).normalized()
		side = (side - dir * side.dot(dir)).normalized()
		var up := dir.cross(side)
		var ring := []
		for k in sides + 1:
			var a := TAU * k / sides
			var n := side * cos(a) + up * sin(a)
			ring.append([(points[i] as Vector3) + n * r, n])
		rings.append(ring)
	for i in rings.size() - 1:
		for k in sides:
			var a: Array = rings[i][k]
			var b: Array = rings[i][k + 1]
			var c: Array = rings[i + 1][k + 1]
			var d: Array = rings[i + 1][k]
			_tri(a[0], b[0], c[0], a[1], b[1], c[1])
			_tri(a[0], c[0], d[0], a[1], c[1], d[1])
	for cap: Array in [[0, 1], [rings.size() - 1, rings.size() - 2]]:
		var n := ((points[cap[0]] as Vector3) - (points[cap[1]] as Vector3)).normalized()
		for k in sides:
			_tri(points[cap[0]], rings[cap[0]][k][0], rings[cap[0]][k + 1][0], n, n, n)
	return self

## A smooth curve through control points, for `pipe`.
static func curve(points: Array, steps := 6) -> Array:
	var c := Curve3D.new()
	for i in points.size():
		var t := ((points[mini(i + 1, points.size() - 1)] as Vector3) - (points[maxi(i - 1, 0)] as Vector3)) / 6.0
		c.add_point(points[i], -t, t)
	var out := []
	for i in points.size() - 1:
		for k in steps:
			out.append(c.sample(i, float(k) / steps))
	out.append(points[-1])
	return out

## A bolt with its seat at y 0, head above, shank below. `size` is across the flats, in meters.
func hex_bolt(size: float, shank: float, washer := true) -> MechShapes:
	var r := size / sqrt(3.0)
	var h := size * 0.62
	if washer:
		lathe([Vector2(0, 0), Vector2(size * 0.78, 0), Vector2(size * 0.82, size * 0.03), Vector2(size * 0.82, size * 0.09), Vector2(size * 0.76, size * 0.13), Vector2(r * 0.8, size * 0.13)], 20)
	lathe([Vector2(r, size * 0.12), Vector2(r, h * 0.86), Vector2(r * 0.86, h), Vector2(r * 0.55, h), Vector2(r * 0.5, h * 0.95), Vector2(0, h * 0.95)], 6, true)
	return thread(size * 0.3, -shank, 0.0)

## A threaded shank from y0 to y1.
func thread(r: float, y0: float, y1: float, pitch := 0.0016) -> MechShapes:
	var p := [Vector2(0, y0), Vector2(r * 0.7, y0)]
	var y := y0 + r * 0.3
	while y < y1 - pitch:
		p.append_array([Vector2(r * 0.86, y), Vector2(r, y + pitch * 0.5)])
		y += pitch
	p.append(Vector2(r * 0.9, y1))
	return lathe(p, 14)

func commit(material: Material = null, mesh: ArrayMesh = null) -> ArrayMesh:
	st.index()
	var m := st.commit(mesh)
	if material:
		m.surface_set_material(m.get_surface_count() - 1, material)
	return m

static func instance(mesh: Mesh, name := "") -> MeshInstance3D:
	var i := MeshInstance3D.new()
	i.mesh = mesh
	if name != "":
		i.name = name
	return i

static func material(color: Color, metal := 0.0, rough := 0.5) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.metallic = metal
	m.roughness = rough
	return m
