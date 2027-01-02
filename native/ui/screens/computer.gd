extends Screen
## The office computer, about 1994: eighty columns of letters on a paper-white tube, and a phone line.
## data: tab (ads, mail, orders, parts), day, clock ("9:30 am"), news, hours_left
##   photos (a Photos: its `shots` are {ad id: Texture2D}, filled while you look). Call photo_came(id) when one is there
##   ads [{id, title, miles, ask, seller, text, days (until the ad is gone), rico, hours (what going there costs), why (you cannot go)}]
##   auction {text, hours (0: you have been in already), why (you cannot go)}, only on the day of an auction
##   mail [{id, from, subject, text, kind (refund, info), refund}], orders (how many wait), orders_new, cash
## actions: visit {id}, auction, refund {id}, refuse {id}, orders, parts, upgrades, back

const BG := Color("15181a")
const FG := Color("dfe3dc")
const LOW := Color("9ba29b")
const COLS := 80

var tab := "ads"
var _fs := 22
var _pane: VBoxContainer
var _foot: Label
var _pick := {}

func open(d := {}) -> void:
	tab = d.get("tab", "ads")
	super(d)

func build() -> void:
	dim(0.78)
	var h := room(960)
	_fs = clampi(int(minf(h / 30.0, (_width() - 160) / (COLS * 0.6))), 19, 26)
	var w := COLS * _char() + 64
	var case := PanelContainer.new()
	var box := Look.flat(BG, 32, 24)
	case.add_theme_stylebox_override("panel", box)
	case.custom_minimum_size = Vector2(w, h)
	case.set_anchors_and_offsets_preset(PRESET_CENTER)
	case.grow_horizontal = GROW_DIRECTION_BOTH
	case.grow_vertical = GROW_DIRECTION_BOTH
	add_child(case)
	_lower(case)
	var c := Kit.col([], 0)
	c.size_flags_vertical = SIZE_EXPAND_FILL
	case.add_child(c)
	c.add_child(_bar(" Careen Free Ads" , "Day %d  %s " % [data.get("day", 1), data.get("clock", "")]))
	var menu := HBoxContainer.new()
	menu.add_theme_constant_override("separation", 0)
	var mail: int = data.get("mail", []).size()
	for m: Array in [["ads", "Cars for sale"], ["mail", "Messages (%d)" % mail], ["orders", "Orders (%d)" % data.get("orders", 0)], ["parts", "Parts by phone"], ["upgrades", "Tools and garage"]]:
		var b := _button(" %s " % m[1], func() -> void: _go(m[0]), "tab " + m[0])
		b.size_flags_horizontal = SIZE_SHRINK_BEGIN
		if m[0] == tab:
			b.add_theme_stylebox_override("normal", _under())
			b.set_meta("chosen", true)
		menu.add_child(b)
	Kit.add(c, [_line(""), menu, _rule()])
	var list := Kit.col([], 0)
	_pane = Kit.col([], 0)
	match tab:
		"ads": _ads(list)
		"mail": _mail(list)
		"orders": _elsewhere(list, "%s waiting for an answer." % Look.count(data.get("orders", 0), "person", "people") if data.get("orders", 0) else "Nobody has asked for a car.", "Read the orders", "orders")
		"upgrades": _elsewhere(list, "The tool man takes orders by phone. So does the landlord.", "See what they have", "upgrades")
		"parts": _elsewhere(list, "The parts counter answers the phone from eight to six.", "Call the parts counter", "parts")
	_pane.custom_minimum_size.y = _fs * 1.32 * 8
	var s := ScrollContainer.new()
	s.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	s.size_flags_vertical = SIZE_EXPAND_FILL
	s.follow_focus = true
	s.add_child(list)
	Kit.add(c, [s, _rule(), _pane])
	_foot = _line(str(data.get("news", "")), LOW, true)
	var quit := _button(" Switch off ", back, "back")
	quit.size_flags_horizontal = SIZE_SHRINK_END
	quit.size_flags_vertical = SIZE_SHRINK_END
	c.add_child(Kit.row([_foot, quit], _fs))

func _go(id: String) -> void:
	if id != tab:
		tab = id
		_pick = {}
		rebuild()
		_first.call_deferred("tab " + id)

func _char() -> float:
	return Look.font("figure").get_string_size("0".repeat(COLS), HORIZONTAL_ALIGNMENT_LEFT, -1, _fs).x / COLS

func _line(s: String, color := FG, wrap := false) -> Label:
	var l := Label.new()
	l.text = s
	l.add_theme_font_override("font", Look.font("figure"))
	l.add_theme_font_size_override("font_size", _fs)
	l.add_theme_color_override("font_color", color)
	l.add_theme_constant_override("line_spacing", 0)
	if wrap:
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.size_flags_horizontal = SIZE_EXPAND_FILL
		l.custom_minimum_size.x = 200
	return l

func _rule() -> Control:
	var r := Kit.rule(LOW)
	r.custom_minimum_size.y = 2
	var gap := int(_fs * 0.5)
	return Kit.pad(r, 0, gap, 0, gap)

func _bar(a: String, b: String) -> Control:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", Look.flat(FG, 0, 0))
	p.add_child(_line(a + " ".repeat(maxi(1, COLS - a.length() - b.length())) + b, BG))
	return p

func _under() -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = Color(0, 0, 0, 0)
	s.border_color = FG
	s.border_width_bottom = 2
	return s

## One line of the list. The lit one is printed the other way round, as these screens did.
func _button(s: String, act: Callable, key: String) -> Button:
	var b := Button.new()
	b.text = s
	b.alignment = HORIZONTAL_ALIGNMENT_LEFT
	b.set_meta("key", key)
	b.add_theme_font_override("font", Look.font("figure"))
	b.add_theme_font_size_override("font_size", _fs)
	for k: String in ["normal", "hover", "pressed", "focus", "disabled"]:
		var box := StyleBoxFlat.new()
		box.bg_color = FG if k in ["hover", "focus", "pressed"] else Color(0, 0, 0, 0)
		box.draw_center = k != "normal"
		b.add_theme_stylebox_override(k, box)
	for k: String in ["font_hover_color", "font_focus_color", "font_pressed_color", "font_hover_pressed_color"]:
		b.add_theme_color_override(k, BG)
	b.add_theme_color_override("font_color", FG)
	# The focus box is drawn over the text, so the text of a lit line is drawn again on top of it.
	b.draw.connect(func() -> void:
		if b.has_focus():
			b.draw_rect(Rect2(Vector2.ZERO, b.size), FG)
			var f := Look.font("figure")
			b.draw_string(f, Vector2(0, (b.size.y - f.get_height(_fs)) * 0.5 + f.get_ascent(_fs)), b.text, HORIZONTAL_ALIGNMENT_LEFT, -1, _fs, BG))
	b.add_theme_stylebox_override("focus", StyleBoxEmpty.new())
	Kit.follow(b)
	b.pressed.connect(func() -> void:
		Look.sound("ui_select")
		act.call())
	b.size_flags_horizontal = SIZE_EXPAND_FILL
	return b

static func fit(s: String, n: int, right := false) -> String:
	s = s if s.length() <= n else s.left(n - 1) + "."
	return s.lpad(n) if right else s.rpad(n)

## A list that is too long for one line ends after a whole name.
static func _brief(s: String, n: int) -> String:
	return s if s.length() <= n else s.left(s.rfind(",", n - 10)) + " and more."

func _ads(list: Control) -> void:
	var ads: Array = data.get("ads", [])
	list.add_child(_line("  " + fit("Car", 34) + fit("Miles", 12, true) + fit("Asking", 11, true) + "   " + fit("Seller", 18), LOW))
	var sale: Dictionary = data.get("auction", {}) if data.get("auction") else {}
	if sale:
		# The one line with a frame round it: it is only there today.
		var b := _button("  " + fit(_brief(sale.text, COLS - 4), COLS - 4), func() -> void:
			if sale.get("why", ""):
				Look.sound("ui_refuse")
				do("refused", {})
			else:
				do("auction"), "auction")
		var frame := StyleBoxFlat.new()
		frame.bg_color = Color(0, 0, 0, 0)
		frame.border_color = FG
		frame.set_border_width_all(2)
		b.add_theme_stylebox_override("normal", frame)
		b.set_meta("first", true)
		b.focus_entered.connect(_show_auction.bind(sale))
		var gap := Kit.gap(int(_fs * 0.6))
		list.add_child(b)
		list.add_child(gap)
		list.move_child(b, 0)
		list.move_child(gap, 1)
	for a: Dictionary in ads:
		var b := _button("  " + fit(a.title, 34) + fit(Look.number(a.miles), 12, true) + fit(Look.money(a.ask), 11, true) + "   " + fit(a.seller, 18), func() -> void:
			if a.get("why", ""):
				Look.sound("ui_refuse")
				do("refused", {"id": a.id})
			else:
				do("visit", {"id": a.id}), "ad " + a.id)
		if a == ads[0] and sale.is_empty():
			b.set_meta("first", true)
		b.focus_entered.connect(_show_ad.bind(a))
		list.add_child(b)
	if ads.is_empty():
		list.add_child(_line("\n  No cars today. The paper comes out every morning."))
	if sale:
		_show_auction(sale)
	elif ads:
		_show_ad(ads[0])

func _show_auction(a: Dictionary) -> void:
	_clear()
	_pane.add_child(_line(a.text, FG, true))
	_pane.add_child(_line(""))
	var key := "A" if Look.on_pad() else "Enter"
	_pane.add_child(_line(a.why if a.get("why", "") else "%s  Go to the auction. It takes %s." % [key, Look.hours(a.hours)] if a.get("hours", 0) else "%s  Go back to the auction." % key))

func _clear() -> void:
	for k in _pane.get_children():
		_pane.remove_child(k)
		k.queue_free()

## A picture has come through the phone line.
func photo_came(id: String) -> void:
	if tab == "ads" and _pick.get("id", "") == id and _pane:
		_photo(_pane.find_child("Photo", true, false), id, true)

func _photo(at: TextureRect, id: String, slowly := false) -> void:
	var t: Texture2D = data.photos.shots.get(id) if data.get("photos") else null
	if at == null or t == null:
		return
	at.texture = t
	var m := ShaderMaterial.new()
	m.shader = preload("res://ui/tube_photo.gdshader")
	at.material = m
	if slowly and not Look.still():
		m.set_shader_parameter("came", 0.0)
		create_tween().tween_property(m, "shader_parameter/came", 1.0, 0.7)

func _show_ad(a: Dictionary) -> void:
	_clear()
	_pick = a
	var text := Kit.col([], 0)
	text.size_flags_horizontal = SIZE_EXPAND_FILL
	if data.has("photos"):
		var h := _fs * 1.32 * 7.6
		var p := TextureRect.new()
		p.name = "Photo"
		p.custom_minimum_size = Vector2(h * 1.5, h)
		p.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		p.stretch_mode = TextureRect.STRETCH_SCALE
		p.size_flags_vertical = SIZE_SHRINK_BEGIN
		_photo(p, a.id)
		_pane.add_child(Kit.row([p, text], _fs))
	else:
		_pane.add_child(text)
	text.add_child(_line("%s, %s miles. %s." % [a.title, Look.number(a.miles), Look.money(a.ask)], FG, true))
	text.add_child(_line(a.get("text", ""), FG, true))
	text.add_child(_line("%s. %s" % [a.seller, "Across the road." if a.get("rico", false) else "In the paper for %s." % Look.count(int(a.get("days", 1)), "more day")], LOW, true))
	text.add_child(_line(""))
	text.add_child(_line(a.why if a.get("why", "") else "%s  Go and see it. It takes %s." % ["A" if Look.on_pad() else "Enter", Look.hours(a.get("hours", 2))]))

func _mail(list: Control) -> void:
	var mail: Array = data.get("mail", [])
	if mail.is_empty():
		list.add_child(_line("\n  No messages. Nobody is angry with you today."))
		return
	list.add_child(_line("  " + fit("From", 26) + fit("About", 50), LOW))
	for m: Dictionary in mail:
		var b := _button("  " + fit(m.from, 26) + fit(m.subject, 50), func() -> void:
			for x: Control in _pane.find_children("*", "Button", true, false):
				x.grab_focus()
				return, "mail " + m.id)
		if m == mail[0]:
			b.set_meta("first", true)
		b.focus_entered.connect(_show_mail.bind(m))
		list.add_child(b)
	_show_mail(mail[0])

func _show_mail(m: Dictionary) -> void:
	if _pick == m and _pane.get_child_count():
		return
	_pick = m
	_clear()
	_pane.add_child(_line(m.get("text", ""), FG, true))
	_pane.add_child(_line(""))
	if m.get("kind", "") == "refund":
		var r := HBoxContainer.new()
		var a := _button(" Give back %s " % Look.money(m.refund), do.bind("refund", {"id": m.id}), "refund " + m.id)
		var b := _button(" Refuse: sold as seen ", do.bind("refuse", {"id": m.id}), "refuse " + m.id)
		for x: Button in [a, b]:
			x.size_flags_horizontal = SIZE_SHRINK_BEGIN
			r.add_child(x)
		r.add_theme_constant_override("separation", int(_char() * 2))
		_pane.add_child(r)

func _elsewhere(list: Control, words: String, button: String, act: String) -> void:
	list.add_child(_line("\n  " + words + "\n"))
	var b := _button("  > " + button + " ", do.bind(act, {}), "go " + act)
	b.size_flags_horizontal = SIZE_SHRINK_BEGIN
	b.set_meta("first", true)
	list.add_child(b)

func _unhandled_input(e: InputEvent) -> void:
	var ids := ["ads", "mail", "orders", "parts", "upgrades"]
	var d := 1 if e.is_action_pressed("tool_next") or e.is_action_pressed("ui_page_down") else -1 if e.is_action_pressed("tool_prev") or e.is_action_pressed("ui_page_up") else 0
	if d and not closing:
		get_viewport().set_input_as_handled()
		_go(ids[posmod(ids.find(tab) + d, ids.size())])
		return
	super(e)
