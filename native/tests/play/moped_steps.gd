extends "res://tests/play/weather_steps.gd"
## Walks up to the moped at a seller's, looks at it in every light and rides home on it.
func _go() -> void:
	var a := OS.get_cmdline_user_args()
	out = a[0]
	DirAccess.make_dir_recursive_absolute(out)
	get_node("/root/Saves").set("folder", "user://test_saves")
	main = (load(MAIN) as PackedScene).instantiate()
	get_tree().root.add_child(main)
	get_tree().current_scene = main
	game = get_node("/root/Game")
	await until(func() -> bool: return main.mode == 1, "the title", 240)
	await sec(1.0)
	await act("title", "new_career")
	await act("new_career", "start", {"name": "Test garage", "seed": 7})
	await until(free_hands, "walking in the garage", 60)
	var l: Dictionary = game.g.listings.filter(func(x: Dictionary) -> bool: return x.get("starter", false))[0]
	await act("computer", "visit", {"id": l.id})
	await until(func() -> bool: return main.trip != null and free_hands(), "arriving at the seller's", 60)
	await sec(1.0)
	await shot("arrived")
	var m: Node3D = main.trip.get_node_or_null("Moped")
	ok(m != null, "the moped stands at the seller's")
	var near: MeshInstance3D = null
	for n: MeshInstance3D in m.find_children("*", "MeshInstance3D", true, false):
		print("%s: %d surfaces, aabb %s, seen %.0f to %.0f m" % [n.name, n.mesh.get_surface_count(), n.get_aabb(), n.visibility_range_begin, n.visibility_range_end])
		for i in n.mesh.get_surface_count():
			ok(n.mesh.surface_get_material(i).resource_path.begins_with("res://assets/props/moped_"), "%s has its material %s" % [n.name, n.mesh.surface_get_material(i).resource_path.get_file()])
	add_child(cam)
	cam.near = 0.05
	if main.hud:
		main.hud.set("visible", false)
	var t := m.global_transform
	print("model tilt ", (m.model as Node3D).rotation_degrees, " moved ", (m.model as Node3D).position)
	for f: Vector3 in m.FEET:
		var w: Vector3 = (m.model as Node3D).to_global(f)
		var hit := main.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(w + Vector3.UP * 0.4, w + Vector3.DOWN * 0.6, 1)) as Dictionary
		ok(not hit.is_empty() and absf(hit.position.y - w.y) < 0.006, "a foot is on the ground (%.4f m off)" % ((w.y - hit.position.y) if not hit.is_empty() else 9.0))
	print("moped at ", t.origin, " car at ", main.trip.car.global_position)
	for x in a.slice(1):
		var p := x.split("|")   # name|weather|hour|eye|target|fov, points in the moped's own space
		if p.size() < 5:
			continue
		if p[0].begins_with("off"):
			m.visible = false
		main.player.visible = false
		sky(p[1], float(p[2]))
		look(t * point(p[3]), t * point(p[4]), float(p[5]) if p.size() > 5 else 60.0)
		await settled()
		await sec(0.4)
		await shot(p[0])
		print("%s: %d draw calls, %d triangles" % [p[0], RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)])
		m.visible = true
	# the player's own eyes and hands
	main.player.visible = true
	if main.hud:
		main.hud.set("visible", true)
	sky("clear", 10.5)
	for side: float in [-1.0, 1.0]:
		main.player.global_position = t * Vector3(1.35 * side, 0.1, 0.1)
		main.player.cam.make_current()
		await sec(0.3)
		var d: Vector3 = t * Vector3(0.1, 0.6, 0.0) - main.player.cam.global_position
		main.player.rotation.y = atan2(-d.x, -d.z)
		main.player.get_node("Head").rotation.x = atan2(d.y, Vector2(d.x, d.z).length())
		await sec(0.6)
		var at: Node = main.player.looking_at
		ok(at == m, "from %s you point at the moped (%s)" % ["the left" if side < 0.0 else "the right", at])
		await shot("hands_%s" % ["left" if side < 0.0 else "right"])
	m.get_meta("act").call()
	await until(func() -> bool: return asked() != null, "the question", 10)
	await sec(0.5)
	await shot("question")
	answer(true)
	await until(func() -> bool: return main.trip == null and free_hands(), "riding home", 60)
	ok(main.trip == null and game.g.cars.is_empty(), "home again on the moped, without a car")
	await shot("home")
	print("moped: %d good, %d bad" % [good, bad.size()])
	print("flow done")
	get_tree().quit(1 if bad else 0)
