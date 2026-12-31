extends RefCounted
## The simple materials beside the paint, and what flies off tools.

const T := preload("res://tests/t.gd")

func _named(n: String) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.resource_name = n
	return m

func test_every_listed_material_has_its_shader() -> void:
	for k: String in CarMaterials.LIST:
		var row: Array = CarMaterials.LIST[k]
		T.check(ResourceLoader.exists(CarMaterials.PLACE % row[0]), "%s has a shader" % k)
		var m := CarMaterials.of(_named(k.replace("*", "tread")))
		if not T.check(m != null and m.shader != null, "%s can be made" % k):
			continue
		var known := m.shader.get_shader_uniform_list().map(func(u: Dictionary) -> String: return u.name)
		for u: String in row[1]:
			T.check(u in known, "%s: the shader %s knows %s" % [k, row[0], u])

func test_other_materials_are_left_alone() -> void:
	for n: String in ["paint_body", "plastic_dash", "fabric_seat", "", "tire"]:
		T.check(CarMaterials.of(_named(n)) == null, "'%s' keeps its own material" % n)

## Bolts and rotors stood bare and beige between dirty parts, because nobody had put them on the list.
func test_no_plain_metal_on_a_car() -> void:
	for n: String in ["steel_zinc", "steel_disc", "steel_bare", "cast_iron", "steel_wheel"]:
		T.check(CarMaterials.of(_named(n)) != null, "%s gets dirty and rusts" % n)

func test_one_material_for_all_parts_of_a_kind() -> void:
	var was := _named("rubber")
	T.check(CarMaterials.of(was) == CarMaterials.of(was), "the same source gives the same material")
	var root := Node3D.new()
	for i in 2:
		var mi := MeshInstance3D.new()
		mi.mesh = BoxMesh.new()
		mi.mesh.material = was
		mi.position.x = i
		root.add_child(mi)
	T.check(CarMaterials.dress(root, {"dirt": 0.5}) == 2, "two meshes are dressed")
	var a := root.get_child(0) as MeshInstance3D
	var b := root.get_child(1) as MeshInstance3D
	T.check(a.get_surface_override_material(0) == b.get_surface_override_material(0), "they share it")
	CarMaterials.tell(a, {"dirt": 0.1})
	T.near(a.get_instance_shader_parameter("dirt"), 0.1, "one of them is cleaned", 1e-5)
	T.near(b.get_instance_shader_parameter("dirt"), 0.5, "and the other one stays dirty", 1e-5)
	T.near((b.get_instance_shader_parameter("rest_x") as Vector4).w, 1.0, "each knows where it sits", 1e-5)
	root.free()

func test_effects_exist_and_stay_cheap() -> void:
	for k: String in ["grind", "sand", "fill", "prime", "spray", "wash", "polish"]:
		var fx := ToolFx.make(k)
		T.check(fx != null, "%s has an effect" % k)
		(Engine.get_main_loop() as SceneTree).root.add_child(fx)
		var n := 0
		for p in fx.find_children("*", "GPUParticles3D", true, false):
			n += (p as GPUParticles3D).amount
			T.check(not (p as GPUParticles3D).emitting, "%s waits until it is told to run" % k)
		T.check(n > 0 and n <= 250, "%s has %d particles" % [k, n])
		fx.run(true)
		T.check((fx.find_children("*", "GPUParticles3D", true, false)[0] as GPUParticles3D).emitting, "%s runs" % k)
		fx.run(false)
		fx.free()

func test_effects_point_out_of_the_panel() -> void:
	var fx := ToolFx.make("spray")
	(Engine.get_main_loop() as SceneTree).root.add_child(fx)
	for n: Vector3 in [Vector3.RIGHT, Vector3.UP, Vector3(0.6, 0.0, -0.8), Vector3.DOWN]:
		var at := Vector3(0.8, 0.6, 0.1)
		fx.aim(at, n, at + n * 0.25)
		T.near(fx.global_basis.y.dot(n), 1.0, "up is out of the panel", 1e-4)
		T.near(fx.global_basis.determinant(), 1.0, "nothing is mirrored", 1e-4)
		var cone := fx.get_node("Cone") as Node3D
		T.near(cone.global_position.distance_to(at + n * 0.25), 0.0, "the cone starts at the nozzle", 1e-4)
		T.near((-cone.global_basis.z.normalized()).dot(-n), 1.0, "and points at the panel", 1e-4)
	fx.free()
