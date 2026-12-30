extends Screen
## What you just paid, torn off a roll.
## data: shop, address, day, lines [[what, amount]], total, cash (what you have left), note, stamp ("Paid" when left out)
## actions: done

class Roll extends StyleBox:
	func _init() -> void:
		content_margin_left = 40
		content_margin_right = 40
		content_margin_top = 44
		content_margin_bottom = 52
	func _draw(to: RID, r: Rect2) -> void:
		var p := PackedVector2Array([r.position, r.position + Vector2(r.size.x, 0), r.end])
		var n := int(r.size.x / 12.0)
		for i in range(n * 2 - 1, 0, -1):
			p.append(Vector2(r.position.x + r.size.x * i / (n * 2.0), r.end.y - (8.0 if i % 2 else 0.0)))
		p.append(Vector2(r.position.x, r.end.y))
		RenderingServer.canvas_item_add_polygon(to, p, PackedColorArray([Color("f3f1ea")]))

func build() -> void:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", Roll.new())
	p.custom_minimum_size.x = 500
	p.anchor_left = 0.5
	p.anchor_right = 0.5
	p.anchor_top = 0.5
	p.anchor_bottom = 0.5
	p.grow_horizontal = GROW_DIRECTION_BOTH
	p.grow_vertical = GROW_DIRECTION_BOTH
	p.set_meta("from", Vector2(0, 40))
	add_child(p)
	var c := Kit.col([], 6)
	p.add_child(c)
	for l: Array in [[data.get("shop", ""), "FigureLead"], [data.get("address", ""), "FigureSmall"], ["Day %d" % data.get("day", 1), "FigureSmall"]]:
		if l[0]:
			var t := Kit.minw(Kit.text(l[0], l[1], Look.INK, true), 420) as Label
			t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			c.add_child(t)
	c.add_child(_dash())
	for l: Array in data.get("lines", []):
		var a := Kit.text(l[0], "FigureSmall", Look.INK, true)
		var b := Kit.text(Look.money(l[1]), "FigureSmall", Look.INK)
		b.size_flags_vertical = SIZE_SHRINK_BEGIN
		c.add_child(Kit.row([a, b]))
	c.add_child(_dash())
	var tot := Kit.text("Total", "FigureLead", Look.INK, true)
	c.add_child(Kit.row([tot, Kit.text(Look.money(data.get("total", 0)), "FigureLead", Look.INK)]))
	if data.has("cash"):
		c.add_child(Kit.row([Kit.text("Left in your pocket", "FigureSmall", Look.INK_SOFT, true), Kit.text(Look.money(data.cash), "FigureSmall", Look.INK_SOFT)]))
	if data.get("note", ""):
		var n := Kit.minw(Kit.text(data.note, "FigureSmall", Look.INK, true), 420) as Label
		n.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		Kit.add(c, [Look.S1, n])
	var ok := Kit.button("Pocket it", do.bind("done", {}), "PaperGo", "", "done")
	ok.size_flags_horizontal = SIZE_SHRINK_CENTER
	Kit.add(c, [Look.S2, ok])

func _dash() -> Control:
	var d := Kit.gap(18)
	d.draw.connect(func() -> void:
		var x := 0.0
		while x < d.size.x:
			d.draw_rect(Rect2(x, 8, minf(8, d.size.x - x), 2), Look.INK_SOFT)
			x += 14)
	return d

func back() -> void:
	do("done")
