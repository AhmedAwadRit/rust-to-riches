class_name Shop
extends Node
## A day at the garage: your cars in their bays and on the row outside, and what happens when you touch things.

const ROW := [Vector3(12.0, 0, 4.0), Vector3(15.0, 0, 4.0), Vector3(18.0, 0, 4.0), Vector3(21.0, 0, 4.0)]

var main: Node
var cars := {}                 ## id: Car
var eyes := LookOver.new()
var repair := Repair.new()
var bodywork := Bodywork.new()
var driver := Driver.new()
var busy := false
var focus: Car                 ## the car a screen is about

func open() -> void:
	add_child(eyes)
	add_child(repair)
	add_child(bodywork)
	bodywork.player = main.player
	bodywork.cars = func() -> Array: return cars.values()
	Game.used_thing.connect(_used)
	repair.finished.connect(_back_to_hands)
	repair.found.connect(findings)
	repair.cured.connect(func(f: String, _p: String) -> void: Game.tell("%s: done. Check it again to be sure." % SimFaults.FAULTS[f].part, "good"))
	repair.work.hover_changed.connect(func(i: Dictionary) -> void: main.hud_call("work_hover", [i]))
	repair.work.tool_changed.connect(func(i: Dictionary) -> void: main.hud_call("tool", [i]))
	repair.work.turning.connect(func(i: Dictionary) -> void: main.hud_call("fastener", [i]))
	place_cars()

func may_pause() -> bool:
	return driver.active

func remember() -> void:
	for c: Car in cars.values():
		c.remember()

# ---------- cars ----------

func slot() -> int:
	var used: Array = Game.g.cars.map(func(c: Dictionary) -> int: return int(c.get("slot", -1)))
	var i := 0
	while i in used:
		i += 1
	return i

func home_of(c: Dictionary) -> Transform3D:
	if c.get("slot") == null:
		c.slot = slot()
	if c.get("status", "bay") == "sale":
		return Transform3D(Basis(Vector3.UP, PI), ROW[int(c.slot) % ROW.size()])
	return main.spot("bay_%d" % (int(c.slot) % 3 + 1), Transform3D(Basis(Vector3.UP, PI), Vector3(-4.4 + (int(c.slot) % 3) * 4.4, 0, -4.6)))

func place_cars() -> void:
	var g := Game.g
	var have := {}
	for c: Dictionary in g.cars:
		have[c.id] = true
		if not cars.has(c.id):
			cars[c.id] = _bring(c)
		var n: Car = cars[c.id]
		n.park(true)
		n.global_transform = home_of(c)
		n.reset_physics_interpolation()
	for id: String in cars.keys():
		if not have.has(id):
			cars[id].queue_free()
			cars.erase(id)

func _bring(c: Dictionary) -> Car:
	var n := Car.make(c, Game.extra_of(c))
	n.process_mode = Node.PROCESS_MODE_PAUSABLE
	main.add_child(n)
	n.ask = _car_prompt
	n.act = _car_use
	if c.body.get("map") == null:
		c.body.metrics = n.surface.measure()
		c.body.map = "native"
	return n

func _car_prompt(car: Car, zone: String) -> Dictionary:
	match zone:
		"engine":
			return {"verb": "Work on", "name": "the engine"}
		"under":
			return {"verb": "Look", "name": "underneath"}
		"cabin":
			return {"verb": "Get in", "name": "the %s" % SimModels.MODELS[car.car.model].name}
	if zone.begins_with("wheel_"):
		return {"verb": "Check", "name": "the wheels"}
	return {"verb": "What you know about", "name": "the %s" % SimModels.MODELS[car.car.model].name}

func _car_use(car: Car, zone: String) -> void:
	if busy:
		return
	focus = car
	match zone:
		"engine":
			main.hands(false)
			repair.begin(car, main.player)
		"under":
			await check(car, "ramps" if Game.g.tools.has("ramps") else "under")
		"cabin":
			sit(car)
		_:
			if zone.begins_with("wheel_"):
				await check(car, "wheels")
			else:
				main.stack.show_screen("clipboard", Facts.clipboard(car.car, {"mine": true}))
				main.hands(false)

func check(car: Car, id: String) -> void:
	busy = true
	main.hands(false)
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	await eyes.run(car, id, main.player.cam)
	var r: Dictionary = SimGame.check_own(Game.g, car.car, id)
	if Game.free:
		Game.g.used = 0
	if r.ok:
		await findings(r)
	else:
		Game.tell(r.why, "warn")
	await eyes.done(main.player.cam)
	if car.engine_on and id != "start":
		car.stop_engine()
	Game.soon()
	busy = false
	main.hands(true)

## Say what was found, one thing at a time.
func findings(r: Dictionary) -> void:
	for line: Array in Facts.findings(r):
		Game.tell(line[0], line[1])
		await get_tree().create_timer(0.55).timeout

func sit(car: Car) -> void:
	main.hands(false)
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	car.set_open("door_l", false)
	main.player.visible = false
	driver.may_drive = false
	driver.enter(car)
	await driver.left
	car.set_open("door_l", true)
	main.player.place(driver.beside())
	main.player.visible = true
	main.player.cam.make_current()
	main.hands(true)

func _back_to_hands() -> void:
	main.player.cam.make_current()
	main.hud_call("tool", [{}])
	main.hud_call("fastener", [{}])
	main.hands(true)

# ---------- things in the garage ----------

func _used(n: Node, _player: Node) -> void:
	if busy:
		return
	var kind: String = n.get_meta("kind", "")
	match kind:
		"computer":
			_show("computer", Facts.computer())
		"notebook", "key_board":
			_show("notebook", Facts.notebook())
		"calendar":
			Game.tell("Day %d. %s" % [Game.g.day, Facts.rent_line()], "info")
		"personnel_door", "bed":
			await end_day()
		_:
			if garage_can(n):
				return
			Game.tell(String(n.get_meta("label", "Nothing to do here.")), "info")

func garage_can(n: Node) -> bool:
	if main.garage.has_method("use"):
		return main.garage.call("use", n) != false
	return false

func _show(screen: String, data: Dictionary) -> void:
	main.hands(false)
	main.stack.show_screen(screen, data)

func on_screen(_screen: String, id: String, _d: Dictionary) -> void:
	if id in ["back", "close"]:
		main.stack.close_top()
		if main.stack.top() == null:
			main.hands(true)

func end_day() -> void:
	busy = true
	main.hands(false)
	await main.fade(true)
	remember()
	var report: Dictionary = SimGame.end_day(Game.g, func(car: Dictionary, chance: Variant) -> Variant:
		var n: Car = cars.get(car.id)
		if n == null:
			return null
		n.surface.night(Game.g.day, chance)
		return n.surface.measure())
	place_cars()
	Game.save()
	for line: Array in Facts.morning(report):
		Game.tell(line[0], line[1])
	main.player.place(main.spot("spawn_player", main.player.global_transform))
	await main.fade(false)
	busy = false
	main.hands(true)
