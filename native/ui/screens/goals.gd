extends Screen
## What there is to aim for, and what you have reached.
## data: rows [{text, how, done, now (one of the next three), far ("2 of 5"), pays}], started (false until the first car is sold)
## actions: back

func build() -> void:
	dim(0.55)
	var c := paper(980, room(900))
	var rows: Array = data.get("rows", [])
	var n := rows.filter(func(r: Dictionary) -> bool: return r.done).size()
	c.add_child(Kit.col([Kit.text("Goals", "Head", Look.INK), Kit.text("%d of %d reached. Each one brings a little money." % [n, rows.size()] if data.get("started", true) else "They begin when you have sold your first car.", "Body", Look.INK_SOFT, true)], 0))
	c.add_child(Kit.rule(Look.INK_LINE))
	var list := Kit.col([], Look.S1)
	for r: Dictionary in rows:
		var color := Look.INK if r.now else Look.INK_SOFT
		var words := Kit.col([Kit.text(r.text + (". %s" % r.far if r.far else ""), "Strong" if r.now else "Body", color, true)], 0)
		if r.now:
			words.add_child(Kit.text(r.how, "Small", Look.INK_SOFT, true))
		var i := Kit.icon("fine" if r.done else "right" if r.now else "minus", 22, Look.INK_GREEN if r.done else Look.INK_ORANGE if r.now else Look.INK_LINE)
		i.size_flags_vertical = SIZE_SHRINK_BEGIN
		var line := Kit.row([Kit.pad(i, 0, 3), Kit.wide(words), Kit.text("Reached" if r.done else Look.money(r.pays) if r.pays else "", "FigureSmall" if not r.done else "Small", Look.INK_GREEN if r.done else color)], Look.S2)
		line.get_child(0).size_flags_horizontal = SIZE_SHRINK_BEGIN
		list.add_child(line)
	c.add_child(Kit.tall(Kit.scroll(list)))
	c.add_child(Kit.row([Kit.button("Close", back, "PaperPlain", "", "back"), Kit.grow()]))
