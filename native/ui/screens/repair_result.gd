extends Screen
## A repair is finished: is it right, what did it cost, what is left.
## data: part, car, good (it cured it), title (leave out for the usual words), lines [{text, state (good, bad, suspected, "")}], cost, hours, receipt (what a buyer pays for the paper)
##   next [{name, state}] what is still wrong as far as you know
## actions: done, test (start it and listen)

func build() -> void:
	var c := page(0.56 if tight() else 0.42, true)
	var good: bool = data.get("good", true)
	c.add_child(Kit.icon("fine" if good else "proven", 64, Look.GREEN if good else Look.RED_TEXT))
	c.get_child(0).size_flags_horizontal = SIZE_SHRINK_BEGIN
	c.add_child(heading(data.get("title", "%s fitted" % data.get("part", "Part") if good else "Still not right"), "On the %s." % data.get("car", "car")))
	var l := Kit.col([], 10)
	for x: Dictionary in data.get("lines", []):
		l.add_child(Kit.state_line(x.get("state", ""), x.text))
	Kit.add(l, [Look.S1, Kit.rule(), Look.S1, Kit.pair("Parts", Look.money(data.get("cost", 0))), Kit.pair("Your time", Look.hours(data.get("hours", 0)))])
	if data.get("receipt", 0):
		l.add_child(Kit.pair("A buyer pays for the receipt", Look.money(data.receipt, true), {"color": Look.GREEN}))
	var next: Array = data.get("next", [])
	if next:
		Kit.add(l, [Look.S2, Kit.text("Still to do", "Sub")])
		for x: Dictionary in next:
			l.add_child(Kit.state_line(x.get("state", "suspected"), x.name))
	Kit.add(c, [Kit.tall(Kit.scroll(l)), Kit.row([Kit.button("Carry on", do.bind("done", {}), "Go", "", "done"), Kit.button("Start it and listen", do.bind("test", {}), "Plain", "key", "test")])])

func back() -> void:
	do("done")
