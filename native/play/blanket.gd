class_name Blanket
extends Node3D
## An old moving blanket on the floor next to the car. Parts you take off are laid out on it in rows, bolts in a tray at its edge.
## It lies there only while there is something on it.

const SIZE := Vector2(1.0, 2.0)
static var _cloth: ArrayMesh
static var _wool: StandardMaterial3D

var tray := Node3D.new()
var _mesh := MeshInstance3D.new()
var _dish := MeshInstance3D.new()

func _init() -> void:
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_mesh.mesh = _make()
	_mesh.material_override = _wool
	_mesh.position.y = -0.012
	add_child(_mesh)
	tray.position = Vector3(0.0, 0.004, SIZE.y / 2.0 + 0.16)
	add_child(tray)
	var c := CylinderMesh.new()
	c.top_radius = 0.135
	c.bottom_radius = 0.12
	c.height = 0.012
	c.radial_segments = 40
	c.rings = 1
	_dish.mesh = c
	var m := StandardMaterial3D.new()
	m.albedo_color = Color("8d9196")
	m.metallic = 1.0
	m.roughness = 0.42
	_dish.material_override = m
	_dish.position.y = -0.004
	tray.add_child(_dish)

static func _make() -> ArrayMesh:
	if _cloth:
		return _cloth
	var n := FastNoiseLite.new()
	n.seed = 4
	n.frequency = 1.9
	n.fractal_octaves = 3
	var edge := FastNoiseLite.new()
	edge.seed = 9
	edge.frequency = 1.1
	var nx := 30
	var nz := 58
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for z in nz + 1:
		for x in nx + 1:
			var u := float(x) / nx
			var v := float(z) / nz
			var at := Vector2((u - 0.5) * (SIZE.x + 0.16), (v - 0.5) * (SIZE.y + 0.16))
			at += Vector2(edge.get_noise_2d(at.y * 1.3, 5.0), edge.get_noise_2d(at.x * 1.3, 40.0)) * 0.035
			var inside := minf(minf(u, 1.0 - u) * nx, minf(v, 1.0 - v) * nz)
			var y := clampf(inside / 2.0, 0.0, 1.0) * 0.009 + maxf(0.0, n.get_noise_2d(at.x, at.y)) * 0.011
			# Three woven stripes near both ends, and wear in the middle.
			var stripe := absf(absf(v - 0.5) - 0.4)
			var c := Color("6a675f").lerp(Color("b5ab93"), 0.7 if (stripe < 0.012 or absf(stripe - 0.035) < 0.009) else 0.0)
			c = c.darkened(clampf(n.get_noise_2d(at.x * 2.0 + 50.0, at.y * 2.0) * 0.22 + 0.05, 0.0, 0.18))
			st.set_color(c)
			st.set_uv(Vector2(at.x, at.y))
			st.add_vertex(Vector3(at.x, y, at.y))
	for z in nz:
		for x in nx:
			var i := z * (nx + 1) + x
			for k: int in [i, i + 1, i + nx + 1, i + 1, i + nx + 2, i + nx + 1]:
				st.add_index(k)
	st.generate_normals()
	st.generate_tangents()
	_cloth = st.commit()
	_wool = StandardMaterial3D.new()
	_wool.vertex_color_use_as_albedo = true
	_wool.vertex_color_is_srgb = true
	_wool.roughness = 1.0
	_wool.metallic_specular = 0.12
	_wool.normal_enabled = true
	_wool.normal_scale = 0.7
	var t := NoiseTexture2D.new()
	t.width = 256
	t.height = 256
	t.seamless = true
	t.as_normal_map = true
	t.bump_strength = 2.5
	t.generate_mipmaps = true
	var weave := FastNoiseLite.new()
	weave.noise_type = FastNoiseLite.TYPE_CELLULAR
	weave.frequency = 0.11
	t.noise = weave
	_wool.normal_texture = t
	_wool.uv1_scale = Vector3(6, 6, 6)
	# Felt made of rags: flecks of every color, seen from up close only.
	var f := NoiseTexture2D.new()
	f.width = 256
	f.height = 256
	f.seamless = true
	f.generate_mipmaps = true
	var fleck := FastNoiseLite.new()
	fleck.noise_type = FastNoiseLite.TYPE_VALUE
	fleck.frequency = 0.22
	fleck.fractal_octaves = 2
	f.noise = fleck
	var g := Gradient.new()
	g.offsets = PackedFloat32Array([0.0, 0.42, 0.55, 0.72, 1.0])
	g.colors = PackedColorArray([Color("9a9aa0"), Color("d8d4c8"), Color("e6e2d8"), Color("c9b9a4"), Color("f4f0e6")])
	f.color_ramp = g
	_wool.albedo_texture = f
	return _cloth
