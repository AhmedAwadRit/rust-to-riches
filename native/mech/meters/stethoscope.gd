extends MeterJob
## The engine runs and you go over it with the tip. What is under the tip gets loud and the rest goes away; the needle on the box shows the same for
## those who play without sound. Where it is loudest you leave a chalk mark. A healthy engine gets no mark: then you have been everywhere for nothing,
## which is worth knowing too. The rear hub is last, because its wheel has to be spun by hand.

const LISTEN := 0.55 ## seconds on a place before you have heard it
const LOUD := 0.6

const ORDER := ["top", "carb", "manifold", "shield", "belt", "pump", "alternator", "bottom"]
const PART := {"top": ["valve_cover", 0, 60], "carb": ["carburetor", -40, 56], "manifold": ["exhaust_manifold", 0, 56], "shield": ["heat_shield", 0, 60], "belt": ["fan_belt", 50, 60], "pump": ["water_pump", 50, 60],
	"alternator": ["alternator", 50, 60], "bottom": ["oil_pan", 60, 50]}

var spots := {}
var heard := {}       ## place: seconds
var marks := {}       ## place: chalk node
var on := ""
var level := 0.0
var at_hub := false
var hub := {}
var spin := 0.0       ## how fast the wheel turns, turns a second
var _clock := 0.0
var _tip := Vector3.ZERO
var _rod: Node3D
var _box: Node3D
var _needle: Node3D
var _tube: MechCable
var _hub_loop := -1
var _wheel: Array = []

func begin() -> void:
	await open_up()
	for id: String in ORDER:
		var p: Array = PART[id]
		var s := place(p[0], p[1], p[2], 0.78)
		if id == "bottom" and not s.clear: # as low on the block as you can get
			s = place("block", p[1], p[2], 0.78, -0.10)
		if s.clear or s.there:
			spots[id] = s
			spots[id].name = Readings.PLACES[id][0]
	var h: Vector3 = car.spots.wheel_rl
	hub = {"at": car.to_global(h + Vector3(-0.09, 0, 0)), "name": Readings.PLACES.hub[0]}
	for pair: Array in car._turning.get("rl", []):
		_wheel.append([pair[0], (pair[0] as Node3D).transform])
	_build()
	look(spots.values()[0])
	if not car.engine_on:
		m.sound("ignition_key")
		await m.wait(car.crank())
		car.start_engine()
	ready = true

func _build() -> void:
	_rod = add(Node3D.new()) as Node3D
	var steel := MechShapes.new()
	steel.lathe([Vector2(0, 0), Vector2(0.0022, 0.0012), Vector2(0.0024, 0.004), Vector2(0.0024, 0.235), Vector2(0, 0.235)], 14)
	shape(_rod, steel, mat("c9ced2", 1.0, 0.22))
	var bell := MechShapes.new()
	bell.lathe([Vector2(0.0040, 0.226), Vector2(0.0075, 0.230), Vector2(0.0185, 0.246), Vector2(0.0205, 0.250), Vector2(0.0205, 0.258), Vector2(0.0180, 0.262), Vector2(0.0055, 0.264), Vector2(0.0050, 0.284), Vector2(0, 0.284)], 28)
	shape(_rod, bell, mat("2b2f34", 0.6, 0.35))
	_box = add(Node3D.new(), m.held) as Node3D
	_box.position = Vector3(0.200, -0.100, -0.40)
	_box.rotation_degrees = Vector3(4, -14, 0)
	var shell := MechShapes.new()
	shell.to(Vector3.ZERO, Vector3(90, 0, 0)).prism(MechShapes.round_rect(0.140, 0.098, 0.009), -0.034, 0.0, 0.0025)
	shape(_box, shell, mat("58656b", 0.35, 0.45))
	var bezel := MechShapes.new()
	bezel.to(Vector3(0, 0.010, 0), Vector3(90, 0, 0)).prism(MechShapes.round_rect(0.120, 0.068, 0.005), -0.001, 0.003, 0.0012)
	shape(_box, bezel, mat("17191b", 0.0, 0.4))
	var face := add(GaugeFace.panel("vu", Vector2i(720, 396), Vector2(0.112, 0.0616), 0.55), _box) as Node3D
	face.position = Vector3(0, 0.010, 0.0034)
	_needle = add(Node3D.new(), _box) as Node3D
	_needle.position = Vector3(0, 0.010 - 0.0616 * 0.44, 0.0050)
	var s := MechShapes.new()
	s.to(Vector3.ZERO, Vector3(90, 0, 0)).prism([Vector2(-0.0009, 0), Vector2(0.0009, 0), Vector2(0.0003, -0.0485), Vector2(-0.0003, -0.0485)], -0.0002, 0.0002, 0.00005)
	shape(_needle, s, mat("17191b", 0.0, 0.5))
	var knob := MechShapes.new()
	for i in 2:
		knob.to(Vector3(-0.036 + i * 0.072, -0.037, 0), Vector3(90, 0, 0)).lathe([Vector2(0.0085, 0), Vector2(0.0080, 0.009), Vector2(0, 0.0095)], 24)
	shape(_box, knob, mat("17191b", 0.0, 0.4))
	_tube = add(MechCable.make(Color("22262a"), 0.0036, 0.03, 0.7)) as MechCable

func _list() -> Array:
	if at_hub:
		return [{"id": "hub", "at": hub.at}]
	var out := []
	for id: String in spots:
		out.append({"id": id, "at": spots[id].at})
	return out

func _first() -> String:
	for id: String in spots:
		if heard.get(id, 0.0) < LISTEN or _loud(id) and not marks.has(id):
			return id
	return "" if heard.get("hub", 0.0) >= LISTEN and (marks.has("hub") or not _loud("hub")) else "hub"

func _loud(id: String) -> bool:
	return r.noise(id) > LOUD

func next() -> Dictionary:
	var id := _first()
	if id == "":
		return {}
	if id == "hub":
		if not at_hub:
			return {"id": "hub", "at": _here(), "hold": {"interact": "tap"}, "prompt": {"action": "interact", "verb": "go", "name": "to the rear wheel"}}
		if spin < 0.5 and heard.get("hub", 0.0) < LISTEN:
			return {"id": "spin", "at": hub.at, "hold": {"interact": "tap"}, "prompt": {"action": "interact", "verb": "spin", "name": "the wheel"}}
	var at: Vector3 = hub.at if id == "hub" else spots[id].at
	if heard.get(id, 0.0) >= LISTEN:
		return {"id": id, "at": at, "hold": {"use": "tap"}, "prompt": {"action": "use", "verb": "chalk", "name": "a mark where it is loudest"}}
	return {"id": id, "at": at, "hold": {}, "prompt": {"action": "use", "how": "Hold the tip on the hub and listen" if id == "hub" else "Move the tip over the engine and listen"}}

func _here() -> Vector3:
	return m.camera.project_position(m.cursor, 0.7)

func tick(dt: float) -> void:
	_clock += dt
	if not at_hub and m.auto and spots.has(_first()):
		look(spots[_first()])
	if not at_hub and m.pressed("interact") and spots.keys().all(func(id: String) -> bool: return heard.get(id, 0.0) >= LISTEN):
		_to_hub()
	elif at_hub and m.pressed("interact"):
		spin = 1.9
		m.sound("tool_pick", hub.at, -10.0, 0.7)
	_wheels(dt)
	var was := on
	on = m.reach(_list(), on)
	var now := r.noise(on) if on else 0.05
	if on == "hub":
		now = 0.05 + (now - 0.05) * clampf(spin * 1.4, 0.0, 1.0)
	level = lerpf(level, now, 1.0 - exp(-9.0 * dt))
	if on:
		if on != was:
			m.sound("tool_put", _list().filter(func(p: Dictionary) -> bool: return p.id == on)[0].at, -14.0, 1.6)
		if on != "hub" or spin > 0.25:
			heard[on] = heard.get(on, 0.0) + dt
	if on != was and car.voice:
		car.voice.listen_to(Readings.PLACES[on][1] if on != "" and on != "hub" else "")
	if m.pressed("use") and on != "":
		_chalk(on)
	_show(dt)

func _to_hub() -> void:
	at_hub = true
	on = ""
	car.stop_engine()
	if car.voice:
		car.voice.listen_to("")
	m.sound("jack_pump", hub.at)

## The rear end is on the jack for this: the wheel hangs a hand's width off the ground.
func _wheels(dt: float) -> void:
	if not at_hub:
		return
	spin = maxf(0.0, spin - dt * 0.42)
	var w: Dictionary = car.wheels.rl
	var was: float = w.press
	w.spin = spin * TAU
	w.press = car.spec.travel * 0.5
	car._show("rl", dt)
	w.press = was
	w.spin = 0.0
	var s := m.get_node_or_null("/root/Sfx")
	if s == null or not r.has("bearing"):
		return
	if spin > 0.15 and _hub_loop < 0:
		_hub_loop = s.call("loop", "bearing_loop", hub.at, -6.0)
	elif spin <= 0.15 and _hub_loop >= 0:
		s.call("stop", _hub_loop)
		_hub_loop = -1
	if _hub_loop >= 0:
		s.call("tune", _hub_loop, -4.0 if on == "hub" else -18.0, 0.5 + spin * 0.4)

func _chalk(id: String) -> void:
	if marks.has(id):
		return
	if heard.get(id, 0.0) < 0.25:
		return
	if not _loud(id):
		m.say("Nothing to mark here. That is just an engine running.", "")
		return
	var at: Vector3 = hub.at if id == "hub" else spots[id].at
	var toward := (m.camera.global_position - at).normalized()
	var n := add(MeshInstance3D.new()) as MeshInstance3D
	var q := QuadMesh.new()
	q.size = Vector2(0.034, 0.034)
	n.mesh = q
	var c := StandardMaterial3D.new()
	c.albedo_texture = _cross()
	c.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	c.roughness = 1.0
	c.albedo_color = Color("ffe98a")
	c.emission_enabled = true
	c.emission = Color("ffe98a") * 0.25
	c.no_depth_test = false
	n.material_override = c
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.look_at_from_position(at + toward * 0.009, at, Vector3.UP)
	n.rotate_object_local(Vector3.UP, PI)
	marks[id] = n
	m.sound("gasket_scrape", at, -14.0, 1.8)
	m.read_off.emit("stethoscope:" + id, "Loudest at %s" % Readings.PLACES[id][0])

static var _cross_tex: Texture2D
static func _cross() -> Texture2D:
	if _cross_tex == null:
		var im := Image.create(96, 96, true, Image.FORMAT_RGBA8)
		var f := FastNoiseLite.new()
		f.frequency = 0.16
		for y in 96:
			for x in 96:
				var u := Vector2(x - 48, y - 48) + Vector2(f.get_noise_1d(y * 0.5), f.get_noise_1d(x * 0.5 + 90.0)) * 4.0
				var d := minf(absf(u.x - u.y), absf(u.x + u.y)) / 1.414
				var a := clampf(5.5 - d, 0.0, 1.0) * clampf((42.0 - u.length()) * 0.4, 0.0, 1.0) * clampf(0.75 + f.get_noise_2d(x * 2.0, y * 2.0) * 1.1, 0.0, 1.0)
				im.set_pixel(x, y, Color(1, 1, 1, a))
		im.generate_mipmaps()
		_cross_tex = ImageTexture.create_from_image(im)
	return _cross_tex

func _show(dt: float) -> void:
	var beat := absf(sin(_clock * (28.0 if not at_hub else 9.0 + spin * 8.0))) # the needle jumps with every knock
	var share := level * lerpf(0.80, 1.0, beat) + sin(_clock * 37.0) * 0.012
	_needle.rotation.z = lerpf(_needle.rotation.z, GaugeFace.vu_angle(share), 1.0 - exp(-24.0 * dt))
	var list := _list()
	var goal := m.hand_at(list, 0.06)
	for p: Dictionary in list:
		if p.id == on:
			goal = p.at
	goal += m.camera.global_basis.x * sin(_clock * 170.0) * 0.0011 * clampf(level - 0.35, 0.0, 1.0)
	_tip = goal if _tip == Vector3.ZERO else _tip.lerp(goal, 1.0 - exp(-20.0 * dt))
	hold_stick(_rod, _tip, 1.0, 0.7)
	_tube.taper = Meters.SMALL
	_tube.between(_rod.global_transform * Vector3(0, 0.283, 0), _box.global_transform * Vector3(0.0, 0.050, -0.017), _rod.global_basis.y, _box.global_basis.y * 0.7)

func items() -> Array:
	var n := 0
	for id: String in spots:
		n += 1 if heard.get(id, 0.0) >= LISTEN else 0
	var now := _first()
	var out := [{"text": "Go over the engine: %d of %d places" % [n, spots.size()], "done": n == spots.size(), "now": n < spots.size() and not _unmarked()}]
	if _unmarked() or marks:
		out.append({"text": "Mark where it is loudest" + (": " + ", ".join(marks.keys().map(func(id: String) -> String: return Readings.PLACES[id][0])) if marks else ""), "done": not _unmarked(), "now": _unmarked()})
	out.append({"text": "Rear wheel, spun by hand", "done": now == "", "now": now == "hub" and not _unmarked()})
	return out

func _unmarked() -> bool:
	return heard.keys().any(func(id: String) -> bool: return heard[id] >= LISTEN and _loud(id) and not marks.has(id))

func tags() -> Array:
	if on == "":
		return []
	return [{"world": hub.at if on == "hub" else spots[on].at, "text": Readings.PLACES[on][0].trim_prefix("the ").capitalize(), "state": ""}]

func done() -> bool:
	return _first() == ""

func via() -> Vector3: # out beside the front door, not through the windshield
	return car.to_global(Vector3(-Lifting.size_of(car).x * 0.5 - 1.5, 1.5, -0.5) if m._front() < 0.0 else Vector3(-Lifting.size_of(car).x * 0.5 - 0.9, 1.1, Lifting.size_of(car).z * 0.5 + 0.3))

func view() -> Transform3D:
	if not at_hub:
		return Transform3D.IDENTITY
	var e := car.to_global(car.spots.wheel_rl + Vector3(-0.62, 0.30, 0.34))
	return Transform3D(Basis.looking_at(hub.at - e, Vector3.UP), e)

func turns() -> bool:
	return not at_hub

func end() -> void:
	if car.voice:
		car.voice.listen_to("")
	if _hub_loop >= 0:
		m.get_node("/root/Sfx").call("stop", _hub_loop)
	for w: Array in _wheel:
		(w[0] as Node3D).transform = w[1]
	if car.engine_on:
		car.stop_engine()
	m.sound("tool_put")
