class_name MechCable
extends MeshInstance3D
## A cable, a hose or a tube between two places that move. Give it both ends every frame; it only rebuilds when they have moved.

const SIDES := 7
const STEPS := 18

var radius := 0.0022
var slack := 0.12 ## how far it hangs through, in meters
var taper := 1.0  ## thickness at the second end. What you hold sits small and close before the camera, and its cable has to match.
var _a := Vector3.INF
var _b := Vector3.INF
var _index := PackedInt32Array()

static func make(color: Color, r: float, hang: float, rough := 0.5) -> MechCable:
	var c := MechCable.new()
	c.radius = r
	c.slack = hang
	c.material_override = MechShapes.material(color, 0.0, rough)
	return c

func _init() -> void:
	top_level = true
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	mesh = ArrayMesh.new()
	for i in STEPS:
		for k in SIDES:
			var a := i * SIDES + k
			var b := i * SIDES + (k + 1) % SIDES
			_index.append_array([a, b, a + SIDES, b, b + SIDES, a + SIDES])

## Both ends in the world, and which way the cable leaves each of them.
func between(a: Vector3, b: Vector3, out_a := Vector3.ZERO, out_b := Vector3.ZERO) -> void:
	if a.distance_squared_to(_a) < 1e-8 and b.distance_squared_to(_b) < 1e-8:
		return
	_a = a
	_b = b
	global_transform = Transform3D(Basis.IDENTITY, a)
	var pull := a.distance_to(b) * 0.33 + slack * 0.5
	var c1 := a + out_a * pull + Vector3.DOWN * slack
	var c2 := b + out_b * pull + Vector3.DOWN * slack
	var v := PackedVector3Array()
	var n := PackedVector3Array()
	var side := Vector3.ZERO
	for i in STEPS + 1:
		var t := float(i) / STEPS
		var p := a.bezier_interpolate(c1, c2, b, t)
		var d := a.bezier_derivative(c1, c2, b, clampf(t, 0.001, 0.999)).normalized()
		if i == 0:
			side = d.cross(Vector3.UP if absf(d.y) < 0.9 else Vector3.RIGHT)
		side = (side - d * side.dot(d)).normalized()
		var up := d.cross(side)
		for k in SIDES:
			var w := TAU * k / SIDES
			var out := side * cos(w) + up * sin(w)
			v.append(p - a + out * radius * lerpf(1.0, taper, t))
			n.append(out)
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = v
	arrays[Mesh.ARRAY_NORMAL] = n
	arrays[Mesh.ARRAY_INDEX] = _index
	var m := mesh as ArrayMesh
	m.clear_surfaces()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
