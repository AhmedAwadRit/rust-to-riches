class_name KeyGlyph extends Control
## The key, mouse button or controller button of an action. Changes by itself when the player picks up the other device or rebinds.

const PAD := {JOY_BUTTON_A: "pad_a", JOY_BUTTON_B: "pad_b", JOY_BUTTON_X: "pad_x", JOY_BUTTON_Y: "pad_y", JOY_BUTTON_LEFT_SHOULDER: "pad_lb", JOY_BUTTON_RIGHT_SHOULDER: "pad_rb", JOY_BUTTON_START: "pad_menu",
	JOY_BUTTON_BACK: "pad_view", JOY_BUTTON_LEFT_STICK: "pad_ls", JOY_BUTTON_RIGHT_STICK: "pad_rs", JOY_BUTTON_DPAD_UP: "pad_up", JOY_BUTTON_DPAD_DOWN: "pad_down", JOY_BUTTON_DPAD_LEFT: "pad_left", JOY_BUTTON_DPAD_RIGHT: "pad_right"}
const AXIS := {JOY_AXIS_TRIGGER_LEFT: "pad_lt", JOY_AXIS_TRIGGER_RIGHT: "pad_rt", JOY_AXIS_LEFT_X: "pad_ls", JOY_AXIS_LEFT_Y: "pad_ls", JOY_AXIS_RIGHT_X: "pad_rs", JOY_AXIS_RIGHT_Y: "pad_rs"}
const MOUSE := {MOUSE_BUTTON_LEFT: "mouse_left", MOUSE_BUTTON_RIGHT: "mouse_right", MOUSE_BUTTON_MIDDLE: "mouse_middle", MOUSE_BUTTON_WHEEL_UP: "wheel_up", MOUSE_BUTTON_WHEEL_DOWN: "wheel_down"}
const SHORT := {"Escape": "Esc", "Control": "Ctrl", "Page Up": "PgUp", "Page Down": "PgDn", "Delete": "Del", "Backspace": "Back", "Kp Enter": "Enter", "Caps Lock": "Caps", "Quoteleft": "`"}

var action := ""
var px := 32.0
var paper := false
var dim := false
var hold := 0.0:           ## 0..1, fills while a key is held
	set(v):
		hold = v
		queue_redraw()
var _icon: Texture2D
var _word := ""
var _fixed: InputEvent
var _way := Vector2.ZERO    ## which way to push a stick

static func make(act: String, size_px := 32.0, on_paper := false) -> KeyGlyph:
	var g := KeyGlyph.new()
	g.action = act
	g.px = size_px
	g.paper = on_paper
	return g

static func for_event(e: InputEvent, size_px := 32.0) -> KeyGlyph:
	var g := KeyGlyph.new()
	g._fixed = e
	g.px = size_px
	return g

func _ready() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	size_flags_vertical = SIZE_SHRINK_CENTER
	var s := Look.settings()
	if s:
		s.device_changed.connect(func(_p: bool) -> void: update())
		s.changed.connect(func(a: String, _k: String) -> void:
			if a == "controls":
				update())
	update()

static func key_word(e: InputEventKey) -> String:
	var code := e.physical_keycode if e.physical_keycode else e.keycode
	if e.physical_keycode and DisplayServer.get_name() != "headless":
		code = DisplayServer.keyboard_get_keycode_from_physical(e.physical_keycode)
	var w := OS.get_keycode_string(code)
	return SHORT.get(w, w)

static func _key_of(a: String) -> String:
	for e: InputEvent in InputMap.action_get_events(a) if InputMap.has_action(a) else []:
		if e is InputEventKey:
			return key_word(e)
	return ""

func update() -> void:
	_icon = null
	_word = ""
	_way = Vector2.ZERO
	var pad := Look.on_pad()
	var all := action.split("+") # several that belong together, such as the four to move with: one wide key, or the stick with no direction
	var list: Array = [_fixed] if _fixed else (InputMap.action_get_events(all[0]) if InputMap.has_action(all[0]) else [])
	if action == "ui_accept" and not pad:
		_word = "Enter"
	elif action == "ui_cancel" and not pad:
		_word = "Esc"
	elif action == "ui_accept":
		_icon = Look.icon("pad_a")
	elif action == "ui_cancel":
		_icon = Look.icon("pad_b")
	else:
		for e: InputEvent in list:
			if (pad or _fixed) and e is InputEventJoypadButton:
				_icon = Look.icon(PAD.get(e.button_index, "controls"))
			elif (pad or _fixed) and e is InputEventJoypadMotion:
				_icon = Look.icon(AXIS.get(e.axis, "controls"))
				if e.axis < JOY_AXIS_TRIGGER_LEFT:
					_way = Vector2(signf(e.axis_value), 0) if e.axis in [JOY_AXIS_LEFT_X, JOY_AXIS_RIGHT_X] else Vector2(0, signf(e.axis_value))
			elif (not pad or _fixed) and e is InputEventKey:
				_word = key_word(e)
			elif (not pad or _fixed) and e is InputEventMouseButton:
				_icon = Look.icon(MOUSE.get(e.button_index, "mouse"))
			if _icon or _word:
				break
	if all.size() > 1:
		_way = Vector2.ZERO
		if _word:
			_word = " ".join(Array(all).map(func(a: String) -> String: return _key_of(a)))
	var w := px
	if _word:
		w = maxf(px, Look.font("heading").get_string_size(_word, HORIZONTAL_ALIGNMENT_LEFT, -1, int(px * 0.68)).x + px * 0.56)
	elif not _icon:
		w = 0.0
	elif _way:
		w += 18.0
	custom_minimum_size = Vector2(ceilf(w), px)
	queue_redraw()

func _draw() -> void:
	var c := (Look.INK if paper else Look.IVORY)
	if dim:
		c = Color(Look.SILVER, 0.7)
	var y := (size.y - px) * 0.5
	if _icon:
		draw_texture_rect(_icon, Rect2(0, y, px, px), false, c)
		if _way:
			var m := Vector2(px + 9, y + px * 0.5) + _way * 5
			var s := _way.orthogonal() * 6
			draw_colored_polygon(PackedVector2Array([m + _way * 3, m - _way * 6 + s, m - _way * 6 - s]), c)
	elif _word:
		# A key is the one thing in the interface with round corners, because keys have them.
		var b := StyleBoxFlat.new()
		b.bg_color = Color(0, 0, 0, 0)
		b.set_border_width_all(2)
		b.border_color = c
		b.set_corner_radius_all(4)
		b.anti_aliasing_size = 0.6
		if hold > 0.0:
			draw_rect(Rect2(2, y + 2 + (px - 4) * (1.0 - hold), size.x - 4, (px - 4) * hold), Color(Look.ORANGE, 0.95))
		draw_style_box(b, Rect2(0, y, size.x, px))
		var f := Look.font("heading")
		var fs := int(px * 0.68)
		var w := f.get_string_size(_word, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
		draw_string(f, Vector2((size.x - w) * 0.5, y + px * 0.5 + fs * 0.35), _word, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Look.CARBON if hold > 0.55 else c)
	if hold > 0.0 and _icon:
		draw_arc(Vector2(px, px) * 0.5 + Vector2(0, y), px * 0.62, -PI / 2, -PI / 2 + TAU * hold, 40, Look.ORANGE, 3.0, true)
