extends SceneTree
## Works every screen the way a player would, without a player.
##   bash native/tools/gd.sh -s res://ui/check.gd [-- screen screen ...]
## For each screen and state: something is lit when it opens, the arrows reach every control, everything can be pressed,
## nothing breaks when it is refreshed, and Escape says something.

var bad := 0
var said: Array = []

func _init() -> void:
	_go.call_deferred()

func _say(ok: bool, what: String) -> void:
	if not ok:
		bad += 1
		print("  FAIL  ", what)

func _press(action: String) -> void:
	for down in [true, false]:
		var e := InputEventAction.new()
		e.action = action
		e.pressed = down
		Input.parse_input_event(e)
		Input.flush_buffered_events()
		await process_frame

func _key(code: Key) -> void:
	for down in [true, false]:
		var e := InputEventKey.new()
		e.physical_keycode = code
		e.keycode = code
		e.pressed = down
		Input.parse_input_event(e)
		Input.flush_buffered_events()
		await process_frame

func _targets(n: Node) -> Array:
	return n.find_children("*", "Control", true, false).filter(func(c: Control) -> bool: return c.focus_mode == Control.FOCUS_ALL and c.is_visible_in_tree() and c.has_meta("key"))

func _open(Data: GDScript, s: String, st: String) -> Screen:
	var n: Screen = (load("res://ui/screens/%s.tscn" % s) as PackedScene).instantiate()
	root.add_child(n)
	said.clear()
	n.action.connect(func(id: String, _d: Dictionary) -> void: said.append(id))
	n.open(Data.of(s, st))
	for i in 5:
		await process_frame
	return n

func _go() -> void:
	root.unfocusable = false
	root.size = Vector2i(1920, 1080)
	var Data: GDScript = load("res://ui/preview_data.gd")
	var only := OS.get_cmdline_user_args()
	var all := 0
	for s: String in Data.STATES:
		if s == "hud" or only and not s in only:
			continue
		for st: String in Data.STATES[s]:
			all += 1
			await _one(Data, s, st)
		print("  done  ", s)
	if only.is_empty() or "settings" in only:
		await _rebinding(Data)
	if only.is_empty() or "opening" in only:
		await _opening(Data)
	if only.is_empty() or "reading" in only:
		await _reading(Data)
	if only.is_empty() or "credits" in only:
		_credits()
	print("%d screens and states, %d problems" % [all, bad])
	quit(1 if bad else 0)

func _one(Data: GDScript, s: String, st: String) -> void:
	var name_ := "%s %s" % [s, st]
	var n := await _open(Data, s, st)
	var t := _targets(n)
	if s == "toolbox" or t.is_empty():
		await _press("ui_right")
		await _press("ui_accept")
		_say(s != "toolbox" or st == "empty" or "pick" in said, name_ + ": Enter does not take the tool")
	else:
		_say(root.gui_get_focus_owner() != null and n.is_ancestor_of(root.gui_get_focus_owner()), name_ + ": nothing is lit when it opens")
		# Walk with the arrows only, and see what can be reached.
		var seen := {}
		var todo: Array = [root.gui_get_focus_owner()]
		while todo:
			var c: Control = todo.pop_back()
			if c == null or seen.has(c) or not is_instance_valid(c):
				continue
			seen[c] = true
			for side in [SIDE_LEFT, SIDE_TOP, SIDE_RIGHT, SIDE_BOTTOM]:
				if c is OptionRow and side in [SIDE_LEFT, SIDE_RIGHT] or c is PriceScale and side in [SIDE_LEFT, SIDE_RIGHT]:
					continue
				var to := c.find_valid_focus_neighbor(side)
				if to and not seen.has(to):
					todo.append(to)
		for c: Control in t:
			_say(seen.has(c), "%s: the arrows cannot reach \"%s\"" % [name_, c.get_meta("key")])
		# The same screen with the same facts keeps its place.
		var f: Control = t[mini(1, t.size() - 1)]
		f.grab_focus()
		var key: String = str(f.get_meta("key"))
		n.refresh({})
		for i in 3:
			await process_frame
		var now := root.gui_get_focus_owner()
		_say(now != null and str(now.get_meta("key", "")) == key, "%s: refresh loses the place (\"%s\")" % [name_, key])
		# Everything answers.
		var keys: Array = _targets(n).map(func(c: Control) -> String: return str(c.get_meta("key")))
		n.queue_free()
		await process_frame
		if s != "settings":
			for k: String in keys:
				n = await _open(Data, s, st)
				for c: Control in _targets(n):
					if str(c.get_meta("key")) == k and c is BaseButton:
						if c.get_meta("chosen", false) or c.get_meta("waits", false): # "waits" keeps the light and does nothing on purpose
							break
						# As a player does it: light it, then press. Lighting a line may already show what it holds.
						var before := _words(n)
						c.grab_focus()
						await process_frame
						var lit := _lit()
						if is_instance_valid(c) and c.is_inside_tree():
							c.pressed.emit()
						for i in 3:
							await process_frame
						_say(said.size() > 0 or _words(n) != before or _lit() != lit, "%s: \"%s\" does nothing" % [name_, k])
						break
				n.queue_free()
				await process_frame
		n = await _open(Data, s, st)
	said.clear()
	var was := _words(n)
	await _press("ui_cancel")
	_say(said.size() > 0 or _words(n) != was or s in ["title", "loading", "negotiation", "auction", "game_over"], name_ + ": Escape does nothing")
	n.queue_free()
	await process_frame

func _lit() -> String:
	var f := root.gui_get_focus_owner()
	return str(f.get_meta("key", "")) if f else ""

## A press may also just change the screen itself: a dialog over it, another page, another word. Then the words on it differ.
func _words(n: Node) -> String:
	var all := ""
	for c: Control in n.find_children("*", "Control", true, false):
		if c.is_visible_in_tree() and ("text" in c):
			all += str(c.get("text")) + "\n"
	return all

## "Press any key" gives way to the menu, with movement and without, and the menu is lit and complete.
func _opening(Data: GDScript) -> void:
	var set: Node = root.get_node("Settings")
	var was: bool = set.values.gameplay.reduced_motion
	for still in [false, true]:
		set.values.gameplay.reduced_motion = still
		var d: Dictionary = Data.of("title", "menu")
		d.intro = true
		var n: Screen = (load("res://ui/screens/title.tscn") as PackedScene).instantiate()
		root.add_child(n)
		said.clear()
		n.action.connect(func(id: String, _d: Dictionary) -> void: said.append(id))
		n.open(d)
		await create_timer(0.4).timeout
		_say(_targets(n).is_empty() and said.is_empty(), "opening: the menu is there before a key is pressed")
		await _key(KEY_SPACE)
		await create_timer(0.8).timeout
		_say(said == ["ready"], "opening (still %s): says %s and not \"ready\"" % [still, said])
		_say(_targets(n).size() == 7 and _lit() == "continue", "opening (still %s): %d places, lit \"%s\"" % [still, _targets(n).size(), _lit()])
		n.queue_free()
		await process_frame
		# with less motion a screen is simply there
		if still:
			n = (load("res://ui/screens/pause.tscn") as PackedScene).instantiate()
			root.add_child(n)
			n.open(Data.of("pause", "career"))
			_say(n.get_children().all(func(c: Node) -> bool: return not c is Control or c.modulate.a == 1.0), "less motion: the pause screen still fades in")
			n.queue_free()
			await process_frame
	set.values.gameplay.reduced_motion = was
	print("  done  opening")

## With large letters some text does not fit. The keys must reach the end of it, not only the mouse wheel.
func _reading(Data: GDScript) -> void:
	root.size = Vector2i(1280, 720)
	root.content_scale_factor = 1.4
	for x: Array in [["credits", "all"], ["finances", "books"], ["clipboard", "mine"], ["sell", "price"]]:
		var n := await _open(Data, x[0], x[1])
		for i in 10:
			await process_frame
		var long: Array = n.find_children("*", "ScrollContainer", true, false).filter(func(s: ScrollContainer) -> bool: return s.get_v_scroll_bar().max_value > s.get_v_scroll_bar().page)
		_say(not long.is_empty(), "reading: %s has nothing to scroll, so this tests nothing" % x[0])
		for i in 14:
			await _press("ui_down")
		for s: ScrollContainer in long:
			var b := s.get_v_scroll_bar()
			_say(b.value >= b.max_value - b.page - 1.0, "reading: the keys do not reach the end of %s (%d of %d)" % [x[0], b.value, b.max_value - b.page])
		n.queue_free()
		await process_frame
	root.content_scale_factor = 1.0
	root.size = Vector2i(1920, 1080)
	print("  done  reading")

## Everybody whose work is in the game is named in it.
func _credits() -> void:
	var said_: String = str(load("res://ui/screens/credits.gd").SECTIONS)
	for l in FileAccess.get_file_as_string("res://docs/ASSET_LICENSES.md").split("\n"):
		var c := l.split("|")
		if c.size() > 6 and c[2].contains("http"):
			for who in c[3].get_slice("(", 0).split(","):
				_say(said_.contains(who.strip_edges()), "credits: %s is missing" % who.strip_edges())

func _rebinding(Data: GDScript) -> void:
	var set: Node = root.get_node("Settings")
	var keep: Dictionary = set.values.duplicate(true)
	var n := await _open(Data, "settings", "controls")
	# a free key
	n._start("move_left", false)
	await create_timer(0.25).timeout
	await _key(KEY_K)
	await process_frame
	_say(n._events("move_left")[0] == ["key", KEY_K], "settings: a new key is not taken over")
	_say(InputMap.action_get_events("move_left").any(func(e: InputEvent) -> bool: return e is InputEventKey and e.physical_keycode == KEY_K), "settings: the new key does not reach the game")
	_say(n._events("move_left").any(func(d: Array) -> bool: return d[0] == "axis"), "settings: rebinding a key loses the stick")
	# a taken one, swapped
	n._start("move_left", false)
	await create_timer(0.25).timeout
	await _key(KEY_E)
	_say(n._ask != null, "settings: a taken key is not asked about")
	if n._ask:
		n._ask.do("yes")
	for i in 14:
		await process_frame
	_say(n._events("move_left")[0] == ["key", KEY_E] and n._events("interact").has(["key", KEY_K]), "settings: swapping two keys goes wrong")
	# Escape while waiting changes nothing
	n._start("move_left", false)
	await create_timer(0.25).timeout
	await _key(KEY_ESCAPE)
	_say(n._events("move_left")[0] == ["key", KEY_E] and n._listen.is_empty(), "settings: Escape does not call it off")
	_say(absf(n.tall_angle(n.wide_angle(60.0)) - 60.0) < 0.01, "settings: the field of view does not convert back")
	n.queue_free()
	await process_frame
	# "Keep this?" answers itself
	n = await _open(Data, "settings", "display")
	var was: String = set.values.display.mode
	n._risky("windowed" if was != "windowed" else "borderless", "mode")
	await process_frame
	_say(set.values.display.mode != was, "settings: the new mode is not tried")
	n._ask._left = 0.05
	await create_timer(0.5).timeout
	_say(set.values.display.mode == was, "settings: an unanswered \"Keep this?\" does not go back")
	n.queue_free()
	set.values = keep
	Controls.install(keep.controls.bindings)
	set.save()
