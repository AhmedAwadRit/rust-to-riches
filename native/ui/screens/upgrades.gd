extends Screen
## The tool man's catalog, and more room.
## data: tab ("tools", "garage"), cash, tools [{id, name, about, price, owned, needs ("Needs an engine hoist first")}], bays [{name, bays, rent, price, now (the one you have), owned (you have grown past it)}], lot_price, owns
## actions: buy {id}, bay, buy_lot, back

var tab := "tools"

func open(d := {}) -> void:
	tab = d.get("tab", "tools")
	super(d)

func build() -> void:
	var c := page(0.8 if tight() else 0.62)
	var cash: float = data.get("cash", 0)
	var tabs := Tabs.make([["tools", "Tools"], ["garage", "The garage"]], tab)
	tabs.picked.connect(func(id: String) -> void:
		tab = id
		rebuild())
	Kit.add(c, [heading("Better equipment"), tabs])
	var l := Kit.col([], 4)
	if tab == "tools":
		for t: Dictionary in data.get("tools", []):
			var own: bool = t.get("owned", false)
			var why: String = t.get("needs", "") if t.get("needs", "") else "%s short" % Look.money(t.price - cash) if t.price > cash else ""
			l.add_child(_item(t.id, t.get("icon", t.id), t.name, t.get("about", ""), t.price, "Yours" if own else why, own, own or why != "", "buy", {"id": t.id}))
	else:
		for b: Dictionary in data.get("bays", []):
			var now: bool = b.get("now", false)
			var old: bool = b.get("owned", false)
			var why := "Yours" if now else "You had this" if old else "%s short" % Look.money(b.price - cash) if b.get("price", 0) > cash else ""
			var next: bool = b.get("next", not now and not old)
			if not next and why == "" or why.ends_with("short") and not next:
				why = "One step at a time"
			var about := "Room for %s, rent %s a week." % [Look.count(b.bays, "car"), Look.money(b.rent)]
			if b.get("about", ""):
				about = "%s %s" % [b.about, about]
			# An empty bay earns nothing, and whoever has no money left for cars and refunds goes under.
			if next and why == "":
				about += " Leaves you %s for cars and the next rent." % Look.money(cash - b.get("price", 0))
			l.add_child(_item(b.name, "garage", b.name, about, b.get("price", 0), why, now, why != "", "bay", {}))
		var lot: float = data.get("lot_price", 100000)
		var mine: bool = data.get("owns", false)
		l.add_child(_item("lot", "key", "The whole place", "The building, the lot, and never any rent again.", lot, "Yours" if mine else "%s short" % Look.money(lot - cash) if lot > cash else "", mine, mine or lot > cash, "buy_lot", {}))
	Kit.add(c, [Kit.tall(Kit.scroll(l)), Kit.row([Kit.button("Back", back, "Plain", "", "back"), Kit.grow(), Kit.hints([["ui_accept", "Buy"]])])])

func _item(key: String, icon_id: String, name_: String, about: String, price: float, why: String, own: bool, off: bool, act: String, d: Dictionary) -> Control:
	var right := Kit.col([Kit.text(Look.money(price) if price > 0 else "", "Figure", Look.SILVER if off else Look.IVORY)], 0)
	if why:
		right.add_child(Kit.row([Kit.grow(), Kit.icon("fine", 20, Look.GREEN), Kit.text(why, "Small", Look.GREEN)], 6) if own else Kit.text(why, "Small"))
	for l in right.get_children():
		if l is Label:
			l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	right.size_flags_horizontal = SIZE_SHRINK_END
	right.custom_minimum_size.x = 150
	var b := Kit.line_button(Kit.row([Kit.icon(icon_id, 44, Look.SILVER if off and not own else Look.IVORY), Kit.col([Kit.text(name_, "Strong", Look.SILVER if off and not own else null, true), Kit.text(about, "Small", null, true)], 2), right], Look.S3), func() -> void:
		if off:
			Look.sound("ui_refuse")
			do("refused", d)
		else:
			do(act, d), key)
	# The list opens at the first thing you could buy.
	b.set_meta("first", not off)
	return b
