extends SceneTree
## Every place where a car is sold, with the seller and a car in it, as play/visit.gd puts them there: the picture on arrival, a look at the
## person, the door from 2 m. Checks as well: both have ground, neither stands in anything, and you can walk from the car to the person.
##   gd_copy.sh <mirror> -s res://world/town/visits.gd -- <out dir> [WxH] [hour=10.5] [wet=0] [only=carla,bev] [second] [doors]
var _eye: SubViewport
var _bad := 0

func _init() -> void: _go.call_deferred()

func _frames(n: int) -> void: for i in n: await process_frame

func _floor(p: Vector3) -> Vector3:
	var h := root.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3.UP * 3.0, p + Vector3.DOWN * 12.0, 1))
	if h: p.y = h.position.y
	else: _bad += 1; print("  NO GROUND at %s" % p)
	return p

func _hits(shape: Shape3D, at: Transform3D, not_: Array[RID]) -> Array:
	var q := PhysicsShapeQueryParameters3D.new(); q.shape = shape; q.transform = at; q.collision_mask = 1; q.exclude = not_
	return root.get_world_3d().direct_space_state.intersect_shape(q, 4)

func _go() -> void:
	var a := OS.get_cmdline_user_args(); var size := Vector2i(960, 540); var hour := 10.5; var wet := 0.0; var only: PackedStringArray = []; var second := false; var doors := false
	for s in a.slice(1):
		if s.begins_with("hour="): hour = float(s.substr(5))
		elif s.begins_with("wet="): wet = float(s.substr(4))
		elif s.begins_with("only="): only = s.substr(5).split(",")
		elif s == "second": second = true
		elif s == "doors": doors = true
		elif s.contains("x"): size = Vector2i(int(s.get_slice("x", 0)), int(s.get_slice("x", 1)))
	root.unfocusable = true; root.size = Vector2i(480, 270); root.disable_3d = true
	_eye = SubViewport.new(); _eye.size = Vector2i(480, 270); _eye.render_target_update_mode = SubViewport.UPDATE_ALWAYS; root.add_child(_eye); _eye.use_occlusion_culling = root.use_occlusion_culling; _eye.msaa_3d = Viewport.MSAA_2X; _eye.screen_space_aa = Viewport.SCREEN_SPACE_AA_SMAA
	var c := Camera3D.new(); c.near = 0.05; c.far = 5000.0; c.fov = 60.0; _eye.add_child(c); c.make_current(); c.position = Vector3(22, 8.2, -93); await _frames(6)
	var town: Node3D = (load("res://world/town/town.tscn") as PackedScene).instantiate(); var parts: Array[Node3D] = []
	for n in town.get_children(): if n is Node3D and n.name != "spots": n.visible = false; parts.append(n)
	root.add_child(town); town.set("wet", wet); town.set("time_of_day", hour); await _frames(8)
	for n in parts: n.visible = true; await _frames(6)
	var plan: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://world/town/plan.json")); var where: GDScript = load("res://play/where.gd"); var cars: GDScript = load("res://play/car.gd"); var people: Dictionary = load("res://sim/sim_people.gd").get_script_constant_map().SELLERS; var rng: GDScript = load("res://sim/sim_rng.gd"); var make: GDScript = load("res://sim/sim_car.gd"); var stand_in: GDScript = load("res://play/stand_in.gd"); var i := 0
	for who_: String in plan.sellers:
		i += 1; var s: Dictionary = plan.sellers[who_]; var key := who_.to_snake_case()
		if only and not Array(only).any(func(o: String) -> bool: return key.begins_with(o)): continue
		var id: String = s.get("second_spot" if second else "spot"); await physics_frame
		var car: Node3D = cars.make(make.create(rng.make(i * 31), "pico", "v%d" % i, 0.5), {}); root.add_child(car); var home: Transform3D = where.spot(id); home.origin = _floor(home.origin); car.global_transform = home; car.call("park", true); car.reset_physics_interpolation()
		var side := home.basis.x; var nose := -home.basis.z; var len_: float = car.get("size").z; var look: Dictionary = {}
		for p: Dictionary in people.values(): if p.id == s.type: look = p.look
		var who: Node3D = stand_in.somebody(who_, look); root.add_child(who); var place: Dictionary = town.call("seller", who_)
		who.global_position = _floor(place.stand.origin if place.has("stand") and not second else home.origin + nose * (len_ * 0.5 + 0.55) + side * 1.25)
		var me := _floor(home.origin + nose * (len_ * 0.5 + 3.4) - side * 2.0); var mine: Array[RID] = [car.call("get_rid"), who.call("get_rid")]
		var body := CapsuleShape3D.new(); body.radius = 0.3; body.height = 1.5
		for k: Array in [["seller", who.global_position], ["player", me]]:
			for h in _hits(body, Transform3D(Basis.IDENTITY, k[1] + Vector3.UP * 0.95), mine): _bad += 1; print("  %s: the %s stands in %s" % [who_, k[0], (h.collider as Node).get_path()])
		var box := BoxShape3D.new(); box.size = Vector3(1.9, 1.2, len_ + 0.2)
		for h in _hits(box, home.translated_local(Vector3(0, 0.95, 0)), mine): _bad += 1; print("  %s: the car stands in %s" % [who_, (h.collider as Node).get_path()])
		var ray := root.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(me + Vector3.UP * 0.9, who.global_position + Vector3.UP * 0.9, 1, mine))
		if ray: print("  %s: %s is between you and the seller" % [who_, (ray.collider as Node).get_path()])
		c.global_position = me + Vector3.UP * 1.68; c.look_at(car.global_position + Vector3.UP * 0.9); who.call("look_at_point", c.global_position); _eye.size = size; if not doors: await _frames(30); await _shoot(a[0], "%02d_%s_a" % [i, key])
		var face: Vector3 = who.call("head_point"); var d := c.global_position - face; d.y = 0; c.global_position = face + d.normalized() * 1.7 + Vector3.UP * 0.05; c.look_at(face - Vector3.UP * 0.25); who.call("look_at_point", c.global_position); if not doors: await _frames(20); await _shoot(a[0], "%02d_%s_b" % [i, key])
		if place.has("door"):
			var o: Vector3 = _floor(place.door.origin); var out := -Vector3(sin(deg_to_rad(s.door_rotation)), 0, cos(deg_to_rad(s.door_rotation))); var p := o + out * 2.1; c.global_position = _floor(p + out.cross(Vector3.UP) * 0.5) + Vector3.UP * 1.68; c.look_at(o - out * 0.3 + Vector3.UP * 1.25); await _frames(16); await _shoot(a[0], "%02d_%s_c" % [i, key])
		print("%s at %s, car on %s, %.1f m from the person to the car" % [who_, s.address, id, who.global_position.distance_to(home.origin)]); who.free(); car.free(); await _frames(2)
	print("OK" if _bad == 0 else "%d things are wrong" % _bad); quit(0 if _bad == 0 else 1)

func _shoot(dir: String, n: String) -> void:
	await RenderingServer.frame_post_draw; _eye.get_texture().get_image().save_png("%s/%s.png" % [dir, n])
