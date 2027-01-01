class_name SeatControls
extends Node3D
## What the driver works without looking: turn signals, wipers, and the windows of both front doors. One node on the car, made when somebody sits
## down in it. It stays there, so a window that was left open is open when you get in again.
## Without electricity signals and wipers are dead. A window with a crank does not care.
##
## The car's data may say more about its wipers. Without it both blades go the same way, as far as the glass lets them:
##   "wipers": {"wiper_l": {"heel": "left", "slide": 1.0, "angle": 80}, ...}
##   heel: the end that stays low. slide: 1 it comes up to the pivot, 0 it stays where it lies. angle: how far it goes, in degrees.

signal prompt(info: Dictionary)    ## for the words next to the crosshair. {} takes them away

const FLASHES := 85.0              ## a minute
const BULB := 0.027                ## seconds in which a bulb gets two thirds of the way. 95 percent of it in 80 ms
const BOTH := 0.4                  ## seconds between the two keys that still mean hazard lights
const SIGNAL_ENERGY := 5.0
const DASH_ENERGY := 2.2
const TURNED := 0.2                ## of the steering lock: that was a corner
const STRAIGHT := 0.07             ## and this is straight again
const PACE := [0.0, 45.0, 65.0]    ## sweeps a minute: out and back
const TILT := 8.0                  ## degrees a stalk moves
const CRANKS := 3.5                ## turns of the winder from top to bottom
const WIND_TIME := 3.7             ## seconds for that
const MOTOR_TIME := 3.2
const SIDES := {"l": "your window", "r": "the far window"}
const REACH := {"l": 1.3, "r": 1.7} ## meters from your eyes to the winder. For the far one you lean over
const TOWARD := 35.0               ## degrees next to the far window in which the key means that one
const AIM := 8.0                   ## degrees next to the winder that still count as looking at it

var car: Car
var driver: Driver
var signals := {"l": false, "r": false}
var wiping := 0                    ## 0 off, 1 slow, 2 fast
var phase := 0.0                   ## of the wipers, 0..1 in sweeps: the blades are at 0.5 - 0.5 * cos(TAU * phase)
var glasses: Array[Glass] = []    ## the windows somebody can reach from this seat. The first one is the driver's own
var window: float:                 ## the driver's: 0 shut, 1 down
	get: return glasses[0].at if glasses else 0.0
	set(v): if glasses: glasses[0].at = v
var wipers: Array[Wiper] = []
var pane: Pane:
	get: return glasses[0].pane if glasses else null
var _clock := 0.0                  ## of the relay
var _shines := false
var _glow := {"l": 0.0, "r": 0.0}
var _pressed := {"l": -9.0, "r": -9.0}
var _turned := false
var _way: float:
	get: return glasses[0].way
	set(v): glasses[0].way = v
var _winding: Glass                ## the one that moves now
var _by_key := false
var _loop := -1
var _aimed: Glass                  ## whose winder is in front of your eyes
var _told := {}
var _stalks := {}
var _winder: Node3D:
	get: return glasses[0].winder if glasses else null
var _todo: Array[Callable] = []
var _charts := {}                  ## glass → its map. Both wipers in front use the same one

static func on(c: Car) -> SeatControls:
	var s := c.get_node_or_null("SeatControls") as SeatControls
	if s == null:
		s = SeatControls.new()
		s.name = "SeatControls"
		s.car = c
		c.add_child(s)
	return s

## What the keys do in this seat, for the list on the screen.
static func keys(c: Car) -> Array:
	var out := [["inspect", "Stop the engine" if c.engine_on else "Start the engine"], ["flashlight", "Headlights"], ["signal_left", "Turn signal left"], ["signal_right", "Turn signal right"], ["wipers", "Wipers"]]
	if c.find("glass_door_l"):
		out.append(["window", "The window you face, hold"])
	return out + [["horn", "Horn"], ["interact", "Get out"]]

func _ready() -> void:
	for id: String in ["stalk_l", "stalk_r"]:
		var n := car.find(id)
		if n:
			_stalks[id] = {"node": n, "home": n.transform, "at": 0.0, "to": 0.0}
	for id: String in SIDES:
		if car.find("glass_door_" + id):
			glasses.append(Glass.new(id, car.find("winder_" + id)))
	# Their shapes take a few milliseconds each. One a frame, while the picture is still dark.
	for id: String in ["wiper_l", "wiper_r", "wiper_rear"]:
		if car.find(id):
			_todo.append(_make_wiper.bind(id))
	for g in glasses:
		_todo.append(_make_pane.bind(g))
	set_process_unhandled_input(driver != null)

## How far each window of a car is down, {"l": 0.6}. Nobody has touched one that is not in there.
static func down(c: Car) -> Dictionary:
	var s := c.get_node_or_null("SeatControls") as SeatControls
	var out := {}
	for g in s.glasses if s else []:
		if g.at > 0.0:
			out[g.id] = g.at
	return out

## The windows as they were left, after loading.
static func put(c: Car, was: Dictionary) -> void:
	if was.is_empty():
		return
	var s := on(c)
	s.make_all()
	for g in s.glasses:
		g.at = clampf(float(was.get(g.id, 0.0)), 0.0, 1.0)
	s.place_window()

func enter(d: Driver) -> void:
	driver = d
	set_process_unhandled_input(true)
	set_physics_process(true)

## The wipers finish and the windows stay. Everything else is off.
func leave() -> void:
	driver = null
	set_process_unhandled_input(false)
	signal_to("")
	wiping = 0
	_stop_winding()
	_aimed = null
	_say({})

func _make_wiper(id: String) -> void:
	var glass := car.find("glass_hatch" if id == "wiper_rear" else "glass_windshield") as MeshInstance3D
	var n := car.find(id) as MeshInstance3D
	if glass == null or glass.mesh == null or n == null or n.mesh == null:
		return
	if not _charts.has(glass):
		_charts[glass] = Chart.new(glass, n)
	var w := Wiper.build(n, _charts[glass], (car.info.get("wipers", {}) as Dictionary).get(id, {}))
	if w:
		wipers.append(w)

func _make_pane(g: Glass) -> void:
	g.pane = Pane.build(car.find("glass_door_" + g.id) as MeshInstance3D, car.find("hinge_door_" + g.id), [car.find("door_inner_" + g.id), car.find("door_card_" + g.id)], 1.0 if g.id == "l" else -1.0)

## Everything at once, for whoever cannot wait.
func make_all() -> void:
	while _todo:
		_todo.pop_front().call()

# ---------- electricity ----------

## There is no current: the wiring is dead, or the battery is not connected.
func dead() -> bool:
	if "deadElectrics" in car.signs():
		return true
	var mech: Variant = car.asm.state if car.asm else car.extra.get("mech") # with the hood shut nobody has built the engine yet
	var parts: Dictionary = mech.get("parts", {}) if mech is Dictionary else {}
	for id: String in ["battery", "battery_lead_neg", "battery_lead_pos"]:
		if parts.has(id) and not parts[id].on:
			return true
	return false

# ---------- keys ----------

func _unhandled_input(e: InputEvent) -> void:
	if e.is_action_pressed("signal_left"):
		press("l")
	elif e.is_action_pressed("signal_right"):
		press("r")
	elif e.is_action_pressed("wipers"):
		switch_wipers()
	elif e.is_action_pressed("window"):
		_by_key = true
		_start_winding(_faced())
	elif e.is_action_released("window"):
		_by_key = false
		_stop_winding()
	elif e.is_action_pressed("use") and _aimed and not e is InputEventJoypadMotion: # on a controller that is the accelerator
		_start_winding(_aimed)
	elif e.is_action_released("use") and not _by_key:
		_stop_winding()

## A turn signal key. Again: off. The other one within a moment: hazard lights.
func press(side: String) -> void:
	var now := Time.get_ticks_msec() / 1000.0 if not has_meta("now") else float(get_meta("now"))
	var other := "r" if side == "l" else "l"
	var both: bool = now - float(_pressed[other]) < BOTH and not (signals.l and signals.r)
	_pressed[side] = now
	if both:
		signal_to("both")
	elif signals[side] or (signals.l and signals.r):
		signal_to("")
	else:
		signal_to(side)

## "l", "r", "both" or "".
func signal_to(which: String) -> void:
	var l := which in ["l", "both"]
	var r := which in ["r", "both"]
	if l == signals.l and r == signals.r:
		return
	_sound("switch", _place("stalk_l"), -6.0)
	var were: bool = signals.l or signals.r
	signals = {"l": l, "r": r}
	_turned = false
	if not were:
		_clock = 0.0
	_tilt("stalk_l", 0.0 if l == r else 1.0 if r else -1.0)

func switch_wipers() -> void:
	wiping = (wiping + 1) % PACE.size()
	_sound("switch", _place("stalk_r"), -6.0)
	_tilt("stalk_r", float(wiping))

# ---------- every tick ----------

func _physics_process(dt: float) -> void:
	if _todo:
		_todo.pop_front().call()
	var live := not dead()
	_flash(dt, live)
	_wipe(dt, live)
	_look()
	_wind(dt)
	for id: String in _stalks:
		var s: Dictionary = _stalks[id]
		if s.at != s.to:
			s.at = move_toward(s.at, s.to, dt * 14.0)
			_place_stalk(id)
	if driver == null and _todo.is_empty() and _rests():
		set_physics_process(false)

## Nothing moves any more, and nobody is here to start it again.
func _rests() -> bool:
	return phase == 0.0 and _glow.l + _glow.r == 0.0 and not (car.hinges.has("top") and _open()) and _stalks.values().all(func(s: Dictionary) -> bool: return s.at == s.to)

func _flash(dt: float, live: bool) -> void:
	var any: bool = signals.l or signals.r
	_clock += dt
	var period := 60.0 / FLASHES
	var shines := any and live and fmod(_clock, period) < period * 0.5
	if shines != _shines:
		_shines = shines
		if live:
			_sound("signal_on" if shines else "signal_off", _place("light_warn_indicator"))
	var k := 1.0 - exp(-dt / BULB)
	var moved := false
	for side: String in ["l", "r"]:
		var to := 1.0 if shines and signals[side] else 0.0
		if _glow[side] != to:
			_glow[side] = lerpf(_glow[side], to, k)
			if absf(_glow[side] - to) < 0.004:
				_glow[side] = to
			moved = true
			car.lamp("indicator_" + side, SIGNAL_ENERGY * _glow[side])
	if moved:
		car.dash_lamp("indicator", DASH_ENERGY * maxf(_glow.l, _glow.r))
	# The cam on the steering column throws the lever back when the wheel comes home.
	if signals.l != signals.r:
		var turn := car._steer * (1.0 if signals.r else -1.0)
		if turn > TURNED:
			_turned = true
		elif _turned and turn < STRAIGHT:
			signal_to("")

func _wipe(dt: float, live: bool) -> void:
	if not live or (wiping == 0 and phase == 0.0) or wipers.is_empty():
		return
	var pace: float = PACE[maxi(wiping, 1)]
	var was := phase
	phase += dt * pace / 60.0
	if was == 0.0 or (was < 0.5 and phase >= 0.5) or (phase >= 1.0 and wiping > 0):
		_sound("wiper_sweep", car.to_global(wipers[0].middle()), 0.0, 1.0 if pace < 50.0 else 1.35)
	if phase >= 1.0:
		phase = phase - 1.0 if wiping > 0 else 0.0
	place_wipers(0.5 - 0.5 * cos(TAU * phase))

func place_wipers(k: float) -> void:
	for w in wipers:
		w.pose(k)

## In front of your eyes: is it a winder? A window without one says which key it wants, when it is not your own.
func _look() -> void:
	var seen: Glass = null
	var near := INF
	if driver and driver.active:
		var c := driver.camera
		for g in glasses:
			if g.winder and g.winder.is_visible_in_tree():
				var to := g.winder.global_transform * Vector3(0.03, 0.03, 0.0) - c.global_position
				var off := rad_to_deg((-c.global_basis.z).angle_to(to))
				if to.length() < REACH[g.id] and off < minf(near, AIM if g != _winding else AIM * 2.5):
					seen = g
					near = off
	if _aimed and seen != _aimed and not _by_key:
		_stop_winding()
	_aimed = seen
	var far := _faced()
	if seen == null and far and far != glasses[0] and far.winder == null and not dead():
		seen = far
	_say({"action": "window" if Settings.pad or seen.winder == null else "use", "verb": "Wind down" if seen.way > 0.0 else "Wind up", "name": SIDES[seen.id], "hold": 1.0, "blocked": "It went down with the roof" if _roof_down() else ""} if seen else {})

## The window the key means: the passenger's while you look at it, or your own.
func _faced() -> Glass:
	if _aimed:
		return _aimed
	if driver and driver.active:
		var c := driver.camera
		for g in glasses.slice(1):
			if g.pane and rad_to_deg((-c.global_basis.z).angle_to(g.pane.middle() - c.global_position)) < TOWARD:
				return g
	return glasses[0] if glasses else null

func _say(d: Dictionary) -> void:
	if d != _told:
		_told = d
		prompt.emit(d)

func _roof_down() -> bool:
	return car.hinges.has("top") and car.hinges.top.at > 0.0

func _start_winding(g: Glass = null) -> void:
	g = g if g or glasses.is_empty() else glasses[0]
	if _winding or g == null or g.pane == null or _roof_down():
		return
	if g.at >= 1.0:
		g.way = -1.0
	elif g.at <= 0.0:
		g.way = 1.0
	_winding = g
	_loop = _hum("window_wind" if g.winder else "window_motor", g)

## The next time it goes back, unless it is all the way up or down anyway.
func _stop_winding(arrived := false) -> void:
	if not _winding:
		return
	_winding.way = -_winding.way
	_winding = null
	if _loop >= 0:
		_sfx().call("stop", _loop, 0.12, arrived) # only then one hears the glass meet the rubber
		_loop = -1

func _wind(dt: float) -> void:
	if _winding:
		var g := _winding
		if g.winder == null and dead():
			_stop_winding()
			return
		g.at = clampf(g.at + g.way * dt / (WIND_TIME if g.winder else MOTOR_TIME), 0.0, 1.0)
		place_window()
		if g.at == (1.0 if g.way > 0.0 else 0.0):
			_stop_winding(true)
	elif car.hinges.has("top") and _open():
		place_window()

func _open() -> bool:
	return glasses.any(func(g: Glass) -> bool: return g.at > 0.0)

## The folding roof takes the door glasses down by itself, all of the way. What is down already has less left to go.
func place_window() -> void:
	for g in glasses:
		if g.pane:
			g.pane.pose(g.at * g.pane.drop - (g.pane.node_home.origin.y - g.pane.node.position.y))
			if g.winder:
				g.winder.transform = g.winder_home * Transform3D(Basis(Vector3.RIGHT, g.at * CRANKS * TAU), Vector3.ZERO)

# ---------- stalks ----------

func _tilt(id: String, to: float) -> void:
	if _stalks.has(id):
		_stalks[id].to = to

## About the steering column. The left one goes up for right, the right one goes down a notch at a time.
func _place_stalk(id: String) -> void:
	var s: Dictionary = _stalks[id]
	var wheel := car.find("part_steering_wheel")
	var axis: Vector3 = (car._to_model(wheel).basis * (driver.wheel_axis() if driver else Vector3.UP)).normalized() if wheel else Vector3.BACK
	if axis.z < 0.0:
		axis = -axis
	var home: Transform3D = s.home
	# Seen from the seat a turn about the axis toward you is counterclockwise: that lifts the right stalk and lowers the left one.
	(s.node as Node3D).transform = Transform3D(Basis(axis, deg_to_rad(-TILT) * float(s.at)) * home.basis, home.origin)

# ---------- sounds ----------

func _sfx() -> Node:
	return get_node_or_null("/root/Sfx") if is_inside_tree() else null

func _sound(id: String, at: Vector3, db := 0.0, pitch := 1.0) -> void:
	var s := _sfx()
	if s and SoundBank.table().has(id):
		s.call("play", id, at, db, pitch)

func _hum(id: String, g: Glass) -> int:
	var s := _sfx()
	if s == null or not SoundBank.table().has(id):
		return -1
	var n: Node3D = g.winder if g.winder else g.pane.node
	var h: int = s.call("loop", id, n.global_position)
	s.call("follow", h, n)
	if g.winder:
		s.call("tune", h, 0.0, CRANKS / WIND_TIME) # it was recorded at one turn a second
	return h

func _place(id: String) -> Vector3:
	var n := car.find(id)
	return n.global_position if n else car.to_global(car.spots.eye)


## One wiper. The blade is bent along the glass by bones, because no windshield is flat. As it was modeled its middle lies right above the
## pivot, so its low end first runs to the pivot while it rises, and from there it swings like any other. The arm between them gets longer.
class Wiper:
	const POSES := 41
	const BONES := 9
	const RISE := 30.0             ## degrees in which the low end gets to the pivot
	const HEEL := 0.045            ## how far from the pivot it stays then
	const RIM := 0.030             ## what the blade keeps clear of the glass's edge. The rubber seal covers half of that
	const FARTHEST := 100.0
	const LONG := 0.05             ## longer edges are cut in two, or they could not bend

	var node: MeshInstance3D
	var bones := Skeleton3D.new()
	var angle := 0.0               ## how far it goes, in degrees
	var stations := PackedVector3Array() ## the blade's middle line as it lies, in the parent's space
	var _was: Mesh
	var _bent: ArrayMesh
	var _skin: Skin
	var _table: Array[Array] = []  ## [pose][bone]
	var _middle := Vector3.ZERO

	static func build(n: MeshInstance3D, glass: Chart, plan: Dictionary) -> Wiper:
		var w := Wiper.new()
		w.node = n
		w._was = n.mesh
		return w if w._work_out(glass, plan) else null

	func middle() -> Vector3:
		return _middle

	## The middle line of the rubber in the car's space, for k as in pose(). It moves nothing. The rain reads from it what has just been wiped.
	func line(k: float) -> PackedVector3Array:
		var t := node.transform
		var p := node.get_parent()
		while p is Node3D and not p is Car:
			t = (p as Node3D).transform * t
			p = p.get_parent()
		# `node` never moves itself: only the bones inside it do.
		var f := clampf(k, 0.0, 1.0) * (POSES - 1)
		var i := mini(int(f), POSES - 2)
		var out := PackedVector3Array()
		for b in BONES:
			out.append(t * (_table[i][b] as Transform3D).origin.lerp((_table[i + 1][b] as Transform3D).origin, f - i))
		return out

	## 0 where it lies, 1 at the far end.
	func pose(k: float) -> void:
		if k <= 0.0:
			if node.mesh != _was:
				node.mesh = _was
				node.skin = null
				node.skeleton = NodePath()
			return
		if node.mesh != _bent:
			if bones.get_parent() == null:
				node.add_child(bones)
			node.mesh = _bent
			node.skin = _skin
			node.skeleton = node.get_path_to(bones)
		bend(k)

	func bend(k: float) -> void:
		var f := clampf(k, 0.0, 1.0) * (POSES - 1)
		var i := mini(int(f), POSES - 2)
		for b in BONES + 1:
			bones.set_bone_pose(b, (_table[i][b] as Transform3D).interpolate_with(_table[i + 1][b], f - i))

	func _work_out(c: Chart, plan: Dictionary) -> bool:
		# --- the parts of the mesh: cap on the pivot, arm, and all that belongs to the blade
		var home := node.transform
		var up := home.basis.orthonormalized()
		var pivot := c.of(home.origin)
		var srf: Array[Array] = []
		for s in _was.get_surface_count():
			srf.append(Cut.shorter(_was.surface_get_arrays(s), LONG))
		var kinds: Array[PackedInt32Array] = []
		var ends := Vector2(INF, -INF)
		for s in srf.size():
			var v: PackedVector3Array = srf[s][Mesh.ARRAY_VERTEX]
			var piece := Cut.pieces(v, srf[s][Mesh.ARRAY_INDEX])
			var near := {}
			var far := {}
			var span := {}                 # the blade is long, the arm is not, even where the blade lies right on the pivot
			for i in v.size():
				var r := Vector2(v[i].x, v[i].z).length()
				var x: Vector2 = span.get(piece[i], Vector2(INF, -INF))
				span[piece[i]] = Vector2(minf(x.x, v[i].x), maxf(x.y, v[i].x))
				near[piece[i]] = minf(near.get(piece[i], INF), r)
				far[piece[i]] = maxf(far.get(piece[i], 0.0), r)
			var kind := PackedInt32Array()
			for i in v.size():
				kind.append(0 if far[piece[i]] < 0.017 else 1 if near[piece[i]] < 0.02 and span[piece[i]].y - span[piece[i]].x < 0.15 else 2)
				if kind[i] == 2 and s == srf.size() - 1:
					ends = Vector2(minf(ends.x, v[i].x), maxf(ends.y, v[i].x))
			kinds.append(kind)
		if ends.x >= ends.y:
			return false
		# --- the blade as it lies: the middle line of its rubber
		var left_heel: bool = plan.get("heel", "left" if absf(ends.x) <= absf(ends.y) or not String(node.name).ends_with("rear") else "right") == "left"
		var from := ends.x + 0.002 if left_heel else ends.y - 0.002
		var to := ends.y - 0.002 if left_heel else ends.x + 0.002
		var line := PackedVector3Array()       # in the chart: right, up, above the glass
		var last := srf.size() - 1
		for i in BONES:
			var p: Variant = Cut.middle(srf[last][Mesh.ARRAY_VERTEX], srf[last][Mesh.ARRAY_INDEX], lerpf(from, to, float(i) / (BONES - 1)))
			if p == null:
				return false
			stations.append(home * (p as Vector3))
			line.append(c.of(stations[i]))
		var along := PackedFloat32Array([0.0]) # how far each station is from the heel, along the blade. The glass is so flat that the map may use the same
		for i in range(1, BONES):
			along.append(along[i - 1] + stations[i].distance_to(stations[i - 1]))
		var heel := Vector2(line[0].x, line[0].y)
		var tip := Vector2(line[BONES - 1].x, line[BONES - 1].y)
		var way := 1.0 if left_heel else -1.0
		var first := atan2(tip.y - heel.y, (tip.x - heel.x) * way)
		var off := PackedVector2Array()        # how it is curved where it lies, and how high it stands
		for i in BONES:
			var q := Vector2(line[i].x, line[i].y) - heel
			var d := Vector2(cos(first) * way, sin(first))
			off.append(Vector2(q.dot(Vector2(-d.y, d.x)), line[i].z - c.height(line[i].x, line[i].y)))
		# --- where it goes
		var slide: float = plan.get("slide", 1.0)
		var low := func(x: float) -> float:   # the line it lies on. It never gets below that
			var best := INF
			for i in BONES - 1:
				var a := line[i]
				var b := line[i + 1]
				if (x - a.x) * (x - b.x) <= 0.0:
					best = minf(best, lerpf(a.y, b.y, inverse_lerp(a.x, b.x, x)))
			return best
		var limit := deg_to_rad(float(plan.get("angle", FARTHEST)))
		# The way of the low end, worked out every few degrees. Where the tip would leave the glass on its side, it comes to the pivot later.
		var slides := PackedFloat32Array()
		var step := deg_to_rad(2.5)
		var spots := func(beta: float, k: float) -> PackedVector2Array: # the stations in the chart
			var d := Vector2(cos(beta) * way, sin(beta))
			var h := heel.lerp(Vector2(pivot.x, pivot.y) + d * HEEL, k)
			var bend := 1.0 - smoothstep(0.0, deg_to_rad(RISE), beta - first)
			var out := PackedVector2Array()
			var lift := 0.0
			for i in BONES:
				var q := h + d * along[i] + Vector2(-d.y, d.x) * off[i].x * bend
				var l: float = low.call(q.x)
				if l < INF:
					lift = maxf(lift, l + 0.004 * (1.0 - bend) - q.y)
				out.append(q)
			for i in BONES:
				out[i].y += lift
			return out
		while slides.size() * step <= limit:
			var beta := first + slides.size() * step
			var k := smoothstep(0.0, deg_to_rad(RISE), beta - first) * slide
			var q: PackedVector2Array = spots.call(beta, k)
			while k > 0.0 and c.beside(q, RIM):
				k = maxf(k - 0.04, 0.0)
				q = spots.call(beta, k)
			if not slides.is_empty() and (c.above(q, RIM) or (beta - first > deg_to_rad(35.0) and c.beside(q, RIM))):
				break
			slides.append(k)
		limit = minf(limit, (slides.size() - 1) * step)
		angle = rad_to_deg(limit)
		var shape := func(beta: float) -> Array:
			var f := clampf((beta - first) / step, 0.0, slides.size() - 1.001)
			var q: PackedVector2Array = spots.call(beta, lerpf(slides[int(f)], slides[mini(int(f) + 1, slides.size() - 1)], f - int(f)))
			return c.lay(q, off)
		# --- bones
		var at_rest: Array = shape.call(first)
		var top := Vector3.UP * 0.0135         # the arm holds the blade that high above its middle line
		var hold: Transform3D = at_rest[BONES / 2]
		var base := home.origin
		var arm_rest := _arm(base, up.y, hold * top)
		var back := home.affine_inverse()
		_skin = Skin.new()
		for b in BONES + 2:
			bones.add_bone("b%d" % b)
			var rest: Transform3D = at_rest[b] if b < BONES else arm_rest if b == BONES else Transform3D.IDENTITY
			_skin.add_bind(b, (back * rest).affine_inverse())
			bones.set_bone_rest(b, back * rest)
			bones.set_bone_pose(b, back * rest)
		for p in POSES:
			var beta := first + limit * p / (POSES - 1)
			var s: Array = shape.call(beta) if p > 0 else at_rest
			var row: Array[Transform3D] = []
			for b in BONES:
				row.append(back * (s[b] as Transform3D))
			var a := _arm(base, up.y, (s[BONES / 2] as Transform3D) * top)
			row.append(back * a * Transform3D(Basis.from_scale(Vector3(_reach(base, s, top) / maxf(_reach(base, at_rest, top), 0.001), 1, 1)), Vector3.ZERO))
			_table.append(row)
		bones.set_bone_pose(BONES + 1, back)
		_middle = (at_rest[BONES / 2] as Transform3D).origin
		# --- the mesh that follows them
		_bent = ArrayMesh.new()
		for s in srf.size():
			var v: PackedVector3Array = srf[s][Mesh.ARRAY_VERTEX]
			var which := PackedInt32Array()
			var how := PackedFloat32Array()
			for i in v.size():
				var a := BONES + 1
				var b := 0
				var k := 0.0
				if kinds[s][i] == 1:
					a = BONES
				elif kinds[s][i] == 2:
					var f := clampf((v[i].x - from) / (to - from), 0.0, 1.0) * (BONES - 1)
					a = mini(int(f), BONES - 2)
					b = a + 1
					k = f - a
				which.append_array([a, b, 0, 0])
				how.append_array([1.0 - k, k, 0.0, 0.0])
			srf[s][Mesh.ARRAY_BONES] = which
			srf[s][Mesh.ARRAY_WEIGHTS] = how
			Cut.add(_bent, srf[s], _was, s)
		return true

	static func _reach(base: Vector3, s: Array, top: Vector3) -> float:
		return base.distance_to((s[BONES / 2] as Transform3D) * top)

	## From the pivot to the blade: x along, y away from the glass.
	static func _arm(base: Vector3, up: Vector3, end: Vector3) -> Transform3D:
		var x := (end - base).normalized()
		var y := (up - x * up.dot(x)).normalized()
		return Transform3D(Basis(x, y, x.cross(y)), base)


## The outside of a pane of glass as a map: right, up, and how far it bulges out of its middle plane. In the space of the wiper's parent.
class Chart:
	const STEP := 0.025

	var frame := Transform3D.IDENTITY
	var _low := Vector2.ZERO
	var _nx := 0
	var _ny := 0
	var _h := PackedFloat32Array()
	var _on := PackedByteArray()
	var _left := PackedFloat32Array()  ## of every row
	var _right := PackedFloat32Array()
	var _top := PackedFloat32Array()   ## of every column
	var _tri: TriangleMesh
	var _to_glass := Transform3D.IDENTITY

	func _init(glass: MeshInstance3D, wiper: Node3D) -> void:
		var parent := wiper.get_parent()
		var t := glass.transform
		var p := glass.get_parent()
		while p != parent and p is Node3D:
			t = (p as Node3D).transform * t
			p = p.get_parent()
		_tri = glass.mesh.generate_triangle_mesh()
		var out := wiper.transform.basis.y
		var n := Vector3.ZERO
		var f := glass.mesh.get_faces()
		for i in range(0, f.size(), 3):
			var c := t.basis * (f[i + 2] - f[i]).cross(f[i + 1] - f[i])
			if c.normalized().dot(out) > 0.25:
				n += c
		n = n.normalized()
		var right := (Vector3.RIGHT - n * n.x).normalized()
		frame = Transform3D(Basis(right, n.cross(right), n), t * glass.mesh.get_aabb().get_center())
		if frame.basis.y.y < 0.0:
			frame.basis = Basis(right, -frame.basis.y, n) # cannot be: kept so that up is always up
		_to_glass = t.affine_inverse() * frame
		var box := AABB(_to_glass.affine_inverse() * f[0], Vector3.ZERO)
		for v in f:
			box = box.expand(_to_glass.affine_inverse() * v)
		_low = Vector2(box.position.x, box.position.y) - Vector2.ONE * STEP
		_nx = ceili(box.size.x / STEP) + 3
		_ny = ceili(box.size.y / STEP) + 3
		_h.resize(_nx * _ny)
		_on.resize(_nx * _ny)
		for j in _ny:
			for i in _nx:
				var y := _hit(_low.x + i * STEP, _low.y + j * STEP)
				_on[j * _nx + i] = 0 if is_nan(y) else 1
				_h[j * _nx + i] = 0.0 if is_nan(y) else y
		for j in _ny:
			var a := -1
			var b := -1
			for i in _nx:
				if _on[j * _nx + i]:
					a = i if a < 0 else a
					b = i
			var y := _low.y + j * STEP
			_left.append(_edge(Vector2(_low.x + a * STEP, y), Vector2(-STEP, 0)).x if a >= 0 else INF)
			_right.append(_edge(Vector2(_low.x + b * STEP, y), Vector2(STEP, 0)).x if a >= 0 else -INF)
		for i in _nx:
			var b := -1
			for j in _ny:
				if _on[j * _nx + i]:
					b = j
			_top.append(_edge(Vector2(_low.x + i * STEP, _low.y + b * STEP), Vector2(0, STEP)).y if b >= 0 else -INF)
		# Past the edge it goes on as it was going.
		for again in 5:
			var was := _on.duplicate()
			for j in _ny:
				for i in _nx:
					if was[j * _nx + i]:
						continue
					var sum := 0.0
					var many := 0
					for d: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
						var a := Vector2i(i, j) + d
						var b := a + d
						if b.x >= 0 and b.y >= 0 and b.x < _nx and b.y < _ny and was[a.y * _nx + a.x] and was[b.y * _nx + b.x]:
							sum += 2.0 * _h[a.y * _nx + a.x] - _h[b.y * _nx + b.x]
							many += 1
					if many:
						_h[j * _nx + i] = sum / many
						_on[j * _nx + i] = 1

	func _hit(x: float, y: float) -> float:
		var h := _tri.intersect_ray(_to_glass * Vector3(x, y, 0.4), _to_glass.basis * Vector3(0, 0, -1))
		return (_to_glass.affine_inverse() * (h.position as Vector3)).z if h else NAN

	## The last place that is still glass, from one that is, one step on.
	func _edge(from: Vector2, step: Vector2) -> Vector2:
		var a := 0.0
		var b := 1.0
		for again in 5:
			var m := (a + b) * 0.5
			if is_nan(_hit(from.x + step.x * m, from.y + step.y * m)):
				b = m
			else:
				a = m
		return from + step * a

	## Do the places come closer to the side edges than that, or to the upper one?
	func beside(q: PackedVector2Array, room: float) -> bool:
		for p in q:
			var j := clampi(roundi((p.y - _low.y) / STEP), 0, _ny - 1)
			if _left[j] < INF and (p.x < _left[j] + room or p.x > _right[j] - room):
				return true
		return false

	func above(q: PackedVector2Array, room: float) -> bool:
		for p in q:
			var i := clampi(roundi((p.x - _low.x) / STEP), 0, _nx - 1)
			if _top[i] > -INF and p.y > _top[i] - room:
				return true
		return false

	func of(p: Vector3) -> Vector3:
		return frame.affine_inverse() * p

	func height(x: float, y: float) -> float:
		var u := clampf((x - _low.x) / STEP, 0.0, _nx - 1.001)
		var v := clampf((y - _low.y) / STEP, 0.0, _ny - 1.001)
		var i := int(u)
		var j := int(v)
		var a := j * _nx + i
		return lerpf(lerpf(_h[a], _h[a + 1], u - i), lerpf(_h[a + _nx], _h[a + _nx + 1], u - i), v - j)

	func normal(x: float, y: float) -> Vector3:
		const E := 0.02
		return frame.basis * Vector3(height(x - E, y) - height(x + E, y), height(x, y - E) - height(x, y + E), 2.0 * E).normalized()

	## A blade laid on the glass along these places: the frame of every station (x along it, y away from the glass).
	func lay(q: PackedVector2Array, off: PackedVector2Array) -> Array:
		var p := PackedVector3Array()
		var n := PackedVector3Array()
		for i in q.size():
			n.append(normal(q[i].x, q[i].y))
			p.append(frame * Vector3(q[i].x, q[i].y, height(q[i].x, q[i].y)) + n[i] * off[i].y)
		var out: Array = []
		for i in p.size():
			var x := (p[mini(i + 1, p.size() - 1)] - p[maxi(i - 1, 0)]).normalized()
			var y := (n[i] - x * n[i].dot(x)).normalized()
			out.append(Transform3D(Basis(x, y, x.cross(y)), p[i]))
		return out


## A door glass. It goes down along its own slope. Inside the door it bends upright, because the door is no thicker than a hand.
## A window of a door: how far down it is, and where it goes next (1 down, -1 up).
class Glass:
	var id := ""
	var at := 0.0
	var way := 1.0
	var pane: Pane
	var winder: Node3D
	var winder_home := Transform3D.IDENTITY

	func _init(id_: String, winder_: Node3D) -> void:
		id = id_
		winder = winder_
		if winder:
			winder_home = winder.transform

class Pane:
	const ROWS := 12
	const COLS := 5
	const UNDER := 0.006           ## how far its highest point ends below where its lowest one was
	const FLOOR := 0.045           ## room left at the bottom of the door
	const LEAD := 0.035            ## it goes on straight that far, until it is past the slot
	const LEVEL := 0.02            ## below the slot its way is known every two centimeters
	const CLEAR := 0.010           ## what it keeps from the skin, and from the panel inside
	const THICK := 0.005
	const ENDS := 0.008            ## what its front and rear edge keep from the ends of the door

	var node: MeshInstance3D
	var node_home := Transform3D.IDENTITY
	var side := 1.0                ## 1 on the left. A door on the right, -1, is worked out as its mirror image, with its outside at minus x as well
	var drop := 0.0                ## meters from shut to down
	var inside := 0.0              ## where its lower edge ends up, in the door's own space
	var rough := 0.0               ## how far the smooth surface it follows is off the real one at most
	var bones := Skeleton3D.new()
	var _was: Mesh
	var _bent: ArrayMesh
	var _skin: Skin
	var _box := AABB()
	var _belt := PackedFloat32Array() ## its lower edge in each column
	var _fit := PackedFloat64Array()
	var _floor := 0.0
	var _room: Array[PackedFloat32Array] = [] ## [column][level below the slot]: where the glass runs
	var aside := 0.0               ## how far its rail takes it forward or back, where an end of the door stands in its way

	static func build(n: MeshInstance3D, door: Node3D, inner: Array, side_ := 1.0) -> Pane:
		if n == null or door == null or n.mesh == null or n.get_parent() != door:
			return null
		var p := Pane.new()
		p.node = n
		p.side = side_
		p.node_home = n.transform
		p._was = n.mesh
		return p if p._work_out(door, inner) else null

	func mirrored(v: Vector3) -> Vector3:
		return Vector3(v.x * side, v.y, v.z)

	## The middle of the window when it is shut, in the world.
	func middle() -> Vector3:
		return (node.get_parent() as Node3D).global_transform * mirrored(_box.get_center())

	func pose(down: float) -> void:
		if down <= 0.0001:
			if node.mesh != _was:
				node.mesh = _was
				node.skin = null
				node.skeleton = NodePath()
			return
		if node.mesh != _bent:
			if bones.get_parent() == null:
				node.add_child(bones)
			node.mesh = _bent
			node.skin = _skin
			node.skeleton = node.get_path_to(bones)
		var back := node_home.affine_inverse()
		for r in ROWS:
			for c in COLS:
				bones.set_bone_pose_position(r * COLS + c, back * mirrored(_way(grid(r, c), c, down)))

	func grid(r: int, c: int) -> Vector3:
		var y := _box.position.y + _box.size.y * r / (ROWS - 1)
		var z := _box.position.z + _box.size.z * c / (COLS - 1)
		return Vector3(_surface(y, z), y, z)

	## Where a point of the glass is after it went down that far.
	func _way(p: Vector3, c: int, down: float) -> Vector3:
		var y := p.y - down
		var z := p.z + aside * smoothstep(0.0, 0.06, down)
		var belt := _belt[c]
		if y >= belt:
			return Vector3(_surface(y, p.z), y, z)
		var f := (belt - y) / LEVEL
		var i := mini(int(f), _room[c].size() - 2)
		return Vector3(lerpf(_room[c][i], _room[c][i + 1], minf(f - i, 1.0)), maxf(y, _floor), z)

	func _surface(y: float, z: float) -> float:
		var t := _terms(y, z)
		var x := 0.0
		for i in t.size():
			x += _fit[i] * t[i]
		return x

	func _terms(y: float, z: float) -> PackedFloat64Array:
		var a := (y - _box.position.y) / _box.size.y - 0.5
		var b := (z - _box.position.z) / _box.size.z - 0.5
		return PackedFloat64Array([1.0, a, b, a * a, a * b, b * b, a * a * b, a * b * b])

	func _work_out(door: Node3D, inner: Array) -> bool:
		var srf: Array[Array] = []
		var pts := PackedVector3Array()
		var nrm := PackedVector3Array()
		for s in _was.get_surface_count():
			srf.append(Cut.shorter(_was.surface_get_arrays(s), 0.09))
			for v: Vector3 in srf[s][Mesh.ARRAY_VERTEX]:
				pts.append(mirrored(node_home * v))
			for v: Vector3 in srf[s][Mesh.ARRAY_NORMAL]:
				nrm.append(mirrored(node_home.basis * v))
		_box = AABB(pts[0], Vector3.ZERO)
		for v in pts:
			_box = _box.expand(v)
		if _box.size.y < 0.05 or _box.size.z < 0.05:
			return false
		# --- its surface as a formula: the side that looks out
		var many := 8
		var m: Array[PackedFloat64Array] = []
		for i in many:
			var row := PackedFloat64Array()
			row.resize(many + 1)
			m.append(row)
		var used := PackedInt32Array()
		for i in pts.size():
			if nrm[i].x > -0.7:
				continue
			used.append(i)
			var t := _terms(pts[i].y, pts[i].z)
			for a in many:
				for b in many:
					m[a][b] += t[a] * t[b]
				m[a][many] += t[a] * pts[i].x
		if used.size() < 12:
			return false
		_fit = Cut.solve(m)
		for i in used:
			rough = maxf(rough, absf(_surface(pts[i].y, pts[i].z) - pts[i].x))
		# --- how low its lower edge is, and how far down its upper one has to go
		var tall := 0.0
		for c in COLS:
			_belt.append(INF)
		var bins := 16
		var lows := PackedFloat32Array()
		var highs := PackedFloat32Array()
		lows.resize(bins)
		lows.fill(INF)
		highs.resize(bins)
		highs.fill(-INF)
		for v in pts:
			var b := clampi(int((v.z - _box.position.z) / _box.size.z * bins), 0, bins - 1)
			lows[b] = minf(lows[b], v.y)
			highs[b] = maxf(highs[b], v.y)
		for b in range(1, bins):               # a bin without a corner takes its neighbor's
			if lows[b] == INF:
				lows[b] = lows[b - 1]
		for b in bins:
			if highs[b] > -INF and lows[b] < INF:
				tall = maxf(tall, highs[b] - minf(lows[b], lows[clampi(bins / 2, 0, bins - 1)]))
			for c in COLS:
				if absi(roundi((bins - 1.0) * c / (COLS - 1)) - b) <= 2:
					_belt[c] = minf(_belt[c], lows[b])
		drop = tall + UNDER
		# --- the room inside the door
		var flip := Transform3D(Basis.from_scale(Vector3(side, 1.0, 1.0)), Vector3.ZERO)
		var skin := _faces(door as MeshInstance3D, flip)
		var cards := inner.map(func(m: MeshInstance3D) -> TriangleMesh: return _faces(m, flip * m.transform) if m else null).filter(func(t: TriangleMesh) -> bool: return t != null)
		var bottom := INF
		for c in COLS:
			var at := _box.position.z + _box.size.z * c / (COLS - 1)
			var slope := (_surface(_belt[c] + 0.01, at) - _surface(_belt[c] - 0.01, at)) / 0.02
			var way := PackedFloat32Array([_surface(_belt[c], at)])
			var low := PackedFloat32Array([-INF])
			var high := PackedFloat32Array([INF])
			for i in range(1, ceili(drop / LEVEL) + 2):
				var y := _belt[c] - i * LEVEL
				var a := -INF
				var b := INF
				for along: float in [-0.5, -0.25, 0.0, 0.25, 0.5]:
					for up: float in ([0.0] if i > 4 else [-0.5, 0.0, 0.5]):   # right under the slot everything is round
						var from := Vector3(-0.4, y + up * LEVEL, clampf(at + along * _box.size.z / (COLS - 1), _box.position.z + 0.02, _box.end.z - 0.02))
						var h := skin.intersect_ray(from, Vector3.RIGHT) if skin else {}
						if h:
							a = maxf(a, h.position.x)
							bottom = minf(bottom, y)
						for t: TriangleMesh in cards:
							h = t.intersect_ray(from, Vector3.RIGHT)
							if h:
								b = minf(b, h.position.x)
				low.append(a + CLEAR)
				high.append(b - CLEAR - THICK)
				if low[i] > high[i]:           # tight there: through the middle
					low[i] = (low[i] + high[i]) * 0.5
					high[i] = low[i]
				var straight := way[0] - slope * i * LEVEL
				var middle := (low[i] + high[i]) * 0.5 if low[i] > -INF and high[i] < INF else straight if low[i] == -INF else low[i] + 0.02
				way.append(clampf(lerpf(straight, middle, smoothstep(LEAD, LEAD + 0.10, i * LEVEL)), low[i], high[i]))
			for again in 2:                    # no kinks
				var was := way.duplicate()
				for i in range(2, way.size() - 1):
					way[i] = clampf((was[i - 1] + was[i] * 2.0 + was[i + 1]) * 0.25, low[i], high[i])
			_room.append(way)
		var ends := [INF, INF]                 # what is left before the front edge and behind the rear one
		for i in range(2, _room[0].size() * 2 - 3):          # every half level, at both of its faces
			for e: int in [0, 1]:
				var c := (COLS - 1) * e
				for thick: float in [0.0, THICK]:
					var x := (_room[c][i / 2] + _room[c][(i + 1) / 2]) * 0.5 + thick
					var from := Vector3(x, _belt[c] - i * LEVEL * 0.5, _box.get_center().z)
					for t: TriangleMesh in cards + ([skin] if skin else []):
						var h := t.intersect_ray(from, Vector3.BACK if e else Vector3.FORWARD)
						if h:
							var left: float = h.position.z - _box.end.z if e else _box.position.z - h.position.z
							if left > -0.04:       # farther in it is not the end of the door
								ends[e] = minf(ends[e], left)
		var push := [maxf(ENDS - ends[0], 0.0), maxf(ENDS - ends[1], 0.0)]
		aside = push[0] - push[1] if push[0] == 0.0 or push[1] == 0.0 else (ends[1] - ends[0]) * 0.5
		inside = _room[COLS / 2][-1]
		_floor = (bottom if bottom < INF else _box.position.y - 0.5) + FLOOR
		# --- bones and the mesh that follows them
		_skin = Skin.new()
		var back := node_home.affine_inverse()
		for r in ROWS:
			for c in COLS:
				var b := bones.add_bone("b%d_%d" % [r, c])
				var home := Transform3D(Basis.IDENTITY, back * mirrored(grid(r, c)))
				_skin.add_bind(b, home.affine_inverse())
				bones.set_bone_rest(b, home)
				bones.set_bone_pose(b, home)
		_bent = ArrayMesh.new()
		for s in srf.size():
			var v: PackedVector3Array = srf[s][Mesh.ARRAY_VERTEX]
			var which := PackedInt32Array()
			var how := PackedFloat32Array()
			for x in v:
				var p := mirrored(node_home * x)
				var a := clampf((p.y - _box.position.y) / _box.size.y, 0.0, 1.0) * (ROWS - 1)
				var b := clampf((p.z - _box.position.z) / _box.size.z, 0.0, 1.0) * (COLS - 1)
				var i := mini(int(a), ROWS - 2)
				var j := mini(int(b), COLS - 2)
				a -= i
				b -= j
				which.append_array([i * COLS + j, i * COLS + j + 1, (i + 1) * COLS + j, (i + 1) * COLS + j + 1])
				how.append_array([(1 - a) * (1 - b), (1 - a) * b, a * (1 - b), a * b])
			srf[s][Mesh.ARRAY_BONES] = which
			srf[s][Mesh.ARRAY_WEIGHTS] = how
			Cut.add(_bent, srf[s], _was, s)
		return true

	static func _faces(m: MeshInstance3D, t: Transform3D) -> TriangleMesh:
		if m == null or m.mesh == null:
			return null
		if t == Transform3D.IDENTITY:
			return m.mesh.generate_triangle_mesh()
		var f := m.mesh.get_faces()
		for i in f.size():
			f[i] = t * f[i]
		var out := TriangleMesh.new()
		out.create_from_faces(f)
		return out


## Small work on meshes.
class Cut:
	## The same surface, with every edge that is longer than that cut in two, and again.
	static func shorter(arrays: Array, longest: float) -> Array:
		var out := arrays.duplicate()
		for again in 4:
			var v: PackedVector3Array = out[Mesh.ARRAY_VERTEX]
			var ix: PackedInt32Array = out[Mesh.ARRAY_INDEX]
			var mid := {}
			var from: Array[Vector2i] = []
			var tri := PackedInt32Array()
			for i in range(0, ix.size(), 3):
				var m: Array[int] = [-1, -1, -1]
				for e in 3:
					var a := ix[i + e]
					var b := ix[i + (e + 1) % 3]
					if v[a].distance_squared_to(v[b]) > longest * longest:
						var key := Vector2i(mini(a, b), maxi(a, b))
						if not mid.has(key):
							mid[key] = v.size() + from.size()
							from.append(key)
						m[e] = mid[key]
				var c := [ix[i], ix[i + 1], ix[i + 2]]
				var cuts := m.filter(func(x: int) -> bool: return x >= 0).size()
				if cuts == 0:
					tri.append_array(c)
				elif cuts == 3:
					tri.append_array([c[0], m[0], m[2], m[0], c[1], m[1], m[2], m[1], c[2], m[0], m[1], m[2]])
				else:
					var s := m.find_custom(func(x: int) -> bool: return x >= 0) if cuts == 1 else (m.find(-1) + 1) % 3
					var a: int = c[s]
					var b: int = c[(s + 1) % 3]
					var d: int = c[(s + 2) % 3]
					var ab := m[s]
					if cuts == 1:
						tri.append_array([a, ab, d, ab, b, d])
					else:
						var bd := m[(s + 1) % 3]
						tri.append_array([ab, b, bd, a, ab, bd, a, bd, d])
			if from.is_empty():
				break
			var count := v.size()              # before they get more: v is one of them
			for k in out.size():
				if k != Mesh.ARRAY_INDEX and out[k] != null:
					out[k] = _more(out[k], count, from, k == Mesh.ARRAY_NORMAL)
			out[Mesh.ARRAY_INDEX] = tri
		return out

	static func _more(list: Variant, count: int, from: Array[Vector2i], unit: bool) -> Variant:
		var n: int = list.size() / count
		for p in from:
			for j in n:
				var a: Variant = list[p.x * n + j]
				var b: Variant = list[p.y * n + j]
				var c: Variant = a if a is int else (a + b) * 0.5
				list.append((c as Vector3).normalized() if unit else c)
		return list

	## Which piece every corner belongs to. Corners at the same place are one.
	static func pieces(v: PackedVector3Array, ix: PackedInt32Array) -> PackedInt32Array:
		var up := PackedInt32Array()
		var same := {}
		for i in v.size():
			var key := Vector3i((v[i] * 20000.0).round())
			up.append(same.get_or_add(key, i))
		var root := func(i: int) -> int:
			while up[i] != i:
				up[i] = up[up[i]]
				i = up[i]
			return i
		for i in range(0, ix.size(), 3):
			var a: int = root.call(ix[i])
			for j in [1, 2]:
				var b: int = root.call(ix[i + j])
				if a != b:
					up[b] = a
		for i in v.size():
			up[i] = root.call(i)
		return up

	## Where a long thin piece is cut by the plane x: the middle of the cut, or null.
	static func middle(v: PackedVector3Array, ix: PackedInt32Array, x: float) -> Variant:
		var box := AABB()
		var any := false
		for i in range(0, ix.size(), 3):
			for e in 3:
				var a := v[ix[i + e]]
				var b := v[ix[i + (e + 1) % 3]]
				if (a.x - x) * (b.x - x) <= 0.0 and a.x != b.x:
					var p := a.lerp(b, inverse_lerp(a.x, b.x, x))
					box = box.expand(p) if any else AABB(p, Vector3.ZERO)
					any = true
		return box.get_center() if any else null

	static func add(to: ArrayMesh, arrays: Array, was: Mesh, s: int) -> void:
		var flags := 0
		if was is ArrayMesh:
			for i in 4:
				flags |= (was as ArrayMesh).surface_get_format(s) & (Mesh.ARRAY_FORMAT_CUSTOM_MASK << (Mesh.ARRAY_FORMAT_CUSTOM_BASE + Mesh.ARRAY_FORMAT_CUSTOM_BITS * i))
		to.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, [], {}, flags)
		to.surface_set_material(s, was.surface_get_material(s))

	## Equations as rows [a, b, ..., result].
	static func solve(m: Array[PackedFloat64Array]) -> PackedFloat64Array:
		var n := m.size()
		for i in n:
			m[i][i] += 1e-9
			var best := i
			for j in range(i + 1, n):
				if absf(m[j][i]) > absf(m[best][i]):
					best = j
			var t := m[i]
			m[i] = m[best]
			m[best] = t
			for j in n:
				if j != i:
					var f := m[j][i] / m[i][i]
					for k in range(i, n + 1):
						m[j][k] -= f * m[i][k]
		var out := PackedFloat64Array()
		for i in n:
			out.append(m[i][n] / m[i][i])
		return out
