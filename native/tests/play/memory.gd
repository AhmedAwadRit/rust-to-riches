extends SceneTree
## What fills the graphics card, step by step: gd.sh -s res://tests/play/memory.gd

var was := 0.0

func _init() -> void:
	_go.call_deferred()

func say(what: String) -> void:
	for i in 12:
		await process_frame
	var t := RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED) / 1048576.0
	var b := RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_BUFFER_MEM_USED) / 1048576.0
	print("%-34s textures %6.0f MB (%+.0f)   buffers %5.0f MB" % [what, t, t - was, b])
	was = t

func _go() -> void:
	await say("nothing")
	var g: Node = (load("res://world/garage/garage.tscn") as PackedScene).instantiate()
	root.add_child(g)
	var cam := Camera3D.new()
	root.add_child(cam)
	cam.global_position = Vector3(5, 1.7, -1)
	cam.look_at(Vector3(-3, 1, -5))
	cam.make_current()
	await say("garage")
	var e: Environment = (g.get_node("environment") as WorldEnvironment).environment
	for k: String in ["sdfgi_enabled", "volumetric_fog_enabled", "ssao_enabled", "ssil_enabled", "ssr_enabled", "glow_enabled"]:
		if e.get(k):
			e.set(k, false)
			await say("  without " + k)
	var vg := g.find_children("*", "VoxelGI", true, false)
	for n: Node3D in vg:
		n.data = null
		n.free()
	await say("  without %d VoxelGI" % vg.size())
	var probes := g.find_children("*", "ReflectionProbe", true, false)
	for n: Node3D in probes:
		n.free()
	await say("  without %d probes" % probes.size())
	print("  shadow atlas %s  sun %s" % [root.positional_shadow_atlas_size, ProjectSettings.get_setting("rendering/lights_and_shadows/directional_shadow/size")])
	root.positional_shadow_atlas_size = 1024
	await say("  small lamp shadows")
	root.msaa_3d = Viewport.MSAA_DISABLED
	root.use_taa = false
	await say("  no msaa, no taa")
	var c: Node3D = load("res://play/car.gd").make(SimCar.create(SimRng.make(5), "pico", "x", 0.55))
	root.add_child(c)
	c.position = Vector3(0, 0, -4.6)
	await say("one car")
	c.add_engine()
	c.set_open("hood", true, true)
	await say("its engine")
	var d: Node3D = load("res://play/car.gd").make(SimCar.create(SimRng.make(6), "pico", "y", 0.55))
	root.add_child(d)
	d.position = Vector3(4.4, 0, -4.6)
	await say("a second car")
	# Which picture files the garage and the cars hold.
	var seen := {}
	for n: Node in root.find_children("*", "GeometryInstance3D", true, false):
		var mats: Array = [(n as GeometryInstance3D).material_override]
		if n is MeshInstance3D and n.mesh:
			for i in n.mesh.get_surface_count():
				mats.append(n.get_active_material(i))
		for m: Variant in mats:
			if m is BaseMaterial3D:
				for i in BaseMaterial3D.TEXTURE_MAX:
					_note(seen, m.get_texture(i))
			elif m is ShaderMaterial and m.shader:
				for u: Dictionary in m.shader.get_shader_uniform_list():
					var v: Variant = m.get_shader_parameter(u.name)
					if v is Texture:
						_note(seen, v)
	var list := seen.values()
	list.sort_custom(func(a: Array, b: Array) -> bool: return a[0] > b[0])
	var sum := 0.0
	for x: Array in list:
		sum += x[0]
	print("%d pictures in materials, about %.0f MB" % [list.size(), sum])
	for x: Array in list.slice(0, 40):
		print("  %6.1f MB  %s" % x)
	quit()

func _note(seen: Dictionary, t: Variant) -> void:
	if t is Texture2D and not seen.has(t.get_rid()):
		var im: Image = t.get_image()
		if im:
			seen[t.get_rid()] = [im.get_data_size() / 1048576.0, "%dx%d f%d %s" % [im.get_width(), im.get_height(), im.get_format(), t.resource_path.get_file()]]
	elif t is TextureLayered and not seen.has(t.get_rid()):
		seen[t.get_rid()] = [0.0, "layered %dx%dx%d" % [t.get_width(), t.get_height(), t.get_layers()]]
