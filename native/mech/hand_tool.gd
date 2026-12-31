class_name HandTool
extends Node3D
## The tool you see on the fastener. Uses `tool_<id>` from assets/engines/tools.glb when there is one, and a plain stand-in until then.
## A tool model has its working end at the origin and its handle along +X. `grip` in tools.json says how it is held:
##   swing   the handle sweeps round the bolt (ratchet, bar, pliers)
##   inline  the handle stands on top of the bolt, in line with it (screwdriver, impact wrench)
##   spray   it points at the bolt from the side (oil, torch)
##   sweep   it leans over a surface and goes back and forth on it (brush, scraper)
##   none    nothing to see: fingers

const MODELS := "res://assets/engines/tools.glb"
const SPANNER := 0.19 ## length of a ring spanner
const CRANK := 0.030   ## how high its far end stands above the bolt
const REACH := 0.032 ## the usual extension between socket and handle, so knuckles and handles clear the metal

var id := ""
var data := {}
var spin := 0.0 ## where the handle is, radians round the bolt
var socket_spin := 0.0
var blast := 0.0 ## 1 while spraying or burning
var _tool: Node3D
var _socket: Node3D
var _jet: GPUParticles3D
var _flame: OmniLight3D
var _mesh_top := 0.0

static var _models: Node
static var _looked := false
static var _mats := {}
static var _made := {}

func _init() -> void:
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	visible = false

## Puts another tool in the hand. `size` is the socket in mm; `head` is what it has to grip.
func hold(tool: String, size := 0.0, head := "hex", reach := REACH) -> void:
	var key := "%s/%s/%s/%s" % [tool, size, head, reach]
	if key == id:
		return
	id = key
	_make(tool, size, head, reach)
	MyHands.mine(self)

func _make(tool: String, size: float, head: String, reach: float) -> void:
	data = MechTools.tool_data(tool)
	for c in get_children():
		c.queue_free()
	_tool = Node3D.new()
	add_child(_tool)
	_socket = null
	_jet = null
	_flame = null
	_mesh_top = 0.0
	if data.get("grip", "none") == "none":
		return
	if reach < 0.0: # no room for a socket: a ring spanner of the same size
		_tool.add_child(_ring(maxf(size, 6.0) / 1000.0))
		return
	var model := _model("tool_" + tool)
	if data.get("group", "") == "socket" or tool == "extractor_set":
		_mesh_top = reach + 0.024
		var real := _model("socket_%d" % roundi(size)) if head == "hex" and tool != "extractor_set" and is_equal_approx(size, roundf(size)) else null
		if real:
			var top := (real as MeshInstance3D).get_aabb().end.y
			_socket = Node3D.new()
			real.transform = Transform3D(Basis(Vector3.UP, PI / 6.0), Vector3.ZERO) # its flats are where a bolt has its corners
			_socket.add_child(real)
			var drive := float(data.get("drive", 9.5)) / 1000.0
			if _mesh_top - top > 0.012:
				_socket.add_child(MechShapes.instance(_extension(top, _mesh_top, drive)))
			else: # no room for one: the handle goes straight into the socket
				_mesh_top = top
				if drive > 0.010:
					_socket.add_child(MechShapes.instance(_collar(top, drive)))
		else:
			_socket = MechShapes.instance(_socket_mesh(maxf(size, 6.0) / 1000.0, tool == "extractor_set", head, reach))
		add_child(_socket)
	if model:
		_tool.add_child(model)
	else:
		_tool.add_child(_stand_in(tool))
	if data.grip == "spray":
		_make_jet(tool)

static func _model(node: String) -> Node3D:
	if not _looked:
		_looked = true
		if ResourceLoader.exists(MODELS):
			var pack := load(MODELS) as PackedScene # null when one of its pictures is missing: then the stand-ins do
			if pack:
				_models = pack.instantiate()
	if _models == null:
		return null
	var n := _models.find_child(node, true, false) as Node3D
	if n == null:
		return null
	var c := n.duplicate() as Node3D
	c.transform = Transform3D.IDENTITY
	return c

## `seat` has its origin on top of the fastener's head and +Y out of the hole. `back` lifts the tool off again (0 on, 1 clear).
func place(seat: Transform3D, back := 0.0) -> void:
	if _tool == null:
		return
	var out := seat.basis.y.normalized()
	var b := Basis(seat.basis.x.normalized(), out, seat.basis.z.normalized())
	global_transform = Transform3D(b, seat.origin + out * back * 0.09)
	if _socket:
		_socket.rotation.y = socket_spin
	match data.get("grip", "none"):
		"swing":
			_tool.transform = Transform3D(Basis(Vector3.UP, spin), Vector3.UP * _mesh_top)
		"inline":
			_tool.transform = Transform3D(Basis(Vector3.UP, spin if data.get("stroke", 0) > 0 else spin * 0.02) * Basis(Vector3.BACK, PI / 2.0), Vector3.UP * _mesh_top)
		"spray":
			_tool.transform = Transform3D(Basis(Vector3.UP, spin) * Basis(Vector3.BACK, deg_to_rad(38.0)), Basis(Vector3.UP, spin) * Vector3(0.05, 0.045, 0) * (1.0 + back))
		"sweep": # +X of the seat is where the hand comes from
			_tool.transform = Transform3D(Basis(Vector3.BACK, deg_to_rad(52.0 if "brush" in id else 24.0)), Vector3.ZERO)
	if _jet:
		_jet.emitting = blast > 0.0
	if _flame:
		_flame.light_energy = blast * randf_range(0.7, 1.1)

## Where the end of the handle is, for the mouse to push on.
func handle_end() -> Vector3:
	var far := float(data.get("length", 0.2))
	return _tool.global_transform * Vector3(far, 0, 0) if _tool else global_position

func _make_jet(tool: String) -> void:
	_jet = GPUParticles3D.new()
	_jet.amount = 40
	_jet.lifetime = 0.16
	_jet.emitting = false
	_jet.local_coords = true
	_jet.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var p := ParticleProcessMaterial.new()
	p.direction = Vector3.LEFT
	p.spread = 7.0
	p.gravity = Vector3.ZERO
	p.initial_velocity_min = 0.34
	p.initial_velocity_max = 0.42
	p.scale_min = 0.4
	p.scale_max = 1.0
	_jet.process_material = p
	var q := QuadMesh.new()
	q.size = Vector2(0.008, 0.008)
	var m := StandardMaterial3D.new()
	m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_texture = _dot()
	m.albedo_color = Color(1.0, 0.95, 0.8, 0.35)
	if tool == "torch":
		m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
		m.albedo_color = Color(0.45, 0.7, 1.0, 1.0)
		q.size = Vector2(0.013, 0.013)
		_flame = OmniLight3D.new()
		_flame.light_color = Color("ff9a4a")
		_flame.omni_range = 0.4
		_flame.light_energy = 0.0
		_flame.position = Vector3(-0.03, 0, 0)
		_tool.add_child(_flame)
	q.material = m
	_jet.draw_pass_1 = q
	_tool.add_child(_jet)

static func _dot() -> Texture2D:
	var g := GradientTexture2D.new()
	g.width = 32
	g.height = 32
	g.fill = GradientTexture2D.FILL_RADIAL
	g.fill_from = Vector2(0.5, 0.5)
	g.fill_to = Vector2(0.5, 0.0)
	g.gradient = Gradient.new()
	g.gradient.colors = PackedColorArray([Color.WHITE, Color(1, 1, 1, 0)])
	return g

# ---------- stand-ins ----------

static func mat(k: String) -> StandardMaterial3D:
	if _mats.is_empty():
		_mats = {"chrome": MechShapes.material(Color("c9ced2"), 1.0, 0.2), "black": MechShapes.material(Color("17191b"), 0.0, 0.62), "dark_steel": MechShapes.material(Color("3a3f44"), 0.9, 0.4),
			"orange": MechShapes.material(Color("e07a2c"), 0.0, 0.42), "green": MechShapes.material(Color("5f9c78"), 0.0, 0.42), "brass": MechShapes.material(Color("b88a3e"), 1.0, 0.32), "red": MechShapes.material(Color("a63a34"), 0.1, 0.35)}
	return _mats[k]

static func _socket_mesh(size: float, spiral: bool, head: String, reach: float) -> Mesh:
	var key := "s%s%s%s%s" % [size, spiral, head, reach]
	if _made.has(key):
		return _made[key]
	var s := MechShapes.new()
	var r := size * 0.5 + 0.0042
	if head in ["torx", "allen"]:
		s.lathe([Vector2(0, -0.006), Vector2(size * 0.42, -0.006), Vector2(size * 0.5, -0.005), Vector2(size * 0.5, 0.012), Vector2(0.009, 0.014)], 6, true)
	else:
		# Open at the bottom: the wall goes up inside, over the head of the bolt.
		s.lathe([Vector2(size * 0.58, 0.012), Vector2(size * 0.58, -size * 0.55), Vector2(r - 0.0008, -size * 0.55), Vector2(r, -size * 0.55 + 0.0008), Vector2(r, 0.010), Vector2(minf(r, 0.0105), 0.015)], 24)
	s.lathe([Vector2(minf(r, 0.0105), 0.0149), Vector2(minf(r, 0.0105), 0.022), Vector2(0.0098, 0.024), Vector2(0.0052, 0.024), Vector2(0.0052, reach + 0.024)], 20)
	if reach > REACH: # an extension has a thick end that takes the ratchet
		s.lathe([Vector2(0.0052, reach + 0.002), Vector2(0.0088, reach + 0.005), Vector2(0.0088, reach + 0.024)], 20)
	var m := s.commit(mat("dark_steel") if spiral else mat("chrome"))
	_made[key] = m
	return m

## What stands between a real socket and the handle, from the top of the socket (`y0`) to the bottom of the handle (`y1`): an extension with a square
## that goes down into the socket and a thick end that takes the drive of the handle.
static func _extension(y0: float, y1: float, drive: float) -> Mesh:
	var key := "e%.4f/%.4f/%.4f" % [y0, y1, drive]
	if _made.has(key):
		return _made[key]
	var s := MechShapes.new()
	var r := drive * 0.71 + 0.0019 # round the corners of the square, and a wall
	s.to(Vector3(0, y0 - 0.010, 0)).block(Vector3(0.0095, 0.012, 0.0095), 0.0006)
	s.to(Vector3.ZERO)
	var boss := minf(0.016, (y1 - y0) * 0.55)
	s.lathe([Vector2(0.0, y0 + 0.0012), Vector2(0.0072, y0 + 0.0012), Vector2(0.0078, y0 + 0.0018), Vector2(0.0078, y0 + 0.0055), Vector2(0.0052, y0 + 0.0085),
		Vector2(0.0052, y1 - boss), Vector2(r, y1 - boss + 0.004), Vector2(r, y1 - 0.0060), Vector2(r - 0.0006, y1 - 0.0054), Vector2(r - 0.0006, y1 - 0.0040), Vector2(r, y1 - 0.0034),
		Vector2(r, y1 - 0.0006), Vector2(r - 0.0006, y1), Vector2(0.0, y1)], 28)
	var m := s.commit(mat("chrome"))
	_made[key] = m
	return m

## The collar of an adapter: a half inch drive is wider than the end of a small three eighths socket.
static func _collar(top: float, drive: float) -> Mesh:
	var key := "c%.4f/%.4f" % [top, drive]
	if not _made.has(key):
		var s := MechShapes.new()
		var r := drive * 0.71 + 0.0019
		s.lathe([Vector2(0.0083, top - 0.0100), Vector2(r - 0.0008, top - 0.0100), Vector2(r, top - 0.0092), Vector2(r, top - 0.0008), Vector2(r - 0.0008, top), Vector2(0.0068, top)], 28)
		_made[key] = s.commit(mat("chrome"))
	return _made[key]

static func _ring(size: float) -> Node3D:
	var n := Node3D.new()
	var s := MechShapes.new()
	var r := size * 0.5 + 0.0045
	s.lathe([Vector2(size * 0.56, -0.006), Vector2(r - 0.001, -0.006), Vector2(r, -0.005), Vector2(r, 0.002), Vector2(r - 0.001, 0.003), Vector2(size * 0.56, 0.003), Vector2(size * 0.56, -0.006)], 24)
	var path := MechShapes.curve([Vector3(r - 0.002, -0.001, 0), Vector3(r + 0.014, 0.006, 0), Vector3(r + 0.034, 0.014, 0), Vector3(SPANNER, CRANK - 0.004, 0)])
	s.pipe(path, 0.0042 + size * 0.06, 10)
	s.to(Vector3(SPANNER + size * 0.4, CRANK - 0.008, 0)).lathe([Vector2(size * 0.5, 0), Vector2(r, 0), Vector2(r, 0.008), Vector2(size * 0.5, 0.008), Vector2(size * 0.5, 0)], 24)
	_add(n, "chrome", s)
	return n

static func _add(n: Node3D, k: String, s: MechShapes) -> void:
	n.add_child(MechShapes.instance(s.commit(mat(k))))

## A round handle lying along +X from x0 to x1.
static func _rod(s: MechShapes, x0: float, x1: float, r: float, bevel := 0.0012) -> void:
	s.to(Vector3(x0, s.at.origin.y, 0), Vector3(0, 0, -90)).lathe([Vector2(0, 0), Vector2(r - bevel, 0), Vector2(r, bevel), Vector2(r, x1 - x0 - bevel), Vector2(r - bevel, x1 - x0), Vector2(0, x1 - x0)], 20)

static func _stand_in(tool: String) -> Node3D:
	var n := Node3D.new()
	var long := float(MechTools.tool_data(tool).get("length", 0.2))
	match tool:
		"ratchet", "extractor_set", "torque_wrench":
			var c := MechShapes.new()
			c.to(Vector3(0, -0.003, 0)).lathe([Vector2(0, 0), Vector2(0.0135, 0), Vector2(0.0155, 0.002), Vector2(0.0165, 0.004), Vector2(0.0165, 0.018), Vector2(0.0150, 0.0205), Vector2(0.0110, 0.0215), Vector2(0, 0.0215)], 28)
			c.to(Vector3(0, 0.0185, 0)).block(Vector3(0.016, 0.0035, 0.006), 0.0012, 0.002)
			c.to(Vector3.ZERO).prism([Vector2(0.008, -0.0135), Vector2(0.034, -0.0065), Vector2(0.034, 0.0065), Vector2(0.008, 0.0135)], 0.001, 0.015, 0.002)
			c.at = Transform3D(Basis.IDENTITY, Vector3(0, 0.008, 0))
			_rod(c, 0.030, long * 0.56, 0.0064)
			_add(n, "chrome", c)
			var g := MechShapes.new()
			g.to(Vector3(long * 0.54, 0.008, 0), Vector3(0, 0, -90))
			var l := long * 0.46
			var p := [Vector2(0, 0), Vector2(0.0085, 0), Vector2(0.0105, 0.004)]
			for i in 7:
				var y := lerpf(0.008, l - 0.016, i / 6.0)
				p.append_array([Vector2(0.0115, y), Vector2(0.0115, y + l * 0.055), Vector2(0.0103, y + l * 0.07)])
			p.append_array([Vector2(0.0118, l - 0.006), Vector2(0.0095, l), Vector2(0, l)])
			g.lathe(p, 20)
			_add(n, "green" if tool == "torque_wrench" else "red" if tool == "extractor_set" else "black", g)
			if tool == "torque_wrench":
				var w := MechShapes.new()
				w.to(Vector3(long * 0.42, 0.008, 0), Vector3(0, 0, -90)).lathe([Vector2(0.0066, 0), Vector2(0.0098, 0.001), Vector2(0.0098, 0.03), Vector2(0.0066, 0.031)], 24)
				_add(n, "brass", w)
		"breaker_bar":
			var c := MechShapes.new()
			c.to(Vector3(0, -0.004, 0)).block(Vector3(0.024, 0.024, 0.021), 0.0025, 0.006)
			c.to(Vector3(0, 0.009, -0.014), Vector3(90, 0, 0)).lathe([Vector2(0, 0), Vector2(0.006, 0), Vector2(0.007, 0.001), Vector2(0.007, 0.027), Vector2(0.006, 0.028), Vector2(0, 0.028)], 16)
			c.at = Transform3D(Basis.IDENTITY, Vector3(0, 0.009, 0))
			_rod(c, 0.008, long, 0.0082)
			_add(n, "dark_steel", c)
			var g := MechShapes.new()
			g.at = Transform3D(Basis.IDENTITY, Vector3(0, 0.009, 0))
			_rod(g, long - 0.13, long - 0.002, 0.0115, 0.003)
			_add(n, "black", g)
		"impact_wrench":
			var b := MechShapes.new()
			b.to(Vector3(0.0, 0, 0), Vector3(0, 0, -90)).lathe([Vector2(0, 0), Vector2(0.012, 0), Vector2(0.014, 0.004), Vector2(0.022, 0.026), Vector2(0.031, 0.034), Vector2(0.033, 0.038), Vector2(0.033, 0.085)], 28)
			_add(n, "dark_steel", b)
			var o := MechShapes.new()
			o.to(Vector3(0.084, 0, 0), Vector3(0, 0, -90)).lathe([Vector2(0.032, 0), Vector2(0.0345, 0.002), Vector2(0.0345, 0.058), Vector2(0.031, 0.068), Vector2(0.018, 0.074), Vector2(0, 0.074)], 28)
			o.to(Vector3(0.118, -0.018, 0), Vector3(180, 0, -9)).block(Vector3(0.034, 0.115, 0.028), 0.004, 0.011)
			_add(n, "orange", o)
			var g := MechShapes.new()
			g.to(Vector3(0.117, -0.042, 0), Vector3(180, 0, -9)).block(Vector3(0.038, 0.088, 0.031), 0.004, 0.013)
			g.to(Vector3(0.094, -0.05, 0), Vector3(0, 0, 0)).block(Vector3(0.010, 0.020, 0.012), 0.002, 0.003)
			_add(n, "black", g)
			var h := MechShapes.new()
			h.to(Vector3.ZERO).pipe(MechShapes.curve([Vector3(0.136, -0.13, 0), Vector3(0.141, -0.17, 0), Vector3(0.17, -0.24, 0.03), Vector3(0.26, -0.31, 0.10)]), 0.006, 12)
			_add(n, "red", h)
		"screwdriver_slotted", "screwdriver_phillips":
			var c := MechShapes.new()
			if tool == "screwdriver_slotted":
				c.to(Vector3(0, 0, 0), Vector3(0, 0, -90)).block(Vector3(0.0012, 0.014, 0.0075), 0.0003)
				_rod(c, 0.010, long * 0.56, 0.0034, 0.001)
			else:
				c.to(Vector3(-0.002, 0, 0), Vector3(0, 0, -90)).lathe([Vector2(0.0008, 0), Vector2(0.0034, 0.006), Vector2(0.0034, long * 0.56)], 8, true)
			_add(n, "chrome", c)
			var g := MechShapes.new()
			var l := long * 0.46
			g.to(Vector3(long * 0.54, 0, 0), Vector3(0, 0, -90)).lathe([Vector2(0, 0), Vector2(0.007, 0), Vector2(0.0085, 0.003), Vector2(0.0085, 0.012), Vector2(0.0145, 0.026), Vector2(0.0155, l * 0.6), Vector2(0.0145, l * 0.86), Vector2(0.011, l * 0.97), Vector2(0.006, l), Vector2(0, l)], 8, true, PI / 8.0)
			_add(n, "orange" if tool == "screwdriver_slotted" else "green", g)
		"pliers":
			var c := MechShapes.new()
			for s in [-1.0, 1.0]:
				c.to(Vector3.ZERO).prism([Vector2(-0.008, s * 0.002), Vector2(0.018, s * 0.003), Vector2(0.05, s * -0.004), Vector2(0.056, s * -0.013), Vector2(0.044, s * -0.018), Vector2(0.012, s * 0.014), Vector2(-0.004, s * 0.010)], -0.004 + s * 0.002, 0.004 + s * 0.002, 0.0015)
			c.to(Vector3(0.040, -0.008, 0)).lathe([Vector2(0, 0), Vector2(0.007, 0), Vector2(0.008, 0.001), Vector2(0.008, 0.015), Vector2(0.007, 0.016), Vector2(0, 0.016)], 18)
			_add(n, "dark_steel", c)
			var g := MechShapes.new()
			for s in [-1.0, 1.0]:
				g.to(Vector3.ZERO).pipe(MechShapes.curve([Vector3(0.050, 0, s * 0.012), Vector3(0.085, 0, s * 0.021), Vector3(0.13, 0, s * 0.024), Vector3(long, 0, s * 0.016)]), 0.0062, 12)
			_add(n, "red", g)
		"filter_wrench":
			var c := MechShapes.new()
			c.to(Vector3(0, -0.038, 0)).lathe([Vector2(0.0385, 0.0), Vector2(0.041, 0.0), Vector2(0.041, 0.018), Vector2(0.0385, 0.018), Vector2(0.0385, 0.0)], 36)
			c.at = Transform3D(Basis.IDENTITY, Vector3(0, -0.029, 0))
			_rod(c, 0.038, long * 0.7, 0.006)
			_add(n, "chrome", c)
			var g := MechShapes.new()
			g.at = Transform3D(Basis.IDENTITY, Vector3(0, -0.029, 0))
			_rod(g, long * 0.62, long, 0.0105, 0.003)
			_add(n, "black", g)
		"penetrating_oil":
			var can := MechShapes.new()
			can.to(Vector3(0.062, 0.014, 0), Vector3(0, 0, -142)).lathe([Vector2(0, -0.004), Vector2(0.022, -0.002), Vector2(0.0245, 0.0), Vector2(0.0245, 0.12), Vector2(0.021, 0.124), Vector2(0, 0.122)], 28)
			_add(n, "orange", can)
			var top := MechShapes.new()
			top.to(Vector3(0.062, 0.014, 0), Vector3(0, 0, -142)).lathe([Vector2(0.021, -0.001), Vector2(0.012, -0.012), Vector2(0.008, -0.013), Vector2(0.008, -0.026), Vector2(0.006, -0.028), Vector2(0, -0.028)], 20)
			top.to(Vector3.ZERO).pipe([Vector3(0, 0, 0), Vector3(0.042, 0.034, 0)], 0.0013, 8)
			_add(n, "black", top)
		"parts_brush":
			var w := MechShapes.new()
			_rod(w, 0.074, long - 0.004, 0.0085, 0.004)
			w.to(Vector3(0.050, 0, 0), Vector3(0, 0, -90)).lathe([Vector2(0, 0), Vector2(0.0125, 0), Vector2(0.0135, 0.002), Vector2(0.0135, 0.018), Vector2(0.0085, 0.030)], 20)
			_add(n, "orange", w)
			var m := MechShapes.new()
			m.to(Vector3(0.036, 0, 0), Vector3(0, 0, -90)).lathe([Vector2(0, 0), Vector2(0.0130, 0), Vector2(0.0142, 0.0008), Vector2(0.0142, 0.017), Vector2(0.0130, 0.018)], 20)
			_add(n, "chrome", m)
			var b := MechShapes.new() # bristles: a few dozen, a little unruly
			for i in 46:
				var a := i * 2.39996
				var r := 0.0112 * sqrt((i + 0.5) / 46.0)
				b.to(Vector3.ZERO).pipe([Vector3(0.038, cos(a) * r, sin(a) * r), Vector3(0.016, cos(a) * r * 1.12, sin(a) * r * 1.12), Vector3(0.001 + 0.003 * absf(sin(i * 7.1)), cos(a) * r * 1.35, sin(a) * r * 1.35)], 0.00085, 5)
			_add(n, "black", b)
		"gasket_scraper":
			var c := MechShapes.new()
			c.to(Vector3.ZERO).prism([Vector2(0.0, -0.019), Vector2(0.055, -0.0165), Vector2(0.078, -0.006), Vector2(0.078, 0.006), Vector2(0.055, 0.0165), Vector2(0.0, 0.019)], -0.0006, 0.0006, 0.0003)
			_rod(c, 0.074, 0.105, 0.0042)
			_add(n, "chrome", c)
			var g := MechShapes.new()
			g.to(Vector3(0.100, 0, 0), Vector3(0, 0, -90)).lathe([Vector2(0, 0), Vector2(0.0080, 0), Vector2(0.0095, 0.003), Vector2(0.0105, 0.020), Vector2(0.0135, 0.050), Vector2(0.0140, 0.085), Vector2(0.0110, 0.106), Vector2(0.006, 0.110), Vector2(0, 0.110)], 24)
			_add(n, "red", g)
		"torch":
			var br := MechShapes.new()
			br.to(Vector3(0, 0, 0), Vector3(0, 0, -90)).lathe([Vector2(0.006, 0), Vector2(0.0085, 0.0), Vector2(0.0085, 0.03), Vector2(0.0055, 0.036), Vector2(0.0055, 0.07)], 18)
			br.to(Vector3.ZERO).pipe(MechShapes.curve([Vector3(0.068, 0, 0), Vector3(0.10, 0.0, 0), Vector3(0.12, -0.02, 0)]), 0.0055, 12)
			_add(n, "brass", br)
			var can := MechShapes.new()
			can.to(Vector3(0.122, -0.02, 0), Vector3(0, 0, -142)).lathe([Vector2(0, -0.002), Vector2(0.012, 0), Vector2(0.018, 0.01), Vector2(0.034, 0.024), Vector2(0.036, 0.03), Vector2(0.036, 0.15), Vector2(0.032, 0.156), Vector2(0, 0.154)], 28)
			_add(n, "green", can)
	for c in n.get_children():
		(c as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	return n
