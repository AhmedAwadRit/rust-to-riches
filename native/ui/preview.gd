extends SceneTree
## Opens any screen with believable data and takes its picture.
##   bash native/tools/gd.sh -s res://ui/preview.gd -- <screen> <state> <out.png> [WxH] [scale=1.4] [bg=picture] [focus=key] [pad]
##   waiting <percent> <out.png> wait=<frames>      the loading screen
##   add "hud" to see it with the HUD over it, as in a career
##   ... -- list                       every screen and state
##   ... -- all <folder> [WxH] [scale=1] [bg=picture]      every screen in every state
##   ... -- batch <file> [bg=picture]  one line per picture: screen state out.png WxH scale=1 focus=key pad

var _bg: TextureRect
var _bg_path := ""
var _bad := 0

func _init() -> void:
	_go.call_deferred()

func _go() -> void:
	var a := OS.get_cmdline_user_args()
	var Data: GDScript = load("res://ui/preview_data.gd")
	if a.is_empty() or a[0] == "list":
		for s: String in Data.STATES:
			print(s, ": ", ", ".join(Data.STATES[s]))
		quit()
		return
	root.unfocusable = true
	var layer := CanvasLayer.new()
	layer.layer = -5
	root.add_child(layer)
	_bg = TextureRect.new()
	_bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_bg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_bg.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	layer.add_child(_bg)
	for s in a:
		if s.begins_with("bg="):
			_bg_path = s.substr(3)
	if _bg_path and FileAccess.file_exists(_bg_path):
		_bg.texture = ImageTexture.create_from_image(Image.load_from_file(_bg_path))
	match a[0]:
		"all":
			var o := _options(a.slice(2))
			for s: String in Data.STATES:
				for st: String in Data.STATES[s]:
					await _shot(Data, s, st, "%s/%s_%s.png" % [a[1], s, st], o)
		"batch":
			for l in FileAccess.get_file_as_string(a[1]).split("\n", false):
				var p := l.strip_edges().split(" ", false)
				if p.size() >= 3:
					await _shot(Data, p[0], p[1], p[2], _options(p.slice(3)))
		_:
			if a.size() < 3:
				print("usage: <screen> <state> <out.png> [WxH] [scale=1] [bg=picture] [focus=key] [pad]")
			else:
				await _shot(Data, a[0], a[1], a[2], _options(a.slice(3)))
	quit(_bad)

func _options(a: PackedStringArray) -> Dictionary:
	var o := {"size": Vector2i(1920, 1080), "scale": 1.0, "focus": "", "pad": false, "hud": false, "wait": 26}
	for s in a:
		if s.begins_with("scale="):
			o.scale = float(s.substr(6))
		elif s.begins_with("focus="):
			o.focus = s.substr(6)
		elif s.begins_with("wait="):
			o.wait = int(s.substr(5))
		elif s in ["pad", "hud"]:
			o[s] = true
		elif s.contains("x") and s.get_slice("x", 0).is_valid_int():
			o.size = Vector2i(int(s.get_slice("x", 0)), int(s.get_slice("x", 1)))
	return o

func _shot(Data: GDScript, screen: String, state: String, out: String, o: Dictionary) -> void:
	root.size = o.size
	root.content_scale_factor = o.scale
	await process_frame
	var set: Node = root.get_node_or_null("Settings")
	if set:
		set.pad = o.pad
		set.device_changed.emit(o.pad)
	var n: Node
	if screen == "waiting": # the instruments while the game loads
		n = ColorRect.new()
		n.color = Look.CARBON
		n.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		root.add_child(n)
		var w := LoadingBolt.new()
		n.add_child(w)
		w.step("Opening the garage", float(state) / 100.0)
	elif screen == "hud":
		n = (load("res://ui/hud.tscn") as PackedScene).instantiate()
		root.add_child(n)
		Data.hud(n, state)
	else:
		n = (load("res://ui/screens/%s.tscn" % screen) as PackedScene).instantiate()
		root.add_child(n)
		n.open(Data.of(screen, state))
		Data.after(n, screen, state)
	var h: Hud = null
	if o.hud:
		h = (load("res://ui/hud.tscn") as PackedScene).instantiate()
		root.add_child(h)
		Data.hud(h, "toolbox" if screen == "toolbox" else "screen")
	for i in int(o.wait):
		root.size = o.size
		await process_frame
	if o.focus:
		for c: Control in n.find_children("*", "Control", true, false):
			if c.has_meta("key") and str(c.get_meta("key")).replace(" ", "_") == o.focus:
				c.grab_focus()
		for i in 14:
			await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out)
	_check(n, screen + " " + state)
	print("saved ", out)
	n.queue_free()
	if h:
		h.queue_free()
	await process_frame

## Things a picture can hide: words that do not fit, and controls off the edge.
func _check(n: Node, title: String) -> void:
	var view := root.get_visible_rect()
	for c: Control in n.find_children("*", "Control", true, false):
		if not c.is_visible_in_tree() or _in_scroll(c):
			continue
		var r := c.get_global_rect()
		if c is Label and c.text and not view.grow(2).encloses(r) and c.modulate.a > 0.0:
			print("  off screen: ", title, " | ", c.text.left(50), " ", r)
			_bad = 1
		if c is BaseButton and not view.grow(2).encloses(r):
			print("  off screen: ", title, " | button ", c.get_meta("key", c.name), " ", r)
			_bad = 1

func _in_scroll(c: Node) -> bool:
	while c:
		if c is ScrollContainer:
			return true
		c = c.get_parent()
	return false
