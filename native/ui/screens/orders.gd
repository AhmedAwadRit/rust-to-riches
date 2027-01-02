extends Screen
## Car orders: people who say which car, what has to be right, and what they do not care about. Notes from the phone.
## data: offers [{id, name, title, model ("Kasai Loaf"), says, minds, needs [name], miles ("under 150,000 miles" or ""), pay, deposit, days (time you get), until (days the offer stands), asked, where (can you get one?), near (yes), dear (not with your money)}]
##   taken [{... , due (days left), lines [{name, state (ok, bad, doubt, unknown), why}], cars [{id, title}], tries (times they have said no)}], full (you have two already)
## actions: take {id}, more {id}, drop {id}, deliver {id, car}, back

const STATE := {"bad": "proven", "ok": "fine", "doubt": "suspected", "unknown": "unknown"}
const WORDS := {"bad": "Not right yet", "ok": "Fine", "doubt": "Something points at it", "unknown": "Not checked yet"}

var _lit := false

## Only the first thing you could do is orange.
func _go() -> String:
	var was := _lit
	_lit = true
	return "PaperPlain" if was else "PaperGo"

func build() -> void:
	_lit = false
	var c := paper(1180, room(920))
	c.add_child(Kit.text("Car orders", "Head", Look.INK))
	var all := Kit.col([], Look.S3)
	var taken: Array = data.get("taken", [])
	var offers: Array = data.get("offers", [])
	for o: Dictionary in taken:
		all.add_child(_order(o, true))
	for o: Dictionary in offers:
		all.add_child(_order(o, false))
	if taken.is_empty() and offers.is_empty():
		all.add_child(Kit.empty("Nobody has asked for a car", "Sell a few honest ones and people start to call.", true))
	var close := Kit.button("Close", back, "PaperPlain", "", "back")
	Kit.add(c, [Kit.scroll(all), Kit.row([close])])
	# Enter does what is lit, and when nothing is, it puts the phone down.
	for b: Button in all.find_children("*", "Button", true, false) + [close]:
		b.set_meta("first", b.theme_type_variation == &"PaperGo" if b != close else not _lit)

func _order(o: Dictionary, mine: bool) -> Control:
	var c := Kit.col([Kit.rule(Look.INK_LINE), Look.S1], Look.S1)
	var days: int = o.get("due", 0) if mine else o.get("days", 0)
	var pay := Kit.col([Kit.text(Look.money(o.pay), "FigureLead", Look.INK), Kit.text(("%s left" if mine else "%s to find it") % Look.count(days, "day"), "Small", Look.INK_RED if mine and days <= 2 else Look.INK_SOFT)], 0)
	pay.size_flags_horizontal = SIZE_SHRINK_END
	for l: Label in pay.get_children():
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	c.add_child(Kit.row([Kit.col([Kit.text("%s for %s" % [o.model, o.name], "Sub", Look.INK, true), Kit.text(o.get("title", ""), "Small", Look.INK_SOFT)], 0), pay], Look.S3))
	var a := Kit.col([Kit.text("\u201c%s\u201d" % o.says, "Body", Look.INK, true), Kit.text("\u201c%s\u201d" % o.minds, "Body", Look.INK_SOFT, true)], Look.S1)
	var b := Kit.col([], 6)
	if mine:
		for l: Dictionary in o.get("lines", []):
			b.add_child(Kit.state_line(STATE.get(l.state, "unknown"), l.name, l.why if l.get("why", "") else WORDS[l.state], true))
	else:
		b.add_child(Kit.text("Has to be right", "Strong", Look.INK))
		for n: String in o.get("needs", []) + ([o.miles] if o.get("miles", "") else []):
			b.add_child(Kit.row([Kit.icon("minus", 18, Look.INK_SOFT), Kit.text(n, "Body", Look.INK, true)], 10))
	c.add_child(Kit.row([Kit.wide(a, 1.25), b], Look.S4))
	var r := Kit.row([], Look.S2)
	if mine:
		var bad: bool = o.get("lines", []).any(func(l: Dictionary) -> bool: return l.state == "bad")
		var open: bool = o.get("lines", []).any(func(l: Dictionary) -> bool: return l.state == "unknown")
		for x: Dictionary in o.get("cars", []):
			r.add_child(Kit.button("Hand over the %s" % x.title, do.bind("deliver", {"id": o.id, "car": x.id}), "PaperPlain" if bad or open else _go(), "", "deliver %s %s" % [o.id, x.id]))
		r.add_child(Kit.button("Give the deposit back", do.bind("drop", {"id": o.id}), "PaperPlain", "", "drop " + o.id))
		if o.get("cars", []).is_empty():
			r.add_child(Kit.text("You do not have one yet.", "Small", Look.INK_SOFT))
		else:
			var no := "They have said no once, and they will not come a third time. " if o.get("tries", 0) > 0 else ""
			var then := "Put right what is red first." if bad else "Check what is not checked yet first." if open else ""
			if no + then:
				r.add_child(Kit.text((no + then).strip_edges(), "Small", Look.INK_RED if no or bad else Look.INK_SOFT, true))
	else:
		if o.get("where", ""):
			c.add_child(Kit.text(o.where, "Small", Look.INK_RED if o.get("dear", false) else Look.INK_GREEN if o.get("near", false) else Look.INK_SOFT, true))
		var take := Kit.button("Take the order", do.bind("take", {"id": o.id}), _go() if o.get("near", true) else "PaperPlain", "", "take " + o.id)
		Kit.off(take, data.get("full", false))
		r.add_child(take)
		if not o.get("asked", false):
			r.add_child(Kit.button("Ask for more", do.bind("more", {"id": o.id}), "PaperPlain", "", "more " + o.id))
		r.add_child(Kit.text("You have two orders already." if data.get("full", false) else "%s now, the rest when they get the car. The offer stands for %s." % [Look.money(o.deposit), Look.count(int(o.get("until", 1)), "day")] if o.get("asked", false) else "Some people hang up when you ask. %s now, the rest on the day." % Look.money(o.deposit), "Small", Look.INK_SOFT, true))
	for l in r.get_children():
		if l is Label:
			l.size_flags_vertical = SIZE_SHRINK_CENTER
	c.add_child(Kit.pad(r, 0, 6))
	return c
