class_name Magnet
extends Node3D
## The fridge magnet. It holds on steel and drops off filler, and that is the whole trick.

signal done(car: Car)
signal fell(car: Car, times: int)

const REACH := 1.5

var player: Player
var cars := Callable()                 ## () -> Array of Car
var on := false : set = set_on
var car: Car
var _disc: MeshInstance3D
var _cells := {}
var _falls := 0
var _drop := 0.0
var _last := Vector3.INF
var _waiting := false

func _ready() -> void:
	_disc = MeshInstance3D.new()
	var m := CylinderMesh.new()
	m.top_radius = 0.021
	m.bottom_radius = 0.023
	m.height = 0.009
	_disc.mesh = m
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color("8c2f28")
	mat.roughness = 0.42
	_disc.material_override = mat
	add_child(_disc)
	_disc.visible = false

func set_on(v: bool) -> void:
	on = v
	_last = Vector3.INF
	if _disc:
		_disc.visible = false

func _begin(c: Car) -> void:
	if car != c:
		car = c
		_cells = {}
		_falls = 0
		_last = Vector3.INF

func _process(dt: float) -> void:
	if not on or player == null or not player.enabled:
		if _disc:
			_disc.visible = false
		return
	if _drop > 0.0:
		_drop -= dt
		_disc.position += Vector3.DOWN * dt * (0.6 - _drop) * 9.0
		_disc.rotate_object_local(Vector3.RIGHT, dt * 14.0)
		return
	var hit := {}
	for c: Car in cars.call():
		if c.global_position.distance_to(player.global_position) < 6.0:
			var h: Dictionary = c.surface.hit(player.cam.global_position, -player.cam.global_basis.z, REACH)
			if h:
				hit = h
				_begin(c)
				break
	_disc.visible = not hit.is_empty()
	if hit.is_empty():
		return
	var press := Input.get_action_strength("use")
	var n: Vector3 = hit.normal
	_disc.global_position = hit.position + n * lerpf(0.05, 0.005, press)
	_disc.global_basis = Basis(Quaternion(Vector3.UP, n)) if n.y > -0.999 else Basis(Vector3.RIGHT, PI)
	if press < 0.4 or _waiting or hit.position.distance_to(_last) < SimPlay.MAGNET_STEP:
		return
	_last = hit.position
	var cell := Vector3i((car.to_local(hit.position) / SimPlay.MAGNET_CELL).round())
	if _cells.has(cell):
		return
	_waiting = true
	car.surface.probe(hit, _felt.bind(cell))

func _felt(d: Dictionary, cell: Vector3i) -> void:
	_waiting = false
	if not on or car == null:
		return
	_cells[cell] = true
	var soft: bool = d.get("filler", 0.0) > 0.25 or (d.get("rust", 0.0) > 0.3 and d.get("top", "") != "rust" and maxf(d.get("coat", 0.0), d.get("old", 0.0)) > 0.2)
	if soft:
		_falls += 1
		_drop = 0.6
		_sound("tool_pick")
		fell.emit(car, _falls)
	else:
		_sound("clip")
	if _falls >= SimPlay.MAGNET_HITS or _cells.size() >= SimPlay.MAGNET_SWEEP:
		SimPlay.magnet_done(car.car)
		done.emit(car)
		_cells = {}
		_falls = 0

func _sound(id: String) -> void:
	var s := get_node_or_null("/root/Sfx")
	if s:
		s.call("play", id, _disc.global_position)
