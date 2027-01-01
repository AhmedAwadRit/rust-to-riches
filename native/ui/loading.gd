class_name LoadingBolt
extends Control
## While the game loads: the instruments of an old car wake up. The ignition lights every warning lamp, the needle of the rev counter goes
## once up and back, and from then on the needle is how far the loading is. The lamps go out as things are ready, the odometer counts the percent.
## When everything is there the instruments fade, and the logo glides to the place where the opening (ui/screens/title.gd) shows it, so there is no cut.
## Everything is drawn from the size of this control, so it is centered at any resolution.

const FROM := PI * 0.75       ## the needle at rest. It turns through SPAN
const SPAN := PI * 1.5
const SWEEP := 1.0            ## seconds up and back
const LAMPS := [["key", "red"], ["electrics", "red"], ["cooling", "red"], ["brakes", "red"], ["engine", "amber"], ["fuel", "amber"], ["flashlight", "amber"], ["car", "amber"]]

var goal := 0.0               ## how far things are, 0 to 1
var _at := 0.0                ## what the needle has reached of it. Never goes back
var _t := 0.0
var _over := false            ## loaded: no more sweep
var _shown := 1.0             ## of the instruments
var _glide := 0.0             ## the logo on its way to the opening
var _word: Label
var _logo: Control

func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	theme = Look.theme()
	_logo = (load("res://ui/screens/title.gd") as GDScript).Logo.new(100.0)
	add_child(_logo)
	_word = Kit.text("", "Body", Look.SILVER)
	_word.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	add_child(_word)
	_place()
	modulate.a = 0.0
	create_tween().tween_property(self, "modulate:a", 1.0, 0.2)

## What is being done now, and how much of everything is done once this is.
func step(what: String, until: float) -> void:
	_word.text = what
	goal = maxf(goal, until)

## The needle runs to the red line, the instruments fade, and the logo goes to where the opening has it.
func done() -> void:
	goal = 1.0
	_over = true
	var t := create_tween().set_parallel()
	t.tween_method(func(v: float) -> void: _at = maxf(_at, v), _at, 1.0, 0.2)
	t.tween_property(self, "_shown", 0.0, 0.22).set_delay(0.16)
	if not Look.still():
		t.tween_property(self, "_glide", 1.0, 0.4).set_delay(0.1).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
	await t.finished
	_glide = 1.0
	_place()

# ---------- where things are ----------

## How big everything is: 1 at 1920 x 1080.
func unit() -> float:
	return minf(size.x / 1920.0, size.y / 1080.0)

## The middle of the rev counter.
func dial() -> Vector2:
	return Vector2(size.x * 0.5, size.y * 0.5 + 60.0 * unit())

## The logo above the instruments while loading.
func logo_rect() -> Rect2:
	var h := 190.0 * unit()
	var z := Vector2(h * _logo.ratio(), h)
	return Rect2(Vector2((size.x - z.x) * 0.5, dial().y - 277.0 * unit() - h), z)

## The logo in the opening, before anybody has pressed a key. ui/screens/title.gd asks here too.
static func home(view: Vector2, ratio: float) -> Rect2:
	var h := 340.0 if view.x >= 1560.0 else 250.0
	var z := Vector2(h * ratio, h)
	return Rect2((view - z) * 0.5 - Vector2(0, 40), z)

func _place() -> void:
	var a := logo_rect()
	var b := home(size, _logo.ratio())
	var h := lerpf(a.size.y, b.size.y, _glide)
	_logo.custom_minimum_size = Vector2(h * _logo.ratio(), h)
	_logo.size = _logo.custom_minimum_size
	_logo.position = Vector2((size.x - h * _logo.ratio()) * 0.5, lerpf(a.position.y, b.position.y, _glide))
	_logo.queue_redraw()
	_word.add_theme_font_size_override("font_size", maxi(12, roundi(24.0 * unit())))
	_word.size = Vector2(size.x, 0)
	_word.position = Vector2(0, dial().y + 249.0 * unit())
	_word.modulate.a = _shown

# ---------- the needles ----------

func _process(dt: float) -> void:
	_t += minf(dt, 0.05) # one long frame does not swallow the waking up
	# Loading comes in lumps. The needle never jumps: it runs after the truth and slows down shortly before it.
	_at = move_toward(_at, goal, maxf(0.03, (goal - _at) * 2.6) * minf(dt, 0.05))
	_place()
	queue_redraw()

## Where the needle stands: the sweep, as long as that is ahead of the loading.
func needle() -> float:
	if _over or Look.still() or _t < 0.3 or _t > 0.3 + SWEEP:
		return _at
	return maxf(_at, sin((_t - 0.3) / SWEEP * PI))

## A lamp is on from the ignition until its share of the loading is done.
func lamp(i: int) -> float:
	var on := 1.0 if Look.still() else clampf((_t - 0.06 * i) / 0.08, 0.0, 1.0)
	return on * clampf(((i + 1.0) / (LAMPS.size() + 0.5) - _at) / 0.03, 0.0, 1.0)

func _draw() -> void:
	if _shown <= 0.0:
		return
	var u := unit()
	draw_set_transform(dial(), 0.0, Vector2(u, u)) # from here on everything is in units of a 1080 picture, from the middle of the big dial
	var a := _shown
	var box := CutBox.shape(Rect2(-500, -215, 1000, 430), 30.0)
	draw_colored_polygon(box, Color(Look.GRAPHITE, a))
	box.append(box[0])
	draw_polyline(box, Color(Look.STEEL, a), 2.0, true)
	_gauge(Vector2(-345, -45), "fuel", "E", "F", 0.12 + 0.6 * smoothstep(0.0, 0.8, 1.0 if Look.still() else _t), a)
	_gauge(Vector2(345, -45), "cooling", "C", "H", 0.06 + 0.46 * _at, a)
	for i in LAMPS.size():
		var x := (-345.0 if i < 4 else 345.0) + ((i % 4) - 1.5) * 58.0
		_lamp(Vector2(x, 138), LAMPS[i][0], Look.RED if LAMPS[i][1] == "red" else Look.AMBER, lamp(i), a)
	_big(a)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)

func _tick(at: Vector2, v: Vector2, r0: float, r1: float, col: Color, w: float) -> void:
	draw_line(at + v * r0, at + v * r1, col, w, true)

func _big(a: float) -> void:
	var r := 188.0
	draw_circle(Vector2.ZERO, r, Color(Look.CARBON, a), true, -1.0, true)
	draw_arc(Vector2.ZERO, r, 0, TAU, 128, Color(Look.STEEL, a), 3.0, true)
	draw_arc(Vector2.ZERO, r - 15.0, FROM + SPAN * 0.875, FROM + SPAN, 40, Color(Look.RED, a), 10.0, true)
	var f := Look.font("heading")
	for i in 41:
		var v := Vector2.from_angle(FROM + SPAN * i / 40.0)
		var big := i % 5 == 0
		_tick(Vector2.ZERO, v, r - (32.0 if big else 20.0), r - 10.0, Color(Look.IVORY if big else Look.SILVER, a), 3.0 if big else 1.5)
		if big:
			_centered(f, str(i / 5), v * (r - 52.0), 30, Color(Look.RED_TEXT if i >= 35 else Look.IVORY, a))
	_centered(f, "x 1000 rpm", Vector2(0, -56), 20, Color(Look.SILVER, a))
	_odometer(Vector2(0, 88), a)
	var n := Vector2.from_angle(FROM + SPAN * clampf(needle(), 0.0, 1.0))
	var s := n.orthogonal() * 5.0
	draw_colored_polygon(PackedVector2Array([n * (r - 24.0), n * -26.0 + s, n * -26.0 - s]), Color(Look.ORANGE, a))
	draw_circle(Vector2.ZERO, 17.0, Color(Look.GUNMETAL, a), true, -1.0, true)
	draw_circle(Vector2.ZERO, 6.0, Color(Look.STEEL, a), true, -1.0, true)

## Three drums that roll over, and a percent sign.
func _odometer(at: Vector2, a: float) -> void:
	var f := Look.font("figure_strong")
	var v := clampf(_at, 0.0, 1.0) * 100.0
	var w := 27.0
	var h := 38.0
	var x0 := at.x - (w * 3.0 + 26.0) * 0.5
	draw_rect(Rect2(x0 - 4, at.y - h * 0.5 - 4, w * 3.0 + 8, h + 8), Color(Look.GUNMETAL, a))
	for i in 3:
		var tens := pow(10.0, 2 - i)
		var digit := floorf(v / tens)
		# a drum turns while the one to its right goes from nine to nought
		var roll := v - floorf(v) if i == 2 else clampf(fmod(v, tens) - (tens - 1.0), 0.0, 1.0)
		roll = smoothstep(0.55, 1.0, roll)
		var x := x0 + w * i
		draw_rect(Rect2(x + 1, at.y - h * 0.5, w - 2, h), Color(Look.IVORY, a))
		for k in 2:
			var y := (k - roll) * h
			var near := 1.0 - absf(y) / h
			if near > 0.05:
				_centered(f, str(int(digit + k) % 10), Vector2(x + w * 0.5, at.y + y * 0.5), int(28 * (0.5 + 0.5 * near)), Color(Look.INK, a * near * near))
	_centered(Look.font("heading"), "%", Vector2(x0 + w * 3.0 + 19.0, at.y), 28, Color(Look.SILVER, a))

func _gauge(at: Vector2, icon_id: String, low: String, high: String, k: float, a: float) -> void:
	var r := 104.0
	draw_circle(at, r, Color(Look.CARBON, a), true, -1.0, true)
	draw_arc(at, r, 0, TAU, 96, Color(Look.STEEL, a), 2.0, true)
	var from := PI * 1.2
	var span := PI * 0.6
	for i in 9:
		_tick(at, Vector2.from_angle(from + span * i / 8.0), r - (24.0 if i % 4 == 0 else 17.0), r - 9.0, Color(Look.IVORY if i % 4 == 0 else Look.SILVER, a), 2.5 if i % 4 == 0 else 1.5)
	var f := Look.font("heading")
	_centered(f, low, at + Vector2.from_angle(from) * (r - 40.0), 24, Color(Look.IVORY, a))
	_centered(f, high, at + Vector2.from_angle(from + span) * (r - 40.0), 24, Color(Look.IVORY, a))
	draw_texture_rect(Look.icon(icon_id), Rect2(at + Vector2(-17, 38), Vector2(34, 34)), false, Color(Look.SILVER, a))
	var n := Vector2.from_angle(from + span * clampf(k, 0.0, 1.0))
	var side := n.orthogonal() * 3.5
	draw_colored_polygon(PackedVector2Array([at + n * (r - 20.0), at - n * 14.0 + side, at - n * 14.0 - side]), Color(Look.ORANGE, a))
	draw_circle(at, 10.0, Color(Look.GUNMETAL, a), true, -1.0, true)

func _lamp(at: Vector2, icon_id: String, c: Color, on: float, a: float) -> void:
	if on > 0.0:
		draw_circle(at, 25.0, Color(c, 0.16 * on * a), true, -1.0, true)
	draw_texture_rect(Look.icon(icon_id), Rect2(at - Vector2(17, 17), Vector2(34, 34)), false, Color(Look.STEEL.lerp(c, on), a))

func _centered(f: Font, s: String, at: Vector2, px: int, c: Color) -> void:
	var z := f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, px)
	draw_string(f, at + Vector2(-z.x * 0.5, f.get_ascent(px) - z.y * 0.5), s, HORIZONTAL_ALIGNMENT_LEFT, -1, px, c)
