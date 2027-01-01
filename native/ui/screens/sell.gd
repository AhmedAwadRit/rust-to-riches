extends Screen
## Putting a car up for sale: the price, and what you tell people. Also shows a car that is already out on the lot.
## data: title, paid, spent, lo, hi, price, verdict (Callable(price, told ids) -> sentence), faults [{id, name, off}] (what you know and could admit), told [ids]
##   work [{name, cost, tool (price of a tool you would have to buy for it), gain}] what you could still do to it, going by what you know, and done (what it should fetch after all of that)
##   scrap (what the yard pays), listed (it is out on the lot), visits [{id, name, title, note}] people waiting to see it
## actions: list {price, told}, scrap, unlist, meet {id}, back

var _price := NAN
var _told := {}
var _verdict: Label
var _gain: Label
var _go: Button
var _change := false

func open(d := {}) -> void:
	_price = d.get("price", 0)
	for id: String in d.get("told", []):
		_told[id] = true
	super(d)

func build() -> void:
	var c := page(0.72 if tight() else 0.56)
	c.add_child(heading(data.get("title", ""), "You paid %s and spent %s on it." % [Look.money(data.get("paid", 0)), Look.money(data.get("spent", 0))]))
	if data.get("listed", false) and not _change:
		_out(c)
		return
	var scale := PriceScale.make(data.get("lo", 0), data.get("hi", 1000), _price, [{"at": data.get("paid", 0) + data.get("spent", 0), "text": "It cost you", "kind": "limit"}])
	scale.moved.connect(func(v: float) -> void:
		_price = v
		_words())
	_verdict = Kit.text("", "Body", null, true)
	_gain = Kit.text("", "Figure")
	var all := Kit.col([], 4)
	var faults: Array = data.get("faults", [])
	if faults:
		Kit.add(all, [Kit.text("What is wrong with it", "Sub"), Kit.text("Tell people and they pay less. Keep it quiet and it may come back with them.", "Small", null, true), 4])
		for f: Dictionary in faults:
			var r := OptionRow.choice(f.name, [["Keep it quiet", false], ["Tell them, %s less" % Look.money(f.off), true]], _told.has(f.id), func(on: bool) -> void:
				if on:
					_told[f.id] = true
				else:
					_told.erase(f.id)
				_words())
			all.add_child(r)
	else:
		all.add_child(Kit.text("You know of nothing wrong with it. That is not the same as nothing being wrong.", "Body", Look.SILVER, true))
	var work: Array = data.get("work", [])
	if work:
		Kit.add(all, [Kit.gap(Look.S1), Kit.text("Work that would raise the price", "Sub"), Kit.text("Going by what you know about it. All of it done, it should bring about %s." % Look.money(data.get("done", 0)), "Small", null, true), 4])
		for w: Dictionary in work:
			all.add_child(_job(w))
	_go = Kit.button("", func() -> void: do("list", {"price": _price, "told": _told.keys()}), "Go", "", "list")
	Kit.add(c, [scale, Kit.row([_verdict, _gain], Look.S3), Kit.tall(Kit.scroll(all)), Kit.row([_go, Kit.button("Scrap it for %s" % Look.money(data.get("scrap", 0)), do.bind("scrap", {}), "Plain", "", "scrap"), Kit.button("Back", func() -> void:
		if _change:
			_change = false
			rebuild()
		else:
			back(), "Quiet", "", "back")])])
	_words()

## One job: what it takes, and what it adds. In grey if the parts cost more than it brings.
func _job(w: Dictionary) -> Control:
	var takes := Kit.text("%s in parts" % Look.money(w.cost) if w.cost >= 1.0 else "%s for the tool" % Look.money(w.tool) if w.get("tool", 0) else "Costs nothing", "Small")
	var adds := Kit.text(Look.money(w.gain, true), "Figure", Look.GREEN if w.gain > w.cost else Look.SILVER)
	adds.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	for l: Label in [takes, adds]:
		l.size_flags_horizontal = SIZE_SHRINK_END
		l.size_flags_vertical = SIZE_SHRINK_CENTER
	return Kit.pad(Kit.row([Kit.text(w.name, "Body", null, true), takes, Kit.minw(adds, 110)], Look.S2), 16, 5, 16, 5)

func _words() -> void:
	var say: Variant = data.get("verdict")
	_verdict.text = say.call(_price, _told.keys()) if say is Callable and say.is_valid() else ""
	var gain: float = _price - data.get("paid", 0) - data.get("spent", 0)
	_gain.text = Look.money(gain, true)
	_gain.add_theme_color_override("font_color", Look.GREEN if gain >= 0 else Look.RED_TEXT)
	_go.text = "Put it out for %s" % Look.money(_price)

func _out(c: Control) -> void:
	var visits: Array = data.get("visits", [])
	c.add_child(Kit.row([Kit.icon("tag", 30, Look.IVORY), Kit.text("Out on the lot for %s" % Look.money(data.get("price", 0)), "Sub", null, true)], 12))
	var l := Kit.col([], 4)
	if visits.is_empty():
		l.add_child(Kit.text("Nobody is here to see it right now. People come overnight.", "Body", Look.SILVER, true))
	for v: Dictionary in visits:
		var b := Kit.line_button(Kit.row([Kit.icon("person", 32), Kit.col([Kit.text(v.name, "Strong", null, true), Kit.text(v.get("title", "") + (". " + v.note if v.get("note", "") else ""), "Small", null, true)], 2), Kit.text("Meet them", "Strong", Look.ORANGE)], Look.S2), do.bind("meet", {"id": v.id}), "meet " + v.id)
		b.set_meta("first", true)
		l.add_child(b)
	Kit.add(c, [Kit.tall(Kit.scroll(l)), Kit.row([Kit.button("Change the price", func() -> void:
		_change = true
		rebuild(), "Plain", "", "change"), Kit.button("Take it back inside", do.bind("unlist", {}), "Plain", "", "unlist"), Kit.button("Back", back, "Quiet", "", "back")])])

func refresh(d := {}) -> void:
	_change = false
	super(d)
