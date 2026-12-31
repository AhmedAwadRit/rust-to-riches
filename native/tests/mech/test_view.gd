extends "res://tests/mech/base.gd"
## The 3D layer without a picture: do bolts turn, do parts travel, does the mouse do what a hand would?

var view: AssemblyView
var work: WorkMode
var box: MechTools
var heard := []
var said := []
var hovers := []

func _set_up(car := {}, everything := true) -> void:
	var c := {"seed": 11, "rust": 0.0, "dirt": 0.3, "signs": []}
	c.merge(car, true)
	view = AssemblyView.new()
	tree().root.add_child(view)
	view.bind(FixtureEngine.build(), Assembly.create(Assembly.load_data("res://tests/mech/fixture.json"), c))
	var bench := Node3D.new()
	view.add_child(bench)
	bench.position = Vector3(1.2, 0.0, 0)
	view.add_bench(bench, Vector2(1.4, 0.6))
	view.tray = Node3D.new()
	bench.add_child(view.tray)
	box = MechTools.fresh(everything)
	work = WorkMode.new()
	tree().root.add_child(work)
	heard = []
	said = []
	hovers = []
	work.events.connect(func(l: Array) -> void: heard.append_array(l))
	work.message.connect(func(t: String, k: String) -> void: said.append([k, t]))
	work.hover_changed.connect(func(i: Dictionary) -> void: hovers.append(i))
	work.enter(view, box)
	work.set_process(false) # the test is the clock
	await tree().physics_frame
	await tree().physics_frame

func _tear_down() -> void:
	work.free()
	view.free()
	_mode("manual")

func _mode(wrench: String) -> void:
	var s := tree().root.get_node_or_null("Settings")
	if s:
		s.values.gameplay.wrench = wrench
	elif wrench == "assisted":
		s = load("res://tests/mech/fake_settings.gd").new()
		s.name = "Settings"
		s.values = {"gameplay": {"wrench": wrench}}
		tree().root.add_child(s)
	if s and wrench == "manual" and s.get_script().resource_path.contains("fake"):
		s.free()

func _wait(seconds: float) -> void:
	var t := 0.0
	while t < seconds: # frame time, because things in flight run on it. On a busy PC it is shorter than the clock says
		await tree().process_frame
		var dt := minf(work.get_process_delta_time(), 0.05)
		work.tick(dt)
		t += dt

func _bolt(fid: String, tool := "", socket := 0.0) -> void:
	work.aim("fastener", fid)
	if tool != "":
		work.choose_tool(tool)
	if socket > 0.0:
		work.choose_socket(socket)

## Undoes a part in the logic only, for tests about something else.
func _quick_off(part: String) -> void:
	for p in view.asm.path_to(part):
		for f in view.asm.bolts_in(p):
			MechDataCheck.undo(view.asm, box, f)
		view.asm.remove(p)
	view.refresh()

func test_everything_is_found() -> void:
	await _set_up()
	eq(view.part_nodes.size(), view.asm.parts.size(), "parts")
	eq(view.bolt_nodes.size(), view.asm.fasteners.size() - 5, "bolts: the plugs and the filter turn themselves")
	eq(view.part_nodes.spark_plug_1.get_parent(), view.part_nodes.cylinder_head, "plugs hang on the head")
	_tear_down()

func test_a_bolt_turns_the_right_way_and_rises() -> void:
	await _set_up()
	_quick_off("air_box")
	var n: Node3D = view.bolt_nodes.valve_cover_1
	var y := n.position.y
	var x := n.basis.x
	view.turn("valve_cover_1", "ratchet", -20.0)
	eq(n.position.y > y - 1e-6, true, "cracked, hardly moved")
	view.turn("valve_cover_1", "ratchet", -30.0)
	ok(x.cross(n.basis.x).y > 0.0, "undoing goes counterclockwise, seen from its head")
	view.turn("valve_cover_1", "ratchet", -360.0 * 11)
	ok(absf(n.position.y - y - 0.011) < 0.001, "half of 22 mm: %.4f" % (n.position.y - y))
	_tear_down()

func test_real_strokes_with_the_mouse() -> void:
	await _set_up()
	_quick_off("air_box")
	_bolt("valve_cover_1", "ratchet", 10)
	work.press()
	eq(work.doing, WorkMode.Doing.TURNING, "tool on")
	var strokes := 0
	var reach := 0.0
	while view.asm.fs("valve_cover_1").turn > 0.0 and strokes < 60:
		strokes += 1
		for i in 12: # the hand follows the end of the handle round the bolt
			_along(14.0)
			work.tick(1.0 / 60.0)
			reach += 14.0
		for i in 12:
			_along(-14.0)
			work.tick(1.0 / 60.0)
		if work._bolt != "valve_cover_1":
			break
	eq(view.asm.fs("valve_cover_1").turn, 0.0, "out")
	ok(strokes >= 3 and strokes <= 16, "in %d strokes" % strokes)
	ok(work._bolt != "valve_cover_1" and work._bolt.begins_with("valve_cover_"), "and on to the next: %s" % work._bolt)
	var second: String = work._bolt
	var more := 0
	while view.asm.fs(second).turn > 0.0 and more < 60 and work._bolt == second:
		more += 1
		for i in 12:
			_along(14.0)
			work.tick(1.0 / 60.0)
		for i in 12:
			_along(-14.0)
			work.tick(1.0 / 60.0)
	ok(more < strokes, "the second goes faster: %d, then %d" % [strokes, more])
	print("       strokes: %d for the first bolt, %d for the second" % [strokes, more])
	work.release()
	_tear_down()

## Moves the mouse along the way the handle wants to go (or back).
func _along(px: float) -> void:
	var seat := work._seat()
	var a := work.tool_view.handle_end()
	var c := work.camera.unproject_position(a)
	var way := 1.0 if work.loosen else -1.0
	var b := work.camera.unproject_position(seat.origin + Basis(seat.basis.y, 0.05 * way) * (a - seat.origin))
	work.drag((b - c).normalized() * px, Vector2.ZERO)

func test_backwards_does_nothing_but_click() -> void:
	await _set_up()
	_quick_off("air_box")
	_bolt("valve_cover_1", "ratchet", 10)
	work.press()
	work.tick(0.02)
	for i in 30:
		_along(-20.0)
		work.tick(0.02)
	eq(view.asm.fs("valve_cover_1").turn, 1.0, "still in")
	ok(view.asm.fs("valve_cover_1").tight > 0.8, "still tight")
	work.release()
	_tear_down()

func test_assisted_empties_a_part_while_you_hold() -> void:
	await _set_up()
	_mode("assisted")
	_quick_off("air_box")
	box.owned.erase("impact_wrench")
	work.choose_tool("pliers")
	work.aim("fastener", "valve_cover_1")
	eq(work.tool, "ratchet", "takes the right tool")
	eq(work.socket, 10.0, "and socket")
	work.press()
	var t := 0.0
	while not view.asm.bolts_in("valve_cover").is_empty() and t < 20.0:
		work.tick(1.0 / 60.0)
		t += 1.0 / 60.0
	ok(view.asm.bolts_in("valve_cover").is_empty(), "all six out")
	ok(t < 7.0, "in %.1f s" % t)
	var slow := t
	work.release()
	ok(said.any(func(m: Array) -> bool: return m[1] == "The valve cover is loose. Pull it out."), "says so")
	box.own("impact_wrench")
	_quick_off("cylinder_head")
	view.fit("cylinder_head", true)
	await _wait(0.7)
	work.aim("fastener", "head_4")
	work.reverse() if work.loosen else null
	work.aim("fastener", "head_4", false)
	work.press()
	t = 0.0
	while not view.asm.next_to_tighten("cylinder_head").is_empty() and t < 30.0:
		work.tick(1.0 / 60.0)
		t += 1.0 / 60.0
	eq(work.tool, "torque_wrench", "torque wrench for the way back")
	eq(view.asm.order_quality("cylinder_head"), 1.0, "in order, in two stages")
	ok(view.asm.quality("cylinder_head") > 0.99, "to the click")
	print("       assisted: six cover bolts out in %.1f s, eight head bolts down in %.1f s" % [slow, t])
	work.release()
	_tear_down()

func test_the_impact_wrench_is_a_burst() -> void:
	await _set_up()
	_quick_off("air_box")
	_bolt("valve_cover_1", "impact_wrench", 10)
	work.press()
	var t := 0.0
	while not view.asm.bolts_in("valve_cover").is_empty() and t < 20.0:
		work.tick(1.0 / 60.0)
		t += 1.0 / 60.0
	ok(t < 3.5, "six bolts in %.1f s, in manual mode too" % t)
	work.release()
	_tear_down()

func test_assisted_will_not_snap_a_rusted_nut() -> void:
	await _set_up()
	_mode("assisted")
	box.owned.erase("impact_wrench")
	view.asm.fs("exhaust_nut_1").merge({"rust": 0.75, "tight": 1.0, "state": "seized"}, true)
	work.aim("fastener", "exhaust_nut_1")
	eq(work.tool, "penetrating_oil", "reaches for the oil")
	work.press()
	await _wait(0.6)
	work.release()
	ok(view.asm.fs("exhaust_nut_1").has("oil"), "oiled")
	eq(box.uses.penetrating_oil, 39.0, "one dose used")
	await _wait(0.1)
	view.asm.advance(10.0)
	work.aim("fastener", "exhaust_nut_1")
	ok(work.tool in ["ratchet", "breaker_bar"], "now a wrench: %s" % work.tool)
	work.press()
	await _wait(2.0)
	work.release()
	eq(view.asm.fs("exhaust_nut_1").turn, 0.0, "out in one piece")
	_tear_down()

func test_pull_hold_and_put_back() -> void:
	await _set_up({"signs": ["airFilter"]})
	var home: Vector3 = view.part_nodes.air_box.position
	work.aim("part", "air_box")
	work.press()
	eq(work.doing, WorkMode.Doing.NOTHING, "it is still clipped on")
	ok(said[-1][1].contains("still in"), "and says so: %s" % said[-1][1])
	for f in view.asm.bolts_in("air_box"):
		view.turn(f, "hand", -9999.0)
	work.aim("part", "air_box")
	work.press()
	await _wait(0.2)
	ok(view.part_nodes.air_box.position.y > home.y, "sliding")
	work.release()
	ok(absf(view.part_nodes.air_box.position.y - home.y) < 1e-5, "let go too soon and it drops back")
	work.press()
	await _wait(1.0)
	work.release()
	eq(view.held, "air_box", "in your hand")
	eq(view.part_nodes.air_box.get_parent(), work.hand, "really")
	ok(heard.any(func(e: Dictionary) -> bool: return e.type == "proved" and e.faults == ["airFilter"]), "and you see it is blocked")
	work.inspect(true)
	ok(work._seen_marks.size() == 1, "one mark to find")
	var found := []
	work.damage_found.connect(func(m: Dictionary) -> void: found.append(m))
	for i in 160:
		work.press()
		work.drag(Vector2(18, 6 if i % 40 < 20 else -6), Vector2.ZERO)
		await _wait(0.04)
	eq(found.size(), 1, "turning it over finds it")
	work.release()
	work.inspect(false)
	work.put_down()
	await _wait(0.7)
	eq(view.held, "", "down")
	ok(view.part_nodes.air_box.global_position.x > 0.4, "on the bench")
	work.aim("part", "air_box")
	work.press()
	work.release()
	await _wait(0.5)
	work.new_part("air_box", "new")
	work.press()
	work.release()
	await _wait(1.0)
	ok(view.asm.is_on("air_box"), "back on")
	ok(view.part_nodes.air_box.position.distance_to(home) < 1e-4, "where it was")
	for f in ["air_box_clip_1", "air_box_clip_2", "air_box_nut"]:
		view.turn(f, "hand", 9999.0, {"stop": 1.0})
	ok(heard.any(func(e: Dictionary) -> bool: return e.type == "cured" and e.faults == ["airFilter"]), "cured")
	_tear_down()

func test_a_warning_first_then_your_way() -> void:
	await _set_up()
	_quick_off("valve_cover_gasket")
	view.to_hand("valve_cover")
	await _wait(0.5)
	work.press()
	ok(not view.asm.is_on("valve_cover"), "the gasket goes in first")
	work.release()
	work.press()
	work.release()
	ok(view.asm.is_on("valve_cover"), "unless you insist")
	_tear_down()

func test_the_head_takes_its_plugs_along() -> void:
	await _set_up()
	_quick_off("cylinder_head")
	await _wait(0.1)
	var head: Node3D = view.part_nodes.cylinder_head
	ok(head.global_position.x > 0.4, "on the bench")
	ok(view.part_nodes.spark_plug_2.global_position.distance_to(head.global_position) < 0.3, "plugs too")
	view.turn("spark_plug_2_thread", "ratchet", -99999.0, {"socket": 16})
	view.turn("spark_plug_2_thread", "ratchet", -99999.0, {"socket": 16})
	ok(view.take_off("spark_plug_2").ok, "out on the bench")
	view.put_down()
	await _wait(0.6)
	view.to_hand("cylinder_head")
	await _wait(0.5)
	eq(view.part_nodes.spark_plug_1.get_parent(), head, "the others stay in")
	ok(view.part_nodes.spark_plug_2.get_parent() != head, "that one does not")
	_tear_down()

func test_pointing() -> void:
	await _set_up()
	_quick_off("air_box")
	work.orbit(0.4, 1.0, 0.9)
	await _wait(1.2)
	await tree().physics_frame
	var p := work.camera.unproject_position(view.seat_of("valve_cover_4").origin)
	work.cursor = p + Vector2(8, -6)
	work.tick(0.01)
	eq(work.target.id, "valve_cover_4", "close is close enough")
	ok(not view._sees(work.camera, view.seat_of("valve_cover_3").origin), "the one behind the hump is out of sight")
	eq(hovers[-1].name, "Valve cover bolt", "name")
	eq(hovers[-1].size, "10 mm", "size")
	eq(hovers[-1].verb, "Undo", "verb")
	work.cursor = work.camera.unproject_position(view.part_center("valve_cover"))
	work.tick(0.01)
	eq(work.target, {"kind": "part", "id": "valve_cover"}, "the part itself")
	eq(hovers[-1].why, "6 bolts still in.", "what stops it")
	var hidden := work.camera.unproject_position(view.seat_of("oil_filter_thread").origin)
	work.cursor = hidden
	work.tick(0.01)
	ok(work.target.id != "oil_filter_thread" or not work.camera.is_position_in_frustum(view.part_center("oil_filter")), "not through the block")
	_tear_down()

func test_snapped_stud_shows_and_drills_out() -> void:
	await _set_up()
	view.asm.fs("exhaust_nut_1").merge({"rust": 0.8, "tight": 1.0, "state": "seized"}, true)
	_bolt("exhaust_nut_1", "breaker_bar", 13)
	work.press()
	for i in 80:
		work._work(0.05)
	eq(view.asm.fs("exhaust_nut_1").state, "snapped", "that was one too many")
	eq(said[-1][0], "bad", "told")
	work.release()
	_quick_off("exhaust_manifold")
	ok(view._stubs.exhaust_nut_1.visible, "the stud looks at you")
	_bolt("exhaust_nut_1", "extractor_set")
	ok(work.loosen, "out, not in")
	work.press()
	for i in 200:
		work._work(0.05)
		work.tick(0.01)
	eq(view.asm.fs("exhaust_nut_1").state, "missing", "drilled out")
	ok(not view._stubs.exhaust_nut_1.visible, "gone")
	work.release()
	_tear_down()

func test_leaving_and_loading_in_the_middle() -> void:
	await _set_up()
	_quick_off("valve_cover")
	view.fit("valve_cover", true)
	await _wait(1.2)
	view.turn("valve_cover_1", "ratchet", 2000.0)
	var saved := view.asm.to_dict()
	var at: Vector3 = view.bolt_nodes.valve_cover_1.position
	work.leave()
	ok(not work.active, "left")
	var again := AssemblyView.new()
	tree().root.add_child(again)
	again.bind(FixtureEngine.build(), Assembly.restore(view.asm.data, saved))
	ok(again.bolt_nodes.valve_cover_1.position.distance_to(at) < 1e-5, "the bolt is where it was")
	ok(not again.part_nodes.air_box.visible, "no bench, so the air box is in the crate")
	again.free()
	_tear_down()

## The cursor goes to and fro over a thing while the button is down, `seconds` long.
func _rub(at: Vector3, seconds: float, wide := 70.0) -> void:
	var mid := work.camera.unproject_position(at)
	var t := 0.0
	while t < seconds and work.doing == WorkMode.Doing.CLEANING and not work._halt:
		t += 1.0 / 60.0
		var to := mid + Vector2(sin(t * 9.0) * wide, cos(t * 2.3) * wide * 0.4)
		work.drag(to - work.cursor, to)
		work.tick(1.0 / 60.0)

func test_a_brush_takes_the_dirt_off() -> void:
	await _set_up({"dirt": 0.8})
	var told := []
	work.cleaning.connect(func(i: Dictionary) -> void: told.append(i))
	work.orbit(0.6, 0.9, 0.7)
	for i in 60:
		work.tick(0.05)
	work.choose_tool("parts_brush")
	var bolts := view.asm.bolts_in("air_box").size()
	var was: float = view.asm.ps("air_box").dirt
	ok(was > 0.4, "a dirty engine: %.2f" % was)
	work.cursor = work.camera.unproject_position(view.part_center("air_box"))
	work.aim("part", "air_box")
	work.press()
	eq(work.doing, WorkMode.Doing.CLEANING, "the brush goes to work, whatever bolt it touches")
	_rub(view.part_center("air_box"), 0.5)
	var now: float = view.asm.ps("air_box").dirt
	ok(now < was and now > 0.0, "some of it is off: %.2f" % now)
	work.release()
	for i in 60: # holding still cleans nothing
		work.tick(1.0 / 60.0)
	eq(view.asm.ps("air_box").dirt, now, "no rubbing, no cleaning")
	work.press()
	_rub(view.part_center("air_box"), 30.0)
	eq(view.asm.ps("air_box").dirt, 0.0, "clean in the end")
	ok(told[-1].done, "and the interface knows")
	ok(view.asm.ps("cylinder_head").dirt > 0.4, "the rest is as dirty as before")
	ok(view.asm.is_on("air_box") and view.asm.bolts_in("air_box").size() == bolts, "nothing came loose")
	work.release()
	_tear_down()

func test_scraping_an_old_gasket_off() -> void:
	await _set_up()
	for p: String in view.asm.path_to("valve_cover_gasket"):
		for f: String in view.asm.bolts_in(p):
			MechDataCheck.undo(view.asm, box, f)
		view.asm.remove(p)
	view.refresh()
	await tree().physics_frame
	await tree().physics_frame
	var a := view.asm
	ok(a.ps("valve_cover_gasket").face > 0.5, "most of it is still on the head: %.2f" % a.ps("valve_cover_gasket").face)
	ok(not a.can_fit("valve_cover_gasket").ok and a.can_fit("valve_cover_gasket").soft, "a new one on top of it: only against advice")
	work.choose_tool("ratchet")
	work.orbit(0.6, 0.9, 0.7)
	for i in 60:
		work.tick(0.05)
	var at := view.face_bounds("valve_cover_gasket").get_center()
	work.cursor = work.camera.unproject_position(at)
	work.aim("face", "valve_cover_gasket")
	work.press()
	eq(work.tool, "gasket_scraper", "the scraper comes by itself")
	_rub(at, 40.0, 120.0)
	eq(a.ps("valve_cover_gasket").face, 0.0, "bare metal")
	work.release()
	work.tick(0.05)
	eq(work.tool, "ratchet", "and the ratchet is back in your hand")
	a.swap("valve_cover_gasket", "oem")
	ok(a.can_fit("valve_cover_gasket").ok, "now a new one goes on: %s" % a.can_fit("valve_cover_gasket").why)
	_tear_down()

## The real sockets: one for every size there is a bolt for, down over the head, its hexagon on the hexagon, and no gap up to the handle.
func test_the_socket_sits_on_the_bolt_and_the_handle_on_the_socket() -> void:
	var sizes := {}
	for path: String in ["res://mech/data/engines/i4.json", "res://vehicles/data/pico.json"]:
		for p: Dictionary in JSON.parse_string(FileAccess.get_file_as_string(path)).parts:
			for f: Dictionary in p.get("fasteners", []):
				if f.get("head", "hex") == "hex":
					sizes[float(f.size)] = true
	var t := HandTool.new()
	tree().root.add_child(t)
	for tool: String in ["ratchet", "breaker_bar", "torque_wrench", "impact_wrench"]:
		for size: float in sizes:
			for reach: float in [0.032, 0.002, 0.2]:
				t.hold(tool, size, "hex", reach)
				var s := t._socket.get_child(0) as MeshInstance3D
				if not ok(s != null and s.name == "socket_%d" % int(size), "a real socket for %s mm" % size):
					continue
				var b := s.get_aabb()
				var link := (t._socket.get_child(t._socket.get_child_count() - 1) as MeshInstance3D).get_aabb() # an extension, a collar, or the socket itself
				ok(b.position.y < -0.35 * size / 1000.0, "%s mm: goes down over the head" % size)
				ok(absf(link.end.y - t._mesh_top) < 0.0001 and link.position.y < b.end.y, "%s mm, %s: closed from the socket (%.4f) to the handle (%.4f, %.4f)" % [size, tool, b.end.y, link.end.y, t._mesh_top])
	t.free()
	await _set_up()
	_quick_off("air_box")
	_bolt("valve_cover_1", "ratchet", 10)
	work.press()
	work.tick(0.02)
	for i in 25:
		_along(9.0)
		work.tick(1.0 / 60.0)
		var bolt: Vector3 = view.bolt_nodes.valve_cover_1.global_basis.x
		var up := work._seat().basis.y
		var off := absf(wrapf(rad_to_deg(work.tool_view._socket.global_basis.x.signed_angle_to(bolt - up * bolt.dot(up), up)), -30.0, 30.0))
		if off > 0.6:
			ok(false, "the socket turns with the bolt, but is off by %.1f degrees" % off)
			break
	work.release()
	_tear_down()

## What you carry must not reach into the engine, however big it is. Seen from the eye it stays the same.
func test_what_you_carry_stays_in_front_of_the_metal() -> void:
	await _set_up()
	for p in view.asm.path_to("valve_cover"):
		if p != "valve_cover":
			_quick_off(p)
	for f in view.asm.bolts_in("valve_cover"):
		MechDataCheck.undo(view.asm, box, f)
	ok(view.take_off("valve_cover").ok, "in the hand")
	await _wait(1.5)
	var far := work.hand.position.length() + view.part_radius("valve_cover") * work.hand.scale.x
	ok(far < maxf(work._dist * 0.66, 0.1), "its far side is %.2f m away, the engine %.2f" % [far, work._dist])
	ok(work.hand.position.length() > 0.08, "but not in your face")
	work.inspect(true)
	await _wait(1.5)
	ok(absf(work.hand.scale.x - 1.0) < 0.02, "held up to the light it has its real size again")
	work.inspect(false)
	_tear_down()

## Half a meter of bar and your eye half a meter away: its end passes your ear, and the mouse has to move it all the same.
func test_a_long_bar_turns_from_close_up() -> void:
	await _set_up()
	_quick_off("air_box")
	_bolt("valve_cover_1", "breaker_bar", 10)
	work.press()
	var seat := work._seat()
	var most := 0.0
	var least := INF
	for i in 24: # all round the bolt, from low to high
		for up: float in [0.3, 0.8, 1.3]:
			var d := Vector3(sin(TAU * i / 24.0) * cos(up), sin(up), cos(TAU * i / 24.0) * cos(up))
			work.camera.look_at_from_position(seat.origin + d * 0.42, seat.origin)
			var r := work._round().length()
			most = maxf(most, r)
			least = minf(least, r)
	ok(most < 2000.0, "never more than %.0f pixels a radian" % most)
	ok(least > 100.0, "never less than %.0f" % least)
	work.release()
	_tear_down()

# ---------- what comes next ----------

func _next() -> String:
	return work.what_next().get("part", "")

func test_it_knows_what_comes_next() -> void:
	await _set_up()
	var shelf := ["valve_cover_gasket"]
	work.waiting = func() -> Array: return shelf
	var a := view.asm
	eq(_next(), "air_box", "what is in the way comes first")
	ok("in the way of the valve cover gasket" in work.what_next().say, work.what_next().say)
	_strip("air_box")
	eq(_next(), "valve_cover", "then the next one, and the air box stays off")
	_strip("valve_cover")
	eq(_next(), "valve_cover_gasket", "then what you came for")
	_strip("valve_cover_gasket")
	a.swap("valve_cover_gasket", "new")
	shelf.clear()
	eq(_next(), "valve_cover_gasket", "and back again the other way round")
	view.held = "valve_cover_gasket"
	ok("goes in here" in work.what_next().say or a.can_fit("valve_cover_gasket").why == work.what_next().say, "in your hand: %s" % work.what_next().say)
	view.held = ""
	a.scrape("valve_cover_gasket", 1.0)
	a.fit("valve_cover_gasket")
	a.clean("valve_cover", 1.0)
	eq(_next(), "valve_cover", "the cover goes on")
	a.fit("valve_cover")
	a.ps("valve_cover").job = "up"
	eq(_next(), "valve_cover", "and is not done before it is tight")
	ok("not tight" in work.what_next().say, work.what_next().say)
	MechDataCheck.do_up(a, box, "valve_cover")
	eq(_next(), "air_box", "the air box last")
	a.fit("air_box")
	MechDataCheck.do_up(a, box, "air_box")
	eq(work.what_next(), {}, "and then there is nothing left")
	# without a new part on the shelf: you came to look at it, and once it was out it goes back
	work._goal = "air_box"
	eq(_next(), "air_box", "what you came for")
	_strip("air_box")
	work.tick(0.02)
	a.fit("air_box")
	MechDataCheck.do_up(a, box, "air_box")
	eq(work.what_next(), {}, "it does not have to come out a second time")
	_tear_down()

func test_sentences_fit_the_part() -> void:
	await _set_up()
	var a := view.asm
	eq(a.about("valve_cover", "The {name} {is} loose. Pull {it} out."), "The valve cover is loose. Pull it out.", "one")
	a.parts["valve_cover"] = a.parts["valve_cover"].duplicate()
	a.parts["valve_cover"].name = "Ignition leads"
	eq(a.about("valve_cover", "The {name} {is} loose. Pull {it} out."), "The ignition leads are loose. Pull them out.", "several")
	_tear_down()

func _strip(part: String) -> void:
	var a := view.asm
	for f in a.bolts_in(part):
		a.fs(f).turn = 0.0
		a.fs(f).tight = 0.0
	ok(a.remove(part).ok, "%s is off" % part)

func test_your_fingers_find_what_you_cannot_see() -> void:
	await _set_up()
	_strip("air_box")
	var fid := "valve_cover_1"
	var seat := view.seat_of(fid)
	work.orbit(0.0, -1.2, 0.8) # from below, where the block hides the cover
	work._focus = seat.origin
	work._now = {"focus": work._focus, "yaw": 0.0, "pitch": -1.2, "dist": 0.8}
	work.tick(0.02)
	var at := work.camera.unproject_position(seat.origin)
	ok(view.pick(work.camera, at).id != fid, "nobody sees it from here")
	view.feel_out(work.camera)
	ok(view._felt.is_empty(), "and nothing glows, because you are not at work on it")
	view.feel = "valve_cover"
	view.feel_out(work.camera)
	ok(view._felt.has("bolt:" + fid), "at work on the cover it glows through the block")
	eq(view.pick(work.camera, at).id, fid, "and there your hand finds it")
	view.feel_out(work.camera, false)
	ok(view._felt.is_empty(), "with something in your hands it is gone")
	_tear_down()
