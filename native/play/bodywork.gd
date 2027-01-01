class_name Bodywork
extends Node3D
## Working on the metal: washing, grinding, filling, priming and spraying, wherever you point.
## The surface keeps what happened to every spot; this holds the tool and pays for what comes out of the can.

signal used(tool: String, pct: float)
signal dent_out
signal state_changed(info: Dictionary)      ## {tool, name, hit, left, hours, cost}

const REACH := 2.0 ## nearly as far as your eyes find things to use. With 1.5 the grinder did nothing at the sills, and nobody said why
const FAR := 4.0
const JET := 2.6 ## the pressure washer works from where you stand anyway
const NAMES := {"wash": "Pressure washer", "grind": "Grinder", "sand": "Sanding block", "fill": "Filler", "prime": "Primer", "spray": "Spray gun", "polish": "Polish", "dent": "Dent puller"}
## The surface's words for tools, and the rules' words.
const RULE := {"wash": "washer", "grind": "grinder", "sand": "grinder", "fill": "primer", "prime": "primer", "spray": "paint"}
const SHARE := {"sand": 0.35, "fill": 0.8}
const DONE := {"wash": "The car is clean.", "grind": "That was the last of the rust you can see.", "prime": "All the bare metal is under primer.", "spray": "The whole car has its color."}
const MATERIAL := {"fill": "Filler", "prime": "Primer", "spray": "Paint"}

var player: Player
var cars := Callable()                       ## () -> Array[Car]: what can be worked on
var tool := "" : set = set_tool
var color := Color.WHITE
var car: Car
var _ring: MeshInstance3D
var _on := false
var _spent := {"hours": 0.0, "cost": 0.0}
var _pull := 0.0
var _watched := {}

func _ready() -> void:
	_ring = MeshInstance3D.new()
	var t := TorusMesh.new()
	t.inner_radius = 0.96
	t.outer_radius = 1.0
	t.rings = 48
	t.ring_segments = 6
	_ring.mesh = t
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = Color("e87832")
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	_ring.material_override = m
	_ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_ring.visible = false
	add_child(_ring)

func set_tool(id: String) -> void:
	_stop()
	tool = id
	spot = Vector3.INF
	_spot_at = -9999
	_left = 0.0
	_ring.visible = false
	state_changed.emit(info())
	_ask_left()

var _left := 0.0
var _asking := false

func info() -> Dictionary:
	return {"tool": tool, "name": NAMES.get(tool, ""), "left": _left, "hours": _spent.hours, "cost": _spent.cost}

## Asks how much is left to do and tells the screen when the answer is there.
func _ask_left() -> void:
	if car == null or not is_instance_valid(car) or car.surface == null or not tool in BodySurface.TOOLS or _asking:
		return
	_asking = true
	var t := tool
	car.surface.left_later(t, func(pct: float) -> void:
		_asking = false
		if t == tool:
			_left = pct
			state_changed.emit(info())
			if pct > 0.3 and pct < 8.0 and t in ["wash", "grind", "prime", "spray"] and is_instance_valid(car):
				_round_off(car, t))

## Nobody can get at the inside of a fold. Once nothing else is left there, it counts as done.
func _round_off(c: Car, t: String) -> void:
	c.surface.nearest_left(t, player.cam.global_position, func(d: Dictionary) -> void:
		if d or t != tool or not is_instance_valid(c) or t == "spray" and c.car.body.metrics.rust + c.car.body.metrics.bare > 0.01:
			return
		c.surface.finish(t)
		c.surface.measure_later()
		_left = 0.0
		state_changed.emit(info())
		Game.tell(DONE[t], "good")
		Game.soon())

## Where the tool in your hand has something to do, near you. INF: nowhere, or nobody knows yet. `todo` asks again now and then.
var spot := Vector3.INF
var spot_out := Vector3.UP ## which way the metal looks there
var _spot_at := -9999
var _rubbed := 0.0 ## seconds the tool has been at that spot

func _nearest_dent(c: Car) -> Vector3:
	var best := Vector3.INF
	if c and c.surface:
		for d: Dictionary in c.surface.dents:
			var at: Vector3 = c.surface.root.to_global(d.at)
			if float(d.ref.out) < 1.0 and (not best.is_finite() or at.distance_to(player.cam.global_position) < best.distance_to(player.cam.global_position)):
				best = at
				spot_out = c.surface.root.global_basis * (d.normal as Vector3)
	return best

func todo(c: Car, t := tool) -> Vector3:
	if t == "dent":
		return _nearest_dent(c)
	if c == null or c.surface == null or not t in ["wash", "grind", "prime", "spray"]:
		return Vector3.INF
	var now := Time.get_ticks_msec()
	if now - _spot_at > (3000 if _on else 900):
		_spot_at = now
		c.surface.nearest_left(t, player.cam.global_position, func(d: Dictionary) -> void:
			var at: Vector3 = d.get("at", Vector3.INF)
			if at.is_finite() and spot.is_finite() and at.distance_to(spot) < 0.03 and _rubbed > 1.5:
				c.surface.given_up.get_or_add(t, []).append(c.surface.root.to_local(at)) # it had its chance
				_spot_at = -9999
			if at != spot:
				_rubbed = 0.0
			spot = at
			spot_out = d.get("out", Vector3.UP))
	return spot

func _process(dt: float) -> void:
	if tool == "" or player == null or not player.enabled or player.menu_open:
		if _on:
			_stop()
		_ring.visible = false
		return
	var hit := {}
	var arm := JET if tool == "wash" else REACH
	var asks := Input.is_action_just_pressed("use")
	var best := FAR if asks else arm
	for c: Car in cars.call():
		if c.global_position.distance_to(player.global_position) > 4.5:
			continue
		var h := c.surface.hit(player.cam.global_position, -player.cam.global_basis.z, best)
		if h:
			hit = h
			best = player.cam.global_position.distance_to(h.position)
			if car != c:
				_stop()
				_take(c)
	if hit and best > arm:
		Game.tell("Step closer.", "info")
		hit = {}
	_ring.visible = not hit.is_empty()
	if hit:
		var n: Vector3 = hit.normal
		var r: float = BodySurface.RADIUS.get(tool, 0.05)
		var side := n.cross(Vector3.UP if absf(n.y) < 0.9 else Vector3.RIGHT).normalized()
		_ring.global_transform = Transform3D(Basis(side, n, side.cross(n)).scaled_local(Vector3(r, r * 0.4, r)), hit.position + n * 0.004)
	if spot.is_finite() and Input.is_action_pressed("use"): # whatever is in the way there, nobody is sent to the same place for ever
		_rubbed += dt * (1.0 if hit and hit.position.distance_to(spot) < BodySurface.RADIUS.get(tool, 0.05) * 0.7 else 0.25)
	if hit and Input.is_action_pressed("use"):
		_work(hit, dt)
	elif _on:
		_stop()

func _take(c: Car) -> void:
	car = c
	_spent = {"hours": 0.0, "cost": 0.0}
	if not _watched.has(c):
		_watched[c] = true
		c.surface.worked.connect(_worked.bind(c))
	_ask_left()

func _work(hit: Dictionary, dt: float) -> void:
	if tool == "dent":
		var i := car.surface.dent_at(hit)
		if i >= 0:
			_begin()
			if car.surface.pull_dent(i, dt * 0.45):
				_sound("dent_pull", hit.position)
				Game.untimed(func() -> void: SimPlay.pop_dent(Game.g, car.car, i))
				dent_out.emit()
				Game.soon()
		return
	_begin()
	car.surface.stroke(tool, hit, dt * pace(tool), {"color": "#" + color.to_html(false)} if tool == "spray" else {})

## Better machines from the catalog do more with the same stroke.
static func pace(t: String) -> float:
	var own: Array = Game.g.get("tools", [])
	return 2.0 if t in ["grind", "sand"] and own.has("sander") or t in ["prime", "spray"] and own.has("booth") else 1.7 if t == "wash" else 1.3

func _begin() -> void:
	if not _on:
		_on = true
		_hold(true)

func _stop() -> void:
	if not _on:
		return
	_on = false
	_hold(false)
	if car:
		car.surface.lift()
		car.surface.measure_later()
		Game.soon()

func _worked(t: String, pct: float, _under: Dictionary, c: Car) -> void:
	if not RULE.has(t) or pct <= 0.0:
		return
	Game.material("%s for the %s" % [MATERIAL.get(t, "Material"), Facts.short_name(c.car)], Facts.short_name(c.car))
	var r: Dictionary = Game.untimed(func() -> Dictionary: return SimPlay.stroke(Game.g, c.car, RULE[t], pct * SHARE.get(t, 1.0)))
	Game.charge(c.car, "material", r.cost)
	Game.keep_book()
	if r.dry:
		Game.tell("That was the last of your money.", "bad")
		_stop.call_deferred()
	_spent.hours += r.hours
	_spent.cost += r.cost
	used.emit(t, pct)
	Game.changed.emit()
	_ask_left()

var _loop: Variant

func _hold(on: bool) -> void:
	var s := get_node_or_null("/root/Sfx")
	if s == null:
		return
	if on:
		var id: String = {"wash": "washer_loop", "grind": "grinder_loop", "sand": "sander_loop", "fill": "gasket_scrape", "prime": "spray_loop", "spray": "spray_loop", "polish": "sander_loop", "dent": "dent_puller"}.get(tool, "")
		_loop = s.call("loop", id, _ring.global_position) if id else null
	elif _loop != null:
		s.call("stop", _loop)
		_loop = null

func _sound(id: String, at: Vector3) -> void:
	var s := get_node_or_null("/root/Sfx")
	if s:
		s.call("play", id, at)
