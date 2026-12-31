class_name Hud extends CanvasLayer
## What you see while you play: almost nothing, and what there is stands next to the thing it is about.
## Every part takes a dictionary or a few words. An empty one takes it away again. Details in docs/UI_DESIGN_SYSTEM.md.

const EDGE := 48.0
const STAY := 3.6

var root := Control.new()
var over := Control.new()     ## stays when a screen covers the rest
var _quiet := false
var _covered := false
var _aim := Aim.new()
var _prompt := PanelContainer.new()
var _prompt_key: KeyGlyph
var _prompt_now := {}
var _gauge := Gauge.new()
var _tool := PanelContainer.new()
var _tool_t := 0.0
var _keys := PanelContainer.new()
var _keys_left := false
var _keys_t := 0.0
var _status := VBoxContainer.new()
var _status_t := 0.0
var _status_held := false
var _money: Label
var _delta: Label
var _day: DayScale
var _cash := NAN
var _cash_shown := 0.0
var _toasts := VBoxContainer.new()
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

func _ready() -> void:
	root.theme = Look.theme()
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(root)
	over.theme = root.theme
	over.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	over.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(over)
	root.resized.connect(_resized)
	for c: Control in [_tag_layer, _aim, _gauge]:
		c.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		c.mouse_filter = Control.MOUSE_FILTER_IGNORE
		root.add_child(c)
	_tag_layer.hud = self
	_plate(_prompt, 0.88, 7.0, 16.0, 10.0)
	_plate(_part, 0.9, 7.0, 16.0, 10.0)
	_plate(_tool, 0.88, 7.0, 18.0, 12.0)
	_tool.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT, Control.PRESET_MODE_MINSIZE, int(EDGE))
	_tool.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_tool.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_plate(_keys, 0.84, 7.0, 20.0, 14.0)
	_keys.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT, Control.PRESET_MODE_MINSIZE, int(EDGE))
	_keys.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_keys.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_build_status()
	_toasts.add_theme_constant_override("separation", 8)
	_toasts.set_anchors_and_offsets_preset(Control.PRESET_TOP_LEFT, Control.PRESET_MODE_MINSIZE, int(EDGE))
	_toasts.mouse_filter = Control.MOUSE_FILTER_IGNORE
	over.add_child(_toasts)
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
	for p: Control in [_prompt, _tool, _keys, _sub, _prog, _part]:
		p.visible = false

func _plate(p: PanelContainer, a: float, cut: float, h: float, v: float) -> void:
	p.add_theme_stylebox_override("panel", Look.cut(Color(Look.CARBON, a), h, v, cut))
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(p)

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

## {id, name, size ("13 mm") or socket (13.0), loosen (true: undoing), left (uses left in a can), note}. {} puts it away.
## Takes what WorkMode.tool_changed sends as it is.
func tool(d := {}) -> void:
	if d.is_empty():
		_tool.visible = false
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
	_tool.modulate.a = 1.0
	_tool_t = STAY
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

## What the keys do here, for a while: [["horn", "Horn"], ...]. [] takes it away. `left`: at a car the part in your hand is on the right, and it would lie under this.
func keys(list := [], seconds := 10.0, left := false) -> void:
	_keys_left = left
	_keys.visible = not list.is_empty()
	_keys_t = seconds
	for k in _keys.get_children():
		_keys.remove_child(k)
		k.queue_free()
	if list.is_empty():
		return
	_keys.add_child(Kit.col(list.map(func(h: Array) -> Control: return Kit.hints([h])), 6))
	_over_tool()
	_keys.modulate.a = 1.0
	Kit.enter(_keys, Vector2(-16 if left else 16, 0), 0.4)

## The same list with other words, if it is still there: the engine that F started is now one that F stops.
func keys_again(list: Array) -> void:
	if _keys.visible and _keys_t > 0.0:
		keys(list, _keys_t, _keys_left)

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
		_tool_t = maxf(_tool_t, 1.0)
		_gauge_t = 1.4 if d.has("id") else INF
		_gauge.modulate.a = 1.0
	_part.visible = false if d else _part_now.size() > 0
	_gauge.info = d
	_gauge.queue_redraw()

## What the hand is over while you work: takes WorkMode.hover_changed as it is.
## {kind (part, fastener), name, size, torque, verb, can, why, tool_ok, tool_why, trouble, about, at}. {} takes it away.
func work_hover(d := {}) -> void:
	if d.get("kind", "") == "":
		_part_now = {}
		_part.visible = false
		_gauge_t = minf(_gauge_t, 0.6)
		return
	_part_now = d.duplicate()
	for k in _part.get_children():
		_part.remove_child(k)
		k.queue_free()
	var bolt: bool = d.kind == "fastener"
	var name_: String = d.get("name", "")
	var c := Kit.col([Kit.text(name_.left(1).to_upper() + name_.substr(1), "Strong")], 2)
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
	if stop:
		c.add_child(Kit.row([Kit.icon("lock", 20, Look.RED_TEXT), _wrapped(stop, Look.RED_TEXT)], 8))
	else:
		if warn:
			c.add_child(Kit.row([Kit.icon("warning", 20, Look.SILVER), _wrapped(warn, Look.IVORY)], 8))
		if d.get("verb", ""):
			c.add_child(Kit.row([KeyGlyph.make("use", 28), Kit.text(d.verb, "Small", Look.IVORY)], 8))
	_part.add_child(c)
	_part.reset_size()
	_part.visible = _gauge.info.is_empty()
	_place_part()

func _wrapped(s: String, color: Color) -> Label:
	var l := Kit.text(s, "Small", color)
	if Look.font("text").get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, Look.T_SMALL).x > 340:
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.custom_minimum_size.x = 340
	return l

func on_screen(at: Variant) -> Vector2:
	if at is Vector2:
		return at
	var cam := root.get_viewport().get_camera_3d()
	return cam.unproject_position(at) if at is Vector3 and cam and not cam.is_position_behind(at) else root.size * 0.5

## To the upper right of the thing, and never on it.
func _place_part() -> void:
	var at := on_screen(_part_now.get("at"))
	var z := _part.size
	var p := at + Vector2(84, -52 - z.y * 0.5)
	if p.x + z.x > root.size.x - EDGE:
		p.x = at.x - 84 - z.x
	_part.position = p.clamp(Vector2(EDGE, EDGE), root.size - z - Vector2(EDGE, EDGE))
	_aim.tie = [at, Vector2(_part.position.x if p.x > at.x else _part.position.x + z.x, _part.position.y + 26)] if _part.visible else []
	_aim.queue_redraw()

# ---------- money and time ----------

func _build_status() -> void:
	_status.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	_status.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_status.offset_right = -EDGE
	_status.offset_left = -EDGE
	_status.offset_top = EDGE - 8
	_status.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_status.add_theme_constant_override("separation", 0)
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", Look.cut(Color(Look.CARBON, 0.88), 20, 12, 7))
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_money = Kit.text("$0", "FigureLead")
	_delta = Kit.text("", "Figure")
	_day = DayScale.new()
	var top := Kit.row([Kit.grow(), _delta, _money], 16)
	p.add_child(Kit.col([top, _day], 6))
	_status.add_child(p)
	_status.visible = false
	root.add_child(_status)

## Shows your money when it changes, and by how much.
func money(n: float) -> void:
	var was := _cash
	_cash = n
	if is_nan(was):
		_cash_shown = n
		_money.text = Look.money(n)
		return
	if is_equal_approx(was, n):
		return
	_delta.text = Look.money(n - was, true) if absf(n - was) >= 0.5 else "" # a stroke of primer costs cents
	_delta.add_theme_color_override("font_color", Look.GREEN if n > was else Look.RED_TEXT)
	_show_status()
	if Look.still():
		_set_cash(n)
	else:
		create_tween().tween_method(_set_cash, _cash_shown, n, 0.45).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)

func _set_cash(v: float) -> void:
	_cash_shown = v
	_money.text = Look.money(v)
	_money.add_theme_color_override("font_color", Look.RED_TEXT if v < 0 else Look.IVORY)

## {day, clock ("2:30 pm"), hours_left, day_hours (10), free (a workshop without days: nothing about time is shown)}
func day(d := {}) -> void:
	var changed: bool = d.get("day") != _day.day or absf(float(d.get("hours_left", 0)) - _day.left) >= 0.25
	var first := _day.day < 0
	_day.day = d.get("day", 1)
	_day.clock = d.get("clock", "")
	_day.visible = not d.get("free", false)
	changed = changed and _day.visible
	_day.left = d.get("hours_left", 0.0)
	_day.hours = d.get("day_hours", 10.0)
	_day.queue_redraw()
	if changed and not first:
		_show_status()

## Keeps money and time on screen for as long as `on` is true. Bind it to a held key.
func status(on: bool) -> void:
	_status_held = on
	if on:
		_delta.text = ""
		_show_status()

func _show_status() -> void:
	_status_t = STAY
	if not _status.visible:
		_status.visible = true
		_status.modulate.a = 1.0
		Kit.enter(_status, Vector2.ZERO, 0.0, Look.NORMAL)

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
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	p.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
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
	var w := minf(940, root.size.x - 160)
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
		return EDGE + 112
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

## Hides everything, for photos and for conversations.
func quiet(on: bool) -> void:
	_quiet = on
	_show()

## A screen lies over the game. It says itself what it needs of money and time, so only the news stays.
func covered(on: bool) -> void:
	_covered = on
	_show()

func _show() -> void:
	root.visible = not _quiet and not _covered
	over.visible = not _quiet

func _resized() -> void:
	_prompt.position = root.size * 0.5 + Vector2(52, 30)

func _process(dt: float) -> void:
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
	if _tool.visible:
		_tool_t -= dt
		if _tool_t < 0.0:
			_tool.modulate.a = move_toward(_tool.modulate.a, 0.0, dt / Look.NORMAL)
			if _tool.modulate.a <= 0.0:
				_tool.visible = false
	if _keys.visible:
		_keys_t -= dt
		if _keys_t < 0.0:
			_keys.modulate.a = move_toward(_keys.modulate.a, 0.0, dt / Look.NORMAL)
			_keys.visible = _keys.modulate.a > 0.0
	if _list_low and _list.offset_top != _list_height():
		var y := _list_height()
		_put_list(y if y < _list.offset_top else move_toward(_list.offset_top, y, dt * 900.0)) # makes room at once, comes down slowly
	if _status.visible and not _status_held:
		_status_t -= dt
		if _status_t < 0.0:
			_status.modulate.a = move_toward(_status.modulate.a, 0.0, dt / Look.NORMAL)
			if _status.modulate.a <= 0.0:
				_status.visible = false
				_delta.text = ""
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
	func _arc(c: Vector2, a: float, b: float, r: float, w: float, col: Color) -> void:
		draw_arc(c, r, FROM + SPAN * clampf(a / TOP, 0, 1), FROM + SPAN * clampf(b / TOP, 0, 1), 48, col, w, true)
	func _draw() -> void:
		if info.is_empty():
			return
		var at: Vector2 = get_parent().get_parent().on_screen(info.get("at", size * 0.5))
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
