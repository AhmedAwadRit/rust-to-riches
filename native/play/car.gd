class_name Car
extends CarBody
## One car standing in the world: its body and what opens, its engine with real bolts, its paint, its lights and its sound.
## It shows the dictionary the rules gave it and never changes the rules. `extra` is what only this version of the game remembers: bolts and paint.

signal lid_moved(id: String, open: bool)

const MODELS := "res://assets/vehicles/%s.glb"
const DATA := "res://vehicles/data/%s.json"
const ENGINES := "res://mech/data/engines/%s.json"
const BURIED := "res://mech/data/buried/%s.json"
const ENGINE_DRESS := "res://assets/engines/%s.glb"
const STAND_IN := "pico"
const SMALL := 2               ## render layer of what the bodywork shades anyway. Only the work light draws its shadows
## name: [axis, degrees, label]. Overruled by the car's data file.
const LIDS := {
	"hood": [Vector3.RIGHT, 58.0, "hood"], "hatch": [Vector3.RIGHT, -82.0, "hatch"], "trunk": [Vector3.RIGHT, -70.0, "trunk"], "door_l": [Vector3.UP, -66.0, "driver's door"],
	"door_r": [Vector3.UP, 66.0, "passenger door"], "door_rl": [Vector3.UP, -66.0, "rear door"], "door_rr": [Vector3.UP, 66.0, "rear door"],
	"engine": [Vector3.RIGHT, -70.0, "engine lid"], "tailgate": [Vector3.RIGHT, 88.0, "tailgate"],
	"glovebox": [Vector3.RIGHT, 60.0, "glovebox"], "fuel": [Vector3.UP, 95.0, "fuel flap"],
}

var car := {}
var extra := {}
var info := {}
var stand_in := false          ## this model has no body of its own yet and borrows one
var model: Node3D
var surface: BodySurface
var shade: MeshInstance3D  ## only with OpenGL, see CarShade
var asm: Assembly
var engine: AssemblyView       ## every part you can take off, engine and chassis
var engine_model: Node3D
var blankets: Array[Blanket] = []
var working := false           ## your hands are on it: the blankets are out
var from_below := false        ## somebody is looking at it from underneath
var visible_signs := VisibleSigns.new(self) ## sludge under the oil cap, low coolant, fresh oil on the engine
var ask := Callable()          ## (car, zone) -> Dictionary for the prompt. Set by whoever runs this place
var act := Callable()          ## (car, zone): you pressed the key there
var hinges := {}
var spots := {}                ## name: place in the car's own space
var size := Vector3(1.55, 1.42, 3.64)
var lit := false
var _warn := {}                    ## warning lamp of the dash: [its material, lit now]
var _bulb_check := 0.0             ## seconds left in which all of them burn, to show that they can
var _lids_of_lamps: Array = []     ## pop-up head lamps: [node, how it lies shut, axis, degrees, seconds to rise]
var _lamps_up := 0.0
var voice: Node
var smoke_kind := ""
var _smoke: GPUParticles3D
var _steam: GPUParticles3D
var _leaks: Array[Node] = []
var _beams: Array[SpotLight3D] = []
var _glow := {}
var _needles := {}
var _shiver := 0.0
var _engine_home := Vector3.ZERO
var engine_turn := Basis.IDENTITY  ## how the engine lies in the car: across as it was drawn, or a quarter turn for one that lies lengthwise
var _clockwork := 0.0
var _veiled := {}
var _engine_ids := {}
var _seen_now := {}
const FAR := "res://assets/vehicles/%s_far.glb"
const FAR_FROM := 14.0         ## meters
var _far_body: Array[Node] = []
var _far_shade := true
var _turning := {}             ## wheel id: [[node, its basis at rest]]

## The big files a car of this model needs, body and engine. Whoever loads them ahead of time saves the picture a standstill of two seconds.
static func files(model_: String) -> Array[String]:
	var out: Array[String] = []
	var body := MODELS % (model_ if ResourceLoader.exists(MODELS % model_) else STAND_IN)
	var works: String = engine_data(model_).get("model", "")
	for p: String in [body, works]:
		if p != "" and ResourceLoader.exists(p):
			out.append(p)
	return out

static func engine_data(model_: String) -> Dictionary:
	var d := Assembly.load_data(ENGINES % SimModels.MODELS.get(model_, {}).get("engine", "i4"))
	return d if not d.is_empty() and ResourceLoader.exists(d.get("model", "")) else Assembly.load_data(ENGINES % "i4") # not built yet: the four-cylinder fits everywhere

static func make(car_: Dictionary, extra_ := {}) -> Car:
	var c := Car.new()
	c.car = car_
	c.extra = extra_
	c.name = "Car_%s" % String(car_.get("id", "x")).validate_node_name()
	c._build()
	return c

func _build() -> void:
	add_to_group("cars") # the weather wets them
	var id: String = car.get("model", STAND_IN)
	stand_in = not ResourceLoader.exists(MODELS % id)
	if stand_in:
		id = STAND_IN
	info = Assembly.load_data(DATA % id)
	if info.get("size") is Array:
		size = Vector3(info.size[0], info.size[1], info.size[2])
	model = (load(MODELS % id) as PackedScene).instantiate() if ResourceLoader.exists(MODELS % id) else BenchMesh.car()
	add_child(model)
	CarMaterials.dress(model)
	_plates()
	_shapes()
	_find_wheels()
	_find_spots()
	_lids()
	_lamps()
	_needle_nodes()
	_far()
	_tidy()
	setup(_spec())
	_wheels_to_reach()
	set_condition(signs(), int(car.get("seed", 1)))
	var o := {"key": id}
	if extra.get("small_maps", false):
		o.size = 512
	if extra.get("paint") is Dictionary:
		o.saved = extra.paint
	surface = BodySurface.dress(model, car, o)
	if surface: # what you wash, grind and paint is what a buyer pays for
		surface.measured.connect(func(m: Dictionary) -> void: car.body.metrics = m)
	_light_body(id)
	if Settings.plain():
		shade = CarShade.under(self)
		add_child(shade)
	Interact.mark(self, "car", title(), "Look over")
	park(true)

## Year, make and name as people say it.
func title() -> String:
	return SimModels.label(car) if car.has("model") else "Car"

func signs() -> Array:
	return SimCar.active_symptoms(car) if car.has("signs") else []

func set_condition(list: Array, seed_value: int) -> void:
	super(list, seed_value)
	visible_signs.follow()

func _spec() -> Dictionary:
	var s := {}
	for k: String in info.get("drive", {}):
		var v: Variant = info.drive[k]
		s[k] = Vector3(v[0], v[1], v[2]) if k == "com" and v is Array else v
	s.merge(DriveNumbers.of(car.get("model", STAND_IN), stand_in), true)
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
		c.shape = Shapes.hull(m.mesh)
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

const PLATE := "0123456789ABCDEFGHKLMNPRSTVXYZ"

## Two letters, four figures, one letter. It belongs to the car, so the same car has it again in the paper, at the seller's and in your bay.
static func plate_of(seed_: int) -> String:
	var r := SimRng.make(seed_ + 4186)
	var out := ""
	for i in 7:
		out += PLATE[r.whole(10, 29) if i in [0, 1, 6] else r.whole(0, 9)]
	return out.insert(2, " ").insert(7, " ")

func _plates() -> void:
	var t := plate_of(int(car.get("seed", 1)))
	var n := PackedInt32Array()
	for ch in t.replace(" ", ""):
		n.append(PLATE.find(ch))
	n.insert(2, 30)
	n = n.slice(0, 8)
	var m: ShaderMaterial
	for mi: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		for i in mi.mesh.get_surface_count():
			var was := mi.mesh.surface_get_material(i)
			if was and was.resource_name == "plate":
				if m == null:
					m = ShaderMaterial.new()
					m.shader = preload("res://vehicles/plate.gdshader")
					m.set_shader_parameter("blank", preload("res://assets/vehicles/plate_blank.png"))
					m.set_shader_parameter("glyphs", preload("res://assets/vehicles/plate_glyphs.png"))
					m.set_shader_parameter("letters", n)
					m.set_shader_parameter("dirt", clampf(float(car.get("body", {}).get("dirt", 0.3)), 0.1, 0.8))
				mi.set_surface_override_material(i, m)

func _find_spots() -> void:
	for pair: Array in [["eye", "mount_driver_eye"], ["engine", "mount_engine"], ["exhaust", "mount_exhaust_tip"], ["battery", "part_battery"], ["radiator", "part_radiator"],
			["dash", "part_steering_wheel"], ["plate", "mount_plate_f"]]:
		var n := find(pair[1])
		if n:
			spots[pair[0]] = here(n)
			if pair[0] == "engine":
				engine_turn = _to_model(n).basis.orthonormalized()
	spots.merge({"eye": Vector3(-0.36, 1.12, 0.1), "engine": Vector3(0, 0.45, -1.3), "exhaust": Vector3(0.4, 0.3, 1.75), "battery": Vector3(-0.5, 0.75, -1.35),
		"radiator": Vector3(0, 0.5, -1.65), "dash": Vector3(-0.36, 0.85, -0.45), "under": Vector3(0, 0.22, 0)})
	for id: String in IDS:
		if not spots.has("wheel_" + id):
			spots["wheel_" + id] = spec.wheels[id]
	spots.body = Vector3(size.x * 0.5, 0.9, 0.2)
	spots.cabin = spots.eye

## Something for the eyes to rest on where the wheels are. The body has holes there, and whoever looked straight at a wheel looked through it at the road.
func _wheels_to_reach() -> void:
	var b := StaticBody3D.new()
	b.name = "Wheels"
	b.collision_layer = 0b10 # only hands find it: nothing drives or walks into it
	b.collision_mask = 0
	for id: String in IDS:
		var c := CollisionShape3D.new()
		var s := CylinderShape3D.new()
		s.radius = spec.radius
		s.height = 0.18
		c.shape = s
		c.transform = Transform3D(Basis(Vector3.BACK, PI / 2), spots["wheel_" + id])
		b.add_child(c)
	add_child(b)

func _lids() -> void:
	for n: Node3D in model.find_children("hinge_*", "Node3D", true, false):
		if String(n.name) in info.get("lamps_up", {}).get("nodes", []):
			continue # its own motor moves it, not your hand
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
				s.shape = Shapes.hull(m.mesh)
				m.add_sibling(s)
				s.transform = m.transform
				m.visible = false
				shapes.append(s)
		var h := Hinge.make(n, id, d[2], d[0], deg_to_rad(d[1]), shapes)
		h.sound_open = {"hood": "hood_open", "hatch": "hatch_open", "trunk": "hood_open", "engine": "hood_open", "tailgate": "hatch_open", "glovebox": "latch", "fuel": "latch"}.get(id, "door_open")
		h.sound_shut = {"hood": "hood_close", "hatch": "hatch_close", "trunk": "hood_close", "engine": "hood_close", "tailgate": "hatch_close", "glovebox": "latch", "fuel": "latch"}.get(id, "door_close")
		h.moved.connect(func(x: Hinge) -> void:
			if x.open and x.id == engine_lid(): # nobody may look into an empty bay
				add_engine()
			lid_moved.emit(x.id, x.open))
		hinges[id] = h
	var tops: Array = []
	for k: String in ["up", "down"]:
		var list: Array[Node3D] = []
		for id: String in info.get("soft_top", {}).get(k, []):
			var n := find(id)
			if n:
				list.append(n)
		tops.append(list)
	if tops[0] and tops[1]:
		hinges.top = SoftTop.build(tops[0], tops[1])
		hinges.top.moved.connect(func(x: Hinge) -> void: lid_moved.emit(x.id, x.open))

## The lid over the engine. In most cars that is the hood; two of them carry the engine at the back.
func engine_lid() -> String:
	return info.get("engine_lid", "hood")

func is_open(id: String) -> bool:
	return hinges.has(id) and hinges[id].open

func set_open(id: String, v: bool, now := false) -> void:
	if hinges.has(id):
		hinges[id].set_open(v, now)

## Opens what is over this part and over all that comes off before it, or over the engine. Nobody works through a shut hood, and what is under one is not
## even drawn (see _tidy). On a car with its engine in the back the wiring loom begins at the battery, under the other lid.
func open_for(part := "", now := false) -> void:
	for l in _lids_over(part):
		if not is_open(l):
			set_open(l, true, now)

## Is something shut that `open_for` would open?
func shut_over(part := "") -> bool:
	return _lids_over(part).any(func(l: String) -> bool: return not is_open(l))

func _lids_over(part: String) -> Array[String]:
	var out: Array[String] = []
	for q: String in asm.path_to(part) if asm and asm.parts.has(part) else [""]:
		var lids: Array = []
		match asm.parts[q].get("where", "bay") if q else "bay":
			"bay", "stand": lids = [engine_lid()]
			"boot": lids = ["hood", "hatch", "trunk"].filter(func(l: String) -> bool: return l != engine_lid())
			"cabin": lids = ["door_l", "door_r"]
		lids.append_array(_lids_over_bolts(q))
		for l: String in lids:
			if hinges.has(l) and not l in out:
				out.append(l)
	return out

## A strut belongs to the wheel, but its upper bolts are under the hood.
func _lids_over_bolts(part: String) -> Array:
	var out := []
	if part == "" or engine == null:
		return out
	for fid: String in asm.ps(part).fasteners:
		if not engine.bolt_nodes.has(fid):
			continue
		var seat := global_transform.affine_inverse() * engine.seat_of(fid)
		if seat.basis.y.normalized().y < 0.5:
			continue
		for l: String in ["hood", "hatch", "trunk", "engine"]:
			if hinges.has(l) and not l in out:
				var b: AABB = hinges[l].shut_box(self)
				if Rect2(b.position.x, b.position.z, b.size.x, b.size.z).has_point(Vector2(seat.origin.x, seat.origin.z)) and seat.origin.y > b.position.y - 0.25 and seat.origin.y < b.end.y:
					out.append(l)
	return out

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
		var tint: Color = {"head": Color(1.0, 0.86, 0.62), "reverse": Color(1.0, 0.92, 0.8), "indicator": Color(1.0, 0.45, 0.05), "plate": Color(1.0, 0.9, 0.7)}.get(kind, Color(1.0, 0.06, 0.03))
		if not _glow.has(kind):
			_glow[kind] = []
		var bulbs := _glowing(m, tint)
		_glow[kind].append_array(bulbs)
		if kind == "indicator":           # each side blinks for itself: "indicator_l", "indicator_r"
			var side := "indicator_" + id.right(1)
			if not _glow.has(side):
				_glow[side] = []
			_glow[side].append_array(bulbs)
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

## The little lamps of the dash, once somebody will read them. Off, they are dark plastic: only the bulb behind gives them their color.
func _warn_lamps() -> void:
	if not _warn.is_empty():
		return
	for id: String in ["oil", "battery", "temp", "brake", "high_beam", "indicator"]:
		var m := find("light_warn_" + id) as MeshInstance3D
		if m == null or not m.get_active_material(0) is BaseMaterial3D:
			continue
		var mat: BaseMaterial3D = m.get_active_material(0).duplicate()
		var c := mat.albedo_color
		mat.albedo_color = c.darkened(0.72)
		mat.emission_enabled = true
		mat.emission = (c / maxf(c.r, maxf(c.g, c.b))).lerp(Color.WHITE, 0.08)
		mat.emission_energy_multiplier = 0.0
		m.set_surface_override_material(0, mat)
		_warn[id] = [mat, false]

func _read_out(dt: float) -> void:
	_bulb_check = maxf(_bulb_check - dt, 0.0)
	var on := {"oil": _bulb_check > 0.0, "battery": _bulb_check > 0.0 or (engine_on and "batteryLight" in signs()), "temp": engine_on and temp > 0.86,
		"brake": _bulb_check > 0.0 or (engine_on and handbrake > 0.05), "high_beam": lit}
	for id: String in _warn:
		var w: Array = _warn[id]
		if id != "indicator" and w[1] != on.get(id, false): # that one belongs to play/seat_controls.gd
			w[1] = not w[1]
			w[0].emission_energy_multiplier = 2.2 if w[1] else 0.0

## One of them by hand, as bright as you like.
func dash_lamp(id: String, energy: float) -> void:
	if _warn.has(id):
		_warn[id][0].emission_energy_multiplier = energy
		_warn[id][1] = energy > 0.5

## Which of them burn: for tests, and for whoever sits there and reads them.
func warnings() -> Array:
	return _warn.keys().filter(func(id: String) -> bool: return _warn[id][1])

## Every surface keeps its own look and only learns to glow: the bulb most, the reflector round it a little. Lenses have a shader that does it.
func _glowing(m: MeshInstance3D, tint: Color) -> Array:
	var out: Array = []
	for i in m.mesh.get_surface_count():
		var was := m.get_active_material(i)
		if was is ShaderMaterial:
			out.append([m, 1.0])
		elif was is BaseMaterial3D:
			var mat: BaseMaterial3D = was.duplicate()
			mat.emission_enabled = true
			mat.emission = tint
			mat.emission_energy_multiplier = 0.0
			m.set_surface_override_material(i, mat)
			out.append([mat, 1.0 if "bulb" in was.resource_name or "lens" in was.resource_name else 0.12])
	return out

func lamp(kind: String, energy: float) -> void:
	for g: Array in _glow.get(kind, []):
		if g[0] is MeshInstance3D:
			CarMaterials.tell(g[0], {"lit": energy * 0.5})
		else:
			g[0].emission_energy_multiplier = energy * g[1]

func set_lights(on: bool) -> void:
	lit = on
	lamp("head", 9.0 if on else 0.0)
	lamp("tail", 1.6 if on else 0.0)
	lamp("plate", 1.0 if on else 0.0)
	for s in _beams:
		s.visible = on
		s.light_energy = 7.0 if on else 0.0
	if _lids_of_lamps.is_empty():
		_find_lamp_lids()

## Head lamps that hide until they are switched on. One motor is always a little lazier than the other, as on every old car.
func _find_lamp_lids() -> void:
	var up: Dictionary = info.get("lamps_up", {})
	var a: Array = up.get("axis", [1, 0, 0])
	for id: String in up.get("nodes", []):
		var n := find(id)
		if n:
			_lids_of_lamps.append([n, n.transform, Vector3(a[0], a[1], a[2]).normalized(), float(up.get("degrees", -48.0)), 0.7 + 0.35 * float(_lids_of_lamps.size() == int(car.get("seed", 1)) % 2)])

func _raise_lamps(dt: float) -> void:
	var goal := 1.6 if lit else 0.0 # in seconds of motor: enough for the lazy one
	if _lamps_up == goal:
		return
	_lamps_up = move_toward(_lamps_up, goal, dt)
	for l: Array in _lids_of_lamps:
		l[0].transform = l[1] * Transform3D(Basis(l[2], deg_to_rad(l[3] * smoothstep(0.0, 1.0, _lamps_up / l[4]))), Vector3.ZERO)

func _needle_nodes() -> void:
	for k: String in ["speed", "temp", "fuel", "rpm"]:
		var n := find("needle_" + k)
		if n:
			_needles[k] = [n, n.transform]
			for m in Hinge.meshes_of(n):
				m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF # they tremble with the engine, see _cloud

func _needle(k: String, share: float) -> void:
	if _needles.has(k):
		var sweep: Array = info.get("needles", {}).get(k, [0.0, -240.0 if k in ["speed", "rpm"] else -90.0])
		_needles[k][0].transform = _needles[k][1] * Transform3D(Basis(Vector3.BACK, deg_to_rad(lerpf(sweep[0], sweep[1], clampf(share, 0.0, 1.0)))), Vector3.ZERO)

# ---------- the engine ----------

## Only built when somebody will look at it: a car across the road does not need 160 bolts.
func add_engine() -> void:
	if engine:
		return
	var d := engine_data(car.get("model", STAND_IN))
	if d.is_empty():
		return
	engine_model = AssemblyView.load_model(d)
	if engine_model == null:
		return
	var without: Array = info.get("engine_without", []) # part ids this car's engine does not have
	for id_: String in without:
		for n: Node in engine_model.find_children("part_" + id_, "", true, false) + engine_model.find_children("bolt_" + id_ + "_*", "", true, false):
			n.get_parent().remove_child(n)
			n.queue_free()
	d = Assembly.leave_out(d, without)
	for p: Dictionary in d.parts:
		_engine_ids[p.id] = true
	var dress: String = info.get("engine_dress", "")
	if dress != "" and ResourceLoader.exists(ENGINE_DRESS % dress):
		_dress_engine(dress)
		d.buried = Assembly.load_data(BURIED % dress)
	else:
		d.buried = Assembly.load_data(BURIED % d.id)
	d = Assembly.merge([d, _chassis()])
	asm = Assembly.restore(d, extra.mech) if extra.get("mech") is Dictionary and not extra.mech.is_empty() else Assembly.create(d, car)
	asm.set_faults(car.get("signs", {}).keys())
	model.add_child(engine_model)
	engine_model.transform = Transform3D(engine_turn, spots.engine - here(model))
	_engine_home = engine_model.position
	CarMaterials.dress(engine_model)
	_only_near(engine_model, 9.0)
	engine = AssemblyView.new()
	engine.name = "Works"
	add_child(engine)
	var lids: Array = []
	for h: String in hinges:
		lids.append(hinges[h].node)
	engine.zone = "bay"
	engine.hull = AABB(Vector3(-size.x * 0.5, 0, -size.z * 0.5), size)
	for p: String in asm.part_ids:
		if asm.parts[p].get("where", "bay") != "wheel":
			engine.drawn_on[p] = SMALL
	_lay_blankets()
	engine.bind(model, asm, lids)
	_show_blankets()
	_tidy()
	visible_signs.follow()

## The same engine with a few parts of another shape, as this maker built it. Same bolts, same places.
func _dress_engine(dress: String) -> void:
	var other: Node = (load(ENGINE_DRESS % dress) as PackedScene).instantiate()
	for n: MeshInstance3D in other.find_children("part_*", "MeshInstance3D", true, false):
		var old := engine_model.find_child(n.name, true, false) as MeshInstance3D
		if old:
			old.mesh = n.mesh
			old.transform = n.transform
	other.free()

## Two blankets on the floor, one at each front wheel, for what comes off. They stay where they are when the car goes up.
func _lay_blankets() -> void:
	for side: float in [1.0, -1.0]:
		var b := Blanket.new()
		add_child(b)
		b.position = Vector3(side * (size.x * 0.5 + 0.78), 0.012, -size.z * 0.5 + 0.55)
		b.visible = false
		engine.add_bench(b, Blanket.SIZE)
		blankets.append(b)
		if engine.tray == null:
			engine.tray = b.tray
	engine.part_moved.connect(func(_id: String, _to: String) -> void: _show_blankets())

func _show_blankets() -> void:
	for b in blankets:
		b.visible = working or b.get_children().any(func(n: Node) -> bool: return String(n.name).begins_with("part_"))

func at_work(on: bool) -> void:
	working = on
	if on and String(asm.state.get("raised", "")) == "":
		for i in blankets.size():
			var side := 1.0 - 2.0 * i
			blankets[i].top_level = true
			blankets[i].global_transform = global_transform * Transform3D(Basis.IDENTITY, Vector3(side * (size.x * 0.5 + 0.78), 0.012, -size.z * 0.5 + 0.55))
	_show_blankets()

## Wheels, brakes, springs, seats: the parts the car itself is made of. A bolt nobody modeled is a bolt nobody has to turn.
func _chassis() -> Dictionary:
	var out := {"parts": [], "cure_any": info.get("cure_any", [])}
	if stand_in and info.get("id", STAND_IN) != STAND_IN:
		return out
	for p: Dictionary in info.get("parts", []):
		if find("part_" + p.id) == null:
			continue
		var mine := p.duplicate(true)
		mine.fasteners = p.get("fasteners", []).filter(func(f: Dictionary) -> bool: return find("bolt_" + f.id) != null)
		out.parts.append(mine)
	return out

# ---------- what nobody can see ----------

## Things behind closed metal are not drawn: under the hood, in the trunk, behind the wheels. Raised on stands or looked at from below, they are.
func _tidy() -> void:
	var lists: Dictionary = info.get("hide_when", {})
	var below: bool = from_below or (asm != null and (String(asm.state.get("raised", "")) != "" or asm.state.get("engine_out", false)))
	var now := {"engine_there": engine_model != null}
	var over := engine_lid()
	for l: String in ["hood", "hatch", "trunk", "engine"]:
		now[l] = _ajar(l) or (below and l == over)
	if now == _seen_now:
		return
	_seen_now = now
	for l: String in ["hood", "hatch", "trunk", "engine"]:
		if lists.has(l + "_shut"):
			_veil(lists[l + "_shut"], not now[l])
	if engine:
		engine.veil(not now[over], _engine_ids)

func _ajar(id: String) -> bool:
	return not hinges.has(id) or hinges[id].open or hinges[id].at > 0.01

func _veil(names: Array, hidden: bool) -> void:
	for n: String in names:
		if not _veiled.has(n):
			_veiled[n] = model.find_children(n, "Node3D", true, false)
		for x: Variant in _veiled[n]:
			if not is_instance_valid(x):
				continue
			for m: Node in [x] + (x as Node).find_children("*", "GeometryInstance3D", true, false):
				if m is GeometryInstance3D:
					m.layers = 0 if hidden else SMALL if String(n).begins_with("part_") else 1

const UNSEEN := ["bolt_", "door_latch", "trim_bay", "body_bay", "body_lines", "body_strikers", "lamp_", "light_", "badge_", "plate_", "cap_", "handle_"] ## from the driver's seat
var _put_away: Array = []          ## what is not drawn while you sit inside: [mesh, its range before]

## While you sit inside, all that no window shows you is not drawn: brakes, bolts, pipes, tail lamps. That was half of what a car costs.
func from_seat(on: bool) -> void:
	for p: Array in _put_away:
		if is_instance_valid(p[0]):
			p[0].visibility_range_begin = p[1]
	_put_away.clear()
	if not on:
		return
	var bay_shut := not _ajar(engine_lid())
	var places := {}
	for p: Dictionary in info.get("parts", []):
		places[p.id] = p.get("where", "bay")
	if asm:
		for id: String in asm.parts:
			places[id] = asm.parts[id].get("where", "bay")
	for m: Node in model.find_children("*", "GeometryInstance3D", true, false):
		var hide := false
		var n := m
		while n and n != model:
			var id := String(n.name)
			if id.begins_with("light_warn") or id.begins_with("light_dome") or id.begins_with("part_wheel"):
				hide = false
				break
			if id.begins_with("part_"):
				var where: String = places.get(id.trim_prefix("part_"), "")
				hide = hide or where in ["under", "wheel"] or (where == "bay" and bay_shut)
			hide = hide or (UNSEEN.any(func(u: String) -> bool: return id.begins_with(u)) and (bay_shut or not id.ends_with("_bay")))
			n = n.get_parent()
		if hide:
			_put_away.append([m, m.visibility_range_begin])
			m.visibility_range_begin = 4.0

## Small things stop being drawn a few steps away.
func _far() -> void:
	for n: String in info.get("hide_when", {}).get("far", []):
		for x: Node in model.find_children(n, "Node3D", true, false):
			for m: Node in [x] + x.find_children("*", "GeometryInstance3D", true, false):
				if m is GeometryInstance3D:
					m.visibility_range_end = 9.0
					m.visibility_range_end_margin = 1.0

static func _only_near(n: Node, end: float) -> void:
	for m: Node in n.find_children("*", "GeometryInstance3D", true, false):
		var g := m as GeometryInstance3D
		if g.visibility_range_end == 0.0 or g.visibility_range_end > end:
			g.visibility_range_end = end
			g.visibility_range_end_margin = 1.0

## From across the road a car is two surfaces instead of a hundred. The far body wears the same paint, so rust and color stay what they are.
func _light_body(id: String) -> void:
	var path := FAR % id
	if not ResourceLoader.exists(path) or surface == null:
		return
	var far := (load(path) as PackedScene).instantiate() as Node3D
	var bodies := far.find_children("*", "MeshInstance3D", true, false)
	if bodies.is_empty():
		far.free()
		return
	_only_near(model, FAR_FROM * 1.5) # the far body says when, this is only the end for what has moved out of the car
	_far_body = bodies
	far.name = "far"
	model.add_child(far)
	for m: MeshInstance3D in bodies:
		m.visibility_range_begin = FAR_FROM
		m.visibility_range_begin_margin = 1.0
		m.set_surface_override_material(0, surface.material)
	# Each part goes by its own distance: at 14 m the rear of a car was gone while the front still stood there. Now all of them wait for the far body.
	for n: Node in model.get_children():
		if n is Node3D and n != far:
			n.visibility_parent = n.get_path_to(bodies[0])

## A body too far away to be drawn still throws its shadow. Its windows are painted on, so up close it kept every lamp and the sun out of the cabin.
func _shade_of_far() -> void:
	var eye := get_viewport().get_camera_3d()
	var on := eye != null and eye.global_position.distance_to((_far_body[0] as Node3D).global_position) > FAR_FROM
	if on == _far_shade:
		return
	_far_shade = on
	for m: MeshInstance3D in _far_body:
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if on else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

## `only_new`: leaves the paint out if nobody touched it. Reading it back from the graphics card takes a moment.
func remember(only_new := false) -> Dictionary:
	if asm:
		extra.mech = asm.to_dict()
	if surface and (surface.unsaved or not only_new):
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

## Turns the key. The starter runs, and after this many seconds the engine fires, if it is going to.
func crank(catches := true) -> float:
	_make_voice()
	_warn_lamps()
	var takes: float = voice.start(catches) if voice else 1.9 if "slowCrank" in signs() else 0.75
	_bulb_check = takes + 0.7
	return takes

## Was anything left undone on it? Cheap to ask: a car that was saved in pieces has no engine to look at until somebody needs it.
func left_open() -> bool:
	var m: Dictionary = asm.state if asm else extra.get("mech", {}) if extra.get("mech") is Dictionary else {}
	return m.get("engine_out", false) or m.get("raised", "") != "" or m.get("fluids", {}).values().any(func(x: float) -> bool: return x < 0.5) \
		or m.get("parts", {}).values().any(func(s: Dictionary) -> bool: return not s.get("on", true))

## Have your hands been on it? As cheap to ask as left_open().
func worked_on() -> bool:
	return asm != null or extra.get("mech") is Dictionary and extra.mech.get("parts", {}).values().any(func(s: Dictionary) -> bool: return s.get("touched", false))

## What the key does, see Assembly.key().
func key() -> Dictionary:
	if asm == null and left_open():
		add_engine()
	return asm.key() if asm else {"how": "", "why": ""}

## Only a click: the starter gets nothing.
func click() -> void:
	_make_voice()
	if voice:
		voice.click()

func _make_voice() -> void:
	const PATH := "res://audio/engine_voice.gd"
	if voice == null:
		if not ResourceLoader.exists(PATH):
			return
		voice = (load(PATH) as GDScript).new()
		voice.layout = SimModels.MODELS.get(car.get("model", STAND_IN), {}).get("engine", "i4")
		voice.places = {"exhaust": spots.exhaust, "bay": spots.engine + Vector3(0, 0.3, 0), "top": spots.engine + Vector3(0, 0.4, 0), "bottom": spots.engine + Vector3(0, -0.15, 0), "belt": spots.engine + engine_turn * Vector3(0.45, 0.05, 0.05),
			"under": spots.under, "starter": spots.engine + engine_turn * Vector3(0.2, -0.05, 0.1), "wheel": spots.wheel_rl, "brake": spots.wheel_fl}
		voice.lid = func() -> float: return hinges[engine_lid()].at if hinges.has(engine_lid()) and not from_below else 1.0 # a shut hood muffles it
		add_child(voice)
	var all: Array[String] = []
	all.assign(car.get("signs", {}).keys() + signs())
	voice.faults = all

func _voice(on: bool) -> void:
	if on:
		_make_voice()
		if voice and voice.state == 0:
			voice.start()
	elif voice:
		voice.turn_off()

const SMOKE := {"white": Color(0.93, 0.95, 0.96, 0.5), "blue": Color(0.62, 0.68, 0.8, 0.5), "black": Color(0.09, 0.09, 0.09, 0.6)}

func smoke(kind: String) -> void:
	smoke_kind = kind
	if _smoke == null:
		if kind == "":
			return
		_smoke = _cloud(spots.exhaust, Vector3(0, 0.12, 1), 9.0, Vector2(0.7, 1.5), 0.42, 70)
	_smoke.emitting = kind != ""
	if kind != "":
		_tint(_smoke, SMOKE[kind])

## Boiling over: it comes out of the grille and round the edge of the hood, and goes straight up.
func _boil() -> void:
	var how := smoothstep(0.84, 1.0, temp) if engine_on or temp > 0.9 else 0.0
	if _steam == null:
		if how <= 0.0:
			return
		_steam = _cloud(spots.get("radiator", Vector3(0, 0.62, -size.z * 0.46)) + Vector3(0, 0.12, -0.1), Vector3(0, 1, -0.25), 32.0, Vector2(0.5, 1.3), 0.75, 60)
		_tint(_steam, Color(0.94, 0.96, 0.97, 0.4))
	_steam.emitting = how > 0.02
	_steam.amount_ratio = clampf(how, 0.05, 1.0)
	_steam.speed_scale = 0.8 + 0.5 * how

func _tint(cloud: GPUParticles3D, c: Color) -> void:
	((cloud.draw_pass_1 as QuadMesh).material as StandardMaterial3D).albedo_color = c

func _cloud(at: Vector3, way: Vector3, spread: float, push: Vector2, lift: float, amount: int) -> GPUParticles3D:
	var c := GPUParticles3D.new()
	c.amount = amount
	c.lifetime = 2.6
	c.local_coords = false
	c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF # what moves and throws a shadow makes every lamp in the garage draw its shadows again, in every picture: 2,800 draw calls
	c.visibility_aabb = AABB(Vector3(-3, -1, -2), Vector3(6, 5, 8))
	c.position = at
	var p := ParticleProcessMaterial.new()
	p.direction = way
	p.spread = spread
	p.initial_velocity_min = push.x
	p.initial_velocity_max = push.y
	p.gravity = Vector3(0.12, lift, 0)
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
	c.process_material = p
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
	c.draw_pass_1 = q
	add_child(c)
	return c

## What it leaves on the ground where it stands now. The spot stays there when the car drives away, until it is parked somewhere else.
func drip(days := 1.0) -> void:
	for l: Node in _leaks:
		if is_instance_valid(l):
			l.queue_free()
	_leaks.clear()
	if not is_inside_tree():
		return
	for kind: String in Leak.KINDS:
		if not kind in signs():
			continue
		var at: Vector3 = spots.get("radiator", Vector3(0, 0.3, -size.z * 0.44)) if kind == "greenPuddle" else spots.engine + engine_turn * Vector3(0.05, 0, 0.18)
		var l := Leak.make(kind, int(car.get("seed", 1)) + kind.length(), days, 0.2 if kind == "greenPuddle" else 0.17)
		get_parent().add_child(l)
		l.global_transform = Transform3D(global_basis.orthonormalized(), to_global(Vector3(at.x, 0.0, at.z)))
		_leaks.append(l)

func _exit_tree() -> void:
	for l: Node in _leaks:
		if is_instance_valid(l):
			l.queue_free()
	_leaks.clear()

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
	_tidy()
	if _far_body:
		_shade_of_far()
	if engine_on or rpm > 5.0:
		if engine_model and _shiver > 0.0:
			var a := _shiver * 0.0016 * clampf(1.6 - rpm / 3000.0, 0.25, 1.4)
			engine_model.position = _engine_home + Vector3(sin(_clockwork * 61.0), sin(_clockwork * 47.0) * 0.6, 0) * a
		if _smoke:
			_smoke.speed_scale = clampf(0.7 + rpm / 3500.0, 0.7, 2.0)
			_smoke.amount_ratio = clampf(0.35 + rpm / 4500.0, 0.3, 1.0)
	_boil()
	if _lids_of_lamps:
		_raise_lamps(dt)
	_needle("speed", absf(speed) * 3.6 / 180.0)
	_needle("rpm", rpm / 7000.0)
	_needle("temp", temp)
	_needle("fuel", 0.4 if engine_on else 0.0)
	if _warn:
		_read_out(dt)
	if voice:
		voice.rpm = rpm if engine_on else 0.0
		voice.load = effort
		voice.wheel_speed = absf(speed)
		voice.brake = brake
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
	if is_open(engine_lid()) and Vector2(l.x, l.z).distance_to(Vector2(spots.engine.x, spots.engine.z)) < 0.75:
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
