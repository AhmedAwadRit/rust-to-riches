extends "res://tests/mech/base.gd"
## What must be in the picture all the time: the money, the keys and what to do next. And walking with the toolbox open.

const Data := preload("res://ui/preview_data.gd")

func _hud() -> Hud:
	var h: Hud = (load("res://ui/hud.tscn") as PackedScene).instantiate()
	tree().root.add_child(h)
	h.money(1500)
	h.day({"day": 3, "clock": "2:30 pm", "hours_left": 3.5})
	return h

func _frames(n := 3) -> void:
	for i in n:
		await tree().process_frame

func _press(action: String) -> void:
	for down in [true, false]:
		var e := InputEventAction.new()
		e.action = action
		e.pressed = down
		Input.parse_input_event(e)
		Input.flush_buffered_events()
		await tree().process_frame

func test_a_new_career_starts_with_a_clean_screen() -> void:
	var h := _hud()
	h.toast("Nothing wrong there.", "good")
	h.paid({"n": 1, "amount": -85.0, "why": "Dent puller", "car": ""})
	eq(h._toasts.get_child_count() + h._lines.size(), 2, "one message and one payment")
	h.fresh()
	await _frames()
	eq(h._toasts.get_child_count() + h._lines.size() + h._feed.get_child_count(), 0, "all of it is gone")
	h.queue_free()

func test_money_stays_with_a_screen_open() -> void:
	var h := _hud()
	var stack := ScreenStack.new()
	stack.covered.connect(h.covered)
	tree().root.add_child(stack)
	await _frames()
	ok(h._purse.is_visible_in_tree() and h._day.is_visible_in_tree(), "money and day are there while you walk")
	for id: String in ["pause", "clipboard", "computer", "parts_catalog", "finances", "slip", "upgrades"]:
		stack.show_screen(id, Data.of(id, Data.STATES[id][0]))
		await _frames(30)
		ok(h._purse.is_visible_in_tree() and h.top.visible, "%s: the money is there" % id)
		ok(h.top.layer > stack.layer, "and on top")
		var mine := h._purse.get_global_rect()
		for l: Control in stack.top().find_children("*", "Label", true, false):
			ok(not l.is_visible_in_tree() or l.text == "" or not l.get_global_rect().intersects(mine), "%s: \"%s\" lies under the money" % [id, l.text])
		stack.close_top()
	await _frames(20)
	ok(not h._covered and h._day.is_visible_in_tree(), "and the day comes back")
	h.quiet(true)
	ok(not h._purse.is_visible_in_tree(), "photos have no money in them")
	h.quiet(false)
	h.money(1475)
	await tree().create_timer(0.6).timeout
	eq(h._money.text, "$1,475", "it counts down to the new sum")
	h.day({"day": 1, "free": true})
	ok(h._purse.is_visible_in_tree() and not h._day.visible, "the free workshop has money and no day")
	stack.queue_free()
	h.queue_free()
	await _frames()

func test_the_feed() -> void:
	var h := _hud()
	h.paid({"n": 1, "amount": -0.3, "why": "Primer", "car": "Pico"})
	eq(h._lines.size(), 0, "cents wait")
	h.paid({"n": 1, "amount": -2.6, "why": "Primer", "car": "Pico"})
	h.paid({"n": 1, "amount": -3.4, "why": "Primer", "car": "Pico"})
	eq(h._lines.size(), 1, "the same line grows")
	eq([h._lines[0].sum.text, h._lines[0].why.text], ["-$3", "Primer for the Pico"], "and says how much and what for")
	for i in range(2, 6):
		h.paid({"n": i, "amount": 100.0 * i, "why": "Sold the Pico", "car": "Pico"})
	eq(h._lines.size(), 3, "three lines at most")
	eq([h._lines[-1].sum.text, h._lines[-1].why.text], ["+$500", "Sold the Pico"], "money in has a plus, and the car is named once")
	h._feed_goes(Hud.FEED + 1.0)
	eq(h._lines.size(), 0, "and they go")
	h.queue_free()
	await _frames()

func test_the_keys_stay_and_f1_puts_them_away() -> void:
	var was: Variant = Settings.get_value("gameplay", "legend")
	Settings.set_value("gameplay", "legend", true)
	var h := _hud()
	var list := [["interact", "Use it"], ["tool_wheel", "Toolbox"]]
	h.keys(list, 0.05)
	h.objective({"title": "Your first flip", "step": 1, "of": 13, "text": "Press {key:tool_wheel}."})
	await tree().create_timer(0.4).timeout
	ok(h._keys.is_visible_in_tree(), "the list of keys does not fade")
	var first := h._keys.get_child(0)
	h.keys(list.duplicate(true), 10.0)
	ok(h._keys.get_child(0) == first, "the same list again builds nothing")
	await _press("legend")
	ok(not h._keys.is_visible_in_tree() and Settings.get_value("gameplay", "legend") == false, "F1 puts it away and that is remembered")
	ok(h._goal.is_visible_in_tree(), "what to do next stays")
	ok(h._toasts.get_children().any(func(t: Node) -> bool: return "brings the keys back" in str(t.get_meta("text", ""))), "and it says how to get it back")
	h.keys([["horn", "Horn"]])
	ok(not h._keys.is_visible_in_tree(), "another list stays away too")
	await _press("legend")
	ok(h._keys.is_visible_in_tree(), "F1 brings it back")
	# a controller
	var b := InputEventJoypadButton.new()
	b.button_index = JOY_BUTTON_RIGHT_STICK
	for seat: bool in [true, false]:
		h.keys([["window", "Window"]] if seat else [["next_job", "Hint"]])
		for short: bool in [true, false]:
			b.pressed = true
			h._input(b)
			h._process(0.2 if short else Hud.HOLD + 0.1)
			b.pressed = false
			h._input(b)
			h._process(1.0)
			ok(h._keys.is_visible_in_tree() == (seat or short), "%s, %s" % ["in the seat the button is for the window" if seat else "on foot", "a tap leaves the list" if short else "held it puts the list away"])
	Settings.set_value("gameplay", "legend", true)
	h.keys([])
	ok(not h._keys.visible, "nothing to say, nothing there")
	Settings.set_value("gameplay", "legend", was)
	Settings.save()
	h.queue_free()
	await _frames()

func test_the_objective() -> void:
	var h := _hud()
	var d := {"title": "Your first flip", "step": 3, "of": 13, "text": "Pick the ratchet.", "part": 0.2}
	h.objective(d)
	h.toast("Something else", "")
	await _frames()
	ok(not h._goal.get_global_rect().intersects(h._toasts.get_global_rect()), "news stay below it")
	var row := h._goal.get_child(0)
	d.part = 0.6
	h.objective(d)
	ok(h._goal.get_child(0) == row and is_equal_approx(h._goal_bar.part, 0.6), "only the bar moves when only the progress does")
	h.covered(true)
	await _frames()
	ok(h._goal.is_visible_in_tree() and h._goal.get_global_rect().end.y <= Screen.HEAD + 2.0, "over a screen it fits in the strip at the top")
	ok(h._goal.get_global_rect().end.x < h._purse.get_global_rect().position.x, "beside the money")
	h.objective({})
	ok(not h._goal.visible, "and it goes")
	h.queue_free()
	await _frames()

func test_walking_with_the_toolbox_open() -> void:
	var world := Node3D.new()
	tree().root.add_child(world)
	var floor_ := StaticBody3D.new()
	var s := CollisionShape3D.new()
	s.shape = BoxShape3D.new()
	(s.shape as BoxShape3D).size = Vector3(20, 1, 20)
	floor_.add_child(s)
	floor_.position.y = -0.5
	world.add_child(floor_)
	var p: Player = (load("res://player/player.tscn") as PackedScene).instantiate()
	world.add_child(p)
	p.place(Transform3D(Basis(), Vector3(0, 0.02, 0)))
	var stack := ScreenStack.new()
	tree().root.add_child(stack)
	var h := _hud()
	stack.covered.connect(h.covered)
	h.keys([["interact", "Use it"]])
	var said: Array = []
	stack.action.connect(func(_s: String, id: String, d: Dictionary) -> void: said.append([id, d.get("id", "")]))
	stack.show_screen("toolbox", {"tools": [{"id": "hand", "name": "Hands"}, {"id": "lift", "name": "Lift", "locked": true}, {"id": "ratchet", "name": "Ratchet", "mark": true, "why": "For the 13 mm bolts"}], "current": "hand", "more": {"text": "More", "action": "catalog"}})
	p.menu_open = true
	await _frames()
	var box := stack.top()
	eq(box._wheel.tools.map(func(t: Dictionary) -> String: return t.id), ["hand", "ratchet"], "what is not yours is not on the wheel")
	eq(box._hot, 1, "it opens at the tool you need")
	ok(not h._covered and h._purse.is_visible_in_tree() and not h._near.visible and not h._keys.visible, "money stays, aiming and the walking keys make room")
	var view := p.rotation.y
	Input.action_press("move_forward")
	for i in 30:
		await tree().physics_frame
	ok(p.global_position.z < -0.3, "W still walks (%.2f)" % p.global_position.z)
	Input.action_release("move_forward")
	eq(p.rotation.y, view, "and the view stays where it was")
	eq(p._last, {}, "nothing is offered to use")
	# a click takes the tool when the button comes up, so the game behind never finds it pressed
	var click := InputEventMouseButton.new()
	click.button_index = MOUSE_BUTTON_LEFT
	click.pressed = true
	box._input(click)
	eq(said, [], "pressing alone takes nothing yet")
	click = click.duplicate()
	click.pressed = false
	box._input(click)
	eq(said, [["pick", "ratchet"]], "letting go does")
	said.clear()
	var key := InputEventKey.new()
	key.physical_keycode = KEY_1
	key.pressed = true
	box._input(key)
	eq(said, [["pick", "hand"]], "1 takes the first one")
	said.clear()
	await _press("inspect")
	eq(said, [["catalog", ""]], "and there is a way to the catalog")
	said.clear()
	await _press("tool_wheel")
	eq(said[0][0], "back", "TAB again puts it away")
	stack.close_top()
	await _frames()
	ok(h._near.visible and h._keys.visible, "and the rest comes back at once")
	for n: Node in [world, stack, h]:
		n.queue_free()
	await _frames()

func test_the_numbers_on_a_slip() -> void:
	var s: Screen = (load("res://ui/screens/slip.tscn") as PackedScene).instantiate()
	tree().root.add_child(s)
	s.open({"title": "Buy it?", "rows": [["The car", 650], ["Towing", 45], ["Friend", -20]], "before": 1500})
	eq([s.total(), s.after()], [675.0, 825.0], "it adds up by itself")
	var words: Array = s.find_children("*", "Label", true, false).map(func(l: Label) -> String: return l.text)
	for w: String in ["$1,500", "-$650", "-$45", "+$20", "-$675", "$825"]:
		ok(w in words, "%s is on it (%s)" % [w, words])
	s.queue_free()
	var stack := ScreenStack.new()
	tree().root.add_child(stack)
	var got := {}
	var ask := func() -> void: got.yes = await stack.ask_with("slip", {"title": "Buy it?", "rows": [["The car", 650]], "before": 700})
	ask.call()
	await _frames()
	var slip: Screen = stack.get_child(-1)
	ok(slip.find_children("*", "Label", true, false).any(func(l: Label) -> bool: return "very little" in l.text), "it says when little is left")
	slip.do("no")
	await _frames()
	eq(got.get("yes"), false, "\"Not yet\" is no")
	stack.queue_free()
	await _frames(20)

func test_the_catalog_opens_at_the_part_you_came_for() -> void:
	var s: Screen = (load("res://ui/screens/parts_catalog.tscn") as PackedScene).instantiate()
	tree().root.add_child(s)
	var d: Dictionary = Data.of("parts_catalog", "proven").duplicate(true)
	var other: Dictionary = d.parts.filter(func(p: Dictionary) -> bool: return p.system != d.parts[0].system)[0]
	d.part = other.id
	d.system = ""
	d.systems = [["", "Everything"]] + d.systems
	s.open(d)
	ok(s.find_children("*", "Button", true, false).any(func(b: Button) -> bool: return b.get_meta("key", "") == "part " + other.id), "%s can be picked, though another part is the proven one" % other.id)
	s.queue_free()
	await _frames()
