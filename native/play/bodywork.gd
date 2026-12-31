class_name Bodywork
extends Node3D
## Working on the metal: washing, grinding, filling, priming and spraying, wherever you point.
## The surface keeps what happened to every spot; this holds the tool, spends the time and money, and stops when the day does.

signal used(tool: String, pct: float)
signal state_changed(info: Dictionary)      ## {tool, name, hit, left, hours, cost}

const REACH := 2.0 ## nearly as far as your eyes find things to use. With 1.5 the grinder did nothing at the sills, and nobody said why
const FAR := 4.0
const JET := 2.6 ## the pressure washer works from where you stand anyway
const NAMES := {"wash": "Pressure washer", "grind": "Grinder", "sand": "Sanding block", "fill": "Filler", "prime": "Primer", "spray": "Spray gun", "polish": "Polish", "dent": "Dent puller"}
## The surface's words for tools, and the rules' words.
const RULE := {"wash": "washer", "grind": "grinder", "sand": "grinder", "fill": "primer", "prime": "primer", "spray": "paint"}
const SHARE := {"sand": 0.35, "fill": 0.8}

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
			state_changed.emit(info()))

func _process(dt: float) -> void:
	if tool == "" or player == null or not player.enabled:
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
	if Game.hours_left() <= 0.0:
		if not _on:
			Game.tell("The day is over.", "warn")
		_stop()
		return
	if tool == "dent":
		var i := car.surface.dent_at(hit)
		if i >= 0:
			_begin()
			if car.surface.pull_dent(i, dt * 0.45):
				_sound("dent_pull", hit.position)
				SimPlay.pop_dent(Game.g, car.car, i)
				Game.soon()
		return
	_begin()
	car.surface.stroke(tool, hit, dt, {"color": "#" + color.to_html(false)} if tool == "spray" else {})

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
	var r: Dictionary = SimPlay.stroke(Game.g, c.car, RULE[t], pct * SHARE.get(t, 1.0))
	if r.dry:
		Game.tell("That was the last of your money.", "bad")
		_stop.call_deferred()
	if Game.free:
		Game.g.used = 0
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
