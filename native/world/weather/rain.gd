class_name Rain
extends Node3D
## The rain you see: streaks round the eye, splashes on whatever they hit, and what runs off the edge over the garage's gates. Two draw calls while
## it falls, none when it does not. Nothing is simulated: the shaders know from the time alone where every drop is.
##
## So that no drop falls through a roof, rays from above measure the highest thing in every cell of a grid of 24 by 24 meters that goes along with
## the eye. It takes in all that has a collision shape: houses, awnings, parked cars. The garage's own outline is exact to the centimeter.

const CELLS := 96                  ## the same numbers as in rain_common.gdshaderinc
const CELL := 0.25
const NEAR := 4200                 ## drops
const WIDE := 4200
const EDGE := 150
const SPLASHES := 1800
const RAYS := 150                  ## a physics frame, while the grid has holes. Three times as many after a jump
const AGAIN := 26                  ## and all the time: cars move
const GATES := [-5.2, -0.8, 3.6]   ## of the garage, each 3.4 m wide

var weather: Weather
var fall := MeshInstance3D.new()
var splash := MeshInstance3D.new()
var _mats: Array[ShaderMaterial] = []
var _map := PackedFloat32Array()   ## four numbers a cell, as the shader reads them
var _holds: Array[Vector2i] = []   ## which cell of the world each of them holds
var _jitter := PackedVector2Array()
var _img: Image
var _tex: ImageTexture
var _spiral: Array[Vector2i] = []  ## the cells round the middle, from the inside out
var _mid := Vector2i(99999, 0)
var _queue: Array[Vector2i] = []   ## cells of the world that came into the grid and are not measured yet
var _done := 0                     ## how many of them are
var _round := 0
var _fresh := false
var _eye := Vector3.INF
var _speed := Vector3.ZERO
var rehearsing := false            ## drawn whatever the weather is, see Weather.rehearse
var car: Car                       ## whose driver you are, or null: nothing falls inside it
var _boxed := false              ## the shader keeps the rain out of that car

func _init() -> void:
	name = "rain"
	top_level = true
	visible = false

func _ready() -> void:
	var r := RandomNumberGenerator.new()
	r.seed = 4
	_map.resize(CELLS * CELLS * 4)
	_holds.resize(CELLS * CELLS)
	_holds.fill(Vector2i(99999, 99999))
	for i in CELLS * CELLS:
		_map[i * 4] = 900.0        # nobody knows yet: no rain there
		_jitter.append(Vector2(r.randf_range(0.08, 0.92), r.randf_range(0.08, 0.92)))
		_spiral.append(Vector2i(i % CELLS - CELLS / 2, i / CELLS - CELLS / 2))
	_spiral.sort_custom(func(a: Vector2i, b: Vector2i) -> bool: return a.length_squared() < b.length_squared())
	_img = Image.create_from_data(CELLS, CELLS, false, Image.FORMAT_RGBAF, _map.to_byte_array())
	_tex = ImageTexture.create_from_image(_img)
	for m: MeshInstance3D in [fall, splash]:
		var mat := ShaderMaterial.new()
		mat.shader = load("res://world/weather/%s.gdshader" % ("rain" if m == fall else "splash"))
		mat.set_shader_parameter("roofs", _tex)
		mat.set_shader_parameter("lamp_tex", (load("res://assets/town/materials/town_ground.tres") as ShaderMaterial).get_shader_parameter("lamp_tex"))
		mat.render_priority = -20      # behind every other glass: the windshield's drops lie on top
		_mats.append(mat)
		m.mesh = _drops(r) if m == fall else _crowns(r)
		m.material_override = mat
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		m.custom_aabb = AABB(Vector3(-3000, -100, -3000), Vector3(6000, 300, 6000))
		m.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
		add_child(m)

static func _quads(n: int, each: Callable) -> ArrayMesh:
	var v := PackedVector3Array()
	var uv := PackedVector2Array()
	var uv2 := PackedVector2Array()
	var idx := PackedInt32Array()
	for i in n:
		var d: Array = each.call(i)    # [VERTEX, UV2]
		for c: Vector2 in [Vector2(-1, 0), Vector2(1, 0), Vector2(1, 1), Vector2(-1, 1)]:
			v.append(d[0])
			uv.append(c)
			uv2.append(d[1])
		for k: int in [0, 1, 2, 0, 2, 3]:
			idx.append(i * 4 + k)
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = v
	a[Mesh.ARRAY_TEX_UV] = uv
	a[Mesh.ARRAY_TEX_UV2] = uv2
	a[Mesh.ARRAY_INDEX] = idx
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	return m

func _drops(r: RandomNumberGenerator) -> ArrayMesh:
	return _quads(NEAR + WIDE + EDGE, func(i: int) -> Array:
		if i >= NEAR + WIDE:
			var n := i - NEAR - WIDE
			# Water does not leave an edge just anywhere: it has its places, some of them close together.
			var x: float = GATES[n % 3] + (floorf(r.randf() * 23.0) / 23.0 - 0.48) * 3.4 + r.randf_range(-0.02, 0.02)
			return [Vector3(x, r.randf(), 0.05), Vector2(2.0, r.randf())]
		return [Vector3(r.randf(), r.randf(), r.randf()), Vector2(0.0 if i < NEAR else 1.0, r.randf())])

func _crowns(r: RandomNumberGenerator) -> ArrayMesh:
	return _quads(SPLASHES, func(i: int) -> Array: return [Vector3(0.0 if i % 3 else 1.0, 0, 0), Vector2(r.randf(), r.randf())])

func _tell(what: String, v: Variant) -> void:
	for m in _mats:
		m.set_shader_parameter(what, v)

## The car whose driver you are, or null.
func sit_in(c: Car) -> void:
	car = c
	_boxed = c != null
	if c == null:
		_tell("car_box", Vector4.ZERO)
		return
	_tell("car_box", Vector4(c.size.x * 0.5, c.size.y, c.size.z * 0.5, 0.0))
	var front := -c.size.z * 0.2
	var back := c.size.z * 0.45
	var g := c.find("glass_windshield") as MeshInstance3D
	if g:
		front = (c.global_transform.affine_inverse() * g.global_transform * g.get_aabb()).position.z
	_tell("car_cabin", Vector4(front, back, c.size.y * 0.66, 0.0))

func _process(dt: float) -> void:
	var edge := clampf((weather.wet - 0.5) * 2.0, 0.0, 1.0) * (1.0 if weather.rain > 0.0 else 0.55)
	visible = weather.rain > 0.0 or edge > 0.0 or rehearsing
	splash.visible = weather.rain > 0.0 or rehearsing
	if not visible:
		return
	var cam := get_viewport().get_camera_3d()
	if cam == null:
		return
	var at := cam.get_global_transform_interpolated()
	var v := (at.origin - _eye) / maxf(dt, 0.001) if _eye.is_finite() else Vector3.ZERO
	_speed = Vector3.ZERO if v.length() > 90.0 else _speed.lerp(v, 1.0 - exp(-12.0 * dt))
	_eye = at.origin
	_tell("eye", _eye)
	_tell("much", weather.rain)
	var f := -at.basis.z
	_mats[0].set_shader_parameter("ahead", Vector3(f.x, 0, f.z).limit_length(1.0))
	_mats[0].set_shader_parameter("eye_speed", _speed)
	_mats[0].set_shader_parameter("edge", edge)
	if _boxed and not is_instance_valid(car): # a car that is gone counts as null, so ask what was set up
		sit_in(null)
	if car:
		var i := car.get_global_transform_interpolated().affine_inverse()
		for k in 3:
			_tell(["car_x", "car_y", "car_z"][k], Vector4(i.basis.x[k], i.basis.y[k], i.basis.z[k], i.origin[k]))
		var b := car.get_global_transform_interpolated().basis.orthonormalized()
		_tell("beam_at", Vector4(0, 0, 0, 1.6) * (1.0 if car.lit else 0.0) + Vector4((car.global_position - b.z * car.size.z * 0.5).x, car.global_position.y + 0.65, (car.global_position - b.z * car.size.z * 0.5).z, 0.0))
		_tell("beam_to", -b.z)
	else:
		_tell("beam_at", Vector4.ZERO)
	if _fresh:
		_fresh = false
		_img.set_data(CELLS, CELLS, false, Image.FORMAT_RGBAF, _map.to_byte_array())
		_tex.update(_img)

## What color the water is: that of the sky.
func light(sky: Color, night: float) -> void:
	_tell("sky_light", sky)
	_tell("night", night)

func _physics_process(_dt: float) -> void:
	if not visible or not _eye.is_finite():
		return
	var mid := Vector2i(floori(_eye.x / CELL), floori(_eye.z / CELL))
	if mid != _mid:
		_roll(mid - _mid, mid)
		_mid = mid
	var space := get_world_3d().direct_space_state
	var q := PhysicsRayQueryParameters3D.new()
	q.collision_mask = 1 | 16
	if car:
		q.exclude = [car.get_rid()]
	var left := RAYS * (3 if _queue.size() > CELLS * CELLS / 2 else 1)
	while left > 0 and _done < _queue.size():
		var c := _queue[_done]
		_done += 1
		if absi(c.x - _mid.x) <= CELLS / 2 and absi(c.y - _mid.y) <= CELLS / 2 and _holds[_slot(c)] != c:
			_measure(c, space, q)
			left -= 1
	if _done > 0 and _done == _queue.size():
		_queue.clear()
		_done = 0
	for i in AGAIN:
		_round = (_round + 1) % 1300
		_measure(_mid + _spiral[_round], space, q)
	_fresh = true

## The grid goes along: which cells are new. After a jump all of them, from the eye outward.
func _roll(by: Vector2i, mid: Vector2i) -> void:
	if absi(by.x) > CELLS / 3 or absi(by.y) > CELLS / 3:
		_queue.clear()
		_done = 0
		for s in _spiral:
			_queue.append(mid + s)
		return
	const H := CELLS / 2
	for i in absi(by.x):
		var x := mid.x + H - 1 - i if by.x > 0 else mid.x - H + i
		for y in range(mid.y - H, mid.y + H):
			_queue.append(Vector2i(x, y))
	for i in absi(by.y):
		var y := mid.y + H - 1 - i if by.y > 0 else mid.y - H + i
		for x in range(mid.x - H, mid.x + H):
			_queue.append(Vector2i(x, y))

## Whether rain falls on something at this place that is so high. Only known near the eye: elsewhere everything outside the garage is out in it.
func under_the_sky(p: Vector3, high: float) -> bool:
	if p.z < 0.0 and p.z > -10.2 and p.x > -14.1 and p.x < 7.95:
		return false
	var c := Vector2i(floori(p.x / CELL), floori(p.z / CELL))
	return _holds[_slot(c)] != c or _map[_slot(c) * 4] < p.y + high + 0.4

func _slot(c: Vector2i) -> int:
	return posmod(c.y, CELLS) * CELLS + posmod(c.x, CELLS)

func _measure(c: Vector2i, space: PhysicsDirectSpaceState3D, q: PhysicsRayQueryParameters3D) -> void:
	var s := _slot(c)
	var j := _jitter[s]
	q.from = Vector3((c.x + j.x) * CELL, _eye.y + 26.0, (c.y + j.y) * CELL)
	q.to = q.from + Vector3.DOWN * 40.0
	var h := space.intersect_ray(q)
	_holds[s] = c
	_map[s * 4] = h.position.y if h else -90.0
	_map[s * 4 + 1] = j.x
	_map[s * 4 + 2] = j.y
	_map[s * 4 + 3] = 1.0 if h and h.normal.y > 0.8 else 0.0
