extends RefCounted
## Rust, paint and dirt on a flat board of known size and on the bench car. Without --headless this tests the graphics card's version,
## with it the plain GDScript one. Both have to pass, and test_same_both_ways compares them.

const T := preload("res://tests/t.gd")
const W := 1.6
const H := 0.8

func ok(yes: bool, why: String) -> void:
	T.check(yes, why)

func eq(got: Variant, want: Variant, why := "") -> void:
	T.check(got == want, "%s: got %s, want %s" % [why if why else "same", str(got).left(60), str(want).left(60)])

func near(got: float, want: float, give: float, why := "") -> void:
	T.near(got, want, why if why else "number", give)

func _car(over := {}) -> Dictionary:
	var b := {"rustLevel": 0.7, "cover": 0.0, "dirt": 0.5, "mismatch": null, "mismatchHex": null, "dents": [], "metrics": null, "map": null, "paint": null}
	b.merge(over, true)
	return {"seed": 31337, "color": "#7a2f2a", "body": b}

func _board(over := {}, size := 256) -> BodySurface:
	var root := Node3D.new()
	root.add_child(BenchMesh.board(W, H))
	(Engine.get_main_loop() as SceneTree).root.add_child(root)
	var s := BodySurface.dress(root, _car(over), {"size": size, "cpu_size": mini(size, 128), "key": "test_board"})
	_roots.append(root)
	return s

var _roots := []

func _bench(over := {}, size := 256) -> BodySurface:
	var root := BenchMesh.car()
	(Engine.get_main_loop() as SceneTree).root.add_child(root)
	_roots.append(root)
	return BodySurface.dress(root, _car(over), {"size": size, "cpu_size": mini(size, 128), "key": "test_bench"})

## Presses a tool on a point of the board: `x` from the front edge, `y` from the bottom edge, in meters.
func _dab(s: BodySurface, tool: String, x: float, y: float, r: float, dt := 1.0 / 60.0, times := 1) -> void:
	var h := s.hit(Vector3(2, 0.2 + y, -W / 2 + x), Vector3.LEFT, 3.0)
	for i in times:
		s.stroke(tool, h, dt, {"radius": r, "join": false})

func _sweep(s: BodySurface, tool: String, r := 0.14, times := 12) -> void:
	for i in times:
		for x in range(17):
			for y in range(9):
				_dab(s, tool, x * 0.1, y * 0.1, r, 0.08)

func test_board_has_the_area_it_has() -> void:
	var s := _board()
	near(s.layout.area, W * H, 1e-4)
	s.measure()
	near(s.total, W * H, W * H * 0.02)

func test_a_ray_finds_its_texel() -> void:
	var s := _board()
	var h := s.hit(Vector3(2, 0.6, 0.0), Vector3.LEFT, 3.0)
	ok(not h.is_empty(), "the ray hits the board")
	near(h.uv2.x, 0.5, 0.001)
	near(h.uv2.y, 0.5, 0.001)
	near(h.position.x, 0.8, 0.0001)
	near(h.normal.x, 1.0, 0.0001)
	ok(s.hit(Vector3(-2, 0.6, 0.0), Vector3.RIGHT, 5.0).is_empty(), "the back of a panel is not there")
	ok(s.hit(Vector3(2, 0.6, 0.0), Vector3.LEFT, 1.0).is_empty(), "too far away")

func test_rust_covers_what_the_car_was_rolled_with() -> void:
	near(_board().measure().rust, 0.24 * pow(0.7, 1.3), 0.006)
	near(_bench({"rustLevel": 0.3}).measure().rust, 0.24 * pow(0.3, 1.3), 0.006)

func test_same_car_same_rust() -> void:
	var a := _bench({"cover": 0.4, "mismatch": "shade"})
	var b := _bench({"cover": 0.4, "mismatch": "shade"})
	eq(a.maps.read(), b.maps.read(), "two copies of one car are the same to the last bit")
	var c := _car({"cover": 0.4})
	c.seed = 5
	var root := BenchMesh.car()
	(Engine.get_main_loop() as SceneTree).root.add_child(root)
	_roots.append(root)
	ok(BodySurface.dress(root, c, {"size": 256, "cpu_size": 128, "key": "test_bench"}).maps.read() != a.maps.read(), "another car is another car")

func test_a_painted_circle_measures_like_a_circle() -> void:
	var s := _board({"rustLevel": 0.04, "dirt": 0.05}, 256)
	_dab(s, "grind", 0.8, 0.4, 0.25, 1.0, 3)
	var m := s.measure()
	# On sound paint the disc bites where fall > 0.55, so within sqrt(0.45) of its radius.
	var circle := PI * 0.25 * 0.25 * 0.45 / (W * H)
	near(m.bare, circle, circle * 0.05)

func test_grind_prime_and_spray_removes_rust_for_good() -> void:
	var s := _board()
	_sweep(s, "grind", 0.14, 3)
	eq(snappedf(s.measure().rust, 0.0001), 0.0)
	ok(s.measure().bare > 0.98, "all of it is bare: %s" % s.measure())
	_sweep(s, "prime", 0.2, 2)
	ok(s.measure().primer > 0.98 and s.measure().bare < 0.01, "all of it is primed: %s" % s.measure())
	_sweep(s, "spray", 0.2, 2)
	var m := s.measure()
	ok(m.fresh > 0.98, "all of it is painted: %s" % m)
	near(m.hidden, 0.0, 1e-4)
	for d in 20:
		s.night(d, d + 1)
	near(s.measure().rust, 0.0, 1e-4)

func test_painting_over_rust_hides_it_then_it_comes_back() -> void:
	var s := _board()
	var before: float = s.measure().rust
	_sweep(s, "spray", 0.2, 2)
	var m := s.measure()
	near(m.rust, 0.0, 0.002)
	ok(m.hidden > before * 0.95, "hidden %f of %f" % [m.hidden, before])
	for d in 6:
		s.night(d, d + 1)
	ok(s.measure().rust > 0.01, "it comes back: %s" % s.measure())

func test_paint_on_bare_metal_rusts_again() -> void:
	var s := _board({"rustLevel": 0.04})
	_sweep(s, "grind", 0.14, 3)
	_sweep(s, "spray", 0.2, 2)
	eq(snappedf(s.measure().hidden, 0.001), 0.0)
	for d in 12:
		s.night(d, d + 1)
	ok(s.measure().hidden + s.measure().rust > 0.8, "no primer, no luck: %s" % s.measure())

func test_primer_does_not_hold_on_rust_or_shiny_paint() -> void:
	var s := _board()
	var before := s.measure()
	_sweep(s, "prime", 0.2, 1)
	near(s.measure().rust, before.rust, 0.01)
	near(s.measure().primer, 0.0, 0.02)

func test_washing_only_takes_dirt() -> void:
	var s := _board({"dirt": 0.9})
	var before := s.measure()
	ok(before.dirt > 0.2, "it starts dirty")
	_sweep(s, "wash", 0.3, 1)
	var m := s.measure()
	near(m.dirt, 0.0, 0.001)
	near(m.rust, before.rust, 1e-5)
	near(m.old, before.old, 1e-5)

func test_sellers_hide_rust_under_filler() -> void:
	var s := _board({"cover": 0.6})
	var m := s.measure()
	near(m.hidden / (m.hidden + m.rust), 0.6, 0.04)
	ok(s.finish_quality().filler > 0.03, "a magnet can find it")

func test_filler_hides_rust_and_counts_as_unpainted() -> void:
	var s := _board()
	_sweep(s, "sand", 0.2, 3)          # it only holds on something rough
	_sweep(s, "fill", 0.2, 6)
	var m := s.measure()
	ok(m.rust < 0.01 and m.hidden > 0.02 and m.bare > 0.9, "filled all over: %s" % m)

func test_reported_work_is_the_change_in_the_numbers() -> void:
	var s := _board({"dirt": 0.9})
	var before := s.measure()
	_dab(s, "wash", 0.5, 0.4, 0.3, 0.1)
	near(s.work_done().pct, (before.dirt - s.measure().dirt) * 100.0, 0.15)
	_sweep(s, "grind", 0.14, 3)
	s.work_done()
	_dab(s, "spray", 0.8, 0.4, 0.2, 0.4, 4)
	near(s.work_done().pct, s.measure().fresh * 100.0, 0.15)

func test_one_color_over_another_is_patchy() -> void:
	var s := _board({"rustLevel": 0.04, "paint": "#2b4f8c"})
	eq(s.measure().patchy, 0.0)
	_dab(s, "spray", 0.4, 0.4, 0.3, 0.4, 5)
	var m := s.measure()
	near(m.patchy, m.fresh, 1e-5)
	ok(m.fresh > 0.05, "some of it is blue")
	s.set_paint(Color("#3f8c2b"))
	near(s.measure().fresh, 0.0, 1e-5, "blue is old paint once the gun is green")

func test_paid_help_finishes_the_job() -> void:
	var s := _board()
	var due := s.left("grinder")
	ok(due > 5.0, "there is something to do")
	near(s.finish("grinder", due * 0.5), due * 0.5, due * 0.06)
	s.finish("grinder")
	eq(s.measure().rust, 0.0)
	s.finish("primer")
	s.finish("paint", 100.0, true)
	near(s.measure().fresh, 1.0, 1e-5)

func test_a_saved_car_looks_the_same() -> void:
	var s := _bench({"cover": 0.4})
	var untouched := s.save()
	eq(untouched.data, "", "a car nobody touched costs nothing")
	var h := s.hit(Vector3(2, 0.5, 0.0), Vector3.LEFT, 3.0)
	for tool: String in ["wash", "grind", "prime"]:
		for i in 30:
			s.stroke(tool, h, 0.03, {"radius": 0.2 if tool != "prime" else 0.1, "join": false})
	var d: Dictionary = JSON.parse_string(JSON.stringify(s.save()))
	var c := _car({"cover": 0.4, "map": d})
	var root := BenchMesh.car()
	(Engine.get_main_loop() as SceneTree).root.add_child(root)
	_roots.append(root)
	var t := BodySurface.dress(root, c, {"size": 256, "cpu_size": 128, "key": "test_bench"})
	var a: Array[PackedByteArray] = s.maps.read()
	var b: Array[PackedByteArray] = t.maps.read()
	# Layers come back within one step of fifteen. Gloss, dirt, scratches and color are kept in squares of two texels, so only their average counts.
	var worst := 0
	var off := 0.0
	for m in 3:
		for i in a[m].size():
			if m == 0 or (m == 1 and i % 4 == 0):
				worst = maxi(worst, absi(a[m][i] - b[m][i]))
			elif m == 1 or i % 4 < 3:              # water is not kept
				off += absi(a[m][i] - b[m][i])
	ok(worst <= 10, "no layer is off by more than 10 of 255: %d" % worst)
	ok(off / a[0].size() < 1.5, "the rest is off by %.2f of 255 on average" % (off / a[0].size()))
	for k: String in ["rust", "hidden", "bare", "primer", "dirt"]:
		near(t.measure()[k], s.measure()[k], 0.003, k)
	var again: Dictionary = t.save()
	c.body.map = again
	var u := t.restore(again)
	ok(u, "what was loaded can be saved and loaded again")
	for k: String in ["rust", "hidden", "bare", "primer", "dirt"]:
		near(t.measure()[k], s.measure()[k], 0.003, "%s, the second time" % k)

func test_a_browser_save_keeps_its_numbers() -> void:
	var raw := PackedByteArray()
	for i in 4000:                          # 10 % rust, 5 % hidden, 15 % bare, 10 % primer, 20 % fresh, 40 % old, 30 % dirt
		var kind := 2 if i < 400 else 6 if i < 600 else 0 if i < 1200 else 1 if i < 1600 else 4 if i < 2400 else 2
		raw.append((0xb0 if i < 600 else 0) | (kind << 1))
		raw.append(76)
	var m := _board({"map": Marshalls.raw_to_base64(raw), "paint": "#2b4f8c"}).measure()
	for k: Array in [["rust", 0.10], ["hidden", 0.05], ["bare", 0.15], ["primer", 0.10], ["fresh", 0.20], ["dirt", 0.298]]:
		near(m[k[0]], k[1], 0.02, k[0])

func test_open_doors_are_not_next_to_the_fender() -> void:
	var s := _bench({"dirt": 1.0})
	var door: Node3D = s.root.get_node("panel_door")
	var h := s.hit(Vector3(2, 0.5, -0.62), Vector3.LEFT, 3.0)          # the fender, 7 cm from the gap
	eq(s.layout.parts[h.part], "fender")
	var bits := s._reachable(h.part)
	ok(bits[0] & (1 << s.layout.parts.find("door")), "closed, the door gets wet too")
	door.rotate_y(-0.9)
	bits = s._reachable(h.part)
	ok(not (bits[0] & (1 << s.layout.parts.find("door"))), "open, it does not")
	var on_door := s.hit(door.to_global(Vector3(2, 0.5, 0.1)), door.global_basis * Vector3.LEFT, 3.0)
	eq(s.layout.parts[on_door.part], "door")
	near(on_door.rest.z, 0.1, 0.02, "a hit on an open door is noted where the door is when closed")

func test_paint_does_not_reach_the_neighbor_island() -> void:
	# In the atlas the bonnet starts 4 texels above the door. On the car it is half a meter away.
	var s := _bench({"rustLevel": 0.04, "dirt": 0.0})
	var h := s.hit(Vector3(2, 0.9, 0.2), Vector3.LEFT, 3.0)
	for i in 20:
		s.stroke("spray", h, 0.05, {"radius": 0.12, "join": false, "color": "#2b4f8c"})
	var a: Array[PackedByteArray] = s.maps.read()
	var n: int = s.maps.size
	var stray := 0
	for y in range(int(0.42 * n), n):
		for x in n:
			stray += 1 if a[1][(y * n + x) * 4] > 0 else 0
	eq(stray, 0, "no blue on the bonnet")
	ok(s.measure().fresh > 0.005, "and some on the door")

func test_dents_stay_put_and_come_out() -> void:
	var d := [{"seed": 12, "size": 0.2, "out": 0.0}, {"seed": 99, "size": 0.15, "out": 0.0}]
	var a := _bench({"dents": d.duplicate(true)})
	var b := _bench({"dents": d.duplicate(true)})
	eq(a.dents[0].at, b.dents[0].at)
	var at: Vector3 = a.dents[0].at
	var h := a.hit(at + a.dents[0].normal * 0.3, -a.dents[0].normal, 0.6)
	eq(a.dent_at(h), 0)
	ok(not a.pull_dent(0, 0.6), "not yet")
	ok(a.pull_dent(0, 0.6), "out")
	eq(a.car.body.dents[0].out, 1.0)
	eq(a.dent_at(h), -1)
	eq(a.push_dent(h, 0.18), 2)
	eq(a.car.body.dents.size(), 3)

func test_same_both_ways() -> void:
	if not BodyGpu.works():
		return
	var s := _bench({"cover": 0.4, "dirt": 0.7}, 256)
	var cpu := BodyCpu.new(s.layout, 128)
	cpu.generate(s.look)
	var h := s.hit(Vector3(2, 0.5, 0.0), Vector3.LEFT, 3.0)
	for tool: String in ["wash", "grind", "fill", "sand", "prime", "spray", "polish"]:
		for i in 12:
			var b := {"tool": BodySurface.TOOLS.find(tool), "from": h.rest, "to": h.rest, "normal": h.rest_normal, "radius": 0.3 - 0.02 * BodySurface.TOOLS.find(tool), "power": 0.05, "color": s.look.paint, "gloss": 0.9, "parts": PackedInt32Array([-1, -1, -1]), "dried": 0.0}
			s.maps.brush(b)
			cpu.brush(b)
		var x: PackedFloat32Array = s.maps.measure(-1)
		var y := cpu.measure(-1)
		for i in 16:
			near(x[i], y[i], 0.02, "%s, number %d" % [tool, i])

## The first version called its listeners from inside the card's own callback. The first one that read the card again took the whole engine down.
func test_listeners_may_read_the_card() -> void:
	var s := _bench({"dirt": 0.6})
	var h := s.hit(Vector3(2, 0.5, 0.0), Vector3.LEFT, 3.0)
	var heard := {"worked": 0, "measured": 0, "left": 0, "probed": 0, "rust": -1.0}
	var on_work := func(_tool: String, _pct: float, _under: Dictionary) -> void:
		heard.worked += 1
		heard.rust = s.measure().rust
		s.left("grind")
		s.probe(h)
	var on_measured := func(_m: Dictionary) -> void:
		heard.measured += 1
		s.measure()
		s.left("wash")
		s.maps.read()
	s.worked.connect(on_work)
	s.measured.connect(on_measured)
	var tree := Engine.get_main_loop() as SceneTree
	for i in 12:
		s.stroke("grind", h, 0.03, {"radius": 0.12, "join": false})
		await tree.process_frame
	s.lift()
	s.measure_later()
	s.left_later("spray", func(_much: float) -> void:
		heard.left += 1
		s.measure())
	s.probe(h, func(d: Dictionary) -> void:
		heard.probed += 1
		eq(d, s.probe(h), "asking later says the same"))
	for i in 240:
		if heard.worked and heard.measured and heard.left and heard.probed:
			break
		await tree.process_frame
	s.worked.disconnect(on_work)
	s.measured.disconnect(on_measured)
	for k: String in ["worked", "measured", "left", "probed"]:
		ok(heard[k] > 0, "%s was heard" % k)
	near(heard.rust, s.measure().rust, 0.02, "and what it read was the car")

func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE:
		for r: Node in _roots:
			if is_instance_valid(r):
				r.free()
