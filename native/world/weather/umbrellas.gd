class_name Umbrellas
extends Node
## Every other one of those who are out in the rain has an umbrella up. It is led by the right hand, stays upright while they walk, opens when the
## rain begins and is gone soon after it.

const LOOKS := [[Color(0.030, 0.031, 0.036), Color(0.030, 0.031, 0.036)], [Color(0.33, 0.045, 0.040), Color(0.62, 0.60, 0.54)], [Color(0.028, 0.075, 0.058), Color(0.028, 0.075, 0.058)]]
const HAND := Vector3(0.15, 1.20, -0.25)     ## where it is held, on a person of 1.75 m: before the right shoulder
const RIBS := 8

var weather: Weather
var _mat := StandardMaterial3D.new()
var _meshes: Array[ArrayMesh] = []
var _up := {}                                ## body: its umbrella

func _init() -> void:
	name = "umbrellas"
	process_priority = 5                     # after the crowd has walked
	_mat.vertex_color_use_as_albedo = true
	_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	_mat.roughness = 0.42
	_mat.metallic_specular = 0.4
	for l: Array in LOOKS:
		_meshes.append(_build(l[0], l[1]))

func _process(dt: float) -> void:
	var life: Node = weather.main.get("life")
	if life == null or (weather.rain <= 0.0 and _up.is_empty() and not weather.falling.rehearsing):
		return
	var crowd: Crowd = life.get("crowd")
	for i in crowd.walkers.size():
		var w := crowd.walkers[i]
		var has := _up.has(w.body)
		var want := i % 2 == 0 and not w.off and (weather.rain > 0.12 or weather.falling.rehearsing or has and weather.rain > 0.0)
		if want and not has:
			var m := MeshInstance3D.new()
			m.mesh = _meshes[i / 2 % _meshes.size()]
			m.material_override = _mat
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF    # under a shut sky nothing throws one
			m.visibility_range_end = 60.0
			m.scale = Vector3(0.12, 1.0, 0.12)
			w.body.add_child(m)
			_up[w.body] = m
	for b: Actor in _up.keys():
		var m: MeshInstance3D = _up[b]
		var i := crowd.walkers.find_custom(func(w: Crowd.Walker) -> bool: return w.body == b)
		var open := i >= 0 and not crowd.walkers[i].off and (weather.rain > 0.0 or weather.falling.rehearsing)
		var k := move_toward(m.scale.x, 1.0 if open else 0.1, dt * 2.6)
		if not open and k <= 0.12:
			b.touch = null
			m.queue_free()
			_up.erase(b)
			continue
		b.touch = b.global_transform * (HAND * b.size)
		m.scale = Vector3(k, lerpf(1.12, 1.0, k), k)
		m.position = b.to_local(b.palm().origin)
		m.rotation = Vector3(0.10, 0.0, 0.05)   # leans back over the head

func _exit_tree() -> void:
	for b: Actor in _up.keys():
		if is_instance_valid(b):
			b.touch = null

## The hand is at 0. Eight panels between ribs, the cloth hangs in between them; the shaft, the tip and a crook for a handle.
static func _build(a: Color, b: Color) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_smooth_group(-1)
	const TOP := 0.80
	var at := func(r: float, y: float, turn: float) -> Vector3: return Vector3(sin(turn) * r, TOP + y, cos(turn) * r)
	var tri := func(p: Vector3, q: Vector3, s: Vector3, c: Color) -> void:
		for v: Vector3 in [p, q, s]:
			st.set_color(c)
			st.add_vertex(v)
	for i in RIBS:
		var t0 := TAU * i / RIBS
		var t2 := TAU * (i + 1) / RIBS
		var t1 := (t0 + t2) * 0.5
		var c := a if i % 2 == 0 else b
		var sag := cos(PI / RIBS)
		var rings := [[0.0, 0.0], [0.20, -0.020], [0.37, -0.080], [0.51, -0.185]]
		for r in 3:
			var p: Array = rings[r]
			var q: Array = rings[r + 1]
			var low: float = 0.94 if r == 2 else 0.985
			var hi: float = 1.0 if r < 2 else 0.985
			var p0: Vector3 = at.call(p[0], p[1], t0)
			var p1: Vector3 = at.call(p[0] * sag * hi, p[1], t1)
			var p2: Vector3 = at.call(p[0], p[1], t2)
			var q0: Vector3 = at.call(q[0], q[1], t0)
			var q1: Vector3 = at.call(q[0] * sag * (hi if r < 1 else low), q[1] + (0.022 if r == 2 else 0.0), t1)
			var q2: Vector3 = at.call(q[0], q[1], t2)
			if r == 1:
				q1 = at.call(q[0] * sag * 0.985, q[1], t1)
			elif r == 0:
				q1 = at.call(q[0] * sag, q[1], t1)
			for f: Array in [[p0, q0, q1], [p0, q1, p1], [p1, q1, q2], [p1, q2, p2]]:
				if (f[0] as Vector3).distance_to(f[1]) > 0.001 and (f[0] as Vector3).distance_to(f[2]) > 0.001 and (f[1] as Vector3).distance_to(f[2]) > 0.001:
					tri.call(f[0], f[1], f[2], c)
		# A rib under the cloth.
		var side := Vector3(cos(t0), 0, -sin(t0)) * 0.004
		var r0: Vector3 = at.call(0.20, -0.026, t0)
		var r1: Vector3 = at.call(0.505, -0.189, t0)
		tri.call(r0 - side, r1 - side, r1 + side, Color(0.35, 0.35, 0.36))
		tri.call(r0 - side, r1 + side, r0 + side, Color(0.35, 0.35, 0.36))
	# Shaft and handle: a square tube along a line of points.
	var line := [Vector3(0, TOP + 0.05, 0), Vector3(0, 0.06, 0), Vector3(0, 0.06, 0), Vector3(0, -0.07, 0), Vector3(0, -0.10, -0.012), Vector3(0, -0.115, -0.035), Vector3(0, -0.10, -0.060), Vector3(0, -0.075, -0.066)]
	for i in line.size() - 1:
		var wood := i >= 2
		var r := 0.011 if wood else 0.005
		var c := Color(0.16, 0.075, 0.035) if wood else Color(0.42, 0.42, 0.43)
		var p: Vector3 = line[i]
		var q: Vector3 = line[i + 1]
		if p.is_equal_approx(q):
			continue
		var n0 := Vector3.RIGHT
		var n1 := (q - p).normalized().cross(n0)
		for s in 4:
			var u := (n0 * cos(TAU * s / 4) + n1 * sin(TAU * s / 4)) * r
			var v := (n0 * cos(TAU * (s + 1) / 4) + n1 * sin(TAU * (s + 1) / 4)) * r
			tri.call(p + u, q + u, q + v, c)
			tri.call(p + u, q + v, p + v, c)
	st.generate_normals()
	return st.commit()
