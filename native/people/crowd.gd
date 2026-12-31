class_name Crowd
extends Node3D
## People who are only passing by. Give it paths and it fills them:
##   crowd.fill([points, points], 10, 7)              ten people spread over the paths, the same ones for the same seed
##   crowd.walk(points, {"id": "bo_lindgren", "speed": 1.2, "loop": true, "at": 0.3})
## Points are PackedVector3Array in this node's space. At the end of a path they turn round, or start again with "loop".
## The height of the points only has to be about right: people stand on whatever of layer 1 is within a step of it.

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
	var beside := Vector3.ZERO   ## where that is just now; after turning round they walk over to the other side
	var ground := INF       ## height of what they walk on
	var loop := false
	var target := 0.0
	var wait := 0.0
	var turn := 0.0
	var owed := 0.0
	var skip := 0
	var off := false        ## sent away
	var scare := 0.0        ## seconds they still stand there after a car came too close

var walkers: Array[Walker] = []
var stop_for: Node3D        ## people walk around this node; the current camera if empty
var car: Node3D             ## a car that is being driven: they jump out of its way
var haste := 1.0            ## how much faster than usual everybody walks: rain
var _t := 0

func walk(points: PackedVector3Array, how := {}) -> Actor:
	var w := Walker.new()
	w.path = _curve(points)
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
	w.body.settle(w.body.global_transform if is_inside_tree() else w.body.transform)
	return w.body

static func _curve(points: PackedVector3Array) -> Curve3D:
	var c := Curve3D.new()
	c.bake_interval = 0.25
	for i in points.size():
		# Corners are cut a little, as people do.
		var a := points[maxi(i - 1, 0)]
		var b := points[mini(i + 1, points.size() - 1)]
		var reach := minf(0.7, minf(a.distance_to(points[i]), b.distance_to(points[i])) * 0.4)
		var d := (b - a).normalized() * reach
		c.add_point(points[i], -d if i > 0 else Vector3.ZERO, d if i < points.size() - 1 else Vector3.ZERO)
	return c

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

## Somebody who is already here turns up on another path. `at` is 0 to 1 along it.
func send(w: Walker, points: PackedVector3Array, at: float, back := false) -> void:
	w.path = _curve(points)
	w.long = w.path.get_baked_length()
	w.at = clampf(at, 0.0, 1.0) * w.long
	w.way = -1.0 if back else 1.0
	w.wait = 0.0
	w.scare = 0.0
	w.step_out = 0.0
	w.ground = INF
	w.off = false
	var skip := w.skip
	w.skip = 0   # look for the ground at once
	_place(w, 0.0)
	w.skip = skip
	w.body.settle(w.body.global_transform)

## Out of the way: not drawn, not moved, until send().
func away(w: Walker) -> void:
	w.off = true
	w.body.visible = false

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
	var beside := ahead.cross(Vector3.UP) * (w.side + w.step_out)
	w.beside = beside if dt <= 0.0 else w.beside.move_toward(beside, dt * (3.4 if w.scare > 0.0 else 0.8))
	here += w.beside
	if w.skip == 0 and is_inside_tree():
		var a0 := to_global(here)
		var ray := PhysicsRayQueryParameters3D.create(a0 + Vector3.UP * 0.8, a0 + Vector3.DOWN * 1.2, 1)
		var hit := get_world_3d().direct_space_state.intersect_ray(ray)
		if hit:
			var y := to_local(hit.position).y
			w.ground = y if w.ground == INF or dt <= 0.0 else w.ground
			w.target = y
	if w.ground != INF:
		w.ground = move_toward(w.ground, w.target, dt * 0.7)   # up and down a kerb within a step
		here.y = w.ground
	w.body.position = here
	w.body.rotation.y = w.turn

## Will the car be here within a second? 1 or -1: the side to jump to, seen in the direction they walk. 0: it will not.
func _in_front(w: Walker) -> float:
	var v: Vector3 = car.get("linear_velocity") if "linear_velocity" in car else Vector3.ZERO
	v.y = 0.0
	if v.length() < 1.5:
		return 0.0
	var d := w.body.global_position - car.global_position
	d.y = 0.0
	var ahead := v.normalized()
	var along := d.dot(ahead)
	var aside := d - ahead * along
	if along < -1.0 or along > 2.6 + v.length() * 1.1 or aside.length() > 1.5:
		return 0.0
	var right := w.body.global_basis.x
	return 1.0 if aside.dot(right) >= 0.0 else -1.0

func _process(dt: float) -> void:
	var cam := get_viewport().get_camera_3d()
	var who: Node3D = stop_for if stop_for and is_instance_valid(stop_for) else cam
	for w in walkers:
		if w.off:
			continue
		var away := cam.global_position.distance_to(w.body.global_position) if cam else 10.0
		w.body.visible = away < GONE
		var out := 0.0
		var slow := 1.0
		if who:
			var d := w.body.global_transform.affine_inverse() * who.global_position
			if d.z < 0.3 and d.z > -2.6 and absf(d.x) < 0.8:
				out = -0.75 if d.x >= 0.0 else 0.75
				slow = 0.35 if d.z > -0.8 and absf(d.x) < 0.45 else 0.85
		w.scare = maxf(0.0, w.scare - dt)
		if car and is_instance_valid(car) and away < 40.0:
			var hit := _in_front(w)
			if hit != 0.0:
				if w.scare <= 0.0:
					w.body.mood("shocked")
				w.scare = 1.6
				out = 1.5 * hit
				w.step_out = move_toward(w.step_out, out, dt * 3.4)
			elif w.scare > 0.0:
				out = w.step_out
				if w.scare < 0.9:
					w.body.mood("angry")
			if w.scare > 0.0 and w.scare <= dt * 1.5:
				w.body.mood("neutral")
		w.step_out = lerpf(w.step_out, out, 1.0 - exp(-dt * 2.2))
		if w.scare > 0.0:
			pass   # stands and looks after it
		elif w.wait > 0.0:
			w.wait -= dt
		else:
			w.at += w.pace * haste * slow * w.way * dt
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
		if w.skip >= every or w.owed > 0.08:   # with few frames a second nobody waits four of them
			w.body.detail = 1.0 if away < 6.0 else 0.0
			w.body.shadow_from(away)
			w.body.live(w.owed, w.body.global_transform)
			w.owed = 0.0
			w.skip = 0
