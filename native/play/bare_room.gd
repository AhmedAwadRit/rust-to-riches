extends RefCounted
## A plain room with the right markers, so the game can be built and tested before the real garage exists. Never shipped: the garage replaces it.

static func build() -> Node3D:
	var root := Node3D.new()
	var b := StaticBody3D.new()
	root.add_child(b)
	for w: Array in [[Vector3(0, -0.1, 0), Vector3(40, 0.2, 40)], [Vector3(0, 2.3, -10), Vector3(15.6, 4.6, 0.2)], [Vector3(-7.8, 2.3, -5), Vector3(0.2, 4.6, 10)], [Vector3(7.8, 2.3, -5), Vector3(0.2, 4.6, 10)]]:
		var c := CollisionShape3D.new()
		var s := BoxShape3D.new()
		s.size = w[1]
		c.shape = s
		c.position = w[0]
		b.add_child(c)
		var m := MeshInstance3D.new()
		var q := BoxMesh.new()
		q.size = w[1]
		m.mesh = q
		m.position = w[0]
		var mat := StandardMaterial3D.new()
		mat.albedo_color = Color(0.42, 0.42, 0.4)
		mat.roughness = 0.9
		m.material_override = mat
		root.add_child(m)
	for p: Array in [["spawn_player", Vector3(2.2, 0.05, -1.5), 0.6], ["bay_1", Vector3(-4.4, 0, -4.6), PI], ["bay_2", Vector3(0, 0, -4.6), PI], ["bay_3", Vector3(4.4, 0, -4.6), PI],
			["engine_stand", Vector3(-1.8, 0, -7.5), 0.0], ["bench_top", Vector3(-5.5, 0.9, -9.3), 0.0]]:
		var n := Marker3D.new()
		n.name = p[0]
		n.position = p[1]
		n.rotation.y = p[2]
		root.add_child(n)
	var sun := DirectionalLight3D.new()
	sun.rotation = Vector3(-0.9, 0.5, 0)
	sun.shadow_enabled = true
	sun.light_energy = 1.4
	root.add_child(sun)
	var e := WorldEnvironment.new()
	e.environment = Environment.new()
	e.environment.background_mode = Environment.BG_SKY
	e.environment.sky = Sky.new()
	e.environment.sky.sky_material = ProceduralSkyMaterial.new()
	e.environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	e.environment.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	root.add_child(e)
	return root
