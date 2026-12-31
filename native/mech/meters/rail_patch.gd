class_name RailPatch
extends RefCounted
## One rotten place on the left chassis rail and what is done about it: bright ground metal, a plate folded round the rail, the bead along its
## edge. A place on it is (u, v): u along the car, v across. Below 0 v runs over the underside, above 0 up the outer side of the rail, so the same
## few lines make a flat plate and one that goes round the corner. Everything hangs on the rail and keeps to its curve.

const T := 0.003          ## the plate
const CELL := 0.0048      ## one drop of the bead
const BRIGHT := Color(0.74, 0.74, 0.72)
const STEEL := Color(0.45, 0.47, 0.50)
const BEAD := Color(0.56, 0.53, 0.49)
const BLACK := Color(0.13, 0.135, 0.14)
const CUTS := 9
const NEAR := 7.0
const HOT := "shader_type spatial;
render_mode cull_back;
void fragment() { // alpha says how hot it still is
	ALBEDO = pow(COLOR.rgb, vec3(2.2));
	METALLIC = 0.45;
	ROUGHNESS = 0.42;
	EMISSION = vec3(1.0, 0.30, 0.05) * COLOR.a * COLOR.a * 5.0;
}"

var rail: MeshInstance3D
var edge := false         ## it goes round the outer edge, or else it is flat on the underside
var z := 0.0
var half := 0.075         ## half its length
var v0 := 0.0
var v1 := 0.0
var root := Node3D.new()  ## in the car's own space
var ground: Sheet
var hole: Sheet
var plate: Sheet
var cells := PackedVector2Array()
var heat := PackedFloat32Array()
var hot := PackedFloat32Array()
var _cuts: Array = []     ## [outer x, inner x, y] of the rail from end to end of the place
var _bead: MultiMesh
var _tint := PackedColorArray()
static var _hot: ShaderMaterial

## A skin of so many points on the place, each with its own color.
class Sheet extends MeshInstance3D:
	var at := PackedVector3Array()
	var out := PackedVector3Array()
	var uv := PackedVector2Array()
	var col := PackedColorArray()
	var index := PackedInt32Array()
	var dirty := true

	func draw() -> void:
		if not dirty:
			return
		dirty = false
		var a := []
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = at
		a[Mesh.ARRAY_NORMAL] = out
		a[Mesh.ARRAY_COLOR] = col
		a[Mesh.ARRAY_INDEX] = index
		var am := mesh as ArrayMesh
		am.clear_surfaces()
		am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)

	func paint(i: int, c: Color) -> void:
		col[i] = c
		dirty = true

func _init(car: Car, z_: float, way: Vector3) -> void:
	rail = car.find("part_rail_l")
	z = z_
	edge = way.x < 0.0
	half = 0.085 if edge else 0.075
	var to := car._to_model(rail)
	for i in CUTS:
		var c := VisibleSigns._under_edge(rail.mesh, to, z + (float(i) / (CUTS - 1) * 2.0 - 1.0) * half * 1.3)
		if c.size() == 3:
			_cuts.append(c)
		elif _cuts:
			_cuts.append(_cuts[-1])
	while _cuts.size() < CUTS: # it began beside the rail
		_cuts.push_front(_cuts[0] if _cuts else PackedFloat32Array([-0.44, -0.36, 0.15]))
	var wide: float = _cuts[CUTS / 2][1] - _cuts[CUTS / 2][0]
	v0 = -minf(0.050, wide - 0.010) if edge else -(wide - 0.006)
	v1 = 0.034 if edge else -0.006
	root.name = "rail_patch"
	rail.add_child(root)
	root.transform = to.affine_inverse()

func free_all() -> void:
	if is_instance_valid(root):
		root.queue_free()

# ---------- where a place on it is, in the car's own space ----------

func _cut(u: float) -> Vector3: ## outer x, y, how steep the rail is there
	var s := clampf((u / (half * 1.3) + 1.0) * 0.5, 0.0, 1.0) * (CUTS - 1)
	var i := mini(int(s), CUTS - 2)
	var a: PackedFloat32Array = _cuts[i]
	var b: PackedFloat32Array = _cuts[i + 1]
	return Vector3(lerpf(a[0], b[0], s - i), lerpf(a[2], b[2], s - i), (b[2] - a[2]) * (CUTS - 1) / (half * 2.6))

func normal(u: float, v: float) -> Vector3:
	var a := smoothstep(-0.005, 0.005, v) * PI * 0.5
	return Vector3(-sin(a), -cos(a), _cut(u).z * cos(a)).normalized()

func point(u: float, v: float, lift := 0.0) -> Vector3:
	var c := _cut(u)
	return Vector3(c.x - minf(v, 0.0), c.y + maxf(v, 0.0), z + u) + normal(u, v) * lift

func middle() -> Vector2:
	return Vector2(0.0, 0.0 if edge else (v0 + v1) * 0.5)

func world(p: Vector3) -> Vector3:
	return root.global_transform * p

func facing() -> Vector3: ## out of the metal, world
	return (root.global_basis * normal(0.0, middle().y)).normalized()

# ---------- what lies on it ----------

## `more` goes beyond the plate, `rim` bends its edge down to the rail, `only` is a piece this far round its middle.
func _sheet(name_: String, more: float, lift: float, nu: int, nv: int, rim: bool, mat: Material, only := Vector2.ZERO) -> Sheet:
	var s := Sheet.new()
	s.name = name_
	s.mesh = ArrayMesh.new()
	s.material_override = mat
	var top := v1 + more if edge else minf(v1 + more, -0.001)
	var low := v0 - (more if edge else minf(more, 0.005))
	var far := half + more
	if only != Vector2.ZERO: # a small piece round the middle
		far = only.x
		top = minf(top, middle().y + only.y)
		low = maxf(low, middle().y - only.y)
	var m := 1 if rim else 0
	for j in range(-m, nv + m):
		for i in range(-m, nu + m):
			var u := lerpf(-far, far, clampf(float(i) / (nu - 1), 0.0, 1.0))
			var v := lerpf(low, top, clampf(float(j) / (nv - 1), 0.0, 1.0))
			var on_rim := i < 0 or j < 0 or i >= nu or j >= nv
			s.at.append(point(u, v, 0.0 if on_rim else lift))
			s.out.append(normal(u, v))
			s.uv.append(Vector2(u, v))
			s.col.append(Color(0, 0, 0, 0))
	var w := nu + m * 2
	for j in nv + m * 2 - 1:
		for i in w - 1:
			var a := j * w + i
			s.index.append_array([a, a + w, a + 1, a + 1, a + w, a + w + 1])
	s.layers = 1 << 15 # the rust is projected, and it must not land on what covers it
	s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	s.visibility_range_end = NEAR
	root.add_child(s)
	return s

static func _mat(alpha: bool, metal: float, rough: float) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.vertex_color_use_as_albedo = true
	m.vertex_color_is_srgb = true
	m.metallic = metal
	m.roughness = rough
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	if alpha:
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	return m

func make_ground(dice: RandomNumberGenerator) -> void:
	ground = _sheet("ground", 0.016, 0.0005, 19, 11, false, _mat(true, 0.55, 0.42))
	hole = _sheet("hole", 0.0, 0.0009, 43, 31, false, _mat(true, 0.0, 1.0), Vector2(0.050, 0.030))
	var c := middle()
	var bumps := [dice.randf() * TAU, dice.randf() * TAU]
	for i in hole.uv.size():
		var d := hole.uv[i] - c
		var a := d.angle()
		var r := 0.017 + 0.006 * sin(a * 3.0 + bumps[0]) + 0.004 * sin(a * 7.0 + bumps[1])
		hole.paint(i, Color(0.006, 0.005, 0.004, smoothstep(r + 0.0016, r - 0.0016, Vector2(d.x * 0.6, d.y).length())))
	hole.transparency = 1.0
	ground.draw()
	hole.draw()

func make_plate() -> void:
	plate = _sheet("plate", 0.0, T, 15, 11, true, _mat(false, 0.4, 0.5))
	for i in plate.col.size():
		plate.paint(i, STEEL)
	plate.draw()

## The bead: one flat drop after the other round the edge of the plate.
func make_bead() -> void:
	var corners := [Vector2(-half, v0), Vector2(half, v0), Vector2(half, v1), Vector2(-half, v1), Vector2(-half, v0)]
	cells.clear()
	for k in 4:
		var a: Vector2 = corners[k]
		var b: Vector2 = corners[k + 1]
		var n := maxi(1, roundi(a.distance_to(b) / CELL))
		for i in n:
			cells.append(a.lerp(b, float(i) / n))
	heat.resize(cells.size())
	hot.resize(cells.size())
	_tint.resize(cells.size())
	_tint.fill(BEAD)
	_bead = MultiMesh.new()
	_bead.transform_format = MultiMesh.TRANSFORM_3D
	_bead.use_colors = true
	var ball := SphereMesh.new()
	ball.radius = 0.5
	ball.height = 1.0
	ball.radial_segments = 12
	ball.rings = 6
	if _hot == null:
		_hot = ShaderMaterial.new()
		_hot.shader = Shader.new()
		_hot.shader.code = HOT
	ball.material = _hot
	_bead.mesh = ball
	_bead.instance_count = cells.size()
	var n := MultiMeshInstance3D.new()
	n.name = "bead"
	n.multimesh = _bead
	n.layers = 1 << 15
	n.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.visibility_range_end = NEAR
	root.add_child(n)
	for i in cells.size():
		show_cell(i)

func cell_at(i: int, lift := T * 0.5) -> Vector3:
	return point(cells[i].x, cells[i].y, lift)

## A little heat makes a thin string, enough of it a full drop, too much a hole with a dark rim.
func show_cell(i: int) -> void:
	var h := heat[i]
	var b := (cells[(i + 1) % cells.size()] - cells[i])
	var along := point(cells[i].x + b.x, cells[i].y + b.y) - point(cells[i].x, cells[i].y)
	var y := normal(cells[i].x, cells[i].y)
	var x := (along - y * along.dot(y)).normalized()
	var wide := 0.0105 * clampf(0.35 + 0.65 * h, 0.0, 1.35) if h > 0.05 else 0.0
	var tall := 0.0046 * clampf(0.45 + 0.55 * h, 0.0, 1.0) * (1.0 if h < Weld.HOLE else 0.25) if h > 0.05 else 0.0
	var size := Vector3(CELL * 2.5 if h > 0.05 else 0.0, tall, wide)
	var lean := Basis(x.cross(y), 0.20) # each drop lies on the one before it, like scales
	_bead.set_instance_transform(i, Transform3D(lean * Basis(x, y, x.cross(y)) * Basis.from_scale(size), cell_at(i, T * 0.6)))
	var c := _tint[i] if h < Weld.HOLE else _tint[i].lerp(Color(0.02, 0.018, 0.016), 0.85)
	_bead.set_instance_color(i, Color(c, clampf(hot[i], 0.0, 1.0)))

func tint(i: int, c: Color) -> void:
	_tint[i] = c

func tint_of(i: int) -> Color:
	return _tint[i]

## How it looks when it is done, for a car that was repaired long ago: under black sealer the plate and its bead still show.
static func finished(car: Car, z_: float, way: Vector3, care: float, dice: RandomNumberGenerator) -> RailPatch:
	var p := RailPatch.new(car, z_, way)
	p.make_plate()
	p.make_bead()
	for i in p.plate.col.size():
		p.plate.paint(i, BLACK)
	p.plate.draw()
	for i in p.cells.size():
		p.heat[i] = 1.0 + dice.randf_range(-0.5, 0.6) * (1.0 - care)
		p.tint(i, BLACK)
		p.show_cell(i)
	return p
