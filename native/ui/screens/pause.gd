extends Screen
## The game stands still.
## data: name, day, cash, hours_left, day_hours (10), can_save (false while you are at a seller's or in an auction), why_not, saved_ago (seconds since the last save, below zero when unknown), free (free workshop: no career)
##   tutorial (words for "Play the tutorial again"; "" leaves it out)
##   another (free workshop: you may choose one more car)
## actions: resume, another, save, load_career, settings, notebook, goals, finances, handbook, tutorial, title, exit

func build() -> void:
	var strip := PanelContainer.new()
	strip.add_theme_stylebox_override("panel", Look.flat(Color(Look.CARBON, 0.93)))
	strip.anchor_bottom = 1.0
	strip.offset_right = minf(712, _width() * 0.47)
	strip.set_meta("from", Vector2(-32, 0))
	add_child(strip)
	var free: bool = data.get("free", false)
	var edge := Look.S7 if not tight() else Look.S6
	var k := clampf((size.y - 330) / 900.0, 0.62, 1.0)
	var top := Kit.col([Kit.text("Paused" if free else data.get("name", ""), "Title", null, true)], 0)
	if free:
		top.add_child(Kit.text("Free workshop. Nothing here is saved.", "Body", Look.SILVER, true))
	else:
		top.add_child(Kit.text("Day %d, %s left" % [data.get("day", 1), Look.hours(data.get("hours_left", 0))], "Body", Look.SILVER, true))
	var no: bool = not data.get("can_save", true)
	var items := [{"id": "resume", "text": "Continue"}]
	if not free:
		items += [{"id": "notebook", "text": "Notebook"}, {"id": "goals", "text": "Goals"}, {"id": "finances", "text": "Money"}, {"id": "handbook", "text": "Mechanic's handbook"},
			{"id": "save", "text": "Save", "note": data.get("why_not", "You cannot save here.") if no else _ago(), "disabled": no, "gap": true}, {"id": "load_career", "text": "Load career"}]
	else:
		if data.get("another", true):
			items.append({"id": "another", "text": "Another car"})
		items.append({"id": "handbook", "text": "Mechanic's handbook"})
	var again: String = data.get("tutorial", "" if free else "Play the tutorial again")
	if again:
		items.append({"id": "tutorial", "text": again})
	items += [{"id": "settings", "text": "Settings"}, {"id": "title", "text": "Main menu" if free else "Save and go to the main menu", "gap": true}, {"id": "exit", "text": "Exit game" if free else "Save and exit"}]
	if no and not free:
		items[-2].text = "Main menu"
		items[-1].text = "Exit game"
	var m := GaugeMenu.make(items, "Menu", k * 0.92)
	m.chosen.connect(func(id: String) -> void: do(id))
	strip.add_child(Kit.pad(Kit.col([top, Look.S4 * k, m]), edge, int(HEAD) + 14, Look.S3, Look.S3))

func _ago() -> String:
	var s: float = data.get("saved_ago", -1.0)
	if s < 0.0:
		return ""
	return "Saved just now" if s < 60.0 else "Saved %s ago" % Look.count(int(s / 60.0), "minute") if s < 5400.0 else "Saved %s ago" % Look.count(roundi(s / 3600.0), "hour")

func back() -> void:
	do("resume")

## The button that stopped the game goes on with it. On the keyboard that is Escape, which closes every screen anyway; a controller has Menu for it.
func _unhandled_input(e: InputEvent) -> void:
	if e.is_action_pressed("cancel") and not e.is_action_pressed("ui_cancel") and not closing and is_visible_in_tree() and _in_front():
		get_viewport().set_input_as_handled()
		Look.sound("ui_back")
		back()
		return
	super(e)

## No question and no other screen lies over it.
func _in_front() -> bool:
	return get_parent().get_children().all(func(n: Node) -> bool: return not n is Screen or n.get_index() <= get_index() or (n as Screen).closing)
