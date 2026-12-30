extends Screen
## A question that has to be answered.
## data: title, text, yes, no ("" for a message with one button), danger (the yes button is red), calm (no is the one you are on), seconds (answers "no" by itself), wait_text ("Goes back in %d")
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
	var yes := Kit.button(data.get("yes", "Yes"), do.bind("yes", {}), "Danger" if data.get("danger", false) else "Go", "", "yes")
	var r := Kit.row([yes], Look.S2)
	if not _message():
		var no := Kit.button(data.get("no", "Cancel"), do.bind("no", {}), "Plain", "", "no")
		r.add_child(no)
		# The safe answer is lit when the other one cannot be undone.
		(no if data.get("danger", false) or data.get("calm", false) else yes).set_meta("first", true)
	Kit.add(c, [Look.S1, r])
	p.reset_size.call_deferred()

func _process(dt: float) -> void:
	if _left <= 0.0:
		return
	_left -= dt
	if _left <= 0.0:
		back()
	else:
		_tell()

func _tell() -> void:
	_count.text = str(data.get("wait_text", "%d seconds left")) % ceili(_left)

## Something to read and close, with nothing to decide.
func _message() -> bool:
	return data.get("no", "Cancel") == ""

func back() -> void:
	do("yes" if _message() else "no")
