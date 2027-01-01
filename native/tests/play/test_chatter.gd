extends "res://tests/play/street.gd"
## Talking to somebody in the street: they stop, look at you, say something new each time, and walk on.

func test_the_lines() -> void:
	var n := 0
	var all := {}
	for k: String in ChatterLines.LINES:
		for l: String in ChatterLines.LINES[k]:
			n += 1
			all[l] = true
			T.check(l.length() < 90, "%s: short enough: %s" % [k, l])
			T.check(k != "rico" or not RegEx.create_from_string("\\b([Hh]e|[Ss]he|[Hh]is|[Hh]er|[Hh]im)\\b").search(l), "Rico is Rico: %s" % l)
	T.check(n >= 90 and all.size() == n, "%d lines, all different" % n)
	var c := {"car": "Pico", "color": "orange", "rust": 0.1, "dirt": 0.7, "yours": true, "rico": true, "rain": 0.0, "hour": 19.0, "rep": 70.0, "cash": 50.0, "rank": "Proper trader", "sore": false}
	var lines := ChatterLines.new(5)
	var last: Array[String] = []
	for i in 300:
		var l := lines.pick(ChatterLines.fitting(c), c)
		T.check(not "{" in l and not "a orange" in l.to_lower(), "all words are in: %s" % l)
		T.check(not l in last, "not said just now: %s" % l)
		last.append(l)
		if last.size() > 12:
			last.pop_front()
	T.check(not "car" in ChatterLines.fitting({}) and not "rico" in ChatterLines.fitting({}), "without a car nobody talks about it, and before Rico comes nobody knows Rico")
	T.check(not "rust" in ChatterLines.fitting({"car": "Pico", "rust": 0.0}), "no rust, no rust jokes")
	for x: Array in [["#c8443a", "red"], ["#e9e4d6", "white"], ["#2f4a63", "blue"], ["#20262c", "black"]]:
		T.check(x[1] in ChatterLines.color_word(Color(x[0])), "%s is %s" % x)

func test_a_word_with_somebody() -> void:
	await open()
	var w := crowd.walkers[0]
	var chat := main.life.chatter
	await face(w.body.global_position + Vector3(0.25, 0, 0))
	await wait(0.2)
	T.check(w.close and main.player.looking_at == w.body, "you can reach them: %s" % main.player.looking_at)
	T.check(Interact.prompt_for(w.body, main.player).verb == "Talk to", "the prompt says so")
	main.player._use()
	T.check(chat.with == w and chat.said != "" and chat._bubble.visible, "they say something: %s" % chat.said)
	var first := chat.said
	var at := w.body.global_position
	await wait(1.0)
	T.check(w.body.global_position.distance_to(at) < 0.05, "they stand still meanwhile: %s, %s" % [w.body.global_position - at, chat.with == w])
	var d := main.player.global_position - w.body.global_position
	T.check(absf(angle_difference(w.body.global_rotation.y, atan2(-d.x, -d.z))) < 0.3 and w.body.gaze != null, "and turn to you")
	main.player.face(w.body.global_position + Vector3.UP * 1.3)
	await wait(0.1)
	main.player._use()
	T.check(chat.said != first, "asked again, something else: %s" % chat.said)
	await wait(chat._left + 1.6)
	T.check(chat.with == null and not chat._bubble.visible and w.body.global_position.distance_to(at) > 0.4, "then they walk on, %.2f m" % w.body.global_position.distance_to(at))
	T.check(not chat.is_processing(), "and nobody waits for anything")
	await close()
