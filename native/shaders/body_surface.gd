class_name BodySurface
extends RefCounted
## The painted metal of one car: what is rusty, filled, primed, sprayed, scratched, dirty and wet, texel by texel.
##
##     var body := BodySurface.dress(car_root, car)              # maps, material, dents. car_root stands still, everything closed
##     var h := body.hit(camera_position, look, 1.4)             # every frame if you like
##     if h: body.stroke("grind", h, delta)                      # while the button is down
##     car.body.metrics = body.measure()                         # when the tool goes down
##     car.body.map = body.save()
##
## Tools: wash, grind, sand, fill, prime, spray, polish. The browser game's names (washer, grinder, primer, paint) work too.
## docs/GRAPHICS_PIPELINE.md explains the maps and what they cost.

## Now and then while a tool works: how much of the body it changed, in percent (what SimGame.body_work wants), and what lies under it,
## as shares of the area touched: {rust, bare, paint, primer, filler, dirt}.
signal worked(tool: String, pct: float, under: Dictionary)
signal measured(metrics: Dictionary)

const TOOLS: Array[String] = ["wash", "grind", "sand", "fill", "prime", "spray", "polish"]
const ALIAS := {"washer": "wash", "grinder": "grind", "primer": "prime", "paint": "spray"}
const RATE := {"wash": 3.6, "grind": 4.2, "sand": 2.0, "fill": 1.5, "prime": 1.0, "spray": 1.0, "polish": 1.2}
const RADIUS := {"wash": 0.34, "grind": 0.13, "sand": 0.09, "fill": 0.08, "prime": 0.26, "spray": 0.24, "polish": 0.11}
const VERSION := 1                 ## of the generator. A save made by another one still loads, only untouched areas may look different
const DENTS := 8
const DRY_TIME := 75.0             ## seconds until a washed car is dry

var car: Dictionary
var root: Node3D
var layout: BodyLayout
var maps: RefCounted               ## BodyGpu, or BodyCpu where there is no graphics card
var material: ShaderMaterial
var nodes: Array[MeshInstance3D] = []
var info := {}                     ## where axles, sills and corners are, in meters
var look := {}                     ## what the maps were made from
var dents: Array[Dictionary] = []  ## {ref: the entry in car.body.dents, at, normal: on the car at rest, radius, depth}
var total := 0.0                   ## square meters that count
var dried := 0.0

var unsaved := false               ## something was done to it since save()

var _odd_area := 0.0
var _last := {}
var _tool := ""
var _open := false                 # strokes that have not been reported
var _wait := 0.0
var _shade: Texture2D          ## baked with the model
var _clock := 0
var _wet := false

# ---------------------------------------------------------------- setting up
## Finds the painted meshes below `car_root`, gives them their maps and material, and loads or makes up their state.
## options: size (texels across, 1024), key (name of the model, so cars of one model share their layout), masks: Texture2D, info: Dictionary
static func dress(car_root: Node3D, car_: Dictionary, options := {}) -> BodySurface:
	var b := BodySurface.new()
	b._set_up(car_root, car_, options)
	return b

func _set_up(car_root: Node3D, car_: Dictionary, o: Dictionary) -> void:
	root = car_root
	car = car_
	layout = BodyLayout.of(root, o.get("key", ""))
	var baked := "res://assets/vehicles/%s_%%s.png" % o.get("key", "")
	if o.has("masks"):
		layout.masks = o.masks
	elif layout.masks == null and ResourceLoader.exists(baked % "masks"):
		layout.masks = load(baked % "masks")
	if ResourceLoader.exists(baked % "ao"):
		_shade = load(baked % "ao")
	for p in layout.pieces:
		nodes.append(root.get_node(p.node) as MeshInstance3D)
	info = guess_info(root, layout)
	info.merge(o.get("info", {}), true)
	if BodyGpu.works():
		maps = BodyGpu.new(layout, o.get("size", 1024))
	else:
		maps = BodyCpu.new(layout, o.get("cpu_size", 64))        # enough for the numbers; there is nothing to look at
	look = look_of(car, layout, info)
	var old: Variant = car.body.get("map")
	var saved: Variant = o.get("saved", old)
	if not (saved is Dictionary and restore(saved)):
		if old is String and old != "":
			from_browser(old)
		else:
			generate()
	_place_dents()
	_make_material()
	(Engine.get_main_loop() as SceneTree).process_frame.connect(_frame)     # the car may not be in the tree yet
	_clock = Time.get_ticks_usec()

## Axles, sills and corners, read from the model: its box, and wheels or wheel mounts if it has any.
static func guess_info(car_root: Node3D, l: BodyLayout) -> Dictionary:
	var b := l.box
	var d := {"nose": -b.position.z, "tail": -b.end.z, "width": b.size.x, "height": b.end.y, "sill": b.position.y + 0.06}
	d.front_axle = lerpf(d.nose, d.tail, 0.18)
	d.rear_axle = lerpf(d.nose, d.tail, 0.77)
	d.wheel = 0.3
	d.arch = 0.36
	var front := []
	var back := []
	for n in car_root.find_children("part_wheel_*", "Node3D", true, false) + car_root.find_children("mount_wheel_*", "Node3D", true, false):
		var t := BodyLayout._above(n as Node3D, car_root) if not n.is_inside_tree() else car_root.global_transform.affine_inverse() * (n as Node3D).global_transform
		if t.origin.y < 0.1 or t.origin.y > 0.6 or absf(t.origin.x) < 0.3:
			continue
		(front if -t.origin.z > lerpf(d.nose, d.tail, 0.5) else back).append(t.origin)
	if front and back:
		d.front_axle = -front[0].z
		d.rear_axle = -back[0].z
		d.wheel = front[0].y
		d.arch = front[0].y * 1.2
	return d

## Everything the generator needs, from the car dictionary of the rules.
static func look_of(c: Dictionary, l: BodyLayout, info_: Dictionary) -> Dictionary:
	var b: Dictionary = c.body
	var level: float = b.rustLevel
	var col := Color(str(c.color))
	var d := info_.duplicate()
	d.seed = int(c.seed)
	d.rust = level
	d.cover = float(b.cover)
	d.dirt = float(b.dirt)
	d.age = clampf(0.12 + level * 0.8, 0.0, 1.0) * (0.45 if float(b.dirt) < 0.06 else 1.0)
	d.color = col
	d.paint = Color(str(b.paint)) if b.get("paint") else col
	d.gloss = 0.97 if b.get("booth") else 0.9
	d.odd_part = _odd_panel(int(c.seed), l) if b.get("mismatch") else -1
	d.odd = Color(str(b.mismatchHex)) if b.get("mismatchHex") else _off_shade(col)
	d.share = [0.24 * pow(level, 1.3), 0.0, 0.0, 0.0]
	return d

static func _odd_panel(seed_value: int, l: BodyLayout) -> int:
	var able := []
	for id: Array in [["door_fl", "door_l", "door_front_l"], ["door_fr", "door_r", "door_front_r"], ["hood"], ["trunk", "hatch", "tailgate"], ["door_rl", "fender_fl", "fender_l"]]:
		for i in l.parts.size():
			if l.parts[i].to_lower() in id:
				able.append(i)
				break
	return able[int(_roll(seed_value) * able.size())] if able else (0 if l.parts.size() == 1 else -1)

## First number of the prototype's generator for a seed.
static func _roll(seed_value: int) -> float:
	var s := (seed_value + 0x6d2b79f5) & 0xffffffff
	var t := ((s ^ (s >> 15)) * (s | 1)) & 0xffffffff
	t ^= (t + (((t ^ (t >> 7)) * (t | 61)) & 0xffffffff)) & 0xffffffff
	return ((t ^ (t >> 14)) & 0xffffffff) / 4294967296.0

## The right color from the wrong decade.
static func _off_shade(c: Color) -> Color:
	var o := c
	o.ok_hsl_h = fposmod(o.ok_hsl_h + 0.014, 1.0)
	o.ok_hsl_s = o.ok_hsl_s * 0.8
	o.ok_hsl_l = minf(0.93, o.ok_hsl_l * 1.07 + 0.03)
	return o

func generate() -> void:
	maps.generate(look)
	_count()

func _count() -> void:
	var t: PackedFloat32Array = maps.measure(look.odd_part)
	total = t[0]
	_odd_area = t[7]

func _make_material() -> void:
	material = (load("res://shaders/car_paint.tres") as ShaderMaterial).duplicate()
	if maps is BodyGpu:
		material.set_shader_parameter("has_state", true)
		for i in 3:
			material.set_shader_parameter(["state_a", "state_b", "state_c"][i], maps.maps[i])
	if _shade:
		material.set_shader_parameter("shade_tex", _shade)
	material.set_shader_parameter("base_color", look.color)
	# Red oxide, as it was in every shop then. On a red car nobody would see where it is, so there it is the gray kind.
	var red: bool = look.color.s > 0.35 and (look.color.h < 0.075 or look.color.h > 0.93)
	material.set_shader_parameter("primer_color", Color(0.50, 0.50, 0.48) if red else Color(0.45, 0.225, 0.18))
	material.set_shader_parameter("metallic_flake", flake_of(car))
	material.set_shader_parameter("wear", clampf(float(car.body.rustLevel) * 0.8 + 0.08, 0.0, 1.0))
	for i in nodes.size():
		nodes[i].set_surface_override_material(layout.pieces[i].surface, material)
		var t: Transform3D = layout.pieces[i].rest
		for k in 3:
			nodes[i].set_instance_shader_parameter(["rest_x", "rest_y", "rest_z"][k], Vector4(t.basis.x[k], t.basis.y[k], t.basis.z[k], t.origin[k]))
	_show_dents()

## A third of the cars came in metallic paint. White never did.
static func flake_of(c: Dictionary) -> float:
	if c.body.has("metallic"):
		return float(c.body.metallic)
	var col := Color(str(c.color))
	return 0.0 if col.get_luminance() > 0.72 else (1.0 if (int(c.seed) / 7) % 100 < 38 else 0.0)

# ---------------------------------------------------------------- finding the spot
## Where a ray meets the paint, in world space: {uv2, position, normal, node, part, rest, rest_normal}, or an empty dictionary.
## Only looks at painted metal. Whoever calls has to check that nothing else is in the way.
func hit(from: Vector3, dir: Vector3, reach := 2.0) -> Dictionary:
	return layout.hit(nodes, from, dir.normalized(), reach)

# ---------------------------------------------------------------- working on it
## One frame of a tool on the metal. `h` comes from hit(). options: radius (m), strength 0..1, gloss 0..1 (how well a spray gun is held),
## color (new paint, defaults to car.body.paint), join (false: do not connect to the last frame)
func stroke(tool: String, h: Dictionary, dt: float, o := {}) -> void:
	tool = ALIAS.get(tool, tool)
	var k := TOOLS.find(tool)
	if k < 0 or h.is_empty():
		return
	var r: float = o.get("radius", RADIUS[tool])
	var power: float = dt * RATE[tool] * o.get("strength", 1.0)
	var from: Vector3 = h.rest
	if o.get("join", true) and _tool == tool and not _last.is_empty() and _last.part == h.part and _last.rest.distance_to(h.rest) < maxf(0.5, r * 3.0):
		from = _last.rest
		var len := from.distance_to(h.rest)
		power *= PI * r / (PI * r + 2.0 * len)     # the same paint over a longer strip
	if tool == "wash":
		if dried > 0.1:
			maps.dry(dried)
			dried = 0.0
		_wet = true
	var color := Color(str(o.color)) if o.has("color") else look.paint as Color
	if tool == "spray" and color != look.paint:
		set_paint(color)
	maps.brush({"tool": k, "from": from, "to": h.rest, "normal": h.rest_normal, "radius": r, "power": power, "color": color, "gloss": o.get("gloss", look.gloss), "parts": _reachable(h.part), "dried": dried})
	if _tool != tool:
		_report()
		if tool != "wash":
			cleared.clear() # grinding makes bare metal, primer wants paint: ask again
	_tool = tool
	_last = h
	_open = true
	unsaved = true

## Is a tool on the metal just now?
func in_use() -> bool:
	return _open

## The tool is off the metal. Reports what the last strokes did.
func lift() -> void:
	_last = {}
	_report()

## Panels a stroke may touch. An open door is not next to the fender any more, though the maps still have it there.
func _reachable(part: int) -> PackedInt32Array:
	var moved := {}
	var inv := root.global_transform.affine_inverse() if root.is_inside_tree() else Transform3D.IDENTITY
	for i in nodes.size():
		if not nodes[i].is_inside_tree():
			continue
		var now := inv * nodes[i].global_transform
		var rest: Transform3D = layout.pieces[i].rest
		if not nodes[i].is_visible_in_tree() or now.origin.distance_to(rest.origin) > 0.004 or now.basis.x.distance_to(rest.basis.x) + now.basis.y.distance_to(rest.basis.y) > 0.01:
			moved[layout.pieces[i].part] = true
	var out := PackedInt32Array([-1, -1, -1])
	if moved.has(part):
		out.fill(0)
		out[mini(part >> 5, 2)] |= 1 << (part & 31)
	else:
		for p: int in moved:
			out[mini(p >> 5, 2)] &= ~(1 << (p & 31))
	return out

## What the strokes since the last report did. Waits for the graphics card; the `worked` signal says the same without waiting.
func work_done() -> Dictionary:
	_open = false
	return _account(maps.take_strokes())

func _report() -> void:
	if not _open:
		return
	_open = false
	var tool := _tool
	maps.take_strokes_later(func(s: PackedInt64Array) -> void:
		var d := _account(s)
		worked.emit(tool, d.pct, d.under))

func _account(s: PackedInt64Array) -> Dictionary:
	var all := maxf(1.0, s[2])
	return {"pct": s[0] * 1e-8 / maxf(total, 1e-6) * 100.0, "rust": s[1] * 1e-8, "under": {"rust": s[1] / all, "bare": s[3] / all, "paint": s[4] / all, "dirt": s[5] / all, "filler": s[6] / all, "primer": s[7] / all}}

func _frame() -> void:
	var now := Time.get_ticks_usec()
	var dt := minf(0.1, (now - _clock) * 1e-6)
	_clock = now
	_wait -= dt
	if _open and _wait <= 0.0:
		_wait = 0.12
		_report()
	if _wet:
		dried += dt / DRY_TIME
		if dried >= 1.0:
			maps.dry(1.0)
			dried = 0.0
			_wet = false
		material.set_shader_parameter("dried", dried)

## The color in the spray gun. Paint already on the car keeps its own.
func set_paint(c: Color) -> void:
	unsaved = true
	look.paint = c
	maps.set_paint(c, look.gloss)

## Paid help: does what `tool` still has to do, or as much as `pct` percent of the body allows, from the nose backwards.
## Returns how much of the body that was. `everything` with "spray" means a full respray.
func finish(tool: String, pct := 100.0, everything := false) -> float:
	unsaved = true
	tool = ALIAS.get(tool, tool)
	var k: int = {"wash": 0, "grind": 1, "prime": 2, "spray": 3}.get(tool, -1)
	if k < 0:
		return 0.0
	var due := left(tool, everything)
	if due <= 0.0:
		return 0.0
	maps.finish(k, minf(1.0, pct / due), everything, look.odd_part)
	return due - left(tool, everything) if pct < due else due

# ---------------------------------------------------------------- numbers for the rules
## Shares of the body, 0..1, by area: rust, hidden, bare, primer, fresh, dirt, odd, old, patchy. Same meaning as in the browser game.
func measure() -> Dictionary:
	return _metrics(maps.measure(look.odd_part))

## The same through the `measured` signal, without waiting for the graphics card.
func measure_later() -> void:
	maps.measure_later(look.odd_part, func(t: PackedFloat32Array) -> void: measured.emit(_metrics(t)))

func _metrics(t: PackedFloat32Array) -> Dictionary:
	total = t[0]
	var n := maxf(t[0], 1e-6)
	var m := {"rust": t[1] / n, "hidden": t[2] / n, "bare": t[3] / n, "primer": t[4] / n, "fresh": t[5] / n, "dirt": t[8] / n, "odd": t[7] / n, "old": t[6] / n}
	var b: Dictionary = car.body
	if b.get("mismatch") and _odd_area > 0.0 and t[7] < _odd_area * 0.15:
		b.mismatch = null
	m["patchy"] = minf(m.fresh, m.old) if b.get("paint") and b.paint != car.color else 0.0
	return m

## The same without waiting: `done` gets the percent a few frames from now, and `measured` tells the rest.
func left_later(tool: String, done: Callable, everything := false) -> void:
	maps.measure_later(look.odd_part, func(t: PackedFloat32Array) -> void:
		measured.emit(_metrics(t))
		done.call(_left_of(t, tool, everything)))

## What is left to do with a tool, in percent of the body. Waits for the graphics card.
func left(tool: String, everything := false) -> float:
	return _left_of(maps.measure(look.odd_part), tool, everything)

func _left_of(t: PackedFloat32Array, tool: String, everything: bool) -> float:
	var i: int = {"wash": 8, "grind": 10, "prime": 11, "spray": 13 if everything else 12}.get(ALIAS.get(tool, tool), 0)
	return t[i] / maxf(t[0], 1e-6) * 100.0 if i else 0.0

## Where `tool` still has something to do, as near as possible to `from` (in the world): `done` gets {at, out} a few frames from now, or {}.
## Only metal that is seen from outside and that you can get at.
var given_up := {}  ## tool -> places that were worked on and would not change
var cleared := {}   ## tool -> true: nothing left that a hand can get at, whatever the measuring says about folds and lips

func nearest_left(tool: String, from: Vector3, done: Callable) -> void:
	tool = ALIAS.get(tool, tool)
	maps.read_later(_near_read.bind(tool, from, done))

## The car may be sold, and whoever asked may be gone, by the time the graphics card answers.
func _near_read(m: Array, tool: String, from: Vector3, done: Callable) -> void:
	if is_instance_valid(root) and root.is_inside_tree() and nodes.all(is_instance_valid) and done.is_valid():
		done.call(_nearest_in(m, tool, from))

func _nearest_in(m: Array, tool: String, from: Vector3) -> Dictionary:
	var a: PackedByteArray = m[0]
	var b: PackedByteArray = m[1]
	var across: int = maps.size
	var heaps := {} # places close together count as one: a single grain at a seam is nothing to send anybody to
	for s: Array in _places():
		var uv: Vector2 = s[3]
		var x := clampi(int(uv.x * across), 0, across - 1)
		var y := clampi(int(uv.y * across), 0, across - 1)
		if not Geometry2D.point_is_inside_triangle(Vector2(x + 0.5, y + 0.5) / across, s[5], s[6], s[7]):
			continue # at the rim of a patch the map holds what is next to it there, and that can be the other side of the car
		var i := (y * across + x) * 4
		var painted := a[i + 3] > 127 or b[i] > 127
		var rusty := a[i] > int(BodyCpu.SHOW * 255.0) and not painted and a[i + 1] <= 127
		var due := false
		match tool:
			"wash": due = b[i + 2] > 38
			"grind": due = rusty
			"prime": due = not painted and not rusty and a[i + 2] <= 127
			"spray": due = not painted and a[i + 2] > 127
		if not due:
			continue
		var k := Vector3i(((s[4] as Vector3) / 0.16).floor())
		if not heaps.has(k):
			heaps[k] = [0, s]
		heaps[k][0] += 1
	var all := []
	for h: Array in heaps.values():
		var s: Array = h[1]
		var n := nodes[s[0]]
		var out: Vector3 = (n.global_basis * (s[2] as Vector3)).normalized()
		if out.y < -0.5:
			continue
		var at: Vector3 = n.global_transform * (s[1] as Vector3)
		var far := from.distance_to(at) + (0.7 if out.dot(from - at) < 0.0 else 0.0) + (0.5 if out.y < -0.2 else 0.0) + 1.2 * (1.0 - minf(1.0, h[0] / 8.0)) # rather a whole patch than a thin line under an edge
		all.append([far, at, out])
	all.sort_custom(func(x: Array, y: Array) -> bool: return x[0] < y[0])
	var floor_: float = root.global_position.y
	for c: Array in all: # behind a lip or in a fold no tool gets at it, and nobody can point at it
		var at: Vector3 = c[1]
		var local := root.to_local(at)
		if given_up.get(tool, []).any(func(p: Vector3) -> bool: return p.distance_to(local) < 0.05):
			continue
		var h := hit(at + c[2] * 0.25, -c[2], 0.4)
		if h.is_empty() or h.position.distance_to(at) > 0.02 or h.normal.dot(c[2]) < 0.5:
			continue
		var away := Vector3(c[2].x, 0, c[2].z)
		if away.length() < 0.3:
			away = Vector3(at.x - root.global_position.x, 0, at.z - root.global_position.z)
		for step: float in [0.7, 1.1]: # standing up: what can only be seen from the floor is done in passing
			var eye := at + away.normalized() * step
			eye.y = maxf(floor_ + 1.65, at.y - 0.4)
			var seen := hit(eye, (at - eye).normalized(), 2.5)
			if seen.is_empty() or seen.position.distance_to(at) > 0.03 or seen.normal.dot(c[2]) < 0.2: # not the other side of the same door
				continue
			var side := (at - eye).cross(Vector3.UP).normalized() * 0.05
			var up := side.cross((at - eye).normalized())
			var wide := 0 # a lip as thin as a finger is nothing to aim at either
			for o: Vector3 in [side, -side, up, -up]:
				var h2 := hit(eye, (at + o - eye).normalized(), 2.5)
				wide += int(not h2.is_empty() and h2.position.distance_to(at) < 0.12)
			if wide >= 3:
				cleared.erase(tool)
				return {"at": at, "out": c[2]}
	cleared[tool] = true
	return {}

## Points spread over the outside of the body, one for every few square centimeters: [piece, place, outward, uv2, place on the car, and the three corners in uv2].
func _places() -> Array:
	if layout.has_meta(&"places"):
		return layout.get_meta(&"places")
	var out := []
	var each := 0.0025
	var over := 0.0
	var k := 0
	for i in layout.pieces.size():
		var p: Dictionary = layout.pieces[i]
		var P: PackedVector3Array = p.at
		var N: PackedVector3Array = p.normal
		var U: PackedVector2Array = p.uv2
		for t in range(0, P.size(), 3):
			if p.open[t] < 0.5:
				continue
			over += (P[t + 1] - P[t]).cross(P[t + 2] - P[t]).length() * 0.5
			while over > each:
				over -= each
				k += 1
				var x := sqrt(fposmod(k * 0.618034, 1.0))
				var y := fposmod(k * 0.754878, 1.0)
				var w := Vector3(1.0 - x, x * (1.0 - y), x * y)
				var at := P[t] * w.x + P[t + 1] * w.y + P[t + 2] * w.z
				out.append([i, at, (N[t] + N[t + 1] + N[t + 2]).normalized(), U[t] * w.x + U[t + 1] * w.y + U[t + 2] * w.z, (p.rest as Transform3D) * at, U[t], U[t + 1], U[t + 2]])
	layout.set_meta(&"places", out)
	return out

## Things only the workshop cares about: {gloss: average shine of the paint, runs: share sprayed too thick, filler: share with filler in it}
func finish_quality() -> Dictionary:
	var t: PackedFloat32Array = maps.measure(look.odd_part)
	return {"gloss": t[14] / maxf(t[5] + t[6], 1e-6), "runs": t[15] / maxf(t[0], 1e-6), "filler": t[9] / maxf(t[0], 1e-6)}

## One night: metal painted without primer starts to rust again, and paint over rust fails in clusters. `chance` is a SimRng or a number.
func night(_day: int, chance: Variant) -> void:
	unsaved = true
	maps.night(int(chance.whole(1, 1000000000)) if chance is Object else int(chance))

## What is under one point: {rust, filler, primer, old, coat, gloss, dirt, scratch, wet, color, top}. For the magnet and the paint gauge.
## Waits for the graphics card (about a frame). `done` makes it arrive later instead, without waiting.
func probe(h: Dictionary, done := Callable()) -> Dictionary:
	if h.is_empty():
		return {}
	if maps is BodyGpu:
		return maps.probe(h.uv2, done)
	var b: Array[PackedByteArray] = maps.read()
	var i := (clampi(int(h.uv2.y * maps.size), 0, maps.size - 1) * int(maps.size) + clampi(int(h.uv2.x * maps.size), 0, maps.size - 1)) * 4
	var d := describe_texel(b[0].slice(i, i + 4), b[1].slice(i, i + 4), b[2].slice(i, i + 4))
	if done.is_valid():
		done.call(d)
	return d

static func describe_texel(a: PackedByteArray, b: PackedByteArray, c: PackedByteArray) -> Dictionary:
	var d := {"rust": a[0] / 255.0, "filler": a[1] / 255.0, "primer": a[2] / 255.0, "old": a[3] / 255.0, "coat": b[0] / 255.0, "gloss": b[1] / 255.0, "dirt": b[2] / 255.0, "scratch": b[3] / 255.0, "color": Color8(c[0], c[1], c[2]), "wet": c[3] / 255.0}
	d.top = "fresh" if d.coat > 0.5 else "paint" if d.old > 0.5 else "filler" if d.filler > 0.5 and d.primer <= 0.5 else "primer" if d.primer > 0.5 else "rust" if d.rust > BodyCpu.SHOW else "metal"
	return d

# ---------------------------------------------------------------- saving
## Fits into a JSON save as car.body.map. Only holds what differs from the car as it was found, so a car nobody touched costs almost nothing.
func save() -> Dictionary:
	unsaved = false
	var raw: PackedByteArray = maps.pack(look)
	var used := raw.count(0) < raw.size()
	return {"v": 1, "gen": VERSION, "size": maps.size, "raw": raw.size() if used else 0, "paint0": (look.paint as Color).to_html(false), "odd": _odd_area,
		"found": {"rust": look.rust, "cover": look.cover, "dirt": look.dirt, "age": look.age, "share": look.share.duplicate(), "odd_part": look.odd_part},
		"data": Marshalls.raw_to_base64(raw.compress(FileAccess.COMPRESSION_ZSTD)) if used else ""}

## Puts a saved state back. False if it cannot be read; the car then looks as it was found.
func restore(d: Dictionary) -> bool:
	if int(d.get("v", 0)) != 1:
		return false
	if d.get("found") is Dictionary:
		look.merge(d.found, true)
		look.odd_part = int(look.odd_part)
		return _lay(d)
	# Up to 0.2.7 nobody wrote down what the car was made from, and one of yours was made anew from its numbers at every start: with rust added
	# each time. So try it both ways and keep what is nearer to those numbers.
	var m: Variant = car.body.get("metrics")
	var map: Variant = car.body.get("map")
	if not _lay(d):
		return false
	if map is String and map != "" and m is Dictionary:
		var plain := look.duplicate(true)
		var off := INF if map == SimSave.FROM_BROWSER else _far_from(m)
		if off > 0.01:
			from_browser(map)
			_lay(d)
			if _far_from(m) >= off:
				look = plain
				_lay(d)
	return true

## How far the maps are from the numbers in a save.
func _far_from(m: Dictionary) -> float:
	var t: PackedFloat32Array = maps.measure(look.odd_part)
	var far := 0.0
	for k: Array in [["rust", 1], ["hidden", 2], ["bare", 3], ["primer", 4], ["fresh", 5], ["dirt", 8]]:
		far += absf(t[k[1]] / maxf(t[0], 1e-6) - float(m.get(k[0], 0.0)))
	return far

## The car as it was found, and your work on top.
func _lay(d: Dictionary) -> bool:
	generate()
	if int(d.raw) == 0:
		return true
	var raw := Marshalls.base64_to_raw(d.data).decompress(int(d.raw), FileAccess.COMPRESSION_ZSTD)
	if raw.size() != int(d.size) * int(d.size) * 12:
		return false
	maps.unpack(raw, int(d.size))
	return true

## A car from a browser save. Its grid only makes sense together with the browser game's model of the car: the bytes have no positions, and
## the new bodies have another shape. What carries over is what the rules care about: how much is rusty, hidden, bare, primed, fresh and dirty.
func from_browser(map: String) -> void:
	var m := browser_shares(map if map.length() > 64 else "")        # SimSave only leaves a word here, and the numbers in metrics
	if car.body.get("metrics") is Dictionary:
		for k: String in m:
			m[k] = float(car.body.metrics.get(k, m[k]))
	var rusty: float = m.rust + m.hidden
	look.share = [rusty, m.bare, m.primer, m.fresh]
	look.cover = m.hidden / rusty if rusty > 0.0 else 0.0
	var lo := 0.0
	var hi := 1.6
	for i in 8:                        # the generator turns `dirt` into dirt; find the one that gives the measured amount
		look.dirt = (lo + hi) * 0.5
		maps.generate(look)
		if maps.measure(look.odd_part)[8] / maxf(total, maps.measure(look.odd_part)[0]) < m.dirt:
			lo = look.dirt
		else:
			hi = look.dirt
	_count()

## Counts the texels of a browser save: two bytes each, rust depth and kind in the first, dirt in the second.
static func browser_shares(map: String) -> Dictionary:
	var b := Marshalls.base64_to_raw(map)
	var m := {"rust": 0.0, "hidden": 0.0, "bare": 0.0, "primer": 0.0, "fresh": 0.0, "dirt": 0.0}
	for i in range(0, b.size() - 1, 2):
		var rust := (b[i] & 0xf0) > 46
		var kind := (b[i] >> 1) & 7
		if rust:
			m["hidden" if kind >= 4 else "rust"] += 1.0
		elif kind == 0:
			m.bare += 1.0
		if kind == 1:
			m.primer += 1.0
		if kind == 4 or kind == 5:
			m.fresh += 1.0
		m.dirt += b[i + 1] / 255.0
	for k: String in m:
		m[k] /= maxf(1.0, b.size() / 2.0)
	return m

# ---------------------------------------------------------------- dents
## Dents sit where cars get hit: on the sides, between the sill and the belt line, clear of the wheels. Same seed, same place.
func _place_dents() -> void:
	dents.clear()
	for d: Dictionary in car.body.dents:
		_add_dent(d)

func _add_dent(d: Dictionary) -> void:
	if dents.size() >= DENTS:
		return
	var at := Vector3.ZERO
	var out := Vector3.ZERO
	if d.has("at"):
		at = Vector3(d.at[0], d.at[1], d.at[2])
		out = Vector3(d.n[0], d.n[1], d.n[2])
	else:
		var rng := RandomNumberGenerator.new()
		rng.seed = int(d.seed)
		var spots := _side_metal()
		for tries in 60:
			if spots.is_empty():
				break
			var s: Array = spots[spots.bsearch_custom(rng.randf() * float(spots[-1][2]), func(a: Array, want: float) -> bool: return a[2] < want)]
			at = s[0]
			out = s[1]
			var clear := true
			for other in dents:
				clear = clear and other.at.distance_to(at) > (float(d.size) + other.radius) * 0.8
			if clear:
				break
	dents.append({"ref": d, "at": at, "normal": out, "radius": float(d.size) * 0.62, "depth": float(d.size) * float(d.get("deep", 0.09))})

## Where other cars, posts and shopping carts leave dents: [place, outward, area so far], so a pick is as likely as a spot is big.
## Only metal that can be seen from outside. A car has as much metal again inside its doors and fenders.
func _side_metal() -> Array:
	if layout.has_meta(&"sides"):
		return layout.get_meta(&"sides")
	var out := []
	var sum := 0.0
	for p in layout.pieces:
		var P: PackedVector3Array = p.at
		var N: PackedVector3Array = p.normal
		for t in range(0, P.size(), 3):
			if p.open[t] < 0.5:
				continue
			var at: Vector3 = p.rest * ((P[t] + P[t + 1] + P[t + 2]) / 3.0)
			var n: Vector3 = (p.rest.basis * (N[t] + N[t + 1] + N[t + 2])).normalized()
			if absf(n.y) > 0.4 or n.x * at.x < 0.0 or at.y < info.sill + 0.2 or at.y > info.height * 0.62:
				continue
			if Vector2(-at.z - info.front_axle, at.y - info.wheel).length() < info.arch + 0.08 or Vector2(-at.z - info.rear_axle, at.y - info.wheel).length() < info.arch + 0.08:
				continue
			sum += (P[t + 1] - P[t]).cross(P[t + 2] - P[t]).length() * 0.5
			out.append([at, n, sum])
	if out.is_empty():
		var p: Dictionary = layout.pieces[0]
		out.append([p.rest * p.at[0], (p.rest.basis * p.normal[0]).normalized(), 1.0])
	layout.set_meta(&"sides", out)
	return out

func _show_dents() -> void:
	var a := PackedVector4Array()
	var b := PackedVector4Array()
	for i in DENTS:
		var d: Dictionary = dents[i] if i < dents.size() else {}
		var out := float(d.ref.out) if d else 1.0
		a.append(Vector4(d.at.x, d.at.y, d.at.z, d.radius * lerpf(1.0, 0.75, out)) if d else Vector4(0, -99, 0, 0.01))
		b.append(Vector4(d.normal.x, d.normal.y, d.normal.z, d.depth * (1.0 - out)) if d else Vector4.ZERO)
	material.set_shader_parameter("dent_at", a)
	material.set_shader_parameter("dent_out", b)
	material.set_shader_parameter("dent_count", dents.size())

## The dent under a hit, or -1.
func dent_at(h: Dictionary) -> int:
	var best := -1
	var near := 1e9
	for i in dents.size():
		var d: float = dents[i].at.distance_to(h.rest) if h else 1e9
		if d < dents[i].radius and d < near and float(dents[i].ref.out) < 1.0:
			near = d
			best = i
	return best

## Pulls a dent out by `amount` of its depth. True once it is gone.
func pull_dent(i: int, amount: float) -> bool:
	unsaved = true
	if i < 0 or i >= dents.size():
		return false
	var r: Dictionary = dents[i].ref
	r.out = minf(1.0, float(r.out) + amount)
	_show_dents()
	return r.out >= 1.0

## Something hit the car. Adds a dent of `size` meters and tells car.body.dents, so the price knows too. Returns its number, or -1 if the car has eight.
func push_dent(h: Dictionary, size: float, deep := 0.09) -> int:
	unsaved = true
	if h.is_empty() or dents.size() >= DENTS:
		return -1
	var d := {"seed": 0, "size": size, "out": 0.0, "deep": deep, "at": [h.rest.x, h.rest.y, h.rest.z], "n": [h.rest_normal.x, h.rest_normal.y, h.rest_normal.z]}
	car.body.dents.append(d)
	_add_dent(d)
	_show_dents()
	return dents.size() - 1

## Rain, 0..1, on top of what a wash leaves.
func set_rain(amount: float) -> void:
	material.set_shader_parameter("rain", amount)
