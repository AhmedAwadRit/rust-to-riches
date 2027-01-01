extends Screen
## The parts counter: pick what it needs, then how good it has to be.
## data: car, cash, systems [[id, name]], system (open at this one), parts [{id, name, system, state (proven, suspected, ""), note, fitted (one is waiting on the shelf), grades [{id (scrap, new, oem), name, price, risk, receipt (what a buyer pays back for it), note}]}], part (open at this one)
## actions: buy {part, grade}, back

var _system := ""
var _part := ""
var _right: VBoxContainer

func open(d := {}) -> void:
	_part = d.get("part", "")
	_system = d.get("system", "")
	super(d)

func _parts() -> Array:
	return data.get("parts", []).filter(func(p: Dictionary) -> bool: return _system == "" or p.system == _system)

func build() -> void:
	var c := page(0.94 if tight() else 0.76)
	var systems: Array = data.get("systems", [])
	if _system == "" and systems:
		_system = systems[0][0]
		for p: Dictionary in data.get("parts", []):
			if p.get("state", "") == "proven":
				_system = p.system
				break
		for p: Dictionary in data.get("parts", []): # somebody came for this one, from the engine
			if p.id == _part:
				_system = p.system
	Kit.add(c, [heading("Parts for the %s" % data.get("car", "car"))])
	if systems.size() > 1:
		var tabs := Tabs.make(systems, _system)
		tabs.picked.connect(func(id: String) -> void:
			_system = id
			_part = ""
			rebuild())
		tabs.add_theme_constant_override("separation", 26)
		c.add_child(tabs)
	var list := Kit.col([], 2)
	var here := _parts()
	if not here.any(func(p: Dictionary) -> bool: return p.id == _part):
		_part = here[0].id if here else ""
		for p: Dictionary in here:
			if p.get("state", "") == "proven":
				_part = p.id
				break
	for p: Dictionary in here:
		var s: String = p.get("state", "")
		var i := Kit.icon(Look.state_icon(s) if s else "minus", 24, Look.tone(s) if s else Color(Look.STEEL, 0.0))
		var b := Kit.line_button(Kit.row([i, Kit.text(p.name, "Body", null, true), Kit.text("On the shelf" if p.get("fitted", false) else "", "Small")], 12), func() -> void:
			var g := find_children("*", "Button", true, false).filter(func(x: Control) -> bool: return str(x.get_meta("key", "")).begins_with("buy ") and not x.disabled)
			if g:
				g[0].grab_focus(), "part " + p.id)
		if p.id == _part:
			b.set_meta("first", true)
		b.focus_entered.connect(func() -> void:
			if _part != p.id:
				_part = p.id
				_fill())
		list.add_child(b)
	_right = Kit.col([], Look.S2)
	if here.is_empty():
		list.add_child(Kit.text("Nothing for this one.", "Body", Look.SILVER))
	# The right side scrolls too: new text is very tall for one frame, and would push the list back up while you turn the wheel.
	c.add_child(Kit.tall(Kit.row([Kit.wide(Kit.scroll(list), 0.8), Kit.wide(Kit.scroll(_right))], Look.S4)))
	c.add_child(Kit.row([Kit.button("Back", back, "Plain", "", "back")]))
	_fill()

func _fill() -> void:
	for k in _right.get_children():
		_right.remove_child(k)
		k.queue_free()
	var p: Dictionary = {}
	for x: Dictionary in data.get("parts", []):
		if x.id == _part:
			p = x
	if p.is_empty():
		return
	Kit.add(_right, [Kit.col([Kit.text(p.name, "Sub", null, true), Kit.text(p.get("note", ""), "Small", null, true)], 2)])
	for g: Dictionary in p.get("grades", []):
		var short: float = g.price - data.get("cash", 0)
		var facts := Kit.col([Kit.text(g.name, "Strong", Look.SILVER if short > 0 else null, true), Kit.text(g.get("note", ""), "Small", null, true)], 2)
		if g.get("receipt", 0) >= 5:
			facts.add_child(Kit.text("Its receipt adds about %s when you sell." % Look.money(g.receipt), "Small", Look.GREEN, true))
		var nums := Kit.col([Kit.text(Look.money(g.price), "FigureLead", Look.SILVER if short > 0 else Look.IVORY), Kit.text("%s short" % Look.money(short) if short > 0 else "", "Small")], 0)
		nums.size_flags_horizontal = SIZE_SHRINK_END
		for l: Label in nums.get_children():
			l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		var b := Kit.line_button(Kit.pad(Kit.row([facts, nums], Look.S2), 0, 6, 0, 6), func() -> void:
			if short > 0:
				Look.sound("ui_refuse")
				do("refused", {})
			else:
				do("buy", {"part": p.id, "grade": g.id}), "buy " + g.id)
		_right.add_child(b)
	if not p.get("yourself", false):
		_right.add_child(Kit.text("Choose one to buy it. It goes on the shelf until you fit it.", "Small", null, true))
