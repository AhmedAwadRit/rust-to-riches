class_name StandIn
extends CharacterBody3D
## Somebody, until the real people arrive: a plain figure that can do everything the real ones can, without showing much of it.

var person_name := ""
var _head: MeshInstance3D
var _talk := 0.0

## A person from people/ if there is one, otherwise a plain figure.
static func somebody(name_: String, look: Dictionary) -> Node3D:
	var p: Node3D
	if ResourceLoader.exists("res://people/person.tscn"):
		p = (load("res://people/person.tscn") as PackedScene).instantiate()
	elif ResourceLoader.exists("res://people/person.gd"):
		p = (load("res://people/person.gd") as GDScript).new()
	else:
		p = StandIn.new()
	p.call("set_person", name_, look)
	return p

func set_person(name_: String, look: Dictionary) -> void:
	person_name = name_
	collision_layer = 1 << 6
	collision_mask = 1
	var cs := CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = 0.24
	cap.height = 1.74
	cs.shape = cap
	cs.position.y = 0.87
	add_child(cs)
	_piece(Vector3(0, 0.45, 0), 0.15, 0.9, Color("2c3038"))
	_piece(Vector3(0, 1.15, 0), 0.21, 0.62, Color(String(look.get("top", "#667078"))))
	_head = _piece(Vector3(0, 1.62, 0), 0.105, 0.25, Color("b98d6e"))

func _piece(at: Vector3, r: float, h: float, c: Color) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	var q := CapsuleMesh.new()
	q.radius = r
	q.height = maxf(h, r * 2.0)
	m.mesh = q
	var mat := StandardMaterial3D.new()
	mat.albedo_color = c
	mat.roughness = 0.85
	m.material_override = mat
	m.position = at
	add_child(m)
	return m

func pose(_id: String) -> void:
	pass

func mood(_id: String) -> void:
	pass

func say(sec: float, line := "") -> void:
	_talk = sec
	if is_inside_tree() and has_node("/root/Sfx"): get_node("/root/Sfx").call("speak", self, sec, line) # a murmur, as long as the mouth moves

func head_point() -> Vector3:
	return global_position + Vector3(0, 1.64, 0)

func look_at_point(p: Vector3) -> void:
	var d := p - global_position
	if Vector2(d.x, d.z).length() > 0.05:
		rotation.y = atan2(-d.x, -d.z)

func walk_to(p: Vector3, speed := 1.4) -> void:
	look_at_point(p)
	var t := create_tween()
	t.tween_property(self, "global_position", p, global_position.distance_to(p) / maxf(speed, 0.1))
	await t.finished

func _process(dt: float) -> void:
	_talk = maxf(0.0, _talk - dt)
	_head.position.y = 1.62 + (absf(sin(Time.get_ticks_msec() * 0.012)) * 0.012 if _talk > 0.0 else 0.0)
