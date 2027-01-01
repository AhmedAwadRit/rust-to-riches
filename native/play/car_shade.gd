class_name CarShade
## The soft dark patch under a car where lamps throw no shadows (see Settings.plain). Without it the car floats at night. It stays on the floor when the
## car goes up, see Lifting.

static var _patch: ImageTexture

static func under(car: Car) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.name = "shade"
	var q := PlaneMesh.new()
	q.size = Vector2(car.size.x * 1.3, car.size.z * 1.14)
	m.mesh = q
	var c := StandardMaterial3D.new()
	c.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	c.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	c.albedo_color = Color(0, 0, 0, 0.72)
	c.albedo_texture = patch()
	c.disable_receive_shadows = true
	m.material_override = c
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.position.y = 0.012
	return m

## Dark where the car stands, gone at the edge.
static func patch() -> ImageTexture:
	if _patch == null:
		var n := 64
		var i := Image.create(n, n, false, Image.FORMAT_RGBA8)
		for y in n:
			for x in n:
				var p := (Vector2(x, y) + Vector2(0.5, 0.5)) / n * 2.0 - Vector2.ONE
				var out := Vector2(maxf(absf(p.x) - 0.5, 0.0) / 0.5, maxf(absf(p.y) - 0.72, 0.0) / 0.28).length()
				i.set_pixel(x, y, Color(1, 1, 1, 1.0 - smoothstep(0.0, 1.0, out)))
		_patch = ImageTexture.create_from_image(i)
	return _patch
