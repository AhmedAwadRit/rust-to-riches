extends Screen
## Every career on this computer.
## data: saves [{id, name, day, cash, cars, played (seconds), saved_at (unix time), broken}], current (id of the one being played)
## actions: load {id}, delete {id} (already confirmed), show_folder, back

var _ask: Screen

func build() -> void:
	var c := page(0.78 if tight() else 0.6)
	var saves: Array = data.get("saves", [])
	c.add_child(heading("Load career", "" if saves else "", null))
	var rows := Kit.col([], 4)
	for s: Dictionary in saves:
		rows.add_child(_line(s))
	if saves.is_empty():
		Kit.add(c, [Look.S3, Kit.empty("No careers yet", "Start one from the main menu. It is saved here at the end of each day."), Kit.grow()])
	else:
		Kit.add(c, [Look.S1, Kit.scroll(rows)])
	Kit.add(c, [Kit.row([Kit.button("Back", back, "Plain", "", "back"), Kit.button("Show the files", do.bind("show_folder", {}), "Quiet", "", "folder"), Kit.grow(), Kit.hints([["ui_accept", "Load"], ["ui_text_delete", "Delete"]] if not Look.on_pad() else [["ui_accept", "Load"]])], Look.S3)])

func _line(s: Dictionary) -> Control:
	var bad: bool = s.get("broken", false)
	var right := Kit.col([], 2)
	right.size_flags_horizontal = SIZE_SHRINK_END
	var name := Kit.text(s.get("name", ""), "Sub", Look.SILVER if bad else Look.IVORY, true)
	var left := Kit.col([name], 2)
	if bad:
		left.add_child(Kit.row([Kit.icon("warning", 24, Look.RED_TEXT), Kit.text("Damaged. The save and its backup cannot be read.", "Body", Look.RED_TEXT, true)], 10))
	else:
		var cars: int = s.get("cars", 0)
		left.add_child(Kit.text("Day %d, %s, %s played" % [s.get("day", 1), Look.count(cars, "car") if cars else "no cars", _long(s.get("played", 0))], "Body", Look.SILVER, true))
		var m := Kit.text(Look.money(s.get("cash", 0)), "FigureLead", Look.RED_TEXT if s.get("cash", 0) < 0 else Look.IVORY)
		m.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		var w := Kit.text("Playing now" if s.id == data.get("current", "") else _when(int(s.get("saved_at", 0))), "Small")
		w.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		Kit.add(right, [m, w])
	var b := Kit.line_button(Kit.row([left, right], Look.S3), func() -> void:
		if not bad:
			do("load", {"id": s.id})
		else:
			Look.sound("ui_refuse"), str(s.id))
	b.gui_input.connect(func(e: InputEvent) -> void:
		if e.is_action_pressed("ui_text_delete"):
			b.accept_event()
			_delete(s))
	var t := Kit.button("", _delete.bind(s), "Plain", "trash", "delete " + str(s.id))
	t.tooltip_text = "Delete"
	t.size_flags_vertical = SIZE_EXPAND_FILL
	return Kit.row([b, t], 4)

func _delete(s: Dictionary) -> void:
	if _ask:
		return
	_ask = load("res://ui/screens/confirm.tscn").instantiate()
	add_child(_ask)
	_ask.open({"title": "Delete %s?" % s.get("name", "this save"), "text": "The file is damaged. It goes to the Recycle Bin." if s.get("broken", false) else "Day %d, %s. The file goes to the Recycle Bin." % [s.get("day", 1), Look.money(s.get("cash", 0))],
		"yes": "Delete it", "no": "Keep it", "danger": true})
	var got: Array = await _ask.action
	_ask.close()
	_ask = null
	if got[0] == "yes":
		do("delete", {"id": s.id})
	else:
		_first("delete " + str(s.id))

static func _long(sec: float) -> String:
	return Look.count(maxi(1, roundi(sec / 60.0)), "minute") if sec < 5400 else Look.count(roundi(sec / 3600.0), "hour")

static func _when(unix: int) -> String:
	if unix <= 0:
		return ""
	var zone: int = Time.get_time_zone_from_system().bias * 60
	var d := Time.get_datetime_dict_from_unix_time(unix + zone)
	var now := Time.get_datetime_dict_from_unix_time(int(Time.get_unix_time_from_system()) + zone)
	var clock := "%d:%02d %s" % [(d.hour + 11) % 12 + 1, d.minute, "am" if d.hour < 12 else "pm"]
	if d.year == now.year and d.month == now.month and d.day == now.day:
		return "Today, " + clock
	return "%s %d, %s" % [["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"][d.month - 1], d.day, clock if d.year == now.year else str(d.year)]
