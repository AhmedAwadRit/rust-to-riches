class_name Customers
extends Node
## People who come to you: buyers standing by the row, and whoever ordered a car and wants to see it before they pay.

signal sold(summary: Dictionary)
signal finished                        ## the talk is over, whatever came of it

## Where they go to look at each thing, and what it looks like when they do.
const LOOK := {
	"engine": ["engine", "Under the hood"], "gears": ["cabin", "Working the clutch"], "brakes": ["wheel_fl", "Looking at the brakes"], "ride": ["wheel_rl", "Leaning on every corner"], "electric": ["cabin", "Trying every switch"],
	"cabin": ["cabin", "Feeling the carpet"], "exhaust": ["exhaust", "Listening to the exhaust"], "frame": ["under", "Lying on the ground, looking up"], "looks": ["body", "Standing ten feet back"], "paint": ["body", "Sliding a magnet along the doors"],
	"miles": ["cabin", "Reading the service book"]}
const HI := ["Is this the one?", "I came about the car.", "Mind if I look around it?"]

var main: Node
var shop: Shop
var people := {}                       ## visit id: person
var talk := Bargain.new()
var _visit := {}
var _car: Car
var _camera := Camera3D.new()

func _ready() -> void:
	talk.main = main
	add_child(talk)
	add_child(_camera)
	_camera.fov = 50.0
	talk.over.connect(_talked)

## Everybody who came this morning, next to the car they came for.
func arrive() -> void:
	for p: Node in people.values():
		p.queue_free()
	people.clear()
	var beside := {}
	for v: Dictionary in Game.g.visits:
		var c: Car = shop.cars.get(v.carId)
		if c == null:
			continue
		var n: int = beside.get(v.carId, 0)
		beside[v.carId] = n + 1
		var p := StandIn.somebody(v.name, SimPeople.BUYERS[v.buyer].look)
		main.add_child(p)
		p.global_position = _ground(c.to_global(Vector3(-c.size.x * 0.5 - 0.7 - n * 0.35, 0, -c.size.z * 0.5 + 0.4 - n * 0.9)))
		p.call("look_at_point", c.global_position + Vector3.UP * 0.7)
		p.call("pose", ["thinking", "hips", "crossed"][n % 3])
		Interact.mark(p, "person", v.name, "Talk to")
		p.set_meta("ask", func(_q: Node) -> Dictionary: return {"detail": "%s. It takes an hour" % SimPeople.BUYERS[v.buyer].title, "blocked": "" if Game.hours_left() >= SimGame.BUYER_HOURS else "Too late in the day"})
		p.set_meta("act", meet.bind(v.id))
		people[v.id] = p

func _ground(p: Vector3) -> Vector3:
	return Where.grounded(main.get_world_3d(), Transform3D(Basis.IDENTITY, p)).origin

# ---------- somebody who wants to buy ----------

func meet(id: String) -> void:
	if shop.busy or talk.active:
		return
	var who: Node3D = people.get(id)
	var r: Dictionary = SimGame.start_buyer(Game.g, id)
	if not r.ok:
		Game.tell(r.why, "warn")
		return
	shop.busy = true
	Game.soon()
	_visit = r.visit
	_car = shop.cars[_visit.carId]
	people.erase(id)
	main.hands(false)
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	who.set_meta("kind", "")
	main.hud_call("say", [_visit.name, HI[int(_visit.price) % HI.size()], 2.2])
	await walk_round(who, _visit.findings.map(func(f: Dictionary) -> Dictionary: return {"at": _place_of(f), "text": "", "hit": true}))
	await _come_over(who)
	shop.busy = false
	talk.open(SimPlay.open_sell(Game.g, _visit), _car, who)

static func _place_of(f: Dictionary) -> String:
	if f.fault == "hidden":
		return "body"
	return {"engine": "engine", "drive": "cabin", "electric": "cabin", "cabin": "cabin", "brakes": "wheel_fl", "chassis": "under", "suspension": "wheel_rl", "exhaust": "exhaust"}.get(SimFaults.FAULTS.get(f.fault, {}).get("sys", ""), "body")

func _come_over(who: Node3D) -> void:
	var p: Vector3 = main.player.global_position
	var d := who.global_position - p
	d.y = 0
	if d.length() > 2.2:
		await who.call("walk_to", _ground(p + d.normalized() * 1.7))
	main.player.face(who.call("head_point"))
	who.call("look_at_point", main.player.cam.global_position)
	await get_tree().create_timer(0.35).timeout

## They look at the car, one place after another. `hit`: they found something there.
func walk_round(who: Node3D, stops: Array) -> void:
	var from: Transform3D = main.player.cam.global_transform
	var away: Vector3 = (_car.global_position - from.origin)
	away.y = 0.0
	var eye := _car.global_position - away.normalized() * maxf(5.2, _car.size.z + 1.4) + Vector3.UP * 1.75
	_camera.global_transform = Transform3D(Basis.looking_at(_car.global_position + Vector3.UP * 0.6 - eye), eye)
	_camera.make_current()
	if stops.is_empty():
		stops = [{"at": "body", "text": "", "hit": false}]
	for s: Dictionary in stops:
		var at := _beside(s.at)
		await who.call("walk_to", _ground(at))
		who.call("look_at_point", _car.to_global(_car.spots.get(s.at, Vector3(0, 0.8, 0))))
		who.call("pose", "crouch" if s.at in ["under", "exhaust", "wheel_fl", "wheel_rl"] else "thinking")
		if s.at == "engine":
			_car.set_open("hood", true)
		elif s.at == "cabin":
			_car.set_open("door_l", true)
		main.hud_call("progress", [s.text, -1.0] if s.text else ["", -1.0])
		await get_tree().create_timer(1.1).timeout
		if s.hit:
			who.call("mood", "annoyed")
			Sfx.play("ui_notify")
			await get_tree().create_timer(0.5).timeout
		who.call("pose", "neutral")
	main.hud_call("progress", ["", -1.0])
	_car.shut_all()
	main.player.cam.make_current()

func _beside(id: String) -> Vector3:
	var half := _car.size * 0.5
	var p: Vector3 = _car.spots.get(id, Vector3(0, 0, 0))
	match id:
		"engine": return _car.to_global(Vector3(0.35, 0, -half.z - 0.6))
		"exhaust": return _car.to_global(Vector3(p.x, 0, half.z + 0.6))
		"cabin": return _car.to_global(Vector3(-half.x - 0.65, 0, 0.1))
		"body": return _car.to_global(Vector3(-half.x - 1.5, 0, -0.8))
	return _car.to_global(Vector3((half.x + 0.6) * (1.0 if p.x > 0.0 else -1.0), 0, p.z))

func _talked(deal: bool, h: Dictionary) -> void:
	shop.busy = true
	var g := Game.g
	var c := _car.car
	var before := SimGame.rank_of(g)
	if deal:
		var r: Dictionary = SimPlay.settle_sell(g, c, h)
		Game.save()
		await _drive_off(_car, talk.who)
		sold.emit(Facts.sold(c, h.who, h.price, r, "", before))
	else:
		main.player.cam.make_current()
		main.hands(true)
		var who := talk.who
		_leave(who)
	Game.save()
	shop.busy = false
	finished.emit()

func _leave(who: Node3D) -> void:
	await who.call("walk_to", _ground(who.global_position + Vector3(7.0, 0, 3.0)), 1.7)
	if is_instance_valid(who):
		who.queue_free()

## The new owner takes it away.
func _drive_off(c: Car, who: Node3D) -> void:
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	main.player.cam.make_current()
	await who.call("walk_to", _ground(c.to_global(Vector3(-c.size.x * 0.5 - 0.6, 0, 0.1))), 1.6)
	c.set_open("door_l", true)
	await get_tree().create_timer(0.5).timeout
	who.queue_free()
	c.set_open("door_l", false)
	await get_tree().create_timer(c.crank() if c.is_inside_tree() else 0.5).timeout
	c.start_engine()
	await get_tree().create_timer(1.0).timeout
	await main.fade(true, 0.5)
	shop.place_cars()
	await main.fade(false, 0.4)

# ---------- somebody who ordered one ----------

func hand_over(o: Dictionary, car: Dictionary) -> void:
	var g := Game.g
	var client: Dictionary = SimOrders.CLIENTS[o.client]
	var before := SimGame.rank_of(g)
	shop.busy = true
	main.hands(false)
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	_car = shop.cars[car.id]
	await main.fade(true)
	_car.stop_engine()
	_car.shut_all(true)
	_car.global_transform = shop.row_place(int(car.slot))
	_car.reset_physics_interpolation()
	main.player.place(Transform3D(Basis.IDENTITY, _ground(_car.to_global(Vector3(-2.6, 0, -4.4))) + Vector3.UP * 0.05))
	main.player.face(_car.global_position + Vector3.UP * 0.7)
	var who := StandIn.somebody(o.name, client.look)
	main.add_child(who)
	who.global_position = _ground(_car.to_global(Vector3(-1.5, 0, -3.2)))
	who.call("look_at_point", main.player.cam.global_position)
	await main.fade(false)
	var r: Dictionary = SimGame.deliver(g, o, car)
	if not r.ok:
		Game.tell(r.why, "warn")
		await _home(who)
		return
	Game.save()
	var ids: Array = o.needs + (["miles"] if o.miles else [])
	await walk_round(who, ids.map(func(id: String) -> Dictionary: return {"at": LOOK[id][0], "text": LOOK[id][1], "hit": r.get("refused", []).any(func(x: Dictionary) -> bool: return x.id == id)}))
	await _come_over(who)
	if r.get("done", false):
		who.call("mood", "happy")
		who.call("pose", "handshake")
		who.call("say", 2.0)
		main.hud_call("say", [o.name, client.thanks])
		Sfx.play("cash")
		await get_tree().create_timer(2.4).timeout
		await _drive_off(_car, who)
		shop.busy = false
		var s := Facts.sold(car, o.name, o.pay, r, client.thanks, before)
		sold.emit(s)
		return
	who.call("mood", "angry")
	who.call("pose", "crossed")
	who.call("say", 2.0)
	main.hud_call("say", [o.name, "I told you what I need. %s?" % r.refused[0].label])
	Sfx.play("ui_refuse")
	await get_tree().create_timer(2.6).timeout
	var name_ := Facts.first(o.name)
	var text := "They found this: %s.%s\n%s" % [Facts.listed(r.refused.map(func(x: Dictionary) -> String: return x.label.to_lower())), " You knew, and they could tell." if r.lied else " You had seen the signs and said nothing." if r.hinted else "",
		"That was the second time. They took back the %s deposit and will look somewhere else. The car is still yours to sell." % Facts.money(o.deposit) if r.over else "Put it right and you can try once more. They need it %s." % Facts.in_days(SimOrders.days_left(g, o))]
	await _home(who)
	main.hands(false)
	await main.stack.ask({"title": "%s will not take it" % name_, "text": text, "yes": "Back to work", "no": ""})
	main.hands(true)

func _home(who: Node3D) -> void:
	await main.fade(true)
	who.queue_free()
	shop.place_cars()
	main.player.place(main.spot("spawn_player", main.player.global_transform))
	main.player.cam.make_current()
	await main.fade(false)
	shop.busy = false
	main.hands(true)
