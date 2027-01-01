class_name Weld
extends "res://mech/meters/ramps.gd"
## A rotten chassis rail. Up on the ramps, you on your back under it: grind until there is only bright metal, hold a plate over the hole, run the
## torch once round its edge, black sealer on top. Then the other hole. Every drop of the bead remembers how long the arc stood on it: too fast
## and it leaves a gap, too slow and it burns through.

const STEP_HEAT := 4.0    ## how fast it gets hot under the arc. At 4 cm a second a drop comes out right
const THIN := 0.55        ## less than this does not hold
const WIDE := 3.4         ## from here on it is too much
const HOLE := 6.0         ## and here it falls through
const SPOT := [1.0, 0.6, 0.2]
const COOL := 1.6         ## seconds until it does not glow any more
const ARC := Color("cfe4ff")

enum Stage { GRIND, PLATE, WELD, SEAL, DONE }

var stage := Stage.GRIND
var rotten := false
var patch: RailPatch      ## the one you are at
var score := []           ## one for each hole
var _holes: Array[int] = []
var _patches := {}        ## place: RailPatch
var _spots := {}          ## place: [z, way]
var _look := {}
var _rust := {}           ## place: the decal of the hole
var _ground := PackedFloat32Array()
var _black := PackedFloat32Array()
var _last := -1           ## the drop the arc is at
var _burnt := false
var _hold := 0.0          ## how near the plate is to where it goes, 1 is on it
var _said := false
var _grinder: Node3D
var _gun: Node3D
var _torch: Node3D
var _arc := OmniLight3D.new()
var _spark: ToolFx
var _splash: ToolFx
var _mist: ToolFx
var _mask: ColorRect
var _star: Sprite2D
var _tool_at := Vector3.ZERO

static func refusal(c: Car) -> String:
	c.add_engine()
	if c.asm and c.asm.state.get("raised", "") != "":
		return "It has to stand on its wheels for that. Let it down first."
	if c.asm and Lifting.missing(c):
		return "It is missing a wheel."
	return "" if c.visible_signs.rot_places() else "You cannot get at its rails."

func begin() -> void:
	rotten = r.has("frameRot")
	places = []
	for row: Array in car.visible_signs.rot_places():
		_spots["edge" if row[1].x < 0.0 else "under"] = row
	for p: String in ["under", "edge"]:
		if _spots.has(p):
			places.append(p)
	_build()
	await super()

func _build() -> void:
	_grinder = add(Node3D.new()) as Node3D
	_put(_grinder, "tool_grinder")
	_gun = add(Node3D.new()) as Node3D
	_put(_gun, "tool_spray_gun")
	_torch = add(Node3D.new()) as Node3D
	var nozzle := MechShapes.new()
	nozzle.lathe([Vector2(0.0058, 0.004), Vector2(0.0075, 0.004), Vector2(0.0088, 0.012), Vector2(0.0088, 0.044), Vector2(0.0070, 0.048)], 24)
	shape(_torch, nozzle, mat("b98a4e", 1.0, 0.32))
	var wire := MechShapes.new()
	wire.lathe([Vector2(0.0006, -0.004), Vector2(0.0006, 0.012), Vector2(0.0024, 0.012), Vector2(0.0024, 0.018)], 8)
	shape(_torch, wire, mat("c07a4a", 1.0, 0.3))
	var neck := MechShapes.new()
	neck.pipe(MechShapes.curve([Vector3(0, 0.044, 0), Vector3(0, 0.075, 0), Vector3(0.012, 0.105, 0), Vector3(0.045, 0.128, 0)]), 0.0062, 14)
	shape(_torch, neck, mat("8d8f90", 1.0, 0.35))
	var grip := MechShapes.new()
	grip.pipe(MechShapes.curve([Vector3(0.040, 0.125, 0), Vector3(0.085, 0.146, 0), Vector3(0.150, 0.156, 0)]), 0.0135, 16)
	shape(_torch, grip, mat("2a2d30", 0.0, 0.6))
	var hose := MechShapes.new()
	hose.pipe(MechShapes.curve([Vector3(0.145, 0.156, 0), Vector3(0.26, 0.165, 0), Vector3(0.42, 0.09, 0.03), Vector3(0.60, -0.15, 0.05)]), 0.0075, 10)
	shape(_torch, hose, mat("1c1e20", 0.0, 0.75))
	for n: Node3D in [_grinder, _gun, _torch]:
		n.visible = false
		MyHands.mine(n)
	_arc.light_color = ARC
	_arc.omni_range = 0.9
	_arc.omni_attenuation = 1.4
	_arc.visible = false
	add(_arc)
	_spark = add(ToolFx.make("grind")) as ToolFx
	_splash = add(ToolFx.make("sparks")) as ToolFx
	_mist = add(ToolFx.make("prime")) as ToolFx
	_mist.set_color(RailPatch.BLACK)
	var glass := add(CanvasLayer.new()) as CanvasLayer # the mask goes dark by itself while the arc burns
	glass.layer = 0
	_mask = ColorRect.new()
	_mask.color = Color(0.0, 0.020, 0.012, 0.0)
	_mask.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_mask.set_anchors_preset(Control.PRESET_FULL_RECT)
	glass.add_child(_mask)
	var g := Gradient.new() # and the arc is all you see well through it
	g.offsets = [0.0, 0.07, 0.16, 0.45, 1.0]
	g.colors = [Color(1, 1, 1, 1), Color(0.96, 1, 0.98, 1), Color(0.62, 0.95, 0.80, 0.55), Color(0.30, 0.62, 0.48, 0.14), Color(0, 0, 0, 0)]
	var round_ := GradientTexture2D.new()
	round_.gradient = g
	round_.fill = GradientTexture2D.FILL_RADIAL
	round_.fill_from = Vector2(0.5, 0.5)
	round_.fill_to = Vector2(1.0, 0.5)
	round_.width = 256
	round_.height = 256
	_star = Sprite2D.new()
	_star.texture = round_
	var add_mix := CanvasItemMaterial.new()
	add_mix.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	_star.material = add_mix
	_star.visible = false
	glass.add_child(_star)

static func _put(n: Node3D, model: String) -> void:
	var it := MyHands._model(model)
	if it:
		n.add_child(it)

# ---------- where the holes are ----------

## Called by the ramps once the car stands on top.
func _find(_place_: String) -> void:
	if _patches.is_empty():
		if rotten: # it may lie under fresh sealer. Up here with a lamp you see it all the same
			car.visible_signs._print_on("rottenRail", true, car.visible_signs._rot)
		var metal := Grip.around(car, car.global_transform * AABB(Vector3(-1.1, -0.6, -1.3), Vector3(1.6, 1.4, 2.6)), _ramps)
		for id: String in places:
			var p := RailPatch.new(car, _spots[id][0], _spots[id][1])
			made.append(p.root)
			_patches[id] = p
			_look[id] = _best_eye(p, metal)
		var decals: Array = car.visible_signs._prints.get("rottenRail", []) if rotten else []
		for d: Decal in decals:
			var at := car.to_local(d.global_position).z
			for id: String in places:
				if absf(at - float(_spots[id][0])) < 0.05:
					_rust[id] = d
	patch = _patches[_place()]
	points[_place()] = [{"id": "hole", "at": _mid()}]
	if not rotten:
		return
	var dice := RandomNumberGenerator.new()
	dice.seed = r.seed_value + here
	patch.make_ground(dice)
	_ground.resize(patch.ground.at.size())
	_ground.fill(0.0)
	stage = Stage.GRIND
	_last = -1
	_hold = 0.0

func _mid(lift := 0.0) -> Vector3:
	var c := patch.middle()
	return patch.world(patch.point(c.x, c.y, lift))

## From under the middle of the car, or for the one round the corner from under the sill beside it.
func _best_eye(p: RailPatch, metal: Array) -> Transform3D:
	var c := p.point(p.middle().x, p.middle().y)
	var n := p.normal(p.middle().x, p.middle().y)
	var eyes: Array[Vector3] = []
	for far: float in [0.36, 0.44, 0.54]:
		for a: float in [-0.7, -0.35, 0.0, 0.35, 0.7]:
			for b: float in [0.35, 0.6, 0.9] if not p.edge else [-0.7, -1.0]:
				for down: float in [1.0] if not p.edge else [0.5, 0.8, 1.1]:
					var e := c + Vector3(b, -down, a).normalized() * far
					if e.y > 0.16 - HIGH:
						eyes.append(car.to_global(e))
	if eyes.is_empty():
		eyes.append(car.to_global(c + (n + Vector3(0.4, 0, 0)).normalized() * 0.4))
	var see := []
	for uv: Vector2 in [Vector2(-p.half, p.v0), Vector2(p.half, p.v0), Vector2(p.half, p.v1), Vector2(-p.half, p.v1), Vector2(0, p.v0), Vector2(0, p.v1), p.middle()]:
		see.append([car.to_global(p.point(uv.x, uv.y, 0.012)), 1.0])
	var eye := Grip.best_eye(metal, eyes, see, func(e: Vector3) -> float:
		var d := (car.to_local(e) - c)
		return (1.0 - d.normalized().dot(n)) * 2.0 + absf(d.length() - 0.44) * 1.5 + absf(d.normalized().z) * 0.5)
	return Transform3D(Basis.looking_at(car.to_global(c) - eye, Vector3.UP), eye)

# ---------- your hand on the metal ----------

## The point of a skin nearest to your hand: {i, at (world), out, px}. `open` leaves out what is done already.
func _touch(s: RailPatch.Sheet, open := Callable()) -> Dictionary:
	var best := {}
	var near := INF
	for i in s.at.size():
		if open.is_valid() and not open.call(i):
			continue
		var at := patch.world(s.at[i])
		if m.camera.is_position_behind(at):
			continue
		var d := m.camera.unproject_position(at).distance_squared_to(m.cursor)
		if d < near:
			near = d
			best = {"i": i, "at": at}
	if best:
		best.px = sqrt(near) / (m._screen().y / 1080.0)
		best.out = (patch.root.global_basis * s.out[best.i]).normalized()
	return best

func _on_plate(i: int) -> bool: # what will lie under the plate has to be bright, the rest is not needed
	var uv := patch.ground.uv[i]
	return absf(uv.x) <= patch.half + 0.004 and uv.y >= patch.v0 - 0.004 and uv.y <= patch.v1 + 0.004

func _cell() -> Dictionary:
	var best := -1
	var near := INF
	for i in patch.cells.size():
		var at := patch.world(patch.cell_at(i))
		if m.camera.is_position_behind(at):
			continue
		var d := m.camera.unproject_position(at).distance_squared_to(m.cursor)
		if d < near:
			near = d
			best = i
	return {"i": best, "px": sqrt(near) / (m._screen().y / 1080.0)}

func _next_cell() -> int:
	var n := patch.cells.size()
	var from := maxi(_last, 0) if _last >= 0 else int(_cell().i)
	for k in n:
		var i := (from + k) % n
		if patch.heat[i] < (0.9 if m.auto else THIN):
			return i
	return -1

func _share(list: PackedFloat32Array, counts := Callable()) -> float:
	var n := 0
	var all := 0.0
	for i in list.size():
		if not counts.is_valid() or counts.call(i):
			n += 1
			all += minf(list[i], 1.0)
	return all / maxf(n, 1)

func _welded() -> float:
	var n := 0
	for h in patch.heat:
		n += int(h >= THIN)
	return float(n) / maxi(1, patch.heat.size())

# ---------- the work ----------

func calm() -> float:
	return 0.45 if stage == Stage.WELD else 1.0

func next() -> Dictionary:
	if up < 1.0:
		return super()
	if _settle > 0 or m.walking() or done() or patch == null or not rotten:
		return {}
	match stage:
		Stage.GRIND:
			var t := _touch(patch.ground, func(i: int) -> bool: return _ground[i] < 0.85 and _on_plate(i))
			return {"id": "hole", "at": t.at if t else _mid(), "hold": {"use": true}, "sweep": true, "prompt": {"action": "use", "verb": "Grind", "name": "until it is bright all round", "hold": 1.0}}
		Stage.PLATE:
			return {"id": "hole", "at": _mid(), "hold": {"use": "tap"}, "prompt": {"action": "use", "how": "Put the plate over the hole"}}
		Stage.WELD:
			var i := _next_cell()
			return {"id": "seam", "at": patch.world(patch.cell_at(i)) if i >= 0 else _mid(), "hold": {"use": true}, "sweep": true, "prompt": {"action": "use", "verb": "Weld", "name": "slowly along the edge of the plate, all the way round", "hold": 1.0}}
		Stage.SEAL:
			var t := _touch(patch.plate, func(i: int) -> bool: return _black[i] < 0.85)
			return {"id": "hole", "at": t.at if t else _mid(), "hold": {"use": true}, "sweep": true, "prompt": {"action": "use", "verb": "Spray", "name": "sealer over all of it", "hold": 1.0}}
	return {}

func tick(dt: float) -> void:
	if up < 1.0 or _settle > 0:
		super(dt)
		return
	_light.light_energy = move_toward(_light.light_energy, 1.5, dt * 6.0) # your face is an arm's length away: more burns the picture white
	points[_place()] = [{"id": "hole", "at": _mid()}]
	_shine(dt)
	_cool(dt)
	if not rotten:
		if not m.walking():
			_pause += dt
			if _pause > 0.8 and result == "":
				result = "fine"
				m.say("You tap along the rail with a hammer. It rings all the way: there is nothing to weld here.", "good")
		return
	var on := false
	if not m.walking() and not done():
		match stage:
			Stage.GRIND: on = _grind(dt)
			Stage.PLATE: _place_plate(dt)
			Stage.WELD: on = _weld(dt)
			Stage.SEAL: on = _seal(dt)
			Stage.DONE:
				_pause -= dt
				if _pause < 0.0:
					_go_on()
	_tools(on, dt)

func _grind(dt: float) -> bool:
	var t := _touch(patch.ground)
	_hand(t, dt)
	if t.is_empty() or t.px > Meters.NEAR or not m.held_down("use"):
		return false
	var p: Vector3 = patch.ground.at[t.i]
	for i in _ground.size():
		var d := patch.ground.at[i].distance_to(p)
		if d < 0.030 and _ground[i] < 1.0:
			_ground[i] = minf(1.0, _ground[i] + dt * m.squeeze("use") * 6.5 * (1.0 - d / 0.034))
			var c := RailPatch.BRIGHT * (0.86 + 0.14 * sin(i * 12.9898))
			patch.ground.paint(i, Color(c, smoothstep(0.1, 0.8, _ground[i])))
	patch.ground.draw()
	var share := _share(_ground, _on_plate)
	patch.hole.transparency = 1.0 - smoothstep(0.1, 0.5, share)
	if _rust.has(_place()):
		(_rust[_place()] as Decal).modulate.a = 1.0 - smoothstep(0.35, 1.0, share)
	if share > 0.93:
		stage = Stage.PLATE
		patch.make_plate()
		patch.plate.position = patch.normal(patch.middle().x, patch.middle().y) * 0.07
		m.sound("tool_put", _mid(), -8.0)
	return true

func _place_plate(dt: float) -> void:
	var c := patch.middle()
	var n := patch.normal(c.x, c.y)
	var on := m.reach([{"id": "hole", "at": _mid()}], "hole" if _hold > 0.0 else "") == "hole"
	# It is in your hand: a little off the rail, and it goes where the hand goes.
	var free := n * 0.055
	var hand := m.camera.project_position(m.cursor, maxf(0.12, -(m.camera.global_transform.affine_inverse() * _mid(0.055)).z))
	free += (patch.root.global_transform.affine_inverse() * hand - patch.point(c.x, c.y, 0.055)).limit_length(0.12)
	if on and m.pressed("use"):
		_hold = 0.001
	if _hold > 0.0:
		_hold = minf(1.0, _hold + dt / 0.18)
	patch.plate.position = (patch.plate.position.lerp(free, 1.0 - exp(-16.0 * dt))) * (1.0 - _hold)
	if _hold >= 1.0:
		patch.plate.position = Vector3.ZERO
		m.sound("part_seat", _mid())
		patch.make_bead()
		_last = -1
		_burnt = false
		stage = Stage.WELD

func _weld(dt: float) -> bool:
	var t := _cell()
	var i: int = t.i
	var push := m.squeeze("use")
	var near: bool = i >= 0 and t.px < Meters.NEAR * 1.2
	_hand({"at": patch.world(patch.cell_at(i, RailPatch.T)), "out": (patch.root.global_basis * patch.normal(patch.cells[i].x, patch.cells[i].y)).normalized(), "px": t.px} if near else {}, dt)
	if not near or push < 0.05:
		_last = -1 if not near else _last
		return false
	var n := patch.cells.size()
	var from := i if _last < 0 else _last
	var gap := posmod(i - from + n / 2, n) - n / 2
	if absi(gap) > 12: # it jumped across
		gap = 0
	var steps := absi(gap) + 1
	for s in steps:
		var c := posmod(i - signi(gap) * s, n)
		for k in range(-2, 3):
			var j := posmod(c + k, n)
			patch.heat[j] += dt * STEP_HEAT * SPOT[absi(k)] / steps
			patch.hot[j] = maxf(patch.hot[j], SPOT[absi(k)])
			if patch.heat[j] > HOLE and not _burnt:
				_burnt = true
				m.sound("gasket_scrape", _mid(), -6.0, 0.6)
				m.say("Too slow. It burned through there. Keep moving.", "warn")
	_last = i
	if _welded() >= 1.0:
		score.append(_judge())
		_holes.append(_burned())
		_black.resize(patch.plate.at.size())
		_black.fill(0.0)
		stage = Stage.SEAL
		m.read_off.emit("weld:" + _place(), "Weld closed: %s" % _word(score[-1], _holes[-1]))
	return true

func _judge() -> float:
	var all := 0.0
	for h in patch.heat:
		all += 1.0 if h <= WIDE else 0.5 if h <= HOLE else 0.0
	return all / patch.heat.size()

func _burned() -> int:
	var n := 0
	for h in patch.heat:
		n += int(h > HOLE)
	return n

static func _word(v: float, holes: int) -> String:
	return "burned through in places" if holes > 0 else "even all round" if v > 0.93 else "thick, but it will hold"

func _cool(dt: float) -> void:
	if patch == null or patch.hot.is_empty():
		return
	for i in patch.hot.size():
		if patch.hot[i] > 0.0:
			patch.hot[i] = maxf(0.0, patch.hot[i] - dt / COOL)
			patch.show_cell(i)
	if stage == Stage.DONE: # the sealer runs into what is still pale
		for i in patch.cells.size():
			patch.tint(i, patch.tint_of(i).lerp(RailPatch.BLACK, 1.0 - exp(-8.0 * dt)))
			patch.show_cell(i)

func _seal(dt: float) -> bool:
	var t := _touch(patch.plate)
	_hand(t, dt)
	if t.is_empty() or t.px > Meters.NEAR * 1.4 or not m.held_down("use"):
		return false
	var p: Vector3 = patch.plate.at[t.i]
	var add_ := dt * m.squeeze("use") * 4.5
	for i in _black.size():
		var d := patch.plate.at[i].distance_to(p)
		if d < 0.045:
			_black[i] = minf(1.0, _black[i] + add_ * (1.0 - d / 0.05))
			patch.plate.paint(i, RailPatch.STEEL.lerp(RailPatch.BLACK, smoothstep(0.0, 0.8, _black[i])))
	patch.plate.draw()
	for i in patch.ground.at.size():
		var d := patch.ground.at[i].distance_to(p)
		if d < 0.050:
			var c := patch.ground.col[i]
			patch.ground.paint(i, Color(c.lerp(RailPatch.BLACK, clampf(add_ * 1.6 * (1.0 - d / 0.055), 0.0, 1.0)), c.a))
	patch.ground.draw()
	for i in patch.cells.size():
		var d := patch.cell_at(i).distance_to(p)
		if d < 0.055:
			patch.tint(i, patch.tint_of(i).lerp(RailPatch.BLACK, clampf(add_ * 2.0 * (1.0 - d / 0.06), 0.0, 1.0)))
			patch.show_cell(i)
	if _share(_black) > 0.94:
		stage = Stage.DONE
		_pause = 0.7
		m.sound("ui_notify", Vector3.INF, -10.0)
		if here == places.size() - 1:
			result = "right"
	return true

func _go_on() -> void:
	if here < places.size() - 1:
		here += 1
		_find(_place())
		m.sound("tool_put", m.camera.global_position, -14.0, 0.6)

# ---------- what you hold ----------

func _hand(t: Dictionary, dt: float) -> void:
	var at: Vector3
	if t and t.px < Meters.NEAR * 1.4:
		at = t.at
	else:
		at = m.camera.project_position(m.cursor, maxf(0.12, -(m.camera.global_transform.affine_inverse() * _mid()).z - 0.05))
	_tool_at = at if _tool_at == Vector3.ZERO else _tool_at.lerp(at, 1.0 - exp(-26.0 * dt))

func _tools(on: bool, dt: float) -> void:
	var here_ := not m.walking() and not done()
	_grinder.visible = here_ and stage == Stage.GRIND
	_torch.visible = here_ and stage == Stage.WELD
	_gun.visible = here_ and stage == Stage.SEAL
	var c := m.camera.global_basis
	var out := patch.facing()
	var close: Vector3 = _touch(patch.ground).get("out", out) if here_ and stage in [Stage.GRIND, Stage.SEAL] else out
	if _grinder.visible:
		var shake := Vector3(randf() - 0.5, randf() - 0.5, randf() - 0.5) * (0.0012 if on else 0.0)
		var y := (close + c.x * 0.42 + c.y * 0.30).normalized() # on the edge of the disc, so that you see where it bites
		var rim := (y * close.dot(y) - close).normalized() * 0.056
		_grinder.global_transform = Grip.seat(_tool_at - rim + close * 0.003 + shake, y, c.x * 0.85 + c.z * 0.25 - c.y * 0.40)
	if _gun.visible:
		var y := (c.y - close * c.y.dot(close)).normalized()
		_gun.global_transform = Transform3D(Basis(close, y, close.cross(y)), _tool_at + close * 0.13)
	if _torch.visible:
		var up_ := (close * 1.0 + c.z * 0.35 + c.x * 0.35).normalized()
		_torch.global_transform = Grip.seat(_tool_at + close * 0.006, up_, c.x * 0.8 + c.z * 0.7 - c.y * 0.35)
	var g := on and stage == Stage.GRIND or on and stage == Stage.PLATE
	_spark.aim(_tool_at, close, Vector3.INF, c.x * -1.0 + c.y * 0.3)
	_spark.run(g)
	drone("grinder_loop", _tool_at, g, dt)
	var w := on and _torch.visible
	_splash.aim(_tool_at, close)
	_splash.run(w)
	drone("welder_loop", _tool_at, w, dt)
	var still: bool = m._setting("reduced_motion", false)
	_arc.visible = w
	_arc.global_position = _tool_at + close * 0.018
	_arc.light_energy = 1.3 if still else randf_range(0.8, 1.9)
	_mask.color.a = move_toward(_mask.color.a, 0.66 if w else 0.0, dt * (9.0 if w else 3.0))
	_star.visible = w and not m.camera.is_position_behind(_tool_at)
	if _star.visible:
		_star.position = m.camera.unproject_position(_tool_at)
		_star.scale = Vector2.ONE * m._screen().y / 1080.0 * (1.15 if still else randf_range(0.95, 1.35))
	var s := on and _gun.visible
	_mist.aim(_tool_at, close, _tool_at + close * 0.13)
	_mist.run(s)
	drone("spray_loop", _tool_at, s, dt)

# ---------- what you are told ----------

## Each thing the hands do there is a click of its own: one for all of it would be half a minute of watching.
func beat(step: Dictionary) -> String:
	var p: Dictionary = step.get("prompt", {})
	return line() + p.get("verb", "") + p.get("how", "")

func items() -> Array:
	var out := [{"text": "Up on the ramps", "done": up >= 1.0, "now": up < 1.0}]
	if not rotten and up >= 1.0:
		out.append({"text": "Tap along the rail" if result == "" else "The rail is solid", "done": result != "", "now": result == ""})
		return out
	for i in places.size():
		var name_: String = "The hole underneath" if places[i] == "under" else "The hole at the outer edge"
		var now := up >= 1.0 and i == here and stage != Stage.DONE
		var more := ""
		if now and patch:
			match stage:
				Stage.GRIND: more = ": bright to %d%%" % roundi(_share(_ground, _on_plate) * 100.0)
				Stage.PLATE: more = ": the plate"
				Stage.WELD: more = ": welded %d%%" % int(_welded() * 100.0)
				Stage.SEAL: more = ": sealed %d%%" % roundi(_share(_black) * 100.0)
		elif i < score.size():
			more = ": " + _word(score[i], _holes[i])
		out.append({"text": name_ + more, "done": i < here or i == here and stage == Stage.DONE, "now": now})
	return out

func tags() -> Array:
	if up < 1.0 or _settle > 0 or m.walking() or patch == null or done():
		return []
	match stage:
		Stage.GRIND: return [{"world": _mid(), "text": "Rust", "state": "now"}] if _share(_ground, _on_plate) < 0.05 else []
		Stage.WELD:
			var i := _next_cell()
			return [{"world": patch.world(patch.cell_at(i)), "text": "Here" if _last < 0 else "", "state": "now"}] if i >= 0 and _last < 0 else []
	return []

func done() -> bool:
	return result != "" and up >= 1.0

func care() -> float:
	var all := 0.0
	for s: float in score:
		all += s
	return clampf(all / maxi(1, score.size()), 0.0, 1.0) if score else 0.6

func view() -> Transform3D:
	return _watch if up < 1.0 or _look.is_empty() else _look[_place()]

func via() -> Vector3:
	return super() if here == 0 else Vector3.INF

func sway() -> float:
	return 0.4

func end() -> void:
	hush()
	for n: Node3D in [_grinder, _gun, _torch, _arc]:
		n.visible = false
	for fx: ToolFx in [_spark, _splash, _mist]:
		fx.run(false)
	_mask.color.a = 0.0
	_star.visible = false
	await super()
	if result != "right": # half a repair is none: it looks as it did
		for id: String in _rust:
			if is_instance_valid(_rust[id]):
				(_rust[id] as Decal).modulate.a = 1.0
		car.visible_signs.follow()
