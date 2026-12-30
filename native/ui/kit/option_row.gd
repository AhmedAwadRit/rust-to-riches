class_name OptionRow extends PanelContainer
## One setting on one line. Left and right change it, a click changes it, the mouse can drag a scale.
##   OptionRow.choice("Shadows", [["Off", 0], ["Low", 1]], value, on_change, about)
##   OptionRow.slider("Field of view", 50, 100, 1, value, on_change, about, func(v): return "%d°" % v)
##   OptionRow.toggle("Subtitles", value, on_change, about)

signal lit(row: OptionRow)

var about := ""
var _list: Array = []
var _at := 0
var _change: Callable
var _say: Callable
var _lo := 0.0
var _hi := 1.0
var _step := 0.1
var _v := 0.0
var _value: Label
var _name: Label
var _track: Track
var _arrows: Array[TextureRect] = []
var _no := false
var _held := 0.0
var _dir := 0

class Track extends Control:
	var k := 0.0
	var lit_up := false
	var marks := 10
	func _draw() -> void:
		var y := size.y * 0.5
		var on := Look.ORANGE if lit_up else Look.IVORY
		draw_rect(Rect2(0, y - 1, size.x, 2), Look.STEEL)
		for i in marks + 1:
			var x := roundf(lerpf(1, size.x - 1, i / float(marks)))
			var long := i % 5 == 0
			draw_rect(Rect2(x - 0.5, y + 6, 1, 8 if long else 5), Color(Look.SILVER, 0.8 if long else 0.5))
		var at := roundf(lerpf(1, size.x - 1, k))
		draw_rect(Rect2(0, y - 1.5, at, 3), on)
		draw_colored_polygon(PackedVector2Array([Vector2(at - 6, y - 14), Vector2(at + 6, y - 14), Vector2(at + 6, y - 4), Vector2(at, y + 6), Vector2(at - 6, y - 4)]), on)

static func _make(title: String, about_it: String, change: Callable) -> OptionRow:
	var r := OptionRow.new()
	r.about = about_it
	r._change = change
	r.set_meta("key", title)
	r.focus_mode = Control.FOCUS_ALL
	r.mouse_filter = Control.MOUSE_FILTER_STOP
	r.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	r._name = Kit.text(title, "Body")
	r._name.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	r._name.size_flags_stretch_ratio = 0.9
	r._name.clip_text = true
	r._name.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	r._style(false)
	r.mouse_entered.connect(func() -> void:
		if not r._no:
			r.grab_focus())
	r.focus_entered.connect(func() -> void:
		r._style(true)
		Look.sound("ui_move")
		r.lit.emit(r))
	r.focus_exited.connect(func() -> void: r._style(false))
	return r

static func choice(title: String, list: Array, value: Variant, change: Callable, about_it := "") -> OptionRow:
	var r := _make(title, about_it, change)
	r._list = list
	for i in list.size():
		if typeof(list[i][1]) == typeof(value) and list[i][1] == value or (value is float or value is int) and (list[i][1] is float or list[i][1] is int) and is_equal_approx(float(list[i][1]), float(value)):
			r._at = i
	r._value = Kit.text("", "Body")
	r._value.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	r._value.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	r._value.clip_text = true
	r._value.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	r._value.custom_minimum_size.x = 60
	for id in ["left", "right"]:
		r._arrows.append(Kit.icon(id, 20))
	r.add_child(Kit.row([r._name, Kit.wide(Kit.row([r._arrows[0], r._value, r._arrows[1]], Look.S1))], Look.S3))
	r._show()
	return r

static func toggle(title: String, value: bool, change: Callable, about_it := "") -> OptionRow:
	return choice(title, [["Off", false], ["On", true]], value, change, about_it)

static func slider(title: String, lo: float, hi: float, step: float, value: float, change: Callable, about_it := "", say := Callable()) -> OptionRow:
	var r := _make(title, about_it, change)
	r._lo = lo
	r._hi = hi
	r._step = step
	r._v = clampf(value, lo, hi)
	r._say = say
	r._track = Track.new()
	r._track.custom_minimum_size = Vector2(80, 34)
	r._track.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	r._track.mouse_filter = Control.MOUSE_FILTER_IGNORE
	r._value = Kit.text("", "Figure")
	r._value.custom_minimum_size.x = 84
	r._value.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	r.add_child(Kit.row([r._name, Kit.wide(Kit.row([r._track, r._value], Look.S1))], Look.S3))
	r._show()
	return r

func disable(why := "") -> OptionRow:
	_no = true
	focus_mode = FOCUS_NONE
	if why:
		about = why
	_style(false)
	return self

func _style(on: bool) -> void:
	add_theme_stylebox_override("panel", Look.flat(Look.GUNMETAL if on else Color(0, 0, 0, 0), 20, 11, Look.ORANGE if on else Color(0, 0, 0, 0)))
	if _name:
		_name.add_theme_color_override("font_color", Color(Look.SILVER, 0.6) if _no else Look.IVORY)
	if _value:
		_value.add_theme_color_override("font_color", Color(Look.SILVER, 0.6) if _no else Look.IVORY)
	for i in _arrows.size():
		var can := not _no and (_at > 0 if i == 0 else _at < _list.size() - 1)
		_arrows[i].self_modulate = (Look.ORANGE if on else Look.SILVER) if can else Color(Look.STEEL, 0.9)
	if _track:
		_track.lit_up = on
		_track.queue_redraw()

func _show() -> void:
	if _track:
		_track.k = inverse_lerp(_lo, _hi, _v)
		_value.text = str(_say.call(_v)) if _say.is_valid() else str(roundi(_v * 100)) + "%"
		_track.queue_redraw()
	else:
		_value.text = str(_list[_at][0]) if _list else ""
	_style(has_focus())

func _move(d: int, wrap := false) -> void:
	if _no:
		return
	if _track:
		_set_v(_v + _step * d)
		return
	var n := _at + d
	if wrap:
		n = posmod(n, _list.size())
	if n < 0 or n >= _list.size():
		return
	_at = n
	Look.sound("ui_select")
	_show()
	_change.call(_list[_at][1])

func _set_v(v: float) -> void:
	v = clampf(snappedf(v, _step), _lo, _hi)
	if is_equal_approx(v, _v):
		return
	_v = v
	_show()
	_change.call(_v)

func _gui_input(e: InputEvent) -> void:
	if _no:
		return
	if e.is_action_pressed("ui_left", true):
		_move(-1)
		accept_event()
	elif e.is_action_pressed("ui_right", true):
		_move(1)
		accept_event()
	elif e.is_action_pressed("ui_accept") and not _track:
		_move(1, true)
		accept_event()
	elif _track and (e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT and e.pressed or e is InputEventMouseMotion and e.button_mask & MOUSE_BUTTON_MASK_LEFT):
		var x: float = e.position.x - (_track.global_position.x - global_position.x)
		_set_v(lerpf(_lo, _hi, clampf(x / _track.size.x, 0, 1)))
		accept_event()
	elif not _track and e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT and e.pressed:
		var left: float = _arrows[0].global_position.x + 40 - global_position.x
		if e.position.x > _arrows[0].global_position.x - global_position.x - 20 and e.position.x < left:
			_move(-1)
		else:
			_move(1, true)
		accept_event()
