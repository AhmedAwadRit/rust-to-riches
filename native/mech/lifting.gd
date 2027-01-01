class_name Lifting
extends HandsOn
## The heavy half of the garage: floor jack, four stands, engine hoist and engine stand. One node serves every car.
##
##   var lifting := Lifting.new(); add_child(lifting)
##   lifting.hud.connect(main.hud_call); lifting.garage = main.garage; lifting.tools = your MechTools (or null: owns everything)
##   await lifting.up(car, player.cam)        true once it sits on four stands
##   await lifting.down(car, player.cam)      true once it is on its wheels
##   await lifting.engine_out(car, player.cam)   await lifting.engine_in(car, player.cam)
##   lifting.done(player.cam)                 after any of them: back to the player's eyes
##   lifting.restore(car)                     after a car was put in its place: a loaded game, a new day
##   Lifting.count_wheels(car)                before it drives: a wheel that is off carries nothing
##
## It sets asm.raise(), so what is `under` or `wheel` can be reached, and keeps the rest in asm.state.lift. LiftState decides what is allowed.
## `use` works the handle, one stroke a press. `interact` moves a stand, `alt` opens the valve. Left and right choose the corner.

const PROPS := "res://assets/garage/props/%s.glb"
const HOOD := 100.0                    ## degrees, folded back for the hoist
const PAST := 0.05                     ## a lengthwise engine comes this much further forward before it levels
const LEAN := 8.0                      ## degrees a front wheel leans at most when it hangs between two arms
const RISE := 0.68                     ## how far an engine comes up at least
const PLATE := 0.53                    ## from the stand's plate to the middle of the engine: the gearbox fits between. More for a longer one
const OUT_BY := 0.90                   ## an engine under the rear body rolls this far back on the jack before the hoist can have it
const AXIS := 0.08                     ## the engine turns about a line this far above its crankshaft

enum Doing { NOTHING, UP, DOWN, OUT, IN }

var garage: Node3D          ## its own jack, stands and hoist disappear while ours are in use
var tools: MechTools
var car: Car
var state: LiftState
var doing := Doing.NOTHING
var corner := "fl"
var _cars := {}             ## car: LiftState
var _gear := {}             ## car: {corner: stand}
var _jack: Node3D
var _arm: Node3D
var _cup: Node3D
var _handle_node: Node3D
var _handle_home := Basis.IDENTITY
var _handle := 0.0
var _away_by := 1.0         ## the jack: 1 out of the way, 0 under the car
var _view := {}
var _refused := ""
# hoist
var _hoist: MechHoist
var _sling: Array[MeshInstance3D] = []
var _rise := 0.0            ## 0 in the car, 1 clear of it
var _path := 0.0            ## 0 over the car, 1 over the stand
var _hooked := false
var _here := 0.0            ## the hoist rolls in
var _face := Vector3.INF   ## what the player looks at afterwards
var _leave := 0.0           ## the empty hoist rolls away from the stand
var _run_in := -1.0         ## from how far, or as far as the wall behind it lets it. Below 0: not looked yet
var _swing := Vector2.ZERO
var _swing_v := Vector2.ZERO
var _last_hook := Vector3.INF
var _draw := 0.0            ## how far a lengthwise engine comes forward while it rises
var _high := RISE           ## how far this one has to come up to clear the front of the car
var _ears := []             ## where the sling holds the engine
var _reach := 0.6           ## the hook hangs this far above the crankshaft
var _drop := 0.46           ## and on this much chain
var _from_car := Transform3D.IDENTITY ## where the hoist picks the engine up: its place, but the car's directions
var _back := false          ## the body is above the engine: out on the jack first, then up
var _jacked := false        ## the jack has been called
var _under := 0.0           ## 1: it stands under the engine
var _out := 0.0             ## 1: the engine stands behind the car
var _sump := Vector3.ZERO   ## what the jack carries it by, in the engine's own space
var _plate := PLATE
var _round: Curve2D         ## the hook's way around the car, in the car's floor plan. null: the stand is on the engine's side, nothing in between
var _last_corner := 0.0     ## the share of that way at which the last corner is behind it
var _side := 1.0            ## which side of the car it goes along
var _bolted := false
var _arms: Node3D
var _stand: Node3D

static func _prop(id: String) -> Node3D:
	if ResourceLoader.exists(PROPS % id):
		var n := (load(PROPS % id) as PackedScene).instantiate() as Node3D
		for c in n.find_children("*", "CollisionObject3D", true, false):
			(c as CollisionObject3D).collision_layer = 0
		return n
	return Node3D.new()

# ---------- where a car stands ----------

func state_of(c: Car) -> LiftState:
	if _cars.has(c):
		return _cars[c]
	var w := {}
	var j := {}
	var s := {}
	for id: String in LiftState.IDS:
		w[id] = c.spots["wheel_" + id]
		for pair: Array in [["jack", j, 0.0, 0.69], ["stand", s, 0.12, 0.42]]:
			var n := c.find("mount_%s_%s" % [pair[0], id])
			var p: Vector3 = c.spots["wheel_" + id]
			pair[1][id] = c.here(n) if n else Vector3(signf(p.x) * pair[3], 0.18, p.z * 0.5)
	var st := LiftState.make(w, j, s, c.spec.travel * 0.5)
	st.settle()
	_cars[c] = st
	c.tree_exiting.connect(_forget.bind(c), CONNECT_ONE_SHOT)
	return st

func _forget(c: Car) -> void:
	for n: Node in _gear.get(c, {}).values():
		n.queue_free()
	_gear.erase(c)
	_cars.erase(c)
	if car == c:
		_away = true

## Shows a car the way it was left. Call it when the car has just been put on the floor of its bay.
func restore(c: Car) -> void:
	c.set_meta("ground", c.global_transform)
	var st := state_of(c)
	var saved: Dictionary = (c.asm.state if c.asm else c.extra.get("mech", {})).get("lift", {})
	st.restore(saved)
	st.bare = missing(c)
	pose(c, st)
	_show_stands(c)
	if c.asm:
		c.asm.raise(st.how())
		if c.asm.state.get("engine_out", false):
			_on_stand(c, float(saved.get("turn", 0.0)))

static func ground(c: Car) -> Transform3D:
	if not c.has_meta("ground"):
		c.set_meta("ground", c.global_transform)
	return c.get_meta("ground")

## Puts the car where the jack and the stands hold it, with its wheels hanging or carrying.
static func pose(c: Car, s: LiftState) -> void:
	c.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF if s.how() != "" else Node.PHYSICS_INTERPOLATION_MODE_INHERIT
	c.global_transform = ground(c) * s.pose()
	if c.shade: # stays down
		c.shade.global_transform = ground(c).translated_local(Vector3.UP * 0.012)
	var lows := {}
	for id: String in LiftState.IDS:
		lows[id] = s.hang(id)
		c.wheels[id].press = c.spec.travel * 0.5 - lows[id]
	hang_wheels(c, lows)

## Width, height and length as the car's own data has them. `Car.size` was the Pico's for every car when this was written.
static func size_of(c: Car) -> Vector3:
	var s: Array = c.info.get("size", [])
	return Vector3(s[0], s[1], s[2]) if s.size() == 3 else c.size

## Each wheel this far below its place, and everything between it and the body along with it.
static func hang_wheels(c: Car, lows: Dictionary) -> void:
	var led := {}
	var bones := {}
	if c.engine:
		if not c.engine.has_meta("level"):
			c.engine.set_meta("level", [c.engine._home.duplicate(), c.engine._bolt_home.duplicate()])
		led = _led(c, lows)
		for e: String in ["fl", "fr"]:
			if c.engine.part_nodes.has("arm_" + e) and c.engine.part_nodes.has("arm_f_upper_" + e):
				bones[e] = _two_arms(c, e, minf(lows[e], droop(c, e)))
	for id: String in LiftState.IDS:
		var n := c.find("knuckle_" + id)
		if n == null:
			n = c.find("carrier_" + id)
		if n == null:
			continue
		var at: Vector3 = c.spots["wheel_" + id]
		n.position = at - Vector3.UP * lows[id]
		if led.has(id): # an axle or a trailing arm leans the wheel, and moves it a little forward or back
			n.position = led[id] * at
			if id.begins_with("r"):
				if not n.has_meta("straight"):
					n.set_meta("straight", n.basis)
				n.basis = (led[id] as Transform3D).basis * (n.get_meta("straight") as Basis)
		elif bones.has(id): # the steering may have turned it, so only the lean is taken back and put on again
			var lean: Basis = bones[id].knuckle.basis
			n.position = bones[id].knuckle * at
			n.basis = (lean * (n.get_meta("lean", Basis.IDENTITY) as Basis).inverse() * n.basis).orthonormalized()
			n.set_meta("lean", lean)
	if c.engine:
		_springs(c, lows, led, bones)

## How far a front wheel between two arms can hang before the upper arm holds it: up to there it leans less than LEAN. Then it leaves the floor.
static func droop(c: Car, end: String) -> float:
	var v := c.engine
	if v == null or not v.part_nodes.has("arm_" + end) or not v.part_nodes.has("arm_f_upper_" + end):
		return INF
	if not v.has_meta("droop_" + end):
		var far := 0.0
		while far < 0.16 and absf(_two_arms(c, end, far + 0.002).lean) < deg_to_rad(LEAN):
			far += 0.002
		v.set_meta("droop_" + end, far)
	return v.get_meta("droop_" + end)

## A knuckle between two arms. Each arm turns about its own bolts, the knuckle keeps its length between the two ball joints, so the wheel leans a little
## and comes in a little while it sinks. How the knuckle, the lower and the upper arm have moved in the car.
static func _two_arms(c: Car, end: String, low: float) -> Dictionary:
	var v := c.engine
	var home: Dictionary = v.get_meta("level")[0]
	var hub: Vector3 = c.spots["wheel_" + end]
	var p: Vector3 = home["arm_" + end].origin
	var q: Vector3 = home["arm_f_upper_" + end].origin
	var ball := _ball_joints(c, end)
	var l: Vector3 = ball[0] - p
	var u: Vector3 = ball[1] - q
	var k: Vector3 = ball[1] - ball[0]
	u.z = 0.0
	var a := 0.0
	var lean := 0.0
	var foot: Vector3 = ball[0]
	var e := u
	for i in 12:
		foot = p + Basis(Vector3.BACK, a) * l
		for j in 4: # the lean with which the upper ball joint is as far from its bolts as the arm is long
			var top := Basis(Vector3.BACK, lean) * k
			e = foot + top - q
			e.z = 0.0
			lean -= (e.length_squared() - u.length_squared()) / (2.0 * e.dot(Vector3(-top.y, top.x, 0)))
		var y: float = (foot + Basis(Vector3.BACK, lean) * (hub - (ball[0] as Vector3))).y
		if absf(y - (hub.y - low)) < 0.00001:
			break
		a = clampf(a - (y - (hub.y - low)) / (Basis(Vector3.BACK, a) * l).x, -0.8, 0.8)
	var b := u.signed_angle_to(e, Vector3.BACK)
	var knuckle := _about(ball[0], Basis(Vector3.BACK, lean))
	knuckle.origin += foot - (ball[0] as Vector3)
	return {"knuckle": knuckle, "lower": _about(p, Basis(Vector3.BACK, a)), "upper": _about(q, Basis(Vector3.BACK, b)), "lean": lean}

## The lower and the upper ball joint of a front hub, in the car: its lowest and its highest nut.
static func _ball_joints(c: Car, end: String) -> Array:
	var v := c.engine
	var bolts: Dictionary = v.get_meta("level")[1]
	var hub: Vector3 = c.spots["wheel_" + end]
	var at: Array = []
	for f: Dictionary in v.asm.parts["hub_" + end].get("fasteners", []) if v.asm.parts.has("hub_" + end) else []:
		if bolts.has(f.id):
			var o: Vector3 = (bolts[f.id] as Transform3D).origin
			at.append(o + hub if str(v.bolt_nodes[f.id].get_parent().name).begins_with("knuckle") else o)
	at.sort_custom(func(a: Vector3, b: Vector3) -> bool: return a.y < b.y)
	if at.size() >= 2 and at[-1].y - at[0].y > 0.1:
		return [at[0], at[-1]]
	return [_far_end(v, "arm_" + end), _far_end(v, "arm_f_upper_" + end)]

## How the thing that leads a wheel has moved in the car, for each corner that has one: a live axle takes both wheels along, a trailing arm its own.
## A twist beam and the front struts are not in here; those are done by their own rules in _springs.
static func _led(c: Car, lows: Dictionary) -> Dictionary:
	var v := c.engine
	var home: Dictionary = v.get_meta("level")[0]
	var out := {}
	for e: String in ["r", "f"]:
		var l: Vector3 = c.spots["wheel_" + e + "l"]
		var r: Vector3 = c.spots["wheel_" + e + "r"]
		if v.part_nodes.has("axle_rear" if e == "r" else "axle_front"):
			var mid := (l + r) * 0.5
			var down: float = (lows[e + "l"] + lows[e + "r"]) * 0.5
			var move := _about(mid, Basis(Vector3.BACK, -asin(clampf((lows[e + "r"] - lows[e + "l"]) / maxf(r.x - l.x, 0.5), -0.9, 0.9))))
			move.origin.y -= down
			if home.has("arm_" + e + "l"): # the links keep their length, so they pull it towards their front ends
				var p: Vector3 = home["arm_" + e + "l"].origin
				var arm := _far_end(v, "arm_" + e + "l") - p
				move.origin.z += signf(arm.z) * sqrt(maxf(arm.y * arm.y + arm.z * arm.z - pow(arm.y - down, 2.0), 0.0)) - arm.z
			out[e + "l"] = move
			out[e + "r"] = move
		elif e == "r" and not v.part_nodes.has("beam"):
			for id: String in ["rl", "rr"]:
				if home.has("arm_" + id):
					out[id] = _trail(v, "arm_" + id, l if id == "rl" else r, lows[id])
	return out

## A trailing arm swings about the line through its two bolts until the wheel is that much lower.
static func _trail(v: AssemblyView, arm: String, wheel: Vector3, low: float) -> Transform3D:
	var bolts: Dictionary = v.get_meta("level")[1]
	var pivot: Vector3 = v.get_meta("level")[0][arm].origin
	var axis := Vector3.RIGHT
	var ends := []
	for f: Dictionary in v.asm.parts[arm].get("fasteners", []):
		if bolts.has(f.id):
			ends.append((bolts[f.id] as Transform3D).origin)
	if ends.size() >= 2 and ends[0].distance_to(ends[1]) > 0.08:
		axis = (ends[1] - ends[0]).normalized()
		pivot = ends[0]
	var a := 0.0
	for i in 6:
		var now := Basis(axis, a) * (wheel - pivot)
		var falls := axis.cross(now).y
		if absf(falls) < 0.05:
			break
		a = clampf(a - (now.y - (wheel.y - pivot.y - low)) / falls, -1.0, 1.0)
	return _about(pivot, Basis(axis, a))

## The end of a rod that is not its origin: its bolt there, or else the end of its shape.
static func _far_end(v: AssemblyView, id: String) -> Vector3:
	var h: Transform3D = v.get_meta("level")[0][id]
	var bolts: Dictionary = v.get_meta("level")[1]
	var out := h.origin
	for f: Dictionary in v.asm.parts[id].get("fasteners", []):
		if bolts.has(f.id) and (bolts[f.id] as Transform3D).origin.distance_to(h.origin) > maxf(0.1, out.distance_to(h.origin)):
			out = (bolts[f.id] as Transform3D).origin
	if out == h.origin:
		var box: AABB = v._box[id]
		var at := box.get_center()
		var i := box.get_longest_axis_index()
		at[i] = box.end[i] if absf(box.end[i]) > absf(box.position[i]) else box.position[i]
		out = h * at
	return out

## Turns a rod about `fixed` so that its other end goes along to where that has gone. When the axle leans, the last few millimeters are stretched.
static func _swing_to(fixed: Vector3, was: Vector3, now: Vector3) -> Transform3D:
	var a := was - fixed
	var b := now - fixed
	var d := a.normalized()
	var more := b.length() / a.length() - 1.0
	var longer := Basis(Vector3.RIGHT + d * d.x * more, Vector3.UP + d * d.y * more, Vector3.BACK + d * d.z * more)
	return _about(fixed, Basis(Quaternion(d, b.normalized())) * longer)

## The arms, shafts and springs follow a wheel that hangs this far below its place. Parts and bolts that are off stay where they are.
static func _springs(c: Car, lows: Dictionary, led: Dictionary, bones: Dictionary) -> void:
	var v := c.engine
	var home: Dictionary = v.get_meta("level")[0]
	var bolts: Dictionary = v.get_meta("level")[1]
	var tail: float = (lows.rl + lows.rr) * 0.5
	for id: String in v.part_nodes:
		var end := id.right(2)
		var h: Transform3D = home[id]
		var box: AABB = v._box[id]
		var move := Transform3D.IDENTITY # in the space of its parent
		var low: float = lows.get(end, 0.0)
		var side := -1.0 if end.ends_with("l") else 1.0
		if id == "axle_rear" or id == "axle_front":
			move = led["rl" if id == "axle_rear" else "fl"]
		elif id == "panhard":
			var on: String = "rl" if v.part_nodes.has("axle_rear") else "fl"
			if not led.has(on):
				continue
			var tip := _far_end(v, id)
			move = _swing_to(h.origin, tip, led[on] * tip)
		elif led.has(end) and id.begins_with("arm_"):
			move = led[end]
			if v.part_nodes.has("axle_rear" if end.begins_with("r") else "axle_front"): # a link: one end on the body, one on the axle
				var tip := _far_end(v, id)
				move = _swing_to(h.origin, tip, led[end] * tip)
		elif led.has(end) and id.begins_with("driveshaft_r"): # drawn from the wheel in
			var hub: Vector3 = c.spots["wheel_" + end]
			var joint := h * Vector3(box.end.x if side < 0.0 else box.position.x, 0, 0)
			var now: Vector3 = led[end] * hub
			move = _about(hub, Basis(Quaternion((hub - joint).normalized(), (now - joint).normalized()))) # it slides in the differential, not in the hub
			move.origin += now - hub
		elif id == "propshaft" and led.has("rl") and v.part_nodes.has("axle_rear"): # its back end hangs on the axle, the front in the gearbox or its bearing
			var last := (h * box).end.z
			var from := h.origin.z
			_bend(v, id, [func(p: Vector3) -> float: return clampf((p.z - from) / maxf(last - from, 0.1), 0.0, 1.0)], [(lows.rl + lows.rr) * 0.5])
			continue
		elif id == "propshaft_front" and led.has("fl"): # from the transfer case forward to a front axle
			var whole := h * box
			_bend(v, id, [func(p: Vector3) -> float: return clampf((whole.end.z - p.z) / maxf(whole.size.z, 0.1), 0.0, 1.0)], [(lows.fl + lows.fr) * 0.5])
			continue
		elif id == "antiroll" or id == "antiroll_rear": # its middle stays in its clamps on the body, each end goes with the arm on its side
			var ends := _bar_ends(v, id)
			var from := _bar_clamps(v, id, ends[0].z)
			var downs := []
			for i in 2:
				var on: String = ("f" if id == "antiroll" else "r") + "lr"[i]
				var arm := Transform3D.IDENTITY
				if led.has(on):
					arm = led[on]
				elif bones.has(on):
					arm = bones[on].lower
				elif on.begins_with("f") and v._box.has("arm_" + on):
					arm = _wishbone(v, "arm_" + on, lows[on])
				downs.append(ends[i].y - (arm * ends[i]).y)
			var share := func(p: Vector3) -> float: return clampf((p.z - from) / (ends[0].z - from), 0.0, 1.0)
			_bend(v, id, [func(p: Vector3) -> float: return share.call(p) if p.x < 0.0 else 0.0, func(p: Vector3) -> float: return share.call(p) if p.x >= 0.0 else 0.0], downs)
			continue
		elif led.has(end) and id.begins_with("spring_") and _eyes(v, id) != Vector2.ZERO: # a leaf spring: the eyes stay on the frame, the middle goes with the axle
			var eyes := _eyes(v, id)
			var seat := h.origin.z
			_bend(v, id, [func(p: Vector3) -> float:
				var t := clampf((p.z - eyes.x) / (seat - eyes.x) if p.z < seat else (eyes.y - p.z) / (eyes.y - seat), 0.0, 1.0)
				return t * (3.0 - t * t) * 0.5], [h.origin.y - (led[end] * h.origin).y])
			continue
		elif id.begins_with("strut_f") and not String((v._up[id] as Node).name).begins_with("knuckle") or (id.begins_with("shock_") or id.begins_with("spring_")) \
				and (led.has(end) or end.begins_with("f") and v._box.has("arm_" + end) and not v._box.has("strut_" + end)): # the foot goes with the axle or the arm, the top stays
			var top := h.origin.y + box.end.y
			var d: Vector3 = (led[end] if led.has(end) else bones[end].lower if bones.has(end) else _wishbone(v, "arm_" + end, low)) * h.origin - h.origin
			var tall := maxf(top - h.origin.y, 0.05)
			move = Transform3D(Basis(Vector3.RIGHT, Vector3.UP - d / tall, Vector3.BACK), d * top / tall)
		elif bones.has(end) and id.begins_with("arm_f"):
			move = bones[end].upper if id.begins_with("arm_f_upper") else bones[end].lower
		elif bones.has(end) and id.begins_with("tie_rod_f"):
			var tip := _far_end(v, id)
			move = _swing_to(h.origin, tip, bones[end].knuckle * tip)
		elif id.begins_with("arm_f") or id.begins_with("tie_rod_f"):
			move = _wishbone(v, id, low)
		elif id.begins_with("driveshaft_f"): # this one is drawn from the wheel in
			var out := box.end.x if side < 0.0 else box.position.x
			move = _about(h * Vector3(out, 0, 0), Basis(Vector3.BACK, -side * asin(clampf(low / maxf(absf(out), 0.05), 0.0, 0.9))))
		elif id == "beam":
			move = _about(h.origin, Basis(Vector3.RIGHT, asin(clampf(tail / maxf(box.end.z - 0.06, 0.1), 0.0, 0.9))))
		elif id.begins_with("strut_f") or id.begins_with("spring_f"): # it hangs on the upright and has gone down with it: only its top goes back up to where it is bolted to the car
			var leg := "strut_" + end
			if not v._box.has(leg):
				continue
			var foot: float = (home[leg] as Transform3D).origin.y
			move = _about(Vector3(0, foot, 0), Basis.from_scale(Vector3(1, 1.0 + low / (v._box[leg] as AABB).end.y, 1)))
		elif id.begins_with("shock_r") or id.begins_with("spring_r"):
			var share := 1.0 if id.begins_with("shock") else 0.8 # the spring sits further in on the beam
			move = _about(Vector3(0, h.origin.y + box.end.y, 0), Basis.from_scale(Vector3(1, 1.0 + low * share / box.end.y, 1)))
		else:
			continue
		var there := move * h
		if there.is_equal_approx(v._home[id]):
			continue
		v._home[id] = there
		if v.asm.is_on(id) and not v._flights.has(v.part_nodes[id]):
			v.part_nodes[id].transform = there
		for f: Dictionary in v.asm.parts[id].get("fasteners", []):
			var b: Variant = bolts.get(f.id)
			if b == null:
				continue
			v._bolt_home[f.id] = Transform3D((b as Transform3D).basis, move * (b as Transform3D).origin) if id.begins_with("s") else Transform3D(move.basis.orthonormalized() * (b as Transform3D).basis, move * (b as Transform3D).origin)
			v.place_bolt(f.id)

## A front arm or tie rod swings about its origin on the body until its outer end is that much lower.
static func _wishbone(v: AssemblyView, id: String, low: float) -> Transform3D:
	var box: AABB = v._box[id]
	var left := id.ends_with("l")
	var out := box.position.x if left else box.end.x
	return _about((v.get_meta("level")[0][id] as Transform3D).origin, Basis(Vector3.BACK, (1.0 if left else -1.0) * asin(clampf(low / maxf(absf(out), 0.05), 0.0, 0.9))))

## Where the eyes of a leaf spring are along the car, from its bolts: one well ahead of the axle and one well behind it. Zero: no leaf spring.
static func _eyes(v: AssemblyView, id: String) -> Vector2:
	var seat: float = (v.get_meta("level")[0][id] as Transform3D).origin.z
	var bolts: Dictionary = v.get_meta("level")[1]
	var out := Vector2(seat, seat)
	for f: Dictionary in v.asm.parts[id].get("fasteners", []):
		if bolts.has(f.id):
			var z: float = (bolts[f.id] as Transform3D).origin.z
			out = Vector2(minf(out.x, z), maxf(out.y, z))
	return out if seat - out.x > 0.3 and out.y - seat > 0.3 else Vector2.ZERO

## Where an anti-roll bar takes hold of the arms, left and right: the ends of its shape that are furthest from its clamps.
static func _bar_ends(v: AssemblyView, id: String) -> Array[Vector3]:
	var b: AABB = (v.get_meta("level")[0][id] as Transform3D) * (v._box[id] as AABB)
	var clamps := _bar_clamps(v, id, NAN)
	var z := b.end.z if b.end.z - clamps > clamps - b.position.z else b.position.z
	return [Vector3(b.position.x + 0.015, b.get_center().y, z), Vector3(b.end.x - 0.015, b.get_center().y, z)]

## Where its clamps end on the side that is nearer to `to`, along the car. Without a side: their middle.
static func _bar_clamps(v: AssemblyView, id: String, to: float) -> float:
	var bolts: Dictionary = v.get_meta("level")[1]
	var z := []
	for f: Dictionary in v.asm.parts[id].get("fasteners", []):
		if bolts.has(f.id):
			z.append((bolts[f.id] as Transform3D).origin.z)
	if z.is_empty():
		return (v.get_meta("level")[0][id] as Transform3D).origin.z
	return (z.min() + z.max()) * 0.5 if is_nan(to) else z.max() + 0.02 if to > z.max() else z.min() - 0.02

## Bends a part down by `lows[i]` where `shares[i]` (of a place in the car) is 1, and not at all where it is 0. Its shape gets one shape key for each,
## the first time it is needed. Its bolts go along.
static func _bend(v: AssemblyView, id: String, shares: Array, lows: Array) -> void:
	var node: Node3D = v.part_nodes[id]
	var level: Transform3D = v.get_meta("level")[0][id]
	if lows.any(func(low: float) -> bool: return absf(low) > 0.0005) and not node.has_meta("bends"):
		node.set_meta("bends", true)
		for m: MeshInstance3D in v._own[id]:
			var at := level * node.global_transform.affine_inverse() * m.global_transform
			var down := at.basis.inverse() * Vector3.DOWN
			var made := ArrayMesh.new()
			for k in shares.size():
				made.add_blend_shape("low_%d" % k)
			made.blend_shape_mode = Mesh.BLEND_SHAPE_MODE_NORMALIZED
			for i in m.mesh.get_surface_count():
				var a := m.mesh.surface_get_arrays(i)
				var keys: Array[Array] = []
				for share: Callable in shares:
					var moved: PackedVector3Array = a[Mesh.ARRAY_VERTEX].duplicate()
					for n in moved.size():
						moved[n] += down * float(share.call(at * moved[n]))
					var key := []
					key.resize(3) # places, normals, tangents
					key[Mesh.ARRAY_VERTEX] = moved
					key[Mesh.ARRAY_NORMAL] = a[Mesh.ARRAY_NORMAL]
					key[Mesh.ARRAY_TANGENT] = a[Mesh.ARRAY_TANGENT]
					keys.append(key)
				made.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, keys)
				made.surface_set_material(i, m.mesh.surface_get_material(i))
			m.mesh = made
			m.extra_cull_margin = 0.2
	if node.has_meta("bends"):
		for m: MeshInstance3D in v._own[id]:
			for k in shares.size():
				m.set_blend_shape_value(k, lows[k])
	var bolts: Dictionary = v.get_meta("level")[1]
	for f: Dictionary in v.asm.parts[id].get("fasteners", []):
		if bolts.has(f.id):
			var b: Transform3D = bolts[f.id]
			var down := 0.0
			for k in shares.size():
				down += lows[k] * float(shares[k].call(b.origin))
			v._bolt_home[f.id] = Transform3D(b.basis, b.origin + Vector3.DOWN * down)
			v.place_bolt(f.id)

static func _about(pivot: Vector3, b: Basis) -> Transform3D:
	return Transform3D(b, pivot - b * pivot)

## Wheels that are off, as corners.
static func missing(c: Car) -> Array:
	return LiftState.IDS.filter(func(id: String) -> bool: return c.asm != null and c.asm.parts.has("wheel_" + id) and not c.asm.is_on("wheel_" + id))

## A wheel in the corner of the garage does not carry the car. Returns the corners without one. Call it before driving and after work on wheels.
static func count_wheels(c: Car) -> Array:
	var out := missing(c)
	for id: String in LiftState.IDS:
		var w: Dictionary = c.wheels[id]
		_turn_what_is_on(c, id)
		if id in out:
			if w.node:
				w["had"] = w.node
			w.node = null
			w.pos = (c.spots["wheel_" + id] as Vector3) + Vector3.UP * 60.0 # its ray finds no road
			w.ground = false
			w.press = 0.0
		else:
			w.pos = c.spots["wheel_" + id]
			if w.has("had"):
				w.node = w.had
				w.erase("had")
	return out

## The car turns wheel, disc, hub and wheel bolts together. What lies on the blanket does not turn along.
static func _turn_what_is_on(c: Car, id: String) -> void:
	if c.asm == null:
		return
	var key := "turns_" + id
	if not c.has_meta(key):
		c.set_meta(key, c._turning.get(id, []).duplicate())
	c._turning[id] = (c.get_meta(key) as Array).filter(func(pair: Array) -> bool:
		var n := String(pair[0].name)
		if n.begins_with("bolt_"):
			var fid := n.trim_prefix("bolt_")
			return not c.asm.fasteners.has(fid) or (c.asm.is_on(c.asm.fasteners[fid].part) and c.asm.fs(fid).turn >= 1.0)
		return c.asm.is_on(n.trim_prefix("part_")) or not c.asm.parts.has(n.trim_prefix("part_")))

## Wheels straight and level again, before anything is measured from them.
static func _square(c: Car) -> void:
	for id: String in LiftState.IDS:
		_turn_what_is_on(c, id)
		var w: Dictionary = c.wheels[id]
		w.turn = 0.0
		w.spin = 0.0
		w.press = c.spec.travel * 0.5
		w.pos = c.spots["wheel_" + id]
		c._show(id, 0.0)
		for p: String in ["wheel_", "disc_", "drum_", "hub_"]:
			if c.asm and c.asm.parts.has(p + id):
				c.engine.place_bolts(p + id)

func _keep() -> void:
	if car.asm:
		car.asm.state.lift = state.to_dict()
		car.asm.raise(state.how())

func _show_stands(c: Car) -> void:
	var st: LiftState = _cars[c]
	if not _gear.has(c):
		_gear[c] = {}
	for id: String in LiftState.IDS:
		var g: Dictionary = _gear[c]
		if st.stands[id] > 0.0 and not g.has(id):
			var n := _prop("jack_stand")
			add_child(n)
			var at := ground(c) * Vector3(st.stand_at[id].x, 0, st.stand_at[id].z)
			n.global_transform = Transform3D(ground(c).basis * Basis(Vector3.UP, 0.4 * (1.0 if id.ends_with("l") else -1.0)) * Basis.from_scale(Vector3(1, (st.stand_at[id].y + st.stands[id]) / 0.462, 1)), at)
			g[id] = n
		elif st.stands[id] <= 0.0 and g.has(id):
			g[id].queue_free()
			g.erase(id)
	_garage_gear()

## The garage's own things are the same things. They are not in two places.
func _garage_gear() -> void:
	if garage == null:
		return
	var used := 0
	for c: Car in _gear:
		used += _gear[c].size()
	for i in 4:
		var n := garage.find_child("jack_stand_%d" % (i + 1), true, false) as Node3D
		if n:
			n.visible = i >= used
	for pair: Array in [["floor_jack", _jack], ["engine_hoist", _hoist]]:
		var n := garage.find_child(pair[0], true, false) as Node3D
		if n:
			n.visible = pair[1] == null or not (pair[1] as Node3D).visible

# ---------- up and down ----------

## Tools a job needs, by their ids in tools.json.
const NEEDS := {"up": ["floor_jack", "jack_stands"], "down": ["floor_jack"], "out": ["engine_hoist", "engine_stand"], "in": ["engine_hoist"]}

## Why not, or "". what: "up", "down", "out", "in"
func refusal(what: String, c: Car) -> String:
	c.add_engine()
	_ties(c)
	if tools:
		for t: String in NEEDS.get(what, []) + (["floor_jack"] if what in ["out", "in"] and _from_behind(c) else []):
			if not tools.owns(t):
				return "That takes %s. You do not own %s." % [MechTools.lower(MechTools.tool_data(t).name) if t == "jack_stands" else "a%s %s" % ["n" if t.begins_with("e") else "", MechTools.lower(MechTools.tool_data(t).name)], "any" if t == "jack_stands" else "one"]
	var st := state_of(c)
	var is_out: bool = c.asm != null and c.asm.state.get("engine_out", false)
	match what:
		"up":
			return "Engine off first." if c.engine_on else ""
		"down":
			var gone := missing(c)
			return "The %s wheel is off. It goes back on first." % LiftState.NAMES[gone[0]] if gone else ""
		"out":
			if c.asm == null or c.engine_model == null:
				return "There is no engine to get at."
			if is_out:
				return "It is on the stand already."
			if st.how() != "":
				return "The hoist does not reach over a car on stands. Let it down first."
			for other: Car in _cars:
				if other != c and other.asm and other.asm.state.get("engine_out", false):
					return "The engine stand is taken."
			return c.asm.can_hoist().why
		"in":
			if not is_out:
				return "The engine is in the car."
			if st.how() != "":
				return "Let the car down first."
			return c.asm.can_hoist().why
	return ""

## The engine sits under the rear body and comes out backwards. The car's data says so.
static func _from_behind(c: Car) -> bool:
	return String(c.info.get("engine_out", "")) == "back"

## Panels of this car that are in the engine's way count like everything else that has to be off first.
static func _ties(c: Car) -> void:
	if c.asm:
		for id: String in c.info.get("engine_ties", []):
			if c.asm.parts.has(id):
				Assembly.tie(c.asm.data, id)

func up(c: Car, from_cam: Camera3D) -> bool:
	return await _work(c, from_cam, Doing.UP, "up")

func down(c: Car, from_cam: Camera3D) -> bool:
	return await _work(c, from_cam, Doing.DOWN, "down")

func _work(c: Car, from_cam: Camera3D, what: Doing, word: String) -> bool:
	if busy:
		return false
	var why := refusal(word, c)
	if why:
		say(why, "warn")
		return false
	car = c
	state = state_of(c)
	state.engine_on = c.engine_on
	state.bare = missing(c)
	if state.how() == "":
		c.set_meta("ground", c.global_transform)
		_square(c)
		c.at_work(true) # the blankets stay on the floor when the car goes up
		c.at_work(false)
	doing = what
	_view = {}
	_refused = ""
	corner = _todo()
	_make_jack()
	_take_over(from_cam)
	lamp.visible = true
	lamp.light_energy = 2.2
	set_process(true)
	set_process_input(true)
	while not _away and not _finished():
		await get_tree().process_frame
		if not is_instance_valid(car):
			_away = true
	var ok := _finished()
	if is_instance_valid(car):
		if ok:
			say("It sits on four stands. Push it, and nothing moves." if what == Doing.UP else "Back on its wheels.", "good")
			await wait(0.8)
		elif state.jack_up > 0.0: # nobody leaves a car hanging on a jack
			await _let_down()
			say(state.under().why, "warn")
		state.take_jack()
		_keep()
	set_process(false)
	set_process_input(false)
	_jack.visible = false
	_garage_gear()
	doing = Doing.NOTHING
	_hand_back()
	return ok

## Lets the jack sink until something else carries the car.
func _let_down() -> void:
	sound("jack_lower", _jack.global_position)
	if not state.release(0.0).ok: # a bare hub: it needs the stand
		state.stands[state.jack] = minf(LiftState.STAND, maxf(0.05, state.height(state.stand_at[state.jack]) - 0.005))
		_show_stands(car)
	while state.jack_up > 0.0:
		await get_tree().process_frame
		if not state.release(get_process_delta_time() * 0.35).ok:
			break
		pose(car, state)
		_place_jack()

func _make_jack() -> void:
	if _jack == null:
		_jack = _prop("floor_jack")
		add_child(_jack)
		_handle_node = _jack.find_child("hinge_jack_handle", true, false) as Node3D
		if _handle_node:
			_handle_home = _handle_node.basis
		_arm = Node3D.new()
		_jack.add_child(_arm)
		var a := MechShapes.new()
		for x: float in [-0.034, 0.034]:
			a.to(Vector3(x, -0.012, 0)).block(Vector3(0.012, 0.024, 1.0), 0.002, 0.003)
		_arm.add_child(MechShapes.instance(a.commit(MechShapes.material(Color("9c2f27"), 0.25, 0.45))))
		_cup = Node3D.new()
		_jack.add_child(_cup)
		var s := MechShapes.new()
		s.lathe([Vector2(0.020, -0.050), Vector2(0.022, -0.016), Vector2(0.046, -0.010), Vector2(0.052, 0.000), Vector2(0.052, 0.006), Vector2(0.044, 0.006), Vector2(0.040, -0.001), Vector2(0, -0.001)], 28)
		_cup.add_child(MechShapes.instance(s.commit(MechShapes.material(Color("2c2f32"), 0.7, 0.5))))
	_jack.visible = state.jack != ""
	_away_by = 1.0

func _done_at(id: String) -> bool:
	return (state.stands[id] > 0.0) == (doing == Doing.UP)

func _finished() -> bool:
	return state.jack_up <= 0.0 and LiftState.IDS.all(_done_at)

func _todo() -> String:
	if state.jack != "" and state.jack_up > 0.0:
		return state.jack
	for id: String in LiftState.IDS:
		if not _done_at(id):
			return id
	return state.jack if state.jack != "" else corner

func next() -> Dictionary:
	var id := corner
	var where: String = LiftState.NAMES[id]
	if _done_at(id) and state.jack == id and state.jack_up > 0.0:
		return {"hold": {"alt": true}, "prompt": {"action": "alt", "verb": "open", "name": "the valve and let it down", "hold": 1.0}}
	if _done_at(id):
		return {"hold": {}, "prompt": {}}
	if state.jack != id:
		return {"hold": {"use": true}, "prompt": {"action": "use", "verb": "push", "name": "the jack under the %s corner" % where}}
	var r := state.can_stand(id) if doing == Doing.UP else state.can_take(id)
	if r.ok:
		return {"hold": {"interact": true}, "prompt": {"action": "interact", "verb": "slide" if doing == Doing.UP else "pull", "name": "a stand under" if doing == Doing.UP else "the stand out"}}
	return {"hold": {"use": _handle < 1.0 and not (_was.get("use", false) == false and _handle > 0.05)}, "prompt": {"action": "use", "verb": "pump", "name": "the handle, again and again"}}

func _input(e: InputEvent) -> void:
	if _is_away(e):
		_away = true
		get_viewport().set_input_as_handled()
	elif e.is_action("use") or e.is_action("alt") or e.is_action("interact") or e.is_action("tool_next") or e.is_action("tool_prev"):
		if e.is_action_pressed("tool_next"):
			_choose(1)
		elif e.is_action_pressed("tool_prev"):
			_choose(-1)
		get_viewport().set_input_as_handled()

## Round the car, one corner on.
func _choose(way: int) -> void:
	if doing not in [Doing.UP, Doing.DOWN]:
		return
	if state.jack != "" and state.jack_up > 0.0:
		_no(state.can_place("fr" if state.jack == "fl" else "fl").why)
		return
	var ring := ["fl", "fr", "rr", "rl"]
	corner = ring[posmod(ring.find(corner) + way, 4)]
	_refused = ""

func _no(why: String) -> void:
	if why != _refused:
		_refused = why
		say(why, "warn")
		sound("ui_refuse")

func _process(dt: float) -> void:
	if car == null or not is_instance_valid(car):
		return
	dt = minf(dt, 0.1)
	if doing in [Doing.OUT, Doing.IN]:
		_hoisting(dt)
		return
	var step := next()
	_ghost.clear()
	if auto and _blend >= 1.0:
		for a: String in step.hold:
			_ghost[a] = step.hold[a]
	if not auto and (pressed("move_right") or pressed("move_left")):
		_choose(1 if pressed("move_right") else -1)
	_jacking(dt)
	_look(dt)
	_remember_keys()
	var items := []
	for id: String in LiftState.IDS:
		var it := {"text": (LiftState.NAMES[id] as String).left(1).to_upper() + (LiftState.NAMES[id] as String).substr(1), "done": _done_at(id) and not (state.jack == id and state.jack_up > 0.0), "now": id == corner}
		if id == corner and step.prompt:
			it.how = _words(step.prompt)
		items.append(it)
	_list(items, "On four stands" if doing == Doing.UP else "Down on its wheels")
	hud.emit("tags", [[]])

func _jacking(dt: float) -> void:
	if state.jack == corner:
		_away_by = move_toward(_away_by, 0.0, dt * 1.9)
	# The next corner calls by itself once this one is done.
	if _done_at(corner) and state.jack_up <= 0.0 and _handle <= 0.0:
		var n := _todo()
		if n != corner:
			corner = n
	if pressed("use") and state.jack != corner:
		var r := state.place(corner)
		if not r.ok:
			_no(r.why)
		else:
			_refused = ""
			_away_by = 1.0
			_handle = 0.0
			_jack.visible = true
			_garage_gear()
			sound("part_down_heavy", car.global_position, -8.0, 1.2)
	elif state.jack == corner and _away_by <= 0.0:
		if held_down("use") and _handle < 1.0:
			var was := _handle
			_handle = minf(1.0, _handle + dt * 3.6)
			if was == 0.0:
				sound("jack_pump", _jack.global_position)
			var r := state.pump(_handle - was)
			if not r.ok:
				_no(r.why)
			pose(car, state)
		elif not held_down("use"):
			_handle = move_toward(_handle, 0.0, dt * 5.0)
	if pressed("interact"):
		var r := state.set_stand(corner) if doing == Doing.UP else state.take_stand(corner)
		if r.ok:
			_refused = ""
			_show_stands(car)
			sound("part_down_medium" if doing == Doing.UP else "part_off", ground(car) * state.stand_at[corner])
			_keep()
		else:
			_no(r.why)
	if held_down("alt") and state.jack != "" and state.jack_up > 0.0:
		if pressed("alt"):
			sound("jack_lower", _jack.global_position)
		var r := state.release(dt * 0.22)
		if not r.ok:
			_no(r.why)
		pose(car, state)
		if state.jack_up <= 0.0:
			sound("part_seat", car.global_position, -4.0, 0.7)
			_keep()
	_place_jack()

func _place_jack() -> void:
	if state.jack == "":
		return
	var p: Vector3 = state.jack_at[state.jack]
	var side := signf(p.x)
	var g := ground(car)
	# It comes in from the side with the saddle first.
	var out := Vector3(side, 0, 0)
	var at := g * Vector3(p.x, 0, p.z) + g.basis * out * (0.250 + _away_by * 0.75)
	_jack.global_transform = Transform3D(g.basis * Basis(Vector3.UP, PI * 0.5 * side), at)
	var h := maxf(0.176, p.y + maxf(state.jack_up, 0.0) - 0.004) if _away_by <= 0.0 else 0.172
	if state.jack_up <= 0.0 and _away_by <= 0.0:
		h = 0.172
	_set_arm(h)

## The saddle at this height, the arm under it, the handle where your hands have it.
func _set_arm(h: float) -> void:
	_cup.position = Vector3(0, h, -0.250)
	var pivot := Vector3(0, 0.075, 0.10)
	var tip := _cup.position - Vector3(0, 0.040, 0)
	_arm.transform = Transform3D(Basis.looking_at(tip - pivot, Vector3.UP) * Basis.from_scale(Vector3(1, 1, pivot.distance_to(tip))), (pivot + tip) * 0.5)
	if _handle_node:
		_handle_node.basis = Basis(Vector3.RIGHT, deg_to_rad(-12.0 + 46.0 * smoothstep(0.0, 1.0, _handle))) * _handle_home

func _look(dt: float) -> void:
	var g := ground(car)
	var p: Vector3 = state.jack_at[corner]
	var side := signf(p.x)
	var end := signf((state.wheel[corner] as Vector3).z)
	var goal := {"eye": g * Vector3(p.x + side * 1.30, 0.82, p.z - end * 0.72), "at": g * Vector3(p.x - side * 0.05, 0.27, p.z + end * 0.22)}
	if _view.is_empty() or _blend == 0.0:
		_view = goal.duplicate()
	var k := 1.0 if _setting("reduced_motion", false) else 1.0 - exp(-3.6 * dt)
	# Round the car and not through it.
	var c := g.origin + Vector3.UP * 0.8
	var a: Vector3 = _view.eye - c
	var b: Vector3 = goal.eye - c
	var far := lerpf(Vector2(a.x, a.z).length(), Vector2(b.x, b.z).length(), k)
	var turn := lerp_angle(atan2(a.x, a.z), atan2(b.x, b.z), k)
	if absf(angle_difference(atan2(a.x, a.z), atan2(b.x, b.z))) > 0.5:
		far = maxf(far, 2.3)
	_view.eye = c + Vector3(sin(turn) * far, lerpf(a.y, b.y, k), cos(turn) * far)
	_view.at = (_view.at as Vector3).lerp(goal.at, k)
	_fly(Transform3D(Basis.looking_at(_view.at - _view.eye, Vector3.UP), _view.eye), 50.0, dt)

# ---------- the hoist ----------

func engine_out(c: Car, from_cam: Camera3D) -> bool:
	return await _hoist_work(c, from_cam, Doing.OUT, "out")

func engine_in(c: Car, from_cam: Camera3D) -> bool:
	return await _hoist_work(c, from_cam, Doing.IN, "in")

func _hoist_work(c: Car, from_cam: Camera3D, what: Doing, word: String) -> bool:
	if busy:
		return false
	var why := refusal(word, c)
	if why:
		say(why, "warn")
		return false
	car = c
	state = state_of(c)
	c.set_meta("ground", c.global_transform)
	c.set_open(c.engine_lid(), true)
	_hood_back(c, true)
	doing = what
	_refused = ""
	_hooked = false
	_bolted = what == Doing.IN
	_here = 0.0
	_leave = 0.0
	_face = Vector3.INF
	_run_in = -1.0
	_handle = 0.0
	_rise = 0.0 if what == Doing.OUT else 1.0
	_path = 0.0 if what == Doing.OUT else 1.0
	_swing = Vector2.ZERO
	_swing_v = Vector2.ZERO
	_last_hook = Vector3.INF
	_back = _from_behind(c)
	_jacked = false
	_under = 0.0
	_out = 0.0 if what == Doing.OUT else float(_back)
	_plate = _plate_of(c)
	_from_car = Transform3D(ground(c).basis, _rolled(1.0 if _back else 0.0).origin)
	_draw = _draw_of(c)
	_high = _high_of(c)
	_measure_sling(c)
	_make_hoist()
	_plan_way()
	if _back:
		_make_jack()
		_sump = _low_point(c)
	_take_over(from_cam)
	set_process(true)
	set_process_input(true)
	while not _away and not _hoisted():
		await get_tree().process_frame
		if not is_instance_valid(car):
			_away = true
	var ok := _hoisted()
	if is_instance_valid(car):
		if ok:
			c.asm.hoist(what == Doing.OUT)
			say("It is on the stand. Turn it over as you like." if what == Doing.OUT else "It is back between its mounts.", "good")
			await wait(2.6 if what == Doing.OUT else 0.8) # time to walk round to it
			_face = _engine_center() if what == Doing.OUT else c.global_position + Vector3.UP * 0.7
		if c.asm.state.get("engine_out", false):
			_on_stand(c, _angle(c))
		else:
			_off_stand(c)
	if is_instance_valid(car):
		_hood_back(c, false)
	for s in _sling:
		s.visible = false
	_hoist.visible = false
	if _jack:
		_jack.visible = false
	_garage_gear()
	set_process(false)
	set_process_input(false)
	doing = Doing.NOTHING
	_hand_back()
	return ok

## The engine on the jack, this share of the way out from under the body.
func _rolled(share: float) -> Transform3D:
	var at: Vector3 = car.spots.engine + Vector3(0, 0.012 * smoothstep(0.0, 0.1, share), OUT_BY * share * m_front())
	return ground(car) * Transform3D(car.engine_turn, at)

## Where a jack goes under this engine: the middle of the oil pan, or of whatever hangs lowest.
static func _low_point(c: Car) -> Vector3:
	var box := AABB()
	for id: String in c.engine.part_nodes:
		var n: Node3D = c.engine.part_nodes[id]
		if c.asm.is_on(id) and c.engine_model.is_ancestor_of(n):
			var b := c.engine_model.global_transform.affine_inverse() * n.global_transform * (c.engine._box[id] as AABB)
			if id == "oil_pan":
				return Vector3(b.get_center().x, b.position.y, b.get_center().z)
			box = b if box.size == Vector3.ZERO else box.merge(b)
	return Vector3(0, box.position.y, 0)

## The gearbox of a lengthwise engine reaches in under the bulkhead, so it cannot go straight up: this far forward first. Zero for one that lies across.
static func _draw_of(c: Car) -> float:
	var h: Hinge = c.hinges.get("hood")
	if h == null or c.engine_lid() != "hood" or c.spots.engine.z > 0.0:
		return 0.0
	var back := -INF
	for id: String in c.engine.part_nodes:
		var n: Node3D = c.engine.part_nodes[id]
		if c.asm.is_on(id) and c.engine_model.is_ancestor_of(n):
			back = maxf(back, (Transform3D(c.engine_turn, c.spots.engine) * c.engine_model.global_transform.affine_inverse() * n.global_transform * (c.engine._box[id] as AABB)).end.z)
	var by := back + 0.03 - (ground(c).affine_inverse() * h.node.global_position).z
	return minf(by, 0.6) if by > 0.05 else 0.0

## Up over the steering rack first, nose up so that the gearbox stays low, then forward, and level again at the top.
## A long gearbox has to wait until the pulleys are above the front panel. While the engine levels, the gearbox comes up right behind the edge of the cowl:
## for that it goes PAST a little further, once the pulleys are over the front panel. The numbers come from moving the real shapes of Hauler, Quarry, Sedan,
## Sprint and Magpie through their bodies: with them nothing touches but a bracket on the bulkhead.
func _drawn() -> float:
	if _draw <= 0.0:
		return 0.0
	var long := _long()
	var over := lerpf(0.60, 0.85, long)
	return _draw * smoothstep(lerpf(0.20, 0.47, long), over, _rise) + PAST * smoothstep(over, minf(over + 0.2, 1.0), _rise)

func _nose_up() -> float:
	if _draw <= 0.0:
		return 0.0
	var long := _long()
	return _steepest() * smoothstep(lerpf(0.05, 0.0, long), lerpf(0.35, 0.40, long), _rise) * (1.0 - smoothstep(lerpf(0.75, 0.80, long), 1.0, _rise))

## How far the nose goes up at most.
func _steepest() -> float:
	return deg_to_rad(lerpf(24.0, 32.0, _long())) if _draw > 0.0 else 0.0

func _long() -> float:
	return clampf((_draw - 0.20) / 0.24, 0.0, 1.0)

## The oil pan has to clear the edge the hood lies on.
static func _high_of(c: Car) -> float:
	var h: Hinge = c.hinges.get("hood")
	if h == null or c.engine_lid() != "hood" or c.spots.engine.z > 0.0:
		return RISE
	var edge: float = (h._home * c.engine._bounds(h.node)).position.y + c.here(h.node.get_parent()).y
	return clampf(edge + 0.07 - (c.spots.engine.y + _low_point(c).y), RISE, 1.0)

## Two lifting eyes at opposite corners of the head, or of the two heads. Between two heads stands the carburetor, and the chains have to pass it.
func _measure_sling(c: Car) -> void:
	var into := c.engine_model.global_transform.affine_inverse()
	var box := func(id: String) -> AABB: return into * c.engine.part_nodes[id].global_transform * (c.engine._box[id] as AABB)
	var top := 0.0
	for id: String in c.engine.part_nodes:
		if c.asm.is_on(id) and c.engine_model.is_ancestor_of(c.engine.part_nodes[id]):
			top = maxf(top, (box.call(id) as AABB).end.y)
	var heads := c.asm.both("cylinder_head").filter(func(id: String) -> bool: return c.engine.part_nodes.has(id))
	if heads.size() == 2:
		var l: AABB = box.call("cylinder_head_l")
		var r: AABB = box.call("cylinder_head_r")
		var y := l.end.y - 0.035
		_ears = [Vector3(l.end.x - 0.01, y, l.end.z - 0.045), Vector3(r.position.x + 0.01, y, r.position.z + 0.045)]
		_reach = maxf(0.6, top + 0.26)
	else:
		var h: AABB = box.call(heads[0]) if heads.size() == 1 else AABB(Vector3(-0.18, 0.18, -0.08), Vector3(0.36, 0.12, 0.16))
		_ears = [Vector3(h.position.x + 0.038, h.end.y - 0.03, -0.05), Vector3(h.end.x - 0.028, h.end.y - 0.03, 0.05)]
		_reach = maxf(0.6, top + 0.17)
	# With its nose up a long engine comes closer to the hook. At every tilt the chains stand at 45 degrees or steeper, and nothing under the hook touches it.
	var solid: Array[AABB] = []
	for id: String in c.engine.part_nodes:
		if c.asm.is_on(id) and c.engine_model.is_ancestor_of(c.engine.part_nodes[id]):
			solid.append((box.call(id) as AABB).grow(0.04))
	for i in 9:
		var lean := Basis(Vector3.RIGHT, _steepest() * i / 8.0) * c.engine_turn
		for ear: Vector3 in _ears:
			var e := lean * ear
			_reach = maxf(_reach, e.y + maxf(0.24, Vector2(e.x, e.z).length()))
		var up := lean.inverse() * Vector3.UP
		for b in solid:
			var hit: Variant = b.intersects_segment(up * 2.0, Vector3.ZERO)
			if hit != null:
				_reach = maxf(_reach, (hit as Vector3).length() + 0.10)
	_drop = clampf(MechHoist.PIN.y - 0.04 - (_from_car.origin.y - ground(c).origin.y + _reach), MechHoist.SHORTEST, 0.8)

## How high the crankshaft hangs now.
func _level() -> float:
	var up := _from_car.origin.y + _high * _rise
	return lerpf(up, _seat(0.0).origin.y, smoothstep(0.8, 1.0, _path)) if _path > 0.0 else up

## The boom where the load needs it.
func _boom() -> void:
	_hoist.raise(_level() + _reach - ground(car).origin.y, _drop)

## Far enough from the stand's plate for the gearbox. Worked out once for each car, from where everything sits when it is on.
static func _plate_of(c: Car) -> float:
	if not c.has_meta("plate"):
		var far := 0.0
		for id: String in c.engine.part_nodes:
			var up: Node3D = c.engine._up[id]
			if up == c.engine_model or c.engine_model.is_ancestor_of(up):
				var b := c.engine_model.global_transform.affine_inverse() * up.global_transform * (c.engine._home[id] as Transform3D) * (c.engine._box[id] as AABB)
				far = maxf(far, -b.position.x)
		c.set_meta("plate", maxf(PLATE, far + 0.02))
	return c.get_meta("plate")

## The chain comes down where the hood stands open, so for this it is folded right back against the windshield. A lid over a rear engine stands up straight.
func _hood_back(c: Car, back: bool) -> void:
	var lid := c.engine_lid()
	var h: Hinge = c.hinges.get(lid)
	if h == null:
		return
	if not c.has_meta("hood_limit"):
		c.set_meta("hood_limit", h.limit)
	var usual: float = c.get_meta("hood_limit")
	var wide := signf(usual) * (deg_to_rad(HOOD) if lid == "hood" else maxf(absf(usual), deg_to_rad(88.0)))
	var stay := c.find("hood_stay") if lid == "hood" else null
	if stay:
		stay.visible = not back
	h.create_tween().tween_method(func(v: float) -> void:
		if is_instance_valid(h):
			h.limit = v
			h._place(), h.limit, wide if back else usual, 0.9)

func _hoisted() -> bool:
	return _bolted and _path >= 1.0 and not _hooked if doing == Doing.OUT else _rise <= 0.0 and _path <= 0.0 and not _hooked and _here >= 2.0 and _out <= 0.0

func _make_hoist() -> void:
	if _hoist == null:
		_hoist = MechHoist.take(_prop("engine_hoist"))
		add_child(_hoist)
		for i in 2:
			var m := MeshInstance3D.new()
			m.mesh = _chain()
			m.top_level = true
			m.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
			add_child(m)
			_sling.append(m)
	_hoist.visible = true
	for s in _sling:
		s.visible = false
	_garage_gear()

## A meter of chain hanging down from its origin: links of 24 mm, every other one turned.
static func _chain() -> Mesh:
	var s := MechShapes.new()
	var n := 42
	for i in n:
		var y := -(i + 0.5) / n
		var ring := []
		for k in 9:
			var a := TAU * k / 8
			var p := Vector3(sin(a) * 0.0075, y + cos(a) * 0.0145, 0)
			ring.append(Vector3(p.z, p.y, p.x) if i % 2 else p)
		s.pipe(ring, 0.0024, 5)
	return s.commit(MechShapes.material(Color("8d9297"), 0.95, 0.35))

## The garage's own stand. A room that has none, or only a marker, gets ours.
func stand_pose() -> Transform3D:
	if _stand == null or not is_instance_valid(_stand):
		var spot := ground(car) * Transform3D(Basis(Vector3.UP, 0.5), Vector3(2.6, 0, -3.4))
		if garage:
			for n: Node in garage.find_children("engine_stand*", "Node3D", true, false):
				if n.find_child("mount_engine", true, false):
					_stand = n
				else:
					spot = (n as Node3D).global_transform
		if _stand == null:
			_stand = _prop("engine_stand")
			add_child(_stand)
			_stand.global_transform = spot.orthonormalized()
	return _stand.global_transform.orthonormalized()

## The engine on the stand: its gearbox end to the plate, its crankshaft along the stand's own axis. The load hangs over the long foot, at -Z.
func _seat(turn: float) -> Transform3D:
	var s := stand_pose()
	var b := Basis(Vector3(0, 0, -1), Vector3(0, 1, 0), Vector3(1, 0, 0))
	return s * Transform3D(Basis(Vector3(0, 0, 1), deg_to_rad(turn)), Vector3(0, 0.88, 0.12)) * Transform3D(b, Vector3(0, -AXIS, -_plate))

static func _angle(c: Car) -> float:
	return float(c.asm.state.get("lift", {}).get("turn", 0.0))

func _on_stand(c: Car, turn: float) -> void:
	car = c if car == null else car
	_plate = _plate_of(c)
	c.engine_model.top_level = true
	c.engine_model.global_transform = _seat(turn)
	if c.asm.state.has("lift"):
		c.asm.state.lift.turn = turn
	else:
		c.asm.state.lift = state_of(c).to_dict().merged({"turn": turn})
	c.engine.engine_root = c.engine_model
	c.engine.turner = turn_engine.bind(c)
	if _arms and not is_equal_approx(_arms.get_meta("plate"), _plate):
		_arms.queue_free()
		_arms = null
	if _arms == null: # four long steel tubes from the plate to the block, past the gearbox
		_arms = Node3D.new()
		_arms.set_meta("plate", _plate)
		add_child(_arms)
		var s := MechShapes.new()
		for x: float in [-1.0, 1.0]:
			for y: float in [-1.0, 1.0]:
				s.to(Vector3(0.112 * x, 0.120 * y, 0.05), Vector3(-90, 0, 0)).lathe([Vector2(0, 0), Vector2(0.013, 0), Vector2(0.013, _plate - 0.115), Vector2(0, _plate - 0.115)], 16)
		_arms.add_child(MechShapes.instance(s.commit(MechShapes.material(Color("6d7378"), 0.8, 0.42))))
	_arms.visible = true
	_arms.global_transform = stand_pose() * Transform3D(Basis(Vector3(0, 0, 1), deg_to_rad(turn)), Vector3(0, 0.88, 0.12))

func _off_stand(c: Car) -> void:
	c.engine_model.top_level = false
	c.engine_model.transform = Transform3D(c.engine_turn, c._engine_home)
	c.engine.turner = Callable()
	if _arms:
		_arms.visible = false

## Turns the engine on its stand. WorkMode calls it through view.turner while you hold left or right.
func turn_engine(degrees: float, c: Car) -> void:
	if c.asm.state.get("engine_out", false):
		_on_stand(c, fposmod(_angle(c) + degrees, 360.0))

## Straight back until the engine is clear of the bodywork.
func _clear_by() -> float:
	var at := absf((ground(car).affine_inverse() * _from_car.origin).z)
	return maxf(1.35, size_of(car).z / 2.0 + 0.60 - at)

## A car with the engine in the tail and the stand by its nose: the hoist goes around it, not through it.
func _plan_way() -> void:
	_round = null
	var into := ground(car).affine_inverse()
	var f := m_front()
	var half := Vector2(size_of(car).x, size_of(car).z) / 2.0
	var from := into * _from_car.origin
	var to := into * _seat(0.0).origin
	var back := Vector2(from.x, from.z + f * _clear_by())
	var end := Vector2(to.x, to.z)
	var body := Rect2(-half, half * 2.0).grow(0.25)
	if not _crosses(back, end, body):
		return
	_side = signf(end.x) if end.x != 0.0 else 1.0
	var pts: Array[Vector2] = [Vector2(from.x, from.z), back, Vector2(_side * (half.x + 0.60), f * (half.y + 0.60))]
	if _crosses(pts[-1], end, body):
		pts.append(Vector2(_side * (half.x + 0.60), -f * (half.y + 0.60)))
	pts.append(end)
	_round = Curve2D.new()
	for i in pts.size():
		var soft := Vector2.ZERO
		if i > 0 and i < pts.size() - 1:
			soft = (pts[i + 1] - pts[i - 1]).normalized() * minf(pts[i].distance_to(pts[i - 1]), pts[i].distance_to(pts[i + 1])) * 0.3
		_round.add_point(pts[i], -soft, soft)
	_last_corner = _round.get_closest_offset(pts[-2]) / _round.get_baked_length()

static func _crosses(a: Vector2, b: Vector2, r: Rect2) -> bool:
	for i in 41:
		if r.has_point(a.lerp(b, i / 40.0)):
			return true
	return false

## The hoist's place for a share of the way: back from the car, round, and up to the stand.
func _hoist_at(t: float) -> Transform3D:
	var from := Basis(Vector3.UP, PI if m_front() < 0.0 else 0.0) # it stands at the engine's end of the car
	var at_hook := Vector3(_hoist.hook.x, 0, _hoist.hook.z)
	var a := _from_car * Transform3D(from, -(from * at_hook))
	a.origin.y = ground(car).origin.y
	var seat := _seat(0.0)
	# At the stand it comes from the front, its legs on both sides of the stand's foot.
	var bb := stand_pose().basis * Basis(Vector3.UP, PI)
	var b := Transform3D(bb, Vector3(seat.origin.x, a.origin.y, seat.origin.z) - bb * at_hook)
	var back := a.origin + ground(car).basis.z * _clear_by() * m_front()
	var x := smoothstep(0.0, 1.0, t)
	var ahead := ground(car).basis.z * m_front() * _drawn() * (1.0 - x)
	if _round: # the hook keeps to the way, the hoist turns around it once it is past the car
		var at := _round.sample_baked(x * _round.get_baked_length(), true)
		var turn := Basis(a.basis.get_rotation_quaternion().slerp(b.basis.get_rotation_quaternion(), smoothstep(_last_corner, 1.0, x)))
		var hook := ground(car) * Vector3(at.x, 0, at.y)
		return Transform3D(turn, hook - turn * at_hook + ahead)
	var p := a.origin.bezier_interpolate(back, b.origin.lerp(back, 0.35), b.origin, x)
	return Transform3D(Basis(a.basis.get_rotation_quaternion().slerp(b.basis.get_rotation_quaternion(), smoothstep(0.35, 1.0, x))), p + ahead)

func m_front() -> float:
	return -1.0 if car.spots.engine.z <= 0.0 else 1.0

## The engine stands on the jack, not on the chain.
func _on_jack() -> bool:
	return _back and not _hooked and (doing == Doing.OUT and not _bolted and _out < 1.0 or doing == Doing.IN and _rise <= 0.0 and _path <= 0.0 and _out > 0.0)

func _hoist_next() -> Dictionary:
	if _on_jack():
		if not _jacked:
			return {"hold": {"interact": true}, "prompt": {"action": "interact", "verb": "roll", "name": "the jack under the engine"}}
		return {"hold": {"use": _under >= 1.0}, "prompt": {"action": "use", "verb": "pull" if doing == Doing.OUT else "push", "name": "it out from under the body" if doing == Doing.OUT else "it back in under the body", "hold": 1.0}}
	if not _hooked:
		if doing == Doing.OUT and _bolted or doing == Doing.IN and _rise <= 0.0 and _path <= 0.0:
			return {"hold": {}, "prompt": {}}
		return {"hold": {"interact": true}, "prompt": {"action": "interact", "verb": "hook", "name": "the chain on"}}
	if doing == Doing.OUT:
		if _rise < 1.0 and _path <= 0.0:
			return {"hold": {"use": _pump_now()}, "prompt": {"action": "use", "verb": "pump", "name": "until it clears the car" if m_front() > 0.0 else "until it clears the front panel"}}
		if _path < 1.0:
			return {"hold": {"use": true}, "prompt": {"action": "use", "verb": "push", "name": "the hoist over to the stand", "hold": 1.0}}
		return {"hold": {"interact": true}, "prompt": {"action": "interact", "verb": "bolt", "name": "it to the stand"}}
	if _path > 0.0:
		return {"hold": {"use": true}, "prompt": {"action": "use", "verb": "push", "name": "the hoist back to the car", "hold": 1.0}}
	return {"hold": {"alt": true}, "prompt": {"action": "alt", "verb": "open", "name": "the valve and let it down onto the jack" if _back else "the valve and let it down between the mounts", "hold": 1.0}}

func _pump_now() -> bool:
	return _handle < 1.0 and not (_was.get("use", false) == false and _handle > 0.05)

func _hoisting(dt: float) -> void:
	if not (_back and doing == Doing.OUT and _out < 1.0): # it waits until there is something to lift
		_here = minf(2.0, _here + dt * 1.6)
	if _hoist.visible != (_here > 0.0):
		_hoist.visible = _here > 0.0
		_garage_gear()
	var step := _hoist_next()
	_ghost.clear()
	if auto and _blend >= 1.0 and (_here >= 2.0 or _on_jack()):
		for a: String in step.hold:
			_ghost[a] = step.hold[a]
	_boom()
	var hook_at := _hoist_at(_path) * _hoist.hook
	var by_jack := _on_jack()
	if _back:
		_rolling(dt)
	if _here >= 2.0 and not by_jack:
		if pressed("interact"):
			if not _hooked:
				_hooked = true
				if doing == Doing.IN:
					_bolted = false
					_arms.visible = false
				sound("hoist_stop", hook_at)
			elif doing == Doing.OUT and _path >= 1.0:
				_bolted = true
				_hooked = false
				sound("bolt_seat", hook_at)
		elif _hooked:
			_move_hoist(dt, hook_at)
	# It hangs: when the hoist moves, it lags behind and swings.
	_boom()
	hook_at = _hoist_at(_path) * _hoist.hook
	if _last_hook != Vector3.INF and _hooked:
		var v := (hook_at - _last_hook) / maxf(dt, 0.001)
		_swing_v += (Vector2(-v.x, -v.z) * 0.10 - _swing * 9.0 - _swing_v * 1.5) * minf(dt, 0.05)
		_swing += _swing_v * minf(dt, 0.05)
	elif not _hooked:
		_swing = Vector2.ZERO
		_swing_v = Vector2.ZERO
	_last_hook = hook_at
	_hoist.global_transform = _hoist_at(_path)
	if _here < 2.0: # rolls up from behind you
		if _run_in < 0.0:
			_run_in = _free_behind(_hoist, 1.6)
		_hoist.global_position += _hoist.global_basis.z * _run_in * (1.0 - smoothstep(0.0, 2.0, _here))
	elif doing == Doing.OUT and _bolted:
		if _leave == 0.0:
			_run_in = _free_behind(_hoist, 1.5)
		_leave = minf(1.0, _leave + dt / 1.8)
		_hoist.global_position += _hoist.global_basis.z * _run_in * smoothstep(0.0, 1.0, _leave)
	_hang()
	_hoist_view(dt)
	_remember_keys()
	var names := ["Hook it up", "Lift it clear", "Over to the stand", "Bolt it on"] if doing == Doing.OUT else ["Hook it up", "Over to the car", "Down between the mounts"]
	var at := (0 if not _hooked else 1 if _rise < 1.0 and _path <= 0.0 else 2 if _path < 1.0 else 3) if doing == Doing.OUT else (0 if not _hooked else 1 if _path > 0.0 else 2)
	if doing == Doing.OUT and _bolted:
		at = 4
	elif doing == Doing.IN and not _hooked and _path <= 0.0 and _rise <= 0.0:
		at = names.size() # down, and off the hook
	if _back:
		if doing == Doing.OUT:
			names = ["Jack under it", "Out from under the body"] + names
			at = (0 if _under < 1.0 else 1) if _on_jack() else at + 2
		else:
			names = ["Hook it up", "Over to the car", "Down onto the jack", "In under the body"]
			at = 3 if _on_jack() else mini(at, 2) if _hooked or _path > 0.0 else 4
	var items := []
	for i in names.size():
		items.append({"text": names[i], "done": i < at, "now": i == at, "how": _words(step.prompt) if i == at and step.prompt else ""})
	_list(items, "Engine out" if doing == Doing.OUT else "Engine in")

## The jack comes from behind with the saddle first and carries the engine. When the chain has it, the jack is shoved under the car, out of the way of the hoist.
func _rolling(dt: float) -> void:
	if _on_jack():
		if not _jacked and (doing == Doing.IN or pressed("interact")):
			_jacked = true
			sound("part_down_heavy", _rolled(_out).origin, -8.0, 1.2)
		if _under >= 1.0 and held_down("use"):
			_out = clampf(_out + dt / 2.2 * (1.0 if doing == Doing.OUT else -1.0), 0.0, 1.0)
			if fmod(_out, 0.25) < dt / 2.2:
				sound("part_down", _jack.global_position, -20.0, 0.5)
			if _out <= 0.0:
				sound("part_seat", _rolled(0.0).origin, 0.0, 0.7)
	elif doing == Doing.IN and _path <= 0.0 and _rise < 0.95:
		_jacked = true
	var wanted := _jacked and (not _hooked and not _bolted or _hooked and _path <= 0.0 and _rise < (0.12 if doing == Doing.OUT else 0.95))
	_under = move_toward(_under, float(wanted), dt * 1.5)
	_jack.visible = _under > 0.0
	if not _jack.visible:
		return
	var f := m_front()
	var g := ground(car)
	var load := _rolled(_out) * _sump
	var away := (1.0 - smoothstep(0.0, 1.0, _under)) * (1.7 if doing == Doing.OUT and not _hooked and not _bolted else -1.8) * f
	var way := g.basis * Basis(Vector3.UP, 0.0 if f > 0.0 else PI)
	_jack.global_transform = Transform3D(way, Vector3(load.x, g.origin.y, load.z) + way * Vector3(0, 0, 0.250) + g.basis.z * away)
	_set_arm(lerpf(0.172, maxf(0.172, load.y - g.origin.y - 0.004), smoothstep(0.8, 1.0, _under)))

## How far a thing on wheels can stand back (its own +Z) before it is in a wall or a closed door.
func _free_behind(n: Node3D, want: float) -> float:
	var box := AABB()
	for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		var b := n.global_transform.affine_inverse() * m.global_transform * m.get_aabb()
		box = b if box.size == Vector3.ZERO else box.merge(b)
	var space := get_world_3d().direct_space_state
	var out := want
	for x: float in [box.position.x, 0.0, box.end.x]:
		for y: float in [0.3, 1.2]:
			var from := n.global_transform * Vector3(x, y, 0)
			var q := PhysicsRayQueryParameters3D.create(from, n.global_transform * Vector3(x, y, box.end.z + want + 0.05), 1)
			var hit := space.intersect_ray(q)
			if hit:
				out = minf(out, from.distance_to(hit.position) - box.end.z - 0.05)
	return maxf(out, 0.0)

## Back to the player, who now faces what was just worked on.
func done(to: Camera3D, facing := Vector3.INF) -> void:
	await super(to, _face if facing == Vector3.INF else facing)
	_face = Vector3.INF

func _engine_center() -> Vector3:
	return stand_pose() * Vector3(0, 0.92, 0.08 - _plate)

## Close to the engine on its stand, on the free side of it.
func _by_the_stand() -> Vector3:
	var s := stand_pose()
	var at := _engine_center()
	var home := ground(car).origin
	var space := get_world_3d().direct_space_state
	var best := s * Vector3(1.6, 1.5, -1.3)
	var score := -INF
	for a: float in [-60.0, -85.0, -110.0, -35.0, 60.0, 85.0, 110.0, 35.0]: # 0 looks along the crankshaft
		var eye := s * (Vector3(sin(deg_to_rad(a)), 0, -cos(deg_to_rad(a))) * 1.75 + Vector3(0, 1.42, -0.45))
		var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(at + (eye - at).normalized() * 0.5, eye + (eye - at).normalized() * 0.2, 1 | 1 << 4))
		var here := (0.0 if hit.is_empty() else -10.0) - eye.distance_to(home) * 0.3 - absf(absf(a) - 70.0) * 0.004
		if here > score:
			score = here
			best = eye
	return best

func _move_hoist(dt: float, at: Vector3) -> void:
	if doing == Doing.OUT and _rise < 1.0 and _path <= 0.0:
		if held_down("use") and _handle < 1.0:
			if _handle == 0.0:
				sound("jack_pump", at, -2.0, 0.85)
			var was := _handle
			_handle = minf(1.0, _handle + dt * 3.4)
			_rise = minf(1.0, _rise + (_handle - was) * 0.125)
			_swing_v += Vector2(sin(_rise * 40.0), cos(_rise * 33.0)) * 0.004
		elif not held_down("use"):
			_handle = move_toward(_handle, 0.0, dt * 5.0)
	elif held_down("alt") and _path <= 0.0:
		if pressed("alt"):
			sound("jack_lower", at)
		_rise = maxf(0.0, _rise - dt * (0.42 if _draw == 0.0 else 0.26))
		if _rise <= 0.0:
			sound("part_seat", at, 0.0, 0.7)
			if doing == Doing.IN:
				_hooked = false
	elif held_down("use") and (_rise >= 1.0 or _path > 0.0):
		var takes := 3.4 if _round == null else maxf(3.4, _round.get_baked_length() / 1.5)
		_path = clampf(_path + dt / takes * (1.0 if doing == Doing.OUT else -1.0), 0.0, 1.0)
		if fmod(_path, 0.2) < dt / takes:
			sound("part_down", _hoist.global_position, -20.0, 0.5)

## Hangs the engine under the hook, or leaves it where it is.
func _hang() -> void:
	for s in _sling:
		s.visible = _hooked
	if not _hooked:
		if doing == Doing.OUT and _bolted:
			_on_stand(car, 0.0)
		elif _back and (doing == Doing.OUT or _rise <= 0.0 and _path <= 0.0):
			car.engine_model.top_level = true
			car.engine_model.global_transform = _rolled(_out)
		return
	var hook := _hoist.global_transform * _hoist.hook
	var seat := _seat(0.0)
	var x := smoothstep(0.55, 1.0, _path)
	var turned := (_from_car.basis * car.engine_turn).get_rotation_quaternion().slerp(seat.basis.get_rotation_quaternion(), x)
	var lean := Basis(Vector3.RIGHT, _swing.y) * Basis(Vector3.BACK, -_swing.x)
	var arm := Vector3(0, _level() - hook.y, 0)
	car.engine_model.top_level = true
	car.engine_model.global_transform = Transform3D(lean * Basis(ground(car).basis.x.normalized(), _nose_up()) * Basis(turned), hook + lean * arm)
	var top := car.engine_model.global_transform
	for i in 2:
		var to: Vector3 = top * (_ears[i] as Vector3)
		var d := to - hook
		var y := -d.normalized()
		var side := y.cross(Vector3.BACK).normalized()
		_sling[i].global_transform = Transform3D(Basis(side, y, side.cross(y)) * Basis.from_scale(Vector3(1, d.length(), 1)), hook)

func _hoist_view(dt: float) -> void:
	var e := car.engine_model.global_position
	var g := ground(car)
	var f := m_front()
	var near := g * (Vector3(-1.85, 1.30, car.spots.engine.z + f * (1.35 + OUT_BY)) if _back else Vector3(-1.75, 1.75, car.spots.engine.z + f * 1.55))
	var s := stand_pose()
	var way := s.origin - s.basis.z * 0.4
	var from_stand := way + (way - g.origin).cross(Vector3.UP).normalized() * 0.4 + ((g * Vector3(-1.2, 0, f * 1.0)) - way).normalized() * 2.3 + Vector3.UP * 1.65
	var x := smoothstep(0.15, 0.9, _path)
	var goal := near.lerp(from_stand, x)
	if _round: # walk along on the outside, a step behind the hook
		var h := g.affine_inverse() * (_hoist_at(_path) * _hoist.hook)
		var beside := Vector3(_side * maxf(absf(h.x) + 1.5, 1.85), 1.45, h.z + f * 1.3)
		var hit := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(g * Vector3(h.x, 1.45, h.z), g * beside, 1))
		var eye := g * beside if hit.is_empty() else (hit.position as Vector3).lerp(g * Vector3(h.x, 1.45, h.z), 0.15)
		goal = eye.lerp(_by_the_stand(), smoothstep(_last_corner, 1.0, _path))
	if doing == Doing.OUT and _bolted: # the last look belongs to the engine, from the side where the light is
		goal = _by_the_stand()
		e = _engine_center() - Vector3.UP * 0.38
	if _view.is_empty() or not _view.has("hoist") or _blend == 0.0:
		_view = {"hoist": true, "eye": goal, "at": e}
	var k := 1.0 if _setting("reduced_motion", false) else 1.0 - exp(-3.0 * dt)
	_view.eye = (_view.eye as Vector3).lerp(goal, k)
	if _round and _hooked: # it swings round in front of you: step back
		var off: Vector3 = _view.eye - _hoist_at(_path) * _hoist.hook
		var flat := Vector2(off.x, off.z)
		var into := g.affine_inverse()
		var half := Vector2(size_of(car).x, size_of(car).z) / 2.0
		var body := Rect2(-half, half * 2.0).grow(0.25)
		flat = (flat if flat.length() > 0.01 else Vector2(g.basis.x.x, g.basis.x.z) * _side).limit_length(1000.0)
		flat = flat.normalized() * maxf(flat.length(), 1.7)
		for i in 121: # not into the car while stepping back, but round the engine
			var p := flat.rotated(deg_to_rad((i + 1) / 2 * 3.0) * (1.0 if i % 2 == 0 else -1.0))
			var there := _hoist_at(_path) * _hoist.hook + Vector3(p.x, off.y, p.y)
			var on := into * there
			if not body.has_point(Vector2(on.x, on.z)):
				_view.eye = there
				break
	_view.at = (_view.at as Vector3).lerp(e + Vector3.UP * 0.25, k)
	_fly(Transform3D(Basis.looking_at(_view.at - _view.eye, Vector3.UP), _view.eye), 56.0, dt)
