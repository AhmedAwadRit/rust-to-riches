extends Screen
## Everything you know about one car, and what it comes to.
## data: title, miles ("141,200 miles"), mine (it is yours), minutes (the seller's patience left, leave out when it is yours)
##   notes [{name, state (bad, ok, doubt, unknown), how}], notes_title ("Your notes on the Pico")
##   proven [{name, off, cost}], suspected [{name, off, causes [{name, out (ruled out), usual}]}], fine [name], looked [name] (looks that turned up nothing), fitted [{name, grade}]
##   body [{name, off}], order {name, lines [{name, state (ok, bad, doubt, unknown), why}]}
##   value (yours: what it brings as it stands, if you tell people what you know. Not yours: what it brings once it is right), bill {lo, hi}, spent (yours: paid and spent so far),
##   most (not yours: the most it is worth paying)
##   yours: sell (false: no "Put it up for sale"), why_sell (says why instead), work (false: no "Work on the engine"), sell_next (true: nothing is left to do that pays)
##   leave (not yours: true when it is not worth haggling over)
## actions: back, talk (go and talk about the price), leave (go home without it), sell, parts, work, scrap is on the sell screen

const STATE := {"bad": "proven", "ok": "fine", "doubt": "suspected", "unknown": "unknown"}

func build() -> void:
	var t := tight()
	var c := paper(1360, room(960))
	var mine: bool = data.get("mine", false)
	var under: Array = [data.get("miles", "")]
	c.add_child(Kit.col([Kit.text(data.get("title", ""), "Head", Look.INK, true), Kit.text(", ".join(under.filter(func(s: String) -> bool: return s != "")), "Body", Look.INK_SOFT, true)], 0))
	c.add_child(Kit.rule(Look.INK_LINE))
	var left := Kit.col([], Look.S2 - 4)
	_found(left)
	var right := Kit.col([], Look.S1 + 2)
	_sums(right, mine)
	var two := Kit.row([Kit.wide(Kit.scroll(left), 1.5), Kit.wide(right)], Look.S4 if t else Look.S5)
	c.add_child(Kit.tall(two))
	var b := Kit.row([], Look.S2)
	if mine:
		# What to do next comes first: open it up while something is wrong or nobody has looked, sell it when it is right.
		var why: String = data.get("why_sell", "") if data.get("why_sell") else ""
		var list: Array = [["sell", "Put it up for sale"]] if data.get("sell", true) and why == "" else []
		var broken: bool = not data.get("sell_next", false) and (data.get("proven", []).size() + data.get("suspected", []).size() > 0 or not data.has("value"))
		if data.get("work", true):
			list.insert(0 if broken else list.size(), ["work", "Work on the engine"])
		list.append(["parts", "Buy parts"])
		for i in list.size():
			b.add_child(Kit.button(list[i][1], do.bind(list[i][0], {}), "PaperGo" if i == 0 else "PaperPlain", "", list[i][0]))
	elif data.has("minutes") or data.get("can_talk", false):
		if data.get("leave", false): # nobody comes down that far
			b.add_child(Kit.button("Leave it and go home", do.bind("leave", {}), "PaperGo", "", "leave"))
		b.add_child(Kit.button("Talk about the price", do.bind("talk", {}), "PaperPlain" if data.get("leave", false) else "PaperGo", "", "talk"))
	b.add_child(Kit.button("Put it away", back, "PaperPlain", "", "back"))
	if mine and data.get("why_sell"):
		var w := Kit.text(data.why_sell, "Small", Look.INK_SOFT, true)
		w.size_flags_vertical = SIZE_SHRINK_CENTER
		b.add_child(w)
	c.add_child(b)

func _head(to: Control, s: String) -> void:
	if to.get_child_count():
		to.add_child(Kit.gap(2))
	to.add_child(Kit.text(s, "Sub", Look.INK, true))

func _off(v: float) -> Label:
	return Kit.text("-" + Look.money(absf(v)) if absf(v) >= 1 else "", "Figure", Look.INK_RED)

func _found(c: Control) -> void:
	var order: Dictionary = data.get("order", {})
	if order:
		_head(c, "What %s asked for" % order.name)
		for l: Dictionary in order.lines:
			var s: String = STATE.get(l.state, "unknown")
			c.add_child(Kit.state_line(s, l.name, l.get("why", "") if l.get("why", "") else {"bad": "Not right yet", "ok": "", "doubt": "Something points at it", "unknown": "Not checked yet"}[l.state], true))
	var proven: Array = data.get("proven", [])
	var sus: Array = data.get("suspected", [])
	if proven:
		_head(c, "Proven")
		for f: Dictionary in proven:
			c.add_child(Kit.state_line("proven", f.name, "%s in parts" % Look.money(f.cost) if f.has("cost") and f.cost else "", true, _off(f.get("off", 0))))
	if sus:
		_head(c, "Suspected")
		for f: Dictionary in sus:
			var line := Kit.state_line("suspected", f.name, "", true, _off(f.get("off", 0)))
			var causes := HFlowContainer.new()
			causes.add_theme_constant_override("h_separation", 18)
			causes.add_theme_constant_override("v_separation", 0)
			causes.size_flags_horizontal = SIZE_EXPAND_FILL
			for x: Dictionary in f.get("causes", []):
				causes.add_child(_cause(x))
			line.get_child(1).add_child(causes)
			c.add_child(line)
	var body: Array = data.get("body", [])
	if body:
		_head(c, "Bodywork")
		for f: Dictionary in body:
			c.add_child(Kit.state_line("body", f.name, "", true, _off(f.get("off", 0))))
	var fine: Array = data.get("fine", [])
	var looked: Array = data.get("looked", [])
	if fine or looked:
		_head(c, "Checked and fine")
		for t: String in [", ".join(fine), "Nothing found: %s" % ", ".join(looked) if looked else ""]:
			if t:
				c.add_child(Kit.state_line("fine", t, "", true))
				(c.get_child(-1).get_child(1).get_child(0) as Label).theme_type_variation = "Body"
	var fitted: Array = data.get("fitted", [])
	if fitted:
		_head(c, "New parts")
		for f: Dictionary in fitted:
			c.add_child(Kit.state_line("receipt" if f.get("receipt", false) else "parts", f.name, f.get("grade", ""), true))
	if proven.is_empty() and sus.is_empty() and body.is_empty() and fitted.is_empty() and order.is_empty():
		c.add_child(Kit.empty("Nothing written down yet", "Walk round it, open the hood, start it. Whatever you find ends up here.", true))

## A possible cause. Ruled out ones are crossed off with a pen.
func _cause(x: Dictionary) -> Control:
	var out: bool = x.get("out", false)
	var l := Kit.text(x.name + (", usual on these" if x.get("usual", false) and not out else ""), "Small", Look.INK_SOFT if out else Look.INK)
	if out:
		l.draw.connect(func() -> void: l.draw_line(Vector2(-3, l.size.y * 0.56), Vector2(l.size.x + 3, l.size.y * 0.5), Look.INK_SOFT, 2.0, true))
	return l

func _sums(c: Control, mine: bool) -> void:
	var notes: Array = data.get("notes", [])
	var b: Dictionary = data.get("bill", {})
	if data.has("value"):
		_worth(c, mine, b)
	if notes:
		c.add_child(Kit.gap(Look.S1))
		_head(c, data.get("notes_title", "From your notebook"))
		for n: Dictionary in notes:
			c.add_child(Kit.state_line(STATE.get(n.state, "unknown"), n.name, n.get("how", "") if n.state == "unknown" else {"bad": "Yes, this one too", "ok": "Fine on this one", "doubt": "Could be this"}[n.state], true))

func _worth(c: Control, mine: bool, b: Dictionary) -> void:
	# Every column here is a sum somebody can follow with a finger: the last line is what the lines above it come to.
	_head(c, "What it comes to")
	var hi := roundi(b.get("hi", 0.0))
	var lo := roundi(b.get("lo", 0.0))
	var mid := roundi((hi + lo) / 2.0)
	var range_ := "Somewhere between %s and %s: you do not know yet what is behind it." % [Look.money(lo), Look.money(hi)] if hi - lo >= 10 else ""
	if mine:
		c.add_child(Kit.pair("It would sell for, as it is", Look.money(data.get("value", 0)), {"paper": true}))
		c.add_child(Kit.pair("Paid and spent so far", Look.money(data.get("spent", 0)), {"paper": true}))
		var gain: float = data.get("value", 0) - data.get("spent", 0)
		c.add_child(Kit.rule(Look.INK_LINE))
		c.add_child(Kit.pair("Sold today, it makes" if gain >= 0 else "Sold today, it loses", Look.money(absf(gain)), {"paper": true, "strong": true, "color": Look.INK_GREEN if gain >= 0 else Look.INK_RED}))
		if hi > 0:
			c.add_child(Kit.gap(Look.S1))
			c.add_child(Kit.pair("Repairs you know of", ("About %s" if range_ else "%s") % Look.money(mid), {"paper": true}))
			if range_:
				c.add_child(Kit.text(range_, "Small", Look.INK_SOFT, true))
	elif data.has("most"):
		var m: float = data.most
		var value := roundi(data.get("value", 0))
		c.add_child(Kit.pair("Put right, it would sell for", Look.money(value), {"paper": true}))
		if hi > 0:
			c.add_child(Kit.pair("Repairs you know of" + (", about" if range_ else ""), "-" + Look.money(mid), {"paper": true}))
			if range_:
				c.add_child(Kit.text(range_, "Small", Look.INK_SOFT, true))
		if m > 0 and value - mid - roundi(m) >= 1:
			c.add_child(Kit.pair("Your work", "-" + Look.money(value - mid - roundi(m)), {"paper": true}))
		c.add_child(Kit.rule(Look.INK_LINE))
		c.add_child(Kit.text("Pay at most" if m > 0 else "Leave it here", "Strong", Look.INK))
		if m > 0:
			c.add_child(Kit.text(Look.money(m), "FigureHead", Look.INK_ORANGE))
			c.add_child(Kit.text("Above that you are working for free. Anything you have missed costs extra.", "Small", Look.INK_SOFT, true))
		else:
			c.add_child(Kit.text("It costs more to put right than it would bring in.", "Small", Look.INK_SOFT, true))
