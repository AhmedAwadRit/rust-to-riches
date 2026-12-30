class_name LoadingBolt
extends Control
## While the game loads: the bolt of the logo, where the logo will be, being run in. The ring round it says how far. When the game is
## there the letter and the name grow round the same bolt (ui/screens/title.gd), so there is no cut between waiting and beginning.

const ART := "res://assets/ui/logo_r.svg"

var goal := 0.0                ## how far things are, 0 to 1
var _at := 0.0
var _word: Label
var _wide := 1.0
var _ring := 1.0

func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	theme = Look.theme()
	var r: Texture2D = load(ART)
	_wide = float(r.get_width()) / r.get_height()
	_word = Kit.text("", "Small", Look.SILVER)
	add_child(_word)
	modulate.a = 0.0
	create_tween().tween_property(self, "modulate:a", 1.0, 0.25)

## What is being done now, and how much of everything is done once this is.
func step(what: String, until: float) -> void:
	_word.text = what
	goal = maxf(goal, until)

## Closes the ring and takes it away, so that nothing but the bolt is left for the opening to go on with.
func done() -> void:
	goal = 1.0
	var t := create_tween().set_parallel()
	t.tween_method(func(v: float) -> void: _at = maxf(_at, v), _at, 1.0, 0.3)
	t.tween_property(self, "_ring", 0.0, 0.25).set_delay(0.25)
	t.tween_property(_word, "modulate:a", 0.0, 0.25)
	await t.finished

## The middle of the bolt in the logo of the opening. Same sums as Logo and _opening() in ui/screens/title.gd.
static func bolt_at(view: Vector2, h: float, wide: float) -> Vector2:
	return (view - Vector2(h * wide, h)) * 0.5 - Vector2(0, 40) + Vector2(458.0, 470.0) * h / 1498.0

func _process(dt: float) -> void:
	# Loading comes in lumps. The ring never jumps: it runs after the truth and slows down shortly before it.
	_at = move_toward(_at, goal, maxf(0.02, (goal - _at) * 2.2) * minf(dt, 0.05))
	var h := 340.0 if get_viewport_rect().size.x >= 1560.0 else 250.0
	_word.position = bolt_at(get_viewport_rect().size, h, _wide) + Vector2(h * 200.0 / 1498.0 * 1.62 + 26.0, -_word.size.y * 0.5) # where the name will be
	custom_minimum_size.x = h # remembered for _draw
	queue_redraw()

func _draw() -> void:
	var h := maxf(custom_minimum_size.x, 250.0)
	var c := bolt_at(get_viewport_rect().size, h, _wide)
	var r := h * 200.0 / 1498.0
	var p := PackedVector2Array()
	for i in 7:
		p.append(c + Vector2.from_angle(deg_to_rad(60.0 * i - 300.0 * (1.0 - _at) - 300.0)) * r)
	draw_colored_polygon(p.slice(0, 6), Look.ORANGE)
	draw_polyline(p, Look.ORANGE, 1.0, true)
	draw_arc(c, r * 1.62, 0.0, TAU, 96, Color(Look.SILVER, 0.18 * _ring), 2.0, true)
	if _at > 0.004:
		draw_arc(c, r * 1.62, -PI * 0.5, -PI * 0.5 + TAU * _at, 96, Color(Look.IVORY, _ring), 2.0, true)
