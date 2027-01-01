class_name Look
## Every color, size and font of the interface, and the one theme made from them. Nothing else in ui/ names a color or a font.
## Reasons and rules are in docs/UI_DESIGN_SYSTEM.md.

# ---------- color ----------
const CARBON := Color("101214")
const GRAPHITE := Color("1b1e22")
const GUNMETAL := Color("292e34")
const STEEL := Color("3d444c")      ## hairlines and empty scales on dark
const SILVER := Color("a2abb5")
const IVORY := Color("f1efe9")
const ORANGE := Color("e87832")     ## the thing you can do now, and nothing else
const ORANGE_LIT := Color("f59353")
const GREEN := Color("73ae89")
const RED := Color("d35f5f")
const RED_TEXT := Color("e68484")   ## the same red, light enough to read as text on graphite and gunmetal
const BLUE := Color("6db3e8")       ## what the tutorial wants next
const AMBER := Color("e3b341")      ## something else first
# On paper the same meanings need darker inks.
const PAPER := Color("eae6dc")
const PAPER_SHADE := Color("d9d4c7")
const INK := Color("16181b")
const INK_SOFT := Color("565b60")
const INK_ORANGE := Color("98410d")
const INK_GREEN := Color("2c6645")
const INK_RED := Color("a43034")
const INK_LINE := Color("b9b3a4")

# ---------- space: everything sits on 8 ----------
const S1 := 8
const S2 := 16
const S3 := 24
const S4 := 32
const S5 := 48
const S6 := 64
const S7 := 96

# ---------- type, in pixels at 1080p. Nothing is smaller than 19. ----------
const T_SMALL := 19
const T_BODY := 22
const T_LEAD := 26
const T_SUB := 30
const T_HEAD := 42
const T_TITLE := 60
const T_HUGE := 96

const FAST := 0.12
const NORMAL := 0.18
const SLOW := 0.22

const FONTS := "res://assets/ui/fonts/"
const ICONS := "res://assets/ui/icons/"

static var _theme: Theme
static var _fonts := {}

## heading, menu, text, strong, figure, figure_strong, sign
static func font(id: String) -> Font:
	if _fonts.has(id):
		return _fonts[id]
	var f: Font
	match id:
		"heading":
			f = load(FONTS + "BarlowCondensed-SemiBold.ttf")
		"menu":
			f = load(FONTS + "BarlowCondensed-Medium.ttf")
		"figure":
			f = load(FONTS + "IBMPlexMono-Medium.ttf")
		"figure_strong":
			f = load(FONTS + "IBMPlexMono-SemiBold.ttf")
		"sign":
			f = load(FONTS + "hex_sign.ttf")
		_:
			var v := FontVariation.new()
			v.base_font = load(FONTS + "Inter.ttf")
			v.variation_opentype = {"wght": 600 if id == "strong" else 440, "opsz": 20}
			v.opentype_features = {"tnum": 1, "calt": 1}
			f = v
	_fonts[id] = f
	return f

## The rules and the repair code have older names for some tools.
const SAME := {"airTools": "impact_wrench", "sander": "grinder", "booth": "paint", "scanner": "analyser", "compression": "compression_tester", "sockets_basic": "socket", "sockets_full": "socket", "bits": "torx",
	"clamp": "head_slotted", "electric": "electrics", "chassis": "suspension", "cabin": "interior", "gears": "drivetrain", "ride": "suspension", "frame": "structure", "looks": "body", "miles": "history", "dent": "dent_puller"}

## Kept once loaded: a texture that is only drawn, and not held by a node, is gone before the frame is.
static var _icons := {}

static func icon(id: String) -> Texture2D:
	id = SAME.get(id, id)
	if not _icons.has(id):
		var p := ICONS + id + ".svg"
		_icons[id] = load(p) if ResourceLoader.exists(p) else load(ICONS + "info.svg")
	return _icons[id]

# ---------- what the rest of the game says ----------
static func settings() -> Node:
	var t := Engine.get_main_loop() as SceneTree
	return t.root.get_node_or_null("Settings") if t else null

static func setting(section: String, key: String, fallback: Variant = null) -> Variant:
	var s := settings()
	return s.get_value(section, key, fallback) if s else fallback

## True when nothing should move.
static func still() -> bool:
	return bool(setting("gameplay", "reduced_motion", false))

static func on_pad() -> bool:
	var s := settings()
	return bool(s.pad) if s else false

## ui_move, ui_select, ui_back, ui_confirm, ui_refuse, ui_notify
static func sound(id: String) -> void:
	var t := Engine.get_main_loop() as SceneTree
	var s := t.root.get_node_or_null("Sfx") if t else null
	if s and s.has_method("play"):
		s.play(id)

# ---------- words ----------
static func money(v: float, sign := false) -> String:
	var n := absi(roundi(v))
	var d := str(n)
	var out := ""
	for i in d.length():
		if i > 0 and (d.length() - i) % 3 == 0:
			out += ","
		out += d[i]
	return ("-$" if v < -0.5 else "+$" if sign else "$") + out

static func hours(v: float) -> String:
	var r := snappedf(v, 0.1)
	var s := str(int(r)) if is_equal_approx(r, roundf(r)) else "%.1f" % r
	return s + (" hour" if is_equal_approx(r, 1.0) else " hours")

static func count(n: int, one: String, many := "") -> String:
	return "%d %s" % [n, one if n == 1 else (many if many else one + "s")]

static func number(v: float) -> String:
	return money(absf(v)).substr(1)

## Color of a state: proven, suspected, fine, cleared, seized, missing, good, bad, warn
static func tone(state: String, paper := false) -> Color:
	match state:
		"proven", "bad", "stripped", "missing", "over", "broken":
			return INK_RED if paper else RED_TEXT
		"fine", "cleared", "good", "tight", "done", "new":
			return INK_GREEN if paper else GREEN
		"now", "go":
			return INK_ORANGE if paper else ORANGE
		"warn":
			return INK_ORANGE if paper else AMBER
		"off", "dim", "unknown":
			return INK_SOFT if paper else SILVER
	return INK if paper else IVORY

static func state_icon(state: String) -> String:
	match state:
		"proven", "bad", "broken":
			return "proven"
		"fine", "good", "done":
			return "fine"
		"suspected", "doubt":
			return "suspected"
		"warn":
			return "warning"
		"unknown", "off":
			return "minus"
		"new":
			return "cleared"
	return state

# ---------- the theme ----------
static func theme() -> Theme:
	if _theme:
		return _theme
	var t := Theme.new()
	_theme = t
	t.default_font = font("text")
	t.default_font_size = T_BODY
	_labels(t)
	_buttons(t)
	_fields(t)
	return t

static func _labels(t: Theme) -> void:
	t.set_color("font_color", "Label", IVORY)
	t.set_constant("line_spacing", "Label", 5)
	var kinds := {
		"Body": ["text", T_BODY, IVORY, 6], "Strong": ["strong", T_BODY, IVORY, 6], "Small": ["text", T_SMALL, SILVER, 5], "SmallStrong": ["strong", T_SMALL, IVORY, 5],
		"Lead": ["text", T_LEAD, IVORY, 6], "Sub": ["heading", T_SUB, IVORY, 0], "Head": ["heading", T_HEAD, IVORY, -2], "Title": ["heading", T_TITLE, IVORY, -6], "Huge": ["heading", T_HUGE, IVORY, -10],
		"Figure": ["figure", T_BODY, IVORY, 6], "FigureSmall": ["figure", T_SMALL, SILVER, 5], "FigureLead": ["figure", T_SUB, IVORY, 0], "FigureHead": ["figure", T_HEAD, IVORY, 0], "FigureTitle": ["figure", T_TITLE, IVORY, 0], "FigureHuge": ["figure", 84, IVORY, 0],
		"Sign": ["sign", 72, IVORY, 0],
	}
	for k: String in kinds:
		t.set_type_variation(k, "Label")
		t.set_font("font", k, font(kinds[k][0]))
		t.set_font_size("font_size", k, kinds[k][1])
		t.set_color("font_color", k, kinds[k][2])
		t.set_constant("line_spacing", k, kinds[k][3])

static func flat(c: Color, h := 16.0, v := 10.0, left_bar := Color(0, 0, 0, 0)) -> CutBox:
	var b := CutBox.new()
	b.color = c
	b.bar = left_bar
	b.content_margin_left = h
	b.content_margin_right = h
	b.content_margin_top = v
	b.content_margin_bottom = v
	return b

static func cut(c: Color, h := 24.0, v := 13.0, size := 9.0) -> CutBox:
	var b := flat(c, h, v)
	b.cut = size
	return b

static func framed(b: CutBox, line: Color, w := 2.0, gap := 0.0) -> CutBox:
	b.line = line
	b.line_width = w
	b.line_gap = gap
	return b

static func _kind(t: Theme, k: String, fnt: String, px: int, colors: Array, boxes: Array) -> void:
	t.set_type_variation(k, "Button")
	t.set_font("font", k, font(fnt))
	t.set_font_size("font_size", k, px)
	t.set_constant("h_separation", k, 12)
	t.set_constant("icon_max_width", k, 28)
	for i in 5:
		var s: String = ["normal", "hover", "pressed", "disabled", "focus"][i]
		t.set_stylebox(s, k, boxes[i])
		if i < 4:
			var n: String = ["font_color", "font_hover_color", "font_pressed_color", "font_disabled_color"][i]
			t.set_color(n, k, colors[i])
			t.set_color(n.replace("font_", "icon_").replace("icon_color", "icon_normal_color"), k, colors[i])
	t.set_stylebox("hover_pressed", k, boxes[2])
	t.set_color("font_hover_pressed_color", k, colors[2])
	t.set_color("icon_hover_pressed_color", k, colors[2])
	t.set_color("font_focus_color", k, colors[1])
	t.set_color("icon_focus_color", k, colors[1])

static func _buttons(t: Theme) -> void:
	var none := flat(Color(0, 0, 0, 0))
	var dim := Color(SILVER, 0.62)
	# The one action this screen is about: orange, corners cut like a bolt head.
	_kind(t, "Go", "heading", 28, [CARBON, CARBON, CARBON, dim],
		[cut(ORANGE), cut(ORANGE_LIT), cut(ORANGE.darkened(0.14)), cut(GRAPHITE), framed(cut(Color(0, 0, 0, 0)), IVORY, 2, 4)])
	# Anything else you may do.
	_kind(t, "Plain", "heading", 28, [IVORY, Color.WHITE, IVORY, dim],
		[cut(GUNMETAL), cut(STEEL), cut(GRAPHITE), cut(GRAPHITE), framed(cut(Color(0, 0, 0, 0)), IVORY, 2, 4)])
	_kind(t, "Danger", "heading", 28, [RED_TEXT, Color("ffb3ae"), RED_TEXT, dim],
		[cut(GUNMETAL), cut(STEEL), cut(GRAPHITE), cut(GRAPHITE), framed(cut(Color(0, 0, 0, 0)), IVORY, 2, 4)])
	# Words on their own.
	_kind(t, "Quiet", "heading", 28, [SILVER, IVORY, IVORY, dim],
		[flat(Color(0, 0, 0, 0), 8, 6), flat(Color(0, 0, 0, 0), 8, 6), flat(Color(0, 0, 0, 0), 8, 6), flat(Color(0, 0, 0, 0), 8, 6), framed(flat(Color(0, 0, 0, 0), 8, 6), IVORY, 2)])
	_kind(t, "Menu", "heading", 46, [SILVER, IVORY, IVORY, Color(SILVER, 0.45)], [none, none, none, none, none])
	# A line in a list. Chosen lines stay lit; the needle at the left is where you are.
	var here := flat(GUNMETAL, 20, 14, ORANGE)
	_kind(t, "Row", "text", T_BODY, [IVORY, IVORY, IVORY, dim],
		[flat(Color(0, 0, 0, 0), 20, 14), here, flat(GUNMETAL, 20, 14), flat(Color(0, 0, 0, 0), 20, 14), here])
	_kind(t, "PaperRow", "text", T_BODY, [INK, INK, INK, INK_SOFT],
		[flat(Color(0, 0, 0, 0), 16, 12), flat(PAPER_SHADE, 16, 12, INK_ORANGE), flat(PAPER_SHADE, 16, 12), flat(Color(0, 0, 0, 0), 16, 12), flat(PAPER_SHADE, 16, 12, INK_ORANGE)])
	_kind(t, "PaperPlain", "heading", 28, [INK, INK, INK, INK_SOFT],
		[cut(PAPER_SHADE), cut(INK_LINE), cut(PAPER_SHADE), cut(PAPER_SHADE), framed(cut(Color(0, 0, 0, 0)), INK, 2, 4)])
	_kind(t, "PaperGo", "heading", 28, [CARBON, CARBON, CARBON, INK_SOFT],
		[cut(ORANGE), cut(ORANGE_LIT), cut(ORANGE.darkened(0.14)), cut(PAPER_SHADE), framed(cut(Color(0, 0, 0, 0)), INK, 2, 4)])
	_kind(t, "Tab", "heading", 32, [SILVER, IVORY, IVORY, dim],
		[flat(Color(0, 0, 0, 0), 0, 8), flat(Color(0, 0, 0, 0), 0, 8), flat(Color(0, 0, 0, 0), 0, 8), flat(Color(0, 0, 0, 0), 0, 8), none])
	for s in ["normal", "hover", "pressed", "disabled", "focus"]:
		t.set_stylebox(s, "Button", t.get_stylebox(s, "Plain"))

static func _fields(t: Theme) -> void:
	var under := flat(GRAPHITE, 16, 12)
	under.under = SILVER
	var lit := flat(GUNMETAL, 16, 12)
	lit.under = ORANGE
	t.set_stylebox("normal", "LineEdit", under)
	t.set_stylebox("focus", "LineEdit", lit)
	t.set_font("font", "LineEdit", font("heading"))
	t.set_font_size("font_size", "LineEdit", 38)
	t.set_color("font_color", "LineEdit", IVORY)
	t.set_color("caret_color", "LineEdit", ORANGE)
	t.set_color("selection_color", "LineEdit", Color(ORANGE, 0.45))
	t.set_color("font_placeholder_color", "LineEdit", Color(SILVER, 0.7))
	t.set_constant("caret_width", "LineEdit", 3)
	for bar in ["VScrollBar", "HScrollBar"]:
		var track := flat(Color(STEEL, 0.35), 3, 3)
		t.set_stylebox("scroll", bar, track)
		t.set_stylebox("scroll_focus", bar, track)
		for g: String in ["grabber", "grabber_highlight", "grabber_pressed"]:
			var b := flat(SILVER if g == "grabber" else IVORY, 3, 3)
			t.set_stylebox(g, bar, b)
	t.set_stylebox("panel", "ScrollContainer", StyleBoxEmpty.new())
	t.set_stylebox("focus", "ScrollContainer", StyleBoxEmpty.new())
	t.set_stylebox("panel", "PanelContainer", flat(CARBON, 0, 0))
