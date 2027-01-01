extends Screen
## A car has left with somebody. What it made, and what it may still cost.
## data: car, buyer, lines [[what for, amount]] (everything the car cost you), revenue (what the buyer paid), profit, secrets (things you knew and did not say), told (things you did), best (your best sale yet), rank (a new rank, or ""), name_word, thanks (what they said)
##   left {gain, cost} work you knew of and did not do, if it would have paid
##   from before there were lines: price, paid, parts
## actions: done

func build() -> void:
	dim(0.55)
	var c := paper(860)
	var p: float = data.get("profit", 0)
	Kit.add(c, [Kit.col([Kit.text("Sold: %s" % data.get("car", ""), "Head", Look.INK, true), Kit.text("To %s" % data.get("buyer", "") + (". \u201c%s\u201d" % data.thanks if data.get("thanks", "") else ""), "Body", Look.INK_SOFT, true)], 0), Kit.rule(Look.INK_LINE)])
	# the two sums that matter stay in sight, whatever has to scroll below them
	var got: float = data.get("revenue", data.get("price", 0))
	var big := func(what: String, sum: String, color: Color) -> Control:
		return Kit.wide(Kit.plate(Kit.col([Kit.text(what, "Strong", Look.INK), Kit.text(sum, "FigureHead", color)], 0), Look.PAPER_SHADE, 8, 20, 12))
	c.add_child(Kit.row([big.call("What the buyer paid", Look.money(got), Look.INK), big.call("What you earned" if p >= 0 else "What you lost", Look.money(p, true), Look.INK_GREEN if p >= 0 else Look.INK_RED)], Look.S2))
	var sheet := c
	c = Kit.col([], Look.S2)
	var lines: Array = data.get("lines", [["Bought for", data.get("paid", 0)], ["Parts and paint", data.get("parts", 0)]])
	var spent := 0.0
	c.add_child(Kit.text("What the car cost you", "Sub", Look.INK))
	for l: Array in lines:
		spent += absf(float(l[1]))
		c.add_child(Kit.pair(str(l[0]), Look.money(-absf(float(l[1]))) if absf(float(l[1])) >= 0.5 else "$0", {"paper": true, "name_color": Look.INK}))
	c.add_child(Kit.rule(Look.INK_LINE))
	c.add_child(Kit.pair("All you spent on it", Look.money(-spent), {"paper": true, "strong": true}))
	c.add_child(Kit.gap(Look.S1))
	c.add_child(Kit.text("What you earned is the profit: what is left of the price after everything you spent on the car." if p >= 0 else "You spent more on this car than the buyer paid, so there is no profit this time.", "Small", Look.INK_SOFT, true))
	c.add_child(Kit.gap(Look.S1))
	var s: int = data.get("secrets", 0)
	if s:
		c.add_child(Kit.state_line("suspected", "You kept %s quiet" % Look.count(s, "thing"), "They may find out. If they do, they know where you live.", true))
	else:
		c.add_child(Kit.state_line("fine", "Nothing to hide", "People hear about that. Your name in Careen: %s." % str(data.get("name_word", "decent")).to_lower(), true))
	if data.has("left"):
		var l: Dictionary = data.left
		c.add_child(Kit.state_line("parts", "There was more in it", "The work you knew of would have added about %s%s." % [Look.money(l.gain), ", for %s in parts" % Look.money(l.cost) if l.cost >= 1.0 else ""], true))
	if data.get("best", false):
		c.add_child(Kit.state_line("receipt", "Your best sale yet", "", true))
	if data.get("rank", ""):
		c.add_child(Kit.state_line("person", "People have a new word for you: %s" % str(data.rank).to_lower(), "", true))
	Kit.add(sheet, [fitted(c, 370.0), Kit.row([Kit.button("Good", do.bind("done", {}), "PaperGo", "", "done")])])

func back() -> void:
	do("done")
