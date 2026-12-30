class_name Crowd
extends Node3D
## People who are only passing by. Give it paths and it fills them:
##   crowd.fill([points, points], 10, 7)              ten people spread over the paths, the same ones for the same seed
##   crowd.walk(points, {"id": "bo_lindgren", "speed": 1.2, "loop": true, "at": 0.3})
## Points are PackedVector3Array in this node's space. At the end of a path they turn round, or start again with "loop".

const NEAR := 14.0
const GONE := 70.0      ## farther away nobody is drawn or moved

class Walker:
	var body: Actor
	var path: Curve3D
	var long := 0.0
	var at := 0.0
	var way := 1.0
	var pace := 1.3
	var side := 0.0         ## walks this far to the right of the line
	var step_out := 0.0     ## and this much more while somebody is in the way
	var loop := false
	var wait := 0.0
	var turn := 0.0
	var owed := 0.0
	var skip := 0

var walkers: Array[Walker] = []
var stop_for: Node3D        ## people walk around this node; the current camera if empty
var _t := 0

func walk(points: PackedVector3Array, how := {}) -> Actor:
	var w := Walker.new()
	w.path = Curve3D.new()
	w.path.bake_interval = 0.25
	for i in points.size():
		# Corners are cut a little, as people do.
		var a := points[maxi(i - 1, 0)]
		var b := points[mini(i + 1, points.size() - 1)]
		var reach := minf(0.7, minf(a.distance_to(points[i]), b.distance_to(points[i])) * 0.4)
		var d := (b - a).normalized() * reach
		w.path.add_point(points[i], -d if i > 0 else Vector3.ZERO, d if i < points.size() - 1 else Vector3.ZERO)
	w.long = w.path.get_baked_length()
	w.at = clampf(how.get("at", 0.0), 0.0, 1.0) * w.long
	w.pace = how.get("speed", 1.3)
	w.loop = how.get("loop", false)
	w.way = -1.0 if how.get("back", false) else 1.0
	w.side = how.get("side", 0.35)
	w.body = Actor.new()
	add_child(w.body)
	w.body.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	w.body.bring(how.get("id", "chris"))
	w.body.detail = 0.0
	w.skip = walkers.size() % 4
	walkers.append(w)
	_place(w, 0.0)
	w.turn = w.body.rotation.y
	return w.body

func fill(paths: Array, count: int, seed_ := 1, how := {}) -> void:
	var r := RandomNumberGenerator.new()
	r.seed = seed_
	var ids: Array = (JSON.parse_string(FileAccess.get_file_as_string("res://assets/people/cast.json")) as Dictionary).crowd.filter(func(i: String) -> bool: return ResourceLoader.exists("res://assets/people/cast/%s.res" % i))
	if ids.is_empty():
		return
	for i in range(ids.size() - 1, 0, -1):
		var k := r.randi_range(0, i)
		var x: Variant = ids[i]
		ids[i] = ids[k]
		ids[k] = x
	for i in count:
		walk(paths[i % paths.size()], how.merged({"id": ids[i % ids.size()], "speed": r.randf_range(1.05, 1.5), "at": r.randf(), "back": r.randf() < 0.5, "side": r.randf_range(0.15, 0.55)}))

func clear() -> void:
	for w in walkers:
		w.body.queue_free()
	walkers.clear()

func _place(w: Walker, dt: float) -> void:
	var here := w.path.sample_baked(w.at, true)
	var ahead := w.path.sample_baked(clampf(w.at + 0.3 * w.way, 0.0, w.long), true) - w.path.sample_baked(clampf(w.at - 0.3 * w.way, 0.0, w.long), true)
	ahead.y = 0.0
	if ahead.length() < 0.01:
		return
	ahead = ahead.normalized()
	var a := atan2(-ahead.x, -ahead.z)
	w.turn = a if dt <= 0.0 else w.turn + angle_difference(w.turn, a) * (1.0 - exp(-dt * 5.0))
	w.body.position = here + ahead.cross(Vector3.UP) * (w.side + w.step_out)
	w.body.rotation.y = w.turn

func _process(dt: float) -> void:
	var cam := get_viewport().get_camera_3d()
	var who: Node3D = stop_for if stop_for and is_instance_valid(stop_for) else cam
	for w in walkers:
		var away := cam.global_position.distance_to(w.body.global_position) if cam else 10.0
		w.body.visible = away < GONE
		var out := 0.0
		var slow := 1.0
		if who:
			var d := w.body.global_transform.affine_inverse() * who.global_position
			if d.z < 0.3 and d.z > -2.6 and absf(d.x) < 0.8:
				out = -0.75 if d.x >= 0.0 else 0.75
				slow = 0.35 if d.z > -0.8 and absf(d.x) < 0.45 else 0.85
		w.step_out = lerpf(w.step_out, out, 1.0 - exp(-dt * 2.2))
		if w.wait > 0.0:
			w.wait -= dt
		else:
			w.at += w.pace * slow * w.way * dt
			if w.at < 0.0 or w.at > w.long:
				if w.loop:
					w.at = fposmod(w.at, w.long)
				else:
					w.at = clampf(w.at, 0.0, w.long)
					w.way = -w.way
					w.wait = 0.8
		_place(w, dt)
		if not w.body.visible:
			continue
		var every := 1 if away < NEAR else (2 if away < 30.0 else 4)
		w.owed += dt
		w.skip += 1
		if w.skip >= every:
			w.body.detail = 1.0 if away < 6.0 else 0.0
			w.body.live(w.owed, w.body.global_transform)
			w.owed = 0.0
			w.skip = 0
