class_name Punch
extends Node
## A straight punch, for no good reason (key: punch). Somebody who passes by goes down and gets up again; everybody you have business with ducks and
## says what they think of it. Nobody is hurt, nothing is counted and nothing of it is saved.

const REACH := 1.2           ## meters from the eyes
const PUSH := 3.5            ## meters a second: how hard it is
const PAUSE := 0.12          ## after the fist is back
const AIM := [Vector2.ZERO, Vector2(-0.11, 0), Vector2(0.11, 0), Vector2(0, -0.13), Vector2(0, 0.1), Vector2(-0.2, -0.05), Vector2(0.2, -0.05)]

signal landed(on: String)    ## passer, business, wall, air: for the tests

var main: Node
var _wait := 0.0
var _ow := 0
var _peace := {}             ## somebody you have business with -> when they may answer again, in milliseconds

static func of(main_: Node) -> Punch:
	var p := Punch.new()
	p.name = "punch"
	p.main = main_
	return p

func _unhandled_input(e: InputEvent) -> void:
	if e.is_action_pressed("punch") and may():
		get_viewport().set_input_as_handled()
		swing()

func may() -> bool:
	var p: Player = main.player
	return p != null and p.enabled and p.is_inside_tree() and p.visible and p.held == null and p.get("menu_open") != true and p.hands.tool == "" and not p.hands.busy \
		and main.stack.top() == null and Time.get_ticks_msec() / 1000.0 >= _wait

func swing() -> void:
	var p: Player = main.player
	var out := p.hands.punch()
	_wait = Time.get_ticks_msec() / 1000.0 + 0.42 + PAUSE
	Sfx.play("punch_air", p.cam.global_position - p.cam.global_basis.z * 0.4)
	if out > 0.0:
		await get_tree().create_timer(out, false).timeout
	if is_instance_valid(p) and p.is_inside_tree() and p.enabled:
		hit(p)

## What the fist meets.
func hit(p: Player) -> void:
	var cam := p.cam
	var ahead := -cam.global_basis.z
	var found := {}
	for a: Vector2 in AIM:
		var h := _ray(p, cam.global_position, (ahead + cam.global_basis.x * a.x + cam.global_basis.y * a.y).normalized())
		if h.is_empty():
			continue
		if found.is_empty():
			found = h
		if a == Vector2.ZERO and h.who == null: # a wall or a car right in front: that is what it hits
			break
		if h.who:
			found = h
			break
	if found.is_empty():
		landed.emit("air")
		return
	var push := Vector3(ahead.x, 0.0, ahead.z).normalized() * PUSH
	if found.who == null:
		Sfx.play("punch_wall", found.position)
		_ow -= 1
		if _ow < 0:
			_ow = randi_range(2, 5)
			main.hud_call("say", ["You", _chatter().lines.pick(["wall"]) if _chatter() else "Ow.", 1.6])
		landed.emit("wall")
	elif found.who is Crowd.Walker:
		_passer(found.who, push, found.position)
	else:
		_business(found.who)

func _passer(w: Crowd.Walker, push: Vector3, at: Vector3) -> void:
	var c: Crowd = main.life.crowd
	if w.facing:
		if _chatter() and _chatter().with == w:
			_chatter().ducked(w)
		landed.emit("business")
	elif c.knock(w, push):
		Sfx.play("punch_hit", at)
		landed.emit("passer")
	else:
		landed.emit("air")

## Sellers, buyers, bidders, Rico: they saw it coming. What you talk about, and how long they have for you, stays as it is.
func _business(who: Node3D) -> void:
	landed.emit("business")
	if Time.get_ticks_msec() < _peace.get(who.get_instance_id(), 0):
		return
	_peace[who.get_instance_id()] = Time.get_ticks_msec() + 2600
	var line: String = _chatter().lines.pick(["business"]) if _chatter() else "Easy."
	var body: Variant = who.get("body")
	if body is Actor:
		body.act("duck", 0.9)
	who.call("say", minf(2.4, line.length() * 0.05), line)
	main.hud_call("say", [who.get("person_name"), line])
	await get_tree().create_timer(0.95, false).timeout
	if is_instance_valid(who) and body is Actor and is_instance_valid(body) and (body as Actor)._act == "":
		body.act("wag", 1.4)

func _chatter() -> Chatter:
	return main.life.chatter if main.get("life") else null

## The first thing on this line: {position, who}. `who` is a walker, a person, or null for everything else. Zones that only the prompt knows do not count.
func _ray(p: Player, from: Vector3, way: Vector3) -> Dictionary:
	var not_: Array[RID] = [p.get_rid()]
	for i in 6:
		var h := p.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(from, from + way * REACH, Interact.MASK, not_))
		if h.is_empty():
			return {}
		var n: Node = h.collider
		if n is CollisionObject3D and n.collision_layer & 1 << 6:
			var w: Crowd.Walker = main.life.crowd.walker_of(n) if main.get("life") else null
			return {"position": h.position, "who": w if w else n if n.has_method("say") else null}
		if n.collision_layer & 0b11001 or n is Hinge:
			return {"position": h.position, "who": null}
		not_.append(h.rid)
	return {}
