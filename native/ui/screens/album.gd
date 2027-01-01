extends Screen
## The cars you have sold, with a picture of how each one came and how it went.
## data: pages [{n, name, day, had (days it was yours), buyer, price, spent, profit, before, after}] the newest first
## actions: back

var _at := 0

func build() -> void:
	var c := paper(1240, room(860))
	var pages: Array = data.get("pages", [])
	if pages.is_empty():
		Kit.add(c, [Kit.text("Cars you have sold", "Head", Look.INK), Look.S2, Kit.empty("Nothing on the board yet", "Sell a car and its picture hangs here: how you found it, and how it left.", true), Kit.grow(), Kit.row([Kit.button("Close", back, "PaperPlain", "", "back")])])
		return
	_at = clampi(_at, 0, pages.size() - 1)
	var index := Kit.col([], 2)
	var all := 0.0
	for i in pages.size():
		var p: Dictionary = pages[i]
		all += p.profit
		var l := Kit.row([Kit.text(p.name, "Strong", Look.INK, true), Kit.text(Look.money(p.profit, true), "FigureSmall", Look.INK_GREEN if p.profit >= 0 else Look.INK_RED)], 8)
		var b := Kit.line_button(l, _turn.bind(i), "car %d" % p.n, "PaperRow", i == _at)
		if i == _at:
			b.set_meta("first", true)
		b.focus_entered.connect(func() -> void:
			if i != _at:
				_turn(i))
		index.add_child(b)
	var left := Kit.col([Kit.text("Cars you have sold", "Head", Look.INK, true), Kit.text("%s, %s in all" % [Look.count(pages.size(), "car"), Look.money(all, true)], "Small", Look.INK_SOFT), Look.S1, Kit.scroll(index)], 4)
	left.size_flags_vertical = SIZE_EXPAND_FILL
	left.size_flags_stretch_ratio = 0.5
	var fold := Kit.rule(Look.INK_LINE)
	fold.size_flags_vertical = SIZE_EXPAND_FILL
	c.add_child(Kit.tall(Kit.row([left, fold, Kit.wide(Kit.scroll(_page(pages[_at])))], Look.S4)))
	c.add_child(Kit.row([Kit.button("Close", back, "PaperPlain", "", "back"), Kit.grow()]))

func _turn(i: int) -> void:
	_at = i
	Look.sound("ui_page")
	rebuild()

func _page(p: Dictionary) -> Control:
	var c := Kit.col([Kit.text(p.name, "Head", Look.INK, true)], Look.S1)
	var had: int = p.get("had", 0)
	c.add_child(Kit.text("Sold to %s on day %d, %s." % [p.buyer, p.day, "the day you bought it" if had == 0 else "after %s with you" % Look.count(had, "day")], "Body", Look.INK_SOFT, true))
	c.add_child(Kit.gap(Look.S1))
	if p.get("before") or p.get("after"):
		c.add_child(Kit.photos(p.get("before"), p.get("after"), 170.0 if tight() else 238.0))
		c.add_child(Kit.gap(Look.S1))
	Kit.add(c, [Kit.pair("The buyer paid", Look.money(p.price), {"paper": true}), Kit.pair("All you spent on it", Look.money(-p.spent), {"paper": true}), Kit.rule(Look.INK_LINE),
		Kit.pair("You earned" if p.profit >= 0 else "You lost", Look.money(absf(p.profit)), {"paper": true, "strong": true, "color": Look.INK_GREEN if p.profit >= 0 else Look.INK_RED})])
	return c

func _unhandled_input(e: InputEvent) -> void:
	var n: int = data.get("pages", []).size()
	if n > 1 and not closing:
		var d := 1 if e.is_action_pressed("tool_next") or e.is_action_pressed("ui_page_down") else -1 if e.is_action_pressed("tool_prev") or e.is_action_pressed("ui_page_up") else 0
		if d:
			get_viewport().set_input_as_handled()
			_turn(posmod(_at + d, n))
			return
	super(e)
