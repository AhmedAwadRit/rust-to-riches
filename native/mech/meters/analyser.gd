extends MeterJob
## The big analyser on its trolley: vacuum hose on the intake, pickup on the ignition lead, engine on, and three traces with a line for every spark.
## Hold it at idle, hold it at 3,000, wait until it is warm. The second page is what the engine has to say about its past.

const KEEP := 140 ## points on a trace
const EVERY := 0.05
const WARM := 7.0 ## seconds from cold to warm. A real engine takes ten minutes.
const HOLD := 1.6

var step := 0            ## 0 hose, 1 pickup, 2 start, 3 idle, 4 revs, 5 warm, 6 history, 7 nothing left
var spots := {}
var warm := 0.0
var rpm := 0.0
var _foot := 0.42 ## how far down the pedal is for 3,000, for when it works by itself
var gas := 0.0
var idle_for := 0.0
var high_for := 0.0
var page := "live"
var paged := 0.0
var traces := {"mixture": PackedFloat32Array(), "vacuum": PackedFloat32Array(), "temp": PackedFloat32Array()}
var sparks: Array[float] = []
var _over := ""
var _clock := 0.0
var _next := 0.0
var _cart: Node3D
var _screen: GaugeFace
var _hose: MechCable
var _lead: MechCable
var _tip: Node3D
var _clip: Node3D
var _hand := Vector3.ZERO
var _was_temp := 0.5
var _turning := false    ## the starter runs

func begin() -> void:
	await open_up()
	spots.hose = place("intake_manifold", -20, 58, 0.8)
	if not spots.hose.clear:
		spots.hose = place("carburetor", -20, 58, 0.8)
	spots.pickup = place("distributor", -40, 58, 0.8)
	_was_temp = car.temp
	_build()
	m.fov = 46.0
	m.sound("tool_pick")
	ready = true

func _build() -> void:
	_cart = add(Node3D.new()) as Node3D
	var f := m._front()
	# Beside the fender on the left of whoever leans over the engine, and turned to them. With the engine in the tail it is all half a turn round.
	_cart.global_transform = car.global_transform * Transform3D(Basis(Vector3.UP, 0.0 if f < 0.0 else PI)) * Transform3D(Basis(Vector3.UP, PI - 0.42), Vector3(Lifting.size_of(car).x * 0.5 + 0.16, 0, -Lifting.size_of(car).z * 0.5 - 0.10))
	var steel := MechShapes.new()
	steel.to(Vector3(0, 0.13, 0)).block(Vector3(0.56, 0.62, 0.40), 0.006, 0.012)
	shape(_cart, steel, mat("9b3a2e", 0.2, 0.42))
	var top := MechShapes.new()
	top.to(Vector3(0, 0.77, 0)).block(Vector3(0.60, 0.48, 0.42), 0.006, 0.016)
	shape(_cart, top, mat("3a4045", 0.3, 0.45))
	var dark := MechShapes.new()
	dark.to(Vector3(0, 0.748, 0)).block(Vector3(0.60, 0.024, 0.44), 0.003, 0.01)
	dark.to(Vector3(-0.0, 1.045, 0.208), Vector3(90, 0, 0)).prism(MechShapes.round_rect(0.57, 0.375, 0.02), 0.0, 0.014, 0.004)
	for x: float in [-0.24, 0.24]:
		for z: float in [-0.15, 0.15]:
			dark.to(Vector3(x, 0.06, z), Vector3(0, 0, 90)).lathe([Vector2(0, -0.016), Vector2(0.052, -0.016), Vector2(0.060, -0.010), Vector2(0.060, 0.010), Vector2(0.052, 0.016), Vector2(0, 0.016)], 28)
			dark.to(Vector3(x, 0.05, z)).block(Vector3(0.022, 0.09, 0.05), 0.002, 0.003)
	shape(_cart, dark, mat("17191b", 0.1, 0.5))
	var tube := add(GaugeFace.panel("tube", Vector2i(1280, 830), Vector2(0.526, 0.341), 1.15), _cart) as Node3D
	tube.position = Vector3(0, 1.045, 0.2232)
	_screen = GaugeFace.of(tube)
	var knobs := MechShapes.new()
	for i in 6:
		knobs.to(Vector3(-0.2 + i * 0.08, 0.815, 0.210), Vector3(90, 0, 0)).lathe([Vector2(0.014, 0), Vector2(0.013, 0.014), Vector2(0.011, 0.016), Vector2(0, 0.016)], 24)
	shape(_cart, knobs, mat("c9ced2", 1.0, 0.25))
	var drawer := MechShapes.new()
	for i in 3:
		drawer.to(Vector3(0, 0.20 + i * 0.18, 0.200), Vector3(90, 0, 0)).prism(MechShapes.round_rect(0.50, 0.16, 0.006), 0.0, 0.010, 0.003)
	shape(_cart, drawer, mat("a8412f", 0.2, 0.4))
	_hose = add(MechCable.make(Color("7a2a22"), 0.0042, 0.16, 0.55)) as MechCable
	_lead = add(MechCable.make(Color("15171a"), 0.0032, 0.18, 0.5)) as MechCable
	_tip = add(Node3D.new()) as Node3D
	var cone := MechShapes.new()
	cone.lathe([Vector2(0.0035, 0), Vector2(0.0050, 0.004), Vector2(0.0085, 0.022), Vector2(0.0085, 0.034), Vector2(0.0042, 0.038), Vector2(0, 0.038)], 20)
	shape(_tip, cone, mat("b88a3e", 1.0, 0.32))
	_clip = add(Node3D.new()) as Node3D
	var jaw := MechShapes.new()
	jaw.to(Vector3(0, 0.0, 0)).block(Vector3(0.020, 0.030, 0.014), 0.002, 0.003)
	jaw.to(Vector3(0, 0.030, 0)).block(Vector3(0.012, 0.030, 0.010), 0.002, 0.003)
	shape(_clip, jaw, mat("d9a01e", 0.0, 0.45))

func _list() -> Array:
	return [{"id": "hose", "at": spots.hose.at}, {"id": "pickup", "at": spots.pickup.at}]

func next() -> Dictionary:
	match step:
		0: return {"id": "hose", "at": spots.hose.at, "hold": {"use": "tap"}, "prompt": {"action": "use", "verb": "push", "name": "the vacuum hose onto the intake"}}
		1: return {"id": "pickup", "at": spots.pickup.at, "hold": {"use": "tap"}, "prompt": {"action": "use", "verb": "clip", "name": "the pickup round the ignition lead"}}
		2: return {"id": "start", "hold": {"interact": "tap"}, "prompt": {"action": "interact", "verb": "start", "name": "the engine"}}
		3: return {"id": "idle", "hold": {}, "prompt": {"action": "use", "how": "Hands off, let it idle"}}
		4: return {"id": "revs", "hold": {"use": clampf(_foot + (3000.0 - rpm) / 5000.0, 0.0, 1.0)}, "prompt": {"action": "use", "verb": "open", "name": "the throttle, 2,500 or more", "hold": 1.0}}
		5: return {"id": "warm", "hold": {}, "prompt": {"action": "use", "how": "Watch the bottom trace settle"}}
		6: return {"id": "page", "hold": {"interact": "tap"} if page == "live" else {}, "prompt": {"action": "interact", "verb": "turn", "name": "to the second page"} if page == "live" else {"action": "interact", "how": "Read it"}}
	return {}

func tick(dt: float) -> void:
	_clock += dt
	_over = m.reach(_list(), _over) if step < 2 else ""
	if step < 2:
		look(spots.hose if step == 0 else spots.pickup)
		if m.pressed("use") and _over == ["hose", "pickup"][step]:
			m.sound("hose_pull" if step == 0 else "clip", spots[_over].at)
			step += 1
	elif step == 2 and m.pressed("interact") and not _turning:
		m.sound("ignition_key")
		_fire()
	elif m.pressed("interact") and car.engine_on and step >= 5:
		page = "memory" if page == "live" else "live"
		m.sound("switch", _cart.global_position + Vector3.UP)
	_run(dt)
	_show(dt)

func _fire() -> void:
	_turning = true
	await m.wait(car.crank())
	_turning = false
	if is_instance_valid(car) and m.job == self and not m._away:
		car.start_engine()
		step = 3

func _run(dt: float) -> void:
	gas = lerpf(gas, m.squeeze("use") if step > 2 and page == "live" else 0.0, 1.0 - exp(-6.0 * dt))
	car.throttle = clampf(gas * 0.72, 0.0, 1.0)
	rpm = car.rpm if car.engine_on else 190.0 + sin(_clock * 11.0) * 28.0 if _turning else 0.0
	if not car.engine_on:
		_still(dt)
		return
	warm = minf(1.0, warm + dt / WARM)
	car.temp = lerpf(0.15, 0.94 if r.has("thermostat") else 0.5, warm)
	if step == 4: # one engine needs more throttle for it than another
		_foot = clampf(_foot + (3000.0 - rpm) / 3000.0 * dt * 0.6, 0.1, 1.0)
	idle_for = idle_for + dt if rpm < 1300.0 and gas < 0.05 else 0.0
	high_for = high_for + dt if rpm > 2300.0 else 0.0
	if step == 3 and idle_for > HOLD:
		step = 4
		_note("idle")
	elif step == 4 and high_for > HOLD:
		step = 5
		_note("3,000")
	elif step == 5 and warm >= 1.0:
		step = 6
		_note("warm")
	elif step == 6 and page == "memory":
		paged += dt
		if paged > 1.8:
			step = 7
			for row: Array in r.history():
				m.read_off.emit("scanner:" + row[3], "%s: %s" % [(row[0] as String).left(1) + (row[0] as String).substr(1).to_lower(), row[1]])
	_next -= dt
	if _next > 0.0:
		return
	_next += EVERY
	var now := r.engine(rpm, clampf(gas * (1.0 - clampf(rpm / 6500.0, 0.0, 0.8)), 0.0, 1.0), warm)
	var shake: float = now.wobble
	var miss := shake > 0.9 and fmod(_clock, 0.55) < 0.12 # one cylinder that does nothing drops the vacuum every time round
	_push("mixture", now.mixture + sin(_clock * 13.0) * 0.10 + (0.7 if miss and r.has("plugs") else 0.0))
	_push("vacuum", now.vacuum + sin(_clock * 23.0) * shake * 0.35 - (shake * 2.2 if miss else 0.0))
	_push("temp", now.temp + sin(_clock * 0.9) * 0.4)
	sparks = r.spark()
	for i in sparks.size():
		sparks[i] += sin(_clock * 17.0 + i * 2.1) * 0.35 + gas * 1.0

## It is connected, so it draws: plain air and no vacuum while the engine stands, a little of both while the starter turns it.
func _still(dt: float) -> void:
	_next -= dt
	if step < 2 or _next > 0.0:
		return
	_next += EVERY
	var beat := absf(sin(_clock * 12.0))
	_push("mixture", 18.7 - (beat * 1.1 if _turning else 0.0))
	_push("vacuum", 1.6 + beat * 2.2 if _turning else 0.15)
	_push("temp", r.engine(850.0, 0.0, warm).temp)
	sparks.assign(r.spark() if _turning else [])

func _note(at: String) -> void:
	var e := r.engine(850.0 if at != "3,000" else 3000.0, 0.0, 1.0)
	m.sound("ui_notify", Vector3.INF, -8.0)
	m.read_off.emit("scanner:" + at, "%d C warm" % roundi(e.temp) if at == "warm" else "At %s: %.1f to 1, %.0f inHg" % [at, e.mixture, e.vacuum])

func _push(id: String, v: float) -> void:
	var l: PackedFloat32Array = traces[id]
	l.append(v)
	if l.size() > KEEP:
		l.remove_at(0)
	traces[id] = l

func _show(dt: float) -> void:
	var ask: String = {0: "CONNECT VACUUM", 1: "CONNECT PICKUP", 2: "START ENGINE", 3: "IDLE %d" % ceili(maxf(0.0, HOLD - idle_for)), 4: "REV TO 3000", 5: "WARMING UP", 6: "PAGE 2 >", 7: "PAGE 1/2"}[step]
	_screen.show_data({"page": page, "rpm": roundi(rpm / 10.0) * 10, "traces": traces, "spark": sparks if car.engine_on or _turning else [], "rows": r.history(), "ask": "CRANKING" if _turning else ask})
	var list := _list()
	var free := m.hand_at(list, 0.05) if step < 2 else Vector3.ZERO
	var goal: Vector3 = spots[["hose", "pickup"][step]].at if step < 2 and _over == ["hose", "pickup"][step] and m.held_down("use") else free
	if step < 2:
		_hand = goal if _hand == Vector3.ZERO else _hand.lerp(goal, 1.0 - exp(-18.0 * dt))
	var tray := _cart.global_transform * Vector3(-0.16, 0.80, 0.24)
	for i in 2:
		var n: Node3D = [_tip, _clip][i]
		var at: Vector3 = spots[["hose", "pickup"][i]].at
		if step == i:
			hold_stick(n, _hand, 1.0, 0.5)
		elif step > i:
			n.global_transform = Transform3D(Basis.from_euler(Vector3(-0.3, 0.4, 0.35)), at)
		else:
			n.global_transform = Transform3D(Basis.from_euler(Vector3(0.4, 0, 0)), tray + Vector3(0.04 * i, 0, 0))
		var from := _cart.global_transform * Vector3(-0.22 + 0.06 * i, 0.80, 0.225)
		[_hose, _lead][i].between(n.global_transform * Vector3(0, 0.037 if i == 0 else 0.058, 0), from, n.global_basis.y * 0.5, _cart.global_basis.z)

func items() -> Array:
	var names := ["Vacuum hose on the intake", "Pickup on the ignition lead", "Start it", "Traces at idle", "Traces at 3,000", "Wait until it is warm", "Second page: its history"]
	var out := []
	for i in names.size():
		out.append({"text": names[i], "done": step > i, "now": step == i})
	return out

func tags() -> Array:
	return [{"world": spots[["hose", "pickup"][step]].at, "text": ["Intake", "Ignition lead"][step], "state": "now"}] if step < 2 and _over == "" else []

func done() -> bool:
	return step >= 7

## Connected, you step back so that you see the tube and the car beside it. The tube stands left of the middle: the list of steps hangs on the right.
func view() -> Transform3D:
	if step < 2:
		return Transform3D.IDENTITY
	var at := _cart.global_transform * Vector3(0, 1.03, 0.22)
	var e := at + _cart.global_basis.z * 0.70 + _cart.global_basis.x * 0.02 + Vector3.UP * 0.10
	return Transform3D(Basis.looking_at(at + _cart.global_basis.x * 0.05 - e, Vector3.UP), e)

func turns() -> bool:
	return step < 2

func sway() -> float:
	return 1.0 if step < 2 else 0.35

func end() -> void:
	car.throttle = 0.0
	car.temp = _was_temp
	m.fov = 44.0
	if car.engine_on:
		car.stop_engine()
	m.sound("tool_put")
