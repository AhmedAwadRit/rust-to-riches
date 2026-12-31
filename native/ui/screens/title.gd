extends Screen
## The first screen. Shows the logo and "press any key" once, then the menu. The world behind it belongs to the game: keep the right two thirds clear.
## data: save {name, day, cash, cars} or missing, version, intro (true shows the opening)
## actions: continue, new_career, load_career, workshop, settings, credits, exit

const ART := "res://assets/ui/"

var _waiting := false
var _logo: Logo

## The logo as three pieces, so the bolt can be turned home.
class Logo extends Control:
	var turn := 0.0        ## degrees the bolt still has to go
	var shown := 1.0       ## how much of the words can be seen, from the left
	var letter := 1.0
	var bolt := 1.0
	var _r: Texture2D = load(ART + "logo_r.svg")
	var _w: Texture2D = load(ART + "logo_words.svg")
	func _init(h: float) -> void:
		custom_minimum_size = Vector2(h * _r.get_width() / _r.get_height(), h)
		mouse_filter = Control.MOUSE_FILTER_IGNORE
	func _draw() -> void:
		var h := custom_minimum_size.y
		var s := custom_minimum_size
		draw_texture_rect(_r, Rect2(Vector2.ZERO, s), false, Color(Look.IVORY, letter))
		if shown > 0.0:
			var ts := _w.get_size()
			var cut := 0.3 + 0.7 * shown
			draw_texture_rect_region(_w, Rect2(0, 0, s.x * cut, h), Rect2(0, 0, ts.x * cut, ts.y), Look.IVORY)
		var c := Vector2(458.0, 470.0) * h / 1498.0
		var p := PackedVector2Array()
		for i in 7:
			p.append(c + Vector2.from_angle(deg_to_rad(60.0 * i + turn)) * h * 200.0 / 1498.0)
		draw_colored_polygon(p.slice(0, 6), Color(Look.ORANGE, bolt))
		draw_polyline(p, Color(Look.ORANGE, bolt), 1.0, true)

func build() -> void:
	if data.get("intro", false):
		_opening()
	else:
		_menu()

func entered() -> void:
	pass

func _shade() -> ColorRect:
	# One flat strip under the words, so they read over any picture.
	var r := ColorRect.new()
	r.color = Color(Look.CARBON, 0.9)
	r.anchor_bottom = 1.0
	r.offset_right = minf(712, _width() * 0.47)
	r.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(r)
	return r

func _logo_height() -> float:
	return clampf(size.y * 0.193, 118, 208)

func _menu(moving := false) -> void:
	var shade := _shade()
	_logo = Logo.new(_logo_height())
	_logo.position = Vector2(Look.S7 if not tight() else Look.S6, minf(Look.S7, size.y * 0.075))
	add_child(_logo)
	var save: Dictionary = data.get("save", {})
	var note := ""
	if save:
		note = "%s, day %d, %s" % [save.name, save.day, Look.money(save.cash)]
	var m := GaugeMenu.make([
		{"id": "continue", "text": "Continue", "note": note, "disabled": save.is_empty()},
		{"id": "new_career", "text": "New career"},
		{"id": "load_career", "text": "Load career"},
		{"id": "workshop", "text": "Free workshop"},
		{"id": "settings", "text": "Settings", "gap": true},
		{"id": "credits", "text": "Credits"},
		{"id": "exit", "text": "Exit game"},
	], "Menu", clampf((size.y - _logo.position.y - _logo_height() - 100) / 690.0, 0.7, 1.0))
	m.position = Vector2(_logo.position.x, _logo.position.y + _logo_height() + size.y * 0.083)
	m.chosen.connect(func(id: String) -> void: do(id))
	add_child(m)
	var v := Kit.text("Version " + str(data.get("version", "")), "Small", Color(Look.SILVER, 0.85))
	v.set_anchors_and_offsets_preset(PRESET_BOTTOM_LEFT)
	v.grow_vertical = GROW_DIRECTION_BEGIN
	v.offset_left = _logo.position.x
	v.visible = size.y > 900
	v.offset_bottom = -Look.S3
	v.offset_top = -Look.S3 - 26
	add_child(v)
	if moving:
		Kit.enter(shade, Vector2(-80, 0), 0.0, 0.3)
		Kit.enter(m, Vector2(-24, 0), 0.12, 0.25)
		Kit.enter(v, Vector2.ZERO, 0.2, 0.3)

func _opening() -> void:
	_waiting = true
	var bg := ColorRect.new()
	bg.color = Look.CARBON
	bg.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	bg.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(bg)
	var h := 340.0 if not tight() else 250.0
	_logo = Logo.new(h)
	add_child(_logo)
	_logo.position = (get_viewport_rect().size - _logo.custom_minimum_size) * 0.5 - Vector2(0, 40)
	var t := Kit.text("Press any key", "Sub", Look.SILVER)
	t.set_anchors_and_offsets_preset(PRESET_CENTER_BOTTOM)
	t.grow_horizontal = GROW_DIRECTION_BOTH
	t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	t.offset_top = -130
	t.offset_bottom = -80
	add_child(t)
	if Look.still() or data.get("settled", false):
		return
	# The bolt is run down and tightened, and the name comes out from behind the letter.
	_logo.turn = -300.0
	_logo.shown = 0.0
	_logo.letter = 0.0
	t.modulate.a = 0.0
	var tw := create_tween().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tw.tween_method(func(v: float) -> void: _logo.letter = v; _logo.queue_redraw(), 0.0, 1.0, 0.35).set_delay(0.3)
	tw.tween_method(func(v: float) -> void: _logo.turn = v; _logo.queue_redraw(), -300.0, -52.0, 0.55).set_trans(Tween.TRANS_LINEAR)
	tw.tween_method(func(v: float) -> void: _logo.turn = v; _logo.queue_redraw(), -52.0, 0.0, 0.4)
	tw.parallel().tween_method(func(v: float) -> void: _logo.shown = v; _logo.queue_redraw(), 0.0, 1.0, 0.5)
	tw.tween_property(t, "modulate:a", 1.0, 0.3).set_delay(0.25)

func _input(e: InputEvent) -> void:
	if not _waiting or not is_visible_in_tree():
		return
	if (e is InputEventKey or e is InputEventMouseButton or e is InputEventJoypadButton) and e.pressed and not e.is_echo():
		get_viewport().set_input_as_handled()
		_waiting = false
		data.intro = false
		Look.sound("ui_confirm")
		_settle()

## Black lifts off the garage while the logo moves to its place above the menu.
func _settle() -> void:
	do("ready")
	if Look.still():
		rebuild()
		return
	var from := _logo.position
	var big := _logo.custom_minimum_size.y
	var bg: Control = get_child(0)
	for k in get_children():
		if k != bg:
			k.queue_free()
	_menu(true)
	var to := _logo.position
	var small := _logo_height()
	_logo.scale = Vector2.ONE * big / small
	_logo.position = from
	var t := create_tween().set_parallel().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
	t.tween_property(_logo, "position", to, 0.45)
	t.tween_property(_logo, "scale", Vector2.ONE, 0.45)
	t.tween_property(bg, "modulate:a", 0.0, 0.5)
	t.chain().tween_callback(bg.queue_free)
	_first.call_deferred()

## Once too often back out of the settings must not end the game. It only moves the light to where one can.
func back() -> void:
	for b: Control in find_children("*", "Button", true, false):
		if b.get_meta("key", "") == "exit":
			b.grab_focus()
