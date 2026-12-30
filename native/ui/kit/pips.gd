class_name Pips extends Control
## A few hex heads in a row: patience left, calls of the hammer. Full ones count.

var n := 5
var on := 5
var px := 22.0
var warn_at := 1
var color := Look.IVORY

static func make(full: int, of: int, size_px := 22.0, warn := 1, tint := Look.IVORY) -> Pips:
	var p := Pips.new()
	p.on = full
	p.n = of
	p.px = size_px
	p.warn_at = warn
	p.color = tint
	p.custom_minimum_size = Vector2(of * (size_px + 7) - 7, size_px)
	p.size_flags_vertical = SIZE_SHRINK_CENTER
	p.mouse_filter = MOUSE_FILTER_IGNORE
	return p

func _draw() -> void:
	for i in n:
		var c := Vector2(i * (px + 7) + px * 0.5, size.y * 0.5)
		var p := PackedVector2Array()
		for j in 7:
			p.append(c + Vector2.from_angle(deg_to_rad(60 * j)) * (px * 0.5 - 1))
		var col := Look.RED_TEXT if on <= warn_at else color
		if i < on:
			draw_colored_polygon(p.slice(0, 6), col)
			draw_polyline(p, col, 1.0, true)
		else:
			draw_polyline(p, Look.STEEL.lightened(0.2), 2.0, true)
