extends Screen
## A letter: a customer who found out, small claims court, the landlord, somebody grateful.
## data: kind (customer, court, landlord, thanks), from, address (two short lines), date ("Day 23"), title, text (paragraphs), sign, refund, id
##   buttons [[action, words, main?]] or nothing for the usual ones of that kind
## actions: pay {id}, refuse {id}, done {id}

func build() -> void:
	dim(0.35)
	var kind: String = data.get("kind", "customer")
	var c := paper(860)
	var court := kind in ["court", "landlord"]
	var head := Kit.col([Kit.text(data.get("from", ""), "Sub" if court else "Strong", Look.INK), Kit.text(data.get("address", ""), "Small", Look.INK_SOFT)], 2)
	var date := Kit.text(data.get("date", ""), "Small", Look.INK_SOFT)
	date.size_flags_vertical = SIZE_SHRINK_BEGIN
	c.add_child(Kit.row([head, date]))
	if court:
		c.add_child(Kit.rule(Look.INK))
	Kit.add(c, [Look.S2, Kit.text(data.get("title", ""), "Head", Look.INK, true)])
	for p: String in str(data.get("text", "")).split("\n", false):
		c.add_child(Kit.minw(Kit.text(p, "Body", Look.INK, true), 500))
	if data.get("refund", 0):
		c.add_child(Kit.pair("They want back" if kind == "customer" else "You owe", Look.money(data.refund), {"paper": true, "strong": true, "color": Look.INK_RED}))
	if data.get("sign", ""):
		Kit.add(c, [Look.S1, Kit.text(data.sign, "Lead", Look.INK_SOFT)])
	var list: Array = data.get("buttons", [["pay", "Give back %s" % Look.money(data.get("refund", 0)), true], ["refuse", "Tell them it was sold as seen"]] if kind == "customer" else [["done", "Pay it" if data.get("refund", 0) else "Put it away", true]])
	var r := Kit.row([], Look.S2)
	for b: Array in list:
		r.add_child(Kit.button(b[1], do.bind(b[0], {"id": data.get("id", "")}), "PaperGo" if b.size() > 2 and b[2] else "PaperPlain", "", b[0]))
	Kit.add(c, [Look.S2, r])
	if kind == "customer":
		c.add_child(Kit.text("Refusing costs you your name. If you knew about it, they may go to court.", "Small", Look.INK_SOFT, true))

func back() -> void:
	# A letter that asks for something has to be answered. The others can be put away.
	if data.get("kind", "customer") == "customer":
		Look.sound("ui_refuse")
		do("later", {"id": data.get("id", "")})
	else:
		do("done", {"id": data.get("id", "")})
