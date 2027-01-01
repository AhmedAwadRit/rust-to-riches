extends MeterJob
## Leads off, a plug out, the gauge screwed into its hole, and the key held until the needle has stopped climbing. It stays where it got to: that
## is what the valve in the hose is for. A spoonful of oil in the worst hole tells rings from valves.

const FULL := 300.0
const STROKE := 0.30 ## seconds between two pushes of the same piston. A starter is slower; nobody wants to wait for it.

var n := 4
var holes: Array[Dictionary] = []
var truth: Array[Dictionary] = []
var dry: Array[float] = []
var wet: Array[float] = []
var oiled: Array[bool] = []
var leads := 0.0      ## 0 on, 1 off
var hole := -1        ## where the gauge is
var over := ""
var screwed := 0.0    ## 0 loose, 1 tight
var psi := 0.0
var _swing := 0.0     ## the needle itself, with its little bounce
var _swing_v := 0.0
var _crank := 0.0
var _stroke := 0.0
var _leads: Array = [] ## [node, where it was], one set for each bank
var _pops := 0
var _gauge: Node3D
var _needle: Node3D
var _card: GaugeFace
var _hose: MechCable
var _end: Node3D
var _tip := Vector3.ZERO
var _oil := 0.0
var _oil_can: Node3D

func begin() -> void:
	await open_up()
	n = r.cylinders()
	truth = r.compression()
	for i in n:
		var id := "spark_plug_%d" % (i + 1)
		var p := place(id, 0, 38.0 if car.asm.both("cylinder_head").size() == 2 else 56.0, 0.66) # in a V they sit under the edge of the valve cover
		if not (car.engine.part_nodes.has(id)):
			p.at = car.to_global(car.spots.engine + car.engine_turn * Vector3(lerpf(0.16, -0.16, float(i) / maxi(n - 1, 1)), 0.25, -0.04))
		p.id = str(i)
		p.node = car.engine.part_nodes.get(id)
		p.home = p.node.transform if p.node else Transform3D.IDENTITY
		p.way = car.engine.way_out(id)
		holes.append(p)
		dry.append(-1.0)
		wet.append(-1.0)
		oiled.append(false)
	# With the plug out you look at the bottom of its well. Aim there.
	for p in holes:
		if p.node:
			p.at = (p.node as Node3D).global_position + p.way * 0.004
	for id: String in car.asm.both("ignition_leads"):
		if car.engine.part_nodes.has(id) and car.asm.is_on(id):
			_leads.append([car.engine.part_nodes[id], (car.engine.part_nodes[id] as Node3D).transform])
	if _leads.is_empty():
		leads = 1.0
	_build()
	look(_mid())
	m.sound("tool_pick")
	ready = true

## The middle of the plugs, from where you see all of them. An engine with two banks shows you the one you are at.
func _mid() -> Dictionary:
	var now := hole if hole >= 0 else maxi(_next_hole(), 0)
	var bank := holes.filter(func(p: Dictionary) -> bool: return (p.way as Vector3).dot(holes[now].way) > 0.5)
	var a := Vector3.ZERO
	for p: Dictionary in bank:
		a += p.at / bank.size()
	if bank.size() == n and car.engine_turn.is_equal_approx(Basis.IDENTITY) and not m._low(car.to_local(a)):
		return {"at": a, "yaw": 4.0, "pitch": 52.0, "dist": 0.66}
	return {"at": a, "yaw": holes[now].yaw, "pitch": holes[now].pitch, "dist": 0.66}

func _build() -> void:
	_gauge = add(Node3D.new(), m.held) as Node3D
	_gauge.position = Vector3(0.205, -0.075, -0.40)
	_gauge.rotation_degrees = Vector3(6, -14, 0)
	var ring := MechShapes.new()
	ring.to(Vector3.ZERO, Vector3(90, 0, 0)).lathe([Vector2(0, -0.026), Vector2(0.050, -0.026), Vector2(0.054, -0.021), Vector2(0.054, 0.002), Vector2(0.052, 0.005), Vector2(0.0485, 0.005), Vector2(0.0475, 0.001)], 48)
	shape(_gauge, ring, mat("a63a34", 0.1, 0.4))
	var face := add(GaugeFace.panel("psi", Vector2i(640, 640), Vector2(0.095, 0.095)), _gauge) as Node3D
	face.position.z = 0.0012
	_needle = add(Node3D.new(), _gauge) as Node3D
	_needle.position.z = 0.0034
	var s := MechShapes.new()
	s.to(Vector3.ZERO, Vector3(90, 0, 0)).prism([Vector2(-0.0016, 0.012), Vector2(0.0016, 0.012), Vector2(0.0005, -0.036), Vector2(-0.0005, -0.036)], -0.0004, 0.0004, 0.0001)
	s.to(Vector3.ZERO, Vector3(90, 0, 0)).lathe([Vector2(0.0042, -0.0006), Vector2(0.0042, 0.0012), Vector2(0, 0.0018)], 20)
	shape(_needle, s, mat("b3271e", 0.0, 0.4))
	var glass := MeshInstance3D.new()
	var disc := CylinderMesh.new()
	disc.top_radius = 0.048
	disc.bottom_radius = 0.048
	disc.height = 0.0006
	glass.mesh = disc
	glass.rotation_degrees.x = 90
	glass.position.z = 0.0052
	var g := StandardMaterial3D.new()
	g.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	g.albedo_color = Color(1, 1, 1, 0.035)
	g.roughness = 0.04
	glass.material_override = g
	glass.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add(glass, _gauge)
	var stem := MechShapes.new()
	stem.to(Vector3(0, -0.052, -0.012)).lathe([Vector2(0.0062, -0.022), Vector2(0.0062, 0.0)], 6, true)
	stem.to(Vector3(0, -0.052, -0.012)).lathe([Vector2(0.0085, -0.034), Vector2(0.0085, -0.020)], 20)
	shape(_gauge, stem, mat("b88a3e", 1.0, 0.32))
	_hose = add(MechCable.make(Color("191b1d"), 0.0052, 0.02, 0.6)) as MechCable
	_end = add(Node3D.new()) as Node3D
	var brass := MechShapes.new()
	brass.lathe([Vector2(0.0068, 0.012), Vector2(0.0105, 0.012), Vector2(0.0105, 0.024), Vector2(0.0068, 0.025)], 6, true)
	brass.lathe([Vector2(0.0066, 0.024), Vector2(0.0072, 0.030), Vector2(0.0072, 0.052), Vector2(0.0058, 0.054)], 20)
	brass.thread(0.0066, -0.010, 0.012)
	shape(_end, brass, mat("c79a4b", 1.0, 0.28))
	var card := add(GaugeFace.panel("card", Vector2i(1024 if n > 4 else 900, 560), Vector2(0.190 if n > 4 else 0.166, 0.1036)), m.held) as Node3D
	card.position = Vector3(-0.190, -0.098, -0.40)
	card.rotation_degrees = Vector3(-6, 15, 2.5)
	_card = GaugeFace.of(card)
	_oil_can = add(Node3D.new()) as Node3D
	var can := MechShapes.new()
	can.lathe([Vector2(0.0012, 0), Vector2(0.0030, 0.095), Vector2(0.0075, 0.100), Vector2(0.034, 0.118), Vector2(0.036, 0.122), Vector2(0.036, 0.170), Vector2(0.033, 0.174), Vector2(0, 0.174)], 28)
	shape(_oil_can, can, mat("8f9a4a", 0.5, 0.35))
	_oil_can.visible = false
	_write()

func _write() -> void:
	_card.show_data({"n": n, "now": hole if hole >= 0 else _next_hole(), "dry": dry.duplicate(), "wet": wet.duplicate(), "car": SimModels.full_name(car.car)})

func _next_hole() -> int:
	for i in n:
		if dry[i] < 0.0:
			return i
	return -1

## The hole worth a spoonful of oil: the lowest, if it is low at all. -1 when there is nothing to find out.
func suspect() -> int:
	if _next_hole() >= 0:
		return -1
	var w := 0
	for i in n:
		if dry[i] < dry[w]:
			w = i
	return w if dry[w] < Readings.GOOD.compression[0] and wet[w] < 0.0 else -1

func next() -> Dictionary:
	if leads < 1.0:
		return {"id": "leads", "at": holes[mini(1, n - 1)].at, "hold": {"use": true}, "prompt": {"action": "use", "verb": "pull", "name": "the leads off the plugs", "hold": 1.0}}
	var i := _next_hole()
	var again := false
	if i < 0:
		i = suspect()
		again = i >= 0
		if i < 0:
			return {}
	var name_ := "cylinder %d" % (i + 1)
	var p := {"id": str(i), "at": holes[i].at}
	if again and not oiled[i]:
		p.hold = {"alt": true}
		p.prompt = {"action": "alt", "verb": "squirt", "name": "oil into %s, and measure it again" % name_, "detail": "If it rises, it is the rings", "hold": 1.0}
	elif hole != i or screwed < 1.0:
		p.hold = {"use": true}
		p.prompt = {"action": "use", "verb": "screw", "name": "the gauge into %s" % name_, "hold": 1.0}
	else:
		p.hold = {"interact": true}
		p.prompt = {"action": "interact", "verb": "crank it", "name": "until the needle stands still", "hold": 1.0}
	return p

func tick(dt: float) -> void:
	look(_mid())
	if leads < 1.0:
		_pull(dt)
	else:
		_screw(dt)
		_oiling(dt)
		_turn_over(dt)
	_show(dt)

func _pull(dt: float) -> void:
	over = m.reach(holes)
	if m.held_down("use") and over != "":
		leads = minf(1.0, leads + dt / 1.0)
		if int(leads * n) > _pops:
			_pops = int(leads * n)
			m.sound("plug_pull", holes[_pops - 1].at)
	var x := smoothstep(0.0, 1.0, leads)
	for l: Array in _leads:
		var n: Node3D = l[0]
		var home: Transform3D = l[1]
		var up := n.get_parent_node_3d().global_basis.inverse() * (Vector3.UP * 0.10 + car.global_basis.z * 0.12 * -m._front()) * x
		n.transform = Transform3D(home.basis.rotated(Vector3.RIGHT, 0.5 * x), home.origin + up)

func _screw(dt: float) -> void:
	over = m.reach(holes, str(hole) if hole >= 0 else "")
	if _crank > 0.0 or over == "" or not m.held_down("use"):
		return
	var i := int(over)
	if i != hole:
		if not m.pressed("use") and not m.auto:
			return
		hole = i
		screwed = 0.0
		psi = 0.0 # you press the valve and it hisses out
		m.sound("hose_pull", holes[i].at, -4.0)
		_write()
	if screwed < 1.0:
		var was := int(screwed * 4.0)
		screwed = minf(1.0, screwed + dt / 0.75)
		if int(screwed * 4.0) != was:
			m.sound("bolt_spin", holes[i].at, -5.0)
		if screwed >= 1.0:
			m.sound("bolt_seat", holes[i].at, -6.0)

func _oiling(dt: float) -> void:
	var i := int(over) if over != "" else -1
	var can := i >= 0 and dry[i] >= 0.0 and not oiled[i] and m.held_down("alt")
	_oil_can.visible = can or _oil > 0.0 and i >= 0 and not oiled[i]
	if not can:
		_oil = 0.0
		return
	if hole == i:
		hole = -1
		screwed = 0.0
		psi = 0.0
	if _oil == 0.0:
		m.sound("oil_drain", holes[i].at, -8.0, 1.5)
	_oil += dt / 0.8
	if _oil >= 1.0:
		_oil = 0.0
		oiled[i] = true
		m.say("A spoonful of oil sits on the piston in %d now." % (i + 1), "note")

func _turn_over(dt: float) -> void:
	var v := voice()
	if not m.held_down("interact") or screwed < 1.0 or hole < 0:
		if _crank > 0.0:
			_crank = 0.0
			if v:
				v.turn_off()
		return
	if _crank == 0.0:
		_stroke = 0.12
		psi = 0.0
	if v and v.state == 0:
		v.start(false)
	_crank += dt
	_stroke -= dt
	if _stroke > 0.0:
		return
	_stroke += STROKE
	var t: Dictionary = truth[hole]
	var full: float = t.wet if oiled[hole] else t.dry
	psi += (full - psi) * (1.0 - exp(-1.6 / float(2.0 if oiled[hole] else t.slow)))
	_swing_v += 2.0
	if psi > full * 0.975:
		psi = full
		var list := wet if oiled[hole] else dry
		if list[hole] < 0.0:
			list[hole] = roundf(full)
			m.sound("pen", Vector3.INF, -8.0)
			m.read_off.emit("compression:%d%s" % [hole + 1, "w" if oiled[hole] else ""], "Cylinder %d: %d psi%s" % [hole + 1, roundi(full), " with oil" if oiled[hole] else ""])
			_write()

func _show(dt: float) -> void:
	# The needle hangs on a spring.
	_swing_v += ((psi - _swing) * 260.0 - _swing_v * 19.0) * minf(dt, 0.03)
	_swing += _swing_v * minf(dt, 0.03)
	_needle.rotation.z = GaugeFace.needle_angle(clampf(_swing / FULL, 0.0, 1.0))
	for i in n:
		var p: Dictionary = holes[i]
		if p.node:
			(p.node as Node3D).visible = not (i == hole or (i == int(over) and over != "" and _oil > 0.0)) and car.asm.is_on("spark_plug_%d" % (i + 1))
	var c := m.camera
	var goal := m.hand_at(holes, 0.06)
	var seated := hole >= 0
	if seated:
		goal = holes[hole].at + holes[hole].way * 0.030 * (1.0 - screwed)
	elif m.held_down("alt") or leads < 1.0:
		goal = c.global_transform * Vector3(0.11, -0.13, -0.42)
	_tip = goal if _tip == Vector3.ZERO else _tip.lerp(goal, 1.0 - exp(-18.0 * dt))
	var y: Vector3 = holes[hole].way if seated else (c.global_basis.z * 0.8 + c.global_basis.y * 0.6).normalized()
	var x := y.cross(c.global_basis.z).normalized() if absf(y.dot(c.global_basis.z)) < 0.98 else c.global_basis.x
	_end.global_transform = Transform3D(Basis(x, y, x.cross(y)).rotated(y, -screwed * TAU * 2.0), _tip)
	_hose.taper = Meters.SMALL
	_hose.between(_end.global_transform * Vector3(0, 0.053, 0), _gauge.global_transform * Vector3(0, -0.086, -0.012), y, -_gauge.global_basis.y)
	if _oil_can.visible:
		var at: Vector3 = holes[int(over)].at
		hold_stick(_oil_can, at + holes[int(over)].way * (0.02 + 0.004 * sin(_oil * 20.0)), 1.0, 0.35)

func items() -> Array:
	var out := [{"text": "Leads off", "done": leads >= 1.0, "now": leads < 1.0}]
	var now := _next_hole()
	for i in n:
		out.append({"text": "Cylinder %d" % (i + 1) + (": %d psi" % roundi(dry[i]) if dry[i] >= 0.0 else ""), "done": dry[i] >= 0.0, "now": leads >= 1.0 and i == now})
	var s := suspect()
	for i in n:
		if wet[i] >= 0.0:
			out.append({"text": "Cylinder %d with oil: %d psi" % [i + 1, roundi(wet[i])], "done": true})
	if s >= 0:
		out.append({"text": ("A drop of oil in %d, and once more" if m.auto else "A spoonful of oil in %d (if you like)") % (s + 1), "done": false, "now": true})
	return out

func tags() -> Array:
	if leads < 1.0:
		return []
	var out := []
	for i in n:
		if i != hole:
			out.append({"world": holes[i].at + holes[i].way * 0.02, "text": str(i + 1), "state": "now" if i == _next_hole() else ""})
	return out

## The wet test is for those who want to know more. With the assist it is done when there is something to learn.
func done() -> bool:
	return _next_hole() < 0 and not (m.auto and suspect() >= 0)

func end() -> void:
	if voice():
		car.voice.turn_off()
	for i in n:
		if holes[i].node:
			(holes[i].node as Node3D).visible = true
	for l: Array in _leads:
		(l[0] as Node3D).transform = l[1]
	if not _leads.is_empty():
		m.sound("plug_pull")
	m.sound("tool_put")
