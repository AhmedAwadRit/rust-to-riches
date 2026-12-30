extends MeterJob
## Black on ground, red on the thing you wonder about, and read the glass. The starter wants to be read while it turns, the alternator while the
## engine runs, everything else at rest.

const SETTLE := 0.55 ## seconds the figure needs to stand still before you believe it
const NOTES := {"ground": "Black on ground", "battery": "Battery at rest", "starter": "Starter, cranking", "alternator": "Alternator, running", "fuse_out": "Fuse box, load side", "loom": "Harness connector"}
const ORDER := ["ground", "battery", "starter", "alternator", "fuse_out", "loom"]

var spots := {}
var block := {}       ## a second place for the black clip: bare metal on the engine, when the battery is at the other end of the car
var got := {}         ## id: text of what you read
var on := ""          ## where the red tip is held
var grounded := false
var value := 0.0      ## what the glass shows
var _t := 0.0
var _clock := 0.0
var _crank := 0.0     ## seconds of cranking so far
var _low := 99.0
var _lcd: GaugeFace
var _body: Node3D
var _red: Node3D
var _black: Node3D
var _wires: Array[MechCable] = []
var _black_out := Vector3.INF
var _tip := Vector3.ZERO
var _far := 0.0

func begin() -> void:
	await open_up()
	spots = {
		"ground": node_place("part_battery_lead_neg", car.spots.battery + Vector3(-0.08, 0.17, -0.05), 12, 50, 0.72),
		"battery": node_place("part_battery_lead_pos", car.spots.battery + Vector3(0.08, 0.17, -0.05), 12, 50, 0.72),
		"starter": place("starter", -55, 60, 0.75), "alternator": place("alternator", 60, 60, 0.75),
		"fuse_out": node_place("part_fuse_box", Vector3(-0.6, 0.75, car.spots.battery.z), -20, 55, 0.72), "loom": node_place("part_loom", Vector3(0, 0.7, car.spots.battery.z), -5, 50, 0.75)}
	for id: String in ["ground", "fuse_out"]:
		open_over(spots[id].at)
	block = place("cylinder_head", 0, 50, 0.72) if elsewhere(spots.ground.at) else spots.ground
	spots.fuse_out.at = _middle_of("part_fuse_box", spots.fuse_out.at)
	spots.loom.at = _loose_end("part_loom", spots.loom.at)
	_build()
	look(spots.ground)
	m.sound("tool_pick")
	ready = true

func _middle_of(name: String, fallback: Vector3) -> Vector3:
	var n := car.find(name) as MeshInstance3D
	if n == null:
		return fallback
	var b := n.get_aabb()
	return n.global_transform * (b.get_center() + Vector3(0, b.size.y * 0.5, 0))

## A harness ends in a connector somewhere under the bulkhead: its lowest point near the middle of the car.
func _loose_end(name: String, fallback: Vector3) -> Vector3:
	var n := car.find(name) as MeshInstance3D
	if n == null:
		return fallback
	var best := fallback
	var low := INF
	var t := car.global_transform.affine_inverse() * n.global_transform
	for k in n.mesh.get_surface_count():
		if not n.mesh.surface_get_material(k) or n.mesh.surface_get_material(k).resource_name != "plastic_black":
			continue
		for v: Vector3 in n.mesh.surface_get_arrays(k)[Mesh.ARRAY_VERTEX]:
			var p := t * v
			if absf(p.x) < Lifting.size_of(car).x * 0.25 and p.y < low:
				low = p.y
				best = n.global_transform * v
	return best

func _build() -> void:
	_body = add(Node3D.new(), m.held) as Node3D
	_body.position = Vector3(0.200, -0.058, -0.40)
	_body.rotation_degrees = Vector3(8, -14, -3)
	var shell := MechShapes.new()
	shell.to(Vector3(0, 0, 0), Vector3(90, 0, 0)).prism(MechShapes.round_rect(0.092, 0.176, 0.014), -0.030, 0.0, 0.003)
	shape(_body, shell, mat("d9a01e", 0.0, 0.48))
	var face := MechShapes.new()
	face.to(Vector3(0, 0, 0.0004), Vector3(90, 0, 0)).prism(MechShapes.round_rect(0.080, 0.164, 0.009), -0.002, 0.0016, 0.0008)
	shape(_body, face, mat("1d2023", 0.0, 0.55))
	var frame := MechShapes.new()
	frame.to(Vector3(0, 0.048, 0.001), Vector3(90, 0, 0)).prism(MechShapes.round_rect(0.076, 0.050, 0.005), -0.001, 0.0026, 0.001)
	shape(_body, frame, mat("0f1113", 0.0, 0.35))
	var glass := add(GaugeFace.panel("lcd", Vector2i(640, 384), Vector2(0.066, 0.0396), 0.32), _body) as Node3D
	glass.position = Vector3(0, 0.048, 0.0042)
	_lcd = GaugeFace.of(glass)
	var ring := add(GaugeFace.panel("mm_scale", Vector2i(384, 384), Vector2(0.066, 0.066)), _body) as Node3D
	ring.position = Vector3(0, -0.016, 0.0022)
	var knob := MechShapes.new()
	knob.to(Vector3(0, -0.016, 0.002), Vector3(90, 0, 0)).lathe([Vector2(0.0165, 0), Vector2(0.0165, 0.007), Vector2(0.0150, 0.0085), Vector2(0, 0.0085)], 32)
	knob.to(Vector3(0, -0.016, 0.0095), Vector3(90, 0, 0)).block(Vector3(0.006, 0.005, 0.030), 0.001, 0.002)
	shape(_body, knob, mat("2b2f34", 0.0, 0.4))
	for i in 2:
		var jack := MechShapes.new()
		jack.to(Vector3(-0.018 + 0.036 * i, -0.066, 0.001), Vector3(90, 0, 0)).lathe([Vector2(0.0072, 0), Vector2(0.0072, 0.006), Vector2(0.0042, 0.006), Vector2(0.0042, 0.018), Vector2(0, 0.018)], 20)
		shape(_body, jack, mat("17191b" if i == 0 else "b3271e", 0.0, 0.4))
		_wires.append(add(MechCable.make(Color("141618") if i == 0 else Color("b02a20"), 0.0021, 0.10)) as MechCable)
	_wires.append(add(MechCable.make(Color("141618"), 0.0021 * Meters.SMALL, 0.01)) as MechCable)
	_wires[2].visible = false
	_black = add(_probe("17191b")) as Node3D
	_red = add(_probe("b3271e")) as Node3D
	_lcd.show_data({"value": "0.00", "unit": "V", "mode": "DC", "bar": 0.0})

func _probe(color: String) -> Node3D:
	var n := Node3D.new()
	var tip := MechShapes.new()
	tip.lathe([Vector2(0, 0), Vector2(0.0011, 0.003), Vector2(0.0011, 0.020), Vector2(0, 0.020)], 12)
	shape(n, tip, mat("c9ced2", 1.0, 0.2))
	var grip := MechShapes.new()
	grip.lathe([Vector2(0.0022, 0.018), Vector2(0.0036, 0.022), Vector2(0.0042, 0.034), Vector2(0.0085, 0.036), Vector2(0.0085, 0.039), Vector2(0.0050, 0.041), Vector2(0.0058, 0.070), Vector2(0.0056, 0.112), Vector2(0.0034, 0.120), Vector2(0.0028, 0.134), Vector2(0, 0.134)], 20)
	shape(n, grip, mat(color, 0.0, 0.42))
	return n

func _list() -> Array:
	var out := []
	for id: String in ORDER:
		if (id == "ground") == (not grounded):
			out.append({"id": id, "at": spots[id].at})
	return out

func _first() -> String:
	for id: String in ORDER:
		if not got.has(id):
			return id
	return ""

func next() -> Dictionary:
	var id := _first()
	if id == "":
		return {}
	var hold := {"use": "tap"}
	var p := {"action": "use", "verb": "Touch", "name": {"ground": "the battery's minus post with the black tip", "battery": "the plus post with the red tip", "starter": "the starter's stud", "alternator": "the alternator's stud",
		"fuse_out": "the fuse box", "loom": "the harness connector"}[id]}
	if on == id and id == "starter":
		hold.interact = true
		p = {"action": "interact", "verb": "crank it", "name": "with the remote starter", "hold": 1.0}
	elif id == "alternator" and not car.engine_on:
		hold.interact = true
		p = {"action": "interact", "verb": "Start", "name": "the engine"}
	return {"id": id, "at": spots[id].at, "hold": hold, "prompt": p}

func tick(dt: float) -> void:
	_clock += dt
	var id := _first()
	if id:
		look(spots[id])
	var over := m.reach(_list(), on)
	if m.pressed("use") and over != "" and over != on:
		on = over
		_t = 0.0
		m.sound("clip" if on == "ground" else "switch", spots[on].at, -6.0)
	elif on != "" and over != on:
		on = "" # you moved away
	if on == "ground":
		grounded = true
		got.ground = "0.00 V"
		on = ""
	_keys(dt)
	_read(dt)
	_hands(dt)

func _keys(dt: float) -> void:
	var v := voice()
	if car.engine_on:
		_crank = 0.0
		if m.pressed("interact") and got.has("alternator"):
			car.stop_engine()
		return
	if m.held_down("interact"):
		if _crank == 0.0:
			_low = 99.0
			if v:
				v.start(false)
			m.sound("switch", spots.starter.at)
		_crank += dt
		if v and v.state == 0 and _crank < 6.0 and _crank > 0.5: # keep it turning as long as the button is down
			v.start(false)
		# Once you have the figure it may fire. With the tip somewhere else it is just an engine being started.
		if _crank > (1.5 if on == "starter" else 1.0) and (got.has("starter") or on != "starter"):
			car.start_engine()
	elif _crank > 0.0:
		_crank = 0.0
		if v:
			v.turn_off()

func _clip_at() -> Vector3:
	return block.at if grounded and _first() in ["starter", "alternator"] else spots.ground.at

func state() -> String:
	return "run" if car.engine_on else "crank" if _crank > 0.12 else "off"

func _read(dt: float) -> void:
	var goal := 0.0
	if on != "" and grounded:
		goal = r.volts(on, state())
		if on == "loom" and r.has("loom") and fmod(_clock * 1.7 + sin(_clock * 5.3), 1.0) > 0.62:
			goal += r.flicker()
		if state() == "crank":
			goal += sin(_clock * 21.0) * 0.22 # every compression pulls at it
	value = lerpf(value, goal, 1.0 - exp(-dt * 13.0))
	var shown := value + (sin(_clock * 3.1) * 0.006 if on else 0.0)
	if fmod(_clock, 0.12) < dt: # a real one counts eight times a second
		_lcd.show_data({"value": "%.2f" % absf(shown), "unit": "V", "mode": "DC", "note": "" if grounded else "OPEN", "bar": clampf(shown / 20.0, 0.0, 1.0)})
	if on == "" or got.has(on):
		return
	var right := on == "starter" and _crank > 0.6 or on == "alternator" and car.engine_on or not on in ["starter", "alternator"]
	_t = _t + dt if right else 0.0
	if on == "starter" and right:
		_low = minf(_low, r.volts("starter", "crank"))
	if _t > SETTLE * (1.6 if on in ["loom", "alternator"] else 1.0):
		var v := r.volts(on, state())
		got[on] = "%.1f V" % (_low if on == "starter" else v)
		if on == "loom" and r.has("loom"):
			got[on] = "%.1f to %.1f V" % [v, v + r.flicker()]
		m.sound("pen" if m.get_node_or_null("/root/Sfx") else "", Vector3.INF, -8.0)
		m.read_off.emit("multimeter:" + on, "%s: %s" % [NOTES[on], got[on]])

func _hands(dt: float) -> void:
	var list := _list()
	var goal: Vector3 = spots[on].at if on else m.hand_at(list, 0.05)
	_tip = goal if _tip == Vector3.ZERO else _tip.lerp(goal, 1.0 - exp(-(26.0 if on else 16.0) * dt))
	var c := m.camera
	if grounded:
		hold_stick(_red, _tip, 1.0)
		_black.global_transform = Transform3D(Basis.from_euler(Vector3(-0.35, 0.3, 0.5)), _clip_at() + Vector3(0, 0.004, 0))
	else:
		hold_stick(_black, _tip, 1.0)
		hold_stick(_red, c.global_transform * Vector3(0.13, -0.16, -0.36), 1.0)
	for i in 2:
		var p: Node3D = [_black, _red][i]
		var from := _body.global_transform * Vector3(-0.018 + 0.036 * i, -0.066, 0.018)
		# They come up from the lower right, where you stand, and not across what you look at.
		_wires[i].slack = 0.10 if i == 0 and grounded else 0.03
		_wires[i].taper = Meters.SMALL
		var away := c.global_basis.x * 1.1 - c.global_basis.y * 0.5
		if i == 0 and grounded: # it hangs on the battery and leaves by the nearest edge of what you see
			var at := c.unproject_position(p.global_position)
			var full := m._screen()
			var edge := Vector2(at.x, -500.0) if at.y < minf(at.x, full.x - at.x) else Vector2(-700.0 if at.x < full.x * 0.5 else full.x + 700.0, at.y - 60.0)
			from = c.project_position(edge, maxf(0.3, -(c.global_transform.affine_inverse() * p.global_position).z))
			_black_out = from if _black_out == Vector3.INF else _black_out.lerp(from, 1.0 - exp(-5.0 * dt))
			from = _black_out
			away = Vector3.ZERO
			var jack := _body.global_transform * Vector3(-0.018, -0.066, 0.018) # and its other end leaves the meter
			_wires[2].visible = true
			_wires[2].between(jack, jack + c.global_basis.x * 0.05 - c.global_basis.y * 0.09, -c.global_basis.y * 0.5 + c.global_basis.z * 0.4, Vector3.ZERO)
		_wires[i].between(p.global_transform * Vector3(0, 0.133, 0), from, p.global_basis.y * 0.6, away)

func items() -> Array:
	var now := _first()
	var out := []
	for id: String in ORDER:
		out.append({"text": NOTES[id] + (": " + got[id] if got.has(id) and id != "ground" else ""), "done": got.has(id), "now": id == now})
	return out

func tags() -> Array:
	var id := _first()
	return [{"world": spots[id].at, "text": {"ground": "Ground", "battery": "Plus", "starter": "Starter", "alternator": "Alternator", "fuse_out": "Fuses", "loom": "Harness"}[id], "state": "now"}] if id and on != id else []

func done() -> bool:
	return _first() == ""

func end() -> void:
	if voice() and not car.engine_on:
		car.voice.turn_off()
	if car.engine_on:
		car.stop_engine()
	m.sound("tool_put")
