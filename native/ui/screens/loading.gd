extends Screen
## Between places and between days. Covers everything.
## data: title ("Day 13"), text (the news, or where you are going), progress (0..1, below zero when nobody knows)
## Call set_progress(k) while loading. No actions.

var _bar: Hud.Bar

func build() -> void:
	var bg := ColorRect.new()
	bg.color = Look.CARBON
	bg.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	add_child(bg)
	var c := Kit.col([Kit.text(data.get("title", ""), "Huge", null, true)], 0)
	if data.get("text", ""):
		c.add_child(Kit.text(data.text, "Lead", Look.SILVER, true))
	_bar = Hud.Bar.new()
	_bar.k = maxf(0, data.get("progress", -1.0))
	_bar.modulate.a = 1.0 if data.get("progress", -1.0) >= 0.0 else 0.0
	_bar.size_flags_horizontal = SIZE_SHRINK_BEGIN
	_bar.custom_minimum_size.x = 720
	Kit.add(c, [Look.S4, _bar])
	c.set_anchors_and_offsets_preset(PRESET_BOTTOM_LEFT)
	c.grow_vertical = GROW_DIRECTION_BEGIN
	c.offset_left = Look.S7
	c.offset_right = Look.S7 + minf(980, _width() - 192)
	c.offset_bottom = -Look.S7
	c.offset_top = -Look.S7
	add_child(c)

func set_progress(k: float) -> void:
	data.progress = k
	_bar.modulate.a = 1.0
	_bar.k = clampf(k, 0, 1)
	_bar.queue_redraw()

func back() -> void:
	pass

func entered() -> void:
	Kit.enter(get_child(1), Vector2.ZERO)
