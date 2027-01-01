extends RefCounted
## What the driver works from the seat, measured on all cars: wipers on the glass, the window inside the door, turn signals on time.
##   bash tools/gd_copy.sh <mirror> --headless -s res://tests/run.gd -- test_seat_controls
## One car: put its name in the environment as SEAT_CAR.

const T := preload("res://tests/t.gd")
const CARS := ["brute", "cuneo", "goshawk", "hauler", "kanzler", "loaf", "magpie", "nonna", "pico", "quarry", "sedan", "sprint", "wagon"]
const TICK := 1.0 / 60.0
const MM := 1000.0
var most := 0.0           ## milliseconds the slowest of the shapes took

func _tree() -> SceneTree:
	return Engine.get_main_loop()

func _cars() -> Array:
	var one := OS.get_environment("SEAT_CAR")
	return Array(one.split(",")) if one else CARS

func _car(id: String) -> Car:
	var car := Car.make(SimCar.create(SimRng.make(7), id, "bench", 0.9))
	_tree().root.add_child(car)
	await _tree().process_frame
	return car

func _seat(car: Car) -> SeatControls:
	var s := SeatControls.on(car)
	s.set_physics_process(false)          # the test counts the ticks
	car._warn_lamps()                     # as when somebody sits down
	car.car.signs = {}                    # some come with dead wiring
	most = 0.0
	while s._todo:
		var t := Time.get_ticks_usec()
		s._todo.pop_front().call()
		most = maxf(most, (Time.get_ticks_usec() - t) / 1000.0)
	return s

func _run(s: SeatControls, seconds: float, each := Callable()) -> void:
	for i in roundi(seconds / TICK):
		s._physics_process(TICK)
		if each.is_valid():
			each.call(i * TICK)

## The corners of a bent mesh where the picture shows them, in its own node's space.
func _bent(m: ArrayMesh, bones: Skeleton3D, skin: Skin, s: int) -> PackedVector3Array:
	var a := m.surface_get_arrays(s)
	var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var b: PackedInt32Array = a[Mesh.ARRAY_BONES]
	var w: PackedFloat32Array = a[Mesh.ARRAY_WEIGHTS]
	var move: Array[Transform3D] = []
	for i in skin.get_bind_count():
		move.append(bones.get_bone_global_pose(skin.get_bind_bone(i)) * skin.get_bind_pose(i))
	var out := PackedVector3Array()
	for i in v.size():
		var p := Vector3.ZERO
		for k in 4:
			if w[i * 4 + k] > 0.0:
				p += move[b[i * 4 + k]] * v[i] * w[i * 4 + k]
		out.append(p)
	return out

func _in_car(car: Car, n: Node3D) -> Transform3D:
	return car.global_transform.affine_inverse() * n.global_transform

## Every mesh that stands near the glass, as triangles in the car's space.
func _neighbors(car: Car, near: AABB, but: Array) -> Dictionary:
	var out := {}
	for m: MeshInstance3D in car.model.find_children("*", "MeshInstance3D", true, false):
		if m.mesh == null or not m.is_visible_in_tree() or String(m.name).begins_with("col_") or String(m.name).begins_with("glass_") or String(m.name).begins_with("far") or but.has(m) or m.get_parent() is BoneAttachment3D:
			continue
		var t := _in_car(car, m)
		if not (t * m.mesh.get_aabb()).intersects(near):
			continue
		var f := m.mesh.get_faces()
		var keep := PackedVector3Array()
		for i in range(0, f.size(), 3):
			var a := t * f[i]
			var b := t * f[i + 1]
			var c := t * f[i + 2]
			if AABB(a, Vector3.ZERO).expand(b).expand(c).intersects(near):
				keep.append_array([a, b, c])
		if keep:
			var tri := TriangleMesh.new()
			tri.create_from_faces(keep)
			out[String(m.name)] = tri
	return out

func _edges(ix: PackedInt32Array) -> Array[Vector2i]:
	var seen := {}
	for i in range(0, ix.size(), 3):
		for e in 3:
			var a := ix[i + e]
			var b := ix[i + (e + 1) % 3]
			seen[Vector2i(mini(a, b), maxi(a, b))] = true
	var out: Array[Vector2i] = []
	out.assign(seen.keys())
	return out

func test_wipers_stay_on_the_glass() -> void:
	for id: String in _cars():
		var car := await _car(id)
		var t0 := Time.get_ticks_usec()
		var s := _seat(car)
		var took := (Time.get_ticks_usec() - t0) / 1000.0
		T.check(s.wipers.size() >= 2, "%s: both wipers work, got %d" % [id, s.wipers.size()])
		var line := "  %-8s made in %3.0f ms, %3.0f at once " % [id, took, most]
		var glass := car.find("glass_windshield") as MeshInstance3D
		var tri := glass.mesh.generate_triangle_mesh()
		var near := (_in_car(car, glass) * glass.mesh.get_aabb()).grow(0.06)
		var others := _neighbors(car, near, s.wipers.map(func(w: SeatControls.Wiper) -> Node: return w.node))
		var cut := {}
		var cut_rest := {}
		var crossed := 0
		for w in s.wipers:
			var rear := String(w.node.name) == "wiper_rear"
			var g := car.find("glass_hatch") as MeshInstance3D if rear else glass
			var gt := g.mesh.generate_triangle_mesh() if rear else tri
			var to_glass := _in_car(car, g).affine_inverse() * _in_car(car, w.node)
			var last := w._bent.get_surface_count() - 1
			var ends := Vector2(INF, -INF)
			var flat: PackedVector3Array = w._bent.surface_get_arrays(last)[Mesh.ARRAY_VERTEX]
			for v in flat:
				ends = Vector2(minf(ends.x, v.x), maxf(ends.y, v.x))
			var gap := 0.0
			var deep := 0.0
			var off := 0
			# home again
			w.bend(0.0)
			var home := 0.0
			for q in w._bent.get_surface_count():
				var a: PackedVector3Array = w._bent.surface_get_arrays(q)[Mesh.ARRAY_VERTEX]
				var b := _bent(w._bent, w.bones, w._skin, q)
				for i in a.size():
					home = maxf(home, a[i].distance_to(b[i]))
			T.check(home < 0.0005, "%s %s: home again to half a millimeter, got %.2f" % [id, w.node.name, home * MM])
			for step in 26:
				w.bend(step / 25.0)
				var p := _bent(w._bent, w.bones, w._skin, last)
				var bins := PackedFloat32Array()
				bins.resize(10)
				bins.fill(INF)
				for i in p.size():
					var at := to_glass * p[i]
					var n := _normal(gt, at, (to_glass.basis * Vector3.UP).normalized())
					if n == Vector3.ZERO:
						off += 1 if step > 5 else 0
						continue
					var h := gt.intersect_ray(at + n * 0.1, -n)
					if h.is_empty():
						continue
					var d := (at + n * 0.1).distance_to(h.position) - 0.1 # above the glass: more than nothing
					var b := clampi(int((flat[i].x - ends.x) / (ends.y - ends.x) * 10.0), 0, 9)
					bins[b] = minf(bins[b], d)
				for d in bins:
					if d < INF:
						gap = maxf(gap, d)
						deep = maxf(deep, -d)
				if rear:
					continue
				# does anything of it go through what stands round it?
				var into_car := _in_car(car, w.node)
				for q in w._bent.get_surface_count():
					var ix: PackedInt32Array = w._bent.surface_get_arrays(q)[Mesh.ARRAY_INDEX]
					var v := _bent(w._bent, w.bones, w._skin, q)
					for e in _edges(ix):
						if v[e.x].distance_to(v[e.y]) < 0.0001 or w._bent.surface_get_arrays(q)[Mesh.ARRAY_BONES][e.x * 4] == SeatControls.Wiper.BONES + 1:
							continue
						for o: String in others:
							if (others[o] as TriangleMesh).intersect_segment(into_car * v[e.x], into_car * v[e.y]):
								if step == 0:
									cut_rest[o] = cut_rest.get(o, 0) + 1
								else:
									cut[o] = cut.get(o, {})
									cut[o][step] = cut[o].get(step, 0) + 1
			line += "| %s %3.0f deg gap %4.1f in %3.1f home %.2f off %d " % [String(w.node.name).trim_prefix("wiper_"), w.angle, gap * MM, deep * MM, home * MM, off]
			T.check(gap < 0.015, "%s %s: within 15 mm of the glass, got %.1f" % [id, w.node.name, gap * MM])
			T.check(deep < 0.004, "%s %s: not into the glass, got %.1f" % [id, w.node.name, deep * MM])
			T.check(off == 0, "%s %s: never past the edge of the glass (%d corners)" % [id, w.node.name, off])
			T.check(w.angle > 45.0, "%s %s: wipes, %.0f degrees" % [id, w.node.name, w.angle])
		# each other
		if s.wipers.size() < 2:
			print(line)
			car.free()
			continue
		var l := s.wipers[0]
		var r := s.wipers[1]
		for step in 26:
			l.bend(step / 25.0)
			r.bend(step / 25.0)
			var f := PackedVector3Array()
			for q in r._bent.get_surface_count():
				var v := _bent(r._bent, r.bones, r._skin, q)
				for i in r._bent.surface_get_arrays(q)[Mesh.ARRAY_INDEX]:
					f.append(_in_car(car, r.node) * v[i])
			var tr := TriangleMesh.new()
			tr.create_from_faces(f)
			for q in l._bent.get_surface_count():
				var v := _bent(l._bent, l.bones, l._skin, q)
				for e in _edges(l._bent.surface_get_arrays(q)[Mesh.ARRAY_INDEX]):
					if tr.intersect_segment(_in_car(car, l.node) * v[e.x], _in_car(car, l.node) * v[e.y]):
						crossed += 1
		T.check(crossed == 0, "%s: the wipers never touch each other (%d)" % [id, crossed])
		for o: String in cut:
			var worst := 0
			for k: int in cut[o]:
				worst = maxi(worst, cut[o][k])
			T.check(worst <= cut_rest.get(o, 0), "%s: a wiper goes through %s" % [id, o])
		print(line, "| crossed ", crossed, " | lies in ", cut_rest, " | cuts ", cut)
		car.free()

func _normal(tri: TriangleMesh, at: Vector3, about: Vector3) -> Vector3:
	var h := tri.intersect_ray(at + about * 0.12, -about)
	return (h.normal as Vector3) * signf((h.normal as Vector3).dot(about)) if h else Vector3.ZERO

func test_window_goes_into_the_door() -> void:
	for id: String in _cars():
		var car := await _car(id)
		var s := _seat(car)
		T.check(s.glasses.size() == 2 and s.glasses.all(func(g: SeatControls.Glass) -> bool: return g.pane != null), "%s: both windows in front move" % id)
		for g: SeatControls.Glass in s.glasses:
			if g.pane:
				_into_the_door("%s %s" % [id, g.id], car, s, g)
		car.free()

func _into_the_door(id: String, car: Car, s: SeatControls, g: SeatControls.Glass) -> void:
	var door := car.find("hinge_door_" + g.id) as MeshInstance3D
	var flip := Transform3D(Basis.from_scale(Vector3(g.pane.side, 1.0, 1.0)), Vector3.ZERO) # a door on the right as its mirror image
	var skin := SeatControls.Pane._faces(door, flip)
	var inner: Array[TriangleMesh] = []
	for n: String in ["door_inner_" + g.id, "door_card_" + g.id]:
		var m := car.find(n) as MeshInstance3D
		if m:
			inner.append(SeatControls.Pane._faces(m, flip * m.transform))
	var out := {}
	var proud := -INF
	var through := -INF
	var worst := Vector3.ZERO      # x, how far under the slot, z
	var p := g.pane
	for step in 9:
		var k := step / 8.0
		g.at = k
		s.place_window()
		if k == 0.0:
			continue
		for q in p._bent.get_surface_count():
			for v in _bent(p._bent, p.bones, p._skin, q):
				var at := flip * (p.node.transform * v)
				var a := skin.intersect_ray(Vector3(-0.5, at.y, at.z), Vector3.RIGHT)
				var below: bool = at.y < _belt(p, at.z) - 0.02
				if not below and k < 1.0:
					continue
				if a.is_empty():
					out[step] = out.get(step, 0) + 1
					continue
				proud = maxf(proud, a.position.x - at.x)
				var in_ := INF
				for t in inner:
					var b := t.intersect_ray(Vector3(-0.5, at.y, at.z), Vector3.RIGHT)
					if b:
						in_ = minf(in_, b.position.x)
				if at.x - in_ > through:
					through = at.x - in_
					worst = Vector3(at.x, at.y - _belt(p, at.z), at.z)
	print("  %-8s down %3.0f mm, surface off by %.1f mm, hangs at x %.3f, through the skin %.1f mm, through the card %.1f mm, outside %s, aside %.1f mm, winder %s" % [id, p.drop * MM, p.rough * MM, p.inside, proud * MM, through * MM, out, p.aside * MM, g.winder != null])
	T.check(out.is_empty(), "%s: all of the glass is in the door: %s" % [id, out])
	T.check(proud < 0.0, "%s: the glass never comes through the outside of the door, %.1f mm" % [id, proud * MM])
	T.check(through < 0.0, "%s: nor through the inside, %.1f mm at %s" % [id, through * MM, worst])
	g.at = 0.0
	s.place_window()
	T.check(p.node.mesh == p._was and p.node.transform.is_equal_approx(p.node_home), "%s: shut again" % id)

func _belt(p: SeatControls.Pane, z: float) -> float:
	var f := clampf((z - p._box.position.z) / p._box.size.z, 0.0, 1.0) * (p._belt.size() - 1)
	var i := mini(int(f), p._belt.size() - 2)
	return lerpf(p._belt[i], p._belt[i + 1], f - i)

# ---------- signals, stalks, dead battery ----------

## How bright a side is. Lenses with a shader of their own cannot be asked without a picture, so for those it is what they were told.
func _shine(car: Car, side: String) -> float:
	var s := SeatControls.on(car)
	var told: float = SeatControls.SIGNAL_ENERGY * s._glow[side]
	for g: Array in car._glow.get("indicator_" + side, []):
		if g[0] is BaseMaterial3D and g[1] > 0.0 and absf(g[0].emission_energy_multiplier / g[1] - told) > 0.01:
			T.check(false, "%s %s: a lamp shines %.2f instead of %.2f" % [car.car.model, side, g[0].emission_energy_multiplier / g[1], told])
			return -1.0
	return told

func test_turn_signals() -> void:
	for id: String in _cars():
		var car := await _car(id)
		var s := _seat(car)
		T.check(car._glow.get("indicator_l", []).size() > 0 and car._glow.get("indicator_r", []).size() > 0, "%s: lamps on both sides" % id)
		T.check(car._warn.has("indicator"), "%s: a lamp in the dash" % id)
		# --- a minute of it
		s.set_meta("now", 10.0)
		s.press("l")
		var seen := {"flashes": 0, "was": 0.0, "other": 0.0, "dash": 0, "up": 0.0, "slow": 0.0}
		_run(s, 60.0, func(_t: float) -> void:
			var k: float = _shine(car, "l") / SeatControls.SIGNAL_ENERGY
			if k >= 0.5 and seen.was < 0.5:
				seen.flashes += 1
			if k > seen.was and k < 0.95:
				seen.up += TICK
			elif k >= 0.95:
				seen.slow = maxf(seen.slow, seen.up)
				seen.up = 0.0
			if k > 0.9 and not "indicator" in car.warnings():
				seen.dash += 1
			seen.was = k
			seen.other = maxf(seen.other, _shine(car, "r")))
		T.check(absi(seen.flashes - 85) <= 1, "%s: 85 flashes a minute, got %d" % [id, seen.flashes])
		T.check(seen.slow > 0.04 and seen.slow < 0.11, "%s: a bulb takes about 80 ms, got %.0f" % [id, seen.slow * MM])
		T.check(seen.other == 0.0, "%s: the other side stays dark" % id)
		T.check(seen.dash == 0, "%s: the lamp in the dash goes with it" % id)
		# --- back from a corner
		car._steer = 0.6
		_run(s, 0.5)
		car._steer = 0.0
		_run(s, 0.1)
		T.check(s.signals.l, "%s: a turn to the other side leaves it on" % id)
		car._steer = -0.1
		_run(s, 0.5)
		car._steer = 0.0
		_run(s, 0.1)
		T.check(s.signals.l, "%s: so does a bend in the road" % id)
		car._steer = -0.6
		_run(s, 0.5)
		T.check(s.signals.l, "%s: and it is on through the corner" % id)
		car._steer = 0.0
		_run(s, 0.3)
		T.check(not s.signals.l and _shine(car, "l") == 0.0, "%s: off after the corner" % id)
		# --- both keys
		s.set_meta("now", 100.0)
		s.press("l")
		s.set_meta("now", 100.3)
		s.press("r")
		_run(s, 0.2)
		T.check(s.signals.l and s.signals.r and _shine(car, "l") > 4.0 and _shine(car, "r") > 4.0, "%s: both keys at once are hazard lights" % id)
		car._steer = -0.6
		_run(s, 0.2)
		car._steer = 0.0
		_run(s, 0.2)
		T.check(s.signals.l and s.signals.r, "%s: which no corner puts out" % id)
		s.set_meta("now", 110.0)
		s.press("r")
		T.check(not s.signals.l and not s.signals.r, "%s: either key puts them out" % id)
		s.set_meta("now", 120.0)
		s.press("l")
		s.set_meta("now", 121.0)
		s.press("r")
		T.check(s.signals.r and not s.signals.l, "%s: one after the other changes sides" % id)
		# --- the stalk
		var tilt := {}
		for which: String in ["l", "r"]:
			s.signal_to(which)
			_run(s, 0.3)
			var n := car.find("stalk_l")
			if n == null:
				continue
			var st: Dictionary = s._stalks.stalk_l
			var turn: Basis = n.transform.basis * (st.home as Transform3D).basis.inverse()
			tilt[which] = rad_to_deg(turn.get_rotation_quaternion().get_angle())
			var end := _far_end(n as MeshInstance3D)
			var up: float = (n.transform * end).y - ((st.home as Transform3D) * end).y
			T.near(tilt[which], 8.0, "%s: the stalk tilts" % id, 0.1)
			T.check(up > 0.004 if which == "r" else up < -0.004, "%s: the stalk goes %s for %s, %.0f mm" % [id, "up" if which == "r" else "down", which, up * MM])
		T.check(tilt.size() == 2, "%s has a stalk on the left" % id)
		# --- out of the car
		s.leave()
		_run(s, 0.4)
		T.check(_shine(car, "l") + _shine(car, "r") == 0.0 and not "indicator" in car.warnings(), "%s: dark when you get out" % id)
		if car.find("stalk_l"):
			T.check(car.find("stalk_l").transform.is_equal_approx(s._stalks.stalk_l.home), "%s: and the stalk is back" % id)
		print("  %-8s %d flashes, bulb %.0f ms, stalk %s" % [id, seen.flashes, seen.slow * MM, tilt])
		car.free()

func _far_end(m: MeshInstance3D) -> Vector3:
	var far := Vector3.ZERO
	for v in m.mesh.get_faces():
		if v.length() > far.length():
			far = v
	return far

func test_wipers_finish_and_park() -> void:
	for id: String in _cars():
		var car := await _car(id)
		var s := _seat(car)
		for pace: float in [45.0, 65.0]:
			s.switch_wipers()
			var sweeps := {"n": 0, "was": s.phase}
			_run(s, 20.0, func(_t: float) -> void:
				if s.phase < sweeps.was:
					sweeps.n += 1
				sweeps.was = s.phase)
			T.check(absf(sweeps.n - pace / 3.0) <= 1.0, "%s: %.0f sweeps a minute, got %d in 20 s" % [id, pace, sweeps.n])
		while s.phase < 0.2 or s.phase > 0.4:
			_run(s, TICK)
		s.switch_wipers()
		T.check(s.wiping == 0 and s.phase > 0.0, "%s: switched off half way up" % id)
		var top := {"k": 0.0}
		_run(s, 1.5, func(_t: float) -> void: top.k = maxf(top.k, s.phase))
		T.check(top.k > 0.9 and s.phase == 0.0, "%s: they finish the sweep" % id)
		for w in s.wipers:
			T.check(w.node.mesh == w._was and w.node.skin == null, "%s: %s lies as it was modeled" % [id, w.node.name])
			var line := w.line(0.0)
			T.check(line.size() == 9 and line[0].distance_to(line[8]) > 0.2 and w.node.mesh == w._was, "%s: the line of the rubber can be read without moving it" % id)
		car.free()

func test_a_dead_battery() -> void:
	var car := await _car("sedan")
	var s := _seat(car)
	T.check(car.asm == null and not s.dead(), "there is current, and nobody had to build the engine to know it")
	car.add_engine()
	T.check(car.asm != null and not s.dead(), "with the engine there it is the same")
	s.press("l")
	s.switch_wipers()
	_run(s, 0.6)
	T.check(s.phase > 0.0, "the wipers go")
	car.asm.state.parts.battery_lead_neg.on = false
	T.check(s.dead(), "without a lead there is none")
	var phase := s.phase
	_run(s, 3.0)
	T.check(s.phase == phase and _shine(car, "l") == 0.0 and not "indicator" in car.warnings(), "nothing shines and nothing wipes")
	s._start_winding()
	_run(s, 1.0)
	T.check(s.window > 0.2, "but a crank needs no current")
	car.asm.state.parts.battery_lead_neg.on = true
	T.check(not s.dead(), "and with the lead back on there is some again")
	car.car.signs = {"wiring": ["deadElectrics"]}
	T.check(s.dead(), "dead wiring is just as bad")
	# a car that comes back from the saved game with its battery out
	car.car.signs = {}
	car.asm.state.parts.battery.on = false
	var kept := car.remember()
	car.free()
	car = await _car("sedan")
	car.extra = kept
	T.check(car.asm == null and SeatControls.on(car).dead(), "nor does it have any when it was put away without a battery")
	car.free()

## From the seat: the key means your own window, and the other one while you look at it.
func test_the_window_you_face() -> void:
	for id: String in _cars():
		var car := await _car(id)
		var s := _seat(car)
		var d := Driver.new()
		d.camera = Camera3D.new()
		car.add_child(d.camera)
		d.camera.position = car.spots.eye
		d.active = true
		s.driver = d
		var say := [{}]
		s.prompt.connect(func(p: Dictionary) -> void: say[0] = p)
		s._look()
		T.check(s._faced() == s.glasses[0], "%s: straight on it is your own" % id)
		var far: SeatControls.Glass = s.glasses[1]
		d.camera.look_at(far.pane.middle())
		s._look()
		T.check(s._faced() == far, "%s: to the right it is the passenger's" % id)
		if far.winder:
			d.camera.look_at(far.winder.global_transform * Vector3(0.03, 0.03, 0.0))
			s._look()
			T.check(s._aimed == far, "%s: its winder can be reached, %.2f m away" % [id, far.winder.global_position.distance_to(d.camera.global_position)])
		T.check(say[0].get("name", "") == "the far window", "%s: and the screen says so: %s" % [id, say[0]])
		s._start_winding(s._faced())
		_run(s, 1.0)
		s._stop_winding()
		T.check(far.at > 0.2 and s.window == 0.0, "%s: that one goes down, yours stays: %.2f" % [id, far.at])
		s.driver = null
		d.free()
		car.free()

func test_the_winder() -> void:
	for id: String in _cars():
		var car := await _car(id)
		var s := _seat(car)
		if s.pane == null:
			car.free()
			continue
		var turn := {"sum": 0.0, "was": s._winder.transform.basis if s._winder else Basis.IDENTITY, "low": INF}
		var watch := func(_t: float) -> void:
			if s._winder:
				var b := s._winder.transform.basis
				turn.sum += rad_to_deg(((turn.was as Basis).inverse() * b).get_rotation_quaternion().get_angle())
				turn.was = b
		s._start_winding()
		_run(s, 1.0, watch)
		s._stop_winding()
		var at := s.window
		_run(s, 1.0, watch)
		T.check(at > 0.2 and at < 0.4 and s.window == at, "%s: it stops where you let go, at %.2f" % [id, at])
		s._way = 1.0
		s._start_winding()
		_run(s, 4.0, watch)
		T.check(s.window == 1.0 and not s._winding, "%s: down" % id)
		if s._winder:
			T.near(turn.sum / 360.0, 3.5, "%s: turns of the winder" % id, 0.02)
		else:
			T.check(id == "cuneo", "%s has a winder" % id)
		s._start_winding()
		_run(s, 4.0)
		T.check(s.window == 0.0 and s.pane.node.mesh == s.pane._was, "%s: and up again" % id)
		car.free()
