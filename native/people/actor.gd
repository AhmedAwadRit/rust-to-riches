class_name Actor
extends Figure
## A body that lives: goes from pose to pose, breathes, shifts its weight, looks, blinks, talks and walks wherever its node is moved.
## The feet belong to the world: a foot that stands stays where it is until it takes a step, however the node moves or turns.

signal acted

## what the face does in each mood
const MOODS := {
	"neutral": {},
	"happy": {"smile": 1.0, "squint": 0.42, "brow_up": 0.2},
	"annoyed": {"brow_down": 0.6, "press": 0.45, "frown": 0.3, "squint": 0.28, "sneer": 0.12},
	"angry": {"brow_down": 1.0, "squint": 0.4, "sneer": 0.5, "frown": 0.45, "wide_mouth": 0.15},
	"shocked": {"brow_up": 0.95, "wide": 0.9, "open": 0.42, "brow_worry": 0.3},
	"thinking": {"brow_one": 0.55, "press": 0.35, "squint": 0.22, "brow_down": 0.15},
	"sad": {"brow_worry": 0.8, "frown": 0.55, "squint": 0.1}}
## how much of the arms is free to swing and to talk with (right, left), and how much the head may turn
const FREE := {"neutral": [1.0, 1.0, 1.0], "pointing": [0.0, 1.0, 1.0], "handshake": [0.0, 1.0, 1.0], "phone": [0.0, 0.0, 0.45], "thinking": [0.0, 0.0, 0.5], "watch": [0.0, 1.0, 0.0], "knock": [0.0, 1.0, 1.0], "crouch": [0.0, 0.0, 0.8], "bend": [0.0, 0.0, 0.8]}
const SPINE: Array[String] = ["spine_01", "spine_02", "spine_03", "neck_01", "head"]
const SWING := 0.39          ## part of a stride in which a foot is in the air
const SIDE: Array[String] = ["r", "l"]
const X := Vector3.RIGHT
const Y := Vector3.UP
const Z := Vector3.BACK

class Foot:
	var at := Transform3D()     ## in the world: the ankle above the place where the foot stands, sole flat
	var up := 0.0               ## heel lifted, in degrees; below 0 the toes are lifted
	var lift := 0.0
	var home := Transform3D()   ## where the pose wants it, seen from the node
	var home_up := 0.0
	var from := Transform3D()
	var from_up := 0.0
	var t := -1.0               ## 0..1 while in the air
	var dur := 0.4
	var rest := 0.0             ## seconds since it came down

var id := ""                    ## whose body it is: the voice belongs to it too
var pose_now := ""
var mood_now := "neutral"
var size := 1.0                 ## 1 for a person of 1.75 m
var detail := 1.0               ## seconds are saved on people far away; below 0.5 no face
var gaze: Variant = null        ## Vector3 in the world, or null
var speed := 0.0
var lean := 0.0                 ## how far the talk leans in, 0..1

var _poses := {}
var _from: Array[Quaternion] = []
var _to: Array[Quaternion] = []
var _q: Array[Quaternion] = []
var _lag := PackedFloat32Array()
var _hip := Vector3.ZERO
var _hip_from := Vector3.ZERO
var _hip_to := Vector3.ZERO
var _free := Vector3.ONE
var _free_from := Vector3.ONE
var _free_to := Vector3.ONE
var _bt := 9.0
var _blend := 0.6
var _feet: Array[Foot] = [Foot.new(), Foot.new()]
var touch: Variant = null    ## a point in the world for the right hand: the knuckles go there, or point there if it is too far
var _touch_w := 0.0
var _touched := Vector3.ZERO
var _loose := true
var _last := Vector3.ZERO
var _vel := Vector3.ZERO
var _phase := 0.0
var _go := 0.0
var _drop := 0.0
var _clock := 0.0
var _rng := RandomNumberGenerator.new()
var _shift := 0.0
var _shift_to := 0.0
var _shift_t := 0.0
var _yaw := 0.0                 ## of the head, against the chest
var _pitch := 0.0
var _yaw_v := 0.0
var _pitch_v := 0.0
var _gaze_w := 0.0
var _dart := Vector2.ZERO
var _dart_t := 0.0
var _blink := 0.0
var _blink_t := 2.0
var _mood := {}
var _shape := {}                ## name -> index
var _shown := {}
var _talk := 0.0
var _syl := 0.0
var _mouth := Vector3.ZERO      ## open, round, wide
var _beat := Vector2.ZERO
var _beat_to := Vector2.ZERO
var _beat_t := 0.0
var _act := ""
var _act_t := 0.0
var _act_len := 1.0
var _leg := Vector2.ZERO
var _rel := {}                  ## name -> rest seen from the parent
var _ball := Vector3.ZERO       ## ball of the foot seen from the ankle, and the height of the ankle in y
var _heel := Vector3.ZERO
var _eye := Vector3.ZERO

func bring(id_: String) -> bool:
	if not build(id_):
		return false
	id = id_
	_rng.seed = hash(id)
	_clock = _rng.randf() * 10.0
	_poses = data.get_meta("poses", {})
	var parents: PackedInt32Array = data.get_meta("parents")
	for i in rest.size():
		_rel[skeleton.get_bone_name(i)] = rest[parents[i]].affine_inverse() * rest[i] if parents[i] >= 0 else rest[i]
		_q.append(Quaternion.IDENTITY)
		_lag.append(_lateness(skeleton.get_bone_name(i)))
	_from = _q.duplicate()
	_to = _q.duplicate()
	_leg = Vector2(rest[bone.thigh_r].origin.distance_to(rest[bone.calf_r].origin), rest[bone.calf_r].origin.distance_to(rest[bone.foot_r].origin))
	var a := rest[bone.foot_r].origin
	var b := rest[bone.ball_r].origin
	_ball = Vector3(0, Vector2(b.x - a.x, b.z - a.z).length(), b.y - a.y)
	_heel = Vector3(0, -0.05, -a.y)
	_eye = (rest[bone.eye_r].origin + rest[bone.eye_l].origin) * 0.5
	size = _eye.y / 1.63
	for i in face.get_blend_shape_count():
		_shape[String((face.mesh as ArrayMesh).get_blend_shape_name(i))] = i
	pose("neutral", 0.0)
	return true

func _lateness(n: String) -> float:
	for k: Array in [["clavicle", 0.04], ["upperarm", 0.05], ["lowerarm", 0.12], ["hand", 0.2], ["thumb", 0.26], ["index", 0.24], ["middle", 0.26], ["ring", 0.28], ["pinky", 0.3], ["spine", 0.02], ["neck", 0.08], ["head", 0.1]]:
		if n.begins_with(k[0]):
			return k[1]
	return 0.0

func poses() -> Array:
	return _poses.keys()

## Goes to a pose. Without a time it takes as long as the way is far.
func pose(name_: String, blend := -1.0) -> void:
	if not _poses.has(name_):
		name_ = "neutral"
	if name_ == pose_now or not _poses.has(name_):
		return
	pose_now = name_
	_fingers_set = false
	var d: PackedFloat32Array = _poses[name_]
	_from = _q.duplicate()
	_hip_from = _hip
	_free_from = _free
	_hip_to = Vector3(d[0], d[1], d[2])
	for f in 2:
		var o := 3 + f * 8
		_feet[f].home = Transform3D(Basis(Quaternion(d[o + 3], d[o + 4], d[o + 5], d[o + 6]).normalized()), Vector3(d[o], d[o + 1], d[o + 2]))
		_feet[f].home_up = d[o + 7]
	var far := 0.0
	for i in _to.size():
		var o := 19 + i * 4
		_to[i] = Quaternion(d[o], d[o + 1], d[o + 2], d[o + 3]).normalized()
		if _lag[i] <= 0.12:
			far = maxf(far, _from[i].angle_to(_to[i]))
	var fr: Array = FREE.get(name_, [0.0, 0.0, 1.0])
	_free_to = Vector3(fr[0], fr[1], fr[2])
	_blend = blend if blend >= 0.0 else clampf(0.42 + far * 0.24 + _hip_from.distance_to(_hip_to) * 0.7, 0.4, 1.3)
	_bt = 0.0
	if _blend <= 0.0:
		_blend = 0.001
		_mix(1.0)
	if name_ == "handshake":
		act.call_deferred("pump", 1.5, 0.55)
	if name_ == "phone" and _phone == null:
		_phone = _brick_phone()

## A cordless telephone of 1994, lying in the right hand the way the pose holds it (see ear_point in person_pose.py).
func _brick_phone() -> Node3D:
	var hold := BoneAttachment3D.new()
	hold.bone_name = "hand_r"
	skeleton.add_child(hold)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var ring := func(w: float, h: float, z: float, cut: float) -> Array[Vector3]:
		return [Vector3(w - cut, -h, z), Vector3(w, -h + cut, z), Vector3(w, h - cut, z), Vector3(w - cut, h, z), Vector3(-w + cut, h, z), Vector3(-w, h - cut, z), Vector3(-w, -h + cut, z), Vector3(-w + cut, -h, z)]
	# the phone, then the battery on its back
	for b: Array in [[0.026, 0.088, -0.013, 0.010, 0.0], [0.022, 0.052, 0.009, 0.019, -0.022]]:
		var rings: Array = [ring.call(b[0] - 0.004, b[1] - 0.004, b[2], 0.007), ring.call(b[0], b[1], b[2] + 0.004, 0.009), ring.call(b[0], b[1], b[3] - 0.004, 0.009), ring.call(b[0] - 0.004, b[1] - 0.004, b[3], 0.007)]
		var up := Vector3(0, b[4], 0)
		for r in 3:
			for i in 8:
				var j := (i + 1) % 8
				for v: Vector3 in [rings[r][i], rings[r + 1][j], rings[r][j], rings[r][i], rings[r + 1][i], rings[r + 1][j]]:
					st.add_vertex(v + up)
		for i in range(1, 7):
			for v: Vector3 in [rings[0][0], rings[0][i], rings[0][i + 1], rings[3][0], rings[3][i + 1], rings[3][i]]:
				st.add_vertex(v + up)
	st.generate_normals()
	var plastic := StandardMaterial3D.new()
	plastic.albedo_color = Color("1f2022")
	plastic.roughness = 0.5
	plastic.cull_mode = BaseMaterial3D.CULL_DISABLED
	var m := MeshInstance3D.new()
	m.mesh = st.commit()
	m.material_override = plastic
	m.transform = Transform3D(Basis(Quaternion(0.0289, -0.1379, 0.4248, 0.8943).normalized()), Vector3(-0.004, 0.088, -0.031) * size)
	hold.add_child(m)
	var rod := MeshInstance3D.new()
	var c := CylinderMesh.new()
	c.top_radius = 0.0032
	c.bottom_radius = 0.0042
	c.height = 0.075
	c.radial_segments = 8
	rod.mesh = c
	rod.material_override = plastic
	rod.position = Vector3(0.017, 0.122, 0.002)
	for g: GeometryInstance3D in [m, rod]:   # too small to matter from farther away
		g.visibility_range_end = Figure.NEAR if g == rod else Figure.MID
		g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.add_child(rod)
	return hold

## Straight into a pose, for pictures.
func still(name_: String, mood_: String, at: Transform3D) -> void:
	pose_now = ""
	pose(name_, 0.0)
	_loose = true
	mood(mood_)
	for i in 45:
		live(0.03, at)

## A first pose right after coming, so that nobody is seen with the arms spread before the first step of time.
func settle(at: Transform3D) -> void:
	for i in 4:
		live(0.05, at)
	_loose = true

func mood(name_: String) -> void:
	mood_now = name_
	_mood = MOODS.get(name_, {})

func say(sec: float) -> void:
	_talk = maxf(sec, 0.0)

func talking() -> bool:
	return _talk > 0.0

## One small movement on top of the pose: nod, shake, shrug, pump, knock, duck, wag. Can be awaited.
func act(name_: String, sec := 1.1, wait := 0.0) -> void:
	_act = name_
	_act_len = sec
	_act_t = -wait
	await acted

## Middle of the face in the world.
func face_point() -> Vector3:
	if skeleton == null or not is_inside_tree():
		return position + Vector3(0, 1.62, 0)
	return get_global_transform_interpolated() * (skeleton.get_bone_global_pose(bone.head) * (rest[bone.head].affine_inverse() * (_eye + Vector3(0, -0.02, -0.07))))

## Where a voice comes from.
func head_point() -> Vector3:
	return face_point()

## The same before they have moved, seen from their feet.
func face_rest() -> Vector3:
	return _eye + Vector3(0, -0.02, -0.07)

## The palm of a hand in the world: y along the fingers, z out of the back of the hand.
func palm(side := "r") -> Transform3D:
	return get_global_transform_interpolated() * skeleton.get_bone_global_pose(bone["hand_" + side]) * Transform3D(Basis.IDENTITY, Vector3(0, 0.085, -0.02) * size)

func _soft(k: float) -> float:
	k = clampf(k, 0.0, 1.0)
	return k * k * k * (k * (k * 6.0 - 15.0) + 10.0)

func _mix(k: float) -> void:
	for i in _q.size():
		_q[i] = _from[i].slerp(_to[i], _soft((k * 1.3 - _lag[i]) if k < 1.0 else 1.0))
	var s := _soft(k * 1.15)
	_hip = _hip_from.lerp(_hip_to, s)
	_free = _free_from.lerp(_free_to, s)

## Moves everything on by dt. `at` is where the node is, as it is shown.
func live(dt: float, at: Transform3D) -> void:
	_clock += dt
	if _loose or at.origin.distance_to(_last) > 1.2:
		_plant(at)
	var v := (at.origin - _last) / maxf(dt, 0.001)
	v.y = 0.0
	v = v.limit_length(4.0)   # being moved aside in one go is no running
	var from := _last
	_last = at.origin
	_vel = _vel.lerp(v, 1.0 - exp(-dt * 14.0))
	speed = _vel.length()
	if _bt < 1.0:
		_bt = minf(1.0, _bt + dt / _blend)
		_mix(_bt)
	if _phone:
		_phone.visible = (_bt > 0.45) if pose_now == "phone" else (_bt < 0.45)
	# A foot lands only if somebody looks while it is in the air. With few frames a whole step would pass unseen and the foot stay behind.
	var parts := clampi(ceili(dt / 0.05), 1, 12)
	for i in parts:
		_walk(dt / parts, Transform3D(at.basis, from.lerp(at.origin, (i + 1.0) / parts)))
	_minds(dt, at)
	_stand(dt, at)
	if detail >= 0.5:
		_faces(dt)

func _plant(at: Transform3D) -> void:
	_loose = false
	_last = at.origin
	_vel = Vector3.ZERO
	for f in _feet:
		f.at = at * f.home
		f.up = f.home_up
		f.lift = 0.0
		f.t = -1.0

func _turned(a: Transform3D, b: Transform3D) -> float:
	return rad_to_deg(Vector2(a.basis.y.x, a.basis.y.z).angle_to(Vector2(b.basis.y.x, b.basis.y.z)))

func _between(a: Transform3D, b: Transform3D, k: float) -> Transform3D:
	return Transform3D(Basis(a.basis.get_rotation_quaternion().slerp(b.basis.get_rotation_quaternion(), k)), a.origin.lerp(b.origin, k))

func _walk(dt: float, at: Transform3D) -> void:
	var going := speed > (0.12 if _go > 0.0 else 0.2)
	if going:
		var dir := _vel / speed
		if _go <= 0.0:
			# The foot that is farther behind goes first.
			var b0 := (_feet[0].at.origin - at.origin).dot(dir)
			var b1 := (_feet[1].at.origin - at.origin).dot(dir)
			_phase = 0.0 if b0 < b1 else 0.5
		_go = minf(1.0, _go + dt * 3.5)
		var stride := size * clampf(0.60 + 0.62 * speed, 0.55, 2.0)
		_phase = fposmod(_phase + speed * dt / stride, 1.0)
		for i in 2:
			var f := _feet[i]
			var p := fposmod(_phase - 0.5 * i, 1.0)
			if p < SWING:
				if f.t < 0.0:
					f.from = f.at
					f.from_up = f.up
				f.t = p / SWING
				var land := at * f.home
				var side := at.basis.x * (0.075 if i == 0 else -0.075) * size
				var yaw := atan2(-at.basis.z.x, -at.basis.z.z)
				land.origin = at.origin + side + _vel * ((SWING - p) * stride / speed) + dir * stride * (1.0 - SWING) * 0.44
				land.origin.y = at.origin.y + f.home.origin.y
				var ground := Vector3(sin(yaw + (-0.1 if i == 0 else 0.1)), 0, cos(yaw + (-0.1 if i == 0 else 0.1)))
				land.basis = Basis(ground.cross(Y), ground, Y)
				var k := f.t
				f.at = _between(f.from, land, lerpf(k, k * k * (3.0 - 2.0 * k), 0.7))
				f.lift = sin(PI * k) * 0.05 * size * clampf(speed, 0.5, 1.3)
				f.up = lerpf(f.from_up, 0.0, smoothstep(0.0, 0.5, k)) - 17.0 * smoothstep(0.5, 1.0, k)
			else:
				f.t = -1.0
				f.lift = 0.0
				f.rest = 0.0
				var s := (p - SWING) / (1.0 - SWING)
				if s < 0.16:
					f.up = minf(f.up, 0.0) * (1.0 - s / 0.16) if f.up < 0.0 else f.up
				elif s > 0.55:
					f.up = 50.0 * pow((s - 0.55) / 0.45, 1.5) * clampf(speed / 1.2, 0.4, 1.0)
				else:
					f.up = move_toward(f.up, 0.0, dt * 200.0)
		return
	_go = maxf(0.0, _go - dt * 4.0)
	var busy := _feet[0].t >= 0.0 or _feet[1].t >= 0.0
	var worst := -1
	var most := 0.045
	for i in 2:
		var f := _feet[i]
		var home := at * f.home
		if f.t >= 0.0:
			if f.dur <= 0.0:
				f.dur = 0.3
			f.t += dt / f.dur
			var k := clampf(f.t, 0.0, 1.0)
			f.at = _between(f.from, home, _soft(k) * 0.5 + k * k * (3.0 - 2.0 * k) * 0.5)
			f.lift = maxf(sin(PI * k) * (0.022 + 0.09 * f.from.origin.distance_to(home.origin)) * size, 0.0)
			f.up = lerpf(f.from_up, f.home_up, k) + 14.0 * sin(PI * k)
			if f.t >= 1.0:
				f.t = -1.0
				f.lift = 0.0
				f.rest = 0.0
			continue
		f.rest += dt
		f.up = lerpf(f.up, f.home_up, 1.0 - exp(-dt * 9.0))
		var off := Vector2(f.at.origin.x - home.origin.x, f.at.origin.z - home.origin.z).length() + absf(_turned(f.at, home)) * 0.0035
		if off > most and _feet[1 - i].rest > 0.05:
			most = off
			worst = i
	if worst >= 0 and not busy:
		var f := _feet[worst]
		f.from = f.at
		f.from_up = f.up
		f.t = 0.0
		f.dur = clampf(0.3 + 0.35 * most, 0.3, 0.55)

## What goes on in the head: where to look, when to blink, what the hands say while talking.
func _minds(dt: float, _at: Transform3D) -> void:
	_talk = maxf(0.0, _talk - dt)
	_shift_t -= dt
	if _shift_t <= 0.0:
		_shift_t = _rng.randf_range(3.5, 9.0)
		_shift_to = _rng.randf_range(0.35, 1.0) * (-1.0 if _shift_to > 0.0 else 1.0)
	_shift = lerpf(_shift, _shift_to, 1.0 - exp(-dt * 1.3))
	_dart_t -= dt
	if _dart_t <= 0.0:
		_dart_t = _rng.randf_range(0.35, 2.2)
		_dart = Vector2(_rng.randf_range(-2.2, 2.2), _rng.randf_range(-2.6, 1.4))
		if mood_now == "thinking" and _rng.randf() < 0.55:
			_dart = Vector2(_rng.randf_range(9.0, 17.0) * (1.0 if _rng.randf() < 0.7 else -1.0), _rng.randf_range(4.0, 12.0))
			_dart_t = _rng.randf_range(0.8, 1.8)
		elif _rng.randf() < 0.12:
			_dart = Vector2(_rng.randf_range(-9.0, 9.0), _rng.randf_range(-9.0, 3.0))
		if _dart.length() > 7.0 and _blink_t > 0.4:
			_blink_t = 0.0
	_beat_t -= dt
	if _beat_t <= 0.0:
		_beat_t = _rng.randf_range(0.35, 0.95)
		_beat_to = Vector2.ZERO
		if _talk > 0.25:
			_beat_to = Vector2(_rng.randf_range(0.15, 1.0) if _rng.randf() < 0.75 else 0.0, _rng.randf_range(0.1, 0.8) if _rng.randf() < 0.4 else 0.0)
	_beat = _beat.lerp(_beat_to, 1.0 - exp(-dt * 6.5))
	if _act != "":
		_act_t += dt
		if _act_t >= _act_len:
			_act = ""
			acted.emit()

func _put(n: String, q: Quaternion) -> void:
	skeleton.set_bone_pose_rotation(bone[n], q)

func _stand(dt: float, at: Transform3D) -> void:
	var inv := at.affine_inverse()
	var walk := _soft(_go)
	var still := 1.0 - walk
	var breath := sin(_clock * (1.55 if walk < 0.5 else 2.6)) * (1.0 + 0.5 * walk)
	var turn := TAU * (_phase - 0.42)
	var step := cos(turn)
	# ---- hips
	var hip := _hip
	hip.x += _shift * 0.016 * size * still - 0.017 * size * cos(TAU * (_phase - 0.2)) * walk
	hip.y += (-0.014 + 0.013 * cos(2.0 * TAU * (_phase - 0.2))) * size * walk
	hip.z += (sin(_clock * 0.61) * 0.004 * still - 0.02 * walk) * size
	var duck := 0.0
	if _act == "duck" and _act_t > 0.0:
		duck = smoothstep(0.0, 0.16, _act_t / _act_len) * (1.0 - smoothstep(0.62, 1.0, _act_t / _act_len))
		hip += Vector3(0.0, -0.27, 0.13) * size * duck
	var stood := (_turned(at * _feet[0].home, _feet[0].at) + _turned(at * _feet[1].home, _feet[1].at)) * 0.5
	var hq := Quaternion(Y, deg_to_rad(clampf(-stood * 0.55, -30.0, 30.0) * still + 5.0 * step * walk)) * Quaternion(Z, deg_to_rad(_shift * 1.3 * still - 2.4 * cos(TAU * (_phase - 0.2)) * walk)) * _q[bone.pelvis]
	# ---- feet, and how low the hips have to come so both can reach
	var ankle: Array[Vector3] = [Vector3.ZERO, Vector3.ZERO]
	var sole: Array[Quaternion] = [Quaternion.IDENTITY, Quaternion.IDENTITY]
	var joint: Array[Vector3] = [Vector3.ZERO, Vector3.ZERO]
	var need := 0.0
	for i in 2:
		var f := _feet[i]
		var t := inv * f.at
		var fq := t.basis.get_rotation_quaternion()
		var piv := _ball if f.up > 0.0 else _heel
		var rq := fq * Quaternion(X, deg_to_rad(-f.up))
		ankle[i] = t.origin + Vector3(0, f.lift, 0) + fq * piv - rq * piv
		sole[i] = rq
		joint[i] = hq * (_rel["thigh_" + SIDE[i]] as Transform3D).origin
		var d := Vector2(joint[i].x + hip.x - ankle[i].x, joint[i].z + hip.z - ankle[i].z).length()
		var reach := (_leg.x + _leg.y) * lerpf(0.9975, 0.99, walk)
		need = minf(need, ankle[i].y + sqrt(maxf(reach * reach - d * d, 0.01)) - joint[i].y - hip.y)
	_drop = lerpf(_drop, need, 1.0 - exp(-dt * 28.0))
	hip.y += _drop
	skeleton.set_bone_pose_position(bone.pelvis, hip)
	_put("pelvis", hq)
	for i in 2:
		var s := SIDE[i]
		var a := hip + joint[i]
		var to := ankle[i] - a
		var l := minf(to.length(), (_leg.x + _leg.y) * 0.998)
		to = to.normalized()
		var c := clampf((_leg.x * _leg.x + l * l - _leg.y * _leg.y) / (2.0 * _leg.x * l), -1.0, 1.0)
		var flat := sole[i] * Y
		var pole := Vector3(flat.x, 0, flat.z).normalized() + Vector3(0.12 if i == 0 else -0.12, 0, 0)
		if pose_now == "crouch" and i == 1:
			pole += Vector3(-0.1, -0.35, -0.3)
		pole = (pole - to * pole.dot(to)).normalized()
		var knee := a + to * _leg.x * c + pole * _leg.x * sqrt(maxf(0.0, 1.0 - c * c))
		var q1 := _along((knee - a).normalized(), pole)
		var q2 := _along((a + to * l - knee).normalized(), pole)
		_put("thigh_" + s, hq.inverse() * q1)
		_put("calf_" + s, q1.inverse() * q2)
		_put("foot_" + s, q2.inverse() * sole[i])
		_put("ball_" + s, (_rel["ball_" + s] as Transform3D).basis.get_rotation_quaternion() * Quaternion(X, deg_to_rad(maxf(_feet[i].up, 0.0) * 0.9)))
	# ---- back
	var nod := 0.0
	var no := 0.0
	var shrug := 0.0
	var pump := 0.0
	var knock := 0.0
	var wag := 0.0
	if _act != "" and _act_t > 0.0:
		var k := _act_t / _act_len
		var env := sin(PI * k)
		match _act:
			"nod":
				nod = -9.0 * sin(k * TAU * 1.5) * env
			"shake":
				no = 15.0 * sin(k * TAU * 2.0) * env
			"shrug":
				shrug = env
			"pump":
				pump = sin(k * TAU * 3.0) * env
			"knock":
				knock = pow(maxf(0.0, sin(k * TAU * 3.0)), 2.0)
			"wag":
				wag = smoothstep(0.0, 0.2, k) * (1.0 - smoothstep(0.8, 1.0, k))
				no = 8.0 * sin(k * TAU * 3.0) * wag
	if _talk > 0.0:
		nod += sin(_clock * 3.1) * 1.4 + sin(_clock * 5.3 + 1.0) * 1.0 - _beat.x * 2.5
		no += sin(_clock * 1.7) * 2.2
	var c1 := Quaternion(Y, deg_to_rad(-3.0 * step * walk)) * Quaternion(Z, deg_to_rad(-_shift * 0.8 * still)) * Quaternion(X, deg_to_rad(-1.2 * walk - 13.0 * duck))
	var back := hq
	for i in 3:
		var q := _q[bone[SPINE[i]]] * c1
		if i > 0:
			q = q * Quaternion(X, deg_to_rad(0.45 * breath - lean * 2.0))
		back = back * q
		_put(SPINE[i], q)
	# ---- head and eyes
	var fw := _free.z
	var want := Vector2.ZERO
	var own := _q[bone.neck_01] * _q[bone.head]
	var tilt := own.get_euler().z
	var chest := back.get_euler()
	var seen := false
	var neck_at := hip + back * Vector3(0, 0.5 * size, 0)
	if gaze != null and fw > 0.0:
		var d: Vector3 = inv * (gaze as Vector3) - Vector3(neck_at.x, neck_at.y + 0.12 * size, neck_at.z)
		want = Vector2(rad_to_deg(angle_difference(chest.y, atan2(-d.x, -d.z))), rad_to_deg(atan2(d.y, Vector2(d.x, d.z).length()) - chest.x))
		seen = absf(want.x) < 100.0 and d.length() > 0.2
	_gaze_w = move_toward(_gaze_w, fw if seen else 0.0, dt * 3.0)
	var head_to := Vector2(clampf(want.x * 0.82, -62.0, 62.0), clampf(want.y * 0.75, -42.0, 32.0)) if seen else Vector2(_yaw, _pitch) * (1.0 - minf(1.0, dt * 2.0))
	# A spring, so the head starts and stops softly.
	_yaw_v += ((head_to.x - _yaw) * 70.0 - _yaw_v * 15.0) * minf(dt, 0.04)
	_pitch_v += ((head_to.y - _pitch) * 70.0 - _pitch_v * 15.0) * minf(dt, 0.04)
	_yaw += _yaw_v * minf(dt, 0.04)
	_pitch += _pitch_v * minf(dt, 0.04)
	var look_q := Quaternion(Y, deg_to_rad(_yaw)) * Quaternion(X, deg_to_rad(_pitch)) * Quaternion(Z, tilt)
	var total := own.slerp(look_q, _soft(_gaze_w) * (1.0 if fw > 0.6 else 0.7))
	total = total * Quaternion(Y, deg_to_rad(no + sin(_clock * 0.47) * 1.3)) * Quaternion(X, deg_to_rad(nod + sin(_clock * 0.71) * 0.9 - 0.8 * breath)) * Quaternion(Z, deg_to_rad(sin(_clock * 0.39 + 2.0) * 1.2 + _shift * 0.6))
	var neck := Quaternion.IDENTITY.slerp(total, 0.42)
	_put("neck_01", neck)
	_put("head", neck.inverse() * total)
	if detail >= 0.5:
		var e := Vector2.ZERO
		if seen:
			var he := total.get_euler()
			e = Vector2(clampf(want.x - rad_to_deg(he.y), -30.0, 30.0), clampf(want.y - rad_to_deg(he.x), -22.0, 18.0)) * _gaze_w
		elif pose_now == "watch":
			e.y = -14.0
		e += _dart
		_look = _look.lerp(e, 1.0 - exp(-dt * 38.0))
		var eq := Quaternion(Y, deg_to_rad(_look.x)) * Quaternion(X, deg_to_rad(_look.y))
		_put("eye_r", eq)
		_put("eye_l", eq)
	# ---- shoulders and arms
	for i in 2:
		var s := SIDE[i]
		var sg := 1.0 if i == 0 else -1.0
		var free: float = _free[i]
		var cl := Quaternion(Z, deg_to_rad(sg * (0.55 * breath + 11.0 * shrug))) * _q[bone["clavicle_" + s]]
		_put("clavicle_" + s, cl)
		var beat: float = _beat[i] * free * still
		var amp := (5.0 + 10.5 * minf(speed, 2.2)) * walk * free
		var fwd := -sg * step * amp + 13.0 * beat + shrug * 6.0 * free
		var out := sg * (1.5 * walk + 3.0 * beat) * free
		var bend := (7.0 + 9.0 * maxf(0.0, -sg * step)) * walk * free + 58.0 * beat + 40.0 * shrug * free
		if i == 0:
			fwd += pump * 4.0 + knock * 3.0
			bend += pump * 7.0 - knock * 16.0
			fwd += wag * 38.0
			bend += wag * 72.0
			out += wag * 14.0 * sin(_clock * 15.0)
		fwd += duck * 52.0
		bend += duck * 88.0
		var up := cl.inverse() * Quaternion(Z, deg_to_rad(out)) * Quaternion(X, deg_to_rad(fwd)) * cl * _q[bone["upperarm_" + s]]
		_put("upperarm_" + s, up)
		_put("lowerarm_" + s, _q[bone["lowerarm_" + s]] * Quaternion(X, deg_to_rad(bend)))
		var loose := sin(_clock * 0.9 + i * 2.0) * 1.5 * free + (sin(turn + 0.8) * -sg * 5.0) * walk * free - beat * 8.0
		_put("hand_" + s, _q[bone["hand_" + s]] * Quaternion(X, deg_to_rad(loose)))
	_touch_w = move_toward(_touch_w, 0.0 if touch == null else 1.0, dt * 2.2)
	if touch != null:
		_touched = touch
	if _touch_w > 0.0:
		_reach(inv * _touched, _soft(_touch_w), knock)
	if _bt < 1.0 or not _fingers_set:
		_fingers_set = _bt >= 1.0
		for i in rest.size():
			var n := skeleton.get_bone_name(i)
			if _lag[i] > 0.22 or n.contains("twist"):
				skeleton.set_bone_pose_rotation(i, _q[i])

var _look := Vector2.ZERO
var _phone: Node3D
var _fingers_set := false

## The right arm on top of its pose, so that the knuckles meet a point of the figure's space. knock: 1 is drawn back.
func _reach(p: Vector3, w: float, knock: float) -> void:
	var a := skeleton.get_bone_global_pose(bone.upperarm_r)
	var b := skeleton.get_bone_global_pose(bone.lowerarm_r)
	var c := skeleton.get_bone_global_pose(bone.hand_r)
	var tip := c * (Vector3(0, 0.085, 0) * size)
	var l1 := a.origin.distance_to(b.origin)
	var l2 := b.origin.distance_to(tip)
	var to := p - a.origin
	var l := clampf(to.length() - knock * 0.06, 0.2 * size, (l1 + l2) * 0.985)
	to = to.normalized()
	var pole := Vector3(0.55, -1.0, 0.35)
	pole = (pole - to * pole.dot(to)).normalized()
	var k := clampf((l1 * l1 + l * l - l2 * l2) / (2.0 * l1 * l), -1.0, 1.0)
	var elbow := a.origin + to * l1 * k + pole * l1 * sqrt(1.0 - k * k)
	var base := skeleton.get_bone_global_pose(bone.clavicle_r).basis.get_rotation_quaternion()
	var qa := a.basis.get_rotation_quaternion()
	var qb := b.basis.get_rotation_quaternion()
	var na := Quaternion((b.origin - a.origin).normalized(), (elbow - a.origin).normalized()) * qa
	var turned := na * qa.inverse()
	var nb := Quaternion((turned * (tip - b.origin)).normalized(), (a.origin + to * l - elbow).normalized()) * turned * qb
	_put("upperarm_r", (base.inverse() * qa).slerp(base.inverse() * na, w))
	_put("lowerarm_r", (qa.inverse() * qb).slerp(na.inverse() * nb, w))

func _along(y: Vector3, front: Vector3) -> Quaternion:
	var z := (front - y * front.dot(y)).normalized()
	return Basis(y.cross(z), y, z).get_rotation_quaternion()

func _faces(dt: float) -> void:
	_blink_t -= dt
	if _blink_t <= 0.0:
		_blink += dt / 0.07
		if _blink >= 1.0:
			_blink = 1.0
			_blink_t = _rng.randf_range(1.8, 5.5) if _rng.randf() > 0.12 else 0.16
	else:
		_blink = maxf(0.0, _blink - dt / 0.13)
	_syl -= dt
	if _syl <= 0.0:
		if _talk > 0.0:
			_syl = _rng.randf_range(0.09, 0.2)
			_mouth = Vector3(_rng.randf_range(0.08, 0.55), _rng.randf_range(0.2, 0.7) if _rng.randf() < 0.3 else 0.0, _rng.randf_range(0.0, 0.45))
			if _rng.randf() < 0.14:
				_mouth = Vector3(0.0, 0.0, 0.1)
				_syl = _rng.randf_range(0.14, 0.32)
		else:
			_mouth = Vector3.ZERO
			_syl = 0.05
	for n: String in _shape:
		var to: float = _mood.get(n, 0.0)
		var rate := 7.0
		match n:
			"blink":
				to = clampf(_blink + clampf(-_look.y * 0.016, 0.0, 0.35), 0.0, 1.0)
				rate = 90.0
			"squint", "wide":
				to *= 1.0 - _blink
				rate = 40.0
			"open":
				to = _mouth.x if _talk > 0.0 else to
				rate = 20.0
			"round":
				to = _mouth.y
				rate = 16.0
			"wide_mouth":
				to = maxf(_mouth.z, to)
				rate = 14.0
			"press", "frown", "smile":
				to *= 0.45 if _talk > 0.0 else 1.0
			"brow_up":
				to += _beat.x * 0.3 if _talk > 0.0 else 0.0
		var v: float = _shown.get(n, 0.0)
		v = lerpf(v, to, 1.0 - exp(-dt * rate))
		if absf(v - to) < 0.004:
			v = to
		if absf(v - face.get_blend_shape_value(_shape[n])) > 0.003:
			face.set_blend_shape_value(_shape[n], v)
		_shown[n] = v
