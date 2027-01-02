extends Screen
## The auction in three parts: looking the cars over, bidding on one, and what became of it.
## data: phase ("look", "bid", "over"), cash
## look: minutes (left to look at all of them), lots [{id, title, miles, start, looked (checks done), seen (all of them), most (then: worth up to), known (short line about what you found), done ("", "you", a name, "unsold"), price}]
## bid: title, note ("Lot 2 of 4, 88,000 miles"), price, high ("" , "you", a name), count (0, 1 going once, 2 going twice), next (what a bid costs now), jump (a big step), can (you may bid), why, most (worth it up to),
##   line (what the auctioneer says), bidders [{id, name, about (their tell), out}], proof [{id, label, told}] things you could say out loud
## over: title, won, to (name), price, had [what was wrong with it], line
## actions: inspect {id}, start {id}, leave, bid, jump, pass, tell {id}, next

func build() -> void:
	match data.get("phase", "look"):
		"look": _look()
		"bid": _bid()
		_: _over()

func _look() -> void:
	var c := page(0.74 if tight() else 0.56)
	c.add_child(heading("Auction", "Look them over first, it costs nothing. Then bid on one that is worth more than it costs. With the first bid the looking is over." if data.get("minutes", 0) > 0 else "Time to bid."))
	var l := Kit.col([], 6)
	# What is lit: the first one you have not seen, and when you have seen them all, the one with the most in it.
	var left: Array = data.get("lots", []).filter(func(x: Dictionary) -> bool: return not x.get("done", ""))
	var fresh: Array = left.filter(func(x: Dictionary) -> bool: return not x.get("seen", false)) if data.get("minutes", 0) > 0 else []
	var good: Array = left.filter(func(x: Dictionary) -> bool: return x.get("seen", false) and x.get("most", 0) > x.start)
	good.sort_custom(func(x: Dictionary, y: Dictionary) -> bool: return x.most - x.start > y.most - y.start)
	for x: Dictionary in data.get("lots", []):
		var done: String = x.get("done", "")
		var a := Kit.col([Kit.text(x.title, "Strong", Look.SILVER if done else null, true), Kit.text("%s, starts at %s" % [x.get("miles", ""), Look.money(x.start)] if not done else {"you": "Yours for %s", "unsold": "Nobody wanted it at %s"}.get(done, done + " paid %s") % Look.money(x.get("price", 0)), "Small", null, true)], 2)
		if x.get("known", "") and not done:
			a.add_child(Kit.text(x.known, "Small", Look.IVORY, true))
		if x.get("seen", false) and not done:
			var pays: bool = x.get("most", 0) > x.start
			a.add_child(Kit.text("Worth up to %s to you." % Look.money(x.most) if pays else "Not worth the price it starts at.", "SmallStrong", Look.GREEN if pays else Look.RED_TEXT, true))
		var r := Kit.row([a], Look.S2)
		if not done:
			var b1 := Kit.button("Look again" if x.get("seen", false) else "Look it over", do.bind("inspect", {"id": x.id}), "Go" if fresh and fresh[0] == x else "Plain", "", "inspect " + x.id)
			Kit.off(b1, data.get("minutes", 0) <= 0)
			var b2 := Kit.button("Bid on it", do.bind("start", {"id": x.id}), "Go" if fresh.is_empty() and good and good[0] == x else "Plain", "gavel", "start " + x.id)
			b1.set_meta("first", not fresh.is_empty() and fresh[0] == x) # Enter does what is lit
			b2.set_meta("first", fresh.is_empty() and not good.is_empty() and good[0] == x)
			for b: Button in [b1, b2]:
				b.size_flags_vertical = SIZE_SHRINK_CENTER
			Kit.add(r, [b1, b2])
		else:
			r.add_child(Kit.icon("fine" if done == "you" else "close", 26, Look.GREEN if done == "you" else Look.SILVER))
		l.add_child(Kit.pad(r, 0, 10, 0, 10))
		l.add_child(Kit.rule())
	Kit.add(c, [Look.S1, Kit.tall(Kit.scroll(l)), Kit.row([Kit.button("Go home", do.bind("leave", {}), "Plain", "", "leave")])])

func _bid() -> void:
	var c := band()
	var high: String = data.get("high", "")
	var t := tight()
	# who is in the room
	var room_ := Kit.col([], 6)
	for b: Dictionary in data.get("bidders", []):
		var out: bool = b.get("out", false)
		var has: bool = high == b.name
		var n := Kit.text(b.name, "SmallStrong", Color(Look.SILVER, 0.75) if out else Look.IVORY, false)
		var a := Kit.text("Out" if out else "Has it now" if has else b.get("about", ""), "Small", Color(Look.SILVER, 0.75) if out else Look.IVORY if has else Look.SILVER, true)
		a.max_lines_visible = 2 if not t else 1
		a.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		n.custom_minimum_size.x = 150
		n.size_flags_vertical = SIZE_SHRINK_BEGIN
		var i := Kit.icon("right" if has else "close" if out else "person", 22, Look.IVORY if has else Color(Look.SILVER, 0.75))
		i.size_flags_vertical = SIZE_SHRINK_BEGIN
		room_.add_child(Kit.row([i, n, a], 10))
	# the price in the middle of everything
	var going: int = data.get("count", 0)
	var price := Kit.col([Kit.text(data.get("title", ""), "Sub", null, true), Kit.text(data.get("note", ""), "Small", null, true),
		Kit.row([Kit.text(Look.money(data.get("price", 0)), "FigureTitle", Look.GREEN if high == "you" else Look.IVORY), Kit.col([Kit.text("Opening price" if high == "" else "You have it" if high == "you" else "%s has it" % high, "Strong", null, false),
			Kit.row([Pips.make(going, 3, 20, -1, Look.ORANGE), Kit.text(["", "Going once", "Going twice", "Sold"][clampi(going, 0, 3)], "SmallStrong", Look.IVORY)], 12)], 6)], Look.S3)], 2)
	c.add_child(Kit.row([Kit.wide(price), Kit.wide(room_, 1.1)], Look.S5))
	c.add_child(Kit.rule())
	var can: bool = data.get("can", true)
	var over: bool = data.has("most") and data.get("next", 0) > data.most # more than it is worth: what is lit is letting it go
	# While you have it there is nothing to bid, but the light stays here. It used to jump to "Let it go", and the next press gave the car away.
	var bid := Kit.button("Bid %s" % Look.money(data.get("next", 0)), func() -> void:
		if can:
			do("bid")
		else:
			Look.sound("ui_refuse"), "Go" if can and not over else "Plain", "gavel", "bid")
	if not can:
		bid.add_theme_color_override("font_color", Look.SILVER)
	bid.set_meta("first", not (over and can))
	bid.set_meta("waits", not can)
	bid.custom_minimum_size.x = 220
	var jump := Kit.button("Jump to %s" % Look.money(data.get("jump", 0)), do.bind("jump", {}), "Plain", "", "jump")
	Kit.off(jump, not can)
	var pas := Kit.button("Let it go", do.bind("pass", {}), "Go" if over and can else "Plain", "", "pass")
	pas.set_meta("first", over and can)
	var hint: String = data.get("why", "") if not can else "That is more than it is worth to you." if over else "Worth it up to %s%s" % [Look.money(data.most), "." if data.get("seen", true) else ", as far as you can see from here."] if data.has("most") else ""
	var h := Kit.text(hint, "Small", Look.RED_TEXT if over and can else Look.SILVER, true)
	h.size_flags_vertical = SIZE_SHRINK_CENTER
	c.add_child(Kit.row([bid, jump, pas, h], Look.S2))
	var proof: Array = data.get("proof", [])
	if proof:
		var f := HFlowContainer.new()
		f.add_theme_constant_override("h_separation", 8)
		f.add_theme_constant_override("v_separation", 8)
		var l := Kit.text("Say it out loud", "Small")
		l.size_flags_vertical = SIZE_SHRINK_CENTER
		f.add_child(l)
		for p: Dictionary in proof:
			var b := Kit.button(p.label, do.bind("tell", {"id": p.id}), "Plain", "proven", "tell " + p.id)
			b.add_theme_font_size_override("font_size", 24)
			Kit.off(b, p.get("told", false))
			f.add_child(b)
		c.add_child(f)

func _over() -> void:
	var c := band()
	var won: bool = data.get("won", false)
	var to: String = data.get("to", "")
	c.add_child(Kit.text(("The %s is yours for %s." % [data.get("title", ""), Look.money(data.get("price", 0))]) if won else "Nobody wanted the %s." % data.get("title", "") if to == "" else "%s paid %s for the %s." % [to, Look.money(data.get("price", 0)), data.get("title", "")], "Head", null, true))
	var had: Array = data.get("had", [])
	if not won:
		c.add_child(Kit.text("What it had: %s." % ", ".join(had).to_lower() if had else "There was nothing wrong with it.", "Body", Look.SILVER, true))
	elif data.get("line", ""):
		c.add_child(Kit.text(data.line, "Body", Look.SILVER, true))
	c.add_child(Kit.row([Kit.button("Next", do.bind("next", {}), "Go", "", "next")]))

func back() -> void:
	match data.get("phase", "look"):
		"look": do("leave")
		"bid":
			for b: Control in find_children("*", "Button", true, false):
				if b.get_meta("key", "") == "pass":
					b.grab_focus()
		_: do("next")
