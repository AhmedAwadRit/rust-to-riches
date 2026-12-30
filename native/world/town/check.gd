extends SceneTree
## Checks the town against plan.json: every spot has ground at the right height with room for a car, every door has room to stand,
## and the loop is smooth and free along the driving lane.   gd.sh --headless -s res://world/town/check.gd

var _space: PhysicsDirectSpaceState3D
var _bad := 0

func _init() -> void:
	_go.call_deferred()

func _go() -> void:
	var town: Node3D = (load("res://world/town/town.tscn") as PackedScene).instantiate(); root.add_child(town)
	for i in 4: await physics_frame
	_space = root.get_world_3d().direct_space_state
	var plan: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://world/town/plan.json")); var floors := {}
	for p: Dictionary in plan.plots: floors[p.id] = float(p.get("floor", 0.0))
	var n := 0; var car := BoxShape3D.new(); car.size = Vector3(1.9, 1.35, 4.7); var man := CapsuleShape3D.new(); man.radius = 0.28; man.height = 1.75
	for s: Dictionary in plan.spots:
		var f: float = floors.get(s.plot, 0.0); var at := Vector3(s.at[0], f, s.at[1]); var hit := _ray(at + Vector3.UP * 3.0, at + Vector3.DOWN * 12.0); n += 1
		if not hit: _fail("%s: no ground" % s.id); continue
		if absf(hit.position.y - f) > 0.35: _fail("%s: ground at %.2f, plan says %.2f (%s)" % [s.id, hit.position.y, f, hit.collider.name])
		if s.use in ["seller", "sale", "auction", "park", "valdane", "rival"] or String(s.id).begins_with("valdane") or String(s.id).begins_with("auction_") and s.id != "auction_block":
			var b := Basis(Vector3.UP, deg_to_rad(s.rotation)); var low := 99.0; var high := -99.0
			for q: Vector3 in [Vector3(-0.8, 0, -1.4), Vector3(0.8, 0, -1.4), Vector3(-0.8, 0, 1.4), Vector3(0.8, 0, 1.4)]:
				var h := _ray(at + b * q + Vector3.UP * 3.0, at + b * q + Vector3.DOWN * 12.0)
				if h: low = minf(low, h.position.y); high = maxf(high, h.position.y)
			if high - low > 0.12: _fail("%s: wheels stand %.2f m apart in height" % [s.id, high - low])
			var o := _touch(car, Transform3D(b, Vector3(at.x, high + 0.95, at.z)))
			if o: _fail("%s: a car would touch %s" % [s.id, o])
	print("%d spots looked at" % n)
	var m := 0
	for who: String in plan.sellers:
		var s: Dictionary = plan.sellers[who]
		for k: String in s:
			var v: Variant = s[k]
			if v is Array and v.size() == 2 and v[0] is float: # a door is the wall it is in: stand one step outside
				var o := Vector3.ZERO if k != "door" else Basis(Vector3.UP, deg_to_rad(float(s.get("door_rotation", 0.0)))) * Vector3(0, 0, -0.75)
				_stand("%s %s" % [who, k], [v[0] + o.x, v[1] + o.z], man); m += 1
	print("%d places to stand looked at" % m)
	_drive(plan)
	print("OK" if _bad == 0 else "%d PROBLEMS" % _bad); quit(mini(_bad, 1))

func _stand(what: String, v: Array, man: Shape3D) -> void:
	var a := Vector3(v[0], 0, v[1]); var h := _ray(a + Vector3.UP * 40.0, a + Vector3.DOWN * 10.0); var y := -99.0
	while h: # the lowest ground with head room
		y = h.position.y; h = _ray(Vector3(a.x, y - 0.4, a.z), a + Vector3.DOWN * 10.0)
		if h and absf(h.position.y - y) < 1.8: break
	if y < -50.0: _fail("%s: no ground" % what); return
	var o := _touch(man, Transform3D(Basis.IDENTITY, Vector3(a.x, y + 0.95, a.z)))
	if o: _fail("%s at (%.1f, %.1f, %.1f): blocked by %s" % [what, a.x, y, a.z, o])

func _drive(plan: Dictionary) -> void:
	var slab := BoxShape3D.new(); slab.size = Vector3(1.9, 1.1, 2.0)
	for r: Dictionary in plan.roads:
		var p := _line(r); var len := 0.0; var worst := 0.0; var where := Vector3.ZERO; var steps := 0; var free := true; var named := 0; var ys: Array[float] = []; var last := Vector3.INF
		for i in p.size() - 1: len += p[i].distance_to(p[i + 1])
		for lane: float in [float(r.width) * 0.25, float(r.width) * -0.25]:
			ys.clear(); var d := 6.0
			while d < len - 6.0:
				var a := _along(p, d); var t := (_along(p, d + 0.5) - _along(p, d - 0.5)).normalized(); var q := a + Vector3(-t.z, 0, t.x) * lane; var h := _ray(Vector3(q.x, a.y + 2.0, q.z), Vector3(q.x, a.y - 3.0, q.z))
				if not h: _fail("%s: no road at %.0f, %.0f" % [r.id, q.x, q.z]); break
				ys.append(h.position.y); last = h.position; named += int(String(h.collider.get_meta("road", "")) == r.id)
				if ys.size() > 2:
					var jump := absf(ys[-1] - 2.0 * ys[-2] + ys[-3]); steps += 1
					if jump > worst: worst = jump; where = h.position
				if fmod(d, 2.0) < 0.25:
					var o := _touch(slab, Transform3D(Basis.looking_at(t, Vector3.UP), last + Vector3.UP * 0.95))
					if o: _fail("%s: %s stands in the lane at (%.0f, %.0f)" % [r.id, o, last.x, last.z]); free = false; d += 6.0
				d += 0.25
		if named < steps * 0.8: _fail("%s: only %d of %d places know which road they are" % [r.id, named, steps])
		print("%-16s %4.0f m  largest bend in 0.25 m: %.1f mm at (%.0f, %.0f)%s" % [r.id, len, worst * 1000.0, where.x, where.z, "" if free else "  BLOCKED"])

func _line(r: Dictionary) -> PackedVector3Array:
	var out := PackedVector3Array(); var pts: Array = r.points; var arcs := {}
	for c: Dictionary in r.get("corners", []): arcs[int(c.point)] = c
	for i in pts.size():
		var y := float(pts[i][2])
		if not arcs.has(i): out.append(Vector3(pts[i][0], y, pts[i][1])); continue
		var c: Dictionary = arcs[i]; var o := Vector2(c.center[0], c.center[1]); var a := Vector2(c.arc_from[0], c.arc_from[1]) - o; var b := Vector2(c.arc_to[0], c.arc_to[1]) - o; var turn := a.angle_to(b)
		for k in 13: var v := o + a.rotated(turn * k / 12.0); out.append(Vector3(v.x, y, v.y))
	return out

func _along(p: PackedVector3Array, d: float) -> Vector3:
	for i in p.size() - 1:
		var l := p[i].distance_to(p[i + 1])
		if d <= l or i == p.size() - 2: return p[i].lerp(p[i + 1], d / maxf(l, 0.001))
		d -= l
	return p[-1]

func _ray(a: Vector3, b: Vector3) -> Dictionary: return _space.intersect_ray(PhysicsRayQueryParameters3D.create(a, b, 1))

func _touch(s: Shape3D, t: Transform3D) -> String:
	var q := PhysicsShapeQueryParameters3D.new(); q.shape = s; q.transform = t; q.collision_mask = 1; var h := _space.intersect_shape(q, 4)
	return "" if h.is_empty() else "%s/%s" % [(h[0].collider as Node).get_parent().name, (h[0].collider as Node).name]

func _fail(s: String) -> void: _bad += 1; print("  ! " + s)
