extends Screen
## The notebook: a page for every kind of car you have met, with the three things that always go wrong on it.
## data: pages [{model, name, make, kind, line (a dry remark), price (a good one), sold, best, habits [{name, how}], slots (3)}], model (open at this page), total (how many kinds there are)
## actions: back

var _at := 0

func open(d := {}) -> void:
	for i in d.get("pages", []).size():
		if d.pages[i].model == d.get("model", ""):
			_at = i
	super(d)

func build() -> void:
	var c := paper(1240, room(860))
	var pages: Array = data.get("pages", [])
	if pages.is_empty():
		Kit.add(c, [Kit.text("Notebook", "Head", Look.INK), Look.S2, Kit.empty("Empty pages", "Go and look at a car. Every kind you meet gets a page, and what you prove on one helps with the next.", true), Kit.grow(), Kit.row([Kit.button("Close", back, "PaperPlain", "", "back")])])
		return
	_at = clampi(_at, 0, pages.size() - 1)
	var index := Kit.col([], 2)
	for i in pages.size():
		var p: Dictionary = pages[i]
		var n: int = p.get("habits", []).size()
		var l := Kit.row([Kit.text(p.name, "Strong", Look.INK, true), Kit.text("%d of %d" % [n, p.get("slots", 3)], "FigureSmall", Look.INK_GREEN if n >= p.get("slots", 3) else Look.INK_SOFT)], 8)
		var b := Kit.line_button(l, _turn.bind(i), "page " + p.model, "PaperRow", i == _at)
		if i == _at:
			b.set_meta("first", true)
		b.focus_entered.connect(func() -> void:
			if i != _at:
				_turn(i))
		index.add_child(b)
	var left := Kit.col([Kit.text("Notebook", "Head", Look.INK), Kit.text("%d of %d kinds met" % [pages.size(), data.get("total", pages.size())], "Small", Look.INK_SOFT), Look.S1, Kit.scroll(index)], 4)
	left.size_flags_vertical = SIZE_EXPAND_FILL
	left.size_flags_stretch_ratio = 0.62
	var fold := Kit.rule(Look.INK_LINE)
	fold.size_flags_vertical = SIZE_EXPAND_FILL
	var page_box := _page(pages[_at])
	page_box.name = "Page"
	c.add_child(Kit.tall(Kit.row([left, fold, page_box], Look.S4)))
	c.add_child(Kit.row([Kit.button("Close", back, "PaperPlain", "", "back"), Kit.grow()]))

func _turn(i: int) -> void:
	_at = i
	Look.sound("ui_page")
	rebuild()

func _page(p: Dictionary) -> Control:
	var c := Kit.col([], Look.S1)
	Kit.add(c, [Kit.text("%s %s" % [p.get("make", ""), p.name], "Head", Look.INK, true), Kit.text(p.get("kind", "") + ("" if p.get("line", "") == "" else ". " + p.line), "Body", Look.INK_SOFT, true), Look.S1,
		Kit.pair("A good one is worth", Look.money(p.get("price", 0)), {"paper": true}),
		Kit.pair("You have sold", str(int(p.get("sold", 0))) if p.get("sold", 0) else "None yet", {"paper": true})])
	if p.get("sold", 0):
		c.add_child(Kit.pair("Your best one made" if p.get("best", 0) >= 0 else "Your best one lost", Look.money(absf(p.get("best", 0))), {"paper": true, "color": Look.INK_GREEN if p.get("best", 0) >= 0 else Look.INK_RED}))
	Kit.add(c, [Look.S2, Kit.text("What goes wrong on these", "Sub", Look.INK)])
	var h: Array = p.get("habits", [])
	for i in p.get("slots", 3):
		if i < h.size():
			c.add_child(Kit.state_line("proven", h[i].name, h[i].get("how", ""), true))
		else:
			c.add_child(Kit.state_line("suspected", "Not found yet", "Prove one of the usual faults on a %s and it is written here." % p.name if i == h.size() else "", true))
	if h.size() >= p.get("slots", 3):
		c.add_child(Kit.gap(Look.S1))
		c.add_child(Kit.text("You know this car. Every check on one takes a minute less.", "Body", Look.INK_GREEN, true))
	var out := Kit.wide(c)
	return out

func _unhandled_input(e: InputEvent) -> void:
	var n: int = data.get("pages", []).size()
	if n > 1 and not closing:
		var d := 1 if e.is_action_pressed("tool_next") or e.is_action_pressed("ui_page_down") else -1 if e.is_action_pressed("tool_prev") or e.is_action_pressed("ui_page_up") else 0
		if d:
			get_viewport().set_input_as_handled()
			_turn(posmod(_at + d, n))
			return
	super(e)
