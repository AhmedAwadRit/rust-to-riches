class_name Screen extends Control
## A screen shows what it is given and says what the player chose. It never touches the rules or the save.
##   open(data)     fill it and bring it in
##   refresh(data)  the same screen with newer facts; the place you were stays lit
##   close()        take it away
## Everything the player does comes out of one signal.

signal action(id: String, data: Dictionary)
signal closed

const HEAD := 68.0      ## this much at the top stays free: there the HUD shows your money and what to do next, over every screen

var see_through := false ## the game goes on behind it, and the HUD stays as it is
var data := {}
var closing := false
var _rebuild := false
var _wide := 0.0

## Overridden by each screen: build the nodes from `data`.
func build() -> void:
	pass

func open(d := {}) -> void:
	data = d.duplicate(true)
	theme = Look.theme()
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_PASS
	_wide = _width()
	build()
	entered()
	_first.call_deferred()
	resized.connect(_on_resized)

func refresh(d := {}) -> void:
	data.merge(d.duplicate(true), true)
	rebuild()

func rebuild() -> void:
	var f := get_viewport().gui_get_focus_owner() if is_inside_tree() else null
	var key: String = f.get_meta("key", "") if f and is_ancestor_of(f) else ""
	var at := _scroll_place()
	for k in get_children():
		remove_child(k)
		k.queue_free()
	build()
	_first.call_deferred(key, at)

func close() -> void:
	if closing:
		return
	closing = true
	mouse_filter = MOUSE_FILTER_IGNORE
	var lit := get_viewport().gui_get_focus_owner() if is_inside_tree() else null
	if lit and is_ancestor_of(lit): # while it fades, Tab would still go from button to button here instead of opening the toolbox
		lit.release_focus()
	if not see_through and not Look.still() and is_inside_tree():
		var t := create_tween()
		t.tween_property(self, "modulate:a", 0.0, Look.FAST)
		await t.finished
	closed.emit()
	queue_free()

## What Escape or B does. Screens that must be answered override this.
func back() -> void:
	do("back")

func do(id: String, d := {}) -> void:
	if not closing:
		action.emit(id, d)

## How the screen comes in. Overridden where something else explains it better.
func entered() -> void:
	for k in get_children():
		if k is Control:
			Kit.enter(k, k.get_meta("from", Vector2.ZERO))

func _unhandled_input(e: InputEvent) -> void:
	if closing or not is_visible_in_tree():
		return
	if e.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		Look.sound("ui_back")
		back()
		return
	# Up and down arrive here only when there is nothing further to light in that direction. Then they turn the page.
	for a: Array in [["ui_down", 90.0], ["ui_up", -90.0], ["ui_page_down", 500.0], ["ui_page_up", -500.0]]:
		if e.is_action_pressed(a[0], true) and read_on(a[1]):
			get_viewport().set_input_as_handled()
			return

func _process(dt: float) -> void:
	var s := Look.settings()
	var y: float = s.stick(JOY_AXIS_RIGHT_X, JOY_AXIS_RIGHT_Y).y if s and s.has_method("stick") else 0.0
	if absf(y) > 0.25 and not closing and is_visible_in_tree():
		read_on(y * 1100.0 * dt)

## Moves text that is longer than its place. A list follows the light by itself, so it only moves here if there is more to read below the last thing to light.
func read_on(by: float) -> bool:
	var moved := false
	for s: ScrollContainer in find_children("*", "ScrollContainer", true, false):
		var bar := s.get_v_scroll_bar()
		if not s.is_visible_in_tree() or bar.max_value <= bar.page:
			continue
		var lights := s.find_children("*", "Control", true, false).filter(func(c: Control) -> bool: return c.focus_mode == FOCUS_ALL and c.has_meta("key"))
		var end: float = s.global_position.y - bar.value + bar.max_value
		if lights.any(func(c: Control) -> bool: return end - c.get_global_rect().end.y < 40.0):
			continue
		var was := bar.value
		bar.value += by
		moved = moved or bar.value != was
	return moved

func _on_resized() -> void:
	# Containers do most of it. Rebuild only when the layout itself should change.
	if absf(_width() - _wide) > 40.0:
		_wide = _width()
		if not _rebuild:
			_rebuild = true
			(func() -> void:
				_rebuild = false
				if not closing:
					rebuild()).call_deferred()

func _width() -> float:
	return size.x if size.x > 0 else 1920.0

func _scroll_place() -> int:
	for s: ScrollContainer in find_children("*", "ScrollContainer", true, false):
		return s.scroll_vertical
	return 0

## Lights the thing that was lit before, or the first one that can be used.
func _first(key := "", at := 0) -> void:
	if not is_inside_tree():
		return
	if at > 0:
		for s: ScrollContainer in find_children("*", "ScrollContainer", true, false):
			s.scroll_vertical = at
			break
	var best: Control = null
	for c: Control in find_children("*", "Control", true, false):
		if c.focus_mode != FOCUS_ALL or not c.is_visible_in_tree() or not c.has_meta("key"):
			continue
		if key and c.get_meta("key") == key:
			best = c
			break
		if best == null or (c.get_meta("first", false) and not best.get_meta("first", false)):
			best = c
	if best:
		best.grab_focus()

# ---------- frames ----------

## True when there is little room: a small window or a large interface scale.
func tight() -> bool:
	return _width() < 1560.0

## A solid page from the left or right edge. The world stays visible beside it. Returns the column to fill.
func page(share := 0.62, right := false, color := Look.CARBON) -> VBoxContainer:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", Look.flat(Color(color, 0.96), 0, 0))
	p.anchor_bottom = 1.0
	p.anchor_left = 1.0 - share if right else 0.0
	p.anchor_right = 1.0 if right else share
	p.set_meta("from", Vector2(32 if right else -32, 0))
	add_child(p)
	var c := Kit.col([], Look.S2)
	c.size_flags_vertical = SIZE_EXPAND_FILL
	var t := tight()
	var edge := Look.S6 if t else Look.S7
	p.add_child(Kit.pad(c, edge if not right else Look.S6 - (16 if t else 0), int(HEAD) + (4 if t else 12), edge if right else Look.S6 - (16 if t else 0), Look.S3 if t else Look.S4))
	return c

## Title, one line under it, and room for something at the right end.
func heading(title: String, line := "", right: Control = null) -> Control:
	var c := Kit.col([Kit.text(title, "Title", null, true)], 4)
	if line:
		c.add_child(Kit.text(line, "Body", Look.SILVER, true))
	if right == null:
		return c
	right.size_flags_vertical = SIZE_SHRINK_BEGIN
	if right is Label:
		# A number at the right end stands on the same line as the title.
		var up := func(style: String) -> float: return Look.theme().get_font("font", style).get_ascent(Look.theme().get_font_size("font_size", style))
		right = Kit.pad(right, 0, int(up.call("Title") - up.call(right.theme_type_variation)))
		right.size_flags_horizontal = SIZE_SHRINK_END
	return Kit.row([c, right], Look.S4)

## A sheet of paper lying in front of the world.
func paper(w: float, h := 0.0, at := Vector2(0.5, 0.5)) -> VBoxContainer:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", Look.flat(Look.PAPER, 0, 0))
	w = minf(w, _width() - 48)
	p.custom_minimum_size = Vector2(w, h)
	p.anchor_left = at.x
	p.anchor_right = at.x
	p.anchor_top = at.y
	p.anchor_bottom = at.y
	p.grow_horizontal = GROW_DIRECTION_BOTH if at.x == 0.5 else (GROW_DIRECTION_BEGIN if at.x > 0.5 else GROW_DIRECTION_END)
	p.grow_vertical = GROW_DIRECTION_BOTH if at.y == 0.5 else (GROW_DIRECTION_BEGIN if at.y > 0.5 else GROW_DIRECTION_END)
	p.set_meta("from", Vector2(0, 28))
	add_child(p)
	_lower(p)
	var c := Kit.col([], Look.S2)
	c.size_flags_vertical = SIZE_EXPAND_FILL
	p.add_child(Kit.pad(c, Look.S5, Look.S4 + 8, Look.S5, Look.S4))
	return c

## Darkens the world, for the moments that must be answered.
func dim(a := 0.6) -> ColorRect:
	var r := ColorRect.new()
	r.color = Color(Look.CARBON, a)
	r.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	r.mouse_filter = MOUSE_FILTER_STOP
	add_child(r)
	return r

## A strip along the bottom, for talking to people. They stay in view above it.
func band() -> VBoxContainer:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", Look.flat(Color(Look.CARBON, 0.95), 0, 0))
	p.anchor_right = 1.0
	p.anchor_top = 1.0
	p.anchor_bottom = 1.0
	p.grow_vertical = GROW_DIRECTION_BEGIN
	p.set_meta("from", Vector2(0, 28))
	add_child(p)
	var c := Kit.col([], Look.S2)
	var edge := int(maxf(Look.S5 if tight() else Look.S7, (_width() - 2200) * 0.5))
	p.add_child(Kit.pad(c, edge, Look.S3, edge, Look.S3 if tight() else Look.S4))
	return c

## The height a sheet or window can have here, below the strip at the top.
func room(most: float) -> float:
	return minf(most, (size.y if size.y > 0 else 1080.0) - HEAD - 24.0)

## Something of any length: as tall as it is, and it scrolls when the screen has less room. `rest` is what the page needs besides.
func fitted(kid: Control, rest: float) -> ScrollContainer:
	var s := Kit.scroll(kid)
	var fit := func() -> void: s.custom_minimum_size.y = minf(kid.get_combined_minimum_size().y, room(4000.0) - rest)
	kid.minimum_size_changed.connect(fit)
	fit.call()
	return s

## In the middle of what is left under the strip at the top.
func _lower(p: Control) -> void:
	p.offset_top += (HEAD - 24.0) * 0.5
	p.offset_bottom += (HEAD - 24.0) * 0.5
