class_name Ride
extends StaticBody3D
## How you get to a seller and back: the old moped that came with the garage. Use it to go home.

const MODEL := "res://assets/props/moped.glb"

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
	if ResourceLoader.exists(MODEL):
		r.add_child((load(MODEL) as PackedScene).instantiate())
	else:
		for p: Array in [[Vector3(0, 0.3, -0.6), Vector3(0.09, 0.56, 0.56)], [Vector3(0, 0.3, 0.6), Vector3(0.09, 0.56, 0.56)], [Vector3(0, 0.55, 0.1), Vector3(0.26, 0.3, 1.0)], [Vector3(0, 0.85, -0.5), Vector3(0.62, 0.05, 0.05)]]:
			var m := MeshInstance3D.new()
			var q := BoxMesh.new()
			q.size = p[1]
			m.mesh = q
			m.position = p[0]
			var mat := StandardMaterial3D.new()
			mat.albedo_color = Color("7a4a2c")
			m.material_override = mat
			r.add_child(m)
	Interact.mark(r, "ride", "your moped", "Go home on")
	r.set_meta("act", go)
	return r
