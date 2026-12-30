class_name PriceScale extends Control
## A graduated line of money with your number on it, theirs, and the numbers that matter. Drag it, or use left and right.
## Marks: {at, text, tone, kind: "them" | "limit" | "past"}

signal moved(value: float)

var lo := 0.0
var hi := 1000.0
var value := 500.0
var marks: Array = []
var step := 25.0
var limit := INF          ## beyond this is more than you have
var locked := false
var _drag := false
var _shown := 0.0

static func make(low: float, high: float, at: float, others: Array, step_by := 25.0) -> PriceScale:
	var p := PriceScale.new()
	p.lo = low
	p.hi = maxf(high, low + 1)
	p.value = at
	p._shown = at
	p.marks = others
	p.step = step_by
	# room under the line for a number you should not pass
	p.custom_minimum_size = Vector2(320, 156 if others.any(func(k: Dictionary) -> bool: return k.get("kind", "") == "limit") else 120)
	p.size_flags_horizontal = SIZE_EXPAND_FILL
	p.set_meta("key", "price")
	p.set_meta("first", true)
	return p

func _ready() -> void:
	focus_mode = FOCUS_NONE if locked else FOCUS_ALL
	mouse_filter = MOUSE_FILTER_IGNORE if locked else MOUSE_FILTER_STOP
	focus_entered.connect(func() -> void:
		Look.sound("ui_move")
		queue_redraw())
	focus_exited.connect(queue_redraw)
	mouse_entered.connect(func() -> void:
		if not locked:
			grab_focus())

static func round_money(v: float) -> float:
	var s := 5.0 if v < 500 else 25.0 if v < 5000 else 50.0 if v < 20000 else 250.0
	return snappedf(v, s)

func set_to(v: float) -> void:
	v = clampf(round_money(v), lo, hi)
	if v == value:
		return
	value = v
	queue_redraw()
	moved.emit(value)

func _x(v: float) -> float:
	return lerpf(14, size.x - 14, clampf(inverse_lerp(lo, hi, v), 0, 1))

func _on(v: float) -> bool:
	return v >= lo and v <= hi

func _gui_input(e: InputEvent) -> void:
	if locked:
		return
	var big := (hi - lo) / 60.0
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		_drag = e.pressed
		if e.pressed:
			set_to(lerpf(lo, hi, (e.position.x - 14) / (size.x - 28)))
		else:
			Look.sound("ui_select")
		accept_event()
	elif e is InputEventMouseMotion and _drag:
		set_to(lerpf(lo, hi, (e.position.x - 14) / (size.x - 28)))
		accept_event()
	elif e.is_action_pressed("ui_left", true):
		set_to(minf(value - round_money(big), value - 5))
		accept_event()
	elif e.is_action_pressed("ui_right", true):
		set_to(maxf(value + round_money(big), value + 5))
		accept_event()

func _nice() -> float:
	var span := hi - lo
	for s: float in [50, 100, 250, 500, 1000, 2500, 5000, 10000, 25000, 50000]:
		if span / s <= 9:
			return s
	return 100000

func _draw() -> void:
	var y := 76.0
	var f := Look.font("figure")
	var fh := Look.font("heading")
	draw_rect(Rect2(14, y, size.x - 28, 2), Look.SILVER)
	if limit < hi:
		draw_rect(Rect2(_x(limit), y - 1, _x(hi) - _x(limit), 4), Look.RED)
	var n := _nice()
	var m := n / 5.0
	var v := ceilf(lo / m) * m
	while v <= hi:
		var long := absf(fposmod(v + 0.01, n)) < 0.1
		draw_rect(Rect2(roundf(_x(v)), y + 2, 1 if not long else 2, 12 if long else 6), Color(Look.SILVER, 1.0 if long else 0.6))
		if long:
			var s := Look.money(v)
			var w := f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, Look.T_SMALL).x
			var at := clampf(_x(v) - w * 0.5, 0, size.x - w)
			if not marks.any(func(k: Dictionary) -> bool: return k.get("kind", "") == "limit" and _on(k.at) and _x(k.at) > at - 8 and _x(k.at) < at + w + 8):
				draw_string(f, Vector2(at, y + 36), s, HORIZONTAL_ALIGNMENT_LEFT, -1, Look.T_SMALL, Look.SILVER)
		v += m
	# numbers that only inform
	for k: Dictionary in marks:
		var x := _x(k.at)
		var c := Look.tone(k.get("tone", ""))
		if k.get("kind", "") == "past":
			draw_rect(Rect2(x - 1, y - 7, 2, 7), Look.SILVER)
	var mine := _x(value)
	var ms := Look.money(value)
	var mw := f.get_string_size(ms, HORIZONTAL_ALIGNMENT_LEFT, -1, Look.T_SUB).x
	var my := clampf(mine - mw * 0.5, 0, size.x - mw)
	for k: Dictionary in marks:
		if k.get("kind", "") == "past":
			continue
		var x := _x(k.at)
		var c := Look.tone(k.get("tone", ""))
		var s: String = "%s %s" % [k.text, Look.money(k.at)]
		var w := fh.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 24).x
		var tx := clampf(x - w * 0.5, 0, size.x - w)
		if k.get("kind", "") == "limit":
			# what you must not pass hangs under the line
			if _on(k.at):
				draw_rect(Rect2(x - 1, y + 2, 2, 44), c)
			else:
				# off the end of the line: an arrow points to where it would be
				var side := -1.0 if k.at < lo else 1.0
				var ax := 8.0 if side < 0 else size.x - 8.0
				draw_polyline(PackedVector2Array([Vector2(ax - side * 6, y + 51), Vector2(ax, y + 58), Vector2(ax - side * 6, y + 65)]), c, 2.0, true)
				x = 22.0 + w * 0.5 if side < 0 else size.x - 22.0 - w * 0.5
			draw_string(fh, Vector2(clampf(x - w * 0.5, 0, size.x - w), y + 66), s, HORIZONTAL_ALIGNMENT_LEFT, -1, 24, c)
		else:
			# step aside for your own number
			if tx < my + mw + 14 and tx + w > my - 14:
				tx = my + mw + 18 if x >= mine else my - w - 18
				if tx + w > size.x:
					tx = my - w - 18
				if tx < 0:
					tx = my + mw + 18
			draw_colored_polygon(PackedVector2Array([Vector2(x - 6, y - 18), Vector2(x + 6, y - 18), Vector2(x + 6, y - 9), Vector2(x, y), Vector2(x - 6, y - 9)]), Look.SILVER)
			draw_string(fh, Vector2(tx, y - 30), s, HORIZONTAL_ALIGNMENT_LEFT, -1, 24, Look.IVORY)
	if locked:
		return
	var on := Look.ORANGE
	draw_rect(Rect2(mine - 1.5, y - 22, 3, 36), on)
	draw_colored_polygon(PackedVector2Array([Vector2(mine - 10, y - 24), Vector2(mine + 10, y - 24), Vector2(mine + 10, y - 12), Vector2(mine, y + 2), Vector2(mine - 10, y - 12)]), on)
	draw_string(f, Vector2(my, y - 34), ms, HORIZONTAL_ALIGNMENT_LEFT, -1, Look.T_SUB, on)
	if has_focus():
		for sx: float in [-1.0, 1.0]:
			var ax := mine + sx * 20
			draw_polyline(PackedVector2Array([Vector2(ax, y - 24), Vector2(ax + sx * 6, y - 17), Vector2(ax, y - 10)]), Look.IVORY, 2.0, true)
