class_name Umbrellas
extends Node
## Every other one of those who are out in the rain has an umbrella up. It is led by the right hand, stays upright while they walk, opens when the
## rain begins and is gone soon after it. Who is knocked over loses it: it sails off, lies on its rim, and is folded up and opened again when they get up.

const LOOKS := [[Color(0.030, 0.031, 0.036), Color(0.030, 0.031, 0.036)], [Color(0.33, 0.045, 0.040), Color(0.62, 0.60, 0.54)], [Color(0.028, 0.075, 0.058), Color(0.028, 0.075, 0.058)]]
const HAND := Vector3(0.15, 1.20, -0.25)     ## where it is held, on a person of 1.75 m: before the right shoulder
const RIBS := 8
const RIM := Vector2(0.51, 0.615)            ## the edge of the cloth, seen from the hand: how far out, how high
const CROOK := 0.115                         ## the handle below the hand
const LYING := 0.96                          ## radians: on the rim and the handle at once
const PICK := 0.75                           ## seconds into getting up, when they take it
const GATHER := 0.5                          ## seconds from the ground into the hand

var weather: Weather
var _mat := StandardMaterial3D.new()
var _meshes: Array[ArrayMesh] = []
var _up := {}                                ## body: its umbrella
var _loose := {}                             ## body: Loose, while it is not in the hand

## An umbrella nobody holds. The cloth brakes it, so it comes down slowly.
class Loose:
	var at := Vector3.ZERO                   ## where the hand was
	var v := Vector3.ZERO
	var way := Vector3.FORWARD               ## the side it tips over to
	var lean := 0.1
	var turn := 0.0
	var ground := 0.0
	var lies := false
	var back := -1.0                         ## 0 to 1 on its way into the hand

	func _init(from: Vector3, push: Vector3, ground_: float) -> void:
		at = from
		ground = ground_
		v = push.limit_length(4.6) * 1.05 + Vector3.UP * 2.1
		var flat := Vector3(push.x, 0.0, push.z)
		way = flat.normalized() if flat.length() > 0.01 else Vector3.FORWARD

	## How high the hand's place is above the ground when it touches it, leaning like this.
	static func rest(lean_: float) -> float:
		return maxf(CROOK * cos(lean_), RIM.x * sin(lean_) - RIM.y * cos(lean_))

	func fly(dt: float, space: PhysicsDirectSpaceState3D) -> void:
		lean = move_toward(lean, LYING, dt * 1.9)
		if space and not lies:
			var middle := at + pose().y * 0.6
			var ahead := Vector3(v.x, 0.0, v.z)
			if ahead.length() > 0.2:
				var wall := space.intersect_ray(PhysicsRayQueryParameters3D.create(middle, middle + ahead.normalized() * (RIM.x + ahead.length() * dt), Tumble.HITS))
				if wall:
					v = v.bounce(wall.normal) * 0.3
			var below := space.intersect_ray(PhysicsRayQueryParameters3D.create(at + Vector3.UP * 0.4, at + Vector3.DOWN * 4.0, Tumble.HITS))
			if below:
				ground = below.position.y
		v.y -= 9.81 * dt
		v *= exp(-3.0 * dt)
		at += v * dt
		var low := ground + rest(lean)
		if at.y <= low:
			at.y = low
			v = Vector3(v.x, 0.0, v.z) * exp(-4.0 * dt)
			turn += v.length() * dt * 1.5
			lies = lean >= LYING and v.length() < 0.05

	func pose() -> Basis:
		return Basis(Vector3.UP.cross(way).normalized(), lean) * Basis(Vector3.UP, turn)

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
		var i := crowd.walkers.find_custom(func(x: Crowd.Walker) -> bool: return x.body == b)
		var w: Crowd.Walker = crowd.walkers[i] if i >= 0 else null
		var open := w != null and not w.off and (weather.rain > 0.0 or weather.falling.rehearsing)
		if w and w.tumble and w.tumble.rising < PICK and not _loose.has(b):
			_loose[b] = Loose.new(m.global_position, w.tumble.push, b.global_position.y)
			b.touch = null
			m.top_level = true
			m.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
		if _loose.has(b) and _off_hand(b, m, w, open, dt):
			continue
		var k := move_toward(m.scale.x, 1.0 if open else 0.1, dt * 2.6)
		if not open and k <= 0.12:
			b.touch = null
			m.queue_free()
			_up.erase(b)
			continue
		if w and w.tumble: # not on their feet yet: it stays folded
			k = 0.12
		else:
			b.touch = b.global_transform * (HAND * b.size)
		m.scale = Vector3(k, lerpf(1.12, 1.0, k), k)
		m.position = b.to_local(b.palm().origin)
		m.rotation = Vector3(0.10, 0.0, 0.05)   # leans back over the head

## One that lies about or is being picked up. False once it is in the hand again.
func _off_hand(b: Actor, m: MeshInstance3D, w: Crowd.Walker, open: bool, dt: float) -> bool:
	var l: Loose = _loose[b]
	if not open: # they are gone, or the rain is over
		var k := move_toward(m.scale.x, 0.1, dt * 2.6)
		if k <= 0.12:
			m.queue_free()
			_up.erase(b)
			_loose.erase(b)
		else:
			m.global_transform = Transform3D(l.pose() * Basis.from_scale(Vector3(k, 1.0, k)), l.at)
		return true
	if l.back < 0.0:
		l.fly(dt, b.get_world_3d().direct_space_state)
		m.global_transform = Transform3D(l.pose() * Basis.from_scale(Vector3(m.scale.x, 1.0, m.scale.x)), l.at)
		if w.tumble == null or w.tumble.rising >= PICK:
			l.back = 0.0
		return true
	l.back = minf(l.back + dt / GATHER, 1.0)
	var s := smoothstep(0.0, 1.0, l.back)
	var shut := lerpf(1.0, 0.12, minf(s * 1.6, 1.0))
	var at := l.at.lerp(b.palm().origin, s) + Vector3.UP * sin(s * PI) * 0.12
	m.global_transform = Transform3D(l.pose().slerp(b.global_basis.orthonormalized(), s) * Basis.from_scale(Vector3(shut, 1.0, shut)), at)
	if l.back < 1.0:
		return true
	_loose.erase(b)
	m.top_level = false
	m.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_INHERIT
	m.scale = Vector3(0.12, 1.0, 0.12)
	return false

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
