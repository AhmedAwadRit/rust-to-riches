extends "res://tests/play/career_steps.gd"
## Somebody with a controller, or with keyboard and mouse: every step goes in as a button, a key or a stick, never as a call into the game. The other tests
## call what a button would do, and so nobody noticed for days that no key arrived in the garage.
## Menus are walked with the D-pad along the light, or clicked. What cannot be reached that way is a fault.

const SIDES := {SIDE_LEFT: JOY_BUTTON_DPAD_LEFT, SIDE_RIGHT: JOY_BUTTON_DPAD_RIGHT, SIDE_TOP: JOY_BUTTON_DPAD_UP, SIDE_BOTTOM: JOY_BUTTON_DPAD_DOWN}
var seen_screens := {}   ## screen: true once all of it was checked
var keys := false        ## keyboard and mouse instead of the controller
var opts := {}           ## what came along as name=value
var _down := {}          ## keys held for a stick or a trigger
var _mine := ""          ## where this run saves

# ---------- the controller ----------

func frames(n := 2) -> void:
	for i in n:
		await get_tree().process_frame

## The screen in front, or the question.
func shown() -> Screen:
	return asked() if asked() else main.stack.top()

## Which of the ways to work on a car this player has chosen.
func how() -> String:
	return opts.get("how", "manual")

func seated() -> bool:
	return main.trip and main.trip.driver.active or main.shop and main.shop.driver.active

## What a hand on the keyboard presses where the other one has this button.
func _key(b: JoyButton) -> int:
	if shown():
		return {JOY_BUTTON_A: KEY_ENTER, JOY_BUTTON_B: KEY_ESCAPE, JOY_BUTTON_DPAD_LEFT: KEY_LEFT, JOY_BUTTON_DPAD_RIGHT: KEY_RIGHT, JOY_BUTTON_DPAD_UP: KEY_UP, JOY_BUTTON_DPAD_DOWN: KEY_DOWN,
			JOY_BUTTON_START: KEY_ESCAPE, JOY_BUTTON_RIGHT_SHOULDER: KEY_PAGEDOWN}[b]
	var seat := seated()
	return {JOY_BUTTON_A: KEY_E, JOY_BUTTON_B: KEY_C, JOY_BUTTON_Y: KEY_F, JOY_BUTTON_X: KEY_R, JOY_BUTTON_RIGHT_STICK: KEY_Q, JOY_BUTTON_START: KEY_ESCAPE, JOY_BUTTON_DPAD_UP: KEY_TAB, JOY_BUTTON_DPAD_LEFT: KEY_N, JOY_BUTTON_DPAD_DOWN: KEY_Z if main.shop and main.shop.repair.work.active else KEY_L,
		JOY_BUTTON_DPAD_RIGHT: KEY_V if seat else KEY_X}.get(b, 0)

func key(k: int, down: bool) -> void:
	var e := InputEventKey.new()
	e.keycode = k as Key
	e.physical_keycode = k as Key
	e.pressed = down
	Input.parse_input_event(e)

func mouse(b: MouseButton, down: bool, at := Vector2.INF) -> void:
	var e := InputEventMouseButton.new()
	e.button_index = b
	e.pressed = down
	e.position = at if at.is_finite() else Vector2(get_tree().root.size) * 0.5
	e.global_position = e.position
	Input.parse_input_event(e)

func move_mouse(to_: Vector2, by := Vector2.ZERO) -> void:
	var e := InputEventMouseMotion.new()
	e.position = to_
	e.global_position = to_
	e.relative = by
	Input.parse_input_event(e)

## The same for a place in the picture the game draws, which a window of another size shows bigger or smaller.
func hover(at: Vector2, by := Vector2.ZERO) -> void:
	var t := get_tree().root.get_final_transform()
	move_mouse(t * at, t.basis_xform(by))

## Turns the wheel over a list until this line of it is there to be clicked.
func _into_view(c: Control) -> void:
	var list: Node = c.get_parent()
	while list and not list is ScrollContainer:
		list = list.get_parent()
	if list == null:
		return
	var box := (list as Control).get_global_rect()
	for i in 80:
		var y := c.get_global_rect().get_center().y
		if y > box.position.y + 4.0 and y < box.end.y - 4.0:
			return
		var p := c.get_viewport().get_final_transform() * box.get_center()
		var b := MOUSE_BUTTON_WHEEL_DOWN if y > box.get_center().y else MOUSE_BUTTON_WHEEL_UP
		move_mouse(p, Vector2(1, 0))
		mouse(b, true, p)
		mouse(b, false, p)
		await frames(3)
	ok(false, "%s: the wheel brings %s into view" % [top(), key_of(c)])

func click(c: Control) -> void:
	await _into_view(c)
	var p := c.get_viewport().get_final_transform() * c.get_global_rect().get_center()
	move_mouse(p, Vector2(3, 0))
	await frames(2)
	mouse(MOUSE_BUTTON_LEFT, true, p)
	await frames(2)
	mouse(MOUSE_BUTTON_LEFT, false, p)
	await frames(2)

func button(b: JoyButton, down: bool) -> void:
	if keys:
		if b == JOY_BUTTON_RIGHT_SHOULDER and shown() == null:
			mouse(MOUSE_BUTTON_WHEEL_UP, down)
		elif down:
			_down[b] = _key(b)
			key(_down[b], true)
		elif _down.has(b):
			key(_down[b], false)
			_down.erase(b)
		return
	var e := InputEventJoypadButton.new()
	e.device = 1 # not the first one: it has to work with any
	e.button_index = b
	e.pressed = down
	e.pressure = 1.0 if down else 0.0
	Input.parse_input_event(e)

func press(b: JoyButton, hold := 0.0) -> void:
	button(b, true)
	await frames(2)
	if hold:
		await sec(hold)
	button(b, false)
	await frames(2)

func stick(axis: JoyAxis, v: float) -> void:
	if keys:
		var seat := seated()
		match axis:
			JOY_AXIS_LEFT_X: _hold([KEY_A, KEY_D], v)
			JOY_AXIS_LEFT_Y: if not seat: _hold([KEY_W, KEY_S], v)
			JOY_AXIS_TRIGGER_RIGHT:
				if seat:
					_hold([KEY_S, KEY_W], v)
				elif (v > 0.5) != _down.has("mouse"):
					mouse(MOUSE_BUTTON_LEFT, v > 0.5)
					if v > 0.5:
						_down["mouse"] = true
					else:
						_down.erase("mouse")
			JOY_AXIS_TRIGGER_LEFT:
				if not seat and (v > 0.5) != _down.has("mouse2"):
					mouse(MOUSE_BUTTON_RIGHT, v > 0.5)
					if v > 0.5:
						_down["mouse2"] = true
					else:
						_down.erase("mouse2")
		return
	var e := InputEventJoypadMotion.new()
	e.device = 1
	e.axis = axis
	e.axis_value = v
	Input.parse_input_event(e)

func _hold(pair: Array, v: float) -> void:
	for i in 2:
		var want := v < -0.3 if i == 0 else v > 0.3
		if want != _down.has(pair[i]):
			key(pair[i], want)
			if want:
				_down[pair[i]] = true
			else:
				_down.erase(pair[i])

## The eyes go toward this by the right stick, or as the mouse would turn them.
func turn_to(o: Vector2) -> void:
	if keys:
		var by := Vector2(o.x, -o.y) * 0.35 / (0.0021 * float(get_node("/root/Settings").get_value("controls", "sensitivity", 1.0)))
		if by.length() > 0.5:
			move_mouse(Vector2(get_tree().root.size) * 0.5, by)
	else:
		_push(JOY_AXIS_RIGHT_X, o.x)
		_push(JOY_AXIS_RIGHT_Y, -o.y)

func still() -> void:
	for a: JoyAxis in [JOY_AXIS_LEFT_X, JOY_AXIS_LEFT_Y, JOY_AXIS_RIGHT_X, JOY_AXIS_RIGHT_Y, JOY_AXIS_TRIGGER_LEFT, JOY_AXIS_TRIGGER_RIGHT]:
		stick(a, 0.0)

# ---------- menus ----------

func lit() -> Control:
	return get_tree().root.gui_get_focus_owner()

func key_of(c: Control) -> String:
	return str(c.get_meta("key", c.name)) if c else ""

func _sides(c: Control) -> Array:
	return [SIDE_TOP, SIDE_BOTTOM] if c is OptionRow or c is PriceScale else [SIDE_LEFT, SIDE_RIGHT, SIDE_TOP, SIDE_BOTTOM]

## The way from the light to what `wanted` says yes to, as sides to press. null when there is none.
func way(wanted: Callable) -> Variant:
	var from := lit()
	if from == null:
		return null
	var before := {from: null}
	var line: Array = [from]
	while line:
		var c: Control = line.pop_front()
		if wanted.call(c):
			var out: Array = []
			while before[c] != null:
				out.push_front(before[c][1])
				c = before[c][0]
			return out
		for s: Side in _sides(c):
			var n := c.find_valid_focus_neighbor(s)
			if n and not before.has(n):
				before[n] = [c, s]
				line.append(n)
	return null

## Moves the light onto the thing called `key` and says whether it got there.
@warning_ignore("shadowed_variable")
func to(key: String) -> bool:
	for i in 60:
		if key_of(lit()) == key:
			return true
		var w: Variant = way(func(c: Control) -> bool: return key_of(c) == key)
		if w == null or (w as Array).is_empty():
			await frames(4)
			if i < 6:
				continue
			ok(false, "%s: the light cannot get to %s from %s" % [top(), key, key_of(lit())])
			return false
		await press(SIDES[w[0]])
	ok(false, "%s: the light never arrived at %s, it is on %s" % [top(), key, key_of(lit())])
	return false

func choose(id: String) -> bool:
	if keys:
		for i in 30:
			for c: Control in shown().find_children("*", "Control", true, false) if shown() else []:
				if key_of(c) == id and c.focus_mode == Control.FOCUS_ALL and c.is_visible_in_tree():
					await click(c)
					return true
			await frames(4)
		ok(false, "%s: there is a %s to click" % [top(), id])
		return false
	if not await to(id):
		return false
	await press(JOY_BUTTON_A)
	return true

## Everything on the open screen that can be used must be within reach of the D-pad.
func all_in_reach(what := "") -> void:
	await sec(0.6)
	var s: Control = shown()
	if s == null:
		ok(false, "a screen is open: %s" % what)
		return
	var name_ := what if what else top()
	if seen_screens.has(name_):
		return
	seen_screens[name_] = true
	if lit() == null or not s.is_ancestor_of(lit()):
		ok(false, "%s: something is lit when it opens" % name_)
		return
	var reached := {}
	way(func(c: Control) -> bool:
		reached[c] = true
		return false)
	var lost: Array = []
	var all := 0
	for c: Control in s.find_children("*", "Control", true, false):
		if c.focus_mode == Control.FOCUS_ALL and c.is_visible_in_tree() and c.has_meta("key"):
			all += 1
			if not reached.has(c):
				lost.append(key_of(c))
	ok(lost.is_empty(), "%s: all %d things in reach%s" % [name_, all, "" if lost.is_empty() else ", but not " + ", ".join(lost)])
	if keys:
		await _wheel_goes_all_the_way(s, name_)

## A list must not jump back while you turn the wheel, as the parts did when the text beside them changed.
func _wheel_goes_all_the_way(s: Control, name_: String) -> void:
	for l: ScrollContainer in s.find_children("*", "ScrollContainer", true, false):
		var bar := l.get_v_scroll_bar()
		if not l.is_visible_in_tree() or bar.max_value <= bar.page + 1.0:
			continue
		var p := l.get_viewport().get_final_transform() * l.get_global_rect().get_center()
		for b: MouseButton in [MOUSE_BUTTON_WHEEL_DOWN, MOUSE_BUTTON_WHEEL_UP]:
			var end := func() -> bool: return is_instance_valid(l) and (l.scroll_vertical <= 0 if b == MOUSE_BUTTON_WHEEL_UP else l.scroll_vertical >= bar.max_value - bar.page - 1.0)
			var back := 0
			for i in 120:
				if not is_instance_valid(l) or end.call():
					break
				var was := l.scroll_vertical
				move_mouse(p, Vector2(1, 0))
				mouse(b, true, p)
				mouse(b, false, p)
				await frames(3)
				if is_instance_valid(l) and (l.scroll_vertical <= was if b == MOUSE_BUTTON_WHEEL_DOWN else l.scroll_vertical >= was) and not end.call():
					back += 1
			ok(back == 0 and end.call(), "%s: the wheel turns the list %s%s" % [name_, "down" if b == MOUSE_BUTTON_WHEEL_DOWN else "up", "" if back == 0 else ", but it stuck or jumped back %d times" % back])

# ---------- walking ----------

func eye() -> Camera3D:
	return main.player.cam

func off(p: Vector3) -> Vector2:
	var d: Vector3 = eye().global_transform.affine_inverse() * p
	return Vector2(atan2(d.x, -d.z), atan2(d.y, Vector2(d.x, d.z).length()))

func _push(axis: JoyAxis, by: float) -> void: # the stick does nothing in its middle, so start behind that
	stick(axis, 0.0 if absf(by) < 0.004 else signf(by) * clampf(0.3 + absf(by) * 1.1, 0.0, 1.0))

func aim(p: Vector3, near := 0.012, most := 6.0) -> bool:
	var t := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t < most * 1000.0:
		var o := off(p)
		if absf(o.x) < near and absf(o.y) < near:
			still()
			await frames(2)
			return true
		turn_to(o)
		await get_tree().process_frame
	still()
	return false

func flat(a: Vector3, b: Vector3) -> float:
	return Vector2(a.x - b.x, a.z - b.z).length()

const CELL := 0.15

## Where a person fits, from here to there, as points. Empty when there is no way.
func route(goal: Vector3, near: float, what: Node = null) -> Array:
	var from: Vector3 = main.player.global_position
	var space: PhysicsDirectSpaceState3D = main.player.get_world_3d().direct_space_state
	var q := PhysicsShapeQueryParameters3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = 0.27
	cap.height = 1.3 # from 33 cm up: what is lower you step over
	q.shape = cap
	q.collision_mask = main.player.collision_mask
	q.exclude = [main.player.get_rid()]
	var before := {Vector2i.ZERO: Vector2i.ZERO}
	var line: Array[Vector2i] = [Vector2i.ZERO]
	var at := 0
	while at < line.size() and at < 60000:
		var c := line[at]
		at += 1
		var p := from + Vector3(c.x, 0, c.y) * CELL
		if (what == null or c != Vector2i.ZERO) and flat(p, goal) < near and (what == null or _in_view(space, p + Vector3.UP * 1.67, goal, what)):
			var out_: Array = []
			while c != Vector2i.ZERO:
				out_.push_front(from + Vector3(c.x, 0, c.y) * CELL)
				c = before[c]
			return out_
		for d: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
			var n := c + d
			if before.has(n):
				continue
			q.transform = Transform3D(Basis.IDENTITY, from + Vector3(n.x * CELL, 0.98, n.y * CELL))
			if space.intersect_shape(q, 1).is_empty():
				before[n] = c
				line.append(n)
	_map(before, from, goal)
	return []

## What could be reached, seen from above, for whoever has to find out why there was no way.
func _map(before: Dictionary, from: Vector3, goal: Vector3) -> void:
	var g := Vector2i(roundi((goal.x - from.x) / CELL), roundi((goal.z - from.z) / CELL))
	var box := Rect2i(Vector2i.ZERO, Vector2i.ONE).expand(g).grow(14)
	for y in range(box.position.y, box.end.y):
		var l := "      "
		for x in range(box.position.x, box.end.x):
			var c := Vector2i(x, y)
			l += "X" if c == g else "o" if c == Vector2i.ZERO else "." if before.has(c) else "#"
		print(l)

func _in_view(space: PhysicsDirectSpaceState3D, from: Vector3, to_: Vector3, what: Node) -> bool:
	var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(from, from + (to_ - from) * 1.2, main.player.ray.collision_mask, [main.player.get_rid()]))
	return not hit.is_empty() and Interact.owner_of(hit.collider) == what

## Walks there with the left stick, eyes on the next corner. With `what`, to where you can see that thing.
func walk(p: Vector3, near := 1.2, what: Node = null, most := 40.0) -> bool:
	var t := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t < most * 1000.0:
		await get_tree().physics_frame
		if flat(main.player.global_position, p) < near + 0.1 and (what == null or _in_view(main.player.get_world_3d().direct_space_state, eye().global_position, p, what)):
			still()
			return true
		var way_ := route(p, near, what)
		if way_.is_empty():
			break
		var since := Time.get_ticks_msec()
		while way_ and Time.get_ticks_msec() - since < 5000: # then look for the way again
			var next: Vector3 = way_[0]
			if way_.size() > 1 and flat(main.player.global_position, next) < 0.35:
				way_.pop_front()
				continue
			if way_.size() == 1 and flat(main.player.global_position, next) < 0.1: # less than a CELL, or it stops one short of the goal for ever
				break
			var o := off(Vector3(next.x, eye().global_position.y, next.z))
			turn_to(o)
			stick(JOY_AXIS_LEFT_Y, -1.0 if absf(o.x) < 0.35 else 0.0)
			await get_tree().process_frame
		still()
		await get_tree().process_frame
	var by: Array = []
	for i in main.player.get_slide_collision_count():
		by.append(main.player.get_slide_collision(i).get_collider())
	ok(false, "walking to %s, stuck at %s against %s" % [p, main.player.global_position, by.map(func(n: Node) -> String: return str(n.get_path()))])
	return false

## The middle of what can be hit of a thing.
func middle(n: Node) -> Vector3:
	for s: CollisionShape3D in n.find_children("*", "CollisionShape3D", true, false):
		return s.global_position
	return (n as Node3D).global_position

func thing(kind: String) -> Node3D:
	for n in get_tree().get_nodes_in_group("interact"):
		if n.get_meta("kind", "") == kind and n is Node3D:
			return n
	return null

func sees(kind: String) -> bool:
	var n: Node = main.player.looking_at
	return n != null and n.get_meta("kind", "") == kind

## Goes to a thing in the garage and presses A on it.
func go_use(kind: String) -> bool:
	var n := thing(kind)
	if n == null:
		ok(false, "there is a %s" % kind)
		return false
	var p := middle(n)
	await walk(p, 1.5, n)
	for i in 14:
		if await aim(p + [Vector3.ZERO, Vector3.UP * 0.1, Vector3.DOWN * 0.1, Vector3.UP * 0.25][i % 4]) and sees(kind):
			await press(JOY_BUTTON_A)
			return true
		stick(JOY_AXIS_LEFT_X, 1.0 if i % 2 else -1.0)
		await sec(0.12 * (i + 1))
		still()
	ok(false, "getting a %s in view (%.1f m away, looking at %s)" % [kind, flat(main.player.global_position, p), main.player.looking_at])
	return false

## Where you stand to look at the engine. Two of the cars carry it in the back.
func before_the_engine(car: Car) -> Vector3:
	return Vector3(0.5, 0, (car.size.z * 0.5 + 0.75) * signf(car.spots.engine.z))

## Looks for the spot of a car where the prompt is about this zone, from this side, and presses A.
func go_car(car: Car, zone: String, from: Vector3, spot: Vector3) -> bool:
	await walk(car.to_global(from), 0.4)
	var seen := {}
	var opened := false
	for i in 30:
		var p := car.to_global(spot + Vector3(sin(i * 2.4), cos(i * 2.4) * 0.6, cos(i * 1.7)) * 0.02 * i)
		await aim(p, 0.03, 3.0)
		var hit: Node = main.player.looking_at
		var z := car.zone_at(main.player.ray.get_collision_point(), eye().global_position) if hit == car else str(main.player.ray.get_collider())
		seen[z] = seen.get(z, 0) + 1
		if z == zone:
			await press(JOY_BUTTON_A)
			return true
		if hit is Hinge and not opened and zone in ["engine", "cabin"]: # the hood or the door first
			opened = true
			await press(JOY_BUTTON_A)
			await sec(1.6)
	var lids := {}
	for h: String in car.hinges:
		lids[h] = "%s %.2f" % [Hinge.State.keys()[car.hinges[h].state], car.hinges[h].at]
	ok(false, "getting the %s of the %s in view from %s, saw %s, last at %s, lids %s" % [zone, car.car.model, car.to_local(eye().global_position), seen, car.to_local(main.player.ray.get_collision_point()), lids])
	return false

# ---------- the run ----------

func _go() -> void:
	var a := OS.get_cmdline_user_args()
	var parts: Array = []
	for x: String in a:
		if x.begins_with("only="):
			parts = x.trim_prefix("only=").split(",")
		elif x == "keys":
			keys = true
		elif "=" in x:
			opts[x.get_slice("=", 0)] = x.get_slice("=", 1)
		else:
			out = x
			DirAccess.make_dir_recursive_absolute(out)
	if out == "":
		get_tree().root.size = Vector2i(1920, 1080)
	_mine = "user://test_saves_%d" % OS.get_process_id() # several of these run at the same time
	get_node("/root/Saves").set("folder", _mine)
	get_node("/root/Settings").set_value("gameplay", "wrench", how())
	main = (load(MAIN) as PackedScene).instantiate()
	get_tree().root.add_child(main)
	get_tree().current_scene = main
	game = get_node("/root/Game")
	await until(func() -> bool: return main.mode == 1, "the title", 240)
	await sec(1.0)
	await _menus()
	for part: String in todo():
		if parts.is_empty() or part in parts:
			await call("_" + part)
	print("controller: %d good, %d bad" % [good, bad.size()])
	for b in bad:
		print("  BAD ", b)
	print("flow done")
	for f in DirAccess.get_files_at(_mine):
		DirAccess.remove_absolute(_mine.path_join(f))
	DirAccess.remove_absolute(_mine)
	get_tree().quit(1 if bad else 0)

func todo() -> Array:
	return ["flip", "drive", "engine", "jack", "measure"]

func _menus() -> void:
	print("- the menus")
	if main.stack.top().data.get("intro", false):
		await press(JOY_BUTTON_A)   # "press any key"
	else:
		await press(JOY_BUTTON_DPAD_DOWN)
	await all_in_reach()
	await shot("pad_title")
	ok(get_node("/root/Settings").pad != keys, "the game knows what it is played with")
	await choose("settings")
	await until(func() -> bool: return has("settings"), "the settings", 5)
	for i in 6:
		await all_in_reach("settings page %d" % (i + 1))
		await shot("pad_settings_%d" % (i + 1))
		await press(JOY_BUTTON_RIGHT_SHOULDER)
	await press(JOY_BUTTON_B)
	await until(func() -> bool: return not has("settings"), "B closes the settings", 5)
	await sec(0.4)
	await press(JOY_BUTTON_B)
	await sec(0.6)
	ok(has("title") and key_of(lit()) == "exit", "one B more does not end the game, it only goes to where one can")
	await choose("credits")
	await sec(0.5)
	await press(JOY_BUTTON_B)
	await sec(0.8)
	get_node("/root/Settings").set_value("gameplay", "taught", true) # the first flip has its own run, first_flip.gd
	await choose("new_career")
	await until(func() -> bool: return has("new_career"), "the new career", 5)
	await all_in_reach()
	await shot("pad_new_career")
	if keys:
		for c in "Bob":
			var e := InputEventKey.new()
			e.keycode = OS.find_keycode_from_string(c.to_upper())
			e.unicode = c.unicode_at(0)
			e.pressed = true
			Input.parse_input_event(e)
			await frames(2)
	ok((main.stack.top()._name as LineEdit).text != "", "there is a name: %s" % main.stack.top()._name.text)
	var first: String = main.stack.top()._name.text
	await choose("suggest")
	ok(main.stack.top()._name.text != first, "and another one for the asking: %s" % main.stack.top()._name.text)
	await choose("start")
	await until(free_hands, "walking in the garage", 60)
	ok(game.g.day == 1, "a career begun without a keyboard")

func _flip() -> void:
	var g: Dictionary = game.g
	print("- a flip")
	await sec(0.5)
	if not await go_use("door"):
		return
	await sec(1.5)
	ok(absf(thing("door").rotation.y) > 1.0, "the office door opens")
	if not await go_use("computer"):
		return
	await until(func() -> bool: return has("computer"), "the computer", 5)
	await all_in_reach()
	await shot("pad_computer")
	var l: Dictionary = g.listings.filter(func(x: Dictionary) -> bool: return x.get("starter", false))[0]
	await choose("ad " + l.id)
	if not await until(func() -> bool: return main.trip != null and free_hands(), "arriving at the seller's", 40):
		return
	var v: Node = main.trip
	var car: Car = v.car
	await shot("pad_visit")
	var z: float = car.size.z * 0.5
	await _look(car, "body", Vector3(-2.2, 0, 0.6), Vector3(-0.7, 0.75, 0.9), "panels")
	await _look(car, "wheel_fl", Vector3(-1.45, 0, car.spots.wheel_fl.z), car.spots.wheel_fl, "wheels")
	await _look(car, "engine", before_the_engine(car), car.spots.engine, "hood")
	await _look(car, "cabin", Vector3(-1.45, 0, car.spots.eye.z + 0.25), Vector3(-0.35, 0.6, car.spots.eye.z), "cabin")
	await press(JOY_BUTTON_B)
	await sec(0.5)
	ok(main.player.crouching, "B crouches")
	await _look(car, "under", Vector3(-1.9, 0, 0.2), Vector3(-0.35, 0.2, 0.2), "under")
	await press(JOY_BUTTON_B)
	await _try_it(car)
	await walk(car.to_global(Vector3(-1.6, 0, 0.6)), 0.5)
	await press(JOY_BUTTON_DPAD_LEFT)
	await until(func() -> bool: return has("clipboard"), "the clipboard by D-pad", 5)
	await all_in_reach()
	await shot("pad_clipboard")
	await choose("talk")
	await until(func() -> bool: return has("negotiation"), "talking money", 10)
	await all_in_reach()
	var h: Dictionary = v.talk.h
	var n := 0
	while not h.over and n < 14:
		n += 1
		var s: Node = main.stack.top()
		var scale := s.find_children("*", "PriceScale", true, false)
		if scale.is_empty():
			break
		await to("price")
		var goal: float = minf(h.theirs, g.cash) if n > 1 else SimPlay.first_offer(h) * 1.15
		var was: float = (scale[0] as PriceScale).value
		for k in 80:
			var at: float = (scale[0] as PriceScale).value
			if absf(at - goal) < 26.0 or k > 2 and (at > goal) != (was > goal):
				break
			await press(JOY_BUTTON_DPAD_RIGHT if at < goal else JOY_BUTTON_DPAD_LEFT)
		if n > 1 and (scale[0] as PriceScale).value < h.theirs:
			await press(JOY_BUTTON_DPAD_RIGHT)
		await choose("offer")
		await sec(0.5)
	ok(h.over == "deal", "a deal by D-pad after %d offers (%s, they want %s)" % [n, h.over, h.theirs])
	await sec(0.4)
	await choose("done")
	if not await home():
		return
	ok(g.cars.size() == 1, "the car is home")
	await _pause()
	await _wash()
	await _sell()

## A few seconds down the road with the seller watching.
func _try_it(car: Car) -> void:
	if not await go_car(car, "cabin", Vector3(-1.45, 0, car.spots.eye.z + 0.25), Vector3(-0.35, 0.6, car.spots.eye.z)):
		return
	var d: Node = main.trip.driver
	if not await until(func() -> bool: return d.active and not main.trip.busy, "sitting in it for a test drive", 20):
		return
	for i in 4:
		if not car.engine_on:
			await press(JOY_BUTTON_Y)
			await sec(3.5)
	stick(JOY_AXIS_TRIGGER_RIGHT, 1.0)
	var fast := 0.0
	for i in 40:
		await sec(0.1)
		fast = maxf(fast, absf(car.speed))
	still()
	ok(fast > 2.0, "it drives off with the gas (%.1f m/s)" % fast)
	if not keys:
		stick(JOY_AXIS_TRIGGER_LEFT, 1.0)
	else:
		key(KEY_SPACE, true)
	var t := Time.get_ticks_msec()
	while car.speed > 0.6 and Time.get_ticks_msec() - t < 8000:
		await get_tree().process_frame
	still()
	key(KEY_SPACE, false)
	ok(absf(car.speed) < 1.0, "and stops with the brake")
	await press(JOY_BUTTON_A)
	await until(free_hands, "getting out", 20)

func _sell() -> void:
	print("- selling it")
	var g: Dictionary = game.g
	var car := first_car()
	await walk(car.to_global(Vector3(-1.6, 0, 0.3)), 0.4)
	await press(JOY_BUTTON_DPAD_LEFT)
	await until(func() -> bool: return has("clipboard"), "the clipboard", 5)
	await choose("sell")
	if not await until(func() -> bool: return has("sell"), "the sign for the window", 5):
		return
	await all_in_reach()
	await shot("pad_sell")
	await choose("list")
	await until(free_hands, "moving it out on the row", 30)
	for night in 8:
		await go_use("personnel_door")
		await until(func() -> bool: return asked() != null or has("letter") or free_hands(), "closing up", 10)
		if asked():
			await sec(0.3)
			await choose("yes")
		await until(func() -> bool: return free_hands() or has("letter"), "the next morning", 40)
		if has("letter"):
			await all_in_reach()
			await press(JOY_BUTTON_B)
			await until(free_hands, "putting a letter away", 5)
		if g.visits:
			break
	ok(not g.visits.is_empty(), "somebody came by on day %d" % g.day)
	if g.visits.is_empty() or not await go_use("person"):
		return
	await until(func() -> bool: return has("negotiation"), "the buyer has looked around", 60)
	await all_in_reach("talking to a buyer")
	await shot("pad_buyer")
	var h: Dictionary = main.shop.people.talk.h
	var n := 0
	while not h.over and n < 14:
		n += 1
		if h.raised:
			await choose("own")
		else:
			await to("price")
			for k in 80:
				if main.stack.top().find_children("*", "PriceScale", true, false)[0].value <= h.theirs:
					break
				await press(JOY_BUTTON_DPAD_LEFT)
			await choose("offer")
		await sec(0.5)
	ok(h.over == "deal", "sold after %d turns (%s for %s)" % [n, h.over, h.get("price")])
	await sec(0.4)
	await choose("done")
	if h.over == "deal":
		await until(func() -> bool: return has("sale_summary"), "the summary", 40)
		await all_in_reach()
		await shot("pad_sold")
		await choose("done")
	await until(free_hands, "hands free again", 30)
	ok(g.stats.sold == 1, "a whole flip, and not one call into the game")

func _look(car: Car, zone: String, from: Vector3, spot: Vector3, check: String) -> void:
	if not await go_car(car, zone, from, spot):
		return
	await sec(0.3)
	await until(func() -> bool:
		if not free_hands():
			return false
		return car.car.known.checks.has(check), "looking at the %s" % zone, 40)

func _pause() -> void:
	print("- a break")
	await press(JOY_BUTTON_START)
	await until(func() -> bool: return has("pause"), "Menu pauses", 5)
	await all_in_reach()
	await shot("pad_pause")
	await press(JOY_BUTTON_B)
	await until(free_hands, "and B goes on", 5)

## The sum before you pay and the receipt at home both want a yes.
func home() -> bool:
	var t := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t < 60000:
		if asked():
			await sec(0.5)
			await all_in_reach("the slip")
			await choose("yes")
			await sec(0.5)
		elif main.trip == null and free_hands():
			return true
		await get_tree().process_frame
	ok(false, "waited 60 s for: driving home")
	return false

func first_car() -> Car:
	return main.shop.cars[game.g.cars[0].id]

func _wash() -> void:
	print("- the toolbox and the washer")
	var car := first_car()
	await walk(car.to_global(Vector3(-1.6, 0, 0.3)), 0.4)
	button(JOY_BUTTON_DPAD_UP, true)
	await until(func() -> bool: return has("toolbox"), "the toolbox while D-pad up is held", 5)
	var box: Control = main.stack.top()
	await sec(0.4)
	var tools: Array = box._wheel.tools
	var i := tools.find_custom(func(t: Dictionary) -> bool: return t.id == "body:wash")
	ok(i >= 0, "the washer is on the first page of it (%d things)" % tools.size())
	if i >= 0:
		var way_ := Vector2.from_angle(TAU * i / tools.size() - PI / 2)
		if keys:
			move_mouse(box.get_viewport().get_final_transform() * (box._wheel.get_global_rect().get_center() + way_ * box._wheel.ring() * 0.8), way_ * 9.0)
		stick(JOY_AXIS_RIGHT_X, way_.x)
		stick(JOY_AXIS_RIGHT_Y, way_.y)
		await sec(0.2)
		await shot("pad_toolbox")
	button(JOY_BUTTON_DPAD_UP, false)
	await frames(3)
	still()
	await sec(0.4)
	ok(main.shop.bodywork.tool == "wash" and free_hands(), "letting go takes what the stick points at (%s)" % main.shop.bodywork.tool)
	var before: float = car.surface.left("wash")
	var on := false
	await aim(car.to_global(Vector3(-0.7, 0.7, 0.3)))
	stick(JOY_AXIS_TRIGGER_RIGHT, 1.0)
	for k in 6:
		stick(JOY_AXIS_RIGHT_X, 0.55 if k % 2 else -0.55)
		for j in 14:
			if keys:
				move_mouse(Vector2(get_tree().root.size) * 0.5, Vector2(9 if k % 2 else -9, 0))
			await sec(0.05)
			on = on or main.shop.bodywork._on
	still()
	await shot("pad_wash")
	await sec(0.6)
	if DisplayServer.get_name() != "headless": # the paint is worked out by the graphics card, and without one there is nothing to hit
		ok(on and not main.shop.bodywork._on, "the right trigger runs the washer until it is let go")
		ok(car.surface.left("wash") < before, "and it washes (%.1f %% to %.1f %%)" % [before, car.surface.left("wash")])
	await press(JOY_BUTTON_DPAD_UP) # a short press, then choosing in peace
	await sec(0.4)
	ok(has("toolbox"), "a tap leaves the toolbox open")
	await press(JOY_BUTTON_B)
	await sec(0.4)
	ok(free_hands(), "B puts it away")

func _drive() -> void:
	print("- in the seat")
	if game.g.cars.is_empty():
		_give("pico", 1.0)
		await sec(0.5)
	var car := first_car()
	if not car.car.known.checks.has("cabin"):
		car.car.known.checks.append("cabin")
	main.shop.magnet.on = false
	main.shop.bodywork.tool = ""
	if not await go_car(car, "cabin", Vector3(-1.45, 0, car.spots.eye.z + 0.25), Vector3(-0.35, 0.6, car.spots.eye.z)):
		return
	var d: Node = main.shop.driver
	if not await until(func() -> bool: return d.active and not main.shop.busy, "sitting in it", 20):
		return
	await sec(0.5)
	for i in 4:
		if not car.engine_on:
			await press(JOY_BUTTON_Y)
			await sec(3.5)
	ok(car.engine_on, "Y starts the engine")
	var idle: float = car.rpm
	stick(JOY_AXIS_TRIGGER_RIGHT, 1.0)
	await sec(1.2)
	ok(car.throttle > 0.9 and car.rpm > idle + 500.0, "the right trigger is the gas (%.0f to %.0f rpm)" % [idle, car.rpm])
	still()
	stick(JOY_AXIS_LEFT_X, 1.0)
	stick(JOY_AXIS_LEFT_Y, -0.9)
	await sec(1.0)
	ok(car.steer > 0.5 and car.throttle < 0.1, "the left stick steers and nothing else (%.2f, gas %.2f)" % [car.steer, car.throttle])
	still()
	await press(JOY_BUTTON_DPAD_RIGHT)
	await sec(0.3)
	var c := SeatControls.on(car)
	ok(c.wiping > 0, "D-pad right wipes")
	await press(JOY_BUTTON_A)
	await until(free_hands, "A gets out", 20)

func _engine() -> void:
	print("- a bolt")
	if game.g.cars.is_empty():
		_give("pico", 0.6)
		await sec(0.5)
	var car := first_car()
	if not car.car.known.checks.has("hood"):
		car.car.known.checks.append("hood")
	game.extra.toolbox = {"owned": MechTools.fresh(true).owned.duplicate(), "sets": MechTools.fresh(true).sets.duplicate(), "uses": {}}
	if not await go_car(car, "engine", before_the_engine(car), car.spots.engine):
		return
	var w: WorkMode = main.shop.repair.work
	if not await until(func() -> bool: return w.active, "leaning over the engine", 20):
		return
	await sec(1.2)
	await shot("pad_engine")
	var hit := ""
	var why := {"all": 0, "free": 0, "ahead": 0, "in the picture": 0, "seen": 0}
	for fid: String in w.asm.fasteners:
		why.all += 1
		if not w.asm.can_turn(fid).ok or w.asm.fs(fid).state != "ok" or Assembly.total(w.asm.fs(fid)) <= 0.0 or not MechTools.tool_data(w.best_tool(fid).tool).get("group", "") == "socket":
			continue
		why.free += 1
		var at: Vector3 = w.view.seat_of(fid).origin
		if w.camera.is_position_behind(at):
			continue
		why.ahead += 1
		var p := w.camera.unproject_position(at)
		if not Rect2(Vector2(200, 100), w.get_viewport().get_visible_rect().size - Vector2(400, 200)).has_point(p):
			continue
		why["in the picture"] += 1
		if w.view.pick(w.camera, p).id != fid:
			continue
		why.seen += 1
		var there := await point(w, p)
		if there and w.target.id == fid:
			hit = fid
			break
		if why.seen > 6:
			break
	ok(hit != "", "the right stick finds a bolt (%s, %s)" % [hit, why])
	if hit == "":
		return
	var best := w.best_tool(hit)
	print("    ", w.asm.fastener_name(hit), " wants ", best)
	for i in 40:
		if w.tool == best.tool:
			break
		await press(JOY_BUTTON_RIGHT_SHOULDER)
	for i in 30:
		if best.socket <= 0.0 or is_equal_approx(w.socket, best.socket):
			break
		await press(JOY_BUTTON_DPAD_RIGHT if w.socket < best.socket else JOY_BUTTON_DPAD_DOWN)
	ok(w.tool == best.tool and (best.socket <= 0.0 or is_equal_approx(w.socket, best.socket)), "RB and the D-pad choose %s %s" % [w.tool, w.socket])
	var s := w.asm.fs(hit)
	var was := Assembly.total(s)
	stick(JOY_AXIS_TRIGGER_RIGHT, 1.0)
	await sec(0.4)
	var t := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t < 15000 and Assembly.total(w.asm.fs(hit)) > 0.0:
		var a := w._round().normalized() if w._bolt else Vector2.RIGHT
		if keys:
			hover(w.cursor + a * 12.0, a * 12.0)
		else:
			stick(JOY_AXIS_RIGHT_X, a.x)
			stick(JOY_AXIS_RIGHT_Y, a.y)
		await get_tree().process_frame
	still()
	await sec(0.3)
	ok(Assembly.total(w.asm.fs(hit)) < was, "pushing the stick undoes it (%.2f to %.2f in %.1f s)" % [was, Assembly.total(w.asm.fs(hit)), (Time.get_ticks_msec() - t) / 1000.0])
	await shot("pad_bolt")
	await press(JOY_BUTTON_START)
	await until(free_hands, "Menu ends the work", 10)

## The mark moved by the right stick, as near to p as it gets.
func point(w: WorkMode, p: Vector2) -> bool:
	if keys:
		hover(p, p - w.cursor)
		await frames(3)
		return w.cursor.distance_to(p) < 5.0
	var t := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t < 6000:
		var d := p - w.cursor
		if d.length() < 10.0:
			still()
			await frames(3)
			return true
		var v := d.normalized() * clampf(0.27 + d.length() / 500.0, 0.0, 1.0)
		stick(JOY_AXIS_RIGHT_X, v.x)
		stick(JOY_AXIS_RIGHT_Y, v.y)
		await get_tree().process_frame
	still()
	return false

# ---------- things with their own hands ----------

var _held := {}

## The button of an action, held as far as `v`.
var _lost := {}

func hand(action: String, v: float) -> void:
	if is_equal_approx(_held.get(action, 0.0), v):
		return
	_held[action] = v
	match action:
		"use": stick(JOY_AXIS_TRIGGER_RIGHT, v)
		"alt": stick(JOY_AXIS_TRIGGER_LEFT, v)
		"interact": button(JOY_BUTTON_A, v > 0.5)

func hands_off() -> void:
	for a: String in ["use", "alt", "interact"]:
		hand(a, 0.0)

## Does what `next` asks for until `over` says so, or the time is up.
func follow(who: HandsOn, next: Callable, over: Callable, most: float) -> bool:
	var t := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t < most * 1000.0:
		if over.call():
			hands_off()
			still()
			return true
		var step: Dictionary = next.call()
		var there := true
		if step.has("at") and not who.camera.is_position_behind(step.at):
			var p := who.camera.unproject_position(step.at)
			var d: Vector2 = p - who.get("cursor")
			there = d.length() < 24.0 or step.get("drag", false) or step.get("sweep", false)
			if keys:
				if d.length() > 2.0:
					hover(p, (d * 0.25).limit_length(60.0))
			else:
				var v := Vector2.ZERO if d.length() < 9.0 else d.normalized() * clampf(0.27 + d.length() / 500.0, 0.0, 1.0)
				if step.get("sweep", false): # a person keeps moving
					v = Vector2.ZERO if d.length() < 2.0 else d.normalized() * clampf(0.34 + d.length() / 90.0, 0.0, 1.0)
				stick(JOY_AXIS_RIGHT_X, v.x)
				stick(JOY_AXIS_RIGHT_Y, v.y)
		var hold: Dictionary = step.get("hold", {})
		for a: String in ["use", "alt", "interact"]:
			var want: Variant = hold.get(a, false)
			if want is String:
				want = 1.0 if (Time.get_ticks_msec() - t) % 450 > 120 else 0.0
			_lost[a] = _lost.get(a, 0) + 1 if _held.get(a, 0.0) > 0.5 and not Input.is_action_pressed(a) else 0
			if _lost[a] > 5: # another window came to the front, and the engine let go of everything
				hand(a, 0.0)
				continue
			hand(a, float(want) if there else 0.0)
		if OS.has_environment("PAD_TRACE") and who is Lifting and Engine.get_process_frames() % 120 == 0:
			print("    ", ((Time.get_ticks_msec() - t) / 1000), " s ", (who as Lifting).corner, " ", step.get("prompt"), " ", (who as Lifting).state.to_dict(), " handle ", (who as Lifting)._handle)
		elif OS.has_environment("PAD_TRACE") and Engine.get_process_frames() % 60 == 0:
			print("    ", step.get("id"), " at ", who.camera.unproject_position(step.at) if step.has("at") else null, " behind " if step.has("at") and who.camera.is_position_behind(step.at) else "", who.get("cursor"), _held, " patience ", who.get("_patience"), " size ", get_tree().root.size, who.camera.get_viewport().get_visible_rect().size)
		await get_tree().process_frame
	hands_off()
	still()
	return false

## Opens the toolbox with a short press, turns its pages, and takes this.
func take(id: String) -> bool:
	await press(JOY_BUTTON_DPAD_UP)
	if not await until(func() -> bool: return has("toolbox"), "the toolbox", 5):
		return false
	await sec(0.4)
	var box: Control = main.stack.top()
	for page in 8:
		var tools: Array = box._wheel.tools
		var i := tools.find_custom(func(t: Dictionary) -> bool: return t.id == id)
		if i >= 0:
			var way_ := Vector2.from_angle(TAU * i / tools.size() - PI / 2)
			var at: Vector2 = box.get_viewport().get_final_transform() * (box._wheel.get_global_rect().get_center() + way_ * box._wheel.ring() * 0.8)
			if keys:
				move_mouse(at, way_ * 9.0)
				await frames(3)
				mouse(MOUSE_BUTTON_LEFT, true, at)
				await frames(2)
				mouse(MOUSE_BUTTON_LEFT, false, at)
			else:
				stick(JOY_AXIS_RIGHT_X, way_.x)
				stick(JOY_AXIS_RIGHT_Y, way_.y)
				await sec(0.2)
				still()
				await press(JOY_BUTTON_A)
			await sec(0.3)
			return true
		if keys:
			mouse(MOUSE_BUTTON_WHEEL_UP, true)
			await frames(2)
			mouse(MOUSE_BUTTON_WHEEL_UP, false)
		else:
			await press(JOY_BUTTON_RIGHT_SHOULDER)
		await sec(0.3)
	ok(false, "%s is somewhere in the toolbox" % id)
	await press(JOY_BUTTON_B)
	return false

func _equipped() -> Car:
	if game.g.cars.is_empty():
		_give("pico", 0.6)
		await sec(0.5)
	var car := first_car()
	for c: String in ["hood", "cabin", "wheels"]:
		if not car.car.known.checks.has(c):
			car.car.known.checks.append(c)
	var all := MechTools.fresh(true)
	game.extra.toolbox = {"owned": all.owned.duplicate(), "sets": all.sets.duplicate(), "uses": all.uses.duplicate()}
	for t: String in SimFaults.TOOLS:
		if not game.g.tools.has(t):
			game.g.tools.append(t)
	return car

func _jack() -> void:
	print("- the jack")
	var car: Car = await _equipped()
	await walk(car.to_global(Vector3(-1.7, 0, 0.0)), 0.4)
	var l: Lifting = main.shop.lifting
	for way_: String in ["up", "down"]:
		if not await take("lift:" + way_):
			return
		if not await until(func() -> bool: return l.doing != Lifting.Doing.NOTHING, "kneeling at the car to get it %s" % way_, 10):
			return
		await sec(1.2)
		if way_ == "up":
			await follow(l, l.next, func() -> bool: return l.state.jack_up > 0.1, 40)
			await shot("pad_jack")
		await follow(l, l.next, func() -> bool: return l.doing == Lifting.Doing.NOTHING, 150)
		ok((car.asm.state.get("raised", "") != "") == (way_ == "up") and l.doing == Lifting.Doing.NOTHING, "the car goes %s by the triggers and A (%s)" % [way_, l.state.stands])
		if not await until(free_hands, "hands free after the jack", 15):
			return

func _measure() -> void:
	print("- measuring")
	var car: Car = await _equipped()
	var m: Meters = main.shop.meters
	for k: String in ["multimeter", "compression", "stethoscope", "scanner", "ramps"]:
		await walk(car.to_global(Vector3(0.6, 0, -car.size.z * 0.5 - 0.8)), 0.4)
		if not await take("check:" + k):
			continue
		if not await until(func() -> bool: return m.job != null and m.job.ready, "getting at the car with the %s" % k, 15):
			await until(free_hands, "hands free", 15)
			continue
		var began := Time.get_ticks_msec()
		var done := false
		while m.job != null and Time.get_ticks_msec() - began < 120000 and not done:
			done = await follow(m, func() -> Dictionary: return m.job.next() if m.job else {}, func() -> bool: return m.job == null or m.job.done(), 20)
			await shot("pad_" + k)
		ok(done, "the %s by stick, triggers and A, in %.0f s" % [k, (Time.get_ticks_msec() - began) / 1000.0])
		if m.job != null:
			await sec(0.5)
			await press(JOY_BUTTON_START if keys else JOY_BUTTON_B)
		if asked() or not free_hands():
			await until(free_hands, "putting the %s away" % k, 20)
		ok(car.car.known.checks.has(k) == done, "and what it says is %s" % ("known" if done else "not known"))
