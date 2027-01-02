extends Screen
## The free workshop: which car do you want to work on, and how bad may it be?
## data: cars [{id, name, kind, picture (path)}], states [[words, value]], state, here (you are in the workshop already)
## actions: take {model, state}, back

const ACROSS := 7

func build() -> void:
	var c := page(1.0)
	var low := size.y < 900
	c.add_child(heading("Which car do you want to work on?", "Click one and it stands in the garage. Every tool is there, and money for every part. Nothing is saved, so try whatever you like."))
	var state := OptionRow.choice("How much is wrong with it?", data.get("states", []), data.get("state", "small"), func(v: Variant) -> void: data.state = v)
	state.custom_minimum_size.x = minf(860.0, _width() - 2.0 * Look.S6)
	state.size_flags_horizontal = SIZE_SHRINK_BEGIN
	Kit.add(c, [Kit.gap(0 if low else Look.S1), state, Kit.gap(0 if low else Look.S1)])
	var wide := floorf((_width() - 2.0 * (Look.S6 if tight() else Look.S7) - (ACROSS - 1) * Look.S2) / ACROSS)
	var rows := Kit.col([], Look.S2)
	var lit: Array = []
	var line: HBoxContainer = null
	for i in data.get("cars", []).size():
		if i % ACROSS == 0:
			line = Kit.row([], Look.S2)
			rows.add_child(line)
			lit.append([])
		var b := _card(data.cars[i], wide, low)
		if i == 0:
			b.set_meta("first", true)
		line.add_child(b)
		lit[-1].append(b)
	c.add_child(Kit.scroll(rows))
	var away := Kit.button("Back", back, "Plain", "", "back")
	c.add_child(Kit.row([away]))
	Kit.arrows([[state]] + lit + [[away]])

func _card(car: Dictionary, wide: float, low: bool) -> Button:
	var inside := wide - 24.0
	var path: String = car.get("picture", "")
	var top: Control
	if path and ResourceLoader.exists(path):
		var t := TextureRect.new()
		t.texture = load(path)
		t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
		top = t
	else: # the one you do not choose
		var q := Kit.text("?", "Huge", Look.ORANGE)
		q.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		q.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		top = q
	top.custom_minimum_size = Vector2(inside, roundf(inside * 2.0 / 3.0))
	var kind := Kit.text(car.get("kind", ""), "Small", Look.SILVER, true)
	kind.visible = not low
	var b := Kit.line_button(Kit.col([top, Kit.text(car.name, "Strong", null, true), kind], 4), _take.bind(car.id), "car " + car.id)
	b.custom_minimum_size.x = wide
	b.size_flags_horizontal = SIZE_SHRINK_BEGIN
	for s: Node in b.get_children():
		if s is MarginContainer:
			for side: String in ["left", "right", "top", "bottom"]:
				(s as MarginContainer).add_theme_constant_override("margin_" + side, 12)
	return b

func _take(id: String) -> void:
	do("take", {"model": id, "state": data.get("state", "small")})
