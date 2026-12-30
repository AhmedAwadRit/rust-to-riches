class_name GaugeMenu extends VBoxContainer
## A menu that works like an instrument: a scale down the left side and a needle that travels to the line you are on.
## Items: {id, text, note?, disabled?, gap?}

signal chosen(id: String)

const INSET := 40

var style := "Menu"
var k := 1.0               ## below 1 when there is little height
var _needle := -1.0
var _target := -1.0

static func make(items: Array, type_style := "Menu", squeeze := 1.0) -> GaugeMenu:
	var m := GaugeMenu.new()
	m.k = squeeze
	m.style = type_style
	m.add_theme_constant_override("separation", 2)
	for it: Dictionary in items:
		if it.get("gap", false):
			m.add_child(Kit.gap(22 * squeeze))
		m._item(it)
	return m

func _item(it: Dictionary) -> void:
	var b := Button.new()
	b.text = it.text
	b.theme_type_variation = style
	b.alignment = HORIZONTAL_ALIGNMENT_LEFT
	if k < 1.0:
		b.add_theme_font_size_override("font_size", int(Look.theme().get_font_size("font_size", style) * k))
	b.set_meta("key", it.id)
	b.add_theme_stylebox_override("normal", _box())
	for s in ["hover", "pressed", "disabled", "focus"]:
		b.add_theme_stylebox_override(s, _box())
	b.size_flags_horizontal = SIZE_SHRINK_BEGIN
	Kit.follow(b)
	if it.get("disabled", false):
		Kit.off(b)
	b.pressed.connect(func() -> void:
		Look.sound("ui_confirm")
		chosen.emit(it.id))
	b.focus_entered.connect(_go.bind(b))
	add_child(b)
	if it.get("note", ""):
		var n := Kit.text(it.note, "Body", Look.SILVER)
		add_child(Kit.pad(n, INSET, 0, 0, int(14 * k)))

func _box() -> CutBox:
	return Look.flat(Color(0, 0, 0, 0), INSET, 2 if k > 0.95 else 0)

func _go(b: Control) -> void:
	await get_tree().process_frame
	if not is_instance_valid(b) or not b.is_inside_tree():
		return
	_target = b.position.y + b.size.y * 0.5
	if _needle < 0.0 or Look.still():
		_needle = _target
		queue_redraw()
		return
	var t := create_tween().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	t.tween_method(func(v: float) -> void:
		_needle = v
		queue_redraw(), _needle, _target, Look.NORMAL)

func _draw() -> void:
	var rows: Array[float] = []
	for k in get_children():
		if k is Button:
			rows.append(k.position.y + k.size.y * 0.5)
	if rows.is_empty():
		return
	# fine marks between the lines, a long one at each
	for i in rows.size():
		draw_rect(Rect2(0, rows[i] - 1, 14, 2), Color(Look.SILVER, 0.75))
		if i + 1 < rows.size():
			var n := maxi(2, roundi((rows[i + 1] - rows[i]) / 12.0))
			for j in range(1, n):
				draw_rect(Rect2(0, roundf(lerpf(rows[i], rows[i + 1], j / float(n))), 7, 1), Color(Look.SILVER, 0.42))
	if _needle >= 0.0:
		draw_colored_polygon(PackedVector2Array([Vector2(0, _needle - 3), Vector2(24, _needle - 1), Vector2(28, _needle), Vector2(24, _needle + 1), Vector2(0, _needle + 3)]), Look.ORANGE)
		draw_rect(Rect2(-6, _needle - 7, 6, 14), Look.ORANGE)
