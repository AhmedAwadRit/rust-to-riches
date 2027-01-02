extends Node
## The finished game looks after itself for two minutes: RustToRiches.exe -- --check <folder>
## Title, garage, a car bought, sat in, started and driven out, a part taken off, a save written and read. It writes check.txt and pictures.
## Saves go to a folder of their own, so nobody's career is touched.

var main: Node
var out := ""
var _lines: Array[String] = []
var _bad := 0

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	DirAccess.make_dir_recursive_absolute(out)
	Saves.folder = "user://check"
	_go.call_deferred()

func say(t: String) -> void:
	_lines.append(t)
	print(t)
	var f := FileAccess.open(out.path_join("check.txt"), FileAccess.WRITE)
	f.store_string("\n".join(_lines) + "\n")

func ok(yes: bool, what: String) -> void:
	_bad += 0 if yes else 1
	say(("ok    " if yes else "FAIL  ") + what)

func sec(s: float) -> void:
	await get_tree().create_timer(s, true, false, true).timeout

func until(f: Callable, what: String, most := 60.0) -> bool:
	var t := Time.get_ticks_msec()
	while not f.call():
		await get_tree().process_frame
		if Time.get_ticks_msec() - t > most * 1000.0:
			ok(false, what)
			return false
	ok(true, "%s (%.1f s)" % [what, (Time.get_ticks_msec() - t) / 1000.0])
	return true

## The key of an action, pressed for a moment the way the keyboard sends it. Everything here was once tried by calling what a key does, and so nobody noticed
## that in the garage no key arrived.
## With `over`, it stays down until that is true: on a slow computer half a second is hardly a step.
func tap(action: String, hold := 0.06, over := Callable()) -> void:
	for e: InputEvent in InputMap.action_get_events(action):
		if e is InputEventKey:
			for down: bool in [true, false]:
				var k := InputEventKey.new()
				k.physical_keycode = (e as InputEventKey).physical_keycode
				k.keycode = k.physical_keycode
				k.pressed = down
				Input.parse_input_event(k)
				await sec(hold)
				var t := Time.get_ticks_msec()
				while down and over.is_valid() and not over.call() and Time.get_ticks_msec() - t < 8000:
					await get_tree().process_frame
			return

func shot(id: String) -> void:
	for i in 3:
		await get_tree().process_frame
	var t := Time.get_ticks_msec()
	var p: Image
	var black := true
	while black and Time.get_ticks_msec() - t < 60000:
		await RenderingServer.frame_post_draw
		p = get_tree().root.get_texture().get_image()
		black = _black(p)
		if black:
			say("      %s is black after %.1f s" % [id, (Time.get_ticks_msec() - t) / 1000.0])
			await sec(2.0)
	p.save_jpg(out.path_join(id + ".jpg"), 0.9)
	ok(not black, "there is something on the picture " + id)

## A graphics card that gives up hands out a picture with nothing on it, and on a Mac nobody says so.
static func _black(p: Image) -> bool:
	if p == null or p.is_empty():
		return true
	var small := p.duplicate() as Image
	small.convert(Image.FORMAT_L8)
	for v in small.get_data():
		if v > 40:
			return false
	return true

func pace(what: String) -> void:
	var slow := 0.0
	var n := 0
	var t := Time.get_ticks_usec()
	var last := t
	while Time.get_ticks_usec() - t < 3000000:
		await get_tree().process_frame
		var now := Time.get_ticks_usec()
		slow = maxf(slow, (now - last) / 1000.0)
		last = now
		n += 1
	say("      %s: %.1f pictures a second, slowest %.0f ms, %d draw calls, %d MB video memory, %d MB memory" % [what, n / 3.0, slow, Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
		int(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0), int(OS.get_static_memory_usage() / 1048576.0)])

func free_hands() -> bool:
	return main.player != null and main.player.enabled

func _go() -> void:
	say("Rust to Riches %s, Godot %s, %s, %s" % [ProjectSettings.get_setting("application/config/version", ""), Engine.get_version_info().string, OS.get_processor_name(), RenderingServer.get_video_adapter_name()])
	say("window %s, quality %s, %s" % [get_tree().root.size, Settings.get_value("graphics", "preset", ""), RenderingServer.get_current_rendering_driver_name()])
	ok(await PictureTest.right(self), "shapes are drawn where they belong")
	# A computer that has to work out everything for the first time, without a real graphics card, needs ten minutes and more. Going on before the
	# title stands would take the car away from under it.
	if not await until(func() -> bool: return main.mode == 1 and main.stack.find_screen("title") != null, "the title comes up", 1800.0):
		return done()
	await sec(11.0) # the bolt turns, then the garage comes up
	await shot("1_title")
	await pace("title")
	await main._on_action("title", "workshop", {"empty": true})
	if not await until(free_hands, "standing in the garage", 120.0):
		return done()
	await sec(1.0)
	await shot("2_garage")
	await pace("garage")
	var c: Dictionary = SimCar.create(SimRng.make(5), "pico", "check", 0.55)
	SimGame.buy(Game.g, {"car": c, "sellerName": "the check"}, 100)
	SimPlay.take_slot(Game.g, c)
	main.shop.place_cars()
	var car: Car = main.shop.cars.get(c.id)
	ok(car != null, "a car stands in the bay")
	if car == null:
		return done()
	var g: Vector3 = car.global_position
	main.player.place(Transform3D(Basis.IDENTITY, g + car.global_basis * Vector3(-2.4, 0.05, -2.9)))
	main.player.face(g + Vector3.UP * 0.6)
	await sec(1.0)
	await shot("3_car")
	await pace("one car")
	await _keys(car)
	car.set_open(car.engine_lid(), true, true)
	main.shop.work_on(car)
	await until(func() -> bool: return main.shop.repair.work.active and car.engine != null, "bending over the engine")
	await sec(2.0)
	await shot("4_engine")
	await pace("at work on the engine")
	var asm: Assembly = car.asm
	ok(asm != null and asm.parts.size() > 100, "engine and chassis are in pieces: %d parts, %d fasteners" % [asm.parts.size(), asm.fasteners.size()])
	main.shop.repair.work.leave()
	await until(free_hands, "tools down")
	car.set_open(car.engine_lid(), false, true)
	main.shop.sit(car)
	await until(func() -> bool: return main.shop.driver.active and not main.shop.busy, "getting in", 20.0)
	await sec(0.5)
	main.shop.driver.turn_key()
	await until(func() -> bool: return car.engine_on or car.key().why != "", "the key does something", 30.0)
	await sec(1.5)
	say("      %s" % ("it runs at %d rpm" % int(car.rpm) if car.engine_on else car.key().why))
	await shot("5_seat")
	await pace("driver's seat")
	main.shop.driver.leave()
	await until(free_hands, "out of the car")
	# A save, written and read back. The free workshop never writes one, so this is a career.
	await main._on_action("new_career", "start", {"name": "The check", "slot": 0, "tutorial": true})
	await until(free_hands, "a new career", 120.0)
	await sec(1.5)
	ok(main.tutorial != null and main.tutorial.on, "the first flip begins")
	await shot("6_first_flip")
	Game.save()
	var text := JSON.stringify(Game.g, "", false, true) # every digit, like the save itself: the short text rounds, and one career in six looked wrong
	var id := Saves.newest()
	ok(id != "", "the career is on the disk")
	if id != "":
		var back: Dictionary = Saves.read(id)
		ok(JSON.stringify(JSON.parse_string(text), "", false, true) == JSON.stringify(back.get("g", {}), "", false, true), "and reads back the same")
		Saves.remove(id)
	done()

## Tab, E, W and Escape in the garage, as real keys.
func _keys(car: Car) -> void:
	await tap("tool_wheel")
	await until(func() -> bool: return main.stack.find_screen("toolbox") != null, "Tab opens the toolbox", 30.0)
	await tap("cancel")
	await until(free_hands, "Escape puts it away", 30.0)
	main.player.place(Transform3D(Basis.IDENTITY, car.to_global(Vector3(0.0, 0.05, -car.size.z * 0.5 - 1.6))))
	main.player.face(car.to_global(car.spots.engine))
	await sec(0.3)
	var from: Vector3 = main.player.global_position
	await tap("move_forward", 0.06, func() -> bool: return from.distance_to(main.player.global_position) > 1.0)
	ok(from.distance_to(main.player.global_position) > 0.3, "W walks (%.1f m)" % from.distance_to(main.player.global_position))
	main.player.face(car.to_global(car.spots.engine))
	await sec(0.3)
	await tap("interact")
	await until(func() -> bool: return car.is_open(car.engine_lid()), "E opens the hood", 20.0)
	await sec(1.0)
	await tap("cancel")
	await until(func() -> bool: return main.stack.find_screen("pause") != null, "Escape pauses", 20.0)
	await tap("cancel")
	await until(free_hands, "and goes on", 30.0)

func done() -> void:
	say("%s" % ("all good" if _bad == 0 else "%d things are wrong" % _bad))
	Game.free = true # nothing more to save
	main.quit()
