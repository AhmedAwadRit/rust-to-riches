class_name Yard
extends Node3D
## What the last step of the garage buys: a roof on the left wall, so the fourth car stands dry and in the light, and a string of bulbs over the
## cars for sale. Lives under the garage and has its origin. The models come from art/garage/build_yard.py.

const SHELL := "res://assets/garage/shell/%s.glb"
const ROW := Vector3(21.0, 0.0, 4.0)  ## the middle of the town's places sale_1 to sale_4
const TUBES := [Vector3(-9.2, 3.5, -2.9), Vector3(-12.3, 3.16, -6.1)]
const WARM := [-7.2, 0.0, 7.2]        ## along the row

var _tubes: Array[MeshInstance3D] = []
var _spots: Array[Light3D] = []
var _bulbs: Array[MeshInstance3D] = []
var _warm: Array[Light3D] = []

func _init() -> void:
	name = "yard"
	_put("side_roof", Vector3(0, 0, -5))
	var row := _put("sales_lights", ROW)
	_bulbs = _named(row, "light_row_bulbs")
	for m in _bulbs + _named(row, "cable"): # nobody sees their shadows, and the sun would draw them all again
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for at: Vector3 in TUBES:
		var t := _model("res://assets/garage/props/batten.glb")
		t.position = at
		t.rotation.y = PI / 2
		add_child(t)
		_tubes.append_array(_named(t, "light_tube_*"))
		var l := SpotLight3D.new() # it looks down: an omni would shine through the wall into the shop
		l.position = at
		l.rotation.x = -PI / 2
		l.spot_range = 7.0
		var near := at == TUBES[0]
		l.spot_angle = 84.0 if near else 62.0 # so close to the wall a narrow one draws an arc on it
		l.spot_angle_attenuation = 1.0 if near else 0.6
		l.light_energy = 3.2
		l.light_color = Color(0.9176, 0.949, 0.902)
		l.shadow_enabled = near # and this keeps it out of the shop
		_spots.append(_far(l))
	for x: float in WARM:
		var l := OmniLight3D.new()
		l.position = ROW + Vector3(x, 3.5, 0.6)
		l.omni_range = 8.5
		l.light_energy = 2.2
		l.light_color = Color("#ffc078")
		l.light_specular = 0.7
		_warm.append(_far(l))

## tubes: 0 to 1, with the light switch of the shop. dusk: the bulbs come on by themselves.
func light(tubes: float, dusk: bool) -> void:
	for t in _tubes:
		t.set_instance_shader_parameter("on", tubes)
	for l in _spots:
		l.visible = tubes > 0.0
	for b in _bulbs:
		b.set_instance_shader_parameter("on", 1.0 if dusk else 0.0)
	for l in _warm:
		l.visible = dusk

func _far(l: Light3D) -> Light3D:
	l.shadow_caster_mask = 1 # as main.gd does for the lamps that are there from the start: no small parts, no streets
	l.distance_fade_enabled = true
	l.distance_fade_shadow = 15.0
	l.distance_fade_begin = 70.0
	l.distance_fade_length = 25.0
	add_child(l)
	return l

func _put(what: String, at: Vector3) -> Node3D:
	var n := _model(SHELL % what)
	n.position = at
	add_child(n)
	return n

func _model(path: String) -> Node3D:
	return (load(path) as PackedScene).instantiate() as Node3D

func _named(n: Node, pattern: String) -> Array[MeshInstance3D]:
	var out: Array[MeshInstance3D] = []
	for m: Node in n.find_children(pattern, "MeshInstance3D", true, false):
		out.append(m as MeshInstance3D)
	return out
