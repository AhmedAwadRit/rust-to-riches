class_name Bargain
extends Node3D
## Talking money, eye to eye. The rules decide what is said and what it costs; this moves the camera, the person and the screen.

signal over(deal: bool, h: Dictionary)

## What the rules call it: [face, body]
const REACT := {"deal": ["happy", "handshake"], "counter": ["neutral", "thinking"], "insult": ["angry", "crossed"], "leave": ["angry", "crossed"], "stare": ["annoyed", "crossed"], "shrug": ["neutral", "open"],
	"cut": ["shocked", "thinking"], "confess": ["annoyed", "open"], "callback": ["shocked", "pointing"], "believed": ["neutral", "thinking"], "caught": ["angry", "pointing"], "own": ["happy", "neutral"],
	"explain": ["happy", "neutral"], "tell": ["shocked", "thinking"], "papers": ["happy", "thinking"]}

var main: Node
var h := {}
var car: Car
var who: Node3D
var offer := 0.0
var active := false
var camera := Camera3D.new()
var _note := ""
var _busy := false

func _ready() -> void:
	camera.fov = 38.0
	camera.near = 0.05
	add_child(camera)

func open(h_: Dictionary, car_: Car, person: Node3D) -> void:
	h = h_
	car = car_
	who = person
	active = true
	_busy = false
	_note = ""
	offer = SimPlay.first_offer(h)
	if h.role == "buy": # the button that is lit never asks you to lose money
		offer = minf(offer, maxf(SimCar.round_money(SimPlay.break_even(Game.g, car.car)), SimPlay.offer_range(h).lo))
	main.hands(false)
	who.call("look_at_point", main.player.cam.global_position)
	_frame()
	main.stack.show_screen("negotiation", Facts.talk(h, car.car, offer))
	_speak()

## The face goes in the upper middle, because the lower third belongs to the numbers.
func _frame() -> void:
	var head: Vector3 = who.call("head_point")
	var back := 1.45
	var down := 0.27
	var friend := who.get("friend") as Node3D # a couple: both heads in the picture, whoever is the taller one
	if friend:
		head = head.lerp(friend.call("head_point"), 0.45)
		back = 2.05
		down = 0.36
	var from: Vector3 = main.player.cam.global_position
	var d := from - head
	d.y = 0.0
	d = d.normalized() if d.length() > 0.2 else -who.global_basis.z
	# From where you stand, or a few steps to the side when something is in between.
	var straight := d
	for turn: float in [0.0, 25.0, -25.0, 50.0, -50.0, 75.0, -75.0]:
		d = straight.rotated(Vector3.UP, deg_to_rad(turn))
		if _in_sight(head, head + d * back):
			break
		if turn == -75.0:
			d = straight
	var side := d.cross(Vector3.UP).normalized()
	var at := head + d * back + side * 0.28 + Vector3(0, -0.02, 0)
	var to := Transform3D(Basis.looking_at(head + Vector3(0, -down, 0) - side * 0.06 - at), at)
	var start: Transform3D = main.player.cam.global_transform
	camera.global_transform = start
	camera.make_current()
	var t := create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	t.tween_method(func(k: float) -> void: camera.global_transform = start.interpolate_with(to, k), 0.0, 1.0, 0.05 if Settings.get_value("gameplay", "reduced_motion", false) else 0.7)

## The flags in front of Rico's cars. They are part of the street and have no body, so no ray finds them (art/town/front.py).
const FLAGS: Array[Vector2] = [Vector2(-19.0, 23.75), Vector2(-9.6, 23.75), Vector2(-0.8, 23.75), Vector2(8.2, 23.75)]

func _in_sight(head: Vector3, eye: Vector3) -> bool:
	var a := Vector2(head.x, head.z)
	var b := Vector2(eye.x, eye.z)
	for f: Vector2 in FLAGS:
		if Geometry2D.get_closest_point_to_segment(f, a, b).distance_to(f) < 0.85:
			return false
	var q := PhysicsRayQueryParameters3D.create(head, eye, 1 | 1 << 4)
	var out: Array[RID] = []
	for n: Variant in [who, who.get("friend"), main.player]:
		if n is CollisionObject3D:
			out.append((n as CollisionObject3D).get_rid())
	q.exclude = out
	return main.get_world_3d().direct_space_state.intersect_ray(q).is_empty()

func _speak() -> void:
	var line: String = h.line if h.line else ""
	if line and line != "...":
		who.call("say", minf(2.6, line.length() * 0.05), line)

func _react(effect: String) -> void:
	var m: Array = REACT.get(effect, ["neutral", "neutral"])
	who.call("mood", m[0])
	who.call("pose", m[1])
	if effect in ["insult", "caught"]:
		Sfx.play("ui_refuse")

func _draw() -> void:
	main.stack.refresh("negotiation", Facts.talk(h, car.car, offer, _note))
	_speak()

func act(id: String, d: Dictionary) -> void:
	if _busy or not active:
		return
	_note = ""
	match id:
		"offer":
			offer = d.price
			await _move("offer")
		"silence", "walk":
			await _move(id)
		"card":
			_card(d.id)
		"reply":
			_reply(d.how)
		"done":
			_close()

func _move(kind: String) -> void:
	_busy = true
	if kind == "silence":
		who.call("pose", "thinking")
		await get_tree().create_timer(1.3).timeout
	var r := SimPlay.move(Game.g, h, kind, offer)
	_busy = false
	if r.get("why", ""):
		_note = r.why
		Sfx.play("ui_refuse")
	else:
		_react(r.effect)
	_settle()

func _card(id: String) -> void:
	var card := {}
	for c: Dictionary in SimPlay.cards(Game.g, car.car):
		if c.id == id:
			card = c
	if card.is_empty():
		return
	Sfx.play("paper")
	var r := SimPlay.play(Game.g, h, card, car.car)
	_react(r.effect)
	if r.get("reveal"):
		Game.tell("They admitted it: %s" % Facts.low(r.reveal), "bad")
		for line: Array in Facts.learned(Game.g, car.car, r.learned):
			Game.tell(line[0], line[1])
	if r.effect == "shrug":
		_note = "They called your bluff. That cost you some patience." if r.get("bluff", false) else "No proof, so they waved it away. That cost you some patience."
	elif r.get("knew", false):
		_note = "They already knew. It was partly in the price."
	if h.theirs < offer:
		offer = h.theirs
	_settle()

func _reply(how: String) -> void:
	var r := SimPlay.reply(Game.g, h, how)
	_react(r.effect)
	if r.effect == "caught":
		Game.tell("They did not buy that.", "bad")
	if how == "tell":
		Game.tell("Rico will hear about that.", "warn")
	if offer < h.theirs:
		offer = h.theirs
	_settle()

func _settle() -> void:
	if h.over:
		_react("deal" if h.over == "deal" else "leave")
		if h.over == "deal":
			Sfx.play("cash")
	_draw()
	Game.soon()

func _close() -> void:
	active = false
	main.stack.close_top()
	over.emit(h.over == "deal", h)
