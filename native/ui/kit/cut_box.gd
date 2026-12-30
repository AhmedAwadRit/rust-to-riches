class_name CutBox extends StyleBox
## The only box shape in the interface: flat color, corners cut at the 60 degrees of a bolt head when `cut` is set,
## and if asked a line around it, a bar at the left (the needle that says "you are here") or a line underneath.

@export var color := Color.BLACK
@export var cut := 0.0
@export var line := Color(0, 0, 0, 0)
@export var line_width := 2.0
@export var line_gap := 0.0
@export var bar := Color(0, 0, 0, 0)
@export var under := Color(0, 0, 0, 0)

static func shape(r: Rect2, c: float) -> PackedVector2Array:
	if c <= 0.0:
		return PackedVector2Array([r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)])
	var d := minf(c * 1.732, r.size.y * 0.5)
	var x0 := r.position.x
	var y0 := r.position.y
	var x1 := r.end.x
	var y1 := r.end.y
	return PackedVector2Array([Vector2(x0 + c, y0), Vector2(x1 - c, y0), Vector2(x1, y0 + d), Vector2(x1, y1 - d), Vector2(x1 - c, y1), Vector2(x0 + c, y1), Vector2(x0, y1 - d), Vector2(x0, y0 + d)])

func _draw(to: RID, r: Rect2) -> void:
	if color.a > 0.0:
		if cut <= 0.0:
			RenderingServer.canvas_item_add_rect(to, r, color)
		else:
			var p := shape(r, cut)
			RenderingServer.canvas_item_add_polygon(to, p, PackedColorArray([color]))
			# a hair of the same color around it softens the slanted edges
			p.append(p[0])
			RenderingServer.canvas_item_add_polyline(to, p, PackedColorArray([color]), 0.8, true)
	if line.a > 0.0 and line_width > 0.0:
		var q := shape(r.grow(line_gap), cut + line_gap * 0.55 if cut > 0.0 else 0.0)
		q.append(q[0])
		q.append(q[1])
		RenderingServer.canvas_item_add_polyline(to, q, PackedColorArray([line]), line_width, cut > 0.0)
	if bar.a > 0.0:
		RenderingServer.canvas_item_add_rect(to, Rect2(r.position, Vector2(4, r.size.y)), bar)
	if under.a > 0.0:
		RenderingServer.canvas_item_add_rect(to, Rect2(r.position.x, r.end.y - 2, r.size.x, 2), under)
