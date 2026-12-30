class_name Leak
extends Node3D
## What drips out of a car: the puddle under it, and the drop that falls every few seconds if you wait and watch.
## Green is coolant and lies under the nose, black is oil and lies under the engine. Which one a car has, the rules say.

const KINDS := {
	"greenPuddle": {"tint": Color("2f7d35"), "wet": 0.66, "stain": 0.35, "size": 0.95, "every": 2.6},
	"oilPuddle": {"tint": Color("0b0806"), "wet": 0.96, "stain": 0.85, "size": 0.72, "every": 5.5},
}

var kind := ""
var top := 0.4                 ## where the drop lets go, meters over the ground
var _drop: MeshInstance3D
var _ring: MeshInstance3D
var _wait := 1.0
var _fall := -1.0

## `days` is how long the car has stood there: a fresh spot is small.
static func make(kind_: String, seed_: int, days: float, top_: float) -> Leak:
	var l := Leak.new()
	l.kind = kind_
	l.top = top_
	var k: Dictionary = KINDS[kind_]
	var q := PlaneMesh.new()
	q.size = Vector2.ONE * float(k.size)
	var m := ShaderMaterial.new()
	m.shader = preload("res://play/puddle.gdshader")
	m.set_shader_parameter("tint", k.tint)
	m.set_shader_parameter("wet", k.wet)
	m.set_shader_parameter("stain", k.stain)
	m.set_shader_parameter("reach", clampf(0.42 + 0.12 * days, 0.42, 1.0))
	m.set_shader_parameter("seed", float(seed_ % 97))
	m.render_priority = 1
	q.material = m
	var n := MeshInstance3D.new()
	n.mesh = q
	n.position.y = 0.004
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.visibility_range_end = 25.0
	l.add_child(n)
	l._drop = MeshInstance3D.new()
	var s := SphereMesh.new()
	s.radius = 0.0035
	s.height = 0.011
	s.radial_segments = 8
	s.rings = 4
	var w := StandardMaterial3D.new()
	w.albedo_color = k.tint
	w.roughness = 0.05
	s.material = w
	l._drop.mesh = s
	l._drop.visible = false
	l._drop.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	l.add_child(l._drop)
	return l

func _process(dt: float) -> void:
	var cam := get_viewport().get_camera_3d()
	if cam == null or cam.global_position.distance_squared_to(global_position) > 16.0:
		return
	if _fall < 0.0:
		_wait -= dt
		if _wait > 0.0:
			# It gathers at the bottom of the engine first.
			_drop.visible = _wait < 0.8
			_drop.position = Vector3(0, top, 0)
			_drop.scale = Vector3.ONE * clampf(1.0 - _wait, 0.2, 1.0)
			return
		_fall = 0.0
	_fall += dt
	_drop.position.y = top - 4.9 * _fall * _fall
	if _drop.position.y <= 0.0:
		_drop.visible = false
		_fall = -1.0
		_wait = float(KINDS[kind].every) * randf_range(0.7, 1.4)
		Sfx.play("oil_drip", global_position, -8.0, randf_range(0.9, 1.15))
