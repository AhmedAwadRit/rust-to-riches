class_name GaugeFace
extends Control
## Everything a player reads off an instrument, drawn: the glass of a multimeter, dials, the card with the compression figures, the tube of the
## engine analyser. It lives on the instrument itself, through `panel`. Set `data` and call `show_data`.

const INK := Color("24346b")
const PAPER := Color("e9e3d2")
const LCD := Color("aebba3")
const LCD_INK := Color("1c241d")
const TUBE := Color("07120d")
const GREEN := Color("7df0a6")
const AMBER := Color("ffbf5a")
## Seven segments: a b c d e f g
const SEG := {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg", "-": "g", " ": "", "L": "fed", "O": "abcdef"}

var kind := ""
var data := {}

## A flat screen of `size_m` meters that faces +Z, with this face on it. live: drawn every frame.
static func panel(kind_: String, px: Vector2i, size_m: Vector2, glow := 0.0) -> MeshInstance3D:
	var port := SubViewport.new()
	port.size = px
	port.disable_3d = true
	port.render_target_update_mode = SubViewport.UPDATE_ONCE
	var f := GaugeFace.new()
	f.kind = kind_
	f.size = px
	port.add_child(f)
	var m := MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = size_m
	m.mesh = q
	m.add_child(port)
	var mat := StandardMaterial3D.new()
	mat.albedo_texture = port.get_texture()
	mat.roughness = 0.9
	mat.metallic_specular = 0.0 # a lamp in the glass is pretty, and you cannot read a thing
	mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR
	if glow > 0.0:
		mat.albedo_color = Color(0.12, 0.12, 0.12)
		mat.emission_enabled = true
		mat.emission_texture = port.get_texture()
		mat.emission_energy_multiplier = glow
	if kind_ in ["psi", "toe", "frame"]: # round
		port.transparent_bg = true
		mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	m.material_override = mat
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.set_meta("face", f)
	return m

static func of(panel_: Node) -> GaugeFace:
	return panel_.get_meta("face")

func show_data(d: Dictionary) -> void:
	if d == data:
		return
	data = d.duplicate(true)
	queue_redraw()
	(get_parent() as SubViewport).render_target_update_mode = SubViewport.UPDATE_ONCE

func _draw() -> void:
	match kind:
		"lcd": _lcd()
		"psi": _dial(0, 300, 50, 10, "PSI", "COMPRESSION", Readings.GOOD.compression)
		"toe": _dial(-12, 12, 4, 1, "mm", "TOE", Readings.GOOD.toe)
		"frame": _dial(-12, 12, 4, 1, "mm", "FRAME", Readings.GOOD.frame)
		"vu": _vu()
		"card": _card()
		"tube": _tube()
		"mm_scale": _knob_scale()

func _text(f: String, at: Vector2, s: String, px: int, c: Color, align := HORIZONTAL_ALIGNMENT_LEFT, w := -1.0) -> void:
	draw_string(Look.font(f), at, s, align, w, px, c)

# ---------- multimeter ----------

func _digit(ch: String, at: Vector2, h: float, c: Color) -> void:
	var w := h * 0.52
	var t := h * 0.115
	var g := t * 0.18
	var on: String = SEG.get(ch, "")
	var slant := Transform2D(Vector2(1, 0), Vector2(-0.1, 1), at + Vector2(h * 0.1, 0))
	draw_set_transform_matrix(slant)
	var across := func(y: float) -> PackedVector2Array:
		return PackedVector2Array([Vector2(g + t * 0.5, y), Vector2(t + g, y - t * 0.5), Vector2(w - t - g, y - t * 0.5), Vector2(w - g - t * 0.5, y), Vector2(w - t - g, y + t * 0.5), Vector2(t + g, y + t * 0.5)])
	var down := func(x: float, y0: float, y1: float) -> PackedVector2Array:
		return PackedVector2Array([Vector2(x, y0 + g), Vector2(x + t * 0.5, y0 + t * 0.5 + g), Vector2(x + t * 0.5, y1 - t * 0.5 - g), Vector2(x, y1 - g), Vector2(x - t * 0.5, y1 - t * 0.5 - g), Vector2(x - t * 0.5, y0 + t * 0.5 + g)])
	var x0 := t * 0.5
	var x1 := w - t * 0.5
	var shapes := {"a": across.call(t * 0.5), "g": across.call(h * 0.5), "d": across.call(h - t * 0.5), "f": down.call(x0, t * 0.5, h * 0.5), "b": down.call(x1, t * 0.5, h * 0.5),
		"e": down.call(x0, h * 0.5, h - t * 0.5), "c": down.call(x1, h * 0.5, h - t * 0.5)}
	for k: String in shapes:
		draw_colored_polygon(shapes[k], c if on.contains(k) else Color(LCD_INK, 0.045))
	draw_set_transform_matrix(Transform2D.IDENTITY)

## data: {value "12.62", unit "V", note, bar 0..1}
func _lcd() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), LCD)
	for i in 8: # the shade the frame throws on the glass
		draw_rect(Rect2(0, 0, size.x, 10 - i), Color(0, 0, 0, 0.018))
	var v: String = data.get("value", "")
	var h := size.y * 0.52
	var digits := v.replace(".", "")
	var x := size.x * 0.80 - digits.length() * h * 0.66
	for i in v.length():
		if v[i] == ".":
			draw_circle(Vector2(x - h * 0.075, size.y * 0.23 + h * 0.96), h * 0.062, LCD_INK)
			continue
		_digit(v[i], Vector2(x, size.y * 0.23), h, LCD_INK)
		x += h * 0.66
	_text("strong", Vector2(size.x * 0.83, size.y * 0.72), data.get("unit", "V"), int(size.y * 0.30), LCD_INK)
	_text("strong", Vector2(size.x * 0.83, size.y * 0.36), data.get("mode", "DC"), int(size.y * 0.16), LCD_INK)
	_text("strong", Vector2(size.x * 0.05, size.y * 0.185), data.get("note", ""), int(size.y * 0.14), LCD_INK)     # above the digits, four of them take the whole width
	var n := 40
	for i in n:
		var bx := size.x * (0.06 + 0.88 * i / (n - 1))
		var tall := size.y * (0.10 if i % 10 == 0 else 0.065)
		draw_rect(Rect2(bx - 2, size.y * 0.95 - tall, 4, tall), LCD_INK if float(i) / (n - 1) <= float(data.get("bar", 0.0)) and data.get("bar", 0.0) > 0.0 else Color(LCD_INK, 0.10))

func _knob_scale() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color("1d2023"))
	var c := size * 0.5
	var names := ["OFF", "V~", "V", "mV", "Ω", "A"]
	for i in names.size():
		var a := deg_to_rad(-150.0 + 60.0 * i - 90.0 + 30.0)
		var p := c + Vector2(cos(a), sin(a)) * size.x * 0.40
		draw_line(c + Vector2(cos(a), sin(a)) * size.x * 0.27, c + Vector2(cos(a), sin(a)) * size.x * 0.31, Color.WHITE, 4.0)
		_text("strong", p + Vector2(-40, 12), names[i], 34, Color("f3efe2") if i != 2 else Color("ffb45c"), HORIZONTAL_ALIGNMENT_CENTER, 80)

# ---------- dials ----------

const SWEEP := 270.0 ## degrees the needle of a round dial can go
static func needle_angle(share: float) -> float: ## radians round +Z, 0 is straight up
	return deg_to_rad(SWEEP * 0.5 - SWEEP * clampf(share, 0.0, 1.04))

func _dial(lo: float, hi: float, step: float, fine: float, unit: String, title: String, good: Array) -> void:
	var c := size * 0.5
	var r := size.x * 0.5
	draw_circle(c, r, Color("101214"))
	draw_circle(c, r * 0.975, Color("f0ead9"))
	var at := func(v: float) -> float: return -PI * 0.5 - needle_angle((v - lo) / (hi - lo))
	if good:
		draw_arc(c, r * 0.74, at.call(good[0]), at.call(good[1]), 40, Color("5f9c6e"), r * 0.075, true)
	draw_arc(c, r * 0.79, at.call(lo), at.call(hi), 90, Color("16181b"), r * 0.012, true)
	var v := lo
	while v <= hi + 0.01:
		var big := fmod(v - lo, step) < 0.01
		var a: float = at.call(v)
		var d := Vector2(cos(a), sin(a))
		draw_line(c + d * r * (0.78 if not big else 0.74), c + d * r * 0.88, Color("16181b"), r * (0.022 if big else 0.009), true)
		if big:
			_text("heading", c + d * r * 0.58 + Vector2(-60, r * 0.055), str(int(v)), int(r * 0.17), Color("16181b"), HORIZONTAL_ALIGNMENT_CENTER, 120)
		v += fine
	_text("heading", c + Vector2(-r, r * 0.36), unit, int(r * 0.17), Color("8c2a22"), HORIZONTAL_ALIGNMENT_CENTER, r * 2)
	_text("menu", c + Vector2(-r, r * 0.80), title, int(r * 0.12), Color("16181b"), HORIZONTAL_ALIGNMENT_CENTER, r * 2)

const VU_SWEEP := 84.0
static func vu_angle(share: float) -> float:
	return deg_to_rad(VU_SWEEP * 0.5 - VU_SWEEP * clampf(share, 0.0, 1.05))

## Pivot at the bottom center, 12% above the edge.
func _vu() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color("efe3bf"))
	var c := Vector2(size.x * 0.5, size.y * 0.94)
	var r := size.y * 0.76
	var at := func(s: float) -> float: return -PI * 0.5 - vu_angle(s)
	draw_arc(c, r, at.call(0.0), at.call(0.72), 40, Color("1c1e20"), size.y * 0.018, true)
	draw_arc(c, r, at.call(0.72), at.call(1.0), 30, Color("b3271e"), size.y * 0.05, true)
	for i in 11:
		var a: float = at.call(i / 10.0)
		var d := Vector2(cos(a), sin(a))
		draw_line(c + d * r, c + d * r * (1.10 if i % 5 == 0 else 1.06), Color("b3271e") if i > 7 else Color("1c1e20"), size.y * 0.016, true)
	_text("heading", Vector2(0, size.y * 0.64), "NOISE", int(size.y * 0.13), Color("1c1e20"), HORIZONTAL_ALIGNMENT_CENTER, size.x)

# ---------- the card ----------

## data: {n, layout, now, dry: [number or -1], wet: [...], car}
func _card() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), PAPER)
	var u := size.y / 100.0
	draw_rect(Rect2(0, 0, size.x, 15 * u), Color("a9432b"))
	_text("heading", Vector2(4 * u, 11.2 * u), "COMPRESSION", int(10.5 * u), Color("f6efdf"))
	_text("menu", Vector2(0, 11 * u), data.get("car", ""), int(8.5 * u), Color("f6efdf"), HORIZONTAL_ALIGNMENT_RIGHT, size.x - 4 * u)
	var n: int = data.get("n", 4)
	var rows := 2 if n > 6 else 1
	var per := n / rows
	var left := 20 * u
	var w := (size.x - left - 3 * u) / per
	var tall := (size.y - 19 * u) / rows
	for i in n:
		var row := i / per
		var x := left + (i % per) * w
		var y := 18 * u + row * tall
		if i == int(data.get("now", -1)):
			draw_rect(Rect2(x + u, y, w - 2 * u, tall - 3 * u), Color("e87832", 0.16))
		draw_rect(Rect2(x + u, y, w - 2 * u, tall - 3 * u), Color("8a8371"), false, 0.7 * u)
		_text("heading", Vector2(x, y + 11 * u), str(i + 1), int(11 * u), Color("6b6555"), HORIZONTAL_ALIGNMENT_CENTER, w)
		var big := tall * (0.36 if rows == 1 else 0.30)
		_pen(data.get("dry", []), i, Rect2(x, y + tall * (0.24 if rows == 1 else 0.30), w, big), minf(big, w * 0.46), INK)
		draw_line(Vector2(x + 3 * u, y + tall * 0.62), Vector2(x + w - 3 * u, y + tall * 0.62), Color("8a8371", 0.6), 0.4 * u)
		_pen(data.get("wet", []), i, Rect2(x, y + tall * 0.62, w, big * 0.92), minf(big * 0.9, w * 0.42), Color("7a3b1d"))
	for row in rows:
		_text("menu", Vector2(2.5 * u, 18 * u + row * tall + tall * 0.48), "DRY", int(8.5 * u), Color("6b6555"))
		_text("menu", Vector2(2.5 * u, 18 * u + row * tall + tall * 0.80), "WET", int(8.5 * u), Color("6b6555"))

## A figure in ballpoint: a little crooked, never the same twice.
func _pen(list: Array, i: int, box: Rect2, px: float, c: Color) -> void:
	if i >= list.size() or list[i] < 0:
		return
	var s := str(int(round(list[i])))
	var f := Look.font("menu")
	var w := f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, int(px)).x
	var tilt := (fmod(sin(i * 12.99 + list[i]) * 43758.5, 1.0)) * 0.05 - 0.04
	draw_set_transform_matrix(Transform2D(Vector2(cos(tilt), sin(tilt)), Vector2(-0.16 - sin(tilt), cos(tilt)), box.position + Vector2((box.size.x - w) * 0.5 + px * 0.10, box.size.y * 0.5 + px * 0.36)))
	draw_string(f, Vector2.ZERO, s, HORIZONTAL_ALIGNMENT_LEFT, -1, int(px), c)
	draw_string(f, Vector2(px * 0.012, 0), s, HORIZONTAL_ALIGNMENT_LEFT, -1, int(px), c)
	draw_set_transform_matrix(Transform2D.IDENTITY)

# ---------- the analyser ----------

## data: {page: "live"/"memory", rpm, traces: {mixture, temp, vacuum: PackedFloat32Array}, spark: [], rows: [[name, value, good]], ask}
func _tube() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), TUBE)
	var u := size.y / 100.0
	if data.get("page", "live") == "memory":
		_memory(u)
	else:
		_live(u)
	for i in range(0, int(size.y), 4): # lines of the tube
		draw_rect(Rect2(0, i, size.x, 1.4), Color(0, 0, 0, 0.22))

const TRACES := [["mixture", "AIR : FUEL", 9.0, 19.0, "%.1f"], ["vacuum", "VACUUM inHg", 0.0, 26.0, "%.1f"], ["temp", "COOLANT °C", 40.0, 130.0, "%.0f"]]

func _live(u: float) -> void:
	_text("figure_strong", Vector2(4 * u, 9 * u), "ENGINE %4d RPM" % int(data.get("rpm", 0)), int(7 * u), GREEN)
	_text("figure", Vector2(0, 9 * u), data.get("ask", ""), int(5.4 * u), AMBER, HORIZONTAL_ALIGNMENT_RIGHT, size.x - 4 * u)
	var x0 := 4 * u
	var w := size.x * 0.70 - x0
	for i in TRACES.size():
		var t: Array = TRACES[i]
		var y := (13 + i * 21.5) * u
		var h := 19.5 * u
		var good: Array = Readings.GOOD[t[0]]
		var to := func(v: float) -> float: return y + h - clampf((v - t[2]) / (t[3] - t[2]), 0.0, 1.0) * h
		draw_rect(Rect2(x0, to.call(good[1]), w, to.call(good[0]) - to.call(good[1])), Color(GREEN, 0.13))
		draw_rect(Rect2(x0, y, w, h), Color(GREEN, 0.35), false, 1.5)
		var list: PackedFloat32Array = data.get("traces", {}).get(t[0], PackedFloat32Array())
		if list.size() > 1:
			var p := PackedVector2Array()
			for k in list.size():
				p.append(Vector2(x0 + w * k / (list.size() - 1), to.call(list[k])))
			draw_polyline(p, Color(GREEN, 0.25), 7.0, true)
			draw_polyline(p, GREEN, 2.6, true)
			var v := list[-1]
			var bad: bool = v < good[0] or v > good[1]
			_text("figure_strong", Vector2(x0 + w + 3 * u, y + 11 * u), t[4] % v, int(11 * u), AMBER if bad else GREEN)
			_text("figure", Vector2(x0 + w + 3 * u, y + 17.5 * u), "OK %d-%d" % [roundi(good[0]), roundi(good[1])], int(4.6 * u), Color(GREEN, 0.7))
		draw_rect(Rect2(x0 + 0.8 * u, y + 0.8 * u, (t[1] as String).length() * 2.9 * u + 1.6 * u, 6.2 * u), TUBE) # the trace does not run through the words
		_text("figure", Vector2(x0 + 1.5 * u, y + 5.5 * u), t[1], int(4.6 * u), Color(GREEN, 0.75))
	var kv: Array = data.get("spark", [])
	var y1 := 97 * u
	_text("figure", Vector2(x0, 81.5 * u), "SPARK kV", int(4.6 * u), Color(GREEN, 0.75))
	for i in kv.size():
		var step := (size.x - 30 * u) / kv.size()
		var x := 27 * u + i * step
		var h: float = clampf(kv[i] / 25.0, 0.0, 1.0) * 17.0 * u
		var bad: bool = kv[i] < Readings.GOOD.spark[0] or kv[i] > Readings.GOOD.spark[1]
		draw_rect(Rect2(x, y1 - h, step * 0.34, h), AMBER if bad else Color(GREEN, 0.8))
		_text("figure_strong", Vector2(x + step * 0.40, y1 - 7 * u), str(roundi(kv[i])), int(6.4 * u), AMBER if bad else GREEN)
		_text("figure", Vector2(x + step * 0.40, y1 - 1 * u), "#%d" % (i + 1), int(4.6 * u), Color(GREEN, 0.7))

func _memory(u: float) -> void:
	_text("figure_strong", Vector2(4 * u, 10 * u), "HISTORY", int(8 * u), GREEN)
	_text("figure", Vector2(0, 9.5 * u), data.get("ask", ""), int(5.4 * u), AMBER, HORIZONTAL_ALIGNMENT_RIGHT, size.x - 4 * u)
	var rows: Array = data.get("rows", [])
	for i in rows.size():
		var y := (17 + i * 13.4) * u
		if y > size.y:
			break
		draw_line(Vector2(4 * u, y + 10.6 * u), Vector2(size.x - 4 * u, y + 10.6 * u), Color(GREEN, 0.25), 1.5)
		_text("figure", Vector2(4 * u, y + 7.6 * u), rows[i][0], int(5.4 * u), Color(GREEN, 0.85))
		_text("figure_strong", Vector2(0, y + 8 * u), rows[i][1], int(7.4 * u), GREEN if rows[i][2] else AMBER, HORIZONTAL_ALIGNMENT_RIGHT, size.x - 4 * u)
