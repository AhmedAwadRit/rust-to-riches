extends Screen
## The books: rent, what the cars have cost, what came in, and what people think of you.
## data: cash, rent, rent_days (days until it is due), owns (the building is yours), rank, next_rank {name, profit}, profit, sold, best {name, profit}, secrets, name_word ("Decent"),
##   cars [{title, paid, spent, value}], ledger [{day, clock, why, car, amount, balance (what was left)}] newest first. Lines from before have no clock and no balance
## actions: back

func build() -> void:
	var c := paper(1280, room(920))
	var rent: String = "The building is yours. No rent." if data.get("owns", false) else "Rent of %s is due %s." % [Look.money(data.get("rent", 0)), "tomorrow" if data.get("rent_days", 1) <= 1 else "in %d days" % data.rent_days]
	if data.get("owed", 0) > 0:
		rent += " You still owe %s from last time. It comes off your next sale." % Look.money(data.owed)
	c.add_child(Kit.col([Kit.text("Money", "Head", Look.INK), Kit.text(rent, "Body", Look.INK_RED if data.get("rent", 0) > data.get("cash", 0) and not data.get("owns", false) else Look.INK_SOFT, true)], 0))
	c.add_child(Kit.rule(Look.INK_LINE))
	var a := Kit.col([], Look.S1)
	a.add_child(Kit.text("Your name in Careen", "Sub", Look.INK))
	Kit.add(a, [Kit.pair("They say", data.get("name_word", ""), {"paper": true}), Kit.pair("You are", data.get("rank", ""), {"paper": true})])
	var nx: Dictionary = data.get("next_rank", {})
	if nx:
		a.add_child(Kit.text("After %s more profit: %s." % [Look.money(maxf(0, nx.profit - data.get("profit", 0))), str(nx.name).left(1).to_lower() + str(nx.name).substr(1)], "Small", Look.INK_SOFT, true))
	Kit.add(a, [Look.S1, Kit.text("So far", "Sub", Look.INK), Kit.pair("Profit on cars", Look.money(data.get("profit", 0)), {"paper": true, "color": Look.INK_GREEN if data.get("profit", 0) >= 0 else Look.INK_RED}), Kit.pair("Cars sold", str(int(data.get("sold", 0))), {"paper": true})])
	var best: Dictionary = data.get("best", {})
	if best:
		a.add_child(Kit.pair("Best, a %s" % best.name, Look.money(best.profit), {"paper": true}))
	a.add_child(Kit.pair("Things you kept quiet", str(int(data.get("secrets", 0))), {"paper": true}))
	var cars: Array = data.get("cars", [])
	if cars:
		Kit.add(a, [Look.S1, Kit.text("Cars you own", "Sub", Look.INK)])
		for x: Dictionary in cars:
			var gain: float = x.value - x.paid - x.spent
			a.add_child(Kit.pair(x.title, Look.money(x.value), {"paper": true, "name_color": Look.INK}))
			a.add_child(Kit.text("Paid %s, spent %s. %s %s if sold as it is." % [Look.money(x.paid), Look.money(x.spent), "Makes" if gain >= 0 else "Loses", Look.money(absf(gain))], "Small", Look.INK_SOFT, true))
	var b := Kit.col([], 0)
	var last := -1
	var top := _entry("When", "What for", "In or out", "Left", Look.INK_SOFT)
	top.visible = not data.get("ledger", []).is_empty()
	for l: Dictionary in data.get("ledger", []):
		if l.day != last:
			last = l.day
			b.add_child(Kit.pad(Kit.text("Day %d" % l.day, "SmallStrong", Look.INK_SOFT), 0, 14 if b.get_child_count() else 0, 0, 2))
		var car := str(l.get("car", "")) if l.get("car") else ""
		var why := str(l.get("why", ""))
		b.add_child(_entry(str(l.get("clock", "")) if l.get("clock") else "", why + (", " + car if car and not car in why else ""), Look.money(l.amount, true), Look.money(l.balance) if l.get("balance") != null else "", Look.INK_GREEN if l.amount >= 0 else Look.INK_RED, true))
	if b.get_child_count() == 0:
		b.add_child(Kit.text("Nothing in or out yet.", "Body", Look.INK_SOFT))
	var fold := Kit.rule(Look.INK_LINE)
	fold.size_flags_vertical = SIZE_EXPAND_FILL
	var bs := Kit.scroll(b)
	bs.focus_mode = FOCUS_ALL
	bs.set_meta("key", "ledger")
	bs.add_theme_stylebox_override("focus", Look.flat(Color(0, 0, 0, 0), 0, 0, Look.INK_ORANGE))
	var book := Kit.col([Kit.text("Every dollar, newest first", "Sub", Look.INK), Kit.pad(top, 0, 0, Look.S2, 0), bs], 4)
	c.add_child(Kit.tall(Kit.row([Kit.wide(Kit.scroll(a), 0.78), fold, Kit.wide(book, 1.4)], Look.S4)))
	var close := Kit.button("Close", back, "PaperPlain", "", "back")
	close.set_meta("first", true)
	c.add_child(Kit.row([close]))

## One line of the book, in four columns.
func _entry(when: String, why: String, sum: String, left: String, color: Color, line := false) -> Control:
	var a := Kit.minw(Kit.text(when, "Small", Look.INK_SOFT), 96) as Label
	var b := Kit.text(why, "Body" if line else "Small", Look.INK if line else Look.INK_SOFT, true)
	var x := Kit.minw(Kit.text(sum, "Figure" if line else "Small", color), 112) as Label
	var y := Kit.minw(Kit.text(left, "FigureSmall" if line else "Small", Look.INK_SOFT), 100) as Label
	for l: Label in [x, y]:
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	for l: Label in [a, x, y]:
		l.size_flags_vertical = SIZE_SHRINK_BEGIN
	return Kit.pad(Kit.row([a, b, x, y], 12), 0, 3 if line else 0, 0, 3 if line else 0)
