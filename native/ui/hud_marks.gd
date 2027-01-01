extends RefCounted
## Two things the HUD draws over the picture: a mark at a place in the world, and a frame around a part of the interface.

## The color says what a mark means, and so do its shape and its icon.
const KINDS := {
	"blue": [Look.BLUE, "square", "down"],     ## the goal now
	"green": [Look.GREEN, "round", "fine"],    ## ready
	"amber": [Look.AMBER, "diamond", "warning"], ## something else first
	"red": [Look.RED_TEXT, "cross", "close"],  ## broken or blocked
	"white": [Look.IVORY, "corners", "eye"],   ## can be looked at
}

class Pointer extends Control:
	var hud: Hud
	var info := {}
	var _t := 0.0

	func _process(dt: float) -> void:
		if info:
			_t += dt
			queue_redraw()

	## Where the mark goes: {at, edge (the thing is out of sight, so this is an arrow at the edge), way, meters}
	func place() -> Dictionary:
		var cam := get_viewport().get_camera_3d() if is_inside_tree() else null
		if cam == null or not info.get("world") is Vector3:
			return {}
		var w: Vector3 = info.world
		var near := cam.global_transform.affine_inverse() * w
		var out := {"at": size * 0.5, "edge": true, "way": Vector2.DOWN, "meters": near.length()}
		if near.z < -0.05:
			out.at = cam.unproject_position(w)
			out.edge = not Rect2(Vector2.ZERO, size).grow(-36).has_point(out.at)
			out.way = (out.at - size * 0.5).normalized()
		else: # behind you: to the side it is nearer to
			out.way = Vector2(near.x if absf(near.x) > 0.02 else 1.0, -near.y * 0.3).normalized()
		if out.edge:
			out.at = size * 0.5 + out.way * (size * 0.5 - Vector2(96, 118))
		return out

	func _draw() -> void:
		if info.is_empty():
			return
		var p := place()
		if p.is_empty():
			return
		var kind: Array = KINDS.get(info.get("color", "blue"), KINDS.blue)
		var c: Color = kind[0]
		var beat := 0.0 if Look.still() else 0.5 + 0.5 * sin(_t * 3.4)
		var at: Vector2 = p.at
		if p.edge:
			var way: Vector2 = p.way
			var tip := at + way * (22.0 + 7.0 * beat)
			var side := way.orthogonal() * 19.0
			var a := PackedVector2Array([tip, tip - way * 32.0 + side, tip - way * 23.0, tip - way * 32.0 - side])
			draw_colored_polygon(a, c)
			a.append(a[0])
			draw_polyline(a, Color(Look.CARBON, 0.85), 2.0, true)
		else:
			_mark(at, 27.0 + 5.0 * beat, kind[1], c)
		_word(p, kind[2], c)

	func _mark(at: Vector2, r: float, shape: String, c: Color) -> void:
		var lines: Array[PackedVector2Array] = []
		match shape:
			"round":
				for i in 4:
					var a := PackedVector2Array()
					for j in 9:
						a.append(at + Vector2.from_angle(PI * 0.5 * i + 0.22 + (PI * 0.5 - 0.44) * j / 8.0) * r)
					lines.append(a)
			"diamond":
				for i in 4:
					var v := Vector2.from_angle(PI * 0.5 * i) * r * 1.2
					var n := v.rotated(PI * 0.5)
					lines.append(PackedVector2Array([at + v.lerp(n, 0.36), at + v, at + v.lerp(-n, 0.36)]))
			_:
				var arm := 0.3 if shape == "corners" else 0.62
				for s: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
					var k := at + s * r
					if shape == "cross":
						lines.append(PackedVector2Array([k, k - s * r * 0.5]))
					else:
						lines.append(PackedVector2Array([k - Vector2(s.x * r * arm, 0), k, k - Vector2(0, s.y * r * arm)]))
		for l in lines:
			draw_polyline(l, Color(Look.CARBON, 0.7), 7.0, true)
		for l in lines:
			draw_polyline(l, c, 3.0, true)

	func _word(p: Dictionary, icon_id: String, c: Color) -> void:
		var s: String = info.get("text", "")
		if p.meters > 4.0 or info.get("far", false):
			s += ("  " if s else "") + "%d m" % maxi(1, roundi(p.meters))
		if s == "":
			return
		var f := Look.font("strong")
		var z := Vector2(f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, Look.T_SMALL).x + 58.0, 36.0)
		var under: bool = hud != null and hud._part.visible # beside the thing hangs its own panel then, so the word goes below
		var at: Vector2 = p.at + (Vector2(0, 62.0) if under else Vector2(0, -62.0))
		if p.edge:
			at = p.at - p.way * Vector2(z.x * 0.5 + 34.0, 46.0)
		var box := Rect2((at - z * 0.5).clamp(Vector2(24, 24), (size - z - Vector2(24, 24)).max(Vector2(24, 24))), z)
		draw_colored_polygon(CutBox.shape(box, 6.0), Color(Look.CARBON, 0.92))
		draw_rect(Rect2(box.position + Vector2(8, z.y - 3), Vector2(z.x - 16, 3)), c)
		var id := "up" if icon_id == "down" and under else icon_id
		draw_texture_rect(Look.icon(id), Rect2(box.position + Vector2(12, 7), Vector2(20, 20)), false, c)
		draw_string(f, box.position + Vector2(42, 24), s, HORIZONTAL_ALIGNMENT_LEFT, -1, Look.T_SMALL, Look.IVORY)

## A calm frame around a part of the interface, with a short line beside it. Also the green pulse of a step that is done.
class Spot extends Control:
	var hud: Hud
	var id := ""
	var flash := 0.0
	var _t := 0.0
	var _plate := PanelContainer.new()
	var _said := ""

	func _ready() -> void:
		_plate.mouse_filter = MOUSE_FILTER_IGNORE
		_plate.visible = false
		add_child(_plate)

	func at(what: String, text: String) -> void:
		id = what
		_t = 0.0
		if text != _said:
			_said = text
			for k in _plate.get_children():
				_plate.remove_child(k)
				k.queue_free()
			_plate.add_theme_stylebox_override("panel", Look.cut(Color(Look.CARBON, 0.95), 18, 11, 7))
			_plate.add_child(Kit.words(text, 340.0, "strong", Look.T_BODY))
			_plate.reset_size()
		_plate.visible = false
		queue_redraw()

	func _process(dt: float) -> void:
		_t += dt
		if flash > 0.0:
			flash = maxf(0.0, flash - dt / 0.9)
			queue_redraw()
		if id == "":
			return
		var r := hud.rect_of(id)
		_plate.visible = r.has_area() and _said != ""
		if _plate.visible:
			_plate.position = beside(r, _plate.size)
		queue_redraw()

	## Below or above the part, or at its side: wherever there is room.
	func beside(r: Rect2, z: Vector2) -> Vector2:
		var gap := 26.0
		var x := clampf(r.get_center().x - z.x * 0.5, 24.0, maxf(24.0, size.x - z.x - 24.0))
		if id == "crosshair" or id == "prompt":
			return Vector2(x, r.position.y - gap - z.y)
		if r.end.y + gap + z.y < size.y * 0.6:
			return Vector2(x, r.end.y + gap)
		if r.position.y - gap - z.y > 24.0:
			return Vector2(x, r.position.y - gap - z.y)
		return Vector2(r.position.x - gap - z.x if r.get_center().x > size.x * 0.5 else r.end.x + gap, clampf(r.get_center().y - z.y * 0.5, 24.0, size.y - z.y - 24.0))

	func _frame(r: Rect2, c: Color, w: float) -> void:
		var q := CutBox.shape(r, 9.0)
		q.append(q[0])
		q.append(q[1])
		draw_polyline(q, c, w, true)

	func _draw() -> void:
		if flash > 0.0 and hud:
			var g := hud.rect_of("objective")
			if g.has_area():
				_frame(g.grow(2.0 + 10.0 * (1.0 - flash)), Color(Look.GREEN, flash), 4.0)
		if id == "" or hud == null:
			return
		var r := hud.rect_of(id)
		if not r.has_area():
			return
		var beat := 0.5 if Look.still() else 0.5 + 0.5 * sin(_t * 3.0)
		_frame(r.grow(8.0 + 4.0 * beat), Color(Look.CARBON, 0.6), 7.0)
		_frame(r.grow(8.0 + 4.0 * beat), Color(Look.BLUE, 0.7 + 0.3 * beat), 3.0)
