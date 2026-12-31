class_name ViewRoute
## The way the eyes take from one place at a car to another: straight when nothing is in between, else out, round the outside and in again.
## It used to go straight in any case, through doors, seats and engine.

const OUT := 0.55    ## how far from the car the way round it runs
const BLOCKED := 6.0 ## meters a way through metal counts for. Never forbidden: somebody shut in must get out
const NEAREST := 16  ## as many points of the way round are tried from either end
const STEPS := 12    ## points round the car at one height
const SOFT := 0.22   ## corners are rounded over so many meters

## `place` carries `hull` (the car, in its own space, wheels on y = 0) into the world. `toll` (a, b) -> float: 0 with room
## for a head all the way, a little when it is tight, BLOCKED when something solid is in between.
static func plan(from: Vector3, to: Vector3, hull: AABB, place: Transform3D, toll: Callable) -> PackedVector3Array:
	if from.distance_to(to) < 0.02 or toll.call(from, to) < 1.0:
		return PackedVector3Array([from, to])
	var pts := _round(hull, place)
	var n := pts.size()
	pts.append(from)
	pts.append(to)
	var bends := {} # how to get from an end to a point of the way round: straight, or over a point between
	var cost := PackedFloat32Array()
	cost.resize(n + 2)
	cost.fill(INF)
	var last := PackedInt32Array()
	last.resize(n + 2)
	last.fill(-1)
	var done := {}
	var ends := {n: _links(from, pts, n, toll, bends, n), n + 1: _links(to, pts, n, toll, bends, n + 1)}
	cost[n] = 0.0
	cost[n + 1] = from.distance_to(to) * 1.0 + BLOCKED * 2.0
	last[n + 1] = n
	while true:
		var at := -1
		for i in n + 2:
			if not done.has(i) and cost[i] < INF and (at < 0 or cost[i] < cost[at]):
				at = i
		if at < 0 or at == n + 1:
			break
		done[at] = true
		for i in n + 2:
			if done.has(i) or i == n:
				continue
			var step := INF
			if at == n:
				step = ends[n].get(i, INF)
			elif i == n + 1:
				step = ends[n + 1].get(at, INF)
			elif _next_to(at, i):
				step = pts[at].distance_to(pts[i]) + float(toll.call(pts[at], pts[i])) # an open door stands in the way round
			if cost[at] + step < cost[i]:
				cost[i] = cost[at] + step
				last[i] = at
	var out := PackedVector3Array()
	var k := n + 1
	while k >= 0:
		out.insert(0, pts[k])
		var before := last[k]
		var bend: Variant = bends.get(Vector2i(n + 1, before) if k == n + 1 else Vector2i(n, k) if before == n else Vector2i(-1, -1))
		if bend != null:
			out.insert(0, bend)
		k = before
	return out

static func length(way: PackedVector3Array) -> float:
	var l := 0.0
	for i in range(1, way.size()):
		l += way[i - 1].distance_to(way[i])
	return l

## How far the corners can be rounded without touching anything on the inside of a bend.
static func softness(way: PackedVector3Array, toll: Callable) -> float:
	var l := length(way)
	for soft: float in [SOFT, SOFT * 0.4]:
		var clear := true
		var was := way[0]
		for i in range(1, 41):
			var p := at(way, l * i / 40.0, soft)
			if toll.call(was, p) >= BLOCKED:
				clear = false
				break
			was = p
		if clear:
			return soft
	return 0.0

## The point `s` meters along it, with the corners rounded.
static func at(way: PackedVector3Array, s: float, round_ := SOFT) -> Vector3:
	var l := length(way)
	var soft := minf(round_, minf(s, l - s))
	if soft <= 0.001 or way.size() < 3:
		return _on(way, s)
	var sum := Vector3.ZERO
	for i in 7:
		sum += _on(way, s + soft * (i - 3) / 3.0)
	return sum / 7.0

static func _on(way: PackedVector3Array, s: float) -> Vector3:
	for i in range(1, way.size()):
		var d := way[i - 1].distance_to(way[i])
		if s <= d and d > 0.0:
			return way[i - 1].lerp(way[i], maxf(s, 0.0) / d)
		s -= d
	return way[-1]

## Points round the car at the height of the wheels, of the windows and above the roof. Under a raised car the lowest ones lead in.
static func _round(hull: AABB, place: Transform3D) -> PackedVector3Array:
	var x := hull.size.x * 0.5 + OUT
	var z := hull.size.z * 0.5 + OUT
	var mid := hull.get_center()
	var up := place.origin.y
	var out := PackedVector3Array()
	for y: float in ([0.35, 1.0, hull.end.y + 0.3] if up < 0.3 else [0.35 - up, 0.45, hull.end.y + 0.3]):
		for p: Vector2 in [Vector2(-x, -z), Vector2(0, -z), Vector2(x, -z), Vector2(x, -z * 0.5), Vector2(x, 0), Vector2(x, z * 0.5), Vector2(x, z), Vector2(0, z), Vector2(-x, z), Vector2(-x, z * 0.5), Vector2(-x, 0), Vector2(-x, -z * 0.5)]:
			out.append(place * Vector3(mid.x + p.x, y, mid.z + p.y))
	return out

## {point: meters} from one end to the points of the way round. Out of a tight corner you back off first, whichever way there is room.
static func _links(end: Vector3, pts: PackedVector3Array, n: int, toll: Callable, bends: Dictionary, id: int) -> Dictionary:
	var near := range(n)
	near.sort_custom(func(a: int, b: int) -> bool: return end.distance_squared_to(pts[a]) < end.distance_squared_to(pts[b]))
	var out := {}
	var open := false
	for i: int in near.slice(0, NEAREST):
		var t: float = toll.call(end, pts[i])
		open = open or t < 1.0
		out[i] = end.distance_to(pts[i]) + t
	if open:
		return out
	for far: float in [0.35, 0.7, 1.1]:
		for y: float in [0.0, 0.7, 1.5, -0.7]:
			for k in 8:
				if y > 1.0 and k % 2:
					continue
				var by := end + Vector3(cos(TAU * k / 8.0), y, sin(TAU * k / 8.0)).normalized() * far
				var first: float = toll.call(end, by)
				if first >= 1.0:
					continue
				for i: int in near.slice(0, NEAREST):
					var d := end.distance_to(by) + by.distance_to(pts[i]) + first
					if d >= float(out[i]):
						continue
					var t: float = toll.call(by, pts[i])
					if d + t < float(out[i]):
						out[i] = d + t
						bends[Vector2i(id, i)] = by
						open = open or t < 1.0
		if open:
			break
	return out

## Neighbors on the way round: one point further at the same height, or the same place at another height.
static func _next_to(a: int, b: int) -> bool:
	if a / STEPS == b / STEPS:
		return posmod(a - b, STEPS) in [1, STEPS - 1]
	return posmod(a - b, STEPS) == 0 and absi(a - b) == STEPS
