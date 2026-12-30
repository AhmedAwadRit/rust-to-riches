class_name Car
extends CarBody
## One car standing in the world: its body and what opens, its engine with real bolts, its paint, its lights and its sound.
## It shows the dictionary the rules gave it and never changes the rules. `extra` is what only this version of the game remembers: bolts and paint.

signal lid_moved(id: String, open: bool)

const MODELS := "res://assets/vehicles/%s.glb"
const DATA := "res://vehicles/data/%s.json"
const ENGINES := "res://mech/data/engines/%s.json"
const STAND_IN := "pico"
## name: [axis, degrees, label]. Overruled by the car's data file.
const LIDS := {
	"hood": [Vector3.RIGHT, 58.0, "hood"], "hatch": [Vector3.RIGHT, -82.0, "hatch"], "trunk": [Vector3.RIGHT, -70.0, "trunk"], "door_l": [Vector3.UP, -66.0, "driver's door"],
	"door_r": [Vector3.UP, 66.0, "passenger door"], "door_rl": [Vector3.UP, -66.0, "rear door"], "door_rr": [Vector3.UP, 66.0, "rear door"],
	"glovebox": [Vector3.RIGHT, 60.0, "glovebox"], "fuel": [Vector3.UP, 95.0, "fuel flap"],
}

var car := {}
var extra := {}
var info := {}
var stand_in := false          ## this model has no body of its own yet and borrows one
var model: Node3D
var surface: BodySurface
var asm: Assembly
var engine: AssemblyView
var ask := Callable()          ## (car, zone) -> Dictionary for the prompt. Set by whoever runs this place
var act := Callable()          ## (car, zone): you pressed the key there
var hinges := {}
var spots := {}                ## name: place in the car's own space
var size := Vector3(1.55, 1.42, 3.64)
var lit := false
var voice: Node
var smoke_kind := ""
var _smoke: GPUParticles3D
var _beams: Array[SpotLight3D] = []
var _glow := {}
var _needles := {}
var _shiver := 0.0
var _engine_home := Vector3.ZERO
var _clockwork := 0.0
var _turning := {}             ## wheel id: [[node, its basis at rest]]

static func make(car_: Dictionary, extra_ := {}) -> Car:
	var c := Car.new()
	c.car = car_
	c.extra = extra_
	c.name = "Car_%s" % String(car_.get("id", "x")).validate_node_name()
	c._build()
	return c

func _build() -> void:
	var id: String = car.get("model", STAND_IN)
	stand_in = not ResourceLoader.exists(MODELS % id)
	if stand_in:
		id = STAND_IN
	info = Assembly.load_data(DATA % id)
	model = (load(MODELS % id) as PackedScene).instantiate()
	add_child(model)
	_shapes()
	_find_wheels()
	_find_spots()
	_lids()
	_lamps()
	_needle_nodes()
	setup(_spec())
	set_condition(signs(), int(car.get("seed", 1)))
	var o := {"key": id}
	surface = BodySurface.dress(model, car, o)
	if extra.get("paint") is Dictionary:
		surface.restore(extra.paint)
	Interact.mark(self, "car", title(), "Look over")
	park(true)

## Year, make and name as people say it.
func title() -> String:
	return SimModels.label(car) if car.has("model") else "Car"

func signs() -> Array:
	return SimCar.active_symptoms(car) if car.has("signs") else []

func _spec() -> Dictionary:
	var s := {}
	for k: String in info.get("drive", {}):
		var v: Variant = info.drive[k]
		s[k] = Vector3(v[0], v[1], v[2]) if k == "com" and v is Array else v
	var w := {}
	for id: String in IDS:
		w[id] = spots.get("wheel_" + id, spec.wheels[id])
	s.wheels = w
	return s

# ---------- finding our way round the model ----------

func find(n: String) -> Node3D:
	return model.find_child(n, true, false) as Node3D

func here(n: Node3D) -> Vector3:
	# Not in the tree yet, so add it up by hand.
	return _to_model(n).origin

func _to_model(n: Node3D) -> Transform3D:
	var t := n.transform
	var p := n.get_parent()
	while p and p != self:
		if p is Node3D:
			t = p.transform * t
		p = p.get_parent()
	return t

func _shapes() -> void:
	var any := false
	for n: Node in model.find_children("col_*", "", true, false):
		var m := n as MeshInstance3D
		if m == null:
			continue
		var rides := String(m.name).trim_prefix("col_").trim_prefix("hinge_")
		if LIDS.has(rides):
			continue
		var c := CollisionShape3D.new()
		c.shape = m.mesh.create_convex_shape(true, true)
		c.transform = _to_model(m)
		add_child(c)
		m.visible = false
		any = true
	if not any:
		var c := CollisionShape3D.new()
		var b := BoxShape3D.new()
		b.size = Vector3(size.x, size.y * 0.72, size.z)
		c.shape = b
		c.position.y = 0.2 + b.size.y / 2.0
		add_child(c)

func _find_wheels() -> void:
	for id: String in IDS:
		var carrier: Node3D = find("knuckle_" + id)
		if carrier == null:
			carrier = find("carrier_" + id)
		var wheel := find("part_wheel_" + id)
		if carrier == null and wheel == null:
			continue
		spots["wheel_" + id] = here(carrier if carrier else wheel)
		wheels[id].node = carrier if carrier else null
		_turning[id] = []
		for p: String in ["part_wheel_", "part_disc_", "part_drum_", "part_hub_", "bolt_wheel_"]:
			for n: Node3D in model.find_children(p + id + "*", "Node3D", true, false):
				if n.get_parent() == carrier or n == wheel:
					_turning[id].append([n, n.transform])

func _find_spots() -> void:
	for pair: Array in [["eye", "mount_driver_eye"], ["engine", "mount_engine"], ["exhaust", "mount_exhaust_tip"], ["battery", "part_battery"], ["radiator", "part_radiator"],
			["dash", "part_steering_wheel"], ["plate", "mount_plate_f"]]:
		var n := find(pair[1])
		if n:
			spots[pair[0]] = here(n)
	spots.merge({"eye": Vector3(-0.36, 1.12, 0.1), "engine": Vector3(0, 0.45, -1.3), "exhaust": Vector3(0.4, 0.3, 1.75), "battery": Vector3(-0.5, 0.75, -1.35),
		"radiator": Vector3(0, 0.5, -1.65), "dash": Vector3(-0.36, 0.85, -0.45), "under": Vector3(0, 0.22, 0), "belt": Vector3(0.45, 0.5, -1.25)})
	for id: String in IDS:
		if not spots.has("wheel_" + id):
			spots["wheel_" + id] = spec.wheels[id]
	spots.body = Vector3(size.x * 0.5, 0.9, 0.2)
	spots.cabin = spots.eye

func _lids() -> void:
	for n: Node3D in model.find_children("hinge_*", "Node3D", true, false):
		var id := String(n.name).trim_prefix("hinge_")
		var d: Array = LIDS.get(id, [Vector3.RIGHT, 60.0, id.replace("_", " ")]).duplicate()
		var own: Dictionary = info.get("hinges", {}).get(id, info.get("hinges", {}).get("hinge_" + id, {}))
		if own.has("degrees"):
			d[1] = float(own.degrees)
		if own.get("axis") is Array:
			d[0] = Vector3(own.axis[0], own.axis[1], own.axis[2]).normalized()
		var shapes: Array = []
		for c: String in ["col_" + id, "col_hinge_" + id]:
			var m := find(c) as MeshInstance3D
			if m:
				var s := CollisionShape3D.new()
				s.shape = m.mesh.create_convex_shape(true, true)
				m.add_sibling(s)
				s.transform = m.transform
				m.visible = false
				shapes.append(s)
		var h := Hinge.make(n, id, d[2], d[0], deg_to_rad(d[1]), shapes)
		h.sound_open = {"hood": "hood_open", "hatch": "hood_open", "glovebox": "latch", "fuel": "latch"}.get(id, "door_open")
		h.sound_shut = {"hood": "hood_close", "hatch": "hood_close", "glovebox": "latch", "fuel": "latch"}.get(id, "door_close")
		h.moved.connect(func(x: Hinge) -> void: lid_moved.emit(x.id, x.open))
		hinges[id] = h

func is_open(id: String) -> bool:
	return hinges.has(id) and hinges[id].open

func set_open(id: String, v: bool, now := false) -> void:
	if hinges.has(id):
		hinges[id].set_open(v, now)

func shut_all(now := false) -> void:
	for id: String in hinges:
		set_open(id, false, now)

# ---------- lights and gauges ----------

func _lamps() -> void:
	for m: MeshInstance3D in model.find_children("light_*", "MeshInstance3D", true, false):
		var id := String(m.name).trim_prefix("light_")
		var kind := ""
		for k: String in ["head", "tail", "brake", "indicator", "reverse", "fog", "plate"]:
			if id.begins_with(k):
				kind = k
		if kind == "":
			continue
		var mat := StandardMaterial3D.new()
		var tint: Color = {"head": Color(1.0, 0.86, 0.62), "reverse": Color(1.0, 0.92, 0.8), "indicator": Color(1.0, 0.45, 0.05), "plate": Color(1.0, 0.9, 0.7)}.get(kind, Color(1.0, 0.06, 0.03))
		mat.albedo_color = tint * 0.6
		mat.roughness = 0.2
		mat.emission_enabled = true
		mat.emission = tint
		mat.emission_energy_multiplier = 0.0
		m.material_override = mat
		if not _glow.has(kind):
			_glow[kind] = []
		_glow[kind].append(mat)
		if kind == "head":
			var s := SpotLight3D.new()
			s.light_color = tint
			s.light_energy = 0.0
			s.spot_range = 34.0
			s.spot_angle = 32.0
			s.spot_attenuation = 1.1
			s.spot_angle_attenuation = 0.7
			s.shadow_enabled = false
			s.visible = false
			s.position = here(m) + Vector3(0, 0, -0.12)
			s.rotation.x = deg_to_rad(-3.0)
			add_child(s)
			_beams.append(s)

func lamp(kind: String, energy: float) -> void:
	for m: StandardMaterial3D in _glow.get(kind, []):
		m.emission_energy_multiplier = energy

func set_lights(on: bool) -> void:
	lit = on
	lamp("head", 9.0 if on else 0.0)
	lamp("tail", 1.6 if on else 0.0)
	lamp("plate", 1.0 if on else 0.0)
	for s in _beams:
		s.visible = on
		s.light_energy = 7.0 if on else 0.0

func _needle_nodes() -> void:
	for k: String in ["speed", "temp", "fuel", "rpm"]:
		var n := find("needle_" + k)
		if n:
			_needles[k] = [n, n.transform]

func _needle(k: String, share: float) -> void:
	if _needles.has(k):
		var sweep: Array = info.get("needles", {}).get(k, [0.0, -240.0 if k in ["speed", "rpm"] else -90.0])
		_needles[k][0].transform = _needles[k][1] * Transform3D(Basis(Vector3.BACK, deg_to_rad(lerpf(sweep[0], sweep[1], clampf(share, 0.0, 1.0)))), Vector3.ZERO)

# ---------- the engine ----------

## Only built when somebody will look at it: a car across the road does not need 160 bolts.
func add_engine() -> void:
	if engine:
		return
	var id: String = SimModels.MODELS.get(car.get("model", STAND_IN), {}).get("engine", "i4")
	var d := Assembly.load_data(ENGINES % id)
	if d.is_empty():
		d = Assembly.load_data(ENGINES % "i4")
	if d.is_empty():
		return
	asm = Assembly.restore(d, extra.mech) if extra.get("mech") is Dictionary and not extra.mech.is_empty() else Assembly.create(d, car)
	asm.set_faults(car.get("signs", {}).keys())
	var m := AssemblyView.load_model(d)
	if m == null:
		return
	engine = AssemblyView.new()
	engine.name = "Engine"
	add_child(engine)
	engine.position = spots.engine
	_engine_home = spots.engine
	engine.bind(m, asm)

func remember() -> Dictionary:
	if asm:
		extra.mech = asm.to_dict()
	if surface:
		extra.paint = surface.save()
	return extra

# ---------- running ----------

func start_engine() -> void:
	super()
	var s := signs()
	smoke("white" if "whiteSmoke" in s else "blue" if "blueSmoke" in s else "black" if "blackSmoke" in s else "")
	_shiver = 1.0 if "roughIdle" in s else 0.25
	_voice(true)

func stop_engine() -> void:
	super()
	smoke("")
	_shiver = 0.0
	_voice(false)

func _voice(on: bool) -> void:
	const PATH := "res://audio/engine_voice.gd"
	if voice == null:
		if not on or not ResourceLoader.exists(PATH):
			return
		voice = (load(PATH) as GDScript).new()
		voice.set("layout", SimModels.MODELS.get(car.get("model", STAND_IN), {}).get("engine", "i4"))
		add_child(voice)
		(voice as Node3D).position = spots.engine
	voice.set("faults", signs())
	if on and voice.has_method("start"):
		voice.call("start")
	elif not on and voice.has_method("stop"):
		voice.call("stop")

const SMOKE := {"white": Color(0.93, 0.95, 0.96, 0.5), "blue": Color(0.62, 0.68, 0.8, 0.5), "black": Color(0.09, 0.09, 0.09, 0.6)}

func smoke(kind: String) -> void:
	smoke_kind = kind
	if _smoke == null:
		if kind == "":
			return
		_smoke = GPUParticles3D.new()
		_smoke.amount = 70
		_smoke.lifetime = 2.6
		_smoke.local_coords = false
		_smoke.visibility_aabb = AABB(Vector3(-3, -1, -2), Vector3(6, 5, 8))
		_smoke.position = spots.exhaust
		var p := ParticleProcessMaterial.new()
		p.direction = Vector3(0, 0.12, 1)
		p.spread = 9.0
		p.initial_velocity_min = 0.7
		p.initial_velocity_max = 1.5
		p.gravity = Vector3(0.12, 0.42, 0)
		p.damping_min = 0.5
		p.damping_max = 0.9
		p.angle_min = 0
		p.angle_max = 360
		p.scale_min = 0.7
		p.scale_max = 1.3
		var grow := Curve.new()
		grow.add_point(Vector2(0, 0.12))
		grow.add_point(Vector2(1, 1.0))
		var gt := CurveTexture.new()
		gt.curve = grow
		p.scale_curve = gt
		var fade := Gradient.new()
		fade.set_color(0, Color(1, 1, 1, 0.0))
		fade.add_point(0.08, Color(1, 1, 1, 1))
		fade.set_color(fade.get_point_count() - 1, Color(1, 1, 1, 0))
		var ft := GradientTexture1D.new()
		ft.gradient = fade
		p.color_ramp = ft
		_smoke.process_material = p
		var q := QuadMesh.new()
		q.size = Vector2(0.75, 0.75)
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_PER_VERTEX
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.vertex_color_use_as_albedo = true
		m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
		m.proximity_fade_enabled = true
		m.proximity_fade_distance = 0.25
		m.albedo_texture = _puff()
		q.material = m
		_smoke.draw_pass_1 = q
		add_child(_smoke)
	_smoke.emitting = kind != ""
	if kind != "":
		((_smoke.draw_pass_1 as QuadMesh).material as StandardMaterial3D).albedo_color = SMOKE[kind]

static var _puff_tex: Texture2D
static func _puff() -> Texture2D:
	if _puff_tex == null:
		var n := FastNoiseLite.new()
		n.frequency = 0.035
		n.fractal_octaves = 4
		var im := Image.create(128, 128, false, Image.FORMAT_RGBA8)
		for y in 128:
			for x in 128:
				var r := Vector2(x - 63.5, y - 63.5).length() / 64.0
				var a := clampf((1.0 - r) * 1.5, 0.0, 1.0) * clampf(0.55 + n.get_noise_2d(x, y) * 1.1, 0.0, 1.0)
				im.set_pixel(x, y, Color(1, 1, 1, a * a))
		im.generate_mipmaps()
		_puff_tex = ImageTexture.create_from_image(im)
	return _puff_tex

func _process(dt: float) -> void:
	_clockwork += dt
	if engine_on or rpm > 5.0:
		if engine and _shiver > 0.0:
			var a := _shiver * 0.0016 * clampf(1.6 - rpm / 3000.0, 0.25, 1.4)
			engine.position = _engine_home + Vector3(sin(_clockwork * 61.0), sin(_clockwork * 47.0) * 0.6, 0) * a
		if _smoke:
			_smoke.speed_scale = clampf(0.7 + rpm / 3500.0, 0.7, 2.0)
			_smoke.amount_ratio = clampf(0.35 + rpm / 4500.0, 0.3, 1.0)
	_needle("speed", absf(speed) * 3.6 / 180.0)
	_needle("rpm", rpm / 7000.0)
	_needle("temp", temp)
	_needle("fuel", 0.4 if engine_on else 0.0)
	if voice:
		voice.set("rpm", rpm)
		voice.set("load", effort)
	lamp("brake", 5.0 if brake > 0.05 else 0.0)
	lamp("reverse", 3.0 if gear < 0 else 0.0)

## Wheels: the carrier goes up, down and round the corner; what is bolted to the hub also spins.
func _show(id: String, dt: float) -> void:
	var w: Dictionary = wheels[id]
	w.turn = fmod(w.turn + w.spin * dt, TAU)
	var n: Node3D = w.node
	if n == null:
		return
	n.position = w.pos + Vector3.UP * (w.press - spec.travel * 0.5)
	if id.begins_with("f"):
		n.basis = Basis(Vector3.UP, -_steer * deg_to_rad(spec.steer))
	var spin := Basis(Vector3.RIGHT, -w.turn)
	for pair: Array in _turning.get(id, []):
		var home: Transform3D = pair[1]
		(pair[0] as Node3D).transform = Transform3D(spin * home.basis, spin * home.origin)

# ---------- what your eyes are on ----------

## Which part of the car a point on it belongs to: engine, wheel_fl.., under, cabin, body.
func zone_at(p: Vector3, eye := Vector3.INF) -> String:
	var l := to_local(p)
	for id: String in IDS:
		if l.distance_to(spots["wheel_" + id]) < spec.radius + 0.1:
			return "wheel_" + id
	if l.y < 0.32 and eye.is_finite() and to_local(eye).y < 1.15:
		return "under"
	if is_open("door_l") and l.x < 0.45 and absf(l.x) < size.x * 0.44 and l.y > 0.2 and absf(l.z - spots.eye.z) < 0.85:
		return "cabin"
	if is_open("hood") and Vector2(l.x, l.z).distance_to(Vector2(spots.engine.x, spots.engine.z)) < 0.75:
		return "engine"
	return "body"

func prompt(player: Node) -> Dictionary:
	var z := zone_at(player.ray.get_collision_point(), player.cam.global_position)
	return ask.call(self, z) if ask.is_valid() else {"blocked": " "}

func interact(player: Node) -> void:
	if act.is_valid():
		act.call(self, zone_at(player.ray.get_collision_point(), player.cam.global_position))

func at_spot(s: String) -> Vector3:
	return to_global(spots.get(s, Vector3(0, 0.8, 0)))
