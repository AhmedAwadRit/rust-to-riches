extends "res://tests/play/street.gd"
## A punch: whoever passes by goes down and walks on afterwards, a wall is in the way, and people you do business with stay on their feet.

func _punch() -> Array:
	var out: Array = []
	var p := main.player.get_node("punch") as Punch
	var f := func(on: String) -> void: out.append(on)
	p.landed.connect(f)
	if p.may():
		p.swing()
	await wait(0.3)
	p.landed.disconnect(f)
	return out

func _ready_to_box() -> void:
	await open()
	main.player.add_child(Punch.of(main))

func test_down_and_up_again() -> void:
	await _ready_to_box()
	var w := crowd.walkers[0]
	for turn in 2:
		await face(w.body.global_position + Vector3(0.2, 0, 0), 0.75)
		var from := w.body.global_position
		T.check(await _punch() == ["passer"] and w.tumble != null, "down they go")
		var low := INF
		var t := Time.get_ticks_msec()
		var again := false
		while w.tumble and Time.get_ticks_msec() - t < 12000:
			await tree().process_frame
			if w.tumble and w.tumble.rising < 0.0:
				low = minf(low, w.tumble.middle().y)
				if not again and w.tumble.down > 1.2:
					again = true
					var one := w.tumble
					T.check(not crowd.knock(w, Vector3.RIGHT * 3.0) and w.tumble == one and w.hits == turn + 1, "whoever is down is left alone")
		T.check(w.tumble == null, "up within 12 s, after %.1f s" % ((Time.get_ticks_msec() - t) / 1000.0))
		T.check(low < 0.45, "they really lay down: %.2f m" % low)
		T.check(Time.get_ticks_msec() - t > 2000, "for a while")
		var at := w.body.global_position
		T.check(absf(at.y) < 0.05 and absf(at.z) < 1.05 and at.distance_to(from) < 3.0, "on the ground, near their way: %s" % at)
		T.check(main.life.chatter.said in ChatterLines.LINES.up, "they say something about it: %s" % main.life.chatter.said)
		T.check(not crowd.knock(w, Vector3.RIGHT * 3.0), "not again at once")
		var head := w.body.head_point().y
		await wait(1.0)
		T.check(w.body.head_point().y > 1.4, "they stand: head at %.2f, was %.2f" % [w.body.head_point().y, head])
		await wait(4.5)
		T.check(w.body.global_position.distance_to(at) > 0.5 and absf(w.body.global_position.z) < 0.6, "and walk on, back on their way: %s" % w.body.global_position)
	await close()

func test_a_wall_and_the_air() -> void:
	await _ready_to_box()
	var w := crowd.walkers[0]
	await face(w.body.global_position + Vector3(0.2, 0, 0), 0.8)
	var wall := box(Vector3(6, 3, 0.1), Vector3(w.body.global_position.x, 1.5, 0.42))
	for i in 3:
		await tree().physics_frame
	T.check(await _punch() == ["wall"] and w.tumble == null, "nobody is hit through a wall")
	wall.free()
	await face(Vector3(0, 0, 12), 1.0)
	await wait(0.4)
	T.check(await _punch() == ["air"], "the air does not mind")
	main.player.enabled = false
	T.check(await _punch() == [], "no punching while a screen has your hands")
	await close()

func test_out_of_the_world() -> void:
	await _ready_to_box()
	var w := crowd.walkers[0]
	T.check(crowd.knock(w, Vector3(0, 0, 3.5)), "somebody goes down")
	await wait(0.3)
	for i in w.tumble._p.size():
		w.tumble._p[i] += Vector3(0, -8, 0)
		w.tumble._was[i] += Vector3(0, -8, 0)
	for i in 10:
		if w.tumble == null:
			break
		await wait(0.5)
	T.check(w.tumble == null and absf(w.body.global_position.y) < 0.05 and w.body.global_position.is_finite(), "and is put back on the way: %s" % w.body.global_position)
	crowd.knock(w, Vector3.ZERO)
	w.safe = 0.0
	crowd.knock(w, Vector3(0, 0, 3.5))
	await wait(0.4)
	crowd.send(w, PackedVector3Array([Vector3(-10, 0, 5), Vector3(10, 0, 5)]), 0.5)
	await wait(0.3)
	T.check(w.tumble == null and w.body.head_point().y > 1.4 and absf(w.body.global_position.z - 5.0) < 0.6, "sent somewhere else they just walk there")
	await close()

func test_business_stays_on_its_feet() -> void:
	await _ready_to_box()
	var who := StandIn.somebody("Rico Valdane", {"top": "#223344", "hair": "short"})
	main.add_child(who)
	who.global_position = Vector3(5, 0, 8)
	await face(Vector3(5, 0, 8), 0.8)
	T.check(await _punch() == ["business"], "they are met")
	var pose: String = who.body.pose_now
	T.check(main.told.any(func(c: Array) -> bool: return c[0] == "say" and c[1][0] == "Rico Valdane"), "and say something")
	await wait(2.8)
	T.check(who.global_position.distance_to(Vector3(5, 0, 8)) < 0.05 and who.body.pose_now == pose and who.body.head_point().y > 1.4, "but stand where they stood")
	# Somebody who is talking to you ducks as well.
	var w := crowd.walkers[0]
	await face(w.body.global_position + Vector3(0.1, 0, 0), 0.75)
	main.life.chatter.talk(w)
	T.check(await _punch() == ["business"] and w.tumble == null, "not in the middle of a talk")
	await close()
