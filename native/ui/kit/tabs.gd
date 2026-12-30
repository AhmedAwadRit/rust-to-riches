class_name Tabs extends HBoxContainer
## Words in a row, with a bar that slides under the one you are on. LB and RB, or Page Up and Page Down, move between them.

signal picked(id: String)

var now := ""
var _x := -1.0
var _w := 0.0
var _ids: Array = []

static func make(list: Array, current: String) -> Tabs:
	var t := Tabs.new()
	t.now = current
	t.add_theme_constant_override("separation", 36)
	for l: Array in list:
		t._ids.append(l[0])
		var b := Button.new()
		b.text = l[1]
		b.theme_type_variation = "Tab"
		b.focus_mode = Control.FOCUS_NONE
		b.toggle_mode = true
		b.button_pressed = l[0] == current
		b.set_meta("tab", l[0])
		b.pressed.connect(t.go.bind(l[0]))
		t.add_child(b)
	return t

func _ready() -> void:
	_place.call_deferred(false)
	resized.connect(_place.bind(false))

func go(id: String) -> void:
	if id == now:
		_mark()
		return
	now = id
	_mark()
	Look.sound("ui_select")
	_place(true)
	picked.emit(id)

func step(d: int) -> void:
	go(_ids[posmod(_ids.find(now) + d, _ids.size())])

func _mark() -> void:
	for b in get_children():
		if b is Button:
			b.set_pressed_no_signal(b.get_meta("tab") == now)

func _place(move := true) -> void:
	for b in get_children():
		if b is Button and b.get_meta("tab") == now:
			if not move or Look.still() or _x < 0.0:
				_x = b.position.x
				_w = b.size.x
				queue_redraw()
			else:
				var t := create_tween().set_parallel().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
				t.tween_method(func(v: float) -> void:
					_x = v
					queue_redraw(), _x, b.position.x, Look.NORMAL)
				t.tween_property(self, "_w", b.size.x, Look.NORMAL)

func _draw() -> void:
	draw_rect(Rect2(0, size.y - 1, size.x, 1), Look.STEEL)
	draw_rect(Rect2(_x, size.y - 4, _w, 4), Look.ORANGE)

func _unhandled_input(e: InputEvent) -> void:
	if not is_visible_in_tree():
		return
	var d := 0
	if e is InputEventJoypadButton and e.pressed:
		d = -1 if e.button_index == JOY_BUTTON_LEFT_SHOULDER else 1 if e.button_index == JOY_BUTTON_RIGHT_SHOULDER else 0
	elif e.is_action_pressed("ui_page_up"):
		d = -1
	elif e.is_action_pressed("ui_page_down"):
		d = 1
	if d:
		get_viewport().set_input_as_handled()
		step(d)
