extends "res://tests/mech/base.gd"
## The loading screen stands in the middle at any resolution, and its needle never goes back.

func test_it_is_centered() -> void:
	for z: Vector2 in [Vector2(1280, 720), Vector2(1920, 1080), Vector2(3440, 1440), Vector2(1024, 768)]:
		var box := Control.new()
		tree().root.add_child(box)
		box.size = z
		var w := LoadingBolt.new()
		box.add_child(w)
		w.step("Opening the garage", 0.4)
		for i in 3:
			await tree().process_frame
		eq(w.size, z, "it fills the picture")
		var logo := Rect2(w._logo.position, w._logo.size)
		var line := Rect2(w._word.position, w._word.size)
		var dial := w.dial()
		var half := Vector2(500, 215) * w.unit()
		T.near(logo.get_center().x, z.x * 0.5, "%s: the logo is in the middle" % z, 0.6)
		T.near(line.get_center().x, z.x * 0.5, "%s: the words are in the middle" % z, 0.6)
		eq(w._word.horizontal_alignment, HORIZONTAL_ALIGNMENT_CENTER, "and centered")
		T.near(dial.x, z.x * 0.5, "%s: the instruments are in the middle" % z, 0.6)
		ok(logo.position.y > 0.0 and logo.end.y < dial.y - half.y and line.position.y > dial.y + half.y and line.end.y < z.y and dial.x - half.x > 0.0, "%s: one below the other, and all of it in the picture" % z)
		box.free()

func test_the_needle() -> void:
	var w := LoadingBolt.new()
	tree().root.add_child(w)
	await tree().process_frame
	w.step("a", 0.5)
	w.step("b", 0.3)
	eq(w.goal, 0.5, "it is never less than it was")
	var last := 0.0
	var top := 0.0
	for i in 90:
		w._process(0.0167)
		ok(w._at >= last, "never backwards")
		last = w._at
		top = maxf(top, w.needle())
	ok(top > 0.95, "the needle has been all the way up once (%.2f)" % top)
	T.near(w.needle(), w._at, "and then it is the loading")
	var t := Time.get_ticks_msec()
	await w.done()
	ok(Time.get_ticks_msec() - t < 900, "it does not keep anybody waiting (%d ms)" % (Time.get_ticks_msec() - t))
	var home := LoadingBolt.home(w.size, w._logo.ratio())
	ok(w._logo.position.distance_to(home.position) < 1.0 and w._shown <= 0.0, "the logo is where the opening has it")
	w.queue_free()
	await tree().process_frame
