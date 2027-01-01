class_name StreetLife
extends Node3D
## People on the sidewalks of Careen. Only as many as the hour deserves, and always around the eye: whoever is far behind you turns up again
## somewhere ahead, where you are not looking yet.

const PLAN := "res://world/town/plan.json"
const WALKS := "res://world/town/walks.json"
const MOST := 12                ## bodies. Eight megabytes of pictures each
const FAR := 82.0               ## farther away than this somebody may be used elsewhere (they stop being drawn at 70 m)
## How many are about at an hour, as a share of MOST.
const HOURS := [[0.0, 0.0], [5.5, 0.0], [7.0, 0.45], [8.5, 0.8], [12.0, 1.0], [17.5, 0.9], [19.5, 0.55], [22.0, 0.22], [24.0, 0.0]]
## Where people like to be. Everything else counts 1.
const LIKED := {"market_street": 3.0, "harbor_road": 1.6, "the_steps": 0.5, "back_lane": 0.3}

var main: Node
var crowd := Crowd.new()
var chatter := Chatter.new()    ## what they say when you talk to them
var paths: Array = []           ## [PackedVector3Array, liked, length]
var _spots: Array = []          ## a place every six meters: [where, path, 0 to 1 along it, liked]
var _r := RandomNumberGenerator.new()
var _next := 0.0
var _seen_hour := -9.0
var _seen_from := Vector3.INF
var _who: Array = []            ## everybody made for the street, in the order they turn up

func _ready() -> void:
	name = "street_life"
	add_child(crowd)
	chatter.life = self
	add_child(chatter)
	crowd.used = chatter.talk
	crowd.asked = chatter.ask
	crowd.got_up.connect(chatter.offended)
	# walks.json has the same lines, led around every pole, bin and tree. Written by tests/play/people.gd -- <folder> bake.
	if FileAccess.file_exists(WALKS):
		for w: Dictionary in JSON.parse_string(FileAccess.get_file_as_string(WALKS)):
			var p := PackedVector3Array()
			for q: Array in w.line:
				p.append(Vector3(q[0], q[1], q[2]))
			paths.append([p, w.liked, _long(p)])
	else:
		paths = lines(JSON.parse_string(FileAccess.get_file_as_string(PLAN)))
	for i in paths.size():
		for k in int(paths[i][2] / 6.0) + 1:
			var at: float = minf(k * 6.0 / maxf(paths[i][2], 0.1), 1.0)
			_spots.append([_along(paths[i][0], at * paths[i][2]), i, at, paths[i][1]])
	_r.seed = 1989
	_who = (JSON.parse_string(FileAccess.get_file_as_string("res://assets/people/cast.json")) as Dictionary).crowd.filter(func(i: String) -> bool: return ResourceLoader.exists("res://assets/people/cast/%s.res" % i))
	for i in range(_who.size() - 1, 0, -1):
		var k := _r.randi_range(0, i)
		var x: Variant = _who[i]
		_who[i] = _who[k]
		_who[k] = x

## The middle of every sidewalk, a little nearer to the houses than to the curb: lamps, hydrants and bins stand at the curb.
static func lines(plan: Dictionary) -> Array:
	var out: Array = []
	for road: Dictionary in plan.roads:
		for side: String in ["left", "right"]:
			var wide: float = road.sidewalks.get(side, 0.0)
			if wide < 1.0:
				continue
			var way := 1.0 if side == "right" else -1.0
			var off: float = (float(road.width) * 0.5 + wide * 0.6) * way
			var p := PackedVector3Array()
			var pts: Array = road.points
			for i in pts.size():
				var a: Array = pts[maxi(i - 1, 0)]
				var b: Array = pts[mini(i + 1, pts.size() - 1)]
				var d := Vector2(b[0] - a[0], b[1] - a[1]).normalized()
				# Right of the direction of travel, seen from above with z toward you.
				p.append(Vector3(pts[i][0] - d.y * off, float(pts[i][2]) + 0.12, pts[i][1] + d.x * off))
			out.append([p, LIKED.get(road.id, 1.0), _long(p)])
	for f: Dictionary in plan.get("footpaths", []):
		var p := PackedVector3Array()
		for q: Array in f.points:
			p.append(Vector3(q[0], q[2], q[1]))
		out.append([p, LIKED.get(f.id, 1.0), _long(p)])
	return out

static func _long(p: PackedVector3Array) -> float:
	var l := 0.0
	for i in range(1, p.size()):
		l += p[i].distance_to(p[i - 1])
	return l

static func share(hour: float) -> float:
	for i in range(1, HOURS.size()):
		if hour <= HOURS[i][0]:
			return remap(hour, HOURS[i - 1][0], HOURS[i][0], HOURS[i - 1][1], HOURS[i][1])
	return 0.0

## Rain empties the sidewalks: one in three has to go out all the same.
static func in_rain(rain: float) -> float:
	return lerpf(1.0, 0.34, smoothstep(0.0, 0.5, rain))

static func _bodies() -> int:
	return [5, 8, MOST, MOST][clampi(int(Settings.get_value("graphics", "detail", 2)), 0, 3)]

func _new_body(path: PackedVector3Array, at: float) -> void:
	crowd.walk(path, {"id": _who[crowd.walkers.size() % _who.size()], "at": at, "back": _r.randf() < 0.5, "speed": _r.randf_range(1.05, 1.5), "side": 0.2})

## Everybody at once, while the picture is still black: each body brings eight megabytes of pictures, and loading them on the street is a hitch.
func fill() -> void:
	while crowd.walkers.size() < _bodies() and not _who.is_empty() and not paths.is_empty():
		_new_body(paths[0][0], 0.5)
		crowd.away(crowd.walkers[-1])
		await get_tree().process_frame

func _process(dt: float) -> void:
	_next -= dt
	if _next > 0.0:
		return
	_next = 0.6
	var cam := get_viewport().get_camera_3d()
	if cam == null or main == null or main.town == null:
		return
	var hour: float = main.town.get("time_of_day")
	var weather := main.get("weather") as Weather
	var rain := weather.rain if weather else 0.0
	var want := roundi(_bodies() * share(hour) * in_rain(rain))
	crowd.haste = 1.0 + 0.38 * smoothstep(0.0, 0.5, rain)
	var at_wheel: Driver = (main.trip as Viewing).driver if main.trip else (main.shop as Viewing).driver if main.shop else null
	crowd.car = at_wheel.car if at_wheel and at_wheel.active else null
	# A new day, a jump in time or a new place: nobody saw what happened in between.
	var first := absf(hour - _seen_hour) > 0.9 or cam.global_position.distance_to(_seen_from) > 40.0
	_seen_hour = hour
	_seen_from = cam.global_position
	for i in crowd.walkers.size():
		var w := crowd.walkers[i]
		if not first and (w.tumble or w.facing): # not now
			continue
		if first or w.off or cam.global_position.distance_to(w.body.global_position) > FAR:
			if i < want:
				_send(w, cam, first)
			elif not w.off:
				crowd.away(w)
	# Only if somebody turned the detail up since the start: everybody else has been here since fill().
	var n := crowd.walkers.size()
	if n < want and not _who.is_empty():
		var at := _place(cam, true)
		if not at.is_empty():
			_new_body(at[0], at[1])

func _send(w: Crowd.Walker, cam: Camera3D, anywhere: bool) -> void:
	var at := _place(cam, anywhere)
	if at.is_empty():
		crowd.away(w)
	else:
		crowd.send(w, at[0], at[1], _r.randf() < 0.5)

## Somewhere on a sidewalk 12 to 76 m from the eye: rather in front than behind, rather near than far, rather on a street people like.
## While you watch, nobody appears closer than 50 m in front of you.
func _place(cam: Camera3D, anywhere: bool) -> Array:
	var eye := cam.global_position
	var front := -cam.global_basis.z
	var may: Array = []
	var all := 0.0
	for s: Array in _spots:
		var d: Vector3 = s[0] - eye
		var far := d.length()
		if far < 12.0 or far > 76.0:
			continue
		var ahead := front.dot(d / far) > 0.35
		if ahead and far < 50.0 and not anywhere:
			continue
		all += s[3] * (4.0 if ahead else 1.0) / pow(far / 20.0, 1.4)
		may.append([s, all])
	var k := _r.randf() * all
	for m: Array in may:
		if m[1] >= k:
			return [paths[m[0][1]][0], m[0][2]]
	return []

static func _along(p: PackedVector3Array, l: float) -> Vector3:
	for i in range(1, p.size()):
		var d := p[i].distance_to(p[i - 1])
		if l <= d:
			return p[i - 1].lerp(p[i], l / maxf(d, 0.001))
		l -= d
	return p[-1]
