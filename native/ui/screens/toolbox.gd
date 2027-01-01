extends Screen
## The toolbox: a wheel you point at with the mouse or the right stick, while your feet stay free to walk. A click, a number key, or letting go of a held key takes the tool.
## data: tools [{id, name, icon, about, size ("13 mm"), sizes [..], swatches [hex, as many as sizes, "" for no color of its own], left, group, mark (this is the one you need now), why (a line for it), locked (not yours yet: not shown)}],
##   current (id), title, more {text, action} (a line under the wheel)
## actions: pick {id, size}, back, and whatever `more` names
## The game goes on behind it: player.menu_open = true keeps the walking and stops the looking and using.

const HOLE := 0.44
const MOST := 16          ## on one wheel; with more there are pages of twelve
const PAGE := 12
const TAP := 0.35         ## seconds: a key let go sooner than this was a tap, and the wheel stays open
const MORE := "inspect"   ## the key for the line under the wheel

var _hot := -1
var _page := 0
var _size := {}           ## id: which size is on it
var _wheel: Wheel
var _moved := 0.0         ## how far the mouse has come since it opened
var _pointed := false     ## you chose something since it opened. Without that, letting go of the key takes nothing
var _down := ""           ## a button that went down here: it counts when it comes up, so that nothing of it is left for the game behind
var _aim := Vector2.ZERO  ## where a caught mouse points, from the middle
var _more: Control
var _seen := 0.0          ## how long you could see it. When the picture stops for half a second while it opens, a tap is still a tap

class Wheel extends Control:
	var tools: Array = []
	var hot := -1
	var now := ""
	var t := 0.0
	func _process(dt: float) -> void:
		t += dt
		if not Look.still() and tools.any(func(x: Dictionary) -> bool: return x.get("mark", false)):
			queue_redraw()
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
			if tools[i].get("mark", false): # the one you need now: a wide bright rim that breathes, and a flag outside
				var beat := 0.5 + 0.5 * sin(t * 4.0)
				var q := _slice(c, inn, out + (10.0 if i == hot else 0.0) + 3.0 + 6.0 * beat, a, a + step, gap)
				q.append(q[0])
				draw_polyline(q, Look.BLUE, 5.0, true)
				var u := Vector2.from_angle(a + step * 0.5)
				var o := c + u * (out * cos(minf(step, TAU / 6.0) * 0.5) + 26.0 + 6.0 * beat)
				var w := u.orthogonal() * 13.0
				draw_colored_polygon(PackedVector2Array([o, o + u * 20.0 + w, o + u * 20.0 - w]), Look.BLUE)
			var m := c + Vector2.from_angle(a + step * 0.5) * (inn + out) * 0.505
			var s := minf(clampf(out * 0.17, 34, 58), (inn + out) * 0.5 * step * 0.55)
			draw_texture_rect(Look.icon(tools[i].get("icon", tools[i].id)), Rect2(m - Vector2.ONE * s * 0.5, Vector2.ONE * s), false, Look.CARBON if i == hot else Look.IVORY)
			if mine:
				# the one in your hand has a mark at the rim
				var v := Vector2.from_angle(a + step * 0.5)
				var e := v.orthogonal() * 9
				var q := c + v * (inn + 6)
				draw_colored_polygon(PackedVector2Array([q - e, q + e, q + v * 11]), Look.CARBON if i == hot else Look.ORANGE)
			if i < 9 and not Look.on_pad(): # the number key that takes it
				var f := Look.font("heading")
				var at := c + Vector2.from_angle(a + step * 0.5) * (out * cos(minf(step, TAU / 6.0) * 0.5) - 17.0)
				draw_string(f, at + Vector2(-5, 7), str(i + 1), HORIZONTAL_ALIGNMENT_LEFT, -1, 20, Color(Look.CARBON, 0.8) if i == hot else Look.SILVER)
		var mid := PackedVector2Array()
		var corners := maxi(n, 6)
		for i in corners:
			mid.append(c + Vector2.from_angle(-PI / 2 - step * 0.5 + TAU * i / corners) * (inn - 8))
		draw_colored_polygon(mid, Color(Look.CARBON, 0.95))
	## Straight edges between the corners, so the wheel is a big hex head and not a pie chart.
	func _slice(c: Vector2, r0: float, r1: float, a: float, b: float, gap: float) -> PackedVector2Array:
		var g0 := gap * r1 / r0
		var p := PackedVector2Array()
		var k := maxi(1, ceili((b - a) / (TAU / 6.0) - 0.01)) # with only a few tools a piece is wide and gets a corner of its own
		for i in k + 1:
			p.append(c + Vector2.from_angle(lerpf(a + gap, b - gap, i / float(k))) * r1)
		for i in k + 1:
			p.append(c + Vector2.from_angle(lerpf(b - g0, a + g0, i / float(k))) * r0)
		return p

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

func _init() -> void:
	see_through = true
	add_to_group(Hud.BESIDE)

func _all() -> Array:
	return data.get("tools", []).filter(func(t: Dictionary) -> bool: return not t.get("locked", false))

func _tools() -> Array:
	var all := _all()
	if all.size() <= MOST:
		return all
	return all.slice(_page * PAGE, _page * PAGE + PAGE)

func _pages() -> int:
	var n := _all().size()
	return 1 if n <= MOST else ceili(n / float(PAGE))

func open(d := {}) -> void:
	# It opens at the tool you need, or else at the one in your hand.
	var all: Array = d.get("tools", []).filter(func(t: Dictionary) -> bool: return not t.get("locked", false))
	var i := all.find_custom(func(t: Dictionary) -> bool: return t.get("mark", false))
	if i >= 0 and all.size() > MOST:
		_page = i / PAGE
		i %= PAGE
	_hot = i
	super(d)

func build() -> void:
	dim(0.12).mouse_filter = MOUSE_FILTER_IGNORE
	_wheel = Wheel.new()
	_wheel.tools = _tools()
	_wheel.now = data.get("current", "")
	var r := minf(size.y * 0.4, 400.0)
	_wheel.set_anchors_and_offsets_preset(PRESET_CENTER)
	_wheel.offset_left = -r
	_wheel.offset_right = r
	_wheel.offset_top = -r - _up()
	_wheel.offset_bottom = r - _up()
	_wheel.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(_wheel)
	if _hot < 0:
		for i in _wheel.tools.size():
			if _wheel.tools[i].id == _wheel.now:
				_hot = i
	_wheel.hot = _hot
	_middle(r)
	var low := Kit.row([], Look.S2)
	if _pages() > 1:
		low.add_child(Kit.plate(Kit.hints([["tool_prev", ""], ["tool_next", "Page %d of %d" % [_page + 1, _pages()]]]), Color(Look.CARBON, 0.93), 7, 18, 8))
	var more: Dictionary = data.get("more", {}) if data.get("more") else {}
	_more = null
	if more:
		_more = Kit.plate(Kit.hints([[MORE, more.get("text", "More tools")]]), Color(Look.CARBON, 0.93), 7, 18, 8)
		low.add_child(_more)
	if low.get_child_count():
		low.set_anchors_and_offsets_preset(PRESET_CENTER_BOTTOM)
		low.grow_horizontal = GROW_DIRECTION_BOTH
		low.grow_vertical = GROW_DIRECTION_BEGIN
		low.offset_bottom = -20
		low.offset_top = -20
		add_child(low)
	else:
		low.free()
	if Look.setting("gameplay", "legend", true):
		_keys()

## Room for the line under the wheel.
func _up() -> float:
	return 24.0 if _pages() > 1 or data.get("more") else 0.0

## At an engine you stand still.
func _walking() -> bool:
	return not data.get("tools", []).any(func(t: Dictionary) -> bool: return str(t.id).begins_with("work:"))

## What the keys do while it is open, in the corner where the list of keys always is.
func _keys() -> void:
	var pad := Look.on_pad()
	var point := Kit.row([KeyGlyph.make("look_up+look_down+look_left+look_right", 26) if pad else Kit.icon("mouse", 26, Look.IVORY), Kit.text("Point at a tool", "Small")], 10)
	var line := func(a: String, s: String) -> Control: return Kit.row([KeyGlyph.make(a, 26), Kit.text(s, "Small")], 10)
	var lines := [line.call("move_forward+move_left+move_back+move_right", "Keep walking")] if _walking() else []
	var c := Kit.col(lines + [point, line.call("ui_accept" if pad else "use", "Take it"), line.call("tool_wheel", "Put the toolbox away")], 3)
	var p := Kit.plate(c, Color(Look.CARBON, 0.72), 7, 16, 10)
	p.mouse_filter = MOUSE_FILTER_IGNORE
	p.set_anchors_and_offsets_preset(PRESET_BOTTOM_LEFT)
	p.grow_vertical = GROW_DIRECTION_BEGIN
	p.offset_left = Hud.EDGE
	p.offset_top = -Hud.EDGE
	p.offset_bottom = -Hud.EDGE
	add_child(p)

func _middle(r: float) -> void:
	var c := Kit.col([], 4)
	c.name = "Middle"
	c.alignment = BoxContainer.ALIGNMENT_CENTER
	var w := r * HOLE * 1.6
	c.set_anchors_and_offsets_preset(PRESET_CENTER)
	c.offset_left = -w * 0.5
	c.offset_right = w * 0.5
	var up := _up()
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
	if t.get("why", ""):
		parts.append(Kit.text(t.why, "SmallStrong", Look.BLUE if t.get("mark", false) else Look.IVORY, true))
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

## It is there at once, and gone at once.
func entered() -> void:
	pass

func close() -> void:
	remove_from_group(Hud.BESIDE)
	visible = false
	super()

func _point(v: Vector2) -> void:
	var n := _wheel.tools.size()
	if n == 0:
		return
	_pointed = true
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

## Everything about pointing and choosing ends here. Only the walking goes through to the game.
func _input(e: InputEvent) -> void:
	if closing or not is_visible_in_tree():
		return
	if e is InputEventMouseMotion:
		_mouse(e)
		get_viewport().set_input_as_handled()
	elif e is InputEventMouseButton and e.button_index in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT] or e.is_action("use") or e.is_action("ui_accept") or e.is_action("alt"):
		_button(e)
	elif e.is_action_released("tool_wheel"):
		get_viewport().set_input_as_handled()
		if _seen > TAP and _pointed:
			_take()
	elif e.is_action_pressed("tool_wheel") or e.is_action_pressed("ui_cancel"): # the second tap puts it away
		get_viewport().set_input_as_handled()
		back()
	elif e is InputEventKey and _number(e) > 0:
		get_viewport().set_input_as_handled()
		if e.pressed and not e.is_echo() and _number(e) <= _wheel.tools.size():
			_hot = _number(e) - 1
			_take()
	elif e.is_action_pressed(MORE) and data.get("more"):
		get_viewport().set_input_as_handled()
		do(data.more.get("action", "catalog"))
	elif e.is_action_pressed("tool_next"):
		get_viewport().set_input_as_handled()
		_step(1)
	elif e.is_action_pressed("tool_prev"):
		get_viewport().set_input_as_handled()
		_step(-1)
	elif not e is InputEventJoypadMotion and not _walks(e):
		if e.is_action_pressed("ui_up") or e.is_action_pressed("ui_down"):
			get_viewport().set_input_as_handled()
			_other_size(1 if e.is_action_pressed("ui_down") else -1)
		elif e.is_action_pressed("ui_right", true) or e.is_action_pressed("ui_left", true):
			get_viewport().set_input_as_handled()
			_pointed = true
			_hot = posmod(_hot + (1 if e.is_action_pressed("ui_right", true) else -1), maxi(1, _wheel.tools.size()))
			Look.sound("ui_move")
			_refresh_middle()

## Whoever walks with the arrow keys keeps them for that.
func _walks(e: InputEvent) -> bool:
	return ["move_forward", "move_back", "move_left", "move_right"].any(func(a: String) -> bool: return e.is_action(a))

func _number(e: InputEventKey) -> int:
	var k := e.physical_keycode if e.physical_keycode else e.keycode
	return k - KEY_0 if k > KEY_0 and k <= KEY_9 else k - KEY_KP_0 if k > KEY_KP_0 and k <= KEY_KP_9 else 0

## A button counts when it comes up again. On the way down the game behind would still find it pressed, and use the tool you just took.
func _button(e: InputEvent) -> void:
	get_viewport().set_input_as_handled()
	var id := "away" if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_RIGHT or not e is InputEventMouseButton and e.is_action("alt") else "take"
	if e.is_pressed() and not e.is_echo():
		_down = id
	elif not e.is_pressed() and _down == id:
		_down = ""
		if id == "away":
			back()
		elif e is InputEventMouseButton and _more and Controls.mouse != Input.MOUSE_MODE_CAPTURED and _more.get_global_rect().has_point(_more.get_canvas_transform().affine_inverse() * e.position):
			do(data.more.get("action", "catalog"))
		else:
			_take()

## A free mouse points where it is. A caught one has no place, so its movements are added up.
func _mouse(e: InputEventMouseMotion) -> void:
	_moved += e.relative.length()
	var v: Vector2 = _wheel.make_input_local(e).position - _wheel.size * 0.5
	if Controls.mouse == Input.MOUSE_MODE_CAPTURED:
		_aim = (_aim + e.relative).limit_length(_wheel.ring() * 0.75)
		v = _aim
	if _moved > 6.0 and v.length() > _wheel.ring() * HOLE * 0.7:
		_point(v)

func _process(dt: float) -> void:
	_seen += minf(dt, 0.12) # one long frame, while the wheel is made, does not turn a tap into a hold. Several do: at 5 frames a second a hold is still a hold
	if closing or not _wheel:
		return
	var s := Look.settings()
	if s == null or not s.has_method("stick"):
		return
	var v: Vector2 = s.stick(JOY_AXIS_RIGHT_X, JOY_AXIS_RIGHT_Y) # the left one walks
	if v.length() > 0.55:
		_point(v)
