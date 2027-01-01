extends Screen
## The sum before you pay it, and the receipt after: what you have, every line, the total, and what is left.
## data: title, about, rows [[label, amount]], before, total (added up when left out), after (before less total when left out), yes ("Pay $650"), no ("Not yet"),
##   receipt (it is paid: one button), next (what to do now)
## actions: yes, no. Over another screen: await stack.ask_with("slip", {...})

const Receipt := preload("res://ui/screens/receipt.gd")
const W := 520.0

func total() -> float:
	return float(data.get("total", data.get("rows", []).reduce(func(sum: float, r: Array) -> float: return sum + float(r[1]), 0.0)))

func after() -> float:
	return float(data.get("after", float(data.get("before", 0.0)) - total()))

func build() -> void:
	dim(0.6)
	var paid: bool = data.get("receipt", false)
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", Receipt.Roll.new())
	p.custom_minimum_size.x = W + 80.0
	p.set_anchors_and_offsets_preset(PRESET_CENTER)
	p.grow_horizontal = GROW_DIRECTION_BOTH
	p.grow_vertical = GROW_DIRECTION_BOTH
	p.set_meta("from", Vector2(0, 28))
	add_child(p)
	_lower(p)
	var c := Kit.col([], 6)
	p.add_child(c)
	c.add_child(Kit.minw(Kit.text(data.get("title", ""), "Head", Look.INK, true), W))
	if data.get("about", ""):
		c.add_child(Kit.minw(Kit.text(data.about, "Body", Look.INK_SOFT, true), W))
	c.add_child(_dash())
	if data.has("before"):
		c.add_child(_line("You had" if paid else "You have", Look.money(data.before), Look.INK_SOFT))
	for r: Array in data.get("rows", []):
		c.add_child(_line(str(r[0]), _less(float(r[1])), Look.INK))
	c.add_child(_dash())
	c.add_child(_line("Paid" if paid else "Total", _less(total()), Look.INK, "FigureLead"))
	if data.has("before") or data.has("after"):
		var left := after()
		var low := left < maxf(100.0, float(data.get("before", 0.0)) * 0.1)
		c.add_child(_line("Left in your pocket", Look.money(left), Look.INK_RED if low else Look.INK_GREEN, "FigureLead"))
		if low:
			c.add_child(_said("warning", "You do not have that much." if left < 0.0 else "That leaves you very little to work with.", Look.INK_RED))
	if data.get("next", ""):
		c.add_child(Kit.gap(Look.S1))
		c.add_child(_said("right", data.next, Look.INK))
	var yes := Kit.button(data.get("yes", "OK" if paid else "Pay %s" % Look.money(total())), do.bind("yes", {}), "PaperGo", "", "yes")
	yes.set_meta("first", true)
	var row := Kit.row([yes], Look.S2)
	if not paid:
		row.add_child(Kit.button(data.get("no", "Not yet"), do.bind("no", {}), "PaperPlain", "", "no"))
	Kit.add(c, [Look.S2, row])

## What goes out has a minus. Something taken off the price comes back with a plus.
func _less(v: float) -> String:
	return Look.money(-v, true) if absf(v) >= 0.5 else "$0"

func _line(what: String, sum: String, color: Color, style := "Figure") -> Control:
	var a := Kit.text(what, "Strong" if style == "FigureLead" else "Body", Look.INK if style == "FigureLead" else color, true)
	a.size_flags_vertical = SIZE_SHRINK_CENTER
	var b := Kit.text(sum, style, color)
	b.size_flags_vertical = SIZE_SHRINK_CENTER
	return Kit.row([a, b], Look.S3)

func _said(icon_id: String, s: String, color: Color) -> Control:
	var i := Kit.icon(icon_id, 22, color)
	i.size_flags_vertical = SIZE_SHRINK_BEGIN
	return Kit.row([i, Kit.words(s, W - 40.0, "text", Look.T_BODY, color, true)], 12)

func _dash() -> Control:
	var d := Kit.gap(18)
	d.draw.connect(func() -> void:
		var x := 0.0
		while x < d.size.x:
			d.draw_rect(Rect2(x, 8, minf(8, d.size.x - x), 2), Look.INK_SOFT)
			x += 14)
	return d

func back() -> void:
	do("yes" if data.get("receipt", false) else "no")
