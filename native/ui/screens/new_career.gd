extends Screen
## A new garage: its name and how you want to play.
## data: name, names (suggestions), money (what you start with), options [{id, name, about, values [[words, value]], value}]
## actions: start {name, options {id: value}}, back

const NAMES := ["Second Chance Motors", "The Rusty Nut", "Old Harbor Autos", "Corner Garage", "Honest Miles", "Third Gear", "Runs and Drives", "Low Tide Motors", "One Careful Owner", "Good Enough Garage"]
const START := "You have %s, one bay and a fridge magnet."

var _sign: ShopSign
var _name: LineEdit
var _go: Button
var _chosen := {}
var _about: Label
var _next := 0

func build() -> void:
	var c := page(0.56 if not tight() else 0.6)
	var low := size.y < 900
	c.add_child(heading("New career", START % Look.money(data.get("money", 1500))))
	_name = LineEdit.new()
	_name.text = data.get("name", "")
	_name.max_length = 24
	_name.placeholder_text = "Kowalski's Garage"
	_name.set_meta("key", "name")
	_name.set_meta("first", true)
	_name.size_flags_horizontal = SIZE_EXPAND_FILL
	_name.select_all_on_focus = true
	_name.text_changed.connect(_typed)
	_name.text_submitted.connect(func(_t: String) -> void: _start())
	var other := Kit.button("Another name", _suggest, "Plain", "", "suggest")
	Kit.add(c, [Look.S1 if low else Look.S3, Kit.text("The name over the door", "Body", Look.SILVER), Kit.row([_name, other]), Look.S1 if low else Look.S3])
	_about = Kit.text("", "Body", Look.SILVER, true)
	_about.custom_minimum_size.y = 66
	var rows := Kit.col([], 2)
	for o: Dictionary in data.get("options", []):
		_chosen[o.id] = _chosen.get(o.id, o.value)
		var r := OptionRow.choice(o.name, o.values, _chosen[o.id], func(v: Variant) -> void: _chosen[o.id] = v, o.get("about", ""))
		r.lit.connect(func(x: OptionRow) -> void: _about.text = x.about)
		rows.add_child(r)
	_go = Kit.button("Open the garage", _start, "Go", "", "start")
	Kit.add(c, [Kit.scroll(rows), _about, Kit.row([_go, Kit.button("Back", back, "Plain", "", "back")])])
	_sign = ShopSign.new()
	_sign.words = _name.text
	var from := 0.56 if not tight() else 0.6
	_sign.anchor_left = from
	_sign.anchor_right = 1.0
	_sign.offset_left = 56
	_sign.offset_right = -56
	_sign.anchor_top = 0.2
	_sign.anchor_bottom = 0.2
	_sign.offset_bottom = (_width() * (1.0 - from) - 112) * 0.3
	add_child(_sign)
	if Look.on_pad() and _name.text == "": # nobody types a name with a controller
		_suggest()
	Kit.off(_go, _name.text.strip_edges() == "")

func _typed(t: String) -> void:
	data.name = t
	_sign.words = t.strip_edges()
	Kit.off(_go, t.strip_edges() == "")

func _suggest() -> void:
	var l: Array = data.get("names", NAMES)
	if l:
		_name.text = l[_next % l.size()]
		_next += 1
		_typed(_name.text)

func _start() -> void:
	if _name.text.strip_edges():
		do("start", {"name": _name.text.strip_edges(), "options": _chosen.duplicate()})
	else:
		Look.sound("ui_refuse")
