class_name ShopSign extends Control
## The board over the door, in the lettering of the logo. The name shrinks to fit.

var words := "":
	set(v):
		words = v
		queue_redraw()
var line := "Used cars bought, fixed and sold"

func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE

func _draw() -> void:
	var r := Rect2(Vector2.ZERO, size)
	var c := size.y * 0.07
	draw_colored_polygon(CutBox.shape(r, c), Look.INK)
	draw_colored_polygon(CutBox.shape(r.grow(-size.y * 0.022), c * 0.85), Look.PAPER)
	var f := Look.font("sign")
	var room := size.x * 0.86
	var s := words if words else "Your name here"
	var fs := int(size.y * 0.5)
	var w := f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
	if w > room:
		fs = int(fs * room / w)
		w = f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
	var cap := fs * 0.7
	var small := int(size.y * 0.125)
	var gap := size.y * 0.11
	var top := (size.y - cap - gap - small * 0.7) * 0.5
	draw_string(f, Vector2((size.x - w) * 0.5, top + cap), s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Look.INK if words else Look.INK_LINE)
	var lw := f.get_string_size(line, HORIZONTAL_ALIGNMENT_LEFT, -1, small).x
	draw_string(f, Vector2((size.x - lw) * 0.5, top + cap + gap + small * 0.7), line, HORIZONTAL_ALIGNMENT_LEFT, -1, small, Color("c9581b"))
