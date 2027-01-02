extends Screen
## The end of a career: either the landlord changed the locks, or the place is yours.
## data: kind ("broke", "yours"), name, day, profit, sold, best {name, profit}, secrets, rank
## actions: go_on (only when it is yours), new_career, load_career, title

func build() -> void:
	var good: bool = data.get("kind", "broke") == "yours"
	dim(0.4 if good else 0.7)
	var c := page(0.7 if tight() else 0.5)
	var k := size.y < 900
	Kit.add(c, [0 if k else Look.S5, Kit.text("It is yours" if good else "The landlord changed the locks", "Title" if k or not good else "Huge", null, true),
		Kit.text("The building, the lot, the sign, the drain that smells. %s, and nobody to pay rent to." % data.get("name", "") if good else "The rent was due and there was nothing left to sell. %s closed on day %d." % [data.get("name", "The garage"), data.get("day", 1)], "Lead", Look.SILVER, true), Look.S2 if k else Look.S4])
	var p: float = data.get("profit", 0)
	Kit.add(c, [Kit.pair("It took you" if good else "You lasted", Look.count(int(data.get("day", 1)), "day")), Kit.pair("Cars sold", str(int(data.get("sold", 0)))), Kit.pair("Profit on them", Look.money(p), {"color": Look.GREEN if p >= 0 else Look.RED_TEXT})])
	var best: Dictionary = data.get("best", {})
	if best:
		c.add_child(Kit.pair("Best, a %s" % best.name, Look.money(best.profit)))
	Kit.add(c, [Kit.pair("Things you kept quiet", str(int(data.get("secrets", 0)))), Kit.pair("They call you", data.get("rank", "")), Kit.grow()])
	if not good:
		c.add_child(Kit.text("You can still save it: turn on \"A helping hand\" in the settings, under Gameplay, and load this career again.", "Body", Look.SILVER, true))
	var r := Kit.row([], Look.S2)
	if good:
		r.add_child(Kit.button("Open up tomorrow", do.bind("go_on", {}), "Go", "", "go_on"))
	else:
		r.add_child(Kit.button("Start again", do.bind("new_career", {}), "Go", "", "new_career"))
		r.add_child(Kit.button("Load career", do.bind("load_career", {}), "Plain", "", "load_career"))
	r.add_child(Kit.button("Main menu", do.bind("title", {}), "Plain", "", "title"))
	c.add_child(r)

func back() -> void:
	pass
