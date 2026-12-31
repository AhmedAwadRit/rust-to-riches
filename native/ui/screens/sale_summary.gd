extends Screen
## A car has left with somebody. What it made, and what it may still cost.
## data: car, buyer, price, paid, parts, hours, profit, secrets (things you knew and did not say), told (things you did), best (your best sale yet), rank (a new rank, or ""), name_word, thanks (what they said)
##   left {gain, cost} work you knew of and did not do, if it would have paid
## actions: done

func build() -> void:
	dim(0.55)
	var c := paper(820)
	var p: float = data.get("profit", 0)
	Kit.add(c, [Kit.col([Kit.text("Sold: %s" % data.get("car", ""), "Head", Look.INK, true), Kit.text("To %s" % data.get("buyer", "") + (". \u201c%s\u201d" % data.thanks if data.get("thanks", "") else ""), "Body", Look.INK_SOFT, true)], 0), Kit.rule(Look.INK_LINE)])
	Kit.add(c, [Kit.pair("They paid", Look.money(data.get("price", 0)), {"paper": true}), Kit.pair("You paid", Look.money(-data.get("paid", 0)), {"paper": true}), Kit.pair("Parts and paint", Look.money(-data.get("parts", 0)), {"paper": true}), Kit.rule(Look.INK)])
	var big := Kit.row([Kit.text("Profit" if p >= 0 else "Loss", "Sub", Look.INK, true), Kit.text(Look.money(absf(p)), "FigureHead", Look.INK_GREEN if p >= 0 else Look.INK_RED)])
	c.add_child(big)
	if data.get("hours", 0.0) >= 0.5: # less than that is not work, and money by the hour would be a silly number
		c.add_child(Kit.text("%s of work. That is %s an hour." % [Look.hours(data.hours), Look.money(p / data.hours)] if p > 0 else "%s of work for nothing." % Look.hours(data.hours), "Small", Look.INK_SOFT, true))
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
	Kit.add(c, [Look.S2, Kit.row([Kit.button("Good", do.bind("done", {}), "PaperGo", "", "done")])])

func back() -> void:
	do("done")
