extends Node3D
## Starts the game and moves between title, garage, other people's driveways and the road.
## Scenes, screens and the HUD know nothing about each other. They all meet here and in play/.

enum Mode { BOOT, TITLE, PLAY }

const GARAGE := "res://world/garage/garage.tscn"
const PLAYER := "res://player/player.tscn"
const TOWN := "res://world/town/town.tscn"
const INDOORS := AABB(Vector3(-9.0, -1.0, -12.0), Vector3(18.0, 8.0, 12.0)) ## the garage building, floor at the shutter line, toward -Z
const TOWN_LAYER := 4         ## render layer of everything outside the garage

var mode := Mode.BOOT
var garage: Node3D
var player: Player
var stack: ScreenStack
var hud: Node
var shop: Shop
var trip: Viewing              ## a seller's place or the auction, while you are there
var _going := false ## on the way home from there
var town: Node3D
var life: StreetLife            ## people passing by outside
var tutorial: Tutorial          ## your first flip, while somebody takes you through it
var weather: Weather
var _outdoors := -1.0          ## 0 inside the garage, 1 out in town
var _air_hour := -1.0
var _fade: ColorRect
var _wait: LoadingBolt         ## what is seen while the game loads
var _title_cam: Camera3D
var _title_time := 0.0
var _title_cars: Array[Node] = []
var _was_mouse := Input.MOUSE_MODE_VISIBLE
var _broke_off := false       ## the game before this one never came to its end

func _ready() -> void:
	if OS.is_restart_on_exit_set(): # the settings want another graphics driver: this game is already on its way out
		process_mode = Node.PROCESS_MODE_DISABLED
		return
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().auto_accept_quit = false
	_broke_off = LastRun.counts() and LastRun.begin()
	_make_fade()
	Input.joy_connection_changed.connect(_pad_gone)
	stack = ScreenStack.new()
	add_child(stack)
	stack.action.connect(_on_action)
	stack.emptied.connect(_on_emptied)
	stack.covered.connect(func(on: bool) -> void: hud_call("covered", [on]))
	if ResourceLoader.exists("res://ui/hud.tscn"):
		hud = (load("res://ui/hud.tscn") as PackedScene).instantiate()
	elif ResourceLoader.exists("res://ui/hud.gd"):
		hud = (load("res://ui/hud.gd") as GDScript).new()
	if hud:
		add_child(hud)
		hud.set("visible", false)
	Game.told.connect(func(t: String, k: String) -> void: hud_call("toast", [t, k]))
	Game.changed.connect(_on_changed)
	Game.paid.connect(func(e: Dictionary) -> void: hud_call("paid", [e]))
	_wait = LoadingBolt.new()
	_fade.add_child(_wait)
	if LastRun.mac and LastRun.can_choose():
		if LastRun.stuck >= LastRun.STUCK and LastRun.give_up(get_tree(), Settings, LastRun.NEVER):
			return
		if not await PictureTest.right(self) and LastRun.give_up(get_tree(), Settings, LastRun.WRONG):
			return
	var args := OS.get_cmdline_user_args()
	if args.size() > 1 and args[0] == "--check":
		var c: Node = (load("res://main/self_check.gd") as GDScript).new()
		c.main = self
		c.out = args[1]
		add_child(c)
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
	Sfx.stop_all(0.0)
	LastRun.end()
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
	if ResourceLoader.exists(TOWN) and not "--no-town" in OS.get_cmdline_user_args():
		paths.append(TOWN)
	# Never with sub threads: every file becomes a task of its own, all sixteen threads end up waiting for each other, and the finished
	# game hangs on a black window in two starts out of three. The development engine is too slow to show it.
	for c: Dictionary in _title_list()[0]: # last, because the garage must not wait for them
		paths.append_array(Car.files(c.get("model", "")).filter(func(p: String) -> bool: return not p in paths))
	# And never more files at once than half of the threads can take. A file waits for its shaders, and shaders need a thread that is free: with
	# three threads, all of them loading, a Mac waited forever.
	var threads := int(ProjectSettings.get_setting("threading/worker_pool/max_threads", -1))
	var most := maxi((threads if threads > 0 else OS.get_processor_count()) / 2, 1)
	for p in paths.slice(0, most):
		ResourceLoader.load_threaded_request(p)
	var part: Array = []
	for i in paths.size():
		if i > 0 and i + most <= paths.size():
			ResourceLoader.load_threaded_request(paths[i + most - 1])
		while ResourceLoader.load_threaded_get_status(paths[i], part) == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
			_wait.step("Opening the garage", 0.6 * (i + float(part[0])) / paths.size())
			await get_tree().process_frame
	var held := paths.map(func(p: String) -> Resource: return ResourceLoader.load_threaded_get(p)) # until the cars of the title stand
	set_meta("held", held)
	_wait.step("Opening the garage", 0.65)
	await get_tree().process_frame
	garage = (load(GARAGE) as PackedScene).instantiate() if GARAGE in paths else preload("res://play/bare_room.gd").build()
	garage.name = "Garage"
	add_child(garage)
	garage.process_mode = Node.PROCESS_MODE_PAUSABLE
	for l: Light3D in garage.find_children("*", "Light3D", true, false):
		l.shadow_caster_mask &= ~Car.SMALL
	if TOWN in paths:
		_wait.step("Waking up the town", 0.75)
		await get_tree().process_frame
		town = (load(TOWN) as PackedScene).instantiate()
		town.set("own_sky", false) # the garage brings sun, sky and haze for both
		town.process_mode = Node.PROCESS_MODE_PAUSABLE
		add_child(town)
		# A lamp in the garage reaches nine meters, and a street is one big mesh that starts within them. Without a layer of its own the
		# whole street would be drawn into the shadow of every lamp: 2,500 draws for nothing. Only the sun shades the town.
		for m: GeometryInstance3D in town.find_children("*", "GeometryInstance3D", true, false):
			m.layers = TOWN_LAYER
		for l: Light3D in garage.find_children("*", "Light3D", true, false):
			if not l is DirectionalLight3D:
				l.shadow_caster_mask &= ~TOWN_LAYER
			else:
				l.shadow_caster_mask |= TOWN_LAYER
		garage.set("show_outside", false)
		life = StreetLife.new()
		life.main = self
		life.process_mode = Node.PROCESS_MODE_PAUSABLE
		add_child(life)
	weather = Weather.new()
	weather.main = self
	add_child(weather)
	_title_cam = Camera3D.new()
	_title_cam.fov = 42.0
	add_child(_title_cam)

## Behind the black picture: one look at everything that is drawn in a way of its own. The graphics driver builds a draw program the first time
## it needs one, and Godot asks for all of them anew when the garage's light volume leaves the picture for the first time. That was a hitch
## of two seconds at the garage gate, on everybody's first drive. A car stands in the picture, lamps on at night, because cars have programs of their own.
func _first_look() -> void:
	var gi := garage.get_node_or_null("gi") as VoxelGI
	var lit: bool = gi != null and gi.visible
	await life.fill()
	var car: Car = _title_cars[0]
	var things: Array = [car]
	if not life.crowd.walkers.is_empty():
		things.append(life.crowd.walkers[0].body)
	var clock := func(h: float) -> void:
		set_hour(h)
		car.set_lights(h > 18.0)
		if gi:
			gi.visible = false
	weather.rehearse(car)
	await town.warm_up(clock, things)
	weather.rehearse(null)
	car.set_lights(false)
	car.reset_physics_interpolation()
	if gi:
		gi.visible = lit

## Draws what is in the picture now once without the garage's light volume, so that driving out of the gate does not stop the game for it.
func rehearse() -> void:
	var gi := garage.get_node_or_null("gi") as VoxelGI
	if gi == null or not gi.visible or DisplayServer.get_name() == "headless":
		return
	gi.visible = false
	for i in 3:
		await get_tree().process_frame
	gi.visible = true

## How far the sun throws shadows. In the garage one sharp map of the hall is enough; in town the houses down the street have them too.
func _reach(town_wide: bool) -> void:
	var sun := garage.get_node_or_null("lights/sun") as DirectionalLight3D
	if sun == null:
		return
	var fine: bool = int(Settings.get_value("graphics", "shadows", 2)) >= 2
	if town_wide and sun.light_energy < 0.15: # the moon: its shadows are faint, and down the street the lamps drown them
		sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
		sun.directional_shadow_max_distance = 55.0
		sun.directional_shadow_split_1 = 0.2
	elif town_wide:
		sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS if fine else DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
		sun.directional_shadow_max_distance = 130.0 if fine else 70.0
		sun.directional_shadow_split_1 = 0.07 if fine else 0.2
		sun.directional_shadow_split_2 = 0.2
		sun.directional_shadow_split_3 = 0.45
		sun.directional_shadow_blend_splits = fine
	else:
		sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
		sun.directional_shadow_max_distance = 34.0

## The time on every clock, and where the sun is.
func set_hour(h: float) -> void:
	weather.tell(h)
	garage.set("time_of_day", h)
	if town:
		town.set("time_of_day", h)

func spot(id: String, fallback := Transform3D.IDENTITY) -> Transform3D:
	var n := garage.find_child(id, true, false) as Node3D
	return n.global_transform if n else fallback

# ---------- title ----------

func title(intro := false) -> void:
	get_tree().paused = false
	if hud:
		hud.set("visible", false)
	Controls.mouse = Input.MOUSE_MODE_VISIBLE
	_clear()
	hud_call("quiet", [true])
	if _wait:
		_wait.step("Rolling in a car", 0.85)
		await get_tree().process_frame
	_dress_title()
	if intro and town and DisplayServer.get_name() != "headless":
		_wait.step("Switching on the lights", 1.0)
		await _first_look() # before the title is on: from then on its camera moves by itself
	if _wait:
		await _wait.done()
	mode = Mode.TITLE
	_title_light(true)
	Sfx.ambience("garage_night")
	Sfx.music("title_theme")
	_title_time = 0.0
	_title_cam.make_current()
	Settings.apply_graphics()
	stack.show_screen("title", _title_data(intro))
	if _wait: # the opening has the same black and the same bolt in the same place
		_fade.color.a = 0.0
		_fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_wait.queue_free()
		_wait = null
		if LastRun.counts():
			LastRun.arrived()
			_say_it_broke_off()
		return
	await fade(false, 0.6)

## Once the opening is through: that the game before this one broke off, or that the graphics go another way now.
func _say_it_broke_off() -> void:
	var broke := _broke_off
	var changed := LastRun.words_changed(OS.get_cmdline_user_args(), RenderingServer.get_current_rendering_driver_name())
	_broke_off = false
	if not broke and changed.is_empty():
		return
	while mode == Mode.TITLE and stack.find_screen("title") and stack.find_screen("title").data.get("intro", false):
		await get_tree().process_frame
	if mode != Mode.TITLE:
		return
	if not broke:
		await stack.ask(changed)
		return
	var save: Dictionary = _title_data().save
	var driver: String = Settings.get_value("display", "driver", LastRun.first()) # the one that broke off. After that the engine's own choice runs
	if await stack.ask(LastRun.words(int(save.get("saved_at", 0)), driver)) and LastRun.can_choose():
		Settings.set_value("display", "driver", LastRun.other(driver))
		Settings.save()
		LastRun.use(get_tree(), LastRun.other(driver), true)

## The career that was open leaves the stage.
func _clear() -> void:
	hud_call("fresh", [])
	if tutorial:
		tutorial.queue_free()
		tutorial = null
	if trip:
		trip.call("close")
		trip = null
	if shop:
		shop.queue_free()
		shop = null
	if player:
		player.queue_free()
		player = null

func _title_data(intro := false) -> Dictionary:
	var id := Saves.newest()
	var save := {}
	for m in Saves.list():
		if m.id == id:
			save = m
	return {"save": save, "has_saves": not save.is_empty(), "version": ProjectSettings.get_setting("application/config/version"), "intro": intro}

## The garage behind the menu shows your own career: your cars where you left them. Without one, a tired Pico with its hood up.
## Blue hour, the shop lit and a hand lamp on the engine.
func _title_light(on: bool) -> void:
	weather.clear()
	if garage.has_method("title_look"):
		garage.call("title_look", on)
	if town:
		town.set("time_of_day", garage.get("time_of_day"))

## The cars of the newest career that stand in its bays, and what the game knows about them besides the rules. A tired Pico if there is none.
func _title_list() -> Array:
	var cars: Array = []
	var extra := {}
	var d := Saves.read(Saves.newest()) if Saves.newest() else {}
	if d:
		var g := SimSave.open(d.g)
		cars = g.cars.filter(func(c: Dictionary) -> bool: return c.get("status", "bay") == "bay").slice(0, 3)
		extra = d.get("native", {}).get("cars", {})
	if cars.is_empty():
		cars = [SimCar.create(SimRng.make(11), "pico", "show", 0.75)]
	return [cars, extra]

func _dress_title() -> void:
	for n in _title_cars:
		n.queue_free()
	_title_cars.clear()
	var list := _title_list()
	var cars: Array = list[0]
	var extra: Dictionary = list[1]
	for i in cars.size():
		var c := Car.make(cars[i], extra.get(cars[i].id, {}))
		add_child(c)
		c.global_transform = spot("bay_%d" % (i + 1), Transform3D(Basis(Vector3.UP, PI), Vector3(-4.4 + i * 4.4, 0, -4.5)))
		if i == 0:
			c.add_engine()
			c.set_open(c.engine_lid(), true, true)
		_title_cars.append(c)
	if has_meta("held"):
		remove_meta("held")

## The dust in the garage's light and the haze over the bay are two kinds of air. The dust used to lie over the whole town like a white
## veil; now it stays behind when the eye leaves the building, over three meters, and the town's own haze and warm shade take over.
func _air() -> void:
	var cam := get_viewport().get_camera_3d()
	var we := garage.get_node_or_null("environment") as WorldEnvironment if garage else null
	if cam == null or town == null or we == null or we.environment == null:
		return
	var p := garage.to_local(cam.global_position)
	var k := clampf(p.distance_to(p.clamp(INDOORS.position, INDOORS.end)) / 3.0, 0.0, 1.0)
	var hour: float = town.get("time_of_day")
	if is_equal_approx(k, _outdoors) and (k == 0.0 or is_equal_approx(hour, _air_hour)):
		return
	if (k > 0.5) != (_outdoors > 0.5) or _outdoors < 0.0:
		_reach(k > 0.5)
	_outdoors = k
	_air_hour = hour
	var e := we.environment
	if not we.has_meta("dust"):
		we.set_meta("dust", e.volumetric_fog_density)
	var s := Weather.veil(town.call("sun_at", hour), weather.now.cloud, weather.now.dark)
	e.volumetric_fog_density = float(we.get_meta("dust")) * (1.0 - k)
	e.fog_enabled = k > 0.0
	e.fog_density = 0.0009 * k
	e.fog_aerial_perspective = 0.55
	e.fog_sky_affect = 0.0
	e.fog_sun_scatter = 0.08
	e.fog_height = -3.0
	e.fog_height_density = 0.004 * k
	e.fog_light_color = (s.sky as Color).lerp(s.color, 0.1)
	e.fog_light_energy = s.day * 0.95
	e.ambient_light_sky_contribution = lerpf(1.0, 0.7, k)
	e.ambient_light_color = Color(0.92, 0.81, 0.66) * float(s.day)
	e.ambient_light_energy = lerpf(1.0, lerpf(1.0, 1.3, s.day), k)
	weather.air(e, k)

func _process(dt: float) -> void:
	_air()
	if mode == Mode.TITLE:
		_title_time += dt
		var a := spot("title_camera_a", Transform3D(Basis(), Vector3(-1.4, 1.45, 3.2)))
		var b := spot("title_camera_b", Transform3D(Basis(), Vector3(-0.4, 1.6, 2.6)))
		var k := 0.0 if Settings.get_value("gameplay", "reduced_motion", false) else 0.5 - 0.5 * cos(_title_time * TAU / 46.0)
		_title_cam.global_transform = a.interpolate_with(b, k)

func _workshop(car: Dictionary) -> void:
	await _start(func() -> bool:
		Game.new_career("Free workshop", {"free": true}.merged(car))
		return true)

func _title_action(id: String, d: Dictionary) -> void:
	match id:
		"continue":
			await _start(func() -> bool: return Game.load_career(Saves.newest()))
		"new_career":
			var options: Array = [
				{"id": "wrench", "name": "Repairs", "about": "Easy: click what glows, and it comes off or goes back on. Real: you turn every bolt yourself, with the right tool. You can change this later.", "values": [["Easy", "simple"], ["Real", "manual"]], "value": Settings.get_value("gameplay", "wrench", "simple")},
				{"id": "hints", "name": "First week", "about": "Short tips while you learn the trade.", "values": [["With tips", true], ["Without", false]], "value": Settings.get_value("gameplay", "hints", true)}]
			if Settings.get_value("gameplay", "taught", false): # the first time there is no choice: without it nobody knows what to do here
				options.push_front({"id": "tutorial", "name": "Your first flip", "about": "Somebody takes you through a whole deal, step by step. You have done it before, so you may skip it.", "values": [["Show me again", true], ["Skip it", false]], "value": false})
			stack.show_screen("new_career", {"options": options})
		"workshop":
			if d.get("empty", false): # for the tests: no car and no questions
				await _workshop({})
			else:
				stack.show_screen("pick_car", Playground.page())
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
	if mode == Mode.PLAY:
		if shop:
			shop.remember()
		Game.save()
		_clear()
		await get_tree().process_frame
	if not make.call():
		if mode == Mode.PLAY:
			await title()
		await fade(false)
		Game.tell("That career could not be read.", "bad")
		return
	stack.close_all()
	get_tree().paused = false
	for n in _title_cars:
		n.queue_free()
	_title_cars.clear()
	_title_light(false)
	mode = Mode.PLAY
	player = (load(PLAYER) as PackedScene).instantiate()
	player.process_mode = Node.PROCESS_MODE_PAUSABLE
	add_child(player)
	player.place(spot("spawn_player", Transform3D(Basis(), Vector3(3.0, 0.05, -2.0))))
	player.cam.make_current()
	player.prompt_changed.connect(func(i: Dictionary) -> void: hud_call("prompt", [i]))
	player.add_child(Punch.of(self)) # goes when the player goes
	shop = Shop.new()
	shop.main = self
	shop.process_mode = Node.PROCESS_MODE_PAUSABLE
	add_child(shop)
	shop.go.connect(_go)
	if Game.extra.get("tutorial", {}).get("on", false) and Game.g.over != "broke": # then there is no car left to learn on, see Lifeline
		tutorial = Tutorial.new()
		tutorial.main = self
		add_child(tutorial)
	shop.open()
	if tutorial:
		tutorial.begin()
	if hud:
		hud.set("visible", true)
	hud_call("quiet", [false])
	Sfx.music("")
	Settings.apply_graphics()
	_where()
	hands(true)
	Game.save()
	_on_changed()
	await fade(false, 0.8)
	if tutorial == null:
		_offer_tutorial()

## Somebody who has a garage already, but was never shown how any of this works. Once.
func _offer_tutorial() -> void:
	if Game.free or Game.practice or Settings.get_value("gameplay", "taught", false) or Settings.get_value("gameplay", "offered", false):
		return
	Settings.set_value("gameplay", "offered", true)
	Settings.save()
	hands(false)
	if await stack.ask({"title": "New: your first flip, step by step", "text": "Buy, repair and sell one car with somebody at your side. It happens in a practice garage. Your own garage, your money and your cars stay as they are, and you come back to them afterwards. You also find it in the pause menu.", "yes": "Show me", "no": "Not now"}):
		await practice()
	else:
		hands(true)

## The first flip in a garage of its own that is never saved. Your own garage waits.
func practice() -> void:
	var own := Game.id
	await _start(func() -> bool:
		Game.new_career("Practice garage", {"tutorial": true, "practice": own})
		return true)

## Back from practice.
func end_practice() -> void:
	var own: String = Game.practice
	await _start(func() -> bool: return Game.load_career(own))

# ---------- going somewhere ----------

func has_town() -> bool:
	return town != null

## The car standing on Rico's lot, if the town is showing it already.
func lot_car(_l: Dictionary) -> Car:
	return null

## What the place you are in sounds like.
func _where() -> void:
	var night: bool = Game.active() and Facts.clock(Game.g) > 18.5
	Sfx.ambience("town_night" if trip and night else "town_day" if trip else "garage_night" if night else "garage_day")
	Sfx.space("outside" if trip else "garage")

func _go(where: String, d: Dictionary) -> void:
	var g := Game.g
	var r: Dictionary = SimGame.start_visit(g, d.id) if where == "visit" else SimGame.enter_auction(g)
	if not r.ok:
		Game.tell(r.why, "warn")
		hands(true)
		return
	shop.busy = true
	shop.remember()
	Game.save()
	hands(false)
	Sfx.play("door_close")
	await fade(true)
	stack.show_screen("loading", {"title": Where.address(r.listing) if where == "visit" else "The car auction", "text": SimModels.label(r.listing.car) + ", " + Facts.money(r.listing.ask) if where == "visit" else "Four cars. Look first, bid second."})
	await fade(false, 0.25)
	shop.process_mode = Node.PROCESS_MODE_DISABLED
	trip = Visit.new() if where == "visit" else AuctionDay.new()
	trip.main = self
	trip.process_mode = Node.PROCESS_MODE_PAUSABLE
	add_child(trip)
	if trip is Visit:
		shop.rico.show_all_but(r.listing.id)
		await trip.open(r.listing)
		trip.ended.connect(_home)
	else:
		await trip.open()
		trip.ended.connect(_home.bind(false))
	var ride := Ride.make(_leave)
	trip.add_child(ride)
	ride.global_transform = Where.grounded(get_world_3d(), Transform3D(Basis(Vector3.UP, 0.7), player.global_position - player.global_basis.z * -2.2 + player.global_basis.x * 1.2))
	_on_changed()
	await get_tree().create_timer(0.9).timeout
	await fade(true, 0.25)
	stack.close_all()
	player.cam.make_current()
	_where()
	await fade(false, 0.6)
	hands(true)
	if trip is Visit:
		trip.greet()
	else:
		trip.yard()

func _leave() -> void:
	if trip == null or trip.busy or refused("leave"):
		return
	hands(false)
	var text := "The ad stays in the paper. Coming back costs another %s." % Facts.hours(SimGame.VISIT_HOURS) if trip is Visit else "The auction goes on without you."
	if await stack.ask({"title": "Go back to the garage?", "text": text, "yes": "Go home", "no": "Stay"}):
		if trip is Visit:
			trip.leave()
		else:
			trip.ended.emit()
	else:
		hands(true)

func _home(bought: bool) -> void:
	if _going:
		return
	_going = true
	var l: Dictionary = trip.l if bought and trip is Visit else {}
	hands(false)
	await fade(true)
	stack.close_all()
	await shop.album.found(trip.call("all_cars")) # the ones you have just bought, where you found them
	trip.call("close")
	trip = null
	_going = false
	shop.rico.show_all_but("")
	shop.process_mode = Node.PROCESS_MODE_PAUSABLE
	shop.busy = false
	shop.place_cars()
	shop._guide()
	player.place(spot("spawn_player", Transform3D(Basis(), Vector3(3.0, 0.05, -2.0))))
	player.visible = true
	player.cam.make_current()
	hud_call("tool", [{}])
	_where()
	Game.save()
	_on_changed()
	await fade(false)
	if l:
		await _receipt(l.car)
	hands(true)

## What the car cost, where it stands now and what to do with it.
func _receipt(c: Dictionary) -> void:
	var car: Car = shop.cars.get(c.id)
	if car == null:
		return
	var paid: float = c.get("paid", 0.0)
	var where := "It is in bay %d of the garage. " % (int(c.get("slot", 0)) + 1) if c.get("status", "bay") == "bay" else "It is parked outside. "
	await stack.ask_with("slip", {"receipt": true, "title": "The %s is yours" % Facts.short_name(c), "rows": [["Paid for the car", paid], ["Getting it home", 0]],
		"before": Game.g.cash + paid, "total": paid, "after": Game.g.cash, "yes": "Get to work", "next": where + (Guide.words(Guide.after(car).say) if not (tutorial and tutorial.on) else "Follow the blue mark.")})

# ---------- play ----------

## true: the player walks. false: a screen or a camera has the mouse. `menu`: the player walks and the mouse is free, for the toolbox.
func hands(on: bool, menu := false) -> void:
	if player:
		player.menu_open = on and menu
		player.enabled = on
	Controls.mouse = Input.MOUSE_MODE_CAPTURED if on and not menu else Input.MOUSE_MODE_VISIBLE

## The first flip keeps you from what would only get in the way now, and says why.
func refused(what: String, d := {}) -> bool:
	return tutorial != null and tutorial.on and tutorial.refuses(what, d)

func _on_changed() -> void:
	if mode == Mode.PLAY and Game.active():
		hud_call("money", [Game.g.cash])
		hud_call("day", [{"day": Game.g.day, "clock": Facts.clock_text(Game.g), "hours_left": Game.hours_left(), "free": Game.free}])

func _unhandled_input(e: InputEvent) -> void:
	if e.is_action_pressed("cancel") and _may_pause():
		get_viewport().set_input_as_handled()
		pause()

func _may_pause() -> bool:
	return mode == Mode.PLAY and stack.top() == null and (player and player.enabled or trip and trip.may_pause() or trip == null and shop and shop.may_pause())

## The controller in your hands went off.
func _pad_gone(_id: int, here: bool) -> void:
	if not here and Settings.pad and _may_pause():
		pause()

func pause() -> void:
	_was_mouse = Controls.mouse
	get_tree().paused = true
	Controls.mouse = Input.MOUSE_MODE_VISIBLE
	stack.show_screen("pause", {"name": Game.title, "day": Game.g.day, "cash": Game.g.cash, "hours_left": Game.hours_left(), "day_hours": SimGame.DAY_HOURS, "saved_ago": Game.saved_ago(), "free": Game.free, "another": Game.free and trip == null,
		"can_save": trip == null and Game.practice == "", "why_not": "Nothing is saved in the practice garage" if Game.practice else "" if trip == null else "You can save when you are back at the garage",
		"tutorial": "Back to my own garage" if Game.practice else "" if Game.free or tutorial and tutorial.on else "Play the first flip again" if Settings.get_value("gameplay", "taught", false) else "Show me a first flip"})

func _on_emptied() -> void:
	if mode == Mode.PLAY and get_tree().paused:
		get_tree().paused = false
		Controls.mouse = _was_mouse

func _on_action(screen: String, id: String, d: Dictionary) -> void:
	match screen:
		"title":
			await _title_action(id, d)
		"new_career":
			if id == "start":
				for k: String in d.get("options", {}):
					if k == "tutorial": # for this garage, not a setting
						d.tutorial = d.options[k]
					else:
						Settings.set_value("gameplay", k, d.options[k])
				await _start(func() -> bool:
					Game.new_career(d.get("name", ""), d)
					return true)
			else:
				stack.close_top()
		"pick_car" when mode == Mode.TITLE:
			if id == "take":
				await _workshop({"model": d.model, "state": d.state})
			else:
				stack.close_top()
		"load_career":
			match id:
				"load":
					await _start(func() -> bool: return Game.load_career(d.id))
				"import":
					stack.refresh("load_career", {"saves": Saves.list(), "import_help": true})
				"import_paste":
					var why: String = Game.from_browser(DisplayServer.clipboard_get())
					if why:
						stack.refresh("load_career", {"saves": Saves.list(), "import_help": true, "import_note": why})
					else:
						await _start(func() -> bool: return true)
				"delete":
					Saves.remove(d.id)
					stack.refresh("load_career", {"saves": Saves.list()})
				_:
					stack.close_top()
					if mode == Mode.TITLE:
						stack.refresh("title", _title_data())
		"game_over" when id != "go_on":
			Game.close()
			await fade(true)
			stack.close_all()
			await title()
			if id in ["new_career", "load_career"]:
				await _title_action(id, {})
		"settings", "credits":
			if id == "back":
				stack.close_top()
		"handbook" when id == "again":
			stack.close_all()
			hands(true)
			if trip:
				Game.tell("Try it at home, in the garage.", "info")
			elif shop:
				shop.try_tool(d.id)
		"pause":
			match id:
				"resume", "back":
					stack.close_top()
				"settings":
					stack.show_screen("settings", {})
				"notebook":
					stack.show_screen("notebook", Facts.notebook())
				"goals":
					stack.show_screen("goals", Goals.page())
				"finances":
					stack.show_screen("finances", Facts.finances())
				"load_career":
					stack.show_screen("load_career", {"saves": Saves.list()})
				"handbook":
					stack.show_screen("handbook", Lessons.book())
				"another":
					stack.close_all()
					shop.pick_car()
				"tutorial":
					var back := Game.practice != ""
					if await stack.ask({"title": "Back to your own garage?" if back else "Play your first flip?", "text": "The practice garage is gone after that." if back else "It happens in a practice garage. Yours is saved now and stays as it is." if trip == null else "You are out looking at a car. That visit ends, and your garage is as it was when you left.", "yes": "Go back" if back else "Show me", "no": "Stay here"}):
						if back:
							await end_practice()
						else:
							await practice()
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
			if get_tree().paused and id in ["back", "close"]:
				stack.close_top()
			elif trip:
				await trip.on_screen(screen, id, d)
			elif shop:
				await shop.on_screen(screen, id, d)
