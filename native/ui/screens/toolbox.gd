extends Screen
## The toolbox: a wheel you point at. Mouse, stick or number keys; let go of the key or press to take the tool.
## data: tools [{id, name, icon, about, size ("13 mm"), sizes [..], swatches [hex, as many as sizes, "" for no color of its own], left, group}], current (id), title
## actions: pick {id, size}, back

const HOLE := 0.44
const MOST := 16          ## on one wheel; with more there are pages of twelve
const PAGE := 12
const TAP := 0.3          ## seconds: a key let go sooner than this was a tap, and the wheel stays open

var _hot := -1
var _page := 0
var _size := {}           ## id: which size is on it
var _wheel: Wheel
var _seen := 0.0          ## how long you could see it. When the picture stops for half a second while it opens, a tap is still a tap

class Wheel extends Control:
	var tools: Array = []
	var hot := -1
	var now := ""
	var grow_hot := 0.0
	func ring() -> float:
		return minf(size.x, size.y) * 0.5
	func _draw() -> void:
		var c := size * 0.5
		var out := ring()
		var inn := out * HOLE
		var n := tools.size()
		if n == 0:
			return
		var step := TAU / n
		for i in n:
			var a := -PI / 2 + step * (i - 0.5)
			var gap := 0.012
			var mine: bool = tools[i].id == now
			var p := _slice(c, inn, out + (10.0 if i == hot else 0.0), a, a + step, gap)
			draw_colored_polygon(p, Color(Look.ORANGE, 0.98) if i == hot else Color(Look.GUNMETAL if mine else Look.CARBON, 0.93))
			p.append(p[0])
			draw_polyline(p, Look.ORANGE if i == hot else Color(Look.CARBON, 0.93), 1.2, true)
			var m := c + Vector2.from_angle(a + step * 0.5) * (inn + out) * 0.505
			var s := minf(clampf(out * 0.17, 34, 58), (inn + out) * 0.5 * step * 0.55)
			draw_texture_rect(Look.icon(tools[i].get("icon", tools[i].id)), Rect2(m - Vector2.ONE * s * 0.5, Vector2.ONE * s), false, Look.CARBON if i == hot else Look.IVORY)
			if mine:
				# the one in your hand has a mark at the rim
				var v := Vector2.from_angle(a + step * 0.5)
				var e := v.orthogonal() * 9
				var q := c + v * (inn + 6)
				draw_colored_polygon(PackedVector2Array([q - e, q + e, q + v * 11]), Look.CARBON if i == hot else Look.ORANGE)
		var mid := PackedVector2Array()
		for i in n:
			mid.append(c + Vector2.from_angle(-PI / 2 + step * (i - 0.5)) * (inn - 8))
		draw_colored_polygon(mid, Color(Look.CARBON, 0.95))
	## Straight edges between the corners, so the wheel is a big hex head and not a pie chart.
	func _slice(c: Vector2, r0: float, r1: float, a: float, b: float, gap: float) -> PackedVector2Array:
		var g0 := gap * r1 / r0
		return PackedVector2Array([c + Vector2.from_angle(a + g0) * r0, c + Vector2.from_angle(a + gap) * r1, c + Vector2.from_angle(b - gap) * r1, c + Vector2.from_angle(b - g0) * r0])

## The colors a tool can have on it, the chosen one larger and framed.
class Chips extends Control:
	var colors: Array = []
	var at := 0
	static func make(list: Array, now: int, most: float) -> Chips:
		var c := Chips.new()
		c.colors = list
		c.at = now
		c.custom_minimum_size = Vector2(minf(most, list.size() * 30.0), 34)
		c.size_flags_horizontal = SIZE_SHRINK_CENTER
		c.mouse_filter = MOUSE_FILTER_IGNORE
		return c
	func _draw() -> void:
		var w := size.x / colors.size()
		for i in colors.size():
			var s := w - (4.0 if i == at else 10.0)
			var r := Rect2(Vector2(w * (i + 0.5), size.y * 0.5) - Vector2.ONE * s * 0.5, Vector2.ONE * s)
			if colors[i]:
				draw_rect(r, Color(str(colors[i])))
			else:
				# no color of its own: it takes the one the car has
				draw_line(r.position + Vector2(0, s), r.position + Vector2(s, 0), Look.SILVER, 2.0, true)
			# dark paint would vanish on a dark page, so every chip has an edge
			draw_rect(r, Look.IVORY if i == at else Color(Look.SILVER, 0.6), false, 2.0 if i == at else 1.0)

func _tools() -> Array:
	var all: Array = data.get("tools", [])
	if all.size() <= MOST:
		return all
	return all.slice(_page * PAGE, _page * PAGE + PAGE)

func _pages() -> int:
	var n: int = data.get("tools", []).size()
	return 1 if n <= MOST else ceili(n / float(PAGE))

func build() -> void:
	dim(0.35).mouse_filter = MOUSE_FILTER_IGNORE
	_wheel = Wheel.new()
	_wheel.tools = _tools()
	_wheel.now = data.get("current", "")
	var r := minf(size.y * 0.4, 400.0)
	_wheel.set_anchors_and_offsets_preset(PRESET_CENTER)
	_wheel.offset_left = -r
	_wheel.offset_right = r
	_wheel.offset_top = -r - (20 if _pages() > 1 else 0)
	_wheel.offset_bottom = r - (20 if _pages() > 1 else 0)
	_wheel.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(_wheel)
	if _hot < 0:
		for i in _wheel.tools.size():
			if _wheel.tools[i].id == _wheel.now:
				_hot = i
	_wheel.hot = _hot
	_middle(r)
	if _pages() > 1:
		var h := Kit.plate(Kit.hints([["tool_prev", ""], ["tool_next", "More tools, %d of %d" % [_page + 1, _pages()]]]), Color(Look.CARBON, 0.93), 7, 18, 8)
		h.set_anchors_and_offsets_preset(PRESET_CENTER_BOTTOM)
		h.grow_horizontal = GROW_DIRECTION_BOTH
		h.grow_vertical = GROW_DIRECTION_BEGIN
		h.offset_bottom = -20
		h.offset_top = -20
		add_child(h)

func _middle(r: float) -> void:
	var c := Kit.col([], 4)
	c.name = "Middle"
	c.alignment = BoxContainer.ALIGNMENT_CENTER
	var w := r * HOLE * 1.6
	c.set_anchors_and_offsets_preset(PRESET_CENTER)
	c.offset_left = -w * 0.5
	c.offset_right = w * 0.5
	var up := 20 if _pages() > 1 else 0
	c.offset_top = -w * 0.5 - up
	c.offset_bottom = w * 0.5 - up
	add_child(c)
	if _hot < 0 or _hot >= _wheel.tools.size():
		var l := Kit.text(data.get("title", "Toolbox"), "Sub", Look.SILVER)
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		c.add_child(l)
		return
	var t: Dictionary = _wheel.tools[_hot]
	var parts := [Kit.text(t.name, "Sub", null, true)]
	var sizes: Array = t.get("sizes", [])
	var colors: Array = t.get("swatches", [])
	if colors.size() == sizes.size() and sizes:
		parts.append(Kit.text(str(sizes[_at_size(t)]), "Strong", Look.IVORY, true))
	elif sizes:
		parts.append(Kit.text(str(sizes[_at_size(t)]), "FigureLead", Look.ORANGE))
	elif t.get("size", ""):
		parts.append(Kit.text(t.size, "FigureLead"))
	if t.has("left"):
		parts.append(Kit.text("%d uses left" % int(t.left), "Small"))
	elif sizes.is_empty():
		parts.append(Kit.text(t.get("about", ""), "Small", null, true))
	for p: Label in parts:
		p.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		c.add_child(p)
	if colors.size() == sizes.size() and sizes:
		c.add_child(Chips.make(colors, _at_size(t), w))
	if sizes.size() > 1:
		var word := "Color" if colors else "Size"
		var h := Kit.hints([["tool_prev", ""], ["tool_next", word]] if _pages() == 1 else [["ui_up", ""], ["ui_down", word]])
		h.alignment = BoxContainer.ALIGNMENT_CENTER
		h.add_theme_constant_override("separation", 8)
		c.add_child(h)

func _at_size(t: Dictionary) -> int:
	var l: Array = t.get("sizes", [])
	return clampi(_size.get(t.id, maxi(0, l.find(t.get("size", "")))), 0, maxi(0, l.size() - 1))

func entered() -> void:
	if Look.still():
		return
	_wheel.pivot_offset = _wheel.size * 0.5
	_wheel.scale = Vector2.ONE * 0.92
	Kit.enter(_wheel, Vector2.ZERO, 0.0, Look.FAST)
	create_tween().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT).tween_property(_wheel, "scale", Vector2.ONE, Look.FAST)

func _point(v: Vector2) -> void:
	var n := _wheel.tools.size()
	if n == 0:
		return
	var i := posmod(roundi((v.angle() + PI / 2) / (TAU / n)), n)
	if i != _hot:
		_hot = i
		Look.sound("ui_move")
		_refresh_middle()

func _refresh_middle() -> void:
	_wheel.hot = _hot
	_wheel.queue_redraw()
	var m := get_node_or_null("Middle")
	if m:
		remove_child(m)
		m.queue_free()
	_middle(_wheel.ring())

func _take() -> void:
	if _hot >= 0 and _hot < _wheel.tools.size():
		var t: Dictionary = _wheel.tools[_hot]
		Look.sound("ui_confirm")
		do("pick", {"id": t.id, "size": t.sizes[_at_size(t)] if t.get("sizes", []) else t.get("size", "")})

func _step(d: int) -> void:
	if _pages() > 1:
		_page = posmod(_page + d, _pages())
		_hot = -1
		rebuild()
	else:
		_other_size(d)

func _other_size(d: int) -> void:
	if _hot >= 0 and _hot < _wheel.tools.size():
		var t: Dictionary = _wheel.tools[_hot]
		if t.get("sizes", []):
			_size[t.id] = posmod(_at_size(t) + d, t.sizes.size())
			Look.sound("ui_select")
			_refresh_middle()

func _input(e: InputEvent) -> void:
	if closing or not is_visible_in_tree():
		return
	if e is InputEventMouseMotion:
		var v: Vector2 = _wheel.make_input_local(e).position - _wheel.size * 0.5
		if v.length() > _wheel.ring() * HOLE * 0.7:
			_point(v)
	elif e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT or e.is_action_pressed("ui_accept"):
		get_viewport().set_input_as_handled()
		_take()
	elif e.is_action_released("tool_wheel"):
		get_viewport().set_input_as_handled()
		if _seen > TAP:
			_take()
	elif e.is_action_pressed("tool_wheel"): # the second tap puts it away
		get_viewport().set_input_as_handled()
		back()
	elif e.is_action_pressed("tool_next"):
		get_viewport().set_input_as_handled()
		_step(1)
	elif e.is_action_pressed("tool_prev"):
		get_viewport().set_input_as_handled()
		_step(-1)
	elif (e.is_action_pressed("ui_up") or e.is_action_pressed("ui_down")) and not e is InputEventJoypadMotion:
		get_viewport().set_input_as_handled()
		_other_size(1 if e.is_action_pressed("ui_down") else -1)
	elif e.is_action_pressed("ui_right", true) or e.is_action_pressed("ui_left", true):
		if not e is InputEventJoypadMotion:
			get_viewport().set_input_as_handled()
			_hot = posmod(_hot + (1 if e.is_action_pressed("ui_right", true) else -1), maxi(1, _wheel.tools.size()))
			Look.sound("ui_move")
			_refresh_middle()

func _process(dt: float) -> void:
	_seen += minf(dt, 0.12) # one long frame, while the wheel is made, does not turn a tap into a hold. Several do: at 5 frames a second a hold is still a hold
	if closing or not _wheel:
		return
	var s := Look.settings()
	if s == null or not s.has_method("stick"):
		return
	var v: Vector2 = s.stick(JOY_AXIS_RIGHT_X, JOY_AXIS_RIGHT_Y)
	var l: Vector2 = s.stick(JOY_AXIS_LEFT_X, JOY_AXIS_LEFT_Y)
	if l.length() > v.length():
		v = l
	if v.length() > 0.55:
		_point(v)
