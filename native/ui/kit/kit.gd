class_name Kit
## Short names for the pieces every screen is made of.

static func text(s: Variant, style := "Body", color: Variant = null, wrap := false) -> Label:
	var l := Label.new()
	l.text = str(s)
	l.theme_type_variation = style
	if color is Color:
		l.add_theme_color_override("font_color", color)
	if wrap:
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		l.custom_minimum_size.x = 120
	return l

## Words with keys in them: "Press {key:tool_wheel} and pick the ratchet". The lines are broken here, at `width`, so the height is known at once.
static func words(s: String, width: float, font_id := "text", px := Look.T_BODY, color := Look.IVORY, paper := false) -> VBoxContainer:
	var out := col([], 3)
	out.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	var f := Look.font(font_id)
	var wide := func(t: String) -> float: return f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
	var space: float = wide.call(" ")
	for para in s.split("\n"):
		var lines: Array = [[]]
		var used := 0.0
		for w in para.split(" ", false):
			var bits: Array = [] # a word may have a key in it, as in "{key:use}."
			var long := 0.0
			for b in w.replace("{key:", "\u0001{").replace("}", "\u0001").split("\u0001", false):
				if b.begins_with("{"):
					var g := KeyGlyph.make(b.substr(1), px * 1.3, paper)
					g.update()
					bits.append(g)
					long += g.custom_minimum_size.x
				else:
					bits.append(b)
					long += wide.call(b)
			if used > 0.0 and used + space + long > width:
				lines.append([])
				used = 0.0
			lines[-1].append(bits)
			used += long + (space if used > 0.0 else 0.0)
		for l: Array in lines:
			var r := row([], 0)
			var run := ""
			for i in l.size():
				for b: Variant in l[i]:
					if b is String:
						run += b
						continue
					if run:
						_run(r, run, font_id, px, color, space)
						run = ""
					r.add_child(b)
				run += " "
			_run(r, run.trim_suffix(" "), font_id, px, color, space)
			out.add_child(r)
	return out

static func _run(to: Control, s: String, font_id: String, px: int, color: Color, space: float) -> void:
	var t := s.strip_edges()
	if s.begins_with(" ") and to.get_child_count():
		to.add_child(gap(space))
	if t:
		var l := text(t, "Strong" if font_id == "strong" else "Body", color)
		l.add_theme_font_size_override("font_size", px)
		l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		to.add_child(l)
		if s.ends_with(" "):
			to.add_child(gap(space))

static func icon(id: String, px := 28, color := Look.IVORY) -> TextureRect:
	var t := TextureRect.new()
	t.texture = Look.icon(id)
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.custom_minimum_size = Vector2(px, px)
	t.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	t.self_modulate = color
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return t

static func add(to: Node, kids: Array) -> Node:
	for k: Variant in kids:
		if k is Array:
			add(to, k)
		elif k is Node:
			to.add_child(k)
		elif k is int or k is float:
			to.add_child(gap(k))
		elif k is String and k != "":
			to.add_child(text(k, "Body", null, to is VBoxContainer))
	return to

static func row(kids: Array = [], gap_px := Look.S2) -> HBoxContainer:
	var b := HBoxContainer.new()
	b.add_theme_constant_override("separation", gap_px)
	b.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add(b, kids)
	return b

static func col(kids: Array = [], gap_px := Look.S1) -> VBoxContainer:
	var b := VBoxContainer.new()
	b.add_theme_constant_override("separation", gap_px)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add(b, kids)
	return b

static func gap(px: float) -> Control:
	var c := Control.new()
	c.custom_minimum_size = Vector2(px, px)
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return c

static func grow(ratio := 1.0) -> Control:
	var c := Control.new()
	c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	c.size_flags_vertical = Control.SIZE_EXPAND_FILL
	c.size_flags_stretch_ratio = ratio
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return c

static func rule(color := Look.STEEL) -> ColorRect:
	var r := ColorRect.new()
	r.color = color
	r.custom_minimum_size = Vector2(1, 1)
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return r

static func pad(kid: Control, l := 0, t := 0, r := 0, b := 0) -> MarginContainer:
	var m := MarginContainer.new()
	for d: Array in [["left", l], ["top", t], ["right", r], ["bottom", b]]:
		m.add_theme_constant_override("margin_" + d[0], d[1])
	m.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	m.size_flags_vertical = kid.size_flags_vertical
	m.mouse_filter = Control.MOUSE_FILTER_IGNORE
	m.add_child(kid)
	return m

static func plate(kid: Control, color := Look.CARBON, cut := 0.0, h := 24.0, v := 16.0) -> PanelContainer:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", Look.cut(color, h, v, cut) if cut > 0.0 else Look.flat(color, h, v))
	p.add_child(kid)
	return p

static func wide(c: Control, ratio := 1.0) -> Control:
	c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	c.size_flags_stretch_ratio = ratio
	return c

static func tall(c: Control) -> Control:
	c.size_flags_vertical = Control.SIZE_EXPAND_FILL
	return c

static func minw(c: Control, w: float) -> Control:
	c.custom_minimum_size.x = w
	return c

## Moves focus with the pointer, so one thing is lit at a time whether you use a mouse, keys or a controller.
static func follow(b: Control, sounds := true) -> void:
	b.focus_mode = Control.FOCUS_ALL
	b.mouse_entered.connect(func() -> void:
		if b.is_visible_in_tree() and not (b is BaseButton and b.disabled):
			b.grab_focus())
	if sounds:
		b.focus_entered.connect(func() -> void: Look.sound("ui_move"))

static func button(words: String, act: Callable, kind := "Plain", icon_id := "", key := "") -> Button:
	var b := Button.new()
	b.text = words
	b.theme_type_variation = kind
	b.set_meta("key", key if key else words)
	if icon_id:
		b.icon = Look.icon(icon_id)
	follow(b)
	b.pressed.connect(func() -> void:
		Look.sound("ui_confirm" if kind.ends_with("Go") else "ui_select")
		act.call())
	b.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	return b

static func off(b: BaseButton, no := true) -> BaseButton:
	b.disabled = no
	b.focus_mode = Control.FOCUS_NONE if no else Control.FOCUS_ALL
	return b

## Says where the arrows go when the places on screen do not say it clearly: left and right along each row, up and down between rows.
static func arrows(rows: Array) -> void:
	var lit: Array = rows.map(func(r: Array) -> Array: return r.filter(func(c: Control) -> bool: return c.focus_mode == Control.FOCUS_ALL)).filter(func(r: Array) -> bool: return not r.is_empty())
	for i in lit.size():
		var r: Array = lit[i]
		for j in r.size():
			var c: Control = r[j]
			c.focus_neighbor_left = c.get_path_to(r[maxi(j - 1, 0)])
			c.focus_neighbor_right = c.get_path_to(r[mini(j + 1, r.size() - 1)])
			c.focus_neighbor_top = c.get_path_to(lit[i - 1][mini(j, lit[i - 1].size() - 1)] if i > 0 else c)
			c.focus_neighbor_bottom = c.get_path_to(lit[i + 1][mini(j, lit[i + 1].size() - 1)] if i < lit.size() - 1 else c)

## A button that holds other nodes instead of a line of text.
static func line_button(kids: Control, act: Callable, key: String, kind := "Row", selected := false) -> Button:
	var b := Button.new()
	b.theme_type_variation = kind
	b.set_meta("key", key)
	if selected:
		b.set_meta("chosen", true)
		var box: CutBox = _theme_box("pressed", kind).duplicate()
		b.add_theme_stylebox_override("normal", box)
	follow(b)
	b.pressed.connect(func() -> void:
		Look.sound("ui_select")
		act.call())
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var m := MarginContainer.new()
	m.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var s := _theme_box("normal", kind)
	m.add_theme_constant_override("margin_left", int(s.content_margin_left))
	m.add_theme_constant_override("margin_right", int(s.content_margin_right))
	m.add_theme_constant_override("margin_top", int(s.content_margin_top))
	m.add_theme_constant_override("margin_bottom", int(s.content_margin_bottom))
	m.set_anchors_preset(Control.PRESET_FULL_RECT)
	m.add_child(kids)
	b.add_child(m)
	quiet(kids)
	m.minimum_size_changed.connect(func() -> void: b.custom_minimum_size.y = m.get_combined_minimum_size().y)
	b.custom_minimum_size.y = m.get_combined_minimum_size().y
	return b

static func _theme_box(s: String, kind: String) -> StyleBox:
	return Look.theme().get_stylebox(s, kind)

## Lets clicks through everything inside a button.
static func quiet(n: Node) -> void:
	if n is Control:
		n.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for k in n.get_children():
		quiet(k)

## "Sells for, sorted      $3,150"
static func pair(name: String, value: String, o := {}) -> HBoxContainer:
	var paper: bool = o.get("paper", false)
	var strong: bool = o.get("strong", false)
	var l := text(name, "Strong" if strong else "Body", o.get("name_color", (Look.INK if strong else Look.INK_SOFT) if paper else (Look.IVORY if strong else Look.SILVER)), true)
	var v := text(value, "Figure", o.get("color", Look.INK if paper else Look.IVORY))
	v.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	return row([l, v], Look.S3)

## Words with the state's sign in front of them.
static func state_line(state: String, title: String, detail := "", paper := false, right: Control = null) -> HBoxContainer:
	var c := col([text(title, "Strong", Look.INK if paper else Look.IVORY, true)], 2)
	if detail:
		c.add_child(text(detail, "Small", Look.INK_SOFT if paper else Look.SILVER, true))
	var i := icon(Look.state_icon(state), 26, Look.tone(state, paper))
	i.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	var r := row([pad(i, 0, 2), c], Look.S2)
	r.get_child(0).size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	if right:
		right.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
		r.add_child(right)
	return r

static func photos(before: Texture2D, after: Texture2D, tall: float, words: Array = ["As you found it", "As it left"]) -> HBoxContainer:
	var r := row([], Look.S2)
	for x: Array in [[before, words[0]], [after, words[1]]]:
		if x[0] == null:
			continue
		var t := TextureRect.new()
		t.texture = x[0]
		t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
		t.custom_minimum_size = Vector2(tall * 1.2, tall)
		r.add_child(wide(col([wide(t), text(x[1], "Small", Look.INK_SOFT, true)], 4)))
	return r

static func scroll(kid: Control) -> ScrollContainer:
	var s := ScrollContainer.new()
	s.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	s.size_flags_vertical = Control.SIZE_EXPAND_FILL
	s.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	s.follow_focus = true
	s.scroll_deadzone = 8
	s.add_child(pad(kid, 0, 0, Look.S2, 0))
	return s

## [["ui_accept", "Select"], ["cancel", "Back"]]
static func hints(list: Array, paper := false) -> HBoxContainer:
	var r := row([], Look.S4)
	for h: Array in list:
		r.add_child(row([KeyGlyph.make(h[0], 30, paper), text(h[1], "Small", Look.INK_SOFT if paper else Look.SILVER)], 10))
	return r

static func empty(words: String, more := "", paper := false) -> VBoxContainer:
	return col([text(words, "Sub", Look.INK if paper else Look.IVORY, true), text(more, "Body", Look.INK_SOFT if paper else Look.SILVER, true)] if more else [text(words, "Sub", Look.INK if paper else Look.IVORY, true)], Look.S1)

## Fades and slides something in, from the side it belongs to.
static func enter(c: CanvasItem, from := Vector2(-24, 0), wait := 0.0, sec := Look.NORMAL) -> void:
	if Look.still():
		return
	c.modulate.a = 0.0
	var t := c.create_tween().set_parallel().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	t.tween_property(c, "modulate:a", 1.0, sec).set_delay(wait)
	if c is Control and from != Vector2.ZERO:
		var c2: Control = c
		if c2.get_parent() is Container:
			(func() -> void:
				if is_instance_valid(c2):
					var at := c2.position
					c2.position = at + from
					c2.create_tween().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT).tween_property(c2, "position", at, sec).set_delay(wait)).call_deferred()
			return
		# Never `position` here: that writes the size of this moment into the offsets, and a panel whose labels
		# have not wrapped yet stays far too tall for good.
		var o := [c2.offset_left, c2.offset_top, c2.offset_right, c2.offset_bottom]
		var move := func(k: float) -> void:
			c2.offset_left = o[0] + from.x * k
			c2.offset_top = o[1] + from.y * k
			c2.offset_right = o[2] + from.x * k
			c2.offset_bottom = o[3] + from.y * k
		move.call(1.0)
		c2.create_tween().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT).tween_method(move, 1.0, 0.0, sec).set_delay(wait)
