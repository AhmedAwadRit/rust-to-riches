class_name Tumble
extends RefCounted
## Somebody falls over like a sack of potatoes and gets up again. The body is fourteen points tied together, each a small ball that falls, bumps into
## the world and the cars and slides to rest; the bones follow the points. That holds on every figure and never flies apart, which ragdolls out of
## joints do not promise. It only costs something while somebody is down.
##   var t := Tumble.new(actor, push)     t.fall(dt) until it is true     t.rise_at(place)     t.rise(dt) until it is true     t.stop()

const POINTS: Array[String] = ["head", "shoulder_r", "shoulder_l", "hip_r", "hip_l", "belly", "elbow_r", "elbow_l", "hand_r", "hand_l", "knee_r", "knee_l", "foot_r", "foot_l"]
enum { HEAD, SHOULDER_R, SHOULDER_L, HIP_R, HIP_L, BELLY, ELBOW_R, ELBOW_L, HAND_R, HAND_L, KNEE_R, KNEE_L, FOOT_R, FOOT_L }
const THICK: Array[float] = [0.11, 0.1, 0.1, 0.12, 0.12, 0.1, 0.05, 0.05, 0.04, 0.04, 0.065, 0.065, 0.06, 0.06]
## How much of the push each point gets: high up all of it, the feet stay behind.
const PUSHED: Array[float] = [1.15, 1.0, 1.0, 0.5, 0.5, 0.8, 0.9, 0.9, 0.7, 0.7, 0.12, 0.12, 0.0, 0.0]
const TIES := [[SHOULDER_R, SHOULDER_L, 1.0], [HIP_R, HIP_L, 1.0], [SHOULDER_R, HIP_R, 1.0], [SHOULDER_L, HIP_L, 1.0], [SHOULDER_R, HIP_L, 1.0], [SHOULDER_L, HIP_R, 1.0],
	[BELLY, SHOULDER_R, 0.35], [BELLY, SHOULDER_L, 0.35], [BELLY, HIP_R, 0.35], [BELLY, HIP_L, 0.35], [HEAD, SHOULDER_R, 1.0], [HEAD, SHOULDER_L, 1.0], [HEAD, BELLY, 0.12],
	[SHOULDER_R, ELBOW_R, 1.0], [ELBOW_R, HAND_R, 1.0], [SHOULDER_L, ELBOW_L, 1.0], [ELBOW_L, HAND_L, 1.0], [HIP_R, KNEE_R, 1.0], [KNEE_R, FOOT_R, 1.0], [HIP_L, KNEE_L, 1.0], [KNEE_L, FOOT_L, 1.0]]
const HITS := 1 | 1 << 4       ## world and cars
const MOST := 4.6              ## meters a second, whatever hits them
const STEP := 1.0 / 60.0
const LEAST := 2.0             ## seconds they stay down
const LONGEST := 4.0
const RISE := 1.15             ## seconds from lying to crouching

var actor: Actor
var down := 0.0                ## seconds since the hit
var rising := -1.0             ## seconds since they began to get up, below 0 while they fall
var floor_y := 0.0
var speed := 0.0
var push := Vector3.ZERO       ## what hit them
var _from := Vector3.ZERO      ## where it happened
var _p := PackedVector3Array()
var _was := PackedVector3Array()
var _long := PackedFloat32Array()
var _legs := 0.0
var _owed := 0.0
var _rot := {}                 ## bone -> how it was turned in the world at the start
var _pelvis := Vector3.ZERO    ## from the middle of the hips to the pelvis bone
var _f0 := {}                  ## the frames at the start
var _lying: Array[Quaternion] = []
var _lay := Transform3D.IDENTITY
var _to := Transform3D.IDENTITY
var _stay := 2.6

func _init(who: Actor, push_: Vector3) -> void:
	actor = who
	push = push_
	var sk := actor.skeleton
	var world := sk.global_transform
	var at := func(b: String) -> Vector3: return world * sk.get_bone_global_pose(actor.bone[b]).origin
	var front := -actor.global_basis.z
	var up := Vector3.UP * 0.1 * actor.size
	for v: Vector3 in [at.call("head") + up, at.call("upperarm_r"), at.call("upperarm_l"), at.call("thigh_r"), at.call("thigh_l"), at.call("spine_02") + front * 0.13, at.call("lowerarm_r"), at.call("lowerarm_l"), at.call("hand_r"), at.call("hand_l"),
			at.call("calf_r"), at.call("calf_l"), at.call("foot_r"), at.call("foot_l")]:
		_p.append(v)
	for t: Array in TIES:
		_long.append(_p[t[0]].distance_to(_p[t[1]]))
	_legs = _p[HIP_R].distance_to(_p[KNEE_R]) + _p[KNEE_R].distance_to(_p[FOOT_R])
	_from = actor.global_position
	floor_y = _from.y
	push = push.limit_length(MOST)
	var spin := Vector3.UP.cross(push) * randf_range(-0.12, 0.12) # nobody falls quite straight
	for i in _p.size():
		var side := 1.0 if POINTS[i].ends_with("_r") else -1.0 if POINTS[i].ends_with("_l") else 0.0
		_was.append(_p[i] - (push * PUSHED[i] + spin * side + Vector3.UP * (0.9 * PUSHED[i])) * STEP)
	for b: String in ["pelvis", "spine_01", "spine_02", "spine_03", "neck_01", "head", "clavicle_r", "clavicle_l", "upperarm_r", "upperarm_l", "lowerarm_r", "lowerarm_l", "thigh_r", "thigh_l", "calf_r", "calf_l"]:
		_rot[b] = (world.basis * sk.get_bone_global_pose(actor.bone[b]).basis).get_rotation_quaternion()
	_pelvis = (at.call("pelvis") as Vector3) - (_p[HIP_R] + _p[HIP_L]) * 0.5
	_f0 = _frames()
	_stay = randf_range(LEAST + 0.2, LONGEST - 0.9)
	_wide(true)

## Lying down the body reaches farther from its node than standing.
func _wide(on: bool) -> void:
	for m: MeshInstance3D in actor.skeleton.find_children("*", "MeshInstance3D", false, false):
		m.custom_aabb = AABB(Vector3(-2.2, -1.2, -2.2), Vector3(4.4, 4.0, 4.4)) if on else Figure.ROOM

func stop() -> void:
	_wide(false)

func middle() -> Vector3:
	return (_p[HIP_R] + _p[HIP_L] + _p[SHOULDER_R] + _p[SHOULDER_L]) * 0.25

## Out of the world, or somewhere nobody falls to.
func lost() -> bool:
	var m := middle()
	return not m.is_finite() or m.y < _from.y - 2.5 or m.distance_to(_from) > 5.0

# ---------- down ----------

## True once they have lain there long enough.
func fall(dt: float) -> bool:
	down += dt
	_owed = minf(_owed + dt, STEP * 5.0)
	var space := actor.get_world_3d().direct_space_state
	while _owed >= STEP:
		_owed -= STEP
		_step(space)
	if not lost():
		_follow()
	actor._faces(dt)
	return lost() or down > LONGEST or down > _stay and speed < 0.35

func _step(space: PhysicsDirectSpaceState3D) -> void:
	speed = 0.0
	for i in _p.size():
		var v := ((_p[i] - _was[i]) * 0.992).limit_length(MOST * 1.6 * STEP)
		speed += v.length() / STEP / _p.size()
		_was[i] = _p[i]
		_p[i] += v + Vector3.DOWN * 9.81 * STEP * STEP
	for n in 7:
		for k in TIES.size():
			var a: int = TIES[k][0]
			var b: int = TIES[k][1]
			var d := _p[b] - _p[a]
			var l := maxf(d.length(), 0.0001)
			var c := d * ((l - _long[k]) / l * 0.5 * float(TIES[k][2]))
			_p[a] += c
			_p[b] -= c
		_apart(HIP_R, FOOT_R, _legs * 0.42)
		_apart(HIP_L, FOOT_L, _legs * 0.42)
		_apart(KNEE_R, KNEE_L, 0.14)
		_apart(FOOT_R, FOOT_L, 0.13)
		_apart(HEAD, BELLY, _long[12] * 0.86)
		_apart(HAND_R, BELLY, 0.17)
		_apart(HAND_L, BELLY, 0.17)
		var f := _side(HIP_R, HIP_L)
		_bend(HIP_R, KNEE_R, FOOT_R, f * Vector3.FORWARD)
		_bend(HIP_L, KNEE_L, FOOT_L, f * Vector3.FORWARD)
		var c2 := _side(SHOULDER_R, SHOULDER_L)
		_bend(SHOULDER_R, ELBOW_R, HAND_R, c2 * Vector3.BACK)
		_bend(SHOULDER_L, ELBOW_L, HAND_L, c2 * Vector3.BACK)
	for i in _p.size():
		_bump(space, i)

func _apart(a: int, b: int, least: float) -> void:
	var d := _p[b] - _p[a]
	var l := maxf(d.length(), 0.0001)
	if l < least:
		var c := d * ((l - least) / l * 0.5)
		_p[a] += c
		_p[b] -= c

## Knees bend to the front only, elbows to the back.
func _bend(a: int, m: int, b: int, way: Vector3) -> void:
	var off := (_p[m] - (_p[a] + _p[b]) * 0.5).dot(way)
	if off < 0.015:
		var c := way * (0.015 - off) * 0.5
		_p[m] += c
		_p[a] -= c * 0.5
		_p[b] -= c * 0.5

func _bump(space: PhysicsDirectSpaceState3D, i: int) -> void:
	var r: float = THICK[i] * actor.size
	var way := _p[i] - _was[i]
	if way.length() > 0.0005:
		var q := PhysicsRayQueryParameters3D.create(_was[i], _p[i] + way.normalized() * r, HITS)
		var hit := space.intersect_ray(q)
		if hit and hit.normal.length() > 0.5:
			var v := way.slide(hit.normal) * 0.7
			_p[i] = (hit.position as Vector3) + (hit.normal as Vector3) * r
			_was[i] = _p[i] - v
	var q2 := PhysicsRayQueryParameters3D.create(_p[i] + Vector3.UP * 0.3, _p[i] + Vector3.DOWN * r, HITS)
	var under := space.intersect_ray(q2)
	if under and under.normal.y > 0.5:
		_p[i].y = under.position.y + r
		_was[i] = Vector3(lerpf(_was[i].x, _p[i].x, 0.16), minf(_p[i].y + (_p[i].y - _was[i].y) * 0.15, _p[i].y), lerpf(_was[i].z, _p[i].z, 0.16))
		if i == BELLY or i == HIP_R:
			floor_y = under.position.y

# ---------- points to bones ----------

func _side(r: int, l: int) -> Basis:
	var x := (_p[r] - _p[l]).normalized()
	var y := ((_p[SHOULDER_R] + _p[SHOULDER_L]) - (_p[HIP_R] + _p[HIP_L])).slide(x).normalized()
	return Basis(x, y, x.cross(y))

func _frames() -> Dictionary:
	var hips := _side(HIP_R, HIP_L)
	var chest := _side(SHOULDER_R, SHOULDER_L)
	var y := (_p[HEAD] - (_p[SHOULDER_R] + _p[SHOULDER_L]) * 0.5).normalized()
	var x := chest.x.slide(y).normalized()
	var out := {"hips": hips.get_rotation_quaternion(), "chest": chest.get_rotation_quaternion(), "head": Basis(x, y, x.cross(y)).get_rotation_quaternion()}
	for k: Array in [["upperarm_r", SHOULDER_R, ELBOW_R], ["upperarm_l", SHOULDER_L, ELBOW_L], ["lowerarm_r", ELBOW_R, HAND_R], ["lowerarm_l", ELBOW_L, HAND_L], ["thigh_r", HIP_R, KNEE_R], ["thigh_l", HIP_L, KNEE_L], ["calf_r", KNEE_R, FOOT_R], ["calf_l", KNEE_L, FOOT_L]]:
		out[k[0]] = (_p[k[2]] - _p[k[1]]).normalized()
	return out

func _follow() -> void:
	var f := _frames()
	var hips: Quaternion = f.hips * (_f0.hips as Quaternion).inverse()
	var chest: Quaternion = f.chest * (_f0.chest as Quaternion).inverse()
	var head: Quaternion = f.head * (_f0.head as Quaternion).inverse()
	var turn := {"pelvis": hips, "spine_01": hips.slerp(chest, 0.33), "spine_02": hips.slerp(chest, 0.67), "spine_03": chest, "neck_01": chest.slerp(head, 0.5), "head": head, "clavicle_r": chest, "clavicle_l": chest}
	for k: Array in [["upperarm_r", chest], ["upperarm_l", chest], ["lowerarm_r", "upperarm_r"], ["lowerarm_l", "upperarm_l"], ["thigh_r", hips], ["thigh_l", hips], ["calf_r", "thigh_r"], ["calf_l", "thigh_l"]]:
		var base: Quaternion = k[1] if k[1] is Quaternion else turn[k[1]]
		var was: Vector3 = base * (_f0[k[0]] as Vector3)
		var is_: Vector3 = f[k[0]]
		turn[k[0]] = (Quaternion(was, is_) if was.dot(is_) > -0.999 else Quaternion(was.cross(Vector3.RIGHT).normalized(), PI)) * base
	var sk := actor.skeleton
	var m := (_p[HIP_R] + _p[HIP_L]) * 0.5
	actor.global_position = Vector3(m.x, floor_y, m.z)
	var world := sk.global_transform
	var inv := world.basis.get_rotation_quaternion().inverse()
	var now := {}
	for b: String in turn:
		now[b] = inv * (turn[b] as Quaternion) * (_rot[b] as Quaternion)
		var up := sk.get_bone_parent(actor.bone[b])
		var over: Quaternion = now.get(sk.get_bone_name(up), Quaternion.IDENTITY) if up >= 0 else Quaternion.IDENTITY
		sk.set_bone_pose_rotation(actor.bone[b], (over.inverse() * now[b]).normalized())
	sk.set_bone_pose_position(actor.bone.pelvis, world.affine_inverse() * (m + hips * _pelvis))

# ---------- and up again ----------

## Which way they will look when they stand: off the back they sit up toward their feet, off the belly they push themselves up toward their head.
func facing() -> float:
	var along := (_p[SHOULDER_R] + _p[SHOULDER_L] - _p[HIP_R] - _p[HIP_L]) * 0.5
	along.y = 0.0
	if along.length() < 0.12:
		return actor.global_rotation.y
	if (_side(HIP_R, HIP_L) * Vector3.FORWARD).y > 0.0:
		along = -along
	return atan2(-along.x, -along.z)

func rise_at(to: Transform3D) -> void:
	var sk := actor.skeleton
	var there := lost()
	var pelvis := sk.global_transform * sk.get_bone_pose(actor.bone.pelvis)
	rising = 0.0
	_to = to
	actor.global_transform = to
	_lying.clear()
	for i in sk.get_bone_count():
		_lying.append(sk.get_bone_pose_rotation(i))
	_lay = sk.global_transform.affine_inverse() * pelvis if not there else Transform3D(sk.get_bone_pose(actor.bone.pelvis).basis, Vector3(0, 0.3, 0))
	_lying[actor.bone.pelvis] = _lay.basis.get_rotation_quaternion()
	actor.pose("crouch", 0.0)
	actor.settle(to)

## True once they stand on their own feet and only the last bit of straightening up is left.
func rise(dt: float) -> bool:
	rising += dt
	var sk := actor.skeleton
	actor.live(dt, _to)
	var k := clampf(rising / RISE, 0.0, 1.0)
	if k >= 1.0:
		return true
	for i in sk.get_bone_count():
		var n := sk.get_bone_name(i)
		if n.begins_with("eye"):
			continue
		# The arms and the legs are drawn in first, then the back comes up, the head last.
		var late := 0.28 if n == "pelvis" else 0.34 if n.begins_with("spine") else 0.4 if n == "head" or n.begins_with("neck") else 0.0
		var x := smoothstep(late, minf(1.0, late + 0.66), k)
		sk.set_bone_pose_rotation(i, _lying[i].slerp(sk.get_bone_pose_rotation(i), x))
	var x := smoothstep(0.12, 0.95, k)
	sk.set_bone_pose_position(actor.bone.pelvis, _lay.origin.lerp(sk.get_bone_pose_position(actor.bone.pelvis), x))
	return false
