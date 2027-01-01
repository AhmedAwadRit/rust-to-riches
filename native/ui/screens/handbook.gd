extends Screen
## The mechanic's handbook: every short lesson of the game, to read again whenever you like.
## data: lessons [{id, name, icon, done, lines [..] (may hold {key:use}), keys [[action, words]], again (it can be shown once more in the garage)}], current (open at this one)
## actions: again {id}, back

var _at := 0
var _page: VBoxContainer

func open(d := {}) -> void:
	_at = maxi(0, d.get("lessons", []).find_custom(func(l: Dictionary) -> bool: return l.id == d.get("current", "")))
	super(d)

func build() -> void:
	dim(0.35)
	var c := paper(1280, room(880))
	var all: Array = data.get("lessons", [])
	if all.is_empty():
		Kit.add(c, [Kit.text("Mechanic's handbook", "Head", Look.INK), Look.S2, Kit.empty("Nothing in it yet", "Whatever you learn in the garage is written down here.", true), Kit.grow(), Kit.row([Kit.button("Close", back, "PaperPlain", "", "back")])])
		return
	_at = clampi(_at, 0, all.size() - 1)
	var index := Kit.col([], 2)
	for i in all.size():
		var l: Dictionary = all[i]
		var done: bool = l.get("done", false)
		var r := Kit.row([Kit.icon(l.get("icon", "wrench"), 26, Look.INK), Kit.text(l.name, "Body", Look.INK, true), Kit.icon("fine", 20, Look.INK_GREEN if done else Color(0, 0, 0, 0))], 12)
		var b := Kit.line_button(r, _turn.bind(i), "lesson " + str(l.id), "PaperRow", i == _at)
		if i == _at:
			b.set_meta("first", true)
		b.focus_entered.connect(func() -> void:
			if i != _at:
				_turn(i))
		index.add_child(b)
	var n := all.filter(func(l: Dictionary) -> bool: return l.get("done", false)).size()
	var left := Kit.col([Kit.text("Mechanic's handbook", "Head", Look.INK, true), Kit.text("%d of %d learned" % [n, all.size()], "Small", Look.INK_SOFT), Look.S1, Kit.scroll(index)], 4)
	left.size_flags_vertical = SIZE_EXPAND_FILL
	left.size_flags_stretch_ratio = 0.72
	var fold := Kit.rule(Look.INK_LINE)
	fold.size_flags_vertical = SIZE_EXPAND_FILL
	c.add_child(Kit.tall(Kit.row([left, fold, Kit.wide(Kit.scroll(_lesson(all[_at])))], Look.S4)))
	var row := Kit.row([], Look.S2)
	if all[_at].get("again", false):
		row.add_child(Kit.button("Show me again", do.bind("again", {"id": all[_at].id}), "PaperGo", "eye", "again"))
	row.add_child(Kit.button("Close", back, "PaperPlain", "", "back"))
	c.add_child(row)

func _turn(i: int) -> void:
	if i == _at:
		return
	_at = i
	Look.sound("ui_page")
	rebuild()

func _lesson(l: Dictionary) -> Control:
	var wide := minf(1280.0, _width() - 48.0) * 0.5 - 40.0
	var c := Kit.col([Kit.row([Kit.icon(l.get("icon", "wrench"), 44, Look.INK), Kit.text(l.name, "Head", Look.INK, true)], Look.S2)], Look.S2)
	if l.get("done", false):
		c.add_child(Kit.row([Kit.icon("fine", 20, Look.INK_GREEN), Kit.text("You know this one", "Small", Look.INK_GREEN)], 8))
	for s: Variant in l.get("lines", []):
		c.add_child(Kit.words(str(s), wide, "text", Look.T_BODY, Look.INK, true))
	var keys: Array = l.get("keys", [])
	if keys:
		Kit.add(c, [Kit.rule(Look.INK_LINE), Kit.text("Keys", "Sub", Look.INK)])
		for k: Array in keys:
			c.add_child(Kit.row([KeyGlyph.make(k[0], 32, true), Kit.text(k[1], "Body", Look.INK, true)], 14))
	return c

func _unhandled_input(e: InputEvent) -> void:
	var n: int = data.get("lessons", []).size()
	var d := 1 if e.is_action_pressed("tool_next") or e.is_action_pressed("ui_page_down") else -1 if e.is_action_pressed("tool_prev") or e.is_action_pressed("ui_page_up") else 0
	if n > 1 and d and not closing:
		get_viewport().set_input_as_handled()
		_turn(posmod(_at + d, n))
		return
	super(e)
