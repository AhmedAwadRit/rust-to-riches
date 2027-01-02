class_name Viewing
extends Node
## Looking cars over: at home, at a seller's, at the auction. Where you are decides what a look costs; that is what the methods in
## the middle are for. Every place gives its cars `_car_prompt` and `_car_use`, and gets the rest from here.

signal checked(car: Car, id: String, result: Dictionary)

const NEAR := 3.4
const DIAGNOSE := {"multimeter": "multimeter", "stethoscope": "stethoscope", "compression": "compression_tester", "ramps": "ramps", "scanner": "diagnostic_scanner"}

var main: Node
var eyes := LookOver.new()
var driver := Driver.new()
var magnet := Magnet.new()
var meters := Meters.new()     ## measuring by hand: multimeter, compression, stethoscope, scanner, ramps
var busy := false
var focus: Car                 ## the car a screen or a tool is about
var _look_again := 0.0

func _ready() -> void:
	add_child(eyes)
	add_child(magnet)
	add_child(meters)
	meters.hud.connect(main.hud_call)
	magnet.player = main.player
	magnet.cars = all_cars
	magnet.fell.connect(func(_c: Car, n: int) -> void: Game.tell("It fell off. There is no steel there." if n == 1 else "Off again. Somebody filled this and painted over it.", "warn" if n == 1 else "bad"))
	magnet.done.connect(_magnet_done)
	driver.did.connect(_driven)
	driver.key_turned.connect(_key_turned)
	driver.prompt.connect(func(d: Dictionary) -> void: main.hud_call("prompt", [d]))
	Game.used_thing.connect(_used)

func _exit_tree() -> void:
	if driver.active:
		driver.leave()
	if not driver.is_inside_tree():
		driver.queue_free()

# ---------- what a place decides ----------

func all_cars() -> Array:
	return []

## The rules' answer to a check.
func ask_rules(_car: Car, _id: String) -> Dictionary:
	return {"ok": false, "why": ""}

## What it costs, in words.
func cost(_car: Car, _id: String) -> String:
	return ""

## Why not now, or "".
func refusal(_car: Car, _id: String) -> String:
	return ""

## What the car itself cannot do right now, however often you have looked.
func unable(_car: Car, _id: String) -> String:
	return ""

func may_test_drive(_car: Car) -> bool:
	return false

func clipboard_options(_car: Car) -> Dictionary:
	return {}

func _used(_n: Node, _player: Node) -> void:
	pass

func on_screen(screen: String, id: String, d: Dictionary) -> void:
	match [screen, id]:
		["toolbox", "pick"]:
			back_to_hands()
			await pick(d.id)
		_:
			if id in ["back", "close"]:
				back_to_hands()

func may_pause() -> bool:
	return driver.active

func remember() -> void:
	pass

# ---------- reaching for a car ----------

func _car_prompt(car: Car, zone: String) -> Dictionary:
	var k: Dictionary = car.car.known
	var name_ := "the %s" % Facts.short_name(car.car)
	match zone:
		"engine":
			return _check_prompt(car, "hood", "Look over", "the engine")
		"under":
			return _check_prompt(car, "under", "Look", "underneath")
		"cabin":
			if not k.checks.has("cabin"):
				return _check_prompt(car, "cabin", "Sit in", name_)
			return {"verb": "Get in", "name": name_, "detail": "" if may_test_drive(car) else "The key is in it"}
	if zone.begins_with("wheel_"):
		return _check_prompt(car, "wheels", "Check", "the wheels")
	if not k.checks.has("panels"):
		return _check_prompt(car, "panels", "Walk round", name_)
	return {"verb": "What you know about", "name": name_}

func _check_prompt(car: Car, id: String, verb: String, name_: String) -> Dictionary:
	if car.car.known.checks.has(id):
		return {"verb": verb, "name": name_, "detail": "Again. You have been over it."}
	return {"verb": verb, "name": name_, "detail": cost(car, id), "blocked": refusal(car, id)}

func _car_use(car: Car, zone: String) -> void:
	if busy:
		return
	focus = car
	match zone:
		"engine": await check(car, "hood")
		"under": await check(car, "under")
		"cabin":
			if car.car.known.checks.has("cabin"):
				await sit(car)
			else:
				await check(car, "cabin")
		_:
			if zone.begins_with("wheel_"):
				await check(car, "wheels")
			elif car.car.known.checks.has("panels"):
				clipboard(car)
			else:
				await check(car, "panels")

## Look at something. The second time is free: nothing new turns up.
## `stay`: there is more to look at, so the eyes go on from where they are.
func check(car: Car, id: String, stay := false) -> void:
	if busy:
		return
	var again: bool = car.car.known.checks.has(id)
	var why := unable(car, id) if again else refusal(car, id)
	if why == "" and id in Meters.KINDS:
		why = meters.refusal(id, car)
	if why:
		Game.tell(why, "warn")
		return
	busy = true
	focus = car
	_free_the_hands()
	main.hands(false)
	Controls.mouse = Input.MOUSE_MODE_CAPTURED
	if id in Meters.KINDS:
		# You measure it yourself. Put away too early, and you know nothing and have lost nothing.
		if await meters.run(id, car, main.player.cam) and not again:
			await _tell(car, id, ask_rules(car, id))
		await meters.done(main.player.cam)
	else:
		eyes.people = bystanders()
		await eyes.run(car, id, eyes.camera if eyes.camera.current else main.player.cam)
		if not again:
			await _tell(car, id, ask_rules(car, id))
		if stay and not eyes.enough:
			if car.engine_on:
				car.stop_engine()
			busy = false
			return
		await eyes.done(main.player.cam)
	if car.engine_on and not driver.active:
		car.stop_engine()
	Game.soon()
	busy = false
	main.hands(true)

## One press of the hint key: every look that is still to come, one after the other. A click hurries one along, Escape ends it. `next`: what the guide says now.
## True when nothing is left to look at.
func look_on(car: Car, next: Callable) -> bool:
	var n: Dictionary = next.call()
	var of: int = maxi(1, Guide.LOOKS.filter(func(id: String) -> bool: return not car.car.known.checks.has(id)).size())
	var i := 0
	eyes.enough = false
	begin_step()
	while n.get("do", "") in ["check", "try"] and not SimFaults.CHECKS[n.check].get("drive", false) and not n.check in Meters.KINDS:
		i += 1
		main.hud_call("objective", [{"title": "Looking it over", "step": i, "of": maxi(of, i), "text": Guide.CHECK_SAY[n.check] % Facts.short_name(car.car), "part": (i - 1.0) / maxi(of, i)}])
		await check(car, n.check, true)
		if not is_instance_valid(car) or not is_inside_tree():
			return false
		if eyes.enough or not car.car.known.checks.has(n.check): # enough for now, or it cannot be done and has been said so
			break
		n = next.call()
	main.hud_call("objective", [{}])
	if eyes.camera.current:
		busy = true
		await eyes.done(main.player.cam)
		Game.soon()
		busy = false
		main.hands(true)
	return not n.get("do", "") in ["check", "try"]

## Who stands around here.
func bystanders() -> Array:
	return []

## Before the hands take something else: whatever they hold is put away.
func _free_the_hands() -> void:
	pass

func _tell(car: Car, id: String, r: Dictionary) -> void:
	if not r.get("ok", false):
		Game.tell(r.get("why", ""), "warn")
		return
	await findings(r)
	for line: Array in Facts.learned(Game.g, car.car, r.get("learned", [])):
		Game.tell(line[0], line[1])
	_after_check(car)
	checked.emit(car, id, r)

## Say what was found, one thing at a time.
func findings(r: Dictionary) -> void:
	for line: Array in Facts.findings(r):
		Game.tell(line[0], line[1])
		_sound("ui_notify" if line[1] in ["bad", "warn"] else "ui_confirm")
		await get_tree().create_timer(0.3).timeout

# ---------- the driver's seat ----------

func sit(car: Car) -> void:
	busy = true
	focus = car
	var home := car.global_transform
	main.hands(false)
	Controls.mouse = Input.MOUSE_MODE_CAPTURED
	await main.fade(true, 0.16)
	car.shut_all(true) # nobody drives with the hood up
	main.player.visible = false
	main.player.process_mode = Node.PROCESS_MODE_DISABLED
	driver.may_drive = may_test_drive(car)
	_drive_note(car)
	driver.enter(car)
	main.player.hands.to(driver.camera, driver)
	main.player.hands.steer(car.find("part_steering_wheel"), driver.wheel_axis(), driver.camera.global_position)
	await main.rehearse()
	main.fade(false, 0.3)
	if driver.active and Settings.get_value("gameplay", "hints", true):
		main.hud_call("keys", [SeatControls.keys(car)])
	busy = false
	if driver.active: # or somebody was out again before the picture came back
		await driver.left
	if not car.is_inside_tree(): # the game ends while somebody sits in it
		return
	busy = true
	main.hud_call("keys", [])
	main.hud_call("checklist", [[], ""])
	car.park(true)
	car.stop_engine()
	car.set_lights(false)
	if car.global_position.distance_to(home.origin) > 2.5:
		await main.fade(true, 0.35)
		car.global_transform = home
		car.reset_physics_interpolation()
		_after_drive(car)
		await get_tree().create_timer(0.25).timeout
		main.fade(false, 0.5)
	car.set_open("door_l", true)
	main.player.process_mode = Node.PROCESS_MODE_PAUSABLE
	main.player.place(driver.beside())
	main.player.visible = true
	main.player.cam.make_current()
	main.player.hands.to(main.player.cam)
	# Out of the car for good, or you would go with it when it is sold.
	if driver.get_parent():
		driver.get_parent().remove_child(driver)
	Game.soon()
	busy = false
	main.hands(true)

func _after_drive(_car: Car) -> void:
	pass

var _drove_from := Vector3.ZERO
var _driving := false ## the box at the top left says what to do on the road

## What to do next on the road, in the same place as the next step of a repair.
func _guide_drive() -> void:
	var on: bool = driver.active and driver.may_drive and _leads() and not (main.tutorial and main.tutorial.on)
	if not on:
		if _driving:
			_driving = false
			main.hud_call("objective", [{}])
		return
	if not _driving:
		_drove_from = driver.car.global_position
	var n := Guide.drive(driver, driver.car.global_position.distance_to(_drove_from) < 9.0)
	if n:
		_driving = true
		var list := _drive_list(driver.car)
		var done: int = list.filter(func(x: Dictionary) -> bool: return x.done).size()
		main.hud_call("objective", [{"title": "Test drive", "step": mini(done + 1, list.size()), "of": list.size(), "text": n.say, "how": Guide.words(n.how), "part": clampf((done + n.get("part", 0.0)) / maxf(list.size(), 1.0), 0.0, 1.0)}])

func _drive_list(car: Car) -> Array:
	var out: Array = []
	for id: String in SimFaults.CHECKS:
		var c: Dictionary = SimFaults.CHECKS[id]
		if c.get("drive", false):
			out.append({"text": c.name, "done": car.car.known.checks.has(id), "how": c.hint})
	return out

## You put the car through something. If you have not noticed what it shows yet, you do now.
func _key_turned(_on: bool) -> void:
	if driver.car:
		main.hud_call("keys_again", [SeatControls.keys(driver.car)])

func _driven(id: String) -> void:
	var car := driver.car
	if car.car.known.checks.has(id):
		return
	var why := refusal(car, id)
	if why:
		Game.tell(why, "warn")
		return
	await _tell(car, id, ask_rules(car, id))
	_drive_note(car)
	Game.soon()

## What to try out on the road. In your first flip there is one thing to do, and it is not this.
func _drive_note(car: Car) -> void:
	main.hud_call("checklist", [_drive_list(car), "Test drive"] if driver.may_drive and not _leads() and not (main.tutorial and main.tutorial.on) else [[], ""])

## One thing after the other on the road, instead of a list of five.
func _leads() -> bool:
	return Guide.simple() and Settings.get_value("gameplay", "hints", true)

## The engine has been running long enough to hear it, and you are looking out of the back window.
func _process(_dt: float) -> void:
	_look_again -= _dt
	if _look_again <= 0.0:
		_look_again = 0.2
		if main.stack.top() == null:
			main.hud_call("keys", [Legend.now(self)])
		_guide_drive()
	var h: MyHands = main.player.hands
	if h.tool != in_hand():
		h.hold(in_hand())
	if driver.active and driver.car.engine_on and not driver.car.car.known.checks.has("start") and not driver.has_meta("listening"):
		driver.set_meta("listening", true)
		var car := driver.car
		await get_tree().create_timer(3.2).timeout
		driver.remove_meta("listening")
		if driver.active and driver.car == car and car.engine_on and not car.car.known.checks.has("start"):
			var why := refusal(car, "start")
			if why == "":
				await _tell(car, "start", ask_rules(car, "start"))
				Game.soon()

# ---------- tools ----------

func nearest() -> Car:
	var best: Car
	var far := NEAR
	for c: Car in all_cars():
		var d: float = c.global_position.distance_to(main.player.global_position)
		if d < far:
			best = c
			far = d
	return best

func tools() -> Array:
	var out: Array = [{"id": "hand", "name": "Bare hands", "about": "Free, and always where you left them."}, {"id": "magnet", "name": "Fridge magnet", "icon": "magnet", "about": SimFaults.TOOLS.magnet.note}]
	for id: String in SimFaults.CHECKS:
		var c: Dictionary = SimFaults.CHECKS[id]
		if c.has("tool") and Game.g.tools.has(c.tool):
			out.append({"id": "check:" + id, "name": SimFaults.TOOLS[c.tool].name, "icon": DIAGNOSE.get(id, id), "about": c.hint})
	return out

## Your feet stay free while you choose.
func open_tools() -> void:
	show_tools({"title": "Toolbox", "tools": tools(), "current": "magnet" if magnet.on else "hand"})

func show_tools(d: Dictionary) -> void:
	if main.refused("tools"):
		return
	if main.tutorial:
		d = main.tutorial.pick_tools(d)
	main.hands(true, true)
	main.stack.show_screen("toolbox", d)

func pick(id: String) -> void:
	magnet.on = false
	main.hud_call("tool", [{}])
	if id == "magnet":
		take_magnet()
	elif id.begins_with("check:"):
		var c := nearest()
		if c == null:
			Game.tell("Stand next to a car first.", "warn")
		else:
			await check(c, id.trim_prefix("check:"))

## The tool you carry, by the names in MyHands.TOOL.
func in_hand() -> String:
	return "magnet" if magnet.on else ""

func take_magnet() -> void:
	magnet.on = true
	main.hud_call("tool", [{"id": "magnet", "name": "Fridge magnet", "note": "Hold it on the paint and move along the car"}])

func _magnet_done(car: Car) -> void:
	magnet.on = false
	main.hud_call("tool", [{}])
	var hid: float = car.car.body.metrics.hidden
	Game.tell("There is rust under this paint. Now you can say so." if hid > 0.012 else "Steel all the way round. This paint is honest.", "bad" if hid > 0.012 else "good")
	Game.soon()

# ---------- things worth knowing, once ----------

func tip(id: String, text: String) -> void:
	var g := Game.g
	if main.tutorial and main.tutorial.on: # one voice at a time. They come later, when nobody else is talking
		return
	if g.tips.get(id) or not Settings.get_value("gameplay", "hints", true):
		return
	g.tips[id] = 1
	main.hud_call("toast", [text, "note", 11.0])

## What to press for an action, in the player's own layout.
static func key(action: String) -> String:
	return Controls.words(action, Settings.pad)

func _after_check(car: Car) -> void:
	if car.car.known.proven.any(func(f: String) -> bool: return not SimFaults.FAULTS[f].benign):
		tip("pink", "What is marked red is proof. When you talk money, they cannot wave it away.")
	elif not SimCar.suspicions(car.car).is_empty():
		tip("yellow", "What is marked orange is a suspicion: one sign with more than one possible cause. Looking somewhere else can settle it.")

# ---------- screens ----------

func clipboard(car: Car) -> void:
	focus = car
	var o := clipboard_options(car)
	o.may_drive = may_test_drive(car)
	var d := Facts.clipboard(car.car, o)
	d.sell_next = d.mine and Guide.after(car).get("do", "") == "sell" # the button that is lit says the same as the hint
	_show("clipboard", d)

func _show(screen: String, data: Dictionary) -> void:
	main.hands(false)
	if main.stack.find_screen(screen):
		main.stack.refresh(screen, data)
	else:
		main.stack.show_screen(screen, data)

## Close whatever is open and give the player their hands back.
func back_to_hands() -> void:
	if main.stack.top():
		main.stack.close_top()
	if main.stack.top() == null and not busy:
		main.hands(true)

## The hint key while you walk: what comes next, and where.
func hint() -> void:
	pass

## The step that was told begins. What was said and shown about it has done its work.
func begin_step(say := "") -> void:
	_pointing = 0
	main.hud_call("pointer", [{}])
	main.hud_call("hush", [])
	if say:
		Game.tell(say, "note")

## Says a step of the guide and points at the place for a few seconds.
func show_hint(n: Dictionary, at := Vector3.INF) -> void:
	if n.is_empty():
		return
	var how: String = n.get("how", "")
	main.hud_call("toast", [Guide.words(n.say + (" " + how if how else "")), "note", 9.0])
	_sound("ui_move")
	if at.is_finite():
		main.hud_call("pointer", [{"world": at, "text": n.get("spot", "Here"), "color": "green", "far": true}])
		_pointing = Time.get_ticks_msec()
		var mine := _pointing
		await get_tree().create_timer(7.0).timeout
		if _pointing == mine and not (main.tutorial and main.tutorial.on):
			main.hud_call("pointer", [{}])

var _pointing := 0

func _unhandled_input(e: InputEvent) -> void:
	if busy or not main.player or not main.player.enabled or main.stack.top():
		return
	if e.is_action_pressed("tool_wheel"):
		get_viewport().set_input_as_handled()
		open_tools()
	elif e.is_action_pressed("next_job"):
		get_viewport().set_input_as_handled()
		if main.tutorial and main.tutorial.on:
			main.tutorial.again()
		else:
			hint()
	elif e.is_action_pressed("notebook"):
		get_viewport().set_input_as_handled()
		var c := nearest()
		if c:
			clipboard(c)
		else:
			_show("notebook", Facts.notebook())

func _sound(id: String) -> void:
	Sfx.play(id)
