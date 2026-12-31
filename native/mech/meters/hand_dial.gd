class_name HandDial
extends RefCounted
## A round gauge in your other hand, its needle on a spring. The green on its face says where the needle has to go.

const OWN := 1 << 15      ## the layer of what you hold: the lamp on your work is right behind it, and burned it white

var node: Node3D
var _needle: Node3D
var _span := 12.0
var _swing := 0.0
var _speed := 0.0

func _init(job: MeterJob, kind: String, span: float) -> void:
	_span = span
	node = job.add(Node3D.new(), job.m.held) as Node3D
	node.position = Vector3(0.205, -0.075, -0.40)
	node.rotation_degrees = Vector3(6, -14, 0)
	var ring := MechShapes.new()
	ring.to(Vector3.ZERO, Vector3(90, 0, 0)).lathe([Vector2(0, -0.022), Vector2(0.050, -0.022), Vector2(0.054, -0.018), Vector2(0.054, 0.002), Vector2(0.052, 0.005), Vector2(0.0485, 0.005), Vector2(0.0475, 0.001)], 48)
	ring.to(Vector3(0, -0.066, -0.010)).block(Vector3(0.020, 0.034, 0.010), 0.001, 0.002)
	MeterJob.shape(node, ring, MeterJob.mat("3f5f78", 0.2, 0.42))
	var face := job.add(GaugeFace.panel(kind, Vector2i(640, 640), Vector2(0.095, 0.095)), node) as Node3D
	face.position.z = 0.0012
	_needle = job.add(Node3D.new(), node) as Node3D
	_needle.position.z = 0.0034
	var s := MechShapes.new()
	s.to(Vector3.ZERO, Vector3(90, 0, 0)).prism([Vector2(-0.0016, 0.012), Vector2(0.0016, 0.012), Vector2(0.0005, -0.036), Vector2(-0.0005, -0.036)], -0.0004, 0.0004, 0.0001)
	s.to(Vector3.ZERO, Vector3(90, 0, 0)).lathe([Vector2(0.0042, -0.0006), Vector2(0.0042, 0.0012), Vector2(0, 0.0018)], 20)
	MeterJob.shape(_needle, s, MeterJob.mat("b3271e", 0.0, 0.4))
	node.visible = false
	for i: GeometryInstance3D in node.find_children("*", "GeometryInstance3D", true, false):
		i.layers = OWN

func show_value(dt: float, to: float) -> void:
	_speed += ((to - _swing) * 240.0 - _speed * 19.0) * minf(dt, 0.03)
	_swing += _speed * minf(dt, 0.03)
	_needle.rotation.z = GaugeFace.needle_angle(clampf((_swing + _span) / (_span * 2.0), 0.0, 1.0))
