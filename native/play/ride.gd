class_name Ride
extends StaticBody3D
## How you get to a seller and back: the old moped that came with the garage, a Fazzari Ronzino. Use it to go home.

const MODEL := "res://assets/props/moped.glb"

const FEET: Array[Vector3] = [Vector3(0.09, 0.0, -0.575), Vector3(0.09, 0.0, 0.525), Vector3(-0.12, 0.0, 0.118)] ## where the front wheel, the rear wheel and the stand touch the ground

var model: Node3D
var _look := 0.0
var _stands := false

static func make(go: Callable) -> Ride:
	var r := Ride.new()
	r.name = "Moped"
	r.collision_layer = 1 << 1 | 1 << 3
	var cs := CollisionShape3D.new()
	var b := BoxShape3D.new()
	b.size = Vector3(0.6, 1.0, 1.7)
	cs.shape = b
	cs.position.y = 0.5
	r.add_child(cs)
	r.model = (load(MODEL) as PackedScene).instantiate()
	r.add_child(r.model)
	Interact.mark(r, "ride", "your moped", "Go home on")
	r.set_meta("act", go)
	return r

## A street is never level: tilts the model until both wheels and the stand are on the ground. Not over a curb.
func _settle() -> void:
	var on: Array[Vector3] = []
	for f in FEET:
		var at := to_global(f)
		var hit := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(at + Vector3.UP * 0.5, at + Vector3.DOWN * 0.5, 1))
		if hit.is_empty() or absf(hit.position.y - at.y) > 0.1:
			return
		on.append(to_local(hit.position))
	var z := (on[1] - on[0]).normalized()
	var y := z.cross(on[2] - on[0]).normalized()
	if y.y < 0.0:
		y = -y
	var b := Basis(y.cross(z), y, z)
	model.transform = Transform3D(b, on[0] - b * FEET[0])

## It stands out in the weather like the cars do.
func _process(dt: float) -> void:
	if not _stands:
		_stands = true
		_settle()
	_look -= dt
	if _look > 0.0:
		return
	_look = 0.25
	var main: Variant = get_parent().get("main")
	if main and main.weather:
		for m: MeshInstance3D in find_children("*", "MeshInstance3D", true, false):
			m.set_instance_shader_parameter("rain", main.weather.wet)
