class_name Hands
extends Node3D
## The player's own two hands. Hang it under the camera, at the camera's position, and tell it what to do:
##   pose("ratchet")              go there and stay
##   await play("ratchet_swing")  one movement; loops run until the next pose
##   grip(tool)                   the right hand holds this node; grip(null) lets go
##   hold_at("r", node)           the hand goes to a place in the world instead (a wheel, a handle, a tool on a bolt)
##   look({"skin": 3, "sleeve": Color("2b3b4d"), "gloves": true, "dirt": 0.6})
## The poses come from art/people/hand_poses.py, which closes the fingers around the real shape of each thing.

signal played(name: String)

const MODEL := "res://assets/people/hands.glb"
const DATA := "res://assets/people/hands_poses.json"
const TEX := "res://assets/people/tex/"
const JOINTS: Array[String] = ["palm_ring", "palm_pinky", "thumb_1", "thumb_2", "thumb_3", "index_1", "index_2", "index_3", "middle_1", "middle_2", "middle_3", "ring_1", "ring_2", "ring_3", "pinky_1", "pinky_2", "pinky_3"]
## Fingers do not all move at once: the thumb and the first finger lead.
const LAG: Array[float] = [0.12, 0.2, 0.0, 0.02, 0.05, 0.02, 0.05, 0.08, 0.07, 0.1, 0.13, 0.12, 0.15, 0.18, 0.17, 0.2, 0.24]
## tone, palm, blush, nail
const SKINS := [
	["dcb39c", "e3b7a2", "d0806c", "e6bcab"], ["cc9e82", "dba88f", "c67564", "e0b09e"], ["b98a6a", "d19e82", "aa614c", "dba891"], ["a17556", "c4947a", "8c5440", "cc9b82"],
	["7a523b", "b28268", "613629", "ba8773"], ["543526", "9e705c", "3d211a", "9e7363"], ["38251c", "8c614f", "261712", "855e52"]]

## Poses that need no thing to close around, and the movements made of them. Seen from the eyes: wrist, fingers, back of the hand, elbow, grip.
const MORE := {
	"palm": [Vector3(0.15, -0.2, -0.42), Vector3(-0.15, 0.95, -0.25), Vector3(0, 0.25, 1), Vector3(0.75, -0.85, 0.25), "flat"],
	"reach": [Vector3(0.14, -0.2, -0.42), Vector3(-0.1, 0.8, -0.6), Vector3(0, 0.6, 0.8), Vector3(0.5, -1.0, 0.3), "reach"],
	"pull": [Vector3(0.14, -0.2, -0.42), Vector3(-0.1, 0.8, -0.6), Vector3(0, 0.6, 0.8), Vector3(0.5, -1.0, 0.3), "hook"],
	"guard": [Vector3(0.2, -0.24, -0.28), Vector3(-0.35, 0.35, -0.85), Vector3(0.35, 0.8, 0.2), Vector3(0.7, -0.9, 0.3), "punch"],
	"back": [Vector3(0.24, -0.27, -0.16), Vector3(-0.2, 0.25, -0.95), Vector3(0.75, 0.6, 0.0), Vector3(0.6, -0.8, 0.6), "punch"],
	"out": [Vector3(0.035, -0.125, -0.6), Vector3(-0.08, 0.03, -1.0), Vector3(0.1, 1.0, 0.03), Vector3(0.8, -0.7, 0.2), "punch"]}
const PUNCH := [[0, "back", "guard"], [0.07, "back", "guard"], [0.15, "out", "guard"], [0.2, "out", "guard"], [0.42, "guard", "guard"]] ## seconds, the hand that hits, the other one

var data := {}
var now := "idle"          ## the pose or movement that is running
var sway := 1.0            ## how much the hands lag behind quick turns of the head, 0 turns it off
var _sk: Skeleton3D
var _model: Node3D
var _bones := {}
var _rest := {}
var _len := Vector2.ZERO
var _fingers := {}         # grip name -> Array[Quaternion], right hand
var _state := {}           # what is shown: {"r": Hand, "l": Hand}
var _from := {}
var _t := 0.0
var _blend := 0.15
var _clip := {}
var _clip_t := 0.0
var _hold := {"r": Node3D.new(), "l": Node3D.new()}
var _world := {}           # side -> {node, at, k}
var _held: Node3D
var _life := 0.0
var _last_basis := Basis.IDENTITY
var _lag := Vector2.ZERO
var _slope := 0.75         # how steep the lower edge of the picture is
var _skin: ShaderMaterial
var _sleeve: ShaderMaterial
var _glove: ShaderMaterial
var _options := {"skin": 2, "sleeve": Color("2c3b4d"), "gloves": false, "glove": Color("6b665c"), "dirt": 0.45}

class Hand:
	var p := Vector3.ZERO                ## wrist, camera space, as a right hand
	var q := Quaternion.IDENTITY
	var f: Array[Quaternion] = []
	var grip := Transform3D.IDENTITY     ## where a tool sits in the hand
	var e := Vector3(0.55, -1.0, 0.25)   ## which way the elbow hangs
	func copy() -> Hand:
		var h := Hand.new()
		h.p = p
		h.q = q
		h.f = f.duplicate()
		h.grip = grip
		h.e = e
		return h

func _init() -> void:
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF

func _ready() -> void:
	data = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	_more()
	_model = (load(MODEL) as PackedScene).instantiate()
	add_child(_model)
	_sk = _model.find_children("*", "Skeleton3D", true, false)[0]
	for i in _sk.get_bone_count():
		_bones[_sk.get_bone_name(i)] = i
		_rest[_sk.get_bone_name(i)] = _sk.get_bone_global_rest(i)
	_len = Vector2(_rest.r_upperarm.origin.distance_to(_rest.r_lowerarm.origin), _rest.r_lowerarm.origin.distance_to(_rest.r_hand.origin))
	for s: String in _hold:
		_hold[s].name = "hold_" + s
		add_child(_hold[s])
	for g: String in data.grips:
		var a: Array[Quaternion] = []
		for j in JOINTS:
			var x: Variant = data.grips[g].fingers.get(j)
			a.append(Quaternion(x[0], x[1], x[2], x[3]) if x else Quaternion.IDENTITY)
		_fingers[g] = a
	_materials()
	look({})
	for s: String in ["r", "l"]:
		_state[s] = _goal(s)
		_from[s] = _state[s].copy()
	_last_basis = global_basis
	_apply()

## Every pose of MORE with the right and with the left hand: palm_r, palm_l. In a punch the other hand stays up.
func _more() -> void:
	var fist: Dictionary = data.grips.fist.duplicate(true) # that one has its thumb up
	for j: String in ["thumb_1", "thumb_2", "thumb_3"]:
		fist.fingers[j] = data.grips.press.fingers[j]
	data.grips.punch = fist
	var made := {}
	for n: String in MORE:
		var m: Array = MORE[n]
		var y: Vector3 = (m[1] as Vector3).normalized()
		var z: Vector3 = (m[2] as Vector3).slide(y).normalized()
		var q := Basis(y.cross(z), y, z).get_rotation_quaternion()
		made[n] = {"p": [m[0].x, m[0].y, m[0].z], "q": [q.x, q.y, q.z, q.w], "f": m[4], "e": [m[3].x, m[3].y, m[3].z]}
		data.poses[n + "_r"] = {"r": made[n], "l": data.poses.idle.l}
		data.poses[n + "_l"] = {"r": data.poses.idle.r, "l": made[n]}
	for s: String in ["r", "l"]:
		var keys: Array = []
		for k: Array in PUNCH:
			var id := "%s_%s_%s" % [k[1], k[2], s]
			data.poses[id] = {s: made[k[1]], "l" if s == "r" else "r": made[k[2]]}
			keys.append([k[0], id])
		data.clips["punch_" + s] = {"keys": keys}

# ---------- what others call ----------

func has(name_: String) -> bool:
	return data.poses.has(name_) or data.clips.has(name_)

## Goes to a pose in `blend` seconds and stays there.
func pose(name_: String, blend := 0.15) -> void:
	if not data.poses.has(name_):
		push_warning("Hands: no pose called %s" % name_)
		return
	_clip = {}
	_start(name_, blend)

## Runs a movement once and comes back when it is done. Loops (walk, ratchet_swing, screwdriver_turn, write) return at once and run on.
func play(name_: String, blend := 0.15, speed := 1.0) -> void:
	if not data.clips.has(name_):
		pose(name_, blend)
		await get_tree().create_timer(blend).timeout
		return
	_clip = data.clips[name_].duplicate()
	_clip.speed = speed
	_clip_t = 0.0
	_start(name_, blend)
	if _clip.get("loop", false):
		return
	await get_tree().create_timer(_clip.keys[-1][0] / speed + 0.02).timeout
	played.emit(name_)

## Moves a loop or a movement to a place by hand, 0..1. For a ratchet that follows the mouse: play it with speed 0 and scrub.
func scrub(part: float) -> void:
	if _clip:
		_clip_t = clampf(part, 0.0, 1.0) * float(_clip.keys[-1][0])

## Puts a thing into a hand at its grip point: the child called `grip` if it has one, else 7/10 along a tool that lies on +X
## (metadata or property `length`, 0.2 without). null lets go and gives the node back.
func grip(node: Node3D, side := "r") -> Node3D:
	var h: Node3D = _hold[side]
	var old: Node3D = h.get_child(0) if h.get_child_count() else null
	if old:
		h.remove_child(old)
	if node == null:
		return old
	if node.get_parent():
		node.get_parent().remove_child(node)
	h.add_child(node)
	var g := node.find_child("grip", true, false) as Node3D
	var at := Transform3D.IDENTITY
	if g:
		at = node.global_transform.affine_inverse() * g.global_transform
	elif node.has_meta("grip"):
		at = node.get_meta("grip")
	else:
		at.origin.x = 0.7 * float(node.get_meta("length", 0.2))
	node.transform = at.affine_inverse()
	return old

## The hand leaves the camera and holds on to something in the world: `node`'s origin, or `at` in its space. Fingers keep their pose.
## X of that place runs along the handle away from its working end, Y is its upper side, as in the tools.
## `time`: seconds until it is there. A round handle can be taken from any side: with `free` the hand rolls around it, and turns end for end, to where the wrist is at ease.
func hold_at(side: String, node: Node3D, at := Transform3D.IDENTITY, free := true, time := 0.22) -> void:
	_world[side] = {"node": node, "at": at, "k": _world[side].k if _world.has(side) else 0.0, "on": true, "free": free, "time": time}

## A place for `hold_at` where the hand lies with the palm (pose "palm") or the bent fingers (pose "pull") on `p`, the back of the hand looking to `back` and
## the fingers along `along`, all in the world. Without `along` they point where the wrist is most at ease.
func lay(side: String, pose_name: String, p: Vector3, back: Vector3, along := Vector3.ZERO) -> Transform3D:
	var h := _read(pose_name + "_r", "r")
	var m := Vector3(-1 if side == "l" else 1, 1, 1)
	var inv := global_basis.orthonormalized().inverse()
	var z := (inv * back).normalized() * m
	var at := (global_transform.affine_inverse() * p) * m
	var y := (inv * along) * m
	if along == Vector3.ZERO:
		var best := INF
		var first := z.cross(Vector3.RIGHT if absf(z.x) < 0.8 else Vector3.UP).normalized()
		for i in 24:
			var f := first.rotated(z, TAU * i / 24.0)
			var b := Basis(f.cross(z), f, z)
			var c := _strain(Transform3D(b, at - b * h.grip.origin), h.e)
			if c < best:
				best = c
				y = f
	y = y.slide(z).normalized()
	var g := Basis(y.cross(z), y, z) * h.grip.basis
	if side == "l": # as _arm reads it: a mirror, with the third axis turned round
		g = Basis(g.x * m, g.y * m, -g.z * m)
	return global_transform.orthonormalized() * Transform3D(g, at * m)

func let_go(side := "") -> void:
	for s: String in _world:
		if side == "" or s == side:
			_world[s].on = false

## Both hands on a steering wheel. `wheel` turns about its own Z (its face looks to +Z); the hands go with it and slide back past 85 degrees.
func steer(wheel: Node3D, radius := 0.17) -> void:
	pose("steer", 0.25)
	for s: String in ["r", "l"]:
		_world[s] = {"node": wheel, "at": Transform3D.IDENTITY, "k": 0.0, "on": true, "rim": radius}

func look(options: Dictionary) -> void:
	_options.merge(options, true)
	if _skin == null:
		return
	var s: Variant = _options.skin
	var c: Array = SKINS[clampi(int(s), 0, SKINS.size() - 1)]
	for i in 4:
		_skin.set_shader_parameter(["tone", "tone_palm", "tone_blush", "tone_nail"][i], Color(c[i]))
	_skin.set_shader_parameter("dirt", _options.dirt)
	_sleeve.set_shader_parameter("color", _options.sleeve)
	_sleeve.set_shader_parameter("color_lining", (_options.sleeve as Color).lerp(Color("a9a8a0"), 0.35))
	_glove.set_shader_parameter("color", _options.glove)
	_glove.set_shader_parameter("dirt", _options.dirt)
	_model.find_child("gloves", true, false).visible = _options.gloves
	_model.find_child("skin_hands", true, false).visible = not _options.gloves

## Where the right (or left) palm is, in the world.
func palm(side := "r") -> Vector3:
	return _hold[side].global_position

# ---------- from pose to pose ----------

func _start(name_: String, blend: float) -> void:
	now = name_
	_blend = maxf(blend, 0.001)
	_t = 0.0
	for s: String in _state:
		_from[s] = _state[s].copy()

func _read(pose_name: String, s: String) -> Hand:
	var d: Dictionary = data.poses[pose_name][s]
	var g: Dictionary = data.grips[d.f]
	var h := Hand.new()
	h.p = Vector3(d.p[0], d.p[1], d.p[2])
	h.q = Quaternion(d.q[0], d.q[1], d.q[2], d.q[3])
	h.f = _fingers[d.f].duplicate()
	h.grip = Transform3D(Basis(Vector3(g.axes[0][0], g.axes[1][0], g.axes[2][0]), Vector3(g.axes[0][1], g.axes[1][1], g.axes[2][1]), Vector3(g.axes[0][2], g.axes[1][2], g.axes[2][2])), Vector3(g.point[0], g.point[1], g.point[2]))
	h.grip.basis *= Basis(Vector3.RIGHT, deg_to_rad(d.get("r", 0)))
	h.e = Vector3(d.e[0], d.e[1], d.e[2])
	return h

func _goal(s: String) -> Hand:
	if _clip.is_empty():
		return _read(now if data.poses.has(now) else "idle", s)
	var k: Array = _clip.keys
	var long: float = k[-1][0]
	var t := fposmod(_clip_t, long) if _clip.get("loop", false) and _clip.speed > 0.0 else minf(_clip_t, long)
	var i := 0
	while i < k.size() - 2 and t >= k[i + 1][0]:
		i += 1
	var a := _read(k[i][1], s)
	var x := clampf((t - k[i][0]) / maxf(k[i + 1][0] - k[i][0], 0.001), 0.0, 1.0)
	_mix(a, _read(k[i + 1][1], s), x, 1.0)
	if _clip.has("jitter") and s == "r":  # writing: small loops of the pen
		var w := _clip_t * 19.0
		a.p += Vector3(sin(w) * 0.6 + sin(w * 0.37) * 0.4, cos(w * 1.13), 0.3 * sin(w * 0.7)) * float(_clip.jitter)
	if _clip.has("pump") and s == "r":
		var u := clampf((t - 0.12) / 0.7, 0.0, 1.0)
		a.p.y += sin(u * TAU * 2.0) * float(_clip.pump) * (1.0 - u)
	return a

static func _ease(x: float) -> float:
	return x * x * x * (x * (x * 6.0 - 15.0) + 10.0)

func _mix(a: Hand, b: Hand, x: float, spread: float) -> void:
	var e := _ease(x)
	a.p = a.p.lerp(b.p, e)
	a.q = a.q.slerp(b.q, e)
	a.grip = a.grip.interpolate_with(b.grip, e)
	a.e = a.e.lerp(b.e, e)
	for i in JOINTS.size():
		var l := LAG[i] * spread
		a.f[i] = a.f[i].slerp(b.f[i], _ease(clampf((x * (1.0 + 0.24 * spread) - l), 0.0, 1.0)))

func _process(dt: float) -> void:
	_t += dt
	_life += dt
	if _clip:
		_clip_t += dt * float(_clip.speed)
	var x := clampf(_t / _blend, 0.0, 1.0)
	for s: String in _state:
		var h: Hand = _from[s].copy()
		_mix(h, _goal(s), x, 1.0)
		_state[s] = h
	# The hands arrive a little after the head does.
	var b := global_basis.orthonormalized()
	var d := (_last_basis.inverse() * b).get_euler()
	_last_basis = b
	var eyes := get_viewport().get_camera_3d()
	if eyes and not _world.is_empty():
		_slope = tan(deg_to_rad(eyes.fov) * 0.5)
	var quiet: bool = get_node_or_null("/root/Settings") != null and get_node("/root/Settings").call("get_value", "gameplay", "reduced_motion", false)
	_lag = (_lag + Vector2(d.y, d.x) * 0.35).limit_length(0.09) * exp(-9.0 * dt)
	if quiet or sway <= 0.0:
		_lag = Vector2.ZERO
	for s: String in _world.keys():
		var w: Dictionary = _world[s]
		w.k = move_toward(w.k, 1.0 if w.on and is_instance_valid(w.node) else 0.0, dt / (float(w.get("time", 0.22)) if w.on else 0.22))
		if w.k <= 0.0 and not w.on:
			_world.erase(s)
	_apply()

func _apply() -> void:
	var seen := now != "idle" or _t < _blend
	_model.visible = seen
	for s: String in _state:
		_arm(s, _state[s])

static func _flip(t: Transform3D) -> Transform3D:
	var m := Basis.from_scale(Vector3(-1, 1, 1))
	return Transform3D(m * t.basis * m, Vector3(-t.origin.x, t.origin.y, t.origin.z))

## Two bones and a wrist. Everything is worked out as a right arm; the left one is its mirror image.
func _arm(s: String, h: Hand) -> void:
	var left := s == "l"
	var alive := 0.35 if _clip else 1.0
	var phase := 0.0 if left else 1.7
	var breath := Vector3(sin(_life * 0.9 + phase) * 0.0012, sin(_life * 1.55 + phase) * 0.0022, sin(_life * 0.7 + phase * 2.0) * 0.001) * alive
	var wrist := h.p + breath + Vector3((1.0 if left else -1.0) * -_lag.x * 0.35, -_lag.y * 0.3, 0.0)
	var turn := Basis(h.q) * Basis(Vector3.RIGHT, sin(_life * 1.1 + phase) * 0.006 * alive)
	if _world.has(s) and is_instance_valid(_world[s].node):
		var w: Dictionary = _world[s]
		var goal: Transform3D
		if w.has("rim"):
			goal = _on_rim(w, left)
		else:
			goal = global_transform.affine_inverse() * (w.node as Node3D).global_transform * (w.at as Transform3D)
		goal = goal.orthonormalized()
		if left:  # the same handle seen in a mirror; its third axis turns round to stay right-handed
			goal = Transform3D(Basis(goal.basis.x * Vector3(-1, 1, 1), goal.basis.y * Vector3(-1, 1, 1), -goal.basis.z * Vector3(-1, 1, 1)), goal.origin * Vector3(-1, 1, 1))
		var hand := _easy(w, goal, h) if w.get("free", false) else goal * h.grip.affine_inverse()
		var k := _ease(w.k)
		wrist = wrist.lerp(hand.origin, k)
		turn = Basis(turn.get_rotation_quaternion().slerp(hand.basis.get_rotation_quaternion(), k))
	var shoulder := Vector3(data.shoulder[0], data.shoulder[1], data.shoulder[2])
	var pole := h.e
	var d := wrist - shoulder
	var reach := _len
	var far := (_len.x + _len.y) * 0.97
	if d.length() > far:
		var long := minf(d.length(), far * 1.5) # the sleeve gives a little
		reach *= long / far
		for i in 9: # you lean forward: the arm comes up from below, and where it ends stays out of the picture
			shoulder = wrist + (-d.normalized()).slerp(Vector3(0.12, -0.76, 0.64).normalized(), i / 8.0) * long
			if shoulder.z > -0.05 or shoulder.y < shoulder.z * _slope - 0.2:
				break
		d = wrist - shoulder
	var l := maxf(d.length(), 0.08)
	d = d.normalized()
	var c := clampf((reach.x * reach.x + l * l - reach.y * reach.y) / (2.0 * reach.x * l), -1.0, 1.0)
	var out := (pole - d * pole.dot(d)).normalized()
	var elbow := shoulder + d * reach.x * c + out * reach.x * sqrt(1.0 - c * c)
	var hinge := (elbow - shoulder).cross(wrist - elbow).normalized()
	var upper := Transform3D(_along(elbow - shoulder, hinge), shoulder)
	var lower := Transform3D(_along(wrist - elbow, hinge), elbow)
	# The forearm turns with the hand, most of it near the wrist.
	var free: Basis = lower.basis * (_rest.r_lowerarm as Transform3D).basis.inverse() * (_rest.r_hand as Transform3D).basis
	var q := (turn * free.inverse()).get_rotation_quaternion()
	var axis := lower.basis.y
	var a := 2.0 * atan2(Vector3(q.x, q.y, q.z).dot(axis), q.w)
	a = wrapf(a, deg_to_rad(-40) - PI, deg_to_rad(-40) + PI)
	var half := Transform3D(Basis(axis, a * 0.62) * lower.basis, (elbow + wrist) * 0.5)
	lower.basis = Basis(axis, a * 0.12) * lower.basis
	var pre := s + "_"
	var bones := {"upperarm": upper, "lowerarm": lower, "twist": half, "hand": Transform3D(turn, wrist)}
	bones["elbow_half"] = Transform3D(Basis(upper.basis.get_rotation_quaternion().slerp(lower.basis.get_rotation_quaternion(), 0.5)), elbow)
	if left:
		for n: String in bones:
			bones[n] = _flip(bones[n])
	_put(pre + "upperarm", bones.upperarm, Transform3D.IDENTITY)
	_put(pre + "elbow_half", bones.elbow_half, bones.upperarm)
	_put(pre + "lowerarm", bones.lowerarm, bones.upperarm)
	_put(pre + "twist", bones.twist, bones.lowerarm)
	_put(pre + "hand", bones.hand, bones.lowerarm)
	for i in JOINTS.size():
		var r := h.f[i]
		if i > 1 and _clip.is_empty():
			r = r * Quaternion(Vector3.RIGHT, sin(_life * (0.8 + 0.13 * i) + i * 1.3 + phase) * 0.008)
		if left:
			r = Quaternion(r.x, -r.y, -r.z, r.w)
		var b: int = _bones[pre + JOINTS[i]]
		var rest := _sk.get_bone_rest(b).basis.get_rotation_quaternion()
		_sk.set_bone_pose_rotation(b, rest * r)
		var hb: int = _bones.get(pre + JOINTS[i] + "_half", -1)
		if hb >= 0:
			_sk.set_bone_pose_rotation(hb, rest * Quaternion.IDENTITY.slerp(r, 0.5))
	var g: Transform3D = Transform3D(turn, wrist) * h.grip
	if left:
		g = Transform3D(Basis(g.basis.x * Vector3(-1, 1, 1), g.basis.y * Vector3(-1, 1, 1), -g.basis.z * Vector3(-1, 1, 1)), g.origin * Vector3(-1, 1, 1))
	_hold[s].transform = g.orthonormalized()

func _put(n: String, global_: Transform3D, parent: Transform3D) -> void:
	var t := parent.affine_inverse() * global_
	var b: int = _bones[n]
	_sk.set_bone_pose_position(b, t.origin)
	_sk.set_bone_pose_rotation(b, t.basis.get_rotation_quaternion())

## The way to hold a round handle that bends the wrist least. Looks all around the first time, then only a little to each side.
func _easy(w: Dictionary, goal: Transform3D, h: Hand) -> Transform3D:
	var inv := h.grip.affine_inverse()
	var best := INF
	var roll: float = w.get("roll", 0.0)
	var over: bool = w.get("over", false)
	var tries: Array = []
	if w.has("roll"):
		tries = [[roll, over], [roll + 0.05, over], [roll - 0.05, over], [roll + 0.25, over], [roll - 0.25, over]]
	else:
		for i in 24:
			tries.append([i * TAU / 24.0, false])
			tries.append([i * TAU / 24.0, true])
	var want := roll
	for t: Array in tries:
		var c := _strain(goal * _round(t[0], t[1]) * inv, h.e) + (0.6 if t[1] else 0.0)
		if c < best - 0.02:
			best = c
			want = t[0]
			over = t[1]
	w.roll = want if not w.has("roll") else lerp(roll, want, 0.35)
	w.over = over
	return goal * _round(w.roll, over) * inv

static func _round(roll: float, over: bool) -> Transform3D:
	return Transform3D(Basis(Vector3.RIGHT, roll) * (Basis(Vector3.UP, PI) if over else Basis.IDENTITY), Vector3.ZERO)

## How uncomfortable a wrist is: the same measure as in art/people/hand_poses.py.
func _strain(hand: Transform3D, pole: Vector3) -> float:
	var s := Vector3(data.shoulder[0], data.shoulder[1], data.shoulder[2])
	var d := hand.origin - s
	var l := clampf(d.length(), 0.08, (_len.x + _len.y) * 0.97)
	d = d.normalized()
	var c := clampf((_len.x * _len.x + l * l - _len.y * _len.y) / (2.0 * _len.x * l), -1.0, 1.0)
	var elbow := d * _len.x * c + (pole - d * pole.dot(d)).normalized() * _len.x * sqrt(1.0 - c * c)
	var arm := (d * l - elbow).normalized()
	var free: Basis = _along(arm, elbow.cross(arm).normalized()) * (_rest.r_lowerarm as Transform3D).basis.inverse() * (_rest.r_hand as Transform3D).basis
	var q := (hand.basis * free.inverse()).get_rotation_quaternion()
	var turned := rad_to_deg(wrapf(2.0 * atan2(Vector3(q.x, q.y, q.z).dot(arm), q.w), deg_to_rad(-40) - PI, deg_to_rad(-40) + PI))
	var y := hand.basis.inverse() * arm
	var back := rad_to_deg(atan2(-y.z, y.y))
	var lean := rad_to_deg(atan2(-y.x, y.y))
	return pow(_over(turned, -78, 85) / 12.0, 2) + pow(_over(back, -30, 40) / 10.0, 2) + pow(_over(lean, -10, 22) / 7.0, 2) + pow((turned - 10.0) / 95.0, 2) + pow((back - 12.0) / 45.0, 2) + pow((lean - 4.0) / 25.0, 2)

static func _over(x: float, lo: float, hi: float) -> float:
	return maxf(0.0, maxf(lo - x, x - hi))

static func _along(y: Vector3, x: Vector3) -> Basis:
	y = y.normalized()
	var z := x.cross(y).normalized()
	return Basis(y.cross(z), y, z)

## A place on the rim. The wheel's own angle moves the hands until they would cross; then the rim slides through them.
func _on_rim(w: Dictionary, left: bool) -> Transform3D:
	var wheel := (global_transform.affine_inverse() * (w.node as Node3D).global_transform).orthonormalized()
	var face := wheel.basis.z
	var up := (Vector3.UP - face * face.y).normalized()
	var a := clampf(wheel.basis.y.signed_angle_to(up, face), deg_to_rad(-85), deg_to_rad(85))
	var at := deg_to_rad(74.0 if left else -74.0) - a
	var spoke := up.rotated(face, at)
	var along := spoke.cross(face).normalized() * (1.0 if left else -1.0)  # tangent, thumbs up
	return Transform3D(Basis(-along, face, (-along).cross(face)), wheel.origin + spoke * float(w.rim))

func _materials() -> void:
	_skin = _mat("hand_skin", {"map_n": "hand_n", "map_m": "hand_m", "map_d": "hand_d"})
	_sleeve = _mat("cloth", {"map_n": "sleeve_n", "map_m": "sleeve_m", "weave": "twill"})
	_glove = _mat("glove", {"map_m": "hand_m", "map_d": "hand_d", "weave": "twill"})
	for m: MeshInstance3D in _model.find_children("*", "MeshInstance3D", true, false):
		m.material_override = _skin if String(m.name).begins_with("skin") else _sleeve if m.name == "sleeves" else _glove
		m.custom_aabb = AABB(Vector3(-0.8, -0.9, -1.2), Vector3(1.6, 1.4, 1.5))
		m.lod_bias = 8.0

func _mat(shader: String, maps: Dictionary) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://people/%s.gdshader" % shader)
	for k: String in maps:
		m.set_shader_parameter(k, load(TEX + maps[k] + ".png"))
	return m
