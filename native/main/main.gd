extends Node3D
## Starts the game and moves between title, garage, other people's driveways and the road.
## Scenes, screens and the HUD know nothing about each other. They all meet here and in play/.

enum Mode { BOOT, TITLE, PLAY }

const GARAGE := "res://world/garage/garage.tscn"
const PLAYER := "res://player/player.tscn"

var mode := Mode.BOOT
var garage: Node3D
var player: Player
var stack: ScreenStack
var hud: Node
var shop: Shop
var _fade: ColorRect
var _title_cam: Camera3D
var _title_time := 0.0
var _title_cars: Array[Node] = []
var _was_mouse := Input.MOUSE_MODE_VISIBLE

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().auto_accept_quit = false
	_make_fade()
	stack = ScreenStack.new()
	add_child(stack)
	stack.action.connect(_on_action)
	stack.emptied.connect(_on_emptied)
	if ResourceLoader.exists("res://ui/hud.tscn"):
		hud = (load("res://ui/hud.tscn") as PackedScene).instantiate()
	elif ResourceLoader.exists("res://ui/hud.gd"):
		hud = (load("res://ui/hud.gd") as GDScript).new()
	if hud:
		add_child(hud)
		hud.set("visible", false)
	Game.told.connect(func(t: String, k: String) -> void: hud_call("toast", [t, k]))
	Game.changed.connect(_on_changed)
	await _load_world()
	await title(true)

func hud_call(method: String, args: Array) -> void:
	if hud and hud.has_method(method):
		hud.callv(method, args)

func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST:
		quit()

func quit() -> void:
	if mode == Mode.PLAY:
		if shop:
			shop.remember()
		Game.save()
	get_tree().quit()

# ---------- loading ----------

func _make_fade() -> void:
	var l := CanvasLayer.new()
	l.layer = 60
	l.process_mode = Node.PROCESS_MODE_ALWAYS
	add_child(l)
	_fade = ColorRect.new()
	_fade.color = Color("101214")
	_fade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.add_child(_fade)

## fade(true) to black, fade(false) back to the picture.
func fade(dark: bool, sec := 0.45) -> void:
	_fade.mouse_filter = Control.MOUSE_FILTER_STOP if dark else Control.MOUSE_FILTER_IGNORE
	var t := create_tween()
	t.tween_property(_fade, "color:a", 1.0 if dark else 0.0, sec)
	await t.finished

func _load_world() -> void:
	var paths: Array[String] = [PLAYER]
	if ResourceLoader.exists(GARAGE):
		paths.append(GARAGE)
	for p in paths:
		ResourceLoader.load_threaded_request(p, "", true)
	for p in paths:
		while ResourceLoader.load_threaded_get_status(p) == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
			await get_tree().process_frame
	garage = (ResourceLoader.load_threaded_get(GARAGE) as PackedScene).instantiate() if GARAGE in paths else preload("res://play/bare_room.gd").build()
	garage.name = "Garage"
	add_child(garage)
	garage.process_mode = Node.PROCESS_MODE_PAUSABLE
	_title_cam = Camera3D.new()
	_title_cam.fov = 42.0
	add_child(_title_cam)

func spot(id: String, fallback := Transform3D.IDENTITY) -> Transform3D:
	var n := garage.find_child(id, true, false) as Node3D
	return n.global_transform if n else fallback

# ---------- title ----------

func title(intro := false) -> void:
	mode = Mode.TITLE
	get_tree().paused = false
	if hud:
		hud.set("visible", false)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	if player:
		player.queue_free()
		player = null
	if shop:
		shop.queue_free()
		shop = null
	_dress_title()
	_title_time = 0.0
	_title_cam.make_current()
	Settings.apply_graphics()
	stack.show_screen("title", _title_data(intro))
	await fade(false, 1.4 if intro else 0.6)

func _title_data(intro := false) -> Dictionary:
	var id := Saves.newest()
	var save := {}
	for m in Saves.list():
		if m.id == id:
			save = m
	return {"save": save, "has_saves": not save.is_empty(), "version": ProjectSettings.get_setting("application/config/version"), "intro": intro}

## The garage behind the menu shows your own career: your cars where you left them. Without one, a tired Pico with its hood up.
func _dress_title() -> void:
	for n in _title_cars:
		n.queue_free()
	_title_cars.clear()
	var cars: Array = []
	var extra := {}
	var d := Saves.read(Saves.newest()) if Saves.newest() else {}
	if d:
		var g := SimSave.open(d.g)
		cars = g.cars.filter(func(c: Dictionary) -> bool: return c.get("status", "bay") == "bay").slice(0, 3)
		extra = d.get("native", {}).get("cars", {})
	if cars.is_empty():
		cars = [SimCar.create(SimRng.make(11), "pico", "show", 0.75)]
	for i in cars.size():
		if not ResourceLoader.exists(Car.MODELS % Car.STAND_IN):
			return
		var c := Car.make(cars[i], extra.get(cars[i].id, {}))
		add_child(c)
		c.global_transform = spot("bay_%d" % (i + 1), Transform3D(Basis(Vector3.UP, PI), Vector3(-4.4 + i * 4.4, 0, -4.5)))
		if i == 0:
			c.add_engine()
			c.set_open("hood", true, true)
		_title_cars.append(c)

func _process(dt: float) -> void:
	if mode == Mode.TITLE:
		_title_time += dt
		var a := spot("title_camera_a", Transform3D(Basis(), Vector3(-1.4, 1.45, 3.2)))
		var b := spot("title_camera_b", Transform3D(Basis(), Vector3(-0.4, 1.6, 2.6)))
		var k := 0.0 if Settings.get_value("gameplay", "reduced_motion", false) else 0.5 - 0.5 * cos(_title_time * TAU / 46.0)
		_title_cam.global_transform = a.interpolate_with(b, k)

func _title_action(id: String, d: Dictionary) -> void:
	match id:
		"continue":
			await _start(func() -> bool: return Game.load_career(Saves.newest()))
		"new_career":
			stack.show_screen("new_career", {"free": false})
		"workshop":
			await _start(func() -> bool:
				Game.new_career("Free workshop", {"free": true})
				return true)
		"load_career":
			stack.show_screen("load_career", {"saves": Saves.list()})
		"settings":
			stack.show_screen("settings", {})
		"credits":
			stack.show_screen("credits", {})
		"exit":
			await fade(true, 0.3)
			quit()

func _start(make: Callable) -> void:
	await fade(true)
	if not make.call():
		await fade(false)
		Game.tell("That career could not be read.", "bad")
		return
	stack.close_all()
	for n in _title_cars:
		n.queue_free()
	_title_cars.clear()
	mode = Mode.PLAY
	player = (load(PLAYER) as PackedScene).instantiate()
	player.process_mode = Node.PROCESS_MODE_PAUSABLE
	add_child(player)
	player.place(spot("spawn_player", Transform3D(Basis(), Vector3(3.0, 0.05, -2.0))))
	player.cam.make_current()
	player.prompt_changed.connect(func(i: Dictionary) -> void: hud_call("prompt", [i]))
	shop = Shop.new()
	shop.main = self
	shop.process_mode = Node.PROCESS_MODE_PAUSABLE
	add_child(shop)
	shop.open()
	if hud:
		hud.set("visible", true)
	Settings.apply_graphics()
	hands(true)
	Game.save()
	await fade(false, 0.8)

# ---------- play ----------

## true: the player walks. false: a screen or a camera has the mouse.
func hands(on: bool) -> void:
	if player:
		player.enabled = on
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED if on else Input.MOUSE_MODE_VISIBLE

func _on_changed() -> void:
	if mode == Mode.PLAY and Game.active():
		hud_call("money", [Game.g.cash])
		hud_call("day", [{"day": Game.g.day, "hours_left": Game.hours_left()}])

func _unhandled_input(e: InputEvent) -> void:
	if mode != Mode.PLAY or stack.top():
		return
	if e.is_action_pressed("cancel") and (player and player.enabled or shop and shop.may_pause()):
		get_viewport().set_input_as_handled()
		pause()

func pause() -> void:
	_was_mouse = Input.mouse_mode
	get_tree().paused = true
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	stack.show_screen("pause", {"name": Game.title, "day": Game.g.day, "cash": Game.g.cash, "saved_ago": 0})

func _on_emptied() -> void:
	if mode == Mode.PLAY and get_tree().paused:
		get_tree().paused = false
		Input.mouse_mode = _was_mouse

func _on_action(screen: String, id: String, d: Dictionary) -> void:
	match screen:
		"title":
			await _title_action(id, d)
		"new_career":
			if id == "start":
				await _start(func() -> bool:
					Game.new_career(d.get("name", ""), d)
					return true)
			else:
				stack.close_top()
		"load_career":
			match id:
				"load":
					await _start(func() -> bool: return Game.load_career(d.id))
				"delete":
					Saves.remove(d.id)
					stack.refresh("load_career", {"saves": Saves.list()})
				_:
					stack.close_top()
					stack.refresh("title", _title_data())
		"settings", "credits":
			if id == "back":
				stack.close_top()
		"pause":
			match id:
				"resume", "back":
					stack.close_top()
				"settings":
					stack.show_screen("settings", {})
				"save":
					shop.remember()
					Game.tell("Saved." if Game.save() else "The game could not be saved. Is the disk full?", "good")
				"title":
					shop.remember()
					Game.save()
					await fade(true)
					stack.close_all()
					get_tree().paused = false
					Game.close()
					await title()
				"exit":
					quit()
		_:
			if shop:
				shop.on_screen(screen, id, d)
