class_name WetGlass
extends Node
## The windows of the car you sit in while it rains: drops gather, run down, are blown up the windshield as you drive, and the wipers clear them.
## While there is water on the glass every pane wears world/weather/glass_wet.gdshader; before and after that it has its own material back.

const MAP := Vector2i(128, 64)      ## the picture that says when a blade passes
const WET := preload("res://world/weather/glass_wet.gdshader")

var weather: Weather
var car: Car
var hangs := 0.0                    ## how much water is on the glass that nobody wipes, 0 to 1
var _panes: Array = []              ## [mesh, surface, its own material, the wet one, is a side window]
var _run := Vector4.ZERO
var _wiping := -1.0                 ## seconds since the wipers were switched on. -1: they rest
var _rested := 999.0                ## seconds since they last moved, before that
var _maps := {}                     ## car: [picture, from the car to the picture]
var _left := {}                     ## car: how wet it was when you got out, and when

func _init() -> void:
	name = "wet_glass"

## You sit down in it, or get out (null).
func sit_in(c: Car) -> void:
	if car and is_instance_valid(car):
		_left[car.get_instance_id()] = [hangs, Time.get_ticks_msec()]
	_dry()
	car = c
	hangs = 0.0
	_wiping = -1.0
	_rested = 999.0
	if car:
		var was: Array = _left.get(car.get_instance_id(), [0.0, 0])
		hangs = maxf(float(was[0]) - (Time.get_ticks_msec() - int(was[1])) / 240000.0, 0.0)
		if _open() and weather.wet > 0.6: # it stood out in the rain
			hangs = maxf(hangs, weather.wet)

## Wet panes on a car that only stands before the camera while the game loads. null: they come off again.
func rehearse(c: Car) -> void:
	_dry()
	car = c
	if c:
		_wear()
		for p: Array in _panes:
			(p[3] as ShaderMaterial).set_shader_parameter("hangs", 0.7)
			(p[3] as ShaderMaterial).set_shader_parameter("falls", 0.7)
		car = null

## Nothing between the car and the sky.
func _open() -> bool:
	return weather.falling != null and weather.falling.under_the_sky(car.global_position, car.size.y)

func _wear() -> void:
	for g: MeshInstance3D in car.model.find_children("glass_*", "MeshInstance3D", true, false):
		if not g.is_visible_in_tree() or g.mesh == null:
			continue
		for k in g.mesh.get_surface_count():
			var own := g.get_surface_override_material(k) as ShaderMaterial
			if own == null or own.resource_name != "glass_clear":
				continue
			var m := own.duplicate() as ShaderMaterial
			m.shader = WET
			var n := _faces(g)
			var side := absf(n.x) > 0.6
			var u := Vector3.UP.cross(n).normalized()
			if side and u.z < 0.0:
				u = -u
			m.set_shader_parameter("along_u", u)
			var v := n.cross(u).normalized()
			m.set_shader_parameter("along_v", v if v.y > 0.0 else -v)
			if String(g.name) == "glass_windshield":
				_wipers(m, g)
			g.set_surface_override_material(k, m)
			_panes.append([g, k, own, m, side])

func _dry() -> void:
	for p: Array in _panes:
		if is_instance_valid(p[0]):
			(p[0] as MeshInstance3D).set_surface_override_material(p[1], p[2])
	_panes.clear()

## Which way a pane faces, in the car's space.
func _faces(g: MeshInstance3D) -> Vector3:
	var t := car.global_transform.affine_inverse() * g.global_transform
	var f := g.mesh.get_faces()
	var sum := Vector3.ZERO
	for i in range(0, f.size(), 3):
		var c := t.basis * (f[i + 1] - f[i]).cross(f[i + 2] - f[i])
		sum += c if c.dot(sum) >= 0.0 else -c
	return sum.normalized()

## Paints once for each car at which part of its way each blade passes every point of the glass.
func _wipers(m: ShaderMaterial, g: MeshInstance3D) -> void:
	var c := car.get_node_or_null("SeatControls") as SeatControls
	if c == null or c.wipers.is_empty():
		return
	if not _maps.has(car.get_instance_id()):
		_maps[car.get_instance_id()] = paint(c.wipers.filter(func(w: SeatControls.Wiper) -> bool: return not String(w.node.name).ends_with("rear")), m.get_shader_parameter("along_u"), m.get_shader_parameter("along_v"))
	var map: Array = _maps[car.get_instance_id()]
	m.set_shader_parameter("has_wipers", true)
	m.set_shader_parameter("swept", map[0])
	m.set_shader_parameter("map_u", map[1])
	m.set_shader_parameter("map_v", map[2])

static func paint(wipers: Array, u: Vector3, v: Vector3) -> Array:
	const POSES := 90
	const FINE := 5
	var lines: Array = []
	var box := Rect2()
	for w: SeatControls.Wiper in wipers.slice(0, 2):
		var all: Array[PackedVector2Array] = []
		for p in POSES + 1:
			var l := PackedVector2Array()
			for q: Vector3 in w.line(float(p) / POSES):
				l.append(Vector2(q.dot(u), q.dot(v)))
				box = Rect2(l[-1], Vector2.ZERO) if box.size == Vector2.ZERO and box.position == Vector2.ZERO else box.expand(l[-1])
			all.append(l)
		lines.append(all)
	box = box.grow(0.05)
	var img := Image.create_empty(MAP.x, MAP.y, false, Image.FORMAT_RGBAF)
	for b in lines.size():
		var sum := PackedFloat32Array()
		var many := PackedFloat32Array()
		sum.resize(MAP.x * MAP.y)
		many.resize(MAP.x * MAP.y)
		var all: Array[PackedVector2Array] = lines[b]
		for p in POSES + 1:
			var l := all[p]
			for s in (l.size() - 1) * FINE * 2 + 1:
				var f := s / (FINE * 2.0)
				var i := mini(int(f), l.size() - 2)
				var at := (l[i].lerp(l[i + 1], f - i) - box.position) / box.size * Vector2(MAP)
				var k := clampi(int(at.y), 0, MAP.y - 1) * MAP.x + clampi(int(at.x), 0, MAP.x - 1)
				sum[k] += float(p) / POSES
				many[k] += 1.0
		# Beyond the edge it goes on as it was, so that nothing between two points of the picture is half a number.
		var on := many.duplicate()
		for again in 3:
			var had := many.duplicate()
			for y in range(1, MAP.y - 1):
				for x in range(1, MAP.x - 1):
					var k := y * MAP.x + x
					if had[k] > 0.0:
						continue
					for o: int in [-1, 1, -MAP.x, MAP.x]:
						if had[k + o] > 0.0:
							sum[k] += sum[k + o] / had[k + o]
							many[k] += 1.0
		for y in MAP.y:
			for x in MAP.x:
				var k := y * MAP.x + x
				var c := img.get_pixel(x, y)
				c[b] = sum[k] / maxf(many[k], 1.0)
				var near := 0.0        # a softer edge than the squares it is painted in
				for dy in range(-1, 2):
					for dx in range(-1, 2):
						near += minf(on[clampi(y + dy, 0, MAP.y - 1) * MAP.x + clampi(x + dx, 0, MAP.x - 1)], 1.0)
				c[b + 2] = near / 9.0
				img.set_pixel(x, y, c)
	img.convert(Image.FORMAT_RGBAH)
	var a := u / box.size.x
	var d := v / box.size.y
	return [ImageTexture.create_from_image(img), Vector4(a.x, a.y, a.z, -box.position.x / box.size.x), Vector4(d.x, d.y, d.z, -box.position.y / box.size.y)]

func _process(dt: float) -> void:
	if car == null:
		return
	if not is_instance_valid(car):
		_panes.clear()
		car = null
		return
	var falls := weather.rain if weather.rain > 0.0 and _open() else 0.0
	hangs = clampf(hangs + falls * dt / 7.0 if falls > 0.0 else hangs - dt * (1.0 + absf(car.speed) * 0.3) / 200.0, 0.0, 1.0)
	var c := car.get_node_or_null("SeatControls") as SeatControls
	var phase := c.phase if c else 0.0
	if phase > 0.0:
		_wiping = maxf(_wiping, 0.0) + dt
	elif _wiping >= 0.0:
		_wiping = -1.0
		_rested = 0.0
	elif _rested < 999.0:
		_rested += dt
	if hangs <= 0.0:
		if _panes:
			_dry()
		return
	if _panes.is_empty():
		_wear()
	# Falling water runs down. From about 40 km/h on the wind pushes it up the windshield and back along the sides.
	var v := maxf(car.speed, 0.0)
	var up := lerpf(-0.10, 0.42, smoothstep(6.0, 24.0, v)) * (0.35 + 0.65 * falls)
	_run.x += up * dt
	_run.y = clampf(up * 8.0, -1.0, 1.0)
	_run.z += smoothstep(3.0, 20.0, v) * 0.5 * (0.35 + 0.65 * falls) * dt
	for p: Array in _panes:
		var m: ShaderMaterial = p[3]
		m.set_shader_parameter("falls", falls)
		m.set_shader_parameter("hangs", hangs)
		m.set_shader_parameter("flow", Vector4(_run.x, _run.y, _run.z, 0.0) if not p[4] else Vector4(minf(_run.x, 0.0) if up > 0.0 else _run.x, -1.0, _run.z, smoothstep(4.0, 16.0, v)))
		if m.get_shader_parameter("has_wipers"):
			m.set_shader_parameter("wipe", Vector4(phase, 60.0 / float(SeatControls.PACE[maxi(c.wiping, 1)]), _wiping, _rested))
