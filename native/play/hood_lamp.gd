class_name HoodLamp
extends Node3D
## The hand lamp on its hook under a raised hood. An engine bay is a black hole without one, and nobody buys the first car with the flashlight
## already in hand. There is one lamp: it hangs where a hood was opened last, and on its nail by the bench when all of them are shut.

const PROP := "res://assets/garage/props/inspection_lamp.glb"
const NAIL := "workshop/inspection_lamp"
const HANDLE := -0.33              ## the lower end of its grip; from there on the cord is ours

var garage: Node3D
var cars := Callable()             ## () -> Array of the cars that may have it
var _car: Car
var _light := SpotLight3D.new()
var _model: Node3D
var _over := MechCable.make(Color("16181a"), 0.0038, 0.03) ## from the grip to the edge of the fender
var _down := MechCable.make(Color("16181a"), 0.0038, 0.0)  ## from there to the floor
var _where := Transform3D.IDENTITY ## the car, when the lamp was hung up

func _ready() -> void:
	_model = (load(PROP) as PackedScene).instantiate()
	add_child(_model)
	var bulb := _model.find_child("light_inspection_bulb", true, false) as MeshInstance3D
	if bulb:
		var m := StandardMaterial3D.new()
		m.albedo_color = Color(1.0, 0.93, 0.8)
		m.emission_enabled = true
		m.emission = Color(1.0, 0.8, 0.55)
		m.emission_energy_multiplier = 5.0
		bulb.material_override = m
		bulb.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for m: MeshInstance3D in _model.find_children("*", "MeshInstance3D", true, false):
		for i in m.mesh.get_surface_count():
			if "rubber" in String(m.mesh.surface_get_material(i).resource_name if m.mesh.surface_get_material(i) else ""):
				var cut := ShaderMaterial.new()
				cut.shader = preload("res://play/cut_below.gdshader")
				cut.set_shader_parameter("cut", HANDLE)
				m.set_surface_override_material(i, cut)
	add_child(_over)
	add_child(_down)
	_light.light_color = Color(1.0, 0.84, 0.64)
	_light.light_energy = 2.6
	_light.light_size = 0.03
	_light.spot_range = 2.4
	_light.spot_angle = 68.0
	_light.spot_attenuation = 0.9
	_light.spot_angle_attenuation = 0.8
	_light.shadow_enabled = false
	add_child(_light)
	visible = false

## A lid of `car` moved.
func follow(car: Car, id: String, open: bool) -> void:
	if id != car.engine_lid():
		return
	if open:
		_hang(car)
	elif car == _car:
		_car = null
		for c: Car in cars.call():
			if c != car and c.is_open(c.engine_lid()):
				_hang(c)
				return
		_put_back()

## Call this when the cars have changed places or one is gone.
func check() -> void:
	if _car and (not is_instance_valid(_car) or not _car.is_open(_car.engine_lid())):
		_car = null
		_put_back()
	elif _car:
		_hang(_car)

func _process(_dt: float) -> void:
	if _car and is_instance_valid(_car) and not _where.is_equal_approx(_car.global_transform): # it goes up on the stands with the hood open
		_hang(_car)

func _put_back() -> void:
	visible = false
	_nail(true)

func _nail(on: bool) -> void:
	var n := garage.get_node_or_null(NAIL) as Node3D if garage else null
	if n:
		n.visible = on

func _hang(car: Car) -> void:
	var lid: Hinge = car.hinges.get(car.engine_lid())
	if lid == null:
		return
	_car = car
	_where = car.global_transform
	# Under the raised lid, two thirds of the way from its hinge to its free edge.
	var box := AABB()
	for m in Hinge.meshes_of(lid.node):
		var b := Hinge._seen_from(m, lid.node) * m.mesh.get_aabb()
		box = b if box.size == Vector3.ZERO else box.merge(b)
	var free := Vector3(box.get_center().x, box.position.y if absf(box.position.y) > absf(box.end.y) else box.end.y, box.position.z if absf(box.position.z) > absf(box.end.z) else box.end.z)
	var up: Transform3D = lid._home * Transform3D(Basis(lid.axis, lid.limit), Vector3.ZERO)
	var above: Vector3 = up * (free * 0.66)
	var n: Node = lid.node.get_parent()
	while n is Node3D and n != car:
		above = (n as Node3D).transform * above
		n = n.get_parent()
	above += Vector3.DOWN * 0.03
	var at := car.global_transform * above
	global_transform = Transform3D(Basis(Vector3.UP, car.global_rotation.y), at)
	_light.position = Vector3(0, -0.14, 0)
	var aim: Vector3 = car.global_transform * (car.spots.engine as Vector3)
	_light.look_at(aim, car.global_basis.x)
	# The cord goes over the edge of the fender and lies on the floor.
	var out := -car.global_basis.x.normalized()
	var edge: Vector3 = car.global_transform * Vector3(-car.size.x * 0.5 + 0.02, _to_car(lid.node, car).y + 0.03, car.spots.engine.z)
	var floor_at := Vector3(edge.x, 0.006, edge.z) + out * 0.34 - car.global_basis.z.normalized() * 0.5
	_over.between(at + Vector3(0, HANDLE, 0), edge, Vector3.DOWN * 0.5, -out * 0.8 + Vector3.UP * 0.25)
	_down.between(edge, floor_at, out * 0.35 + Vector3.DOWN * 0.2, -out * 0.3 + car.global_basis.z.normalized() * 0.5)
	visible = true
	_nail(false)

static func _to_car(n: Node3D, car: Car) -> Vector3:
	var p := n.position
	var k: Node = n.get_parent()
	while k is Node3D and k != car:
		p = (k as Node3D).transform * p
		k = k.get_parent()
	return p
