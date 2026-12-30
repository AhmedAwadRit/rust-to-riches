extends SceneTree
## Makes everybody once, the way the game does it, and says what is wrong.
##   gd.sh --headless --fixed-fps 30 -s res://people/check_people.gd

func _init() -> void:
	_go.call_deferred()
	create_timer(400.0).timeout.connect(func() -> void:
		print("took too long")
		quit(1))

func _go() -> void:
	var bad := 0
	var world := Node3D.new()
	root.add_child(world)
	var cam := Camera3D.new()
	cam.position = Vector3(0, 1.65, -2.0)
	world.add_child(cam)
	cam.make_current()
	var scene: PackedScene = load("res://people/person.tscn")
	var list: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/people/cast.json"))
	var names: Array = list.who.keys()
	names.append_array(["Marta and Uncle Joe", "Nobody Atall"])
	var most := 0
	var widest := 0.0
	var narrowest := 9.0
	for n: String in names:
		if list.who.has(n) and not ResourceLoader.exists("res://assets/people/cast/%s.res" % list.who[n]):
			print("missing: ", n)
			bad += 1
			continue
		var p: Node3D = scene.instantiate()
		p.set_person(n, {"hair": "short"})
		var before := _spread(p)
		world.add_child(p)
		var after := _spread(p)
		widest = maxf(widest, after)
		narrowest = minf(narrowest, before)
		if after > 0.22:
			print(n, ": arms spread on coming, ", snappedf(after, 0.01), " m")
			bad += 1
		p.look_at_point(cam.global_position)
		for f in 3:
			await process_frame
		for q: String in p.body.poses():
			p.pose(q, 0.05)
			await process_frame
			await process_frame
			for i in p.body.skeleton.get_bone_count():
				var t: Transform3D = p.body.skeleton.get_bone_global_pose(i)
				if not t.is_finite() or t.origin.length() > 4.0:
					print(n, ": ", p.body.skeleton.get_bone_name(i), " is lost in ", q)
					bad += 1
					break
		var h: Vector3 = p.head_point()
		if h.y < 0.8 or h.y > 2.0:
			print(n, ": head at ", h)
			bad += 1
		var tris := 0
		var dark := 0
		for m: MeshInstance3D in p.body.skeleton.find_children("*", "MeshInstance3D", false, false):
			var simple := String(m.name) in ["shade", "mid", "far"]
			var own := 0
			dark += int(m.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_OFF)
			for k in m.mesh.get_surface_count():
				own += (m.mesh as ArrayMesh).surface_get_array_index_len(k) / 3
				if m.get_surface_override_material(k) == null and m.material_override == null:
					print(n, ": no material on ", (m.mesh as ArrayMesh).surface_get_name(k))
					bad += 1
			if not simple:
				tris += own
			elif m.mesh.get_surface_count() != 1 or own > (1800 if m.name == "far" else 6000):
				print(n, ": ", m.name, " has ", m.mesh.get_surface_count(), " surfaces and ", own, " triangles")
				bad += 1
		if not p.body.data.has_meta("far_map"):
			print(n, ": no simple version for a distance")
			bad += 1
		if dark != 1:
			print(n, ": ", dark, " bodies throw a shadow, should be one")
			bad += 1
		most = maxi(most, tris)
		p.free()
	# walking there, looking a car over, shaking hands
	var a: Node3D = scene.instantiate()
	a.set_person("Rico Valdane", {})
	world.add_child(a)
	await a.walk_to(Vector3(2, 0, 1), 1.4)
	if a.global_position.distance_to(Vector3(2, 0, 1)) > 0.05:
		print("walked to ", a.global_position)
		bad += 1
	await a.look_over("wheel", Vector3(3, 0.3, 1), 0.4)
	await a.look_over("panel", Vector3(3, 0.9, 1), 0.4)
	await a.act("nod")
	a.say(1.0)
	var crowd := Crowd.new()
	world.add_child(crowd)
	crowd.fill([PackedVector3Array([Vector3(-8, 0, 3), Vector3(0, 0, 3), Vector3(6, 0, 9)])], 6, 3)
	for f in 90:
		await process_frame
	print("crowd of ", crowd.walkers.size(), ", first at ", crowd.walkers[0].body.position if crowd.walkers.size() > 0 else Vector3.ZERO)
	if not Figure.lost.is_empty():
		print("pictures that are not there or not imported: ", ", ".join(Figure.lost))
		bad += Figure.lost.size()
	print("hands beside the shoulders: ", snappedf(narrowest, 0.01), " m or more before coming, ", snappedf(widest, 0.01), " m or less after")
	print(names.size(), " people, ", bad, " problems, at most ", most, " triangles close by")
	quit(1 if bad > 0 else 0)

## How far the hands are out to the side of the shoulders.
func _spread(p: Node3D) -> float:
	var s: Skeleton3D = p.body.skeleton
	var out := 0.0
	for side in ["l", "r"]:
		var hand := s.get_bone_global_pose(s.find_bone("hand_" + side)).origin
		var arm := s.get_bone_global_pose(s.find_bone("upperarm_" + side)).origin
		out = maxf(out, absf(hand.x) - absf(arm.x))
	return out
