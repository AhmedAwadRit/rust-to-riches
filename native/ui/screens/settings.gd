extends Screen
## Settings. The one screen that talks to an autoload itself: it reads and writes `Settings`.
## data: tab (display, graphics, sound, controls, gameplay)
## actions: back

const TABS := [["display", "Display"], ["graphics", "Graphics"], ["sound", "Sound"], ["controls", "Controls"], ["gameplay", "Gameplay"]]
const SECTION := {"display": "display", "graphics": "graphics", "sound": "audio", "controls": "controls", "gameplay": "gameplay"}
const ASPECT := 16.0 / 9.0

var tab := "display"
var _rows: VBoxContainer
var _about: Label
var _s: Node
var _listen := {}         ## {action, pad} while waiting for a key
var _ask: Screen

func open(d := {}) -> void:
	_s = Look.settings()
	tab = d.get("tab", "display")
	super(d)

func build() -> void:
	var c := page(0.86 if tight() else 0.64)
	var tabs := Tabs.make(TABS, tab)
	tabs.picked.connect(func(id: String) -> void:
		tab = id
		_fill()
		_first.call_deferred())
	_rows = Kit.col([], 2)
	_about = Kit.text("", "Body", Look.SILVER, true)
	_about.custom_minimum_size.y = 66
	_about.vertical_alignment = VERTICAL_ALIGNMENT_TOP
	var low := size.y < 900
	Kit.add(c, [Kit.text("Settings", "Head" if low else "Title"), tabs, 0 if low else Look.S1, Kit.scroll(_rows), Kit.rule(), _about])
	var reset := Kit.button("Reset this page", _reset, "Quiet", "", "reset")
	Kit.add(c, [Kit.row([Kit.button("Back", back, "Plain", "", "back"), reset, Kit.grow(), Kit.hints([["ui_accept", "Change"]])], Look.S3)])
	_fill()

func back() -> void:
	if _listen:
		_listen = {}
		_fill()
		return
	_s.save()
	do("back")

func _val(section: String, key: String) -> Variant:
	return _s.values[section][key]

func _put(section: String, key: String) -> Callable:
	return func(v: Variant) -> void: _s.set_value(section, key, v)

func _row(r: OptionRow) -> void:
	r.lit.connect(func(x: OptionRow) -> void: _about.text = x.about)
	_rows.add_child(r)

func _group(title: String) -> void:
	_rows.add_child(Kit.pad(Kit.text(title, "Sub"), 20, 22 if _rows.get_child_count() else 4, 0, 6))

func _pick(section: String, key: String, title: String, list: Array, about := "", then := Callable()) -> void:
	_row(OptionRow.choice(title, list, _val(section, key), then if then.is_valid() else _put(section, key), about))

func _onoff(section: String, key: String, title: String, about := "") -> void:
	_row(OptionRow.toggle(title, _val(section, key), _put(section, key), about))

func _slide(section: String, key: String, title: String, lo: float, hi: float, step: float, about := "", say := Callable()) -> void:
	_row(OptionRow.slider(title, lo, hi, step, _val(section, key), _put(section, key), about, say))

func _fill() -> void:
	for k in _rows.get_children():
		_rows.remove_child(k)
		k.queue_free()
	_about.text = ""
	call("_" + tab)

# ---------- display ----------

static func wide_angle(v: float) -> float:
	return rad_to_deg(2.0 * atan(tan(deg_to_rad(v) * 0.5) * ASPECT))

static func tall_angle(h: float) -> float:
	return rad_to_deg(2.0 * atan(tan(deg_to_rad(h) * 0.5) / ASPECT))

func _display() -> void:
	_pick("display", "mode", "Window", [["Full screen", "fullscreen"], ["Full screen, borderless", "borderless"], ["In a window", "windowed"]],
		"Borderless lets you switch to other programs quickly. Full screen can feel a little more direct.", _risky.bind("mode"))
	var room := DisplayServer.screen_get_size(clampi(_val("display", "screen"), 0, maxi(0, DisplayServer.get_screen_count() - 1)))
	if room.x < 640:
		room = Vector2i(1920, 1080)
	var sizes: Array = []
	for z: Vector2i in [Vector2i(1280, 720), Vector2i(1366, 768), Vector2i(1600, 900), Vector2i(1920, 1080), Vector2i(1920, 1200), Vector2i(2560, 1080), Vector2i(2560, 1440), Vector2i(3440, 1440), Vector2i(3840, 2160)]:
		if z.x <= room.x and z.y <= room.y:
			sizes.append(["%d x %d" % [z.x, z.y], z.x * 100000 + z.y])
	var now := Vector2i(_val("display", "width"), _val("display", "height"))
	if now.x == 0:
		now = Vector2i(1600, 900)
	var r := OptionRow.choice("Window size", sizes, now.x * 100000 + now.y, func(v: int) -> void: _risky(v, "size"), "The size of the window. Full screen always uses all of your monitor. To make the picture lighter to draw, use the render scale under Graphics.")
	if _val("display", "mode") != "windowed":
		r.disable()
	_row(r)
	var screens: Array = []
	for i in maxi(1, DisplayServer.get_screen_count()):
		screens.append(["Monitor %d" % (i + 1), i])
	r = OptionRow.choice("Monitor", screens, _val("display", "screen"), _risky.bind("screen"), "Which monitor the game opens on.")
	if screens.size() < 2:
		r.disable()
	_row(r)
	_onoff("display", "vsync", "Vertical sync", "Stops the picture from tearing. Turn it off for the shortest delay between your hand and the screen.")
	_pick("display", "max_fps", "Frame limit", [["No limit", 0], ["30", 30], ["60", 60], ["90", 90], ["120", 120], ["144", 144], ["165", 165], ["240", 240]], "A lower limit keeps the computer cooler and quieter.")
	if LastRun.can_choose():
		_pick("display", "driver", "Graphics driver", LastRun.names().keys().map(func(k: String) -> Array: return [LastRun.names()[k], k]), "OpenGL looks simpler, but it runs on almost every Mac. Try it if the picture is wrong or the game keeps crashing. It counts from the next start, and the first start with it takes a few minutes." if LastRun.mac else "If the game keeps crashing, try the other one. It counts from the next start, and the first start with it takes a minute or two. Vulkan needs less video memory, but crashes with some older AMD drivers.")
	_pick("display", "ui_scale", "Interface size", [["85%", 0.85], ["Normal", 1.0], ["115%", 1.15], ["130%", 1.3], ["140%", 1.4]], "Makes all words and controls larger or smaller.")
	_row(OptionRow.slider("Field of view", 75, 110, 1, wide_angle(_val("display", "fov")), func(h: float) -> void: _s.set_value("display", "fov", tall_angle(h)),
		"How much you see to the left and right, measured across a 16:9 screen. Wider can help against motion sickness.", func(v: float) -> String: return "%d°" % roundi(v)))

## Changes that could leave you with a black screen are taken back unless you say they are fine.
func _risky(v: Variant, what: String) -> void:
	var old: Dictionary = _s.values.display.duplicate()
	if what == "size":
		_s.values.display.width = int(v) / 100000
		_s.set_value("display", "height", int(v) % 100000)
	else:
		_s.set_value("display", what, v)
	_ask = load("res://ui/screens/confirm.tscn").instantiate()
	add_child(_ask)
	_ask.open({"title": "Keep this?", "text": "If the picture is wrong, wait. It goes back by itself.", "yes": "Keep it", "no": "Go back", "seconds": 10.0, "wait_text": "Goes back in %d"})
	var got: Array = await _ask.action
	_ask.close()
	_ask = null
	if got[0] != "yes":
		_s.values.display.merge(old, true)
		_s.set_value("display", "mode", old.mode)
	_s.save()
	_fill()
	_first("Window" if what == "mode" else "Window size" if what == "size" else "Monitor")

# ---------- graphics ----------

func _graphics() -> void:
	var levels := [["Low", "low"], ["Medium", "medium"], ["High", "high"], ["Ultra", "ultra"]]
	if _val("graphics", "preset") == "custom":
		levels.append(["Your own", "custom"])
	_pick("graphics", "preset", "Quality", levels, "Sets everything below at once.", func(v: String) -> void:
		_s.set_value("graphics", "preset", v)
		_again("Quality"))
	var own := func(section: String, key: String) -> Callable:
		return func(v: Variant) -> void:
			var was: String = _val("graphics", "preset")
			_s.set_value(section, key, v)
			if was != "custom" and _val("graphics", "preset") == "custom":
				for r in _rows.get_children():
					if r is OptionRow and r.get_meta("key") == "Quality":
						r._list = levels + [["Your own", "custom"]]
						r._at = levels.size()
						r._show()
	var pick := func(key: String, title: String, names: Array, about: String) -> void:
		var l: Array = []
		for i in names.size():
			l.append([names[i], i])
		_pick("graphics", key, title, l, about, own.call("graphics", key))
	_row(OptionRow.slider("Render scale", 0.5, 1.5, 0.05, _val("graphics", "render_scale"), own.call("graphics", "render_scale"), "The size the world is drawn at before it is fitted to your screen. The first thing to lower on a weak graphics card. Words stay sharp."))
	_onoff("graphics", "keep_pace", "Keep it smooth", "When the graphics card gets warm and slow, the world is drawn a little smaller until it runs at 60 pictures a second again.")
	_row(OptionRow.slider("Sharpness", 0.0, 0.5, 0.05, _val("graphics", "sharpness"), _put("graphics", "sharpness"), "Crisper edges when the render scale is below 100%.", func(v: float) -> String: return "%d%%" % roundi(v * 200)))
	_pick("graphics", "aa", "Smooth edges", [["Off", "none"], ["Fast", "fxaa"], ["Clean", "smaa"], ["Fine, 2 samples", "msaa2"], ["Fine, 4 samples", "msaa4"], ["Steady", "taa"], ["Rebuilt", "fsr2"]],
		"At 100% render scale, Fine smooths the edges of parts best. Below that, choose Rebuilt: it puts a full picture together from several smaller ones. Steady removes shimmer but softens moving things.", own.call("graphics", "aa"))
	pick.call("shadows", "Shadows", ["Low", "Medium", "High", "Ultra"], "How sharp and soft shadows are.")
	pick.call("gi", "Bounced light", ["Off", "Half", "Full"], "Light that comes back from walls and floors. Makes the garage look real, and costs a lot.")
	pick.call("ssao", "Shading in corners", ["Off", "Normal", "High"], "The soft darkness where things meet.")
	pick.call("ssil", "Colored bounce", ["Off", "On"], "A red car tints the floor beside it.")
	pick.call("ssr", "Reflections", ["Off", "On"], "Mirrors what is on the screen in wet ground and clean paint.")
	pick.call("fog", "Dust and haze", ["Off", "Normal", "High"], "Air you can see in the beams from the windows.")
	pick.call("textures", "Surface detail", ["Low", "Medium", "High"], "Lower it if your graphics card has less than 4 GB of memory.")
	pick.call("detail", "Shape detail", ["Low", "Medium", "High", "Ultra"], "How far away things keep their full shape.")
	_row(OptionRow.toggle("Bright light spreads", _val("graphics", "glow"), own.call("graphics", "glow"), "A soft edge around lamps and sparks."))
	_row(OptionRow.toggle("Background blur", _val("graphics", "dof"), own.call("graphics", "dof"), "Blurs the garage behind the part you are working on."))
	_row(OptionRow.slider("Brightness", 0.6, 1.6, 0.05, _val("graphics", "brightness"), _put("graphics", "brightness"), "Set it so you can just make out the far wall at night."))

func _again(key: String) -> void:
	_fill()
	_first.call_deferred(key)

# ---------- sound ----------

func _sound() -> void:
	for l: Array in [["master", "Everything", ""], ["engines", "Engines", "What you listen to when something is wrong. Keep it up."], ["tools", "Tools and parts", "Ratchets, bolts, metal on concrete."], ["voices", "Voices", "People murmur while their words are on screen. All the way down: they only move their mouths."],
			["ambience", "The place around you", "Wind, gulls, the neighbor's radio."], ["music", "Music", ""], ["interface", "Menus and notes", ""]]:
		_slide("audio", l[0], l[1], 0, 1, 0.05, l[2])
	_onoff("audio", "mute_unfocused", "Quiet in the background", "No sound while you use another program.")

# ---------- gameplay ----------

const HELP := {
	"guided": "Guided: step by step. Shows the tool, the bolt and the order.",
	"standard": "Standard: says which tool a thing needs, and gives hints when you ask.",
	"expert": "Expert: only what your eyes tell you, and hints when you ask.",
}

func _gameplay() -> void:
	_pick("gameplay", "assist", "Help while you work", [["Guided", "guided"], ["Standard", "standard"], ["Expert", "expert"]], HELP.get(_val("gameplay", "assist"), ""), func(v: String) -> void:
		_s.set_value("gameplay", "assist", v)
		_rows.get_child(0).about = HELP[v]
		_about.text = HELP[v])
	_onoff("gameplay", "legend", "Show the keys", "A small list in the corner says what the keys do where you are. %s shows or hides it at any time. On a controller, hold the button for hints." % Controls.words("legend", false))
	_pick("gameplay", "wrench", "Working a bolt", [["Click what glows", "simple"], ["Hold to turn", "assisted"], ["Turn it yourself", "manual"]], "Click what glows: the easy way. Hold to turn: you choose bolts and tools, and they run out by themselves. Turn it yourself: every bolt by hand, with the right socket and the right torque.")
	_onoff("gameplay", "auto_socket", "Pick the right socket", "Puts the right size on for you, if you own it.")
	_onoff("gameplay", "hints", "First week hints", "Explains things the first time you meet them.")
	_onoff("gameplay", "goals", "Goals on the screen", "The next three stand under your money. All of them are in the menu, whether you show them or not.")
	_onoff("gameplay", "helping_hand", "A helping hand", "When your money is gone, the landlord waits once for the rent, and somebody leaves an old car at your door. Without it, that is the end of the garage.")
	_onoff("gameplay", "subtitles", "Subtitles", "Shows what people say, and what you hear from an engine.")
	_pick("gameplay", "skin", "Your hands", [["Very light", 0], ["Light", 1], ["Olive", 2], ["Tan", 3], ["Brown", 4], ["Dark brown", 5], ["Very dark", 6]], "The skin of the hands you work with.")
	_onoff("gameplay", "gloves", "Work gloves", "Puts gloves on them. They change nothing about the work.")
	_slide("gameplay", "head_bob", "Head movement", 0, 1, 0.1, "How much the view moves as you walk. Zero keeps it level.")
	_onoff("gameplay", "reduced_motion", "Less motion", "Menus change without sliding, and the view does not shake.")

# ---------- controls ----------

func _controls() -> void:
	_slide("controls", "sensitivity", "Mouse speed", 0.2, 3.0, 0.1, "How far you turn for each move of the mouse.", func(v: float) -> String: return "x%.1f" % v)
	_slide("controls", "pad_sensitivity", "Stick speed", 0.2, 3.0, 0.1, "How fast you turn with the right stick.", func(v: float) -> String: return "x%.1f" % v)
	_onoff("controls", "invert_y", "Look up by pulling back", "Turns looking up and down around.")
	_pick("controls", "crouch_toggle", "Crouch", [["Hold", false], ["Press once", true]], "Press once is easier on the hand when you work under a car.")
	_pick("controls", "sprint_toggle", "Run", [["Hold", false], ["Press once", true]])
	var groups := {}
	for a: String in Controls.ACTIONS:
		var g: String = Controls.ACTIONS[a][1]
		if not groups.has(g):
			groups[g] = []
		groups[g].append(a)
	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 8)
	head.add_child(Kit.wide(Kit.gap(20), 0.9))
	var two := Kit.row([], 8)
	for w: String in ["Keyboard and mouse", "Controller"]:
		var l := Kit.wide(Kit.text(w, "Small")) as Label
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.clip_text = true
		two.add_child(l)
	head.add_child(Kit.wide(two))
	_rows.add_child(Kit.pad(head, 0, 22))
	for g: String in groups:
		_group(g)
		for a: String in groups[g]:
			_rows.add_child(_binding(a))

func _events(a: String) -> Array:
	return Controls.events(a, _val("controls", "bindings"))

static func _is_pad(d: Array) -> bool:
	return d[0] == Controls.B or d[0] == Controls.A

## Name on the left, then two places: keyboard or mouse, and controller.
func _binding(a: String) -> Control:
	var b := HBoxContainer.new()
	b.add_theme_constant_override("separation", 8)
	var n := Kit.text(Controls.ACTIONS[a][0], "Body", null)
	n.size_flags_horizontal = SIZE_EXPAND_FILL
	n.clip_text = true
	n.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	b.add_child(Kit.wide(Kit.pad(n, 20), 0.9))
	var cells := HBoxContainer.new()
	cells.add_theme_constant_override("separation", 8)
	for pad: bool in [false, true]:
		var line := Kit.row([], 8)
		line.alignment = BoxContainer.ALIGNMENT_CENTER
		var waiting: bool = _listen and _listen.action == a and _listen.pad == pad
		if waiting:
			line.add_child(Kit.text("Press a button" if pad else "Press a key", "SmallStrong", Look.ORANGE))
		else:
			var any := false
			for d: Array in _events(a):
				if _is_pad(d) == pad:
					line.add_child(KeyGlyph.for_event(Controls.event(d), 30))
					any = true
			if not any:
				line.add_child(Kit.text("None", "Small"))
		var fixed := a.begins_with("look_") and not pad
		if fixed:
			line = Kit.row([Kit.text("Mouse", "Small")])
			line.alignment = BoxContainer.ALIGNMENT_CENTER
		var cell := Kit.line_button(line, _start.bind(a, pad), a + ("_pad" if pad else "_key"), "Row", waiting)
		if fixed:
			Kit.off(cell)
		cell.focus_entered.connect(func() -> void: _about.text = "%s, on the %s. Choose it to set another one. Delete takes it off." % [Controls.ACTIONS[a][0], "controller" if pad else "keyboard or mouse"])
		cell.gui_input.connect(func(e: InputEvent) -> void:
			if e.is_action_pressed("ui_text_delete") or e.is_action_pressed("ui_text_backspace"):
				cell.accept_event()
				_store(a, pad, []))
		cells.add_child(cell)
	b.add_child(Kit.wide(cells))
	return b

func _start(a: String, pad: bool) -> void:
	_listen = {"action": a, "pad": pad, "at": Time.get_ticks_msec()}
	_again(a + ("_pad" if pad else "_key"))

func _input(e: InputEvent) -> void:
	if _listen.is_empty() or _ask or Time.get_ticks_msec() - int(_listen.at) < 180:
		return
	var d: Array = []
	if e is InputEventKey and e.pressed and not e.echo:
		if e.physical_keycode == KEY_ESCAPE and _listen.action != "cancel":
			get_viewport().set_input_as_handled()
			back()
			return
		d = [Controls.K, int(e.physical_keycode)]
	elif e is InputEventMouseButton and e.pressed:
		d = [Controls.M, int(e.button_index)]
	elif e is InputEventJoypadButton and e.pressed:
		d = [Controls.B, int(e.button_index)]
	elif e is InputEventJoypadMotion and absf(e.axis_value) > 0.6:
		d = [Controls.A, int(e.axis), signf(e.axis_value)]
	if d.is_empty() or _is_pad(d) != _listen.pad:
		return
	get_viewport().set_input_as_handled()
	_set_binding(_listen.action, _listen.pad, d)

static func _same(x: Array, y: Array) -> bool:
	return x[0] == y[0] and int(x[1]) == int(y[1]) and (x[0] != Controls.A or is_equal_approx(float(x[2]), float(y[2])))

## Driving never happens at the same time as walking, so those two may share a key.
static func _clash(a: String, b: String) -> bool:
	var ga: String = Controls.ACTIONS[a][1]
	var gb: String = Controls.ACTIONS[b][1]
	return not ((ga == "Driving") != (gb == "Driving") and ga != "Screens" and gb != "Screens")

func _set_binding(a: String, pad: bool, d: Array) -> void:
	_listen = {}
	var other := ""
	for b: String in Controls.ACTIONS:
		if b != a and _clash(a, b):
			for x: Array in _events(b):
				if _same(x, d):
					other = b
	if other:
		_ask = load("res://ui/screens/confirm.tscn").instantiate()
		add_child(_ask)
		var word: String = KeyGlyph.key_word(Controls.event(d)) if d[0] == Controls.K else {Controls.M: Controls.MOUSE_NAMES, Controls.B: Controls.PAD_NAMES, Controls.A: Controls.AXIS_NAMES}[d[0]].get(int(d[1]), "That button")
		_ask.open({"title": "%s is taken" % word, "text": "It is used for \"%s\". Swap them, and that gets the one you had here." % Controls.ACTIONS[other][0], "yes": "Swap them", "no": "Leave it"})
		var got: Array = await _ask.action
		_ask.close()
		_ask = null
		if got[0] == "yes":
			var mine := _events(a).filter(func(x: Array) -> bool: return _is_pad(x) == pad)
			var theirs := _events(other).filter(func(x: Array) -> bool: return not _same(x, d))
			_save_events(other, theirs + mine)
			_store(a, pad, [d])
		else:
			_again(a + ("_pad" if pad else "_key"))
		return
	_store(a, pad, [d])

func _store(a: String, pad: bool, list: Array) -> void:
	_save_events(a, list + _events(a).filter(func(x: Array) -> bool: return _is_pad(x) != pad))
	_again(a + ("_pad" if pad else "_key"))

func _save_events(a: String, list: Array) -> void:
	var all: Dictionary = _val("controls", "bindings").duplicate(true)
	all[a] = list
	_s.set_value("controls", "bindings", all)

func _reset() -> void:
	_ask = load("res://ui/screens/confirm.tscn").instantiate()
	add_child(_ask)
	var title: String = TABS.filter(func(t: Array) -> bool: return t[0] == tab)[0][1]
	_ask.open({"title": "Reset %s?" % title.to_lower(), "text": "Everything on this page goes back to how it came.", "yes": "Reset it", "no": "Keep mine"})
	var got: Array = await _ask.action
	_ask.close()
	_ask = null
	if got[0] == "yes":
		_s.reset(SECTION[tab])
		_s.save()
	_fill()
	_first("reset")
