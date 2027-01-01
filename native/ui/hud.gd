class_name Hud extends CanvasLayer
## What you see while you play: your money, what to do next, which keys work here, and a word beside the thing it is about.
## Every part takes a dictionary or a few words. An empty one takes it away again. Details in docs/UI_DESIGN_SYSTEM.md.

const Marks := preload("res://ui/hud_marks.gd")
const EDGE := 48.0
const FEED := 6.0             ## seconds a line about money stays
const HOLD := 0.6            ## seconds the hint button is held to put the list of keys away
const BESIDE := "beside_hud"  ## group of a screen that leaves you walking, such as the toolbox: the HUD stays, but not what is about aiming

var root := Control.new()     ## hidden while a screen is open
var top := CanvasLayer.new()  ## above every screen: money, the objective and the news
var over := Control.new()     ## all of that is in here
var _near := Control.new()    ## what is about the thing you look at
var _quiet := false
var _covered := false
var _beside := false
var _aim := Aim.new()
var _prompt := PanelContainer.new()
var _prompt_key: KeyGlyph
var _prompt_now := {}
var _gauge := Gauge.new()
var _tool := PanelContainer.new()
var _keys := PanelContainer.new()
var _keys_left := false
var _keys_now: Array = []
var _status := VBoxContainer.new()
var _purse := PanelContainer.new()
var _money: Label
var _when: Label
var _day: DayScale
var _free := false
var _cash := NAN
var _cash_shown := 0.0
var _count: Tween
var _feed := VBoxContainer.new()
var _lines: Array[Dictionary] = []  ## of the feed, oldest first: {n, t, node}
var _toasts := VBoxContainer.new()
var _hold := -1.0 ## how long the hint button of a controller has been down
var _goal := PanelContainer.new()
var _goal_now := {}
var _goal_bar: Steps
var _pointer: Marks.Pointer
var _spot: Marks.Spot
var _sub := PanelContainer.new()
var _sub_t := 0.0
var _list := VBoxContainer.new()
var _list_low := false
var _prog := PanelContainer.new()
var _prog_bar: Bar
var _prog_text: Label
var _tags: Array = []
var _tag_layer := Tags.new()
var _part := PanelContainer.new()
var _part_now := {}
var _gauge_t := 0.0

func _init() -> void:
	layer = 5
	top.layer = 12 # the screens are on 10

func _ready() -> void:
	root.theme = Look.theme()
	over.theme = root.theme
	add_child(root)
	add_child(top)
	top.add_child(over)
	for c: Control in [root, over]:
		c.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.resized.connect(_resized)
	_pointer = Marks.Pointer.new()
	_spot = Marks.Spot.new()
	_pointer.hud = self
	_spot.hud = self
	_gauge.hud = self
	_tag_layer.hud = self
	for c: Control in [_tag_layer, _pointer, _near]:
		c.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		c.mouse_filter = Control.MOUSE_FILTER_IGNORE
		root.add_child(c)
	for c: Control in [_aim, _gauge]:
		c.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		c.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_near.add_child(c)
	_plate(_prompt, 0.88, 7.0, 16.0, 10.0, _near)
	_plate(_part, 0.92, 7.0, 16.0, 10.0, _near)
	_plate(_tool, 0.88, 7.0, 18.0, 12.0)
	_tool.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT, Control.PRESET_MODE_MINSIZE, int(EDGE))
	_tool.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_tool.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_plate(_keys, 0.72, 7.0, 16.0, 10.0)
	_keys.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT, Control.PRESET_MODE_MINSIZE, int(EDGE))
	_keys.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_keys.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_build_status()
	_plate(_goal, 0.92, 7.0, 16.0, 12.0, over)
	_toasts.add_theme_constant_override("separation", 8)
	_toasts.mouse_filter = Control.MOUSE_FILTER_IGNORE
	over.add_child(_toasts)
	_spot.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_spot.mouse_filter = Control.MOUSE_FILTER_IGNORE
	over.add_child(_spot)
	_plate(_sub, 0.84, 0.0, 24.0, 14.0)
	_sub.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	_sub.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_sub.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_sub.offset_bottom = -EDGE - 24
	_sub.offset_top = -EDGE - 24
	_list.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	_list.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_list.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(_list)
	_plate(_prog, 0.88, 7.0, 24.0, 14.0)
	_prog.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	_prog.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_prog.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_prog.offset_bottom = -EDGE - 150
	_prog.offset_top = -EDGE - 150
	_prog_text = Kit.text("", "Body")
	_prog_bar = Bar.new()
	_prog.add_child(Kit.col([_prog_text, _prog_bar], 10))
	for p: Control in [_prompt, _tool, _keys, _sub, _prog, _part, _goal]:
		p.visible = false
	visibility_changed.connect(func() -> void:
		if not visible:
			_forget()
		_show())
	var set_ := Look.settings()
	if set_:
		set_.changed.connect(func(section: String, _k: String) -> void:
			if section == "gameplay":
				_show_keys()
			elif section == "controls":
				_build_goal())
		set_.device_changed.connect(func(_p: bool) -> void: _build_goal())
	_show()

## Another career starts with an empty screen.
func _forget() -> void:
	keys([])
	objective({})
	pointer({})
	spotlight("")
	tool({})
	work_hover({})
	for l in _lines:
		l.node.queue_free()
	_lines.clear()
	_cash = NAN

func _plate(p: PanelContainer, a: float, cut: float, h: float, v: float, to: Control = root) -> void:
	p.add_theme_stylebox_override("panel", Look.cut(Color(Look.CARBON, a), h, v, cut))
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	to.add_child(p)

# ---------- aiming ----------

## dot, open (something is in reach), none
func crosshair(kind: String) -> void:
	_aim.kind = kind
	_aim.queue_redraw()

## {action, verb, name, detail, hold, blocked}: "[E] Open the hood". `hold` is 0 for a tap or the seconds to hold. {} takes it away.
func prompt(d := {}) -> void:
	if d.is_empty():
		_prompt.visible = false
		_prompt_now = {}
		_aim.line = false
		crosshair("dot")
		return
	if d == _prompt_now:
		return
	var fresh := not _prompt.visible
	_prompt_now = d.duplicate()
	for k in _prompt.get_children():
		_prompt.remove_child(k)
		k.queue_free()
	var blocked: String = d.get("blocked", "")
	_prompt_key = KeyGlyph.make(d.get("action", "interact"), 34)
	_prompt_key.dim = blocked != ""
	var words := "%s %s" % [d.get("verb", "Use"), d.get("name", "")]
	if d.get("hold", 0.0) > 0.0 and not blocked:
		words = "Hold to %s %s" % [str(d.get("verb", "use")).to_lower(), d.get("name", "")]
	var c := Kit.col([Kit.text(words.strip_edges(), "Strong", Look.SILVER if blocked else Look.IVORY)], 1)
	if blocked:
		c.add_child(Kit.row([Kit.icon("lock", 20, Look.RED_TEXT), Kit.text(blocked, "Small", Look.RED_TEXT)], 8))
	elif d.get("detail", ""):
		c.add_child(Kit.text(d.detail, "Small"))
	var r := Kit.row([_prompt_key, c], 14)
	_prompt.add_child(r)
	_prompt_key.size_flags_vertical = Control.SIZE_SHRINK_BEGIN if c.get_child_count() > 1 else Control.SIZE_SHRINK_CENTER
	_prompt.reset_size()
	_prompt.position = root.size * 0.5 + Vector2(52, 30)
	_prompt.visible = true
	_aim.line = true
	crosshair("open")
	if fresh:
		Kit.enter(_prompt, Vector2(-8, 0), 0.0, Look.FAST)

## How far a held key has got, 0 to 1.
func hold(k: float) -> void:
	if is_instance_valid(_prompt_key):
		_prompt_key.hold = clampf(k, 0, 1)

# ---------- the tool ----------

## {id, name, size ("13 mm") or socket (13.0), loosen (true: undoing), left (uses left in a can), note}. It stays while the tool is in your hand. {} puts it away.
## Takes what WorkMode.tool_changed sends as it is.
func tool(d := {}) -> void:
	if d.is_empty():
		_tool.visible = false
		_over_tool()
		return
	for k in _tool.get_children():
		_tool.remove_child(k)
		k.queue_free()
	var c := Kit.col([Kit.text(d.get("name", ""), "Strong")], 1)
	var small := Kit.row([], 14)
	var size: String = d.get("size", "")
	if size == "" and float(d.get("socket", 0.0)) > 0.0:
		size = "%s mm" % str(d.socket).trim_suffix(".0")
	if size:
		small.add_child(Kit.text(size, "FigureSmall", Look.IVORY))
	if d.has("loosen") and d.get("kind", "driver") == "driver":
		small.add_child(Kit.row([Kit.icon("loose" if d.loosen else "tight", 22, Look.SILVER), Kit.text("Undoing" if d.loosen else "Tightening", "Small")], 6))
	if int(d.get("left", -1)) >= 0:
		small.add_child(Kit.text("%d uses left" % int(d.left), "Small"))
	if d.get("note", ""):
		small.add_child(Kit.text(d.note, "Small"))
	if small.get_child_count():
		c.add_child(small)
	_tool.add_child(Kit.row([Kit.icon(d.get("id", "hand"), 40), c], 16))
	_tool.reset_size()
	_tool.visible = true
	_over_tool()

## The list of keys stands on top of the tool in your hand, not in front of it.
func _over_tool() -> void:
	var up := EDGE + (_tool.get_combined_minimum_size().y + 10.0 if _tool.visible and not _keys_left else 0.0)
	_keys.set_anchors_preset(Control.PRESET_BOTTOM_LEFT if _keys_left else Control.PRESET_BOTTOM_RIGHT)
	_keys.grow_horizontal = Control.GROW_DIRECTION_END if _keys_left else Control.GROW_DIRECTION_BEGIN
	_keys.offset_left = EDGE if _keys_left else -EDGE
	_keys.offset_right = _keys.offset_left
	_keys.offset_bottom = -up
	_keys.offset_top = -up
	_keys.reset_size()

## What the keys do here: [["horn", "Horn"], ...]. It stays until another list comes; [] takes it away. `left`: at a car the part in your hand is on the right.
## The same list again changes nothing. The seconds are no longer used.
func keys(list := [], _seconds := 0.0, left := false) -> void:
	if list == _keys_now and left == _keys_left:
		return
	var fresh := _keys_now.is_empty()
	_keys_now = list.duplicate(true)
	_keys_left = left
	for k in _keys.get_children():
		_keys.remove_child(k)
		k.queue_free()
	if list.is_empty():
		_keys.visible = false
		return
	var half := list.size() if list.size() <= 8 else ceili(list.size() / 2.0)
	var cols := Kit.row([], Look.S4)
	for part: Array in [list.slice(0, half), list.slice(half)]:
		if part:
			cols.add_child(Kit.col(part.map(_key_line), 3))
	_keys.add_child(cols)
	_show_keys()
	if fresh and _keys.visible:
		Kit.enter(_keys, Vector2.ZERO)

func _key_line(h: Array) -> Control:
	var l := Kit.text(h[1], "Small")
	if Look.font("text").get_string_size(h[1], HORIZONTAL_ALIGNMENT_LEFT, -1, Look.T_SMALL).x > 330.0:
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.custom_minimum_size.x = 330
	return Kit.row([KeyGlyph.make(h[0], 26), l], 10)

## The same place with other words: the engine that F started is now one that F stops.
func keys_again(list: Array) -> void:
	if _keys_now:
		keys(list, 0.0, _keys_left)

func _show_keys() -> void:
	_keys.visible = not _keys_now.is_empty() and not _beside and bool(Look.setting("gameplay", "legend", true))
	_over_tool()

## F1 puts the list of keys away, and brings it back. The game remembers it. A controller has no button left for it: there the hint button does it when
## it is held, wherever there is a hint. In the driver's seat the same button winds the window.
func _input(e: InputEvent) -> void:
	if not visible or not InputMap.has_action("legend"):
		return
	if e is InputEventJoypadButton and e.is_action("next_job"):
		_hold = 0.0 if e.pressed and _keys_now.any(func(k: Array) -> bool: return k[0] == "next_job") else -1.0
	if e.is_action_pressed("legend"):
		get_viewport().set_input_as_handled()
		switch_keys()

func switch_keys() -> void:
	var set_ := Look.settings()
	if set_ == null:
		return
	var on := not bool(set_.get_value("gameplay", "legend", true))
	set_.set_value("gameplay", "legend", on)
	set_.save()
	_drop_toast("legend")
	if not on:
		toast(("Hold %s again to bring the keys back" % Controls.words("next_job", true)) if Look.on_pad() else "%s brings the keys back" % Controls.words("legend", false), "", 3.5)
		_toasts.get_child(-1).set_meta("id", "legend")

## What was said before has been heard. Something new begins.
func hush() -> void:
	for k in _toasts.get_children():
		if k.get_meta("id", "") != "legend":
			_toasts.remove_child(k)
			k.queue_free()

func _drop_toast(id: String) -> void:
	for k in _toasts.get_children():
		if k.get_meta("id", "") == id:
			_toasts.remove_child(k)
			k.queue_free()

## Another career: what was said and paid in the last one does not belong here.
func fresh() -> void:
	for k in _toasts.get_children():
		_toasts.remove_child(k)
		k.queue_free()
	for l: Dictionary in _lines:
		l.node.queue_free()
	_lines.clear()
	say("")

## {size ("13 mm"), turn (0 out, 1 all the way in), tight (1 is right, above is too much), torque (Nm now), target (Nm), state, loosen, stop (0..1, how far this round goes), at (Vector2 on screen or Vector3 in the world)}. {} takes it away.
## Takes what WorkMode.turning sends as it is; size, target and place then come from the last work_hover. Goes away by itself when nothing turns.
func fastener(d := {}) -> void:
	if d:
		d = d.duplicate()
		for k: String in ["size", "at", "state"]:
			if not d.has(k) and _part_now.get("kind", "") == "fastener" and _part_now.has(k):
				d[k] = _part_now[k]
		if not d.has("target") and _part_now.get("torque", 0.0) and not d.get("loosen", false):
			d.target = _part_now.torque
		if d.get("goal", {}):
			d.stop = d.goal.get("stop", 1.0)
		_gauge_t = 1.4 if d.has("id") else INF
		_gauge.modulate.a = 1.0
	_part.visible = false if d else _part_now.size() > 0
	_gauge.info = d
	_gauge.queue_redraw()

## What the hand is over while you work: takes WorkMode.hover_changed as it is.
## {kind (part, fastener), name, size, torque, verb, can, why, tool_ok, tool_why, trouble, about, at,
##  lines [[label, value, state ("", good, warn, bad)]] (then size, torque and order are not said again), next [[action, words]]}. {} takes it away.
func work_hover(d := {}) -> void:
	if d.get("kind", "") == "":
		_part_now = {}
		_part.visible = false
		_gauge_t = minf(_gauge_t, 0.6)
		return
	var a := d.duplicate()
	var b := _part_now.duplicate()
	a.erase("at")
	b.erase("at")
	_part_now = d.duplicate()
	if a == b: # only the place moved
		_part.visible = _gauge.info.is_empty()
		_place_part()
		return
	for k in _part.get_children():
		_part.remove_child(k)
		k.queue_free()
	var bolt: bool = d.kind == "fastener"
	var name_: String = d.get("name", "")
	var c := Kit.col([Kit.text(name_.left(1).to_upper() + name_.substr(1), "Strong")], 3)
	if d.get("lines", []):
		c.add_child(_table(d.lines))
	else:
		var facts := Kit.row([], 14)
		if d.get("size", ""):
			facts.add_child(Kit.text(d.size, "FigureSmall", Look.IVORY))
		if bolt and d.get("torque", 0.0):
			facts.add_child(Kit.text("%d Nm" % roundi(d.torque), "FigureSmall"))
		if bolt and int(d.get("order", 0)) > 0:
			facts.add_child(Kit.text("Number %d in the order" % int(d.order), "Small"))
		if facts.get_child_count():
			c.add_child(facts)
	var stop: String = d.get("why", "") if not d.get("can", true) else "" if d.get("tool_ok", true) else d.get("tool_why", "")
	var warn: String = d.get("trouble", "") if d.get("trouble", "") else d.get("tool_why", "") if d.get("tool_ok", true) else ""
	var next: Array = d.get("next", [])
	if stop:
		c.add_child(Kit.row([Kit.icon("lock", 20, Look.RED_TEXT), _wrapped(stop, Look.RED_TEXT)], 8))
	else:
		if warn:
			c.add_child(Kit.row([Kit.icon("warning", 20, Look.AMBER), _wrapped(warn, Look.IVORY)], 8))
		if d.get("verb", "") and not next.any(func(n: Array) -> bool: return n[0] == "use"):
			next = [["use", d.verb]] + next
	if next:
		c.add_child(Kit.gap(2))
		for n: Array in next:
			c.add_child(Kit.row([KeyGlyph.make(n[0], 26), Kit.text(n[1], "Small", Look.IVORY)], 9))
	_part.add_child(c)
	_part.reset_size()
	_part.visible = _gauge.info.is_empty()
	_place_part()

## Name left, value right, with an icon and a color where the value is good or bad.
func _table(lines: Array) -> Control:
	var g := GridContainer.new()
	g.columns = 2
	g.add_theme_constant_override("h_separation", 18)
	g.add_theme_constant_override("v_separation", 1)
	g.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for l: Array in lines:
		var state: String = l[2] if l.size() > 2 else ""
		var name_ := Kit.text(l[0], "Small")
		name_.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
		var value := _wrapped(str(l[1]), Look.tone(state) if state else Look.IVORY, 280.0)
		g.add_child(name_)
		g.add_child(Kit.row([Kit.icon(Look.state_icon(state), 18, Look.tone(state)), value], 7) if state else value)
	return g

func _wrapped(s: String, color: Color, most := 340.0) -> Label:
	var l := Kit.text(s, "Small", color)
	if Look.font("text").get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, Look.T_SMALL).x > most:
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.custom_minimum_size.x = most
	return l

func on_screen(at: Variant) -> Vector2:
	if at is Vector2:
		return at
	var cam := root.get_viewport().get_camera_3d()
	return cam.unproject_position(at) if at is Vector3 and cam and not cam.is_position_behind(at) else root.size * 0.5

## To the upper right of the thing, and never on it, nor on the plates in the corners.
func _place_part() -> void:
	var at := on_screen(_part_now.get("at"))
	var z := _part.size
	var p := at + Vector2(84, -52 - z.y * 0.5)
	if p.x + z.x > root.size.x - EDGE:
		p.x = at.x - 84 - z.x
	p = p.clamp(Vector2(EDGE, EDGE), (root.size - z - Vector2(EDGE, EDGE)).max(Vector2(EDGE, EDGE)))
	for c: Control in [_status, _goal, _keys, _tool]:
		var r := Rect2(c.get_global_rect())
		if c.is_visible_in_tree() and r.grow(8.0).intersects(Rect2(p, z)):
			p.y = r.end.y + 12.0 if r.get_center().y < root.size.y * 0.5 else r.position.y - z.y - 12.0
	_part.position = p
	_aim.tie = [at, Vector2(_part.position.x if p.x > at.x else _part.position.x + z.x, _part.position.y + 26)] if _part.visible else []
	_aim.queue_redraw()

# ---------- money and time ----------

func _build_status() -> void:
	_status.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	_status.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_status.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_status.add_theme_constant_override("separation", 6)
	_purse.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_purse.size_flags_horizontal = Control.SIZE_SHRINK_END
	_money = Kit.text("$0", "FigureLead")
	_when = Kit.text("", "SmallStrong")
	_when.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_day = DayScale.new()
	_purse.add_child(Kit.col([Kit.row([Kit.grow(), _when, _money], 18), _day], 6))
	_status.add_child(_purse)
	_feed.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_feed.add_theme_constant_override("separation", 4)
	_status.add_child(_feed)
	over.add_child(_status)
	_put_status()

## Over the game a plate with the day on it. Over a screen one line at the very top, where every screen leaves room (Screen.HEAD).
func _put_status() -> void:
	_purse.add_theme_stylebox_override("panel", Look.cut(Color(Look.CARBON, 0.94), 16, 3, 7) if _covered else Look.cut(Color(Look.CARBON, 0.88), 20, 12, 7))
	_day.visible = not _covered and not _free
	_when.visible = _covered and not _free and _day.day >= 0
	_status.offset_right = -24.0 if _covered else -EDGE
	_status.offset_left = _status.offset_right
	_status.offset_top = 10.0 if _covered else EDGE - 8.0
	_status.reset_size()

## Your money. It is always in the picture, and counts up or down to the new sum.
func money(n: float) -> void:
	var was := _cash
	_cash = n
	if is_nan(was):
		_set_cash(n)
		return
	if is_equal_approx(was, n):
		return
	if _count:
		_count.kill()
	if Look.still():
		_set_cash(n)
	else:
		_count = create_tween()
		_count.tween_method(_set_cash, _cash_shown, n, 0.45).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)

func _set_cash(v: float) -> void:
	_cash_shown = v
	_money.text = Look.money(v)
	_money.add_theme_color_override("font_color", Look.RED_TEXT if v < 0 else Look.IVORY)

## {day, clock ("2:30 pm"), hours_left, day_hours (10), free (a workshop without days: nothing about time is shown)}
func day(d := {}) -> void:
	_free = d.get("free", false)
	_day.day = d.get("day", 1)
	_day.clock = d.get("clock", "")
	_day.left = d.get("hours_left", 0.0)
	_day.hours = d.get("day_hours", 10.0)
	_day.queue_redraw()
	_when.text = "Day %d, %s" % [_day.day, _day.clock if _day.clock else Look.hours(_day.left) + " left"]
	_put_status()

## Money and time are always there now. Kept for whoever still asks for them.
func status(_on: bool) -> void:
	pass

## One line under your money for everything paid or earned: {n, amount, why, car}. The same `n` again: that line grew.
func paid(entry: Dictionary) -> void:
	var amount := float(entry.get("amount", 0.0))
	var line: Dictionary = {}
	for l in _lines:
		if l.n == entry.get("n"):
			line = l
	if line.is_empty():
		if absf(amount) < 0.5: # a stroke of primer costs cents: they wait until they are a dollar
			return
		line = {"n": entry.get("n"), "sum": Kit.text("", "Figure"), "why": Kit.text("", "Small", Look.IVORY)}
		var p := Kit.plate(Kit.row([line.sum, line.why], 14), Color(Look.CARBON, 0.88), 6, 14, 5)
		p.mouse_filter = Control.MOUSE_FILTER_IGNORE
		p.size_flags_horizontal = Control.SIZE_SHRINK_END
		line.node = p
		_feed.add_child(p)
		_lines.append(line)
		while _lines.size() > 3:
			_lines.pop_front().node.free()
		Kit.enter(p, Vector2.ZERO)
	line.t = FEED
	line.sum.text = Look.money(amount, true)
	line.sum.add_theme_color_override("font_color", Look.GREEN if amount > 0 else Look.RED_TEXT)
	var car: String = str(entry.get("car", ""))
	var why: String = str(entry.get("why", ""))
	var words := why + (" for the %s" % car if car and not car in why else "")
	line.why.text = words
	if Look.font("text").get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, Look.T_SMALL).x > 330.0:
		line.why.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		line.why.custom_minimum_size.x = 330

func _feed_goes(dt: float) -> void:
	for l: Dictionary in _lines.duplicate():
		l.t -= dt
		if l.t < 0.0:
			_lines.erase(l)
			if Look.still():
				l.node.queue_free()
			else:
				var t: Tween = l.node.create_tween()
				t.tween_property(l.node, "modulate:a", 0.0, Look.SLOW)
				t.tween_callback(l.node.queue_free)

# ---------- what to do next ----------

## The step you are on: {title, step, of, text (may hold {key:tool_wheel}), how (a second line), part (0..1 of this step), wrong (what went wrong, in red), done (a tick)}.
## {} takes it away. The same dictionary again changes nothing.
func objective(d := {}) -> void:
	if d == _goal_now:
		return
	var was := _goal_now
	_goal_now = d.duplicate(true)
	if d.is_empty():
		_goal.visible = false
		return
	var a := d.duplicate()
	var b := was.duplicate()
	for x: Dictionary in [a, b]:
		x.erase("part")
	if a == b and was.has("part") == d.has("part") and _goal_bar:
		_goal_bar.part = d.get("part", 0.0)
		_goal_bar.queue_redraw()
		return
	_build_goal()
	if d.get("done", false):
		_spot.flash = 0.0 if Look.still() else 1.0
		if not was.get("done", false):
			Look.sound("ui_confirm")
	elif d.get("text", "") != was.get("text", ""):
		Kit.enter(_goal, Vector2.ZERO, 0.0, Look.SLOW)
	elif d.get("wrong", "") and d.get("wrong", "") != was.get("wrong", ""):
		Look.sound("ui_refuse")

func _build_goal() -> void:
	for k in _goal.get_children():
		_goal.remove_child(k)
		k.queue_free()
	_goal_bar = null
	var d := _goal_now
	if d.is_empty():
		return
	var done: bool = d.get("done", false)
	var wrong: String = d.get("wrong", "")
	var color := Look.GREEN if done else Look.BLUE
	var bar := Kit.rule(color)
	bar.custom_minimum_size = Vector2(5, 0)
	bar.size_flags_vertical = Control.SIZE_EXPAND_FILL
	var count := Kit.text("Step %d of %d" % [int(d.step), int(d.of)] if d.has("step") and d.has("of") else "", "Small")
	var body: Control
	if _covered: # one line, two at most, in the strip that every screen leaves free
		var room := over.size.x - 48.0 - _purse.get_combined_minimum_size().x - 24.0 - 110.0 - count.get_combined_minimum_size().x
		count.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		var text: String = wrong if wrong else d.get("text", "")
		var c := Look.RED_TEXT if wrong else Look.IVORY
		var w := Kit.words(text, room, "strong", Look.T_BODY, c)
		if w.get_child_count() > 1:
			w.free()
			w = Kit.words(text, room, "strong", Look.T_SMALL, c)
		w.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		var r := Kit.row([count, w], 16)
		if wrong or done:
			r.add_child(Kit.icon("proven" if wrong else "fine", 24, c if wrong else Look.GREEN))
			r.move_child(r.get_child(-1), 1)
		if d.get("how", "") and not wrong and w.get_child_count() == 1:
			var left := room - w.get_combined_minimum_size().x - 24.0
			var h := Kit.words(d.how, left, "text", Look.T_SMALL, Look.SILVER)
			if h.get_child_count() == 1 and left > 100.0:
				h.size_flags_vertical = Control.SIZE_SHRINK_CENTER
				r.add_child(h)
			else:
				h.free()
		body = r
	else:
		var wide := 470.0
		var c := Kit.col([Kit.row([Kit.text(d.get("title", ""), "SmallStrong", color), Kit.grow(), count], 12)], 6)
		_goal_bar = Steps.new()
		_goal_bar.step = int(d.get("step", 1))
		_goal_bar.of = int(d.get("of", 1))
		_goal_bar.part = d.get("part", 0.0)
		_goal_bar.done = done
		_goal_bar.custom_minimum_size = Vector2(wide, 6)
		c.add_child(_goal_bar)
		var line := Kit.words(d.get("text", ""), wide - (42.0 if done else 0.0), "strong", 24)
		if done:
			var tick := Kit.icon("fine", 30, Look.GREEN)
			tick.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
			c.add_child(Kit.row([tick, line], 12))
		else:
			c.add_child(line)
		if d.get("how", "") and not done:
			c.add_child(Kit.words(d.how, wide, "text", Look.T_SMALL, Look.SILVER))
		if wrong:
			var sign_ := Kit.icon("proven", 24, Look.RED_TEXT)
			sign_.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
			c.add_child(Kit.row([sign_, Kit.words(wrong, wide - 34.0, "strong", Look.T_SMALL, Look.RED_TEXT)], 10))
		body = c
	_goal.add_theme_stylebox_override("panel", Look.cut(Color(Look.CARBON, 0.94), 14, 6 if _covered else 13, 7))
	_goal.add_child(Kit.row([bar, body], 14))
	_goal.position = Vector2(24, 10) if _covered else Vector2(EDGE, EDGE - 8)
	_goal.reset_size()
	_goal.visible = true

## A mark at a place in the world: {world: Vector3, text, color (blue: the goal, green: ready, amber: something else first, red: broken or blocked, white: worth a look), far (always say how far)}.
## Out of sight it becomes an arrow at the edge of the screen. {} takes it away.
func pointer(d := {}) -> void:
	_pointer.info = d.duplicate()
	_pointer.queue_redraw()

## A calm frame around a part of the screen, with a line beside it. id: money, day, keys, tool, objective, crosshair, prompt, or "" for none
func spotlight(id := "", text := "") -> void:
	if id != _spot.id or text != _spot._said:
		_spot.at(id, text)

func rect_of(id: String) -> Rect2:
	if id == "crosshair":
		return Rect2(root.size * 0.5 - Vector2(30, 30), Vector2(60, 60)) if root.visible else Rect2()
	var c: Control = {"money": _purse, "day": _when if _covered else _day, "keys": _keys, "tool": _tool, "objective": _goal, "prompt": _prompt}.get(id)
	return c.get_global_rect() if c and c.is_visible_in_tree() else Rect2()

# ---------- words ----------

## kind: good, bad, warn, note, or nothing
func toast(text: String, kind := "", seconds := 4.5) -> void:
	for k in _toasts.get_children():
		if k.get_meta("text", "") == text:
			k.queue_free()
	while _toasts.get_child_count() > 3:
		_toasts.get_child(0).free()
	var p := PanelContainer.new()
	var c := Look.tone("bad" if kind == "bad" else "good" if kind == "good" else "")
	p.add_theme_stylebox_override("panel", Look.cut(Color(Look.CARBON, 0.9), 18, 12, 7))
	p.set_meta("text", text)
	p.set_meta("since", Time.get_ticks_msec())
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	p.size_flags_horizontal = Control.SIZE_SHRINK_END if _covered else Control.SIZE_SHRINK_BEGIN
	var l := Kit.text(text, "Body")
	var max_w := minf(620, root.size.x * 0.36)
	if Look.font("text").get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, Look.T_BODY).x > max_w:
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.custom_minimum_size.x = max_w
	var i := Kit.icon({"good": "fine", "bad": "proven", "warn": "warning", "note": "notebook"}.get(kind, "info"), 26, c if kind != "" else Look.SILVER)
	i.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	p.add_child(Kit.row([i, l], 14))
	_toasts.add_child(p)
	Kit.enter(p, Vector2.ZERO, 0.0, Look.NORMAL)
	Look.sound("ui_notify")
	var t := p.create_tween()
	t.tween_interval(seconds + text.length() * 0.02)
	t.tween_property(p, "modulate:a", 0.0, 0.0 if Look.still() else Look.SLOW)
	t.tween_callback(p.queue_free)

## Subtitles. An empty text takes them away. `seconds` 0 leaves them until the next line.
func say(who: String, text := "", seconds := -1.0) -> void:
	if text == "" or not Look.setting("gameplay", "subtitles", true):
		_sub.visible = false
		return
	for k in _sub.get_children():
		_sub.remove_child(k)
		k.queue_free()
	var l := Kit.text(text, "Lead")
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	var side := _keys.get_combined_minimum_size().x + EDGE + 24.0 if _keys.visible else 80.0 # the list of keys stands in the corner
	var w := clampf(root.size.x - side * 2.0 - 48.0, 420.0, 940.0)
	if Look.font("text").get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, Look.T_LEAD).x > w:
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.custom_minimum_size.x = w
	var n := Kit.text(who, "Sub", Look.SILVER)
	n.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	n.add_theme_font_size_override("font_size", 24)
	_sub.add_child(Kit.col([n, l] if who else [l], 6))
	_sub.reset_size()
	_sub.visible = true
	_sub_t = INF if seconds == 0.0 else (seconds if seconds > 0.0 else 1.6 + text.length() * 0.055)

## What to do next. items: [{text, done, now, how}]. An empty list takes it away.
func checklist(items: Array, title := "") -> void:
	for k in _list.get_children():
		_list.remove_child(k)
		k.queue_free()
	if items.is_empty():
		return
	var c := Kit.col([], 10)
	if title:
		c.add_child(Kit.text(title, "Sub"))
	for it: Dictionary in items:
		var done: bool = it.get("done", false)
		var now: bool = it.get("now", false)
		var col := Kit.col([Kit.text(it.text, "SmallStrong" if now else "Small", Look.IVORY if now else Look.SILVER, true)], 3)
		if now and it.get("how", ""):
			col.add_child(Kit.text(it.how, "Small", Look.SILVER, true))
		var i := Kit.icon("fine" if done else "right" if now else "minus", 18, Look.GREEN if done else Look.ORANGE if now else Look.STEEL.lightened(0.25))
		i.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
		c.add_child(Kit.row([Kit.pad(i, 0, 4), col], 12))
		c.get_child(-1).get_child(0).size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	var p := Kit.plate(c, Color(Look.CARBON, 0.88), 7, 22, 18)
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	p.custom_minimum_size.x = 372
	_list.add_child(p)
	# In the driver's seat it hangs low, on the passenger's side: up there are the mirror and the road.
	_list_low = title == "Test drive"
	_list.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT if _list_low else Control.PRESET_TOP_RIGHT)
	_list.grow_vertical = Control.GROW_DIRECTION_BEGIN if _list_low else Control.GROW_DIRECTION_END
	_list.offset_right = -EDGE
	_list.offset_left = -EDGE - 372
	_put_list(_list_height())

## The keys come up in the same corner. While they are there, the list stands on top of them.
func _list_height() -> float:
	if not _list_low:
		return _status.position.y + _status.size.y + 14.0
	return minf(-EDGE - 60, -EDGE - _keys.size.y - 14 if _keys.visible and not _keys_left else 0.0)

func _put_list(y: float) -> void:
	_list.offset_top = y
	_list.offset_bottom = y

## Something that takes time: "Pulling the engine", 0.4. Below zero takes it away.
func progress(text: String, k := -1.0) -> void:
	_prog.visible = k >= 0.0
	if k >= 0.0:
		_prog_text.text = text
		_prog_bar.k = clampf(k, 0, 1)
		_prog_bar.queue_redraw()

## Notes that stay beside places in the world. list: [{world: Vector3, text, state}] or {screen: Vector2, ...}
func tags(list: Array) -> void:
	_tags = list
	_tag_layer.queue_redraw()

## Hides everything, for photos and for the title.
func quiet(on: bool) -> void:
	_quiet = on
	_show()

## A screen lies over the game. Money, the objective and the news stay, in one line at the top.
func covered(on: bool) -> void:
	if on != _covered:
		_covered = on
		_put_status()
		_build_goal()
		for k: Control in _toasts.get_children():
			if on and Time.get_ticks_msec() - int(k.get_meta("since", 0)) > 1000: # it had its time, and would only lie on what you opened
				k.queue_free()
				continue
			k.size_flags_horizontal = Control.SIZE_SHRINK_END if on else Control.SIZE_SHRINK_BEGIN
	_show()

func _show() -> void:
	root.visible = not _quiet and not _covered
	top.visible = visible and not _quiet # a layer does not hide the layers in it

func _resized() -> void:
	_prompt.position = root.size * 0.5 + Vector2(52, 30)
	_build_goal()

## The plates at the top have no fixed height, so what hangs below them follows.
func _arrange() -> void:
	var y := _status.position.y + _status.size.y + 10.0
	if not _covered:
		y = _goal.position.y + _goal.size.y + 12.0 if _goal.visible else EDGE
	_toasts.reset_size()
	_toasts.position = Vector2(over.size.x - 24.0 - _toasts.size.x if _covered else EDGE, y)
	if not _list_low and _list.offset_top != _list_height():
		_put_list(_list_height())

func _process(dt: float) -> void:
	if _hold >= 0.0:
		_hold += dt
		if _hold > HOLD:
			_hold = -1.0
			switch_keys()
	var beside := get_tree().get_node_count_in_group(BESIDE) > 0
	if beside != _beside:
		_beside = beside
		_near.visible = not beside
		_show_keys()
	_feed_goes(dt)
	_arrange()
	if _part_now or _aim.tie:
		_place_part()
	if _gauge.info:
		_gauge_t -= dt
		if _gauge_t < 0.0:
			_gauge.modulate.a = move_toward(_gauge.modulate.a, 0.0, dt / Look.NORMAL)
			if _gauge.modulate.a <= 0.0:
				_gauge.info = {}
				_part.visible = _part_now.size() > 0
		elif _gauge.info.get("at") is Vector3:
			_gauge.queue_redraw()
	if _list_low and _list.offset_top != _list_height():
		var y := _list_height()
		_put_list(y if y < _list.offset_top else move_toward(_list.offset_top, y, dt * 900.0)) # makes room at once, comes down slowly
	if _sub.visible:
		_sub_t -= dt
		if _sub_t < 0.0:
			_sub.visible = false
	if _tags:
		_tag_layer.queue_redraw()

# ---------- the drawn parts ----------

class Aim extends Control:
	var kind := "dot"
	var line := false
	var tie: Array = []
	func _draw() -> void:
		if tie:
			var side := signf(tie[1].x - tie[0].x)
			var q := PackedVector2Array([tie[0], tie[1] - Vector2(side * 22, 0), tie[1]])
			draw_polyline(q, Color(Look.CARBON, 0.6), 4.0, true)
			draw_polyline(q, Look.IVORY, 1.6, true)
			return
		if kind == "none":
			return
		var c := size * 0.5
		draw_circle(c, 3.6, Color(Look.CARBON, 0.7), true, -1.0, true)
		draw_circle(c, 2.2, Look.IVORY, true, -1.0, true)
		if kind == "open":
			draw_arc(c, 10, 0, TAU, 32, Color(Look.CARBON, 0.55), 4.0, true)
			draw_arc(c, 10, 0, TAU, 32, Look.IVORY, 1.8, true)
		if line:
			# the thin line that ties a word to a thing in every workshop manual
			var p := PackedVector2Array([c + Vector2(8, 7), c + Vector2(34, 50), c + Vector2(52, 50)])
			draw_polyline(p, Color(Look.CARBON, 0.6), 4.0, true)
			draw_polyline(p, Look.IVORY, 1.6, true)

class Gauge extends Control:
	const R := 58.0
	const FROM := PI * 0.75
	const SPAN := PI * 1.5
	const TOP := 1.4
	const WORDS := {"seized": "Seized", "rounded": "Rounded off", "snapped": "Snapped", "stripped": "Thread is gone", "over": "Too tight", "tight": "Tight", "loose": "Loose", "out": "Out", "done": "Done", "missing": "Missing"}
	var info := {}
	var hud: Hud
	func _arc(c: Vector2, a: float, b: float, r: float, w: float, col: Color) -> void:
		draw_arc(c, r, FROM + SPAN * clampf(a / TOP, 0, 1), FROM + SPAN * clampf(b / TOP, 0, 1), 48, col, w, true)
	func _draw() -> void:
		if info.is_empty():
			return
		var at: Vector2 = hud.on_screen(info.get("at", size * 0.5))
		var stop: float = info.get("stop", 1.0)
		var c := at + Vector2(-150, -76)
		c = c.clamp(Vector2(110, 110), size - Vector2(110, 140))
		var tight := float(info.get("tight", 0.0))
		var state: String = str(info.get("state", ""))
		if state == "" or state == "ok":
			state = "over" if tight > 1.12 * stop else "done" if tight > 0.92 * stop and not info.get("loosen", false) else ""
		var lead := (at - c).normalized()
		draw_line(c + lead * (R + 14), at - lead * 12, Color(Look.CARBON, 0.6), 4.0, true)
		draw_line(c + lead * (R + 14), at - lead * 12, Look.IVORY, 1.6, true)
		draw_circle(c, R + 14, Color(Look.CARBON, 0.88), true, -1.0, true)
		# how tight, on the outside
		_arc(c, 0, TOP, R, 5, Look.STEEL)
		_arc(c, 0.92 * stop, 1.1 * stop, R, 9, Look.GREEN)
		_arc(c, 1.12, TOP, R, 5, Look.RED)
		for i in 15:
			var a := FROM + SPAN * i / 14.0
			var v := Vector2.from_angle(a)
			draw_line(c + v * (R - 5), c + v * (R - (11 if i % 5 == 0 else 8)), Look.SILVER, 1.5, true)
		var nk := clampf(tight / TOP, 0, 1)
		var n := Vector2.from_angle(FROM + SPAN * nk)
		var side := n.orthogonal() * 3.6
		draw_colored_polygon(PackedVector2Array([c + n * (R + 7), c + n * 35 + side, c + n * 35 - side]), Look.ORANGE)
		# the head you are turning: it turns, and fills as it goes in
		var turn := float(info.get("turn", 1.0))
		var p := PackedVector2Array()
		for i in 7:
			p.append(c + Vector2.from_angle(deg_to_rad(60 * i) + turn * TAU * 3.0) * 30)
		draw_colored_polygon(p.slice(0, 6), Look.GUNMETAL)
		draw_polyline(p, Look.tone(state) if state in WORDS and state not in ["done", "tight", "loose", "out"] else Look.IVORY, 2.0, true)
		var f := Look.font("figure_strong")
		var s := str(info.get("size", "")).replace(" mm", "")
		var fs := 24 if s.length() <= 2 else 17
		var w := f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
		draw_string(f, c + Vector2(-w * 0.5, fs * 0.36), s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Look.IVORY)
		# the number, and a word when something is the matter
		var lines: Array = []
		if info.has("torque"):
			var q := "%d Nm" % roundi(info.torque)
			if info.has("target"):
				q = "%d of %d Nm" % [roundi(info.torque), roundi(info.target)]
			lines.append([q, Look.font("figure"), Look.T_SMALL, Look.IVORY])
		if WORDS.has(state):
			lines.append([WORDS[state], Look.font("strong"), Look.T_SMALL, Look.tone({"done": "good", "tight": "", "loose": "", "out": ""}.get(state, "bad"))])
		if lines.is_empty():
			return
		var tall := 26.0 * lines.size() + 12
		var wide := 0.0
		for l: Array in lines:
			wide = maxf(wide, l[1].get_string_size(l[0], HORIZONTAL_ALIGNMENT_LEFT, -1, l[2]).x)
		var box := Rect2(c.x - wide * 0.5 - 12, c.y + R + 20, wide + 24, tall)
		draw_rect(box, Color(Look.CARBON, 0.88))
		for i in lines.size():
			var l: Array = lines[i]
			var lw: float = l[1].get_string_size(l[0], HORIZONTAL_ALIGNMENT_LEFT, -1, l[2]).x
			draw_string(l[1], Vector2(c.x - lw * 0.5, box.position.y + 25 + 26 * i), l[0], HORIZONTAL_ALIGNMENT_LEFT, -1, l[2], l[3])

class DayScale extends Control:
	var day := -1
	var left := 0.0
	var hours := 10.0
	var clock := ""
	func _init() -> void:
		custom_minimum_size = Vector2(330, 44)
	func _draw() -> void:
		var f := Look.font("strong")
		draw_string(f, Vector2(0, 18), "Day %d%s" % [day, ", " + clock if clock else ""], HORIZONTAL_ALIGNMENT_LEFT, -1, Look.T_SMALL, Look.IVORY)
		var s := Look.hours(left) + " left" if left > 0.05 else "Closing time"
		var t := Look.font("text")
		draw_string(t, Vector2(size.x - t.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, Look.T_SMALL).x, 18), s, HORIZONTAL_ALIGNMENT_LEFT, -1, Look.T_SMALL, Look.SILVER if left > 1.0 else Look.IVORY)
		# one mark for each hour, burning down from the right
		var w := (size.x - (hours - 1) * 4) / hours
		for i in int(hours):
			var k := clampf(left - i, 0, 1)
			draw_rect(Rect2(i * (w + 4), 32, w, 6), Look.STEEL)
			draw_rect(Rect2(i * (w + 4), 32, w * k, 6), Look.IVORY)

## The steps of a tutorial: one piece for each, the one you are on fills up.
class Steps extends Control:
	var step := 1
	var of := 1
	var part := 0.0
	var done := false
	func _draw() -> void:
		var n := maxi(1, of)
		var w := (size.x - (n - 1) * 4.0) / n
		for i in n:
			var k := 1.0 if i < step - 1 or i == step - 1 and done else clampf(part, 0.0, 1.0) if i == step - 1 else 0.0
			var r := Rect2(i * (w + 4.0), 0, w, size.y)
			draw_rect(r, Color(Look.BLUE, 0.35) if i == step - 1 else Look.STEEL)
			draw_rect(Rect2(r.position, Vector2(w * k, size.y)), Look.GREEN if i < step - 1 or done else Look.BLUE)

class Bar extends Control:
	var k := 0.0
	func _init() -> void:
		custom_minimum_size = Vector2(420, 18)
	func _draw() -> void:
		draw_rect(Rect2(0, 4, size.x, 6), Look.STEEL)
		draw_rect(Rect2(0, 4, size.x * k, 6), Look.IVORY)
		for i in 11:
			draw_rect(Rect2(roundf((size.x - 1) * i / 10.0), 13, 1, 5), Look.SILVER)

class Tags extends Control:
	var hud: Hud
	func _draw() -> void:
		if hud == null or hud._tags.is_empty():
			return
		var cam := get_viewport().get_camera_3d()
		var f := Look.font("strong")
		var used: Array[Rect2] = []
		for t: Dictionary in hud._tags:
			var at: Vector2
			if t.has("screen"):
				at = t.screen
			elif cam and not cam.is_position_behind(t.world):
				at = cam.unproject_position(t.world)
			else:
				continue
			var w := f.get_string_size(t.text, HORIZONTAL_ALIGNMENT_LEFT, -1, Look.T_SMALL).x
			var right := at.x < size.x * 0.7
			var box := Rect2(at + Vector2(56 if right else -56 - w - 56, -58), Vector2(w + 56, 38))
			for n in 6:
				var hit := false
				for u in used:
					if u.intersects(box.grow(3)):
						box.position.y = u.end.y + 6
						hit = true
				if not hit:
					break
			used.append(box)
			var col := Look.tone(t.get("state", ""))
			var elbow := Vector2(box.position.x - 12 if right else box.end.x + 12, box.position.y + 19)
			var end := Vector2(box.position.x if right else box.end.x, elbow.y)
			for pass_i in 2:
				draw_polyline(PackedVector2Array([at, elbow, end]), Color(Look.CARBON, 0.6) if pass_i == 0 else Look.IVORY, 4.0 if pass_i == 0 else 1.6, true)
			draw_circle(at, 4.5, Look.CARBON, true, -1.0, true)
			draw_circle(at, 3, Look.IVORY, true, -1.0, true)
			draw_rect(box, Color(Look.CARBON, 0.9))
			draw_texture_rect(Look.icon(Look.state_icon(t.get("state", ""))), Rect2(box.position + Vector2(10, 8), Vector2(22, 22)), false, col)
			draw_string(f, box.position + Vector2(42, 26), t.text, HORIZONTAL_ALIGNMENT_LEFT, -1, Look.T_SMALL, Look.IVORY)
