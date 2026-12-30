extends Screen
## The books: rent, what the cars have cost, what came in, and what people think of you.
## data: cash, rent, rent_days (days until it is due), owns (the building is yours), rank, next_rank {name, profit}, profit, sold, best {name, profit}, secrets, name_word ("Decent"),
##   cars [{title, paid, spent, value}], ledger [{day, why, amount}] newest first
## actions: back

func build() -> void:
	var c := paper(1280, room(920))
	var rent: String = "The building is yours. No rent." if data.get("owns", false) else "Rent of %s is due %s." % [Look.money(data.get("rent", 0)), "tomorrow" if data.get("rent_days", 1) <= 1 else "in %d days" % data.rent_days]
	var cash := Kit.text(Look.money(data.get("cash", 0)), "FigureHead", Look.INK if data.get("cash", 0) >= 0 else Look.INK_RED)
	c.add_child(Kit.row([Kit.col([Kit.text("Money", "Head", Look.INK), Kit.text(rent, "Body", Look.INK_RED if data.get("rent", 0) > data.get("cash", 0) and not data.get("owns", false) else Look.INK_SOFT, true)], 0), cash]))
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
	for l: Dictionary in data.get("ledger", []):
		if l.day != last:
			last = l.day
			b.add_child(Kit.pad(Kit.text("Day %d" % l.day, "SmallStrong", Look.INK_SOFT), 0, 14 if b.get_child_count() else 0, 0, 2))
		var p := Kit.pair(l.why, Look.money(l.amount, true), {"paper": true, "name_color": Look.INK, "color": Look.INK_GREEN if l.amount >= 0 else Look.INK_RED})
		b.add_child(Kit.pad(p, 0, 3, 0, 3))
	if b.get_child_count() == 0:
		b.add_child(Kit.text("Nothing in or out yet.", "Body", Look.INK_SOFT))
	var fold := Kit.rule(Look.INK_LINE)
	fold.size_flags_vertical = SIZE_EXPAND_FILL
	var bs := Kit.scroll(b)
	bs.focus_mode = FOCUS_ALL
	bs.set_meta("key", "ledger")
	bs.add_theme_stylebox_override("focus", Look.flat(Color(0, 0, 0, 0), 0, 0, Look.INK_ORANGE))
	c.add_child(Kit.tall(Kit.row([Kit.wide(Kit.scroll(a)), fold, Kit.wide(bs, 1.15)], Look.S4)))
	var close := Kit.button("Close", back, "PaperPlain", "", "back")
	close.set_meta("first", true)
	c.add_child(Kit.row([close]))
