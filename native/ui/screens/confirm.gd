extends Screen
## A question that has to be answered.
## data: title, text, yes, no, danger (the yes button is red), seconds (answers "no" by itself), wait_text ("Goes back in %d")
## actions: yes, no

var _left := 0.0
var _count: Label

func build() -> void:
	dim(0.72)
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", Look.cut(Look.GRAPHITE, 0, 0, 14))
	p.set_anchors_and_offsets_preset(PRESET_CENTER)
	p.grow_horizontal = GROW_DIRECTION_BOTH
	p.grow_vertical = GROW_DIRECTION_BOTH
	p.custom_minimum_size.x = minf(720, _width() - 64)
	p.set_meta("from", Vector2(0, 16))
	add_child(p)
	var c := Kit.col([], Look.S2)
	p.add_child(Kit.pad(c, Look.S5, Look.S4 + 6, Look.S5, Look.S4 + 6))
	# A wrapping label asks for its height before it knows its width, so it is told the width.
	var w := p.custom_minimum_size.x - Look.S5 * 2
	c.add_child(Kit.minw(Kit.text(data.get("title", ""), "Head", null, true), w))
	if data.get("text", ""):
		c.add_child(Kit.minw(Kit.text(data.text, "Body", Look.SILVER, true), w))
	_left = data.get("seconds", 0.0)
	if _left > 0.0:
		_count = Kit.text("", "Body", Look.IVORY)
		c.add_child(_count)
		_tell()
	var no := Kit.button(data.get("no", "Cancel"), do.bind("no", {}), "Plain", "", "no")
	var yes := Kit.button(data.get("yes", "Yes"), do.bind("yes", {}), "Danger" if data.get("danger", false) else "Go", "", "yes")
	# The safe answer is lit when the other one cannot be undone.
	(no if data.get("danger", false) else yes).set_meta("first", true)
	Kit.add(c, [Look.S1, Kit.row([yes, no], Look.S2)])
	p.reset_size.call_deferred()

func _process(dt: float) -> void:
	if _left <= 0.0:
		re