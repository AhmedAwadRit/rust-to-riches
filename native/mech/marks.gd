class_name MechMarks
extends RefCounted
## What damage looks like, drawn in code: cracks, burns, scores, wet patches, rust, sludge. Used as decals on the part in your hand.

const SIZE := 160
const KINDS := ["crack", "score", "burn", "wet", "rust", "sludge"]
static var _made := {}
static var _task := -1

## Drawing one takes a few hundredths of a second, which is a dropped frame. This does them all on another thread.
static func prepare() -> void:
	if _task == -1 and _made.is_empty():
		_task = WorkerThreadPool.add_task(func() -> void:
			var all := {}
			for k: String in KINDS:
				for v in 4:
					all["%s%d" % [k, v]] = _draw(k, v)
			_made = all)

## {albedo, orm} for a kind of damage. `variant` 0 to 3 gives four of each.
static func textures(kind: String, variant := 0) -> Dictionary:
	var key := "%s%d" % [kind, variant % 4]
	if _task >= 0:
		WorkerThreadPool.wait_for_task_completion(_task)
		_task = -2
	if not _made.has(key):
		_made[key] = _draw(kind, variant % 4)
	return _made[key]

static func _draw(kind: String, v: int) -> Dictionary:
	var rng := RandomNumberGenerator.new() # its own seed, so the picture is always the same
	rng.seed = hash(kind) + v * 101
	var im := Image.create(SIZE, SIZE, true, Image.FORMAT_RGBA8)
	im.fill(Color(0, 0, 0, 0))
	var n := FastNoiseLite.new()
	n.seed = rng.randi() & 0xffff
	n.frequency = 0.022
	n.fractal_octaves = 4
	var fine := FastNoiseLite.new()
	fine.seed = n.seed + 1
	fine.frequency = 0.11
	var rough := 0.9
	match kind:
		"crack":
			for b in 3:
				var p := Vector2(SIZE * 0.5, SIZE * 0.5) + Vector2(rng.randf_range(-12, 12), rng.randf_range(-12, 12))
				var a := rng.randf_range(-0.4, 0.4) + (PI if b == 1 else 0.0) + (1.1 if b == 2 else 0.0)
				var w := 3.4 if b < 2 else 2.2
				for i in (74 if b < 2 else 36):
					a += rng.randf_range(-0.42, 0.42)
					p += Vector2.from_angle(a) * 1.15
					_dab(im, p, w, Color(0.02, 0.018, 0.016, 0.96))
					_dab(im, p + Vector2(0, w * 1.3), w * 0.7, Color(0.75, 0.72, 0.68, 0.25))
					w = maxf(0.7, w - 0.036)
		"score":
			rough = 0.35
			for i in 26:
				var y := rng.randf_range(0.2, 0.8) * SIZE
				var x0 := rng.randf_range(0.06, 0.35) * SIZE
				var x1 := rng.randf_range(0.6, 0.94) * SIZE
				var deep := rng.randf()
				for x in range(int(x0), int(x1)):
					var t := (x - x0) / (x1 - x0)
					var k := sin(t * PI) * (0.35 + 0.6 * deep)
					_put(im, x, int(y + sin(t * 2.0) * 2.0), Color(0.06, 0.055, 0.05, k))
					_put(im, x, int(y + sin(t * 2.0) * 2.0) + 1, Color(0.86, 0.84, 0.8, k * 0.8))
		_:
			var look: Dictionary = {
				"burn": {"in": Color(0.015, 0.012, 0.01), "out": Color(0.26, 0.15, 0.07), "a": 0.96, "rough": 0.95},
				"wet": {"in": Color(0.02, 0.016, 0.008), "out": Color(0.09, 0.065, 0.02), "a": 0.88, "rough": 0.08},
				"rust": {"in": Color(0.20, 0.07, 0.025), "out": Color(0.55, 0.24, 0.08), "a": 0.95, "rough": 1.0},
				"sludge": {"in": Color(0.62, 0.55, 0.40), "out": Color(0.42, 0.35, 0.22), "a": 0.95, "rough": 0.45}}.get(kind, {"in": Color.BLACK, "out": Color.BLACK, "a": 0.8, "rough": 0.9})
			rough = look.rough
			for y in SIZE:
				for x in SIZE:
					var d := Vector2(x, y).distance_to(Vector2(SIZE, SIZE) * 0.5) / (SIZE * 0.5)
					var k := 0.78 - d + n.get_noise_2d(x, y) * 0.62
					if kind == "wet" and y > SIZE / 2: # it ran down
						k += 0.30 * maxf(0.0, n.get_noise_2d(x * 3.0, 0.0)) * (1.0 - d)
					k += fine.get_noise_2d(x, y) * (0.22 if kind == "rust" else 0.08)
					var a := smoothstep(0.12, 0.26, k)
					if a > 0.0:
						var c: Color = (look.out as Color).lerp(look.in, smoothstep(0.2, 0.55, k))
						c = c.lightened(clampf(fine.get_noise_2d(x * 2.0, y * 2.0) * 0.25, 0.0, 0.2))
						c.a = a * look.a * smoothstep(1.0, 0.86, d)
						im.set_pixel(x, y, c)
	im.generate_mipmaps()
	var orm := Image.create(4, 4, true, Image.FORMAT_RGB8)
	orm.fill(Color(1.0, rough, 0.1))
	orm.generate_mipmaps()
	return {"albedo": ImageTexture.create_from_image(im), "orm": ImageTexture.create_from_image(orm)}

static func _put(im: Image, x: int, y: int, c: Color) -> void:
	if x >= 0 and y >= 0 and x < SIZE and y < SIZE:
		im.set_pixel(x, y, im.get_pixel(x, y).blend(c))

static func _dab(im: Image, p: Vector2, r: float, c: Color) -> void:
	for y in range(int(p.y - r) - 1, int(p.y + r) + 2):
		for x in range(int(p.x - r) - 1, int(p.x + r) + 2):
			var a := clampf(r + 0.5 - Vector2(x, y).distance_to(p), 0.0, 1.0)
			if a > 0.0:
				_put(im, x, y, Color(c.r, c.g, c.b, c.a * a))
