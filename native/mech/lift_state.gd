class_name LiftState
extends RefCounted
## A car on its wheels, on a jack and on stands: who carries what, how it leans, what may be done next. No nodes. Lifting shows it and asks it.
## The car is stiff and stands on four springs; a stand or a jack is a post that only pushes. What comes out is a height for each corner.

const IDS := ["fl", "fr", "rl", "rr"]
const NAMES := {"fl": "front left", "fr": "front right", "rl": "rear left", "rr": "rear right"}
const STAND := 0.26    ## how far the car is up when it sits on a stand
const JACK_MAX := 0.46 ## with 0.34 the Cuneo and the Goshawk could never be put on stands: their jacking points are far from where the stands go
const STROKE := 0.055  ## what one stroke of the handle lifts
const POST := 900.0    ## stiffness of a post against 1 for the weight of the car
const LEVEL := 0.05    ## a little pull toward level. On three stands the weight lies exactly over the line between two of them, and the free corner would jump up

var stands := {"fl": 0.0, "fr": 0.0, "rl": 0.0, "rr": 0.0} ## how high each stand holds, 0 when there is none
var jack := ""         ## the corner the jack is at
var jack_up := 0.0     ## how high it holds the car there
var engine_on := false
var bare: Array = []   ## corners whose wheel is off
# Where things are, in the car's own space, from its data.
var wheel := {}
var jack_at := {}
var stand_at := {}
var droop := 0.085     ## how far a wheel hangs down once nothing presses on it
var plane := Vector3.ZERO ## height at the middle, rise per meter to the right, rise per meter to the back

static func make(wheels: Dictionary, jacks: Dictionary, stand_points: Dictionary, hang := 0.085) -> LiftState:
	var s := LiftState.new()
	s.wheel = wheels
	s.jack_at = jacks
	s.stand_at = stand_points
	s.droop = hang
	return s

func to_dict() -> Dictionary:
	return {"stands": stands.duplicate(), "jack": jack, "jack_up": jack_up}

## The jack does not stay under a car overnight: a saved car stands on its stands or on its wheels.
func restore(d: Dictionary) -> void:
	for id: String in IDS:
		stands[id] = float(d.get("stands", {}).get(id, 0.0))
	jack = ""
	jack_up = 0.0
	settle()

func count() -> int:
	return stands.values().filter(func(h: float) -> bool: return h > 0.0).size()

## What Assembly.raise wants to hear: "", "floor_jack" or "jack_stands". On stands means both ends: four of them.
func how() -> String:
	if count() == 4:
		return "jack_stands"
	return "floor_jack" if count() > 0 or jack_up > 0.02 else ""

## {ok, why}: may you lie under it?
func under() -> Dictionary:
	match how():
		"jack_stands":
			return _yes()
		"floor_jack":
			return _no("Nobody goes under a car on a jack. %s." % ("Four stands first, one at each corner" if count() == 0 else "%d of four stands are in" % count()))
	return _no("There is no room down there. Raise it first.")

static func _yes() -> Dictionary:
	return {"ok": true, "why": ""}

static func _no(why: String) -> Dictionary:
	return {"ok": false, "why": why}

# ---------- what you can do ----------

func can_place(id: String) -> Dictionary:
	if engine_on:
		return _no("Engine off first.")
	if jack != "" and jack_up > 0.0 and jack != id:
		return _no("The jack is holding the %s corner. Let it down first." % NAMES[jack])
	var after: Array = IDS.filter(func(c: String) -> bool: return (stands[c] > 0.0) != (c == id))
	if after == ["fl", "rr"] or after == ["fr", "rl"]:
		return _no("Then it would stand on two opposite corners and tip over. Do the corner beside it first.")
	return _yes()

func place(id: String) -> Dictionary:
	var r := can_place(id)
	if r.ok:
		jack = id
		jack_up = 0.0
	return r

## One stroke of the handle, or a part of one. The saddle comes up to the car, and then the car comes up.
func pump(share := 1.0) -> Dictionary:
	if jack == "":
		return _no("Put the jack under a jacking point first.")
	if jack_up >= JACK_MAX - 0.001:
		return _no("That is as high as it goes.")
	jack_up = minf(JACK_MAX, maxf(jack_up, height(jack_at[jack]) - 0.004) + STROKE * share)
	settle()
	return _yes()

## A stand only goes under what the jack holds, never under what leans on another stand.
func can_stand(id: String) -> Dictionary:
	if stands[id] > 0.0:
		return _no("There is a stand at the %s already." % NAMES[id])
	if jack != id:
		return _no("Jack up the %s corner first." % NAMES[id])
	if height(stand_at[id]) < STAND + 0.004:
		return _no("The stand does not fit under yet. A few more strokes.")
	return _yes()

func set_stand(id: String) -> Dictionary:
	var r := can_stand(id)
	if r.ok:
		stands[id] = STAND
	return r

func can_take(id: String) -> Dictionary:
	if stands[id] <= 0.0:
		return _no("There is no stand at the %s." % NAMES[id])
	if jack != id or height(stand_at[id]) < stands[id] + 0.004:
		return _no("The car is standing on it. Take the weight on the jack first.")
	if id in bare:
		return _no("The %s wheel is off. It goes back on first." % NAMES[id])
	return _yes()

func take_stand(id: String) -> Dictionary:
	var r := can_take(id)
	if r.ok:
		stands[id] = 0.0
	return r

## Opens the valve: it sinks as far as you let it. Once the car rests on something else the saddle comes free.
func release(by: float) -> Dictionary:
	if jack == "":
		return _no("There is no jack under it.")
	if stands[jack] <= 0.0 and jack in bare:
		return _no("The %s wheel is off. A stand goes under, or the wheel goes back on." % NAMES[jack])
	jack_up = maxf(0.0, jack_up - by)
	settle()
	if jack_up < height(jack_at[jack]) - 0.012 or jack_up <= 0.0:
		jack_up = 0.0
		settle()
	return _yes()

func take_jack() -> Dictionary:
	if jack_up > 0.0:
		return _no("It is holding the car. Let it down first.")
	jack = ""
	return _yes()

# ---------- how the car sits ----------

func height(p: Vector3) -> float:
	return plane.x + plane.y * p.x + plane.z * p.z

## How far each wheel hangs below its place at rest, 0 to droop.
func hang(id: String) -> float:
	return clampf(height(wheel[id]), 0.0, droop)

func in_air(id: String) -> bool:
	return height(wheel[id]) > droop + 0.002 or id in bare

## Finds the rest position of a stiff car on springs and posts: Newton steps on three unknowns.
func settle() -> void:
	var posts: Array[Array] = []
	for id: String in IDS:
		if stands[id] > 0.0:
			posts.append([stand_at[id], stands[id]])
	if jack != "" and jack_up > 0.0:
		posts.append([jack_at[jack], jack_up])
	var spring := 1.0 / (4.0 * droop) # four of them carry a weight of 1 at rest
	# The weight sits between the wheels, so that the car is level when nobody lifts it.
	var mid := Vector3.ZERO
	for id: String in IDS:
		mid += (wheel[id] as Vector3) / 4.0
	var x := plane
	for step in 40:
		var g := Vector3(1.0, mid.x, mid.z) + Vector3(0, x.y, x.z) * LEVEL
		var h := Basis(Vector3(1e-4, 0, 0), Vector3(0, 1e-4 + LEVEL, 0), Vector3(0, 0, 1e-4 + LEVEL))
		for id: String in IDS:
			var v := Vector3(1, wheel[id].x, wheel[id].z)
			var press := droop - x.dot(v)
			if press > 0.0 and not id in bare:
				g -= v * press * spring
				h = _add(h, v, spring)
		for p in posts:
			var v := Vector3(1, p[0].x, p[0].z)
			var press: float = p[1] - x.dot(v)
			if press > 0.0:
				g -= v * press * POST
				h = _add(h, v, POST)
		var d := h.inverse() * g
		if d.length() > 0.08:
			d = d.normalized() * 0.08
		x -= d
		if d.length() < 1e-6:
			break
	plane = x if posts else Vector3.ZERO

static func _add(m: Basis, v: Vector3, k: float) -> Basis:
	return Basis(m.x + v * v.x * k, m.y + v * v.y * k, m.z + v * v.z * k)

## Where the car's own origin goes, seen from where it stands on its wheels.
func pose() -> Transform3D:
	var up := Vector3(-plane.y, 1.0, -plane.z).normalized()
	var z := Vector3(0, plane.z, 1.0).normalized()
	var x := up.cross(z).normalized()
	return Transform3D(Basis(x, up, x.cross(up)), Vector3(0, plane.x, 0))
