extends RefCounted
## What stands between you and a sound: the garage wall with its shutters, the car you sit in, the hood over an engine.
## Nothing is traced. This knows the building, the car and where your ears are, and a few times a second asks how far each of them is open.
## A barrier is two numbers in dB: what it takes from everything, and what it takes from bright sound on top of that. Open, both are 0, and the
## filters then hand the sound on exactly as it came. Used by sfx.gd and engine_voice.gd. No class_name: old mirrors would not know it.

const WALL := Vector2(-8.0, -18.0)   ## the garage with every shutter down
const CABIN := Vector2(-5.0, -16.0)  ## a car with everything shut, heard from the driver's seat
const HOOD := Vector2(-2.5, -9.5)    ## a shut hood over the engine
const CORNER := 600.0                ## Hz. Above it a sound counts as bright
const REACH := 1.3                   ## meters from the driver's head that belong to the cabin
const LOOK := 0.12                   ## seconds between two looks
const QUICK := 12.0                  ## 1/s. A change is through in about 0.4 s

## Some buses that change together: a shelf for the bright part and a volume. Both ramp inside a block of sound, so nothing clicks.
class Way:
	var goal := Vector2.ZERO
	var now := Vector2.ZERO
	var _speed := Vector2.ZERO
	var _shelves: Array[AudioEffectHighShelfFilter] = []
	var _volumes: Array[AudioEffectAmplify] = []

	func add(bus: String) -> void:
		var b := AudioServer.get_bus_index(bus)
		_shelves.append(AudioServer.get_bus_effect(b, 0))
		_volumes.append(AudioServer.get_bus_effect(b, 1))

	## Starts slow and ends soft, like a spring in thick oil. Costs nothing once it is there.
	func glide(dt: float) -> void:
		if now == goal:
			return
		var left := minf(dt, 0.1)
		while left > 0.0: # small steps, so a slow frame does not jump
			var d := minf(left, 0.02)
			_speed += ((goal - now) * QUICK * QUICK - _speed * 2.0 * QUICK) * d
			now += _speed * d
			left -= d
		if now.distance_to(goal) < 0.02 and _speed.length() < 0.2:
			jump()
		_apply()

	func jump() -> void:
		now = goal
		_speed = Vector2.ZERO
		_apply()

	func _apply() -> void:
		var g := db_to_linear(now.y * 0.5) # Godot's shelf squares its gain
		for s in _shelves:
			s.gain = g
		for v in _volumes:
			v.volume_db = now.x

static var inside := false           ## your ears are in the garage
static var _garage: Node3D
static var _room := AABB()
static var _seat: Node3D
static var _sides := {}              ## "street", "hall" -> Way
static var _engines: Array = []      ## [Way for all of it, Way for what lies under the hood, whose it is now]

static func ensure() -> void:
	if not _sides.is_empty():
		return
	for side: String in ["street", "hall"]:
		_sides[side] = Way.new()
		for n in AudioBuses.SIDED:
			_sides[side].add(AudioBuses.lay("%s %s" % [n, side], n, CORNER))
	for i in AudioBuses.ENGINES:
		var a := Way.new()
		var b := Way.new()
		a.add(AudioBuses.lay("Engine %d" % i, "Engines", CORNER))
		b.add(AudioBuses.lay("Hood %d" % i, "Engine %d" % i, CORNER))
		_engines.append([a, b, null])

## The garage says where it is. It has to have `shutters`, each 0 to 1.
static func building(node: Node3D, room: AABB) -> void:
	_garage = node
	_room = room

## The car you sit in, or null.
static func sit_in(car: Node3D) -> void:
	_seat = car

static func seat() -> Node3D:
	return _seat if is_instance_valid(_seat) and _seat.is_inside_tree() else null

## How open the front of the garage is. One shutter all the way up counts as open: that is how the day begins.
static func gap() -> float:
	if not is_instance_valid(_garage) or not _garage.is_inside_tree():
		return 1.0
	var out := 0.0
	for v: float in _garage.get("shutters"):
		out += v
	return clampf(out, 0.0, 1.0)

## How open the car you sit in is: doors, hatch, soft top.
static func doors() -> float:
	var c := seat()
	var out := 0.0
	if c:
		for id: String in c.get("hinges"):
			if id.begins_with("door") or id in ["hatch", "top"]:
				out += c.hinges[id].at
	return clampf(out, 0.0, 1.0)

## What gets through something that is partly open: what comes through the shut part and through the gap, added as power.
static func through(b: Vector2, open: float) -> Vector2:
	var low := 10.0 * log(lerpf(pow(10.0, b.x / 10.0), 1.0, open)) / log(10.0)
	var all := 10.0 * log(lerpf(pow(10.0, (b.x + b.y) / 10.0), 1.0, open)) / log(10.0)
	return Vector2(low, all - low)

static func in_room(p: Vector3) -> bool:
	return is_instance_valid(_garage) and _garage.is_inside_tree() and _room.has_point(_garage.to_local(p))

## A shutter hangs in the wall itself. It is as loud out here as in there, so it counts to whatever side you are on.
static func _in_front_wall(p: Vector3) -> bool:
	if not is_instance_valid(_garage) or not _garage.is_inside_tree():
		return false
	var l := _garage.to_local(p)
	return absf(l.z - _room.end.z) < 0.35 and l.x > _room.position.x and l.x < _room.end.x and l.y < _room.end.y

## "street", "hall", or "" for what is in the car with you.
static func side_of(p: Vector3) -> String:
	var c := seat()
	if c and p.distance_to(c.to_global(c.spots.eye)) < REACH:
		return ""
	return "hall" if (inside if _in_front_wall(p) else in_room(p)) else "street"

static func bus(base: String, side: String) -> String:
	return "%s %s" % [base, side] if side and base in AudioBuses.SIDED else base

## What stands between your ears and that place.
static func loss(p: Vector3) -> Vector2:
	var side := side_of(p)
	return _sides[side].goal if side and not _sides.is_empty() else Vector2.ZERO

static func look(cam: Camera3D) -> void:
	ensure()
	if cam:
		inside = in_room(cam.global_position)
	var wall := through(WALL, gap())
	var cabin := through(CABIN, doors()) if seat() else Vector2.ZERO
	_sides.street.goal = cabin + (wall if inside else Vector2.ZERO)
	_sides.hall.goal = cabin + (Vector2.ZERO if inside else wall)

static func glide(dt: float) -> void:
	for s: String in _sides:
		_sides[s].glide(dt)

## Two buses for a running engine, one for all of it and one for what lies under the hood, and their ways. An engine that stands still has to give
## them up when another one starts. Empty if too many run at once: that one is then heard as if everything stood open.
static func engine_ways(who: Node) -> Dictionary:
	ensure()
	var slot := -1
	for i in _engines.size():
		var o: Variant = _engines[i][2]
		if is_instance_valid(o) and o == who:
			slot = i
			break
		if slot < 0 and (not is_instance_valid(o) or o.state == 0):
			slot = i
	if slot < 0:
		return {}
	var last: Variant = _engines[slot][2]
	if is_instance_valid(last) and last != who:
		last.lose_ways()
	_engines[slot][2] = who
	return {"all": _engines[slot][0], "hood": _engines[slot][1], "bus": "Engine %d" % slot, "hood_bus": "Hood %d" % slot}
